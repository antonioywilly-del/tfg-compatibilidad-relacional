"""Verificación automatizada de coherencia para la especificación P2.01 del Formulario A.

Comprueba que FORMULARIO_A_SPEC_V1.json coincide al 100 % con los esquemas piloto,
forms_consent, forms_hm, contract_hm, scoring y matriz_hm (sin deriva entre Forms,
metodología y Python).
"""
from __future__ import annotations

import json
from pathlib import Path
import re

from tfg.data import contract_hm, forms_consent, forms_hm, scoring
from tfg.evaluation import matriz_hm

DOCS_PILOTO = Path(__file__).resolve().parents[1] / "docs" / "04_formulario_y_custodia" / "esquemas_piloto"
SPEC_PATH = DOCS_PILOTO / "FORMULARIO_A_SPEC_V1.json"


def _load_spec() -> dict:
    return json.loads(SPEC_PATH.read_text(encoding="utf-8"))


def test_especificacion_v1_estructura_y_recuentos():
    doc = _load_spec()
    assert doc["spec_id"] == "FORM-A-P2.01-v1.2"
    assert doc["contrato_datos"] == contract_hm.CONTRACT_VERSION
    assert doc["participantes_reales"] == 0
    assert len(doc["pantallas"]) == 27
    assert len(doc["preguntas"]) == 80
    assert doc["resumen_metricas"]["opciones_totales"] == 409
    assert sum(q["num_opciones"] for q in doc["preguntas"]) == 409
    assert doc["resumen_metricas"]["columnas_X_e3"] == len(matriz_hm.X_COLUMNAS) == 49
    assert doc["resumen_metricas"]["predictores_derivados_base_e3"] == len(matriz_hm.BASE) == 29

    # Todas las preguntas A01..A80 presentes y cubiertas por exactamente una pantalla
    codigos = [q["codigo"] for q in doc["preguntas"]]
    assert codigos == [f"A{i:02d}" for i in range(1, 81)]
    en_pantallas = [c for p in doc["pantallas"] for c in p["preguntas"]]
    assert en_pantallas == codigos


def test_correspondencia_literal_con_pilot_csv_y_forms_hm():
    doc = _load_spec()
    forms_spec = forms_hm.load_forms_spec()
    by_key = {q["clave_piloto"]: q for q in doc["preguntas"]}

    assert set(by_key) == set(forms_spec.titles) - {"fecha_respuesta"}
    assert doc["metadato_sistema"]["cabecera_csv"] == forms_spec.titles["fecha_respuesta"]

    for clave, q in by_key.items():
        assert q["enunciado_forms"] == forms_spec.titles[clave], f"Desajuste de título en {clave}"
        # Ninguna etiqueta de opción puede contener ';' (separador en CSV / forms_api)
        if isinstance(q["opciones"], dict):
            for etiqueta in q["opciones"]:
                assert ";" not in etiqueta, f"Carácter ';' prohibido en opción de {clave}: {etiqueta!r}"


def test_consentimiento_y_ras7_coherentes_con_codigo():
    doc = _load_spec()
    by_key = {q["clave_piloto"]: q for q in doc["preguntas"]}

    # Doble evidencia de consentimiento alineada con forms_consent.py
    assert list(by_key["participacion"]["opciones"]) == [forms_consent.YES, forms_consent.NO]
    assert list(by_key["consentimiento"]["opciones"]) == [forms_consent.CONSENT_TEXT]
    assert by_key["participacion"]["obligatoria_forms"] == "Sí"
    assert by_key["consentimiento"]["obligatoria_forms"] == "Sí"

    # RAS-7 de 7 ítems, escala 1..5, inversión única en ítems 4 y 7, sin ventana de 30 días
    forms_spec = forms_hm.load_forms_spec()
    assert forms_spec.ras_spec["referente_satisfaccion"] == "relacion_completa"
    for idx, item in enumerate(forms_spec.ras_spec["items"], start=1):
        campo = f"ras7_{idx:02d}"
        q = by_key[campo]
        assert q["enunciado_forms"] == item["pregunta"]
        assert q["opciones"] == {v: int(k) for k, v in item["opciones"].items()}
        assert "30 días" not in q["enunciado_forms"].lower()
        if idx in scoring.RAS7_REVERSE_ITEMS:
            assert "INVERSO" in q["regla"]
        else:
            assert "directo" in q["regla"].lower()


def test_dominios_y_campos_t0_coherentes_con_contract_hm():
    doc = _load_spec()
    by_key = {q["clave_piloto"]: q for q in doc["preguntas"]}
    forms_spec = forms_hm.load_forms_spec()

    # Cobertura exacta de los 69 campos brutos de t0_persona
    t0_brutos_spec: set[str] = set()
    for q in doc["preguntas"]:
        if q["tabla_destino"] == "t0_persona":
            var = q["variable_destino"]
            if isinstance(var, list):
                t0_brutos_spec.update(var)
            else:
                t0_brutos_spec.add(var)
    t0_brutos_code = set(contract_hm.HM_PERSON_FIELDS) - set(scoring.T0_SCORE_NAMES)
    assert t0_brutos_spec == t0_brutos_code
    assert len(t0_brutos_spec) == 69

    # Patrones regex de edad y código coherentes con el contrato
    code_re = re.compile(by_key["codigo"]["patron_forms"])
    assert code_re.fullmatch("ABCD-2345-WXYZ")
    assert not code_re.fullmatch("0000-1111-IIII")

    age_re = re.compile(by_key["edad"]["patron_forms"])
    assert age_re.fullmatch("18") and age_re.fullmatch("120") and age_re.fullmatch("NR")
    assert not age_re.fullmatch("17") and not age_re.fullmatch("121")

    pref_min_re = re.compile(by_key["preferencia_edad_min"]["patron_forms"])
    assert pref_min_re.fullmatch("18") and pref_min_re.fullmatch("99") and pref_min_re.fullmatch("120")
    assert not pref_min_re.fullmatch("NR") and not pref_min_re.fullmatch("17") and not pref_min_re.fullmatch("121")
    for q_custom in forms_spec.custom_questions:
        if q_custom.get("campo") in ("preferencia_edad_min", "preferencia_edad_max"):
            assert q_custom["patron"] == by_key[q_custom["campo"]]["patron_forms"]

    # 13 intereses exactos incluyendo mascotas
    assert by_key["intereses"]["variable_destino"] == list(contract_hm.INTEREST_FIELDS_HM)
    assert "interes_mascotas" in by_key["intereses"]["variable_destino"]

    # Dominios de contexto y banco propio coinciden con forms_hm
    for field, mapping in forms_spec.domains.items():
        for label, code in mapping.items():
            assert by_key[field]["opciones"][label] == code
        assert by_key[field]["opciones"]["No lo recuerdo"] is None

    for q_custom in forms_spec.custom_questions:
        campo = q_custom.get("campo")
        if campo and "opciones" in q_custom:
            assert by_key[campo]["opciones"] == q_custom["opciones"]

    # Decisiones pendientes del tutor/institución identificadas y nunca bloqueando P2 TEST ni dadas por aprobadas
    pendientes = doc["decisiones_pendientes_tutor_institucion"]
    assert len(pendientes) >= 6
    assert all(p["bloquea_recogida_real"] is True for p in pendientes)
    assert all(p["bloquea_p2_test"] is False for p in pendientes)


def test_pend01_preserva_snapshot_historico_y_versiona_nuevo():
    anterior = json.loads((DOCS_PILOTO / "PILOT_CSV_20261219.json").read_text(encoding="utf-8"))
    actual = json.loads((DOCS_PILOTO / "PILOT_CSV_20261229.json").read_text(encoding="utf-8"))
    assert anterior["sha256_csv"] and actual["sha256_csv"] is None
    assert forms_hm.FORM_VERSION == "PILOT_CSV_20261229"
    diferencias = {k for k in anterior["columnas"] if anterior["columnas"][k] != actual["columnas"][k]}
    assert diferencias == {"tipi_02", "tipi_03", "tipi_05", "tipi_07", "tipi_10"}
    assert anterior["dominios"] == actual["dominios"]
    assert anterior["tablas"] == actual["tablas"]
    assert forms_hm.load_forms_spec().titles == actual["columnas"]
