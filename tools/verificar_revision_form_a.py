"""Verifica una captura estructural TEST v1.2 frente al manifiesto histórico v1.1.

No consulta Google, no lee respuestas, no escribe archivos ni autoriza producción.
Los saltos al final de las secciones requieren además una comprobación en la interfaz.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tfg.data import forms_manifest  # noqa: E402


def cargar(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def contrastar(actual: dict, historico: dict, esperado: dict) -> list[str]:
    """Contrasta las 80 preguntas, sus ubicaciones, opciones y todos los saltos."""
    errores = []
    if actual["spec_version"] != esperado["spec_version"]:
        errores.append("Versión de especificación incorrecta")
    if len(actual["sections"]) != 27 or len(actual["questions"]) != 80:
        return errores + ["Se requieren exactamente 27 pantallas y 80 preguntas"]
    secciones = actual["sections"]
    viejas = historico["sections"]
    if [x["index"] for x in secciones] != list(range(1, 28)):
        return errores + ["Índices de pantallas incorrectos"]
    orden = [*range(24), 26, 25, 24]  # 24 iniciales intactas; 27,26,25 históricas.
    mapa_indices = {s["section_id"]: s["index"] for s in secciones}
    antiguas_indices = {s["section_id"]: s["index"] for s in viejas}
    if len(mapa_indices) != 27:
        return errores + ["IDs de sección duplicados"]
    claves = actual["question_id_to_variable"]
    claves_ant = historico["question_id_to_variable"]
    misma_instancia = actual["form_id"] == historico["form_id"]
    for sec, i in zip(secciones, orden):
        original = viejas[i]
        if (sec["title"] or "").casefold() != (original["title"] or "").casefold():
            errores.append(f"Pantalla {sec['index']}: título u orden inesperado")
        if misma_instancia and sec["section_id"] != original["section_id"]:
            errores.append(f"Pantalla {sec['index']}: ID de la misma instancia cambió")
        if [claves[x] for x in sec["question_ids"]] != [claves_ant[x] for x in original["question_ids"]]:
            errores.append(f"Pantalla {sec['index']}: preguntas movidas o reordenadas")
    if set(actual["question_ids"]) != set(historico["question_ids"]):
        return errores + ["Variables de preguntas distintas"]
    if misma_instancia and actual["question_ids"] != historico["question_ids"]:
        errores.append("Cambió algún questionId de la misma instancia de Forms")
    for var, qid in actual["question_ids"].items():
        presente = actual["questions"][qid]
        previo = historico["questions"][historico["question_ids"][var]]
        titulo = esperado["preguntas_modificadas"].get(var, {}).get("titulo_esperado", previo["title"])
        if presente["title"] != titulo:
            errores.append(f"{previo['codigo']}: enunciado distinto del previsto")
        for campo in ("codigo", "variable", "question_type", "required", "shuffle", "options", "scale"):
            if presente[campo] != previo[campo]:
                errores.append(f"{previo['codigo']}: cambio no acordado de {campo}")

    def rutas(man, indices):
        resultado = {}
        for qid, opciones in man["conditional_jumps"].items():
            var = man["question_id_to_variable"][qid]
            origen = indices[man["questions"][qid]["section_id"]]
            resultado[var] = {}
            for opcion, salto in opciones.items():
                dest = salto["go_to_section_id"]
                accion = salto["go_to_action"]
                if dest and not accion:
                    resultado[var][opcion] = indices[dest]
                elif accion == "NEXT_SECTION" and not dest:
                    resultado[var][opcion] = origen + 1
                else:
                    # No convertir SUBMIT_FORM/RESTART_FORM en un salto permitido.
                    resultado[var][opcion] = (accion, dest)
        return resultado

    nuevas = rutas(actual, mapa_indices)
    antiguas = rutas(historico, antiguas_indices)
    for var, opciones in antiguas.items():
        for opcion, destino in opciones.items():
            opciones[opcion] = {25: 27, 27: 25}.get(destino, destino)
    for var in sorted(set(nuevas) | set(antiguas)):
        if nuevas.get(var) != antiguas.get(var):
            errores.append(f"{var}: destinos condicionales distintos del diseño; esperado {antiguas.get(var)}")
    return errores


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifiesto", type=Path, required=True)
    ap.add_argument("--estructura", type=Path, required=True, help="JSON de forms.get, sin respuestas")
    args = ap.parse_args()
    try:
        actual = cargar(args.manifiesto)
        bruto = cargar(args.estructura)
        if actual.get("entorno") != "TEST" or "responses" in bruto:
            raise ValueError("Solo se admite estructura de TEST, sin lotes de respuestas")
        comprobacion = forms_manifest.verificar_formulario_contra_manifiesto(bruto, actual, entorno_esperado="TEST")
        if not comprobacion.valido:
            print("FALLO: manifiesto no coincide con la captura o registro TEST.")
            for dif in comprobacion.diferencias:
                print(f"{dif.codigo}: {dif.elemento}")
            return 2
        anterior = cargar(ROOT / "configs/manifiesto_form_a_test_api_v2.json")
        previsto = cargar(ROOT / "configs/pend01_form_a_test_estructura_esperada.json")
        errores = contrastar(actual, anterior, previsto)
        if errores:
            print("FALLO: estructura distinta del diseño v1.2:")
            print("\n".join(errores))
            return 2
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"FALLO: estructura no verificable ({type(exc).__name__}).")
        return 2
    print("ESTRUCTURA API OK: 27 pantallas, 80 preguntas, 409 opciones y saltos condicionales previstos.")
    print("PENDIENTE UI: retorno de Salida/Consulta, cierre sin enviar, textos y ajustes.")
    print("No se acredita ratificación institucional ni autorización de producción.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
