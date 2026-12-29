"""Lectura de una fuente inyectada de Forms A. Exclusivamente para TEST sin red."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
import time
from zoneinfo import ZoneInfo

from . import forms_consent, forms_hm, forms_manifest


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


def _contrato(form, manifest, spec, *, entorno_esperado: str | None = None):
    entorno_man = manifest.get("entorno")
    _validar(entorno_man in ("TEST", "PREPRODUCCION") and manifest.get("perfil") == "GIT")
    if entorno_esperado is not None:
        _validar(entorno_man == entorno_esperado)
    patron_aviso = r"TEST-[A-Za-z0-9._-]{1,40}" if entorno_man == "TEST" else r"PREPROD-[A-Za-z0-9._-]{1,40}"
    _validar(re.fullmatch(patron_aviso, manifest["notice_version"]))
    _validar(manifest["timezone"] in ("Europe/Madrid", "Atlantic/Canary", "UTC"))
    # P2.03 / P3-A: valida formId autorizado exclusivamente para el entorno del manifiesto.
    forms_manifest.validar_form_id_entorno(
        manifest["form_id"],
        entorno=entorno_man,
        notice_version=manifest["notice_version"],
        timezone_str=manifest["timezone"],
    )
    forms_consent.consent_controls(form, {"responses": []}, manifest)
    ids = manifest["question_ids"]
    _validar(len(spec.titles) == 81 and set(ids) == set(spec.titles) - {"fecha_respuesta"})
    _validar(len(set(ids.values())) == len(ids))
    _validar(ids["participacion"] == manifest["decision_question_id"])
    _validar(ids["consentimiento"] == manifest["consent_question_id"])
    _validar(_preguntas(form) == {qid: spec.titles[k] for k, qid in ids.items()})
    if forms_manifest.es_manifiesto_v2(manifest):
        verif = forms_manifest.verificar_formulario_contra_manifiesto(
            form,
            manifest,
            entorno_esperado=entorno_man,
        )
        _validar(verif.valido)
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


CAMPOS_TEXTO_LIBRE = frozenset({
    "codigo",
    "inicio_declarado",
    "fin_declarado",
    "edad",
    "preferencia_edad_min",
    "preferencia_edad_max",
})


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
        if campo in CAMPOS_TEXTO_LIBRE:
            _validar(all(isinstance(v, str) for v in valores))
            valores = [v.strip() for v in valores]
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


_MS_STAMP_RE = re.compile(r"\.\d{3}(?:Z|[+-]\d\d:\d\d)$")


def _es_edicion_por_sello(create_raw: str, creacion_ns: int, envio_ns: int) -> bool:
    """Distingue una edición real del truncamiento a milisegundos de `createTime` en Google Forms API v1.

    En envíos nuevos sin editar, Google Forms API devuelve `createTime` truncado a milisegundos
    (p. ej. `...04.007Z`) y `lastSubmittedTime` en microsegundos (`...04.007519Z`) del mismo instante.
    """
    if creacion_ns == envio_ns:
        return False
    if (
        _MS_STAMP_RE.search(create_raw) is not None
        and creacion_ns % 1_000_000 == 0
        and (creacion_ns // 1_000_000) == (envio_ns // 1_000_000)
    ):
        return False
    return True


def _leer_test(form, manifest, listar, *, entorno_esperado: str | None = None):
    """Uso interno. El llamador debe sanear excepciones y no registrar revisiones."""
    spec = forms_hm.load_forms_spec()
    zona = _contrato(form, manifest, spec, entorno_esperado=entorno_esperado)
    multiples = {"intereses"} | {q["campo"] for q in spec.custom_questions if q.get("tipo") == "casillas"}
    for resp in _paginas(listar, manifest["form_id"]):
        rid = resp["responseId"]
        _validar(_texto(rid))
        creacion, _ = _sello(resp["createTime"])
        envio, fecha = _sello(resp["lastSubmittedTime"])
        _validar(creacion <= envio)
        es_edicion = _es_edicion_por_sello(resp["createTime"], creacion, envio)
        # Dos representaciones RFC 3339 equivalentes (incl. truncamiento ms/us de Google) no son una edición.
        normal = resp if es_edicion else {**resp, "lastSubmittedTime": resp["createTime"]}
        controles, cuenta = forms_consent.consent_controls(form, {"responses": [normal]}, manifest)
        fila = None
        if es_edicion:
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
