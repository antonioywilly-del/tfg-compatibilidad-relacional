from copy import deepcopy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verificar_revision_form_a", ROOT / "tools/verificar_revision_form_a.py")
ver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ver)


def _estructura():
    old = ver.cargar(ROOT / "configs/manifiesto_form_a_test_api_v2.json")
    expected = ver.cargar(ROOT / "configs/pend01_form_a_test_estructura_esperada.json")
    new = deepcopy(old)  # Simulación local, NO manifiesto operativo.
    new["spec_version"] = expected["spec_version"]
    new["sections"][-3:] = [new["sections"][26], new["sections"][25], new["sections"][24]]
    for i, sec in enumerate(new["sections"], 1):
        sec["index"] = i
    for var, q in expected["preguntas_modificadas"].items():
        new["questions"][new["question_ids"][var]]["title"] = q["titulo_esperado"]
    a80 = new["question_ids"]["respuesta_propia"]
    new["conditional_jumps"][a80]["Sí, he respondido de forma individual"] = {
        "go_to_section_id": new["sections"][-1]["section_id"], "go_to_action": None,
    }
    return old, expected, new


def test_orden_y_saltos_correctos():
    old, expected, new = _estructura()
    assert ver.contrastar(new, old, expected) == []


def test_a80_siguiente_en_vez_de_salto_directo_se_rechaza():
    old, expected, new = _estructura()
    new["conditional_jumps"][new["question_ids"]["respuesta_propia"]]["Sí, he respondido de forma individual"] = {
        "go_to_action": "NEXT_SECTION", "go_to_section_id": None
    }
    assert any("respuesta_propia" in e for e in ver.contrastar(new, old, expected))


def test_salida_no_puede_enviar():
    old, expected, new = _estructura()
    new["conditional_jumps"][new["question_ids"]["participacion"]]["No, prefiero salir"] = {
        "go_to_action": "SUBMIT_FORM", "go_to_section_id": None
    }
    assert any("participacion" in e for e in ver.contrastar(new, old, expected))


def test_especificacion_pendientes_y_orden():
    d = ver.cargar(ROOT / "docs/04_formulario_y_custodia/esquemas_piloto/FORMULARIO_A_SPEC_V1.json")
    assert [s["codigo"] for s in d["pantallas"][-3:]] == ["SALIDA", "CONSULTA", "S19"]
    assert all(s["continuacion_por_defecto"].startswith("Pantalla 1") for s in d["pantallas"][-3:-1])
    q = {p["codigo"]: p for p in d["preguntas"]}
    assert q["A01"]["navegacion"]["No, prefiero salir"].startswith("Pantalla 25")
    assert q["A80"]["navegacion"]["Sí, he respondido de forma individual"].startswith("Pantalla 27")
    assert "A05b" not in q
    assert all(p["bloquea_recogida_real"] for p in d["decisiones_pendientes_tutor_institucion"])
