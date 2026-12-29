"""Suite del contrato real v0.2-hm integrado desde v043 (solo datos sintéticos en memoria)."""
import csv
import io
from itertools import product
import json
import math
from pathlib import Path
import pytest

from tfg.data.contract_hm import (
    CONTRACT_VERSION,
    HM_RELATIONSHIP_FIELDS,
    INTEREST_FIELDS_HM,
    compute_hm_components,
    export_hm_schema,
    validate_hm_tables,
)
from tfg.data.forms_consent import CONSENT_TEXT, YES
from tfg.data.forms_hm import (
    ingest_forms_csv,
    ingest_forms_rows,
    load_forms_spec,
)
from tfg.data.scoring import orient_ras7, score_ras7, score_t0_scales
from tfg.data.target_candidates import (
    BASELINE_Q_CODE,
    CANDIDATE_MODELS,
    CANDIDATE_MODELS_BY_CODE,
    EXPLORATORY_Q_ALTERNATIVE,
    PRIMARY_Q_CODE,
    compute_baseline_q_m01,
    compute_primary_q_from_items,
    compute_primary_q_m05_025,
    evaluate_descriptive_candidates,
    evaluate_weighted_composite,
    rank_agreement,
)
from tfg.data.temporal import (
    FAIL,
    PASS,
    REVIEW,
    add_months,
    evaluate_pair_temporal,
    parse_span,
)
from tfg.features.hm_derived import (
    CONFLICT_CATALOG,
    HM_DERIVED_LINEAGE,
    assert_hm_t0_contract,
    combine_conflict_styles,
    compute_hm_pair_features,
    compute_jaccard_13,
    evaluate_distance_fit,
    evaluate_family_value_fit,
)
from datetime import date


# ---------------------------------------------------------------------------
# 1. Puntuación psicométrica T0 (TIPI / ECR-12) y T1 (RAS-7 Moral 2008)
# ---------------------------------------------------------------------------

def test_t0_scoring_constants_and_single_item_perturbations():
    for k in range(1, 8):
        scores, _ = score_t0_scales([k] * 10, [k] * 12)
        assert [scores[f"big_five_{d}"] for d in "eacno"] == [4.0] * 5
        assert scores["apego_ansiedad"] == pytest.approx(k)
        assert scores["apego_evitacion"] == pytest.approx((4 * k + 8) / 6)

    # Perturbación de cada una de las 22 posiciones (exacto T12.4.4)
    keys = ["big_five_e", "big_five_a", "big_five_c", "big_five_n", "big_five_o", "apego_ansiedad", "apego_evitacion"]
    order = [
        (0, 1), (1, -1), (2, 1), (3, 1), (4, 1), (0, -1), (1, 1), (2, -1), (3, -1), (4, -1),
        (6, 1), (5, 1), (5, 1), (6, 1), (6, 1), (6, 1), (5, 1), (5, 1), (6, 1), (5, 1), (6, -1), (5, 1),
    ]
    for i, (dim_idx, sign) in enumerate(order):
        vec = [4] * 22
        vec[i] = 7
        scores, _ = score_t0_scales(vec[:10], vec[10:])
        expected = [4.0] * 7
        expected[dim_idx] += sign * (1.5 if i < 10 else 0.5)
        assert [scores[k] for k in keys] == pytest.approx(expected)

        vec[i] = None
        scores_miss, _ = score_t0_scales(vec[:10], vec[10:])
        expected_miss = [4.0] * 7
        expected_miss[dim_idx] = None
        assert [scores_miss[k] for k in keys] == expected_miss

        for bad in (0, 8, 2.5, True, "3"):
            vec[i] = bad
            with pytest.raises(ValueError):
                score_t0_scales(vec[:10], vec[10:])


def test_ras7_all_128_missingness_masks_and_single_inversion():
    for mask in range(128):
        vals = [3 if (mask & (1 << j)) else None for j in range(7)]
        res = score_ras7("valora", vals)
        assert res.present_count == mask.bit_count()
        assert res.mean == (3.0 if mask == 127 else None)
        if mask:
            for skip in ("sin_recuerdo", "omision"):
                with pytest.raises(ValueError):
                    score_ras7(skip, vals)

    for skip in ("sin_recuerdo", "omision"):
        res = score_ras7(skip, [None] * 7)
        assert res.present_count == 0 and res.mean is None

    # Verificar inversión única (6 - x) solo en ítems 4 y 7
    samples = [(1, 1, 1, 1, 1, 1, 1), (5, 5, 5, 5, 5, 5, 5), (5, 4, 3, 1, 2, 5, 1), (1, 2, 3, 5, 4, 2, 5)]
    for s in samples:
        res = score_ras7("valora", s)
        expected = (sum(s) + 12 - 2 * (s[3] + s[6])) / 7
        assert res.mean == pytest.approx(expected)
        assert orient_ras7(s) == res.oriented_items

    for bad in (0, 6, True, "4", 1.5):
        with pytest.raises(ValueError):
            score_ras7("valora", [1, 1, 1, 1, 1, 1, bad])


# ---------------------------------------------------------------------------
# 2. Reglas temporales de calendario (DEC-039 y DEC-067)
# ---------------------------------------------------------------------------

def test_temporal_calendar_rules_and_dec067():
    assert add_months(date(2025, 1, 31), 3) == date(2025, 4, 30)
    assert add_months(date(2024, 2, 29), 12) == date(2025, 2, 28)
    assert add_months(date(2023, 2, 28), 12) == date(2024, 2, 28)
    for bad_date in ("2024-02-31", "2025-02-29", "NR"):
        with pytest.raises(ValueError):
            parse_span(bad_date)

    base = {
        "state": "ended",
        "start": "2024-08-31",
        "end": "2024-12-01",
        "response": "2025-12-01",
        "episode_id": "R001",
        "event_id": "EV01",
        "same_episode_confirmed": True,
        "same_event_confirmed": True,
    }
    ok = evaluate_pair_temporal(base, base)
    assert ok["eligibility_cut_status"] == PASS
    assert ok["satisfaction_scope"] == "relacion_completa"
    assert evaluate_pair_temporal(base, {**base, "response": "2025-12-02"})["eligibility_cut_status"] == FAIL
    assert evaluate_pair_temporal(base, {**base, "start": "2024-10-01"})["eligibility_cut_status"] == REVIEW


# ---------------------------------------------------------------------------
# 3. Ingesta Forms A + vinculación H/M + contrato fail-closed
# ---------------------------------------------------------------------------

def _synthetic_forms_pair():
    spec = load_forms_spec()
    base = dict.fromkeys(spec.titles, "")
    base.update(
        fecha_respuesta="2026/12/19 11:12:33 p. m. CET",
        participacion=YES,
        consentimiento=CONSENT_TEXT,
        referencia_confirmada="Sí, puedo identificarla y es mi primera respuesta",
        respuesta_propia="Sí, he respondido de forma individual",
        mayor_ahora="Sí",
        mayor_inicio="Sí",
        desde_espana="Sí",
        minimo_3m="Sí",
        estado_declarado="La relación ha terminado",
        inicio_declarado="2024-06",
        fin_declarado="2026-09-10",
        maximo_12m="Sí",
        edad="26",
        zona="Urbana (ciudad)",
        estudios="Grado universitario, diplomatura, licenciatura o equivalente",
        situacion_laboral="Estudiaba sin trabajar",
        distancia_declarada="Desde 20 km hasta menos de 50 km",
        modelo_relacion="Monogamia (exclusividad afectiva y sexual en la pareja)",
        deseo_hijos="Sí",
        actitud_matrimonio="Quería casarme",
        ritmo_relacion="A un ritmo moderado",
        horario_vital="Intermedio · Despertar de 07:30 a 08:30 y acostarse de 23:00 a 00:30",
        frecuencia_ocio_nocturno="De una a tres veces al mes",
        estilo_conflicto="Hablar para encontrar una solución que cubriera las necesidades de ambas personas",
        preferencia_edad_min="22",
        preferencia_edad_max="30",
        distancia_maxima_km="No tenía un límite de distancia",
        preferencia_ocio_nocturno_pareja="De una a tres veces al mes",
        preferencia_mascotas="Quería convivir con mascotas",
        preferencia_rutina_pareja="Intermedio · Despertar de 07:30 a 08:30 y acostarse de 23:00 a 00:30",
        valor_familia="4 · Bastante",
        preferencia_valor_familia_pareja="4 · Bastante",
        filtro_intereses="Sí, quiero indicar cuáles",
        intereses="Música;Mascotas;Cine",
        valoracion_general="Sí, puedo valorarla en su conjunto",
    )
    for i in range(1, 11):
        base[f"tipi_{i:02d}"] = "4 · Ni de acuerdo ni en desacuerdo"
    for i in range(1, 13):
        base[f"ecr12_{i:02d}"] = "4 · Ni de acuerdo ni en desacuerdo"
    for item in spec.ras_spec["items"]:
        base[item["campo"]] = item["opciones"]["4"]

    row_h = dict(base, codigo="TEST-2345-ABCD")
    row_m = dict(
        base,
        codigo="TEST-6789-EFGH",
        inicio_declarado="2024-06-07",
        edad="25",
        intereses="Música;Lectura",
        estilo_conflicto="Buscar un punto medio en el que cada persona cediera en algo",
    )
    registry = {
        "TEST-2345-ABCD": ("P001", "R001", "H"),
        "TEST-6789-EFGH": ("P002", "R001", "M"),
    }
    return [row_h, row_m], registry, spec


def test_forms_hm_roundtrip_order_invariant_and_no_pii():
    rows, registry, spec = _synthetic_forms_pair()

    # Consentimiento DRAFT bloqueado por defecto
    with pytest.raises(ValueError, match="provisional"):
        ingest_forms_rows(rows, registry)

    b1 = ingest_forms_rows(rows, registry, allow_draft_consent=True)
    b2 = ingest_forms_rows(rows[::-1], registry, allow_draft_consent=True)

    assert b1.contract_version == CONTRACT_VERSION
    assert b1.tables == b2.tables
    assert "TEST-" not in json.dumps(b1.tables)
    assert len(b1.tables["relaciones"]) == 1
    rel = b1.tables["relaciones"][0]
    assert rel["person_h_id"] == "P001" and rel["person_m_id"] == "P002"
    assert rel["q_sem"] is None
    assert rel["referente_satisfaccion"] == "relacion_completa"
    assert rel["distancia_inicial_tramo"] == 2
    assert b1.components == {"R001": "C001"}

    # Verificar derivados T0 calculados
    der = b1.tables["derivados_par"][0]
    assert der["jaccard_intereses"] == pytest.approx(1 / 4)  # {Música} / {Música, Mascotas, Cine, Lectura}
    assert der["ajuste_edad"] == pytest.approx(1.0)
    assert der["ajuste_distancia"] == pytest.approx(1.0)
    assert der["combinacion_estilos_conflicto"] == "colaborador__comprometido"
    assert b1.tables["t1_persona"][0]["ras_valid"] is None
    assert b1.tables["t1_persona"][0]["satisfaccion_ras"] == pytest.approx((5 * 4 + 2 * 2) / 7)

    # Probar también ingesta directa desde bytes CSV
    headers = list(spec.titles.values())
    keys = list(spec.titles.keys())
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for r in rows:
        writer.writerow([r[k] for k in keys])
    b_csv = ingest_forms_csv(buf.getvalue().encode("utf-8-sig"), registry, allow_draft_consent=True)
    assert b_csv.tables == b1.tables


def test_forms_hm_single_member_and_distance_disagreement():
    rows, registry, _ = _synthetic_forms_pair()
    single = ingest_forms_rows(rows[:1], registry, allow_draft_consent=True)
    assert single.episode_statuses == {"R001": "falta_otro_miembro"}
    assert single.tables["relaciones"] == []
    assert single.tables["derivados_par"] == []

    rows[1]["distancia_declarada"] = "150 km o más"
    disc = ingest_forms_rows(rows, registry, allow_draft_consent=True)
    assert disc.tables["relaciones"][0]["distancia_inicial_tramo"] is None
    assert disc.tables["derivados_par"][0]["ajuste_distancia"] is None
    assert any("DIFERENCIA_DISTANCIA" in w for w in disc.warnings)


@pytest.mark.parametrize(
    "patch",
    [
        {"inicio_declarado": "2024-02-31"},
        {"preferencia_edad_min": "36", "preferencia_edad_max": "21"},
        {"edad": "17"},
        {"edad": "121"},
        {"preferencia_edad_max": "150"},
        {"sector_profesional": "Industria"},
        {"participacion": "No, prefiero salir"},
        {"respuesta_propia": "No, no he respondido de forma individual"},
        {"valoracion_general": "Prefiero no valorar la relación", "ras7_01": "2"},
    ],
)
def test_forms_hm_fail_closed_rejections(patch):
    rows, registry, _ = _synthetic_forms_pair()
    rows[0].update(patch)
    with pytest.raises(ValueError):
        ingest_forms_rows(rows, registry, allow_draft_consent=True)


def test_q14_duplicate_unordered_pair_and_components():
    rows, registry, _ = _synthetic_forms_pair()
    row_h2 = dict(rows[0], codigo="TEST-3333-AAAA")
    row_m2 = dict(rows[1], codigo="TEST-4444-BBBB")
    registry2 = {
        **registry,
        "TEST-3333-AAAA": ("P001", "R002", "H"),
        "TEST-4444-BBBB": ("P002", "R002", "M"),
    }
    with pytest.raises(ValueError, match="Q14"):
        ingest_forms_rows(rows + [row_h2, row_m2], registry2, allow_draft_consent=True)

    comps = compute_hm_components(
        [
            {"relationship_id": "R1", "person_h_id": "P1", "person_m_id": "P2"},
            {"relationship_id": "R2", "person_h_id": "P3", "person_m_id": "P2"},
            {"relationship_id": "R3", "person_h_id": "P4", "person_m_id": "P5"},
        ]
    )
    assert comps["R1"] == comps["R2"] and comps["R1"] != comps["R3"]


def test_contract_hm_schema_export_and_pii_rejection(tmp_path):
    schema_file = export_hm_schema(tmp_path / "hm.schema.json")
    doc = json.loads(schema_file.read_text(encoding="utf-8"))
    assert doc["additionalProperties"] is False
    assert set(doc["properties"]) == set(HM_RELATIONSHIP_FIELDS)

    rows, registry, _ = _synthetic_forms_pair()
    bundle = ingest_forms_rows(rows, registry, allow_draft_consent=True)

    # Inyectar clave PII o q_sem no ratificado debe fallar
    bad_tables = json.loads(json.dumps(bundle.tables))
    bad_tables["t0_persona"][0]["email"] = "leak@example.test"
    with pytest.raises(ValueError, match="PII"):
        validate_hm_tables(bad_tables)

    bad_q = json.loads(json.dumps(bundle.tables))
    bad_q["relaciones"][0]["q_sem"] = 75.0
    with pytest.raises(ValueError, match="q_sem"):
        validate_hm_tables(bad_q)


# ---------------------------------------------------------------------------
# 4. Derivados T0 (Jaccard 13, conflictos, valor familia, distancia, linaje)
# ---------------------------------------------------------------------------

def test_hm_derived_edge_cases_and_lineage():
    # Jaccard 13: unión vacía -> None; 4 comunes de 5 -> 0.8; faltante -> None
    assert compute_jaccard_13([0] * 13, [0] * 13) == (None, 0, 0)
    assert compute_jaccard_13([1, 1, 1, 1, 0] + [0] * 8, [1, 1, 1, 1, 1] + [0] * 8)[0] == pytest.approx(0.8)
    assert compute_jaccard_13([None] + [0] * 12, [1] * 13)[0] is None

    # DISC-01: edad sin límites declarados (ambos vacíos) -> desviación 0 y ajuste_edad 1.0 si edades existen
    from tfg.features.hm_derived import evaluate_age_deviation, evaluate_age_fit
    assert evaluate_age_deviation(26, None, None)[0] == 0
    assert evaluate_age_deviation(None, None, None)[0] is None
    assert evaluate_age_fit(26, None, None, 31, None, None) == (pytest.approx(1.0), 0, 0)

    # Distancia: código 5 = sin límite -> exceso 0; discordante -> None
    fit, eh, em, _ = evaluate_distance_fit(3, 3, 3, 5, 2, alpha=0.7)
    assert eh == 0 and em == 1 and fit == pytest.approx(math.exp(-0.7 * 0.5))
    assert evaluate_distance_fit(1, 3, None, 5, 5)[0] is None

    # Valor familia: escalar V02 == conjunto unitario V01
    scalar = evaluate_family_value_fit(4, 2, 5, 4)
    singleton = evaluate_family_value_fit(4, [2], 5, [4])
    assert scalar == singleton
    multi = evaluate_family_value_fit(4, [4, 5], 5, [3, 4])
    assert multi["ajuste_valor_familia"] == pytest.approx(1.0)

    # Conflictos: 25 pares ordenados -> 15 categorías simétricas
    styles = ("colaborador", "competitivo", "complaciente", "comprometido", "evitativo")
    seen = set()
    for h, m in product(styles, repeat=2):
        c1 = combine_conflict_styles(h, m)
        assert c1 == combine_conflict_styles(m, h)
        assert c1 in CONFLICT_CATALOG
        seen.add(c1)
    assert len(seen) == 15
    assert combine_conflict_styles(None, "evitativo") is None

    # Linaje T0 estricto: rechaza fuga T1
    assert_hm_t0_contract(HM_DERIVED_LINEAGE.keys(), HM_DERIVED_LINEAGE)
    with pytest.raises(ValueError, match="Fuga"):
        assert_hm_t0_contract(["bad_feat"], {"bad_feat": ("h_ras7_01",)})


# ---------------------------------------------------------------------------
# 5. Reglas candidatas T1/Q (M00–M10) y concordancia de orden
# ---------------------------------------------------------------------------

def test_target_candidates_m00_m10_and_rank_agreement():
    assert len(CANDIDATE_MODELS) == 11
    assert all(not m.ratified for m in CANDIDATE_MODELS)
    assert PRIMARY_Q_CODE == "M05_025"
    assert BASELINE_Q_CODE == "M01"
    assert EXPLORATORY_Q_ALTERNATIVE == "PLS-SEM"
    assert CANDIDATE_MODELS_BY_CODE["M05"].role == "principal"
    assert CANDIDATE_MODELS_BY_CODE["M01"].role == "baseline"
    assert CANDIDATE_MODELS_BY_CODE["M10"].role == "exploratorio"

    r = evaluate_descriptive_candidates(5.0, 1.0)
    assert r["M01"] == pytest.approx(50.0)
    assert r["M02"] == pytest.approx(0.0)
    assert r["M03_A"] == pytest.approx(0.0)
    assert r["M04_A"] == pytest.approx(0.0)
    assert r["M05_025"] == pytest.approx(37.5)
    assert r["M05_050"] == pytest.approx(25.0)
    assert compute_baseline_q_m01(5.0, 1.0) == pytest.approx(50.0)
    assert compute_primary_q_m05_025(5.0, 1.0) == pytest.approx(37.5)
    assert compute_primary_q_m05_025(1.0, 5.0) == pytest.approx(37.5)
    assert compute_primary_q_m05_025(1.0, 1.0) == pytest.approx(0.0)
    assert compute_primary_q_m05_025(5.0, 5.0) == pytest.approx(100.0)
    assert evaluate_descriptive_candidates(1.0, 5.0) == {**r, "H": 1.0, "M": 5.0}
    assert evaluate_descriptive_candidates(1.0, 1.0)["M04_A"] == 0.0

    # M10 con pesos iguales reproduce exactamente M01 y M05_050, y Q_M05_025 coincide con fracción exacta v043
    w_eq = [1 / 7] * 7
    items_h = [5, 4, 3, 2, 5, 4, 1]
    items_m = [2, 3, 4, 4, 3, 2, 5]
    m10 = evaluate_weighted_composite(items_h, items_m, w_eq, min_penalty=0.5)
    mh = sum(orient_ras7(items_h)) / 7
    mm = sum(orient_ras7(items_m)) / 7
    desc = evaluate_descriptive_candidates(mh, mm)
    assert m10["mean_0_100"] == pytest.approx(desc["M01"])
    assert m10["penalized_0_100"] == pytest.approx(desc["M05_050"])
    q_exact = compute_primary_q_from_items(items_h, items_m)
    assert q_exact == pytest.approx(desc["M05_025"])
    assert q_exact == pytest.approx(desc["M01"] - desc["distancia"] * 25.0 / 8.0)

    with pytest.raises(ValueError):
        evaluate_weighted_composite(items_h, items_m, [0.2] * 7)

    # Concordancia de orden (Spearman y Kendall tau-b)
    same = rank_agreement([10, 20, 30, 40], [1, 2, 3, 4])
    assert same["spearman"] == pytest.approx(1.0)
    assert same["kendall_tau_b"] == pytest.approx(1.0)
    assert same["inversions"] == 0
    rev = rank_agreement([10, 20, 30, 40], [4, 3, 2, 1])
    assert rev["spearman"] == pytest.approx(-1.0)
    assert rev["kendall_tau_b"] == pytest.approx(-1.0)
    assert rev["inversion_rate"] == pytest.approx(1.0)


def test_primary_q_from_items_tie_symmetry_100_25_and_validation():
    # 100 / 25 -> M05_025 = 53.125 y M01 = 62.5 (ítems brutos con 4 y 7 invertidos: 1->5, 5->1)
    raw_100 = [5, 5, 5, 1, 5, 5, 1]
    raw_25 = [2, 2, 2, 4, 2, 2, 4]
    assert compute_primary_q_from_items(raw_100, raw_25) == 53.125
    assert compute_baseline_q_m01(sum(orient_ras7(raw_100)) / 7, sum(orient_ras7(raw_25)) / 7) == 62.5
    # Inversión H/M mantiene M05_025 idéntico
    assert compute_primary_q_from_items(raw_25, raw_100) == 53.125

    # Empates exactos (0, 50, 100 y suma orientada empatada con ítems distintos)
    raw_0 = [1, 1, 1, 5, 1, 1, 5]
    raw_50_a = [3, 3, 3, 3, 3, 3, 3]
    raw_50_b = [5, 1, 4, 4, 2, 3, 2]  # orientados: [5,1,4,2,2,3,4] -> suma 21 -> 50.0
    assert compute_primary_q_from_items(raw_0, raw_0) == 0.0
    assert compute_primary_q_from_items(raw_50_a, raw_50_a) == 50.0
    assert compute_primary_q_from_items(raw_100, raw_100) == 100.0
    assert compute_primary_q_from_items(raw_50_a, raw_50_b) == 50.0

    # Sin doble inversión: orientados pasados con items_already_oriented=True igualan a brutos con False
    ori_h = orient_ras7(raw_100)
    ori_m = orient_ras7(raw_25)
    assert compute_primary_q_from_items(ori_h, ori_m, items_already_oriented=True) == 53.125
    assert compute_primary_q_from_items(ori_h, ori_m, items_already_oriented=False) != 53.125

    # Exigir 7/7 ítems y rechazar valores fraccionarios sin truncarlos
    for bad in ([5, 5, 5, 1, 5, 5], [5, 5, 5, None, 5, 5, 1], [5, 5, 3.5, 1, 5, 5, 1]):
        with pytest.raises(ValueError):
            compute_primary_q_from_items(bad, raw_25, items_already_oriented=False)
        with pytest.raises(ValueError):
            compute_primary_q_from_items(bad, ori_m, items_already_oriented=True)
    with pytest.raises(ValueError):
        evaluate_weighted_composite([5, 5, 3.5, 5, 5, 5, 5], ori_m, [1 / 7] * 7, items_already_oriented=True)
