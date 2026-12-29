"""Ingesta y vinculación H/M para exportaciones CSV de Google Forms A (contrato v0.2-hm).

Unifica la lógica de tools/qa_forms_pilot.py, tools/check_pilot_entry.py y v043:
- Valida las 81 cabeceras únicas de Forms A (docs/04_formulario_y_custodia/esquemas_piloto/PILOT_CSV_20261229.json;
  redacción variada adoptada como principal en DEC-071).
- Resuelve invitaciones mediante un registro privado externo `codigo -> (person_id, relationship_id, role_hm)`
  para parejas heterosexuales con roles binarios H (hombre) y M (mujer) (DEC-049, DEC-072),
  sin inferir jamás el rol H/M a partir del orden en el CSV y eliminando el código bruto de toda salida.
- Aplica doble evidencia de consentimiento (forms_consent.YES + CONSENT_TEXT), autorrespuesta individual,
  criterios de cribado (18+ inicio/ahora, España, mínimo 3 meses, ruptura <= 12 meses), calendario exacto
  (DEC-067), puntuación T0/T1 (sin imputación) y derivados T0 H/M.
- Deja q_sem = None y ras_valid = None en ingesta hasta habilitar M05_025 (DEC-073) tras cierre con el tutor.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import io
import json
from pathlib import Path
import re
from typing import Mapping, Sequence

from tfg.data.contract_hm import (
    CONTRACT_VERSION,
    ROLES_HM,
    WORKING_SITUATIONS,
    compute_hm_components,
    validate_hm_tables,
)
from tfg.data.forms_consent import CONSENT_TEXT, YES
from tfg.data.scoring import RAS7_ITEMS, score_ras7, score_t0_profile
from tfg.data.temporal import (
    FAIL,
    PASS,
    REVIEW,
    SATISFACTION_SCOPE,
    evaluate_individual_temporal,
    parse_span,
    spans_overlap,
)
from tfg.features.hm_derived import compute_hm_pair_features

FORM_VERSION = "PILOT_CSV_20261229"

INVITATION_CODE_RE = re.compile(r"[A-HJ-NP-Z2-9]{4}(?:-[A-HJ-NP-Z2-9]{4}){2}")

AGREEMENT_MAP: dict[str, int] = {
    f"{i} · {name}": i
    for i, name in enumerate(
        (
            "Totalmente en desacuerdo",
            "En desacuerdo",
            "Algo en desacuerdo",
            "Ni de acuerdo ni en desacuerdo",
            "Algo de acuerdo",
            "De acuerdo",
            "Totalmente de acuerdo",
        ),
        1,
    )
}
DISTANCE_MAP: dict[str, int] = {
    name: i
    for i, name in enumerate(
        (
            "Menos de 5 km (incluye vivir en la misma vivienda)",
            "Desde 5 km hasta menos de 20 km",
            "Desde 20 km hasta menos de 50 km",
            "Desde 50 km hasta menos de 150 km",
            "150 km o más",
        )
    )
}
T1_GATE_MAP: dict[str, str] = {
    "Sí, puedo valorarla en su conjunto": "valora",
    "No la recuerdo lo suficiente para valorarla": "sin_recuerdo",
    "Prefiero no valorar la relación": "omision",
}


@dataclass(frozen=True)
class FormsSpec:
    titles: dict[str, str]
    domains: dict[str, dict[str, str]]
    custom_questions: tuple[dict, ...]
    ras_spec: dict
    interests_map: dict[str, dict]
    interest_filter_map: dict[str, str]


@dataclass(frozen=True)
class IngestionBundle:
    contract_version: str
    tables: dict[str, list[dict]]
    components: dict[str, str]
    episode_statuses: dict[str, str]
    entry_statuses: list[str]
    warnings: tuple[str, ...]


def _default_docs_dir() -> Path:
    return Path(__file__).resolve().parents[3] / "docs" / "04_formulario_y_custodia" / "esquemas_piloto"


def load_forms_spec(docs_dir: str | Path | None = None) -> FormsSpec:
    base = Path(docs_dir) if docs_dir is not None else _default_docs_dir()
    meta = json.loads((base / f"{FORM_VERSION}.json").read_text(encoding="utf-8"))
    s09_s11 = json.loads((base / "PILOT_S09_S11_20261216.json").read_text(encoding="utf-8"))
    s12_s14 = json.loads((base / "PILOT_S12_S14_20261217.json").read_text(encoding="utf-8"))
    ras_spec = json.loads((base / "PILOT_S16_20261218.json").read_text(encoding="utf-8"))
    custom = tuple(s09_s11 + s12_s14)
    interests_map = next(q["opciones"] for q in custom if q.get("tipo") == "casillas_condicionales")
    interest_filter = next(q["opciones"] for q in custom if q.get("tipo") == "filtro")
    return FormsSpec(
        titles=meta["columnas"],
        domains=meta["dominios"],
        custom_questions=custom,
        ras_spec=ras_spec,
        interests_map=interests_map,
        interest_filter_map=interest_filter,
    )


def parse_forms_csv(raw_bytes: bytes, spec: FormsSpec | None = None) -> list[dict[str, str]]:
    """Lee un CSV exportado de Google Forms A exigiendo exactamente las 81 columnas únicas."""
    spec = spec or load_forms_spec()
    reader = csv.reader(io.StringIO(raw_bytes.decode("utf-8-sig"), newline=""), strict=True)
    headers = next(reader, [])
    by_title = {title: key for key, title in spec.titles.items()}
    if len(headers) != len(by_title) or set(headers) != set(by_title):
        raise ValueError("Cabecera repetida, ausente, añadida o modificada en exportación Forms A.")
    fields = [by_title[h] for h in headers]
    return [dict(zip(fields, row, strict=True)) for row in reader]


def _opt(value: str, mapping: Mapping[str, object], field_name: str):
    if not value:
        return None
    if value not in mapping:
        raise ValueError(f"Etiqueta desconocida en {field_name}: {value!r}")
    return mapping[value]


def _multiple(value: str, mapping: Mapping[str, object], field_name: str) -> list:
    if not value:
        return []
    parts = value.split(";")
    if not all(parts) or len(parts) != len(set(parts)):
        raise ValueError(f"Selección múltiple mal formada o duplicada en {field_name}: {value!r}")
    return [_opt(p, mapping, field_name) for p in parts]


def _parse_age(value: str, field_name: str) -> int | None:
    cleaned = value.strip()
    if not cleaned:
        return None
    if not re.fullmatch(r"[1-9][0-9]{1,2}", cleaned) or not (18 <= int(cleaned) <= 120):
        raise ValueError(f"Edad inválida en {field_name}: {value!r}")
    return int(cleaned)


def _parse_timestamp(raw: str) -> datetime:
    normalized = " ".join(raw.split())
    normalized = normalized.replace("p. m. CET", "PM +0100").replace("a. m. CET", "AM +0100")
    normalized = normalized.replace("p. m. CEST", "PM +0200").replace("a. m. CEST", "AM +0200")
    try:
        return datetime.strptime(normalized, "%Y/%m/%d %I:%M:%S %p %z")
    except ValueError:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None or dt.utcoffset() is None:
            raise ValueError(f"Marca temporal sin zona horaria: {raw!r}") from None
        return dt


def resolve_invitation(
    code: str,
    registry: Mapping[str, tuple[str, str, str]],
) -> tuple[str, str, str]:
    """Resuelve el código de invitación a (person_id, relationship_id, role_hm)."""
    if not isinstance(code, str) or not INVITATION_CODE_RE.fullmatch(code) or code not in registry:
        raise ValueError("Código de invitación no reconocido o mal formado.")
    person_id, relationship_id, role_hm = registry[code]
    if role_hm not in ROLES_HM:
        raise ValueError(f"Rol de custodia inválido (esperado H/M): {role_hm!r}")
    if not all(isinstance(v, str) and v.strip() for v in (person_id, relationship_id)):
        raise ValueError("Identificadores de custodia vacíos.")
    return person_id, relationship_id, role_hm


def parse_t0_row(
    row: Mapping[str, str],
    spec: FormsSpec,
    *,
    compute_scores: bool = True,
) -> tuple[dict[str, object], str]:
    """Transforma los campos T0 de una fila CSV en el diccionario de t0_persona."""
    edad_raw = row["edad"].strip()
    out: dict[str, object] = {
        "edad": None if edad_raw == "NR" else _parse_age(edad_raw, "edad")
    }
    if not row["situacion_laboral"]:
        raise ValueError("Falta filtro situacion_laboral.")
    for field, mapping in spec.domains.items():
        choices: dict[str, object] = {**mapping, "No lo recuerdo": None}
        if field == "situacion_laboral":
            choices["Prefiero no responder"] = None
        out[field] = _opt(row[field], choices, field)

    if out["situacion_laboral"] not in WORKING_SITUATIONS and row["sector_profesional"]:
        raise ValueError("sector_profesional residual cuando situacion_laboral no implica empleo.")

    for key in spec.titles:
        if key.startswith(("tipi_", "ecr12_")):
            out[key] = _opt(row[key], AGREEMENT_MAP, key)

    for q in spec.custom_questions:
        field = q.get("campo")
        if not field:
            continue
        if q["pregunta"] != spec.titles[field]:
            raise ValueError(f"Desajuste de enunciado en {field}.")
        raw_val = row[field]
        q_type = q.get("tipo")
        if q_type == "entero":
            out[field] = _parse_age(raw_val, field)
        elif q_type == "casillas":
            selected = _multiple(raw_val, q["opciones"], field)
            out[field] = selected if selected else None
        else:
            out[field] = _opt(raw_val, q["opciones"], field)

    lo, hi = out["preferencia_edad_min"], out["preferencia_edad_max"]
    if lo is not None and hi is not None and lo > hi:  # type: ignore[operator]
        raise ValueError(f"Rango de edad preferida invertido: {lo} > {hi}.")

    gate = _opt(row["filtro_intereses"], spec.interest_filter_map, "filtro_intereses")
    selected_interests = _multiple(row["intereses"], spec.interests_map, "intereses")
    if not gate or bool(selected_interests) != (gate == "seleccion"):
        raise ValueError("Contradicción entre filtro_intereses y casillas seleccionadas.")
    for item_meta in spec.interests_map.values():
        out[item_meta["campo"]] = (
            int(item_meta in selected_interests) if gate in ("seleccion", "ceros") else None
        )

    if compute_scores:
        scores, _ = score_t0_profile(out)
        out.update(scores)
    else:
        for s in ("big_five_e", "big_five_a", "big_five_c", "big_five_n", "big_five_o", "apego_ansiedad", "apego_evitacion"):
            out[s] = None
    return out, str(gate)


def parse_t1_row(row: Mapping[str, str], spec: FormsSpec) -> tuple[dict[str, object], str]:
    """Transforma los campos T1 (RAS-7) de una fila CSV conservando brutos sin imputar."""
    gate_text = row["valoracion_general"]
    if gate_text not in T1_GATE_MAP:
        raise ValueError(f"Ruta S15 no reconocida: {gate_text!r}")
    route = T1_GATE_MAP[gate_text]

    raw_items: dict[str, int | None] = {}
    ordered_vals: list[int | None] = []
    for item in spec.ras_spec["items"]:
        key = item["campo"]
        if route != "valora" and row[key]:
            raise ValueError(f"Respuesta RAS residual en {key} con ruta {route!r}.")
        val = _opt(row[key], {v: int(k) for k, v in item["opciones"].items()}, key)
        raw_items[key] = val
        ordered_vals.append(val)

    ras_result = score_ras7(route, ordered_vals)
    t1_record: dict[str, object] = {
        **raw_items,
        "satisfaccion_ras": ras_result.mean,
        "ras_valid": None,
    }
    return t1_record, route


def ingest_forms_rows(
    rows: Sequence[Mapping[str, str]],
    registry: Mapping[str, tuple[str, str, str]],
    *,
    form_version: str = "SIM-2026-12-19",
    consent_version: str = "TAB-2026-12-13-DRAFT",
    allow_draft_consent: bool = False,
    compute_derived: bool = True,
    tau: float = 2.0,
    alpha: float = 0.7,
    ritmo_control_only: bool = False,
    docs_dir: str | Path | None = None,
) -> IngestionBundle:
    """Ingesta filas CSV de Forms A, valida reglas v0.2-hm y enlaza episodios H/M."""
    if not rows:
        raise ValueError("Lote vacío.")
    if "DRAFT" in consent_version.upper() and not allow_draft_consent:
        raise ValueError(
            f"Versión de consentimiento provisional ({consent_version}) bloqueada para ingesta real; "
            "usar allow_draft_consent=True únicamente en ensayos sintéticos."
        )

    spec = load_forms_spec(docs_dir)
    used_codes: set[str] = set()
    parsed_entries: list[dict] = []

    for idx, row in enumerate(rows, 1):
        if row["participacion"] != YES or row["consentimiento"] != CONSENT_TEXT:
            raise ValueError(f"Fila {idx}: falta doble evidencia de consentimiento.")
        if row["respuesta_propia"] != "Sí, he respondido de forma individual":
            raise ValueError(f"Fila {idx}: declaración S17 de respuesta individual no afirmativa.")
        if row["referencia_confirmada"] != "Sí, puedo identificarla y es mi primera respuesta":
            raise ValueError(f"Fila {idx}: referencia S03 no confirmada.")

        code = row["codigo"].strip()
        if code in used_codes:
            raise ValueError(f"Fila {idx}: código de invitación repetido en el lote.")
        person_id, rel_id, role_hm = resolve_invitation(code, registry)
        used_codes.add(code)

        dt = _parse_timestamp(row["fecha_respuesta"])
        dia_local = dt.date().isoformat()
        inicio_decl = row["inicio_declarado"].strip()
        fin_decl = row["fin_declarado"].strip()
        state = _opt(
            row["estado_declarado"],
            {"Seguimos juntos": "vigente", "La relación ha terminado": "finalizada"},
            "estado_declarado",
        )
        if state is None:
            raise ValueError(f"Fila {idx}: estado_declarado vacío.")

        yn = {"Sí": True, "No": False}
        controls = {
            k: _opt(row[k], yn, k)
            for k in ("mayor_ahora", "mayor_inicio", "desde_espana", "minimo_3m", "maximo_12m")
        }
        required_flags = ["mayor_ahora", "mayor_inicio", "desde_espana", "minimo_3m"]
        if state == "finalizada":
            required_flags.append("maximo_12m")
        elif fin_decl or controls["maximo_12m"] is not None:
            raise ValueError(f"Fila {idx}: relación vigente con fecha de ruptura o filtro maximo_12m.")
        if any(controls[f] is not True for f in required_flags):
            raise ValueError(f"Fila {idx}: criterio de inclusión/cribado incumplido.")

        temp_check = evaluate_individual_temporal(
            {
                "state": state,
                "start": inicio_decl,
                "end": fin_decl or None,
                "response": dia_local,
            }
        )
        if temp_check["status"] == FAIL:
            raise ValueError(f"Fila {idx}: límites temporales 3/12 meses incumplidos.")
        if temp_check["status"] == REVIEW:
            raise ValueError(f"Fila {idx}: fechas inválidas o en revisión ({temp_check.get('reason', 'borderline')}).")

        dist_tramo = _opt(row["distancia_declarada"], {**DISTANCE_MAP, "No lo recuerdo": None}, "distancia_declarada")
        t0_profile, ruta_intereses = parse_t0_row(row, spec, compute_scores=True)
        t1_data, ruta_t1 = parse_t1_row(row, spec)

        parsed_entries.append(
            {
                "response_id": f"ENV-{rel_id}-{role_hm}-{person_id}",
                "relationship_id": rel_id,
                "person_id": person_id,
                "role_hm": role_hm,
                "fecha_respuesta": dt.isoformat(),
                "dia_local": dia_local,
                "estado_declarado": state,
                "inicio_declarado": inicio_decl,
                "fin_declarado": fin_decl or None,
                "inicio_precision": temp_check["start"]["precision"],
                "fin_precision": temp_check["endpoint"]["precision"] if state == "finalizada" else None,
                "distancia_declarada": dist_tramo,
                "controls": controls,
                "ruta_intereses": ruta_intereses,
                "ruta_t1": ruta_t1,
                "t0_profile": t0_profile,
                "t1_data": t1_data,
            }
        )

    # Orden determinista por (relationship_id, role_hm, person_id), independiente del orden del CSV.
    parsed_entries.sort(key=lambda e: (e["relationship_id"], e["role_hm"], e["person_id"]))

    by_rel: dict[str, list[dict]] = defaultdict(list)
    for item in parsed_entries:
        by_rel[item["relationship_id"]].append(item)

    # Control Q14: detectar pares no ordenados repetidos entre episodios completos.
    complete_pairs = Counter(
        frozenset(e["person_id"] for e in group)
        for group in by_rel.values()
        if len(group) == 2 and len({e["person_id"] for e in group}) == 2
    )

    tables: dict[str, list[dict]] = {
        "Entrada": [],
        "control_respuesta": [],
        "t0_persona": [],
        "t1_persona": [],
        "relaciones": [],
        "derivados_par": [],
    }
    episode_statuses: dict[str, str] = {}
    entry_statuses: list[str] = []
    warnings: list[str] = []

    for rel_id, group in sorted(by_rel.items()):
        if len(group) > 2:
            raise ValueError(f"Episodio {rel_id} tiene más de dos envíos.")
        roles = [e["role_hm"] for e in group]
        if len(roles) != len(set(roles)):
            raise ValueError(f"Episodio {rel_id} tiene roles H/M duplicados.")
        persons = {e["person_id"] for e in group}
        if len(persons) != len(group):
            raise ValueError(f"Episodio {rel_id} repite la misma persona en ambos envíos.")

        if len(group) == 1:
            ep_status = "falta_otro_miembro"
        elif complete_pairs[frozenset(persons)] > 1:
            raise ValueError(f"Par no ordenado repetido en varios episodios (Q14): {sorted(persons)}")
        else:
            eh, em = (group[0], group[1]) if group[0]["role_hm"] == "H" else (group[1], group[0])
            if eh["estado_declarado"] != em["estado_declarado"]:
                raise ValueError(f"Episodio {rel_id}: desacuerdo de estado vigente/finalizada.")
            if not spans_overlap(parse_span(eh["inicio_declarado"]), parse_span(em["inicio_declarado"])):
                raise ValueError(f"Episodio {rel_id}: fechas de inicio incompatibles.")
            if eh["estado_declarado"] == "finalizada" and not spans_overlap(
                parse_span(eh["fin_declarado"]), parse_span(em["fin_declarado"])
            ):
                raise ValueError(f"Episodio {rel_id}: fechas de ruptura incompatibles.")
            ep_status = "entrada_concordante"

        episode_statuses[rel_id] = ep_status

        for e in group:
            entry_statuses.append(ep_status)
            tables["Entrada"].append(
                {
                    "response_id": e["response_id"],
                    "version_formulario": form_version,
                    "version_consentimiento": consent_version,
                    "vigente_consentimiento": True,
                    "mayor_ahora": e["controls"]["mayor_ahora"],
                    "mayor_inicio": e["controls"]["mayor_inicio"],
                    "desde_espana": e["controls"]["desde_espana"],
                    "referencia_confirmada": True,
                    "inicio_declarado": e["inicio_declarado"],
                    "fin_declarado": e["fin_declarado"],
                    "minimo_3m": e["controls"]["minimo_3m"],
                    "maximo_12m": e["controls"]["maximo_12m"],
                    "dia_local": e["dia_local"],
                    "revision_entrada": ep_status,
                    "distancia_declarada": e["distancia_declarada"],
                    "ruta_intereses": e["ruta_intereses"],
                    "ruta_t1": e["ruta_t1"],
                }
            )
            tables["control_respuesta"].append(
                {
                    "relationship_id": rel_id,
                    "person_id": e["person_id"],
                    "role_hm": e["role_hm"],
                    "response_id": e["response_id"],
                    "consentimiento": True,
                    "respuesta_propia": True,
                    "fecha_respuesta": e["fecha_respuesta"],
                    "estado_declarado": e["estado_declarado"],
                    "estado_valido": None,
                }
            )
            tables["t0_persona"].append(
                {"relationship_id": rel_id, "person_id": e["person_id"], **e["t0_profile"]}
            )
            tables["t1_persona"].append(
                {"relationship_id": rel_id, "person_id": e["person_id"], **e["t1_data"]}
            )

        if ep_status == "entrada_concordante":
            eh, em = (group[0], group[1]) if group[0]["role_hm"] == "H" else (group[1], group[0])
            dh, dm = eh["distancia_declarada"], em["distancia_declarada"]
            if dh is not None and dm is not None and dh == dm:
                common_dist = dh
            else:
                common_dist = None
                if dh != dm:
                    warnings.append(f"{rel_id}:DIFERENCIA_DISTANCIA({dh},{dm})")
            tables["relaciones"].append(
                {
                    "relationship_id": rel_id,
                    "person_h_id": eh["person_id"],
                    "person_m_id": em["person_id"],
                    "inicio_precision": f"{eh['inicio_precision']}/{em['inicio_precision']}",
                    "fin_precision": (
                        f"{eh['fin_precision']}/{em['fin_precision']}"
                        if eh["estado_declarado"] == "finalizada"
                        else None
                    ),
                    "distancia_inicial_tramo": common_dist,
                    "duracion_observada_dias": None,
                    "ruptura_observada": int(eh["estado_declarado"] == "finalizada"),
                    "referente_satisfaccion": SATISFACTION_SCOPE,
                    "q_sem": None,
                }
            )
            if compute_derived:
                derived, _, _ = compute_hm_pair_features(
                    eh["t0_profile"],
                    em["t0_profile"],
                    distance_tramo_h=dh,
                    distance_tramo_m=dm,
                    common_distance_tramo=common_dist,
                    tau=tau,
                    alpha=alpha,
                    ritmo_control_only=ritmo_control_only,
                )
                tables["derivados_par"].append({"relationship_id": rel_id, **derived})

    validate_hm_tables(tables, allow_populated_q=False)
    components = compute_hm_components(tables["relaciones"])
    return IngestionBundle(
        contract_version=CONTRACT_VERSION,
        tables=tables,
        components=components,
        episode_statuses=episode_statuses,
        entry_statuses=entry_statuses,
        warnings=tuple(warnings),
    )


def ingest_forms_csv(
    raw_bytes: bytes,
    registry: Mapping[str, tuple[str, str, str]],
    **kwargs,
) -> IngestionBundle:
    """Conveniencia: parsea bytes CSV de Forms A e ingesta el lote completo."""
    spec = load_forms_spec(kwargs.get("docs_dir"))
    rows = parse_forms_csv(raw_bytes, spec=spec)
    return ingest_forms_rows(rows, registry, **kwargs)
