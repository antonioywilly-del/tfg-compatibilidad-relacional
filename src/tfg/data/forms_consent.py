"""Extract individual consent evidence from a versioned Google Forms batch."""

import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path


DECISION_TITLE = "¿Quieres participar voluntariamente en este estudio?"
YES = "Sí, quiero participar"
NO = "No, prefiero salir"
CONSENT_TITLE = "Consentimiento para el tratamiento de mis datos"
CONSENT_TEXT = (
    "He leído la información del estudio y consiento que la Universidad de Málaga "
    "trate mis datos para la investigación tabular descrita."
)
OUTPUT_FIELDS = ("response_id", "fecha_respuesta", "version_consentimiento", "consentimiento")


def _validate_form(form, manifest):
    for field in ("form_id", "notice_version", "decision_question_id", "consent_question_id"):
        value = manifest.get(field)
        if not isinstance(value, str) or not value.strip() or value != value.strip():
            raise ValueError(f"El manifiesto requiere un valor válido en {field}.")
    if form.get("formId") != manifest["form_id"]:
        raise ValueError("El formulario no corresponde al manifiesto.")

    items = form.get("items", [])
    questions = [item for item in items if "questionItem" in item]
    for id_field, title, kind, expected in (
        ("decision_question_id", DECISION_TITLE, "RADIO", [YES, NO]),
        ("consent_question_id", CONSENT_TITLE, "CHECKBOX", [CONSENT_TEXT]),
    ):
        matches = [
            item for item in questions
            if item["questionItem"]["question"].get("questionId") == manifest[id_field]
        ]
        if len(matches) != 1:
            raise ValueError(f"No se puede identificar de forma unívoca {id_field}.")
        item = matches[0]
        question = item["questionItem"]["question"]
        choice = question.get("choiceQuestion", {})
        options = choice.get("options", [])
        if (
            item.get("title") != title
            or question.get("required") is not True
            or choice.get("type") != kind
            or any(option.get("isOther") for option in options)
            or [option.get("value") for option in options] != expected
        ):
            raise ValueError(f"La configuración de {id_field} no coincide con la prevista.")
        if kind == "CHECKBOX":
            expected_version = f"Versión de la información: {manifest['notice_version']}"
            if item.get("description") != expected_version:
                raise ValueError("La versión mostrada junto a la casilla no coincide con el manifiesto.")


def _choices(answers, question_id):
    if question_id not in answers:
        return []
    answer = answers[question_id]
    if not isinstance(answer, dict) or answer.get("questionId") != question_id:
        return None
    text_answers = answer.get("textAnswers")
    if not isinstance(text_answers, dict):
        return None
    values = text_answers.get("answers", [])
    if not isinstance(values, list) or not all(isinstance(value, dict) for value in values):
        return None
    return [value.get("value") for value in values]


def _submission_time(response):
    stamp = response.get("createTime")
    if not isinstance(stamp, str) or "T" not in stamp:
        return None
    try:
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp if parsed.utcoffset() is not None else None


def consent_controls(form, batch, manifest):
    """Return affirmative submission controls and counts, without joining a pair."""
    _validate_form(form, manifest)
    if batch.get("nextPageToken") or not isinstance(batch.get("responses", []), list):
        raise ValueError("Se requiere un lote completo de respuestas, sin paginación pendiente.")

    responses = batch.get("responses", [])
    ids = Counter(
        response["responseId"] for response in responses
        if isinstance(response, dict) and isinstance(response.get("responseId"), str)
    )
    counts = dict.fromkeys(("afirmativo", "negativa", "indeterminado"), 0)
    controls = []
    for response in responses:
        if not isinstance(response, dict):
            counts["indeterminado"] += 1
            continue
        response_id = response.get("responseId")
        timestamp = _submission_time(response)
        answers = response.get("answers", {})
        if (
            not isinstance(response_id, str)
            or not response_id.strip()
            or ids[response_id] != 1
            or timestamp is None
            or response.get("lastSubmittedTime", timestamp) != timestamp
            or not isinstance(answers, dict)
        ):
            counts["indeterminado"] += 1
            continue

        decision = _choices(answers, manifest["decision_question_id"])
        checked = _choices(answers, manifest["consent_question_id"])
        if decision == [YES] and checked == [CONSENT_TEXT]:
            counts["afirmativo"] += 1
            controls.append({
                "response_id": response_id,
                "fecha_respuesta": timestamp,
                "version_consentimiento": manifest["notice_version"],
                "consentimiento": True,
            })
        elif decision == [NO] and checked == []:
            counts["negativa"] += 1
        else:
            counts["indeterminado"] += 1
    return controls, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--form", required=True, type=Path)
    parser.add_argument("--responses", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        form, batch, manifest = (
            json.loads(path.read_text(encoding="utf-8-sig"))
            for path in (args.form, args.responses, args.manifest)
        )
        if not all(isinstance(value, dict) for value in (form, batch, manifest)):
            raise ValueError("Los tres archivos de entrada deben contener objetos JSON.")
        controls, counts = consent_controls(form, batch, manifest)
        with args.output.open("x", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()
            writer.writerows({**row, "consentimiento": "true"} for row in controls)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        if type(error) is ValueError:
            parser.exit(2, f"No se ha podido importar el lote. {error}\n")
        parser.exit(2, "No se ha podido leer el lote o escribir una salida nueva.\n")
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
