"""Casos ficticios de DEC-067. La elegibilidad no puntúa la satisfacción."""
import json
from pathlib import Path

import pytest

from tfg.data.schema import FIELDS, validate
from tfg.data.synthetic import generate
from tools.verify_f1_20_temporal_rules import FAIL, PASS, REVIEW, member, pair


def test_vigente_sin_tarjeta_y_fechas_distintas():
    a = member("current", start="2026-01-31", response="2026-04-30")
    b = dict(a, response="2026-05-04")
    result = pair(a, b)
    assert result["eligibility_cut_status"] == PASS
    assert [r["endpoint"]["lo"] for r in result["individual"]] == [a["response"], b["response"]]
    assert all("candidate_window" not in r for r in result["individual"])
    assert pair(dict(a, response="2026-04-29"), b)["eligibility_cut_status"] == FAIL


def test_ruptura_aproximada_y_limites_por_persona():
    a = member(start="2024-06", end="2025-11", response="2026-10-25")
    assert pair(a, a)["eligibility_cut_status"] == PASS
    assert pair(a, dict(a, response="2026-11-15"))["eligibility_cut_status"] == REVIEW
    assert pair(a, dict(a, response="2026-12-01"))["eligibility_cut_status"] == FAIL
    assert pair(a, dict(a, episode_id="otro"))["eligibility_cut_status"] == REVIEW


def test_referente_global_fuera_de_predictores():
    rows = generate(30, 42)
    validate(rows)
    assert FIELDS["referente_satisfaccion"].role == "T1_VALIDATION"
    assert {row["referente_satisfaccion"] for row in rows} == {"relacion_completa"}
    for previous in ("actual", "ultimo_mes_pre_ruptura"):
        with pytest.raises(ValueError):
            validate([dict(rows[0], referente_satisfaccion=previous)])


def test_diccionario_de_s16():
    root = Path(__file__).resolve().parents[1]
    spec = json.loads((root / "docs/04_formulario_y_custodia/esquemas_piloto/PILOT_S16_20261218.json").read_text(encoding="utf-8"))
    csv_spec = json.loads((root / "docs/04_formulario_y_custodia/esquemas_piloto/PILOT_CSV_20261219.json").read_text(encoding="utf-8"))
    assert "DEC-071" in spec["decisiones"]
    assert spec["referente_satisfaccion"] == "relacion_completa"
    assert spec["blanco"] is None and spec["predictor"] is False
    items = spec["items"]
    assert [x["campo"] for x in items] == [f"ras7_{i:02d}" for i in range(1, 8)]
    assert [x["campo"] for x in items if x["invertir_en_analisis"]] == ["ras7_04", "ras7_07"]
    for item in items:
        assert item["pregunta"] == csv_spec["columnas"][item["campo"]]
        assert list(item["opciones"]) == list("12345")
        for value, label in item["opciones"].items():
            assert value == label.split(" · ")[0]
