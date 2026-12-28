"""Lectura de una fuente inyectada de Forms A. Exclusivamente para TEST sin red."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
import time
from zoneinfo import ZoneInfo

from . import forms_consent, forms_hm


def _validar(ok):
    if not ok:
        raise ValueError("Estructura de Forms TEST no válida")


def _texto(valor):
    return isinstance(valor, str) and 0 < len(valor) <= 1024 and valor == valor.strip()


def _sello(texto):
    """Normalización RFC 3339. La clave temporal no pierde los últimos tres decimales."""
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(Z|[+-]\d\d:\d\d)", texto)
    _validar(m)
    instante = datetime.fromisoformat(m[1] + m[3]).astimezone(timezone.utc)
    ns = int((m[2] or "").ljust(9, "0"))
    valor = int(instante.timestamp()) * 1_000_000_000 + ns
    _validar(0 < valor <= time.time_ns())
    return valor, instante.replace(microsecond=ns // 1000)


def _preguntas(form):
    """Una pregunta por fila en rejillas. Nunca usar itemId ni el índice de la columna."""
    titulos = {}
    for item in form["items"]:
        if "questionItem" in item:
            preguntas = [(item["questionItem"]["question"]["questionId"], item["title"])]
        elif "questionGroupItem" in item:
            preguntas = [(q["questionId"], q["rowQuestion"]["title"])
                         for q in item["questionGroupItem"]["questions"]]
        else:
            continue
        for identificador, titulo in preguntas:
            _validar(_texto(identificador) and identificador not in titulos)
            titulos[identificador] = titulo
    return titulos


def _contrato(form, manifest, spec):
    _validar(manifest["entorno"] == "TEST" and manifest["perfil"] == "GIT")
    _validar(re.fullmatch(r"TEST-[A-Za-z0-9_-]{1,80}", manifest["form_id"]))
    _validar(re.fullmatch(r"TEST-[A-Za-z0-9._-]{1,40}", manifest["notice_version"]))
    forms_consent.consent_controls(form, {"responses": []}, manifest)
    ids = manifest["question_ids"]
    _validar(len(spec.titles) == 81 and set(ids) == set(spec.titles) - {"fecha_respuesta"})
    _validar(len(set(ids.values())) == len(ids))
    _validar(ids["participacion"] == manifest["decision_question_id"])
    _validar(ids["consentimiento"] == manifest["consent_question_id"])
    _validar(_preguntas(form) == {qid: spec.titles[k] for k, qid in ids.items()})
    _validar(manifest["timezone"] in ("Europe/Madrid", "Atlantic/Canary", "UTC"))
    return timezone.utc if manifest["timezone"] == "UTC" else ZoneInfo(manifest["timezone"])


def _paginas(listar, form_id):
    token, vistos = None, set()
    for _ in range(10000):
        params = {"formId": form_id, "pageSize": 100}
        if token is not None:
            params["pageToken"] = token
        pagina = listar(**params)
        _validar(isinstance(pagina, dict))
        _validar(set(pagina) <= {"formId", "responses", "nextPageToken"})
        _validar(pagina.get("formId", form_id) == form_id)
        respuestas = pagina.get("responses", [])
        _validar(isinstance(respuestas, list))
        for resp in respuestas:
            _validar(isinstance(resp, dict) and resp.get("formId", form_id) == form_id)
            yield resp
        token = pagina.get("nextPageToken", "")
        if token == "":
            return
        _validar(_texto(token) and token not in vistos)
        vistos.add(token)
    raise ValueError("Paginación incompleta")


def _fila(answers, ids, multiples, fecha):
    _validar(isinstance(answers, dict) and set(answers) <= set(ids.values()))
    fila = {"fecha_respuesta": fecha.isoformat()}
    for campo, qid in ids.items():
        fila[campo] = ""
        if qid not in answers:
            continue
        obj = answers[qid]
        _validar(obj["questionId"] == qid and "fileUploadAnswers" not in obj)
        opciones = obj["textAnswers"]["answers"]
        _validar(isinstance(opciones, list) and opciones)
        valores = [o["value"] for o in opciones]
        _validar(all(_texto(v) and ";" not in v for v in valores))
        _validar(len(valores) == len(set(valores)) and (len(valores) == 1 or campo in multiples))
        fila[campo] = ";".join(sorted(valores))
    return fila


@dataclass(frozen=True, repr=False)
class Revision:
    nativa: str
    creada: int
    enviada: int
    fecha: datetime
    control: str
    fila: dict | None


def _leer_test(form, manifest, listar):
    """Uso interno. El llamador debe sanear excepciones y no registrar revisiones."""
    spec = forms_hm.load_forms_spec()
    zona = _contrato(form, manifest, spec)
    multiples = {"intereses"} | {q["campo"] for q in spec.custom_questions if q.get("tipo") == "casillas"}
    for resp in _paginas(listar, manifest["form_id"]):
        rid = resp["responseId"]
        _validar(_texto(rid))
        creacion, _ = _sello(resp["createTime"])
        envio, fecha = _sello(resp["lastSubmittedTime"])
        _validar(creacion <= envio)
        # Dos representaciones RFC 3339 equivalentes no son una edición.
        normal = resp if creacion != envio else {**resp, "lastSubmittedTime": resp["createTime"]}
        controles, cuenta = forms_consent.consent_controls(form, {"responses": [normal]}, manifest)
        fila = None
        if creacion != envio:
            # El contrato de consentimiento no certifica ediciones. No reutilizar el sí anterior.
            control = "EDICION"
        elif not controles:
            control = "NEGATIVA" if cuenta["negativa"] else "SIN_EVIDENCIA"
        else:
            control = "POSITIVA"
            try:
                fila = _fila(resp["answers"], manifest["question_ids"], multiples, fecha.astimezone(zona))
            except (TypeError, AttributeError, KeyError, ValueError):
                control = "FORMATO"
        yield Revision(rid, creacion, envio, fecha, control, fila)
