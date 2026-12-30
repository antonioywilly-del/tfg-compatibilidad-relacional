"""Congelación y verificación estructural del manifiesto de Google Forms A (P2.03).

Principios de diseño:
- Python identifica cada pregunta por su `questionId` nativo de Google Forms API, nunca por
  posición ni únicamente por el texto visible.
- El manifiesto v2.0 congela: `formId` auténtico, versión de contrato/especificación/aviso,
  mapa biyectivo `questionId <-> variable`, tipo de pregunta, obligatoriedad, opciones admitidas,
  secciones, saltos condicionales, huella SHA-256 normalizada y metadatos de revisión.
- En entorno `TEST`, admite tanto `formId` simulados (`TEST-*`) como `formId` auténticos de
  Google vinculados explícitamente en `configs/forms_test_registry.json`, bloqueando siempre
  las instancias reservadas a producción o archivo histórico.
- Cualquier modificación no autorizada de escala, opción, obligatoriedad, tipo, título, sección
  o salto condicional bloquea la verificación y la recepción.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any, Mapping

from . import contract_hm, forms_consent, forms_hm

MANIFEST_VERSION = "2.0"
SPEC_VERSION = "FORM-A-P2.01-v1.2"
ZONAS_HORARIAS_VALIDAS = ("Europe/Madrid", "Atlantic/Canary", "UTC")
_SIMULATED_FORM_ID_RE = re.compile(r"TEST-[A-Za-z0-9_-]{1,80}")
_SIMULATED_PREPROD_FORM_ID_RE = re.compile(r"PREPROD-[A-Za-z0-9_-]{1,80}")
_REAL_FORM_ID_RE = re.compile(r"[A-Za-z0-9_-]{10,120}")
_NOTICE_TEST_RE = re.compile(r"TEST-[A-Za-z0-9._-]{1,40}")
_NOTICE_PREPROD_RE = re.compile(r"PREPROD-[A-Za-z0-9._-]{1,40}")
_NOTICE_PROD_RE = re.compile(r"PROD-[A-Za-z0-9._-]{1,40}")
_NOTICE_RE_POR_ENTORNO = {
    "TEST": _NOTICE_TEST_RE,
    "PREPRODUCCION": _NOTICE_PREPROD_RE,
    "PRODUCCION": _NOTICE_PROD_RE,
}

_REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_REGISTRY_PATH = _REPO_ROOT / "configs" / "forms_test_registry.json"
DEFAULT_ENV_REGISTRY_PATH = _REPO_ROOT / "configs" / "entornos_forms_registry.json"
DEFAULT_SPEC_JSON_PATH = (
    _REPO_ROOT / "docs" / "04_formulario_y_custodia" / "esquemas_piloto" / "FORMULARIO_A_SPEC_V1.json"
)


@dataclass(frozen=True)
class DiferenciaEstructura:
    codigo: str
    elemento: str
    detalle: str
    esperado: Any = None
    observado: Any = None


@dataclass(frozen=True)
class ResultadoVerificacion:
    valido: bool
    form_id: str
    notice_version: str
    estado_registro: str
    huella_esperada: str | None
    huella_observada: str | None
    diferencias: tuple[DiferenciaEstructura, ...]
    resumen: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "valido": self.valido,
            "form_id": self.form_id,
            "notice_version": self.notice_version,
            "estado_registro": self.estado_registro,
            "huella_esperada": self.huella_esperada,
            "huella_observada": self.huella_observada,
            "num_diferencias": len(self.diferencias),
            "diferencias": [asdict(d) for d in self.diferencias],
            "resumen": self.resumen,
        }


def _json_canonico(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _sha256_canonico(obj: Any) -> str:
    return hashlib.sha256(_json_canonico(obj).encode("utf-8")).hexdigest()


def _texto_no_vacio(valor: Any) -> bool:
    return isinstance(valor, str) and 0 < len(valor) <= 1024 and valor == valor.strip()


def cargar_registro_test(path: str | Path | None = None) -> dict[str, Any]:
    """Carga el registro explícito de instancias TEST autorizadas y bloqueadas."""
    ruta = Path(path) if path is not None else DEFAULT_REGISTRY_PATH
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    if not isinstance(datos, dict) or datos.get("entorno") != "TEST":
        raise ValueError("El registro de formularios debe pertenecer explícitamente al entorno TEST.")
    autorizadas = datos.get("instancias_test_autorizadas")
    bloqueadas = datos.get("instancias_bloqueadas_en_test")
    if not isinstance(autorizadas, dict) or not isinstance(bloqueadas, dict):
        raise ValueError("Registro de formularios TEST mal formado.")
    solape = set(autorizadas) & set(bloqueadas)
    if solape:
        raise ValueError(f"Conflicto en registro TEST: IDs autorizados y bloqueados a la vez: {sorted(solape)}")
    return datos


def cargar_especificacion_v1(path: str | Path | None = None) -> dict[str, Any]:
    ruta = Path(path) if path is not None else DEFAULT_SPEC_JSON_PATH
    return json.loads(ruta.read_text(encoding="utf-8-sig"))


def validar_form_id_test(
    form_id: Any,
    *,
    notice_version: str | None = None,
    timezone_str: str | None = None,
    registry: Mapping[str, Any] | None = None,
    registry_path: str | Path | None = None,
) -> dict[str, Any]:
    """Valida que un formId esté explícitamente autorizado para operar en entorno TEST.

    Rechaza siempre instancias bloqueadas (candidato definitivo, original pausado) y cualquier
    identificador no registrado que no sea un ID simulado `TEST-*`.
    """
    if not _texto_no_vacio(form_id):
        raise ValueError("form_id vacío o mal formado.")
    reg = dict(registry) if registry is not None else cargar_registro_test(registry_path)
    bloqueadas = reg.get("instancias_bloqueadas_en_test", {})
    if form_id in bloqueadas:
        info = bloqueadas[form_id]
        alias = info.get("alias", form_id) if isinstance(info, Mapping) else form_id
        raise ValueError(
            f"Formulario bloqueado en entorno TEST ({alias}): no se permite operar ni importar "
            "sobre instancias reservadas a producción o respaldo histórico."
        )

    autorizadas = reg.get("instancias_test_autorizadas", {})
    if form_id in autorizadas:
        meta = autorizadas[form_id]
        if not isinstance(meta, Mapping) or meta.get("estado") != "TEST_AUTORIZADO":
            raise ValueError(f"La instancia {form_id} no tiene estado TEST_AUTORIZADO.")
        if not _REAL_FORM_ID_RE.fullmatch(form_id):
            raise ValueError(f"Formato de form_id no válido en registro TEST: {form_id!r}")
        if notice_version is not None:
            esperada = meta.get("notice_version_esperada")
            if esperada and notice_version != esperada:
                raise ValueError(
                    f"notice_version ({notice_version!r}) no coincide con la autorizada "
                    f"en el registro TEST para {form_id}: {esperada!r}."
                )
        if timezone_str is not None:
            tz_esp = meta.get("timezone_esperada")
            if tz_esp and timezone_str != tz_esp:
                raise ValueError(
                    f"timezone ({timezone_str!r}) no coincide con la autorizada "
                    f"en el registro TEST para {form_id}: {tz_esp!r}."
                )
        return {
            "modo": "INSTANCIA_REAL_TEST_AUTORIZADA",
            "form_id": form_id,
            "alias": meta.get("alias", form_id),
            "estado": meta["estado"],
        }

    if reg.get("permitir_prefijo_simulado_test", True) and _SIMULATED_FORM_ID_RE.fullmatch(form_id):
        return {
            "modo": "SIMULADO_TEST",
            "form_id": form_id,
            "alias": form_id,
            "estado": "TEST_SIMULADO",
        }

    raise ValueError(
        f"form_id {form_id!r} no está autorizado en configs/forms_test_registry.json ni usa prefijo TEST-."
    )


def cargar_registro_entornos(path: str | Path | None = None) -> dict[str, Any]:
    """Carga el registro maestro de separación de formularios por entorno (P3-A)."""
    ruta = Path(path) if path is not None else DEFAULT_ENV_REGISTRY_PATH
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    if not isinstance(datos, dict) or not isinstance(datos.get("entornos"), dict):
        raise ValueError("El registro de entornos de formularios está mal formado.")
    entornos = datos["entornos"]
    for obligatorio in ("TEST", "PREPRODUCCION", "PRODUCCION"):
        if obligatorio not in entornos or not isinstance(entornos[obligatorio], dict):
            raise ValueError(f"Falta la definición del entorno '{obligatorio}' en entornos_forms_registry.json.")
    ids_test = set(entornos["TEST"].get("instancias_autorizadas", {}))
    ids_preprod = set(entornos["PREPRODUCCION"].get("instancias_autorizadas", {}))
    ids_prod = set(entornos["PRODUCCION"].get("instancias_reservadas_bloqueadas", {}))
    ids_hist = set(datos.get("instancias_historicas_bloqueadas", {}))
    if (ids_test & ids_preprod) or (ids_test & ids_prod) or (ids_preprod & ids_prod):
        raise ValueError("Conflicto en entornos_forms_registry.json: un mismo formId aparece en varios entornos.")
    if (ids_test | ids_preprod | ids_prod) & ids_hist:
        raise ValueError("Conflicto en entornos_forms_registry.json: un formId histórico figura como activo.")
    return datos


def validar_form_id_entorno(
    form_id: Any,
    entorno: str = "TEST",
    *,
    notice_version: str | None = None,
    timezone_str: str | None = None,
    registry: Mapping[str, Any] | None = None,
    registry_path: str | Path | None = None,
    permitir_perfil_bloqueado: bool = False,
) -> dict[str, Any]:
    """Valida que un formId pertenezca exclusivamente al entorno indicado (sin mezclar entornos)."""
    if not _texto_no_vacio(form_id):
        raise ValueError("form_id vacío o mal formado.")
    ent = str(entorno or "").strip().upper()
    if ent == "TEST":
        if _SIMULATED_PREPROD_FORM_ID_RE.fullmatch(form_id):
            raise ValueError("No se permite reutilizar un formulario PREPROD-* en entorno TEST.")
        return validar_form_id_test(
            form_id,
            notice_version=notice_version,
            timezone_str=timezone_str,
            registry=registry if (registry is not None and "instancias_test_autorizadas" in registry) else None,
            registry_path=registry_path,
        )

    if ent not in ("PREPRODUCCION", "PRODUCCION"):
        raise ValueError(f"Entorno no reconocido para validación de formulario: {entorno!r}")

    reg_env = (
        dict(registry)
        if (registry is not None and "entornos" in registry)
        else cargar_registro_entornos(
            registry_path
            if (registry_path is not None and Path(registry_path).name != "forms_test_registry.json")
            else None
        )
    )
    bloques = reg_env["entornos"]
    hist = reg_env.get("instancias_historicas_bloqueadas", {})
    if form_id in hist:
        alias = hist[form_id].get("alias", form_id)
        raise ValueError(f"Formulario histórico bloqueado ({alias}): prohibido en {ent}.")

    ids_test = bloques["TEST"].get("instancias_autorizadas", {})
    ids_preprod = bloques["PREPRODUCCION"].get("instancias_autorizadas", {})
    ids_prod = bloques["PRODUCCION"].get("instancias_reservadas_bloqueadas", {})

    if ent == "PREPRODUCCION":
        if form_id in ids_test or _SIMULATED_FORM_ID_RE.fullmatch(form_id):
            raise ValueError(
                "Aislamiento de entornos: no se permite reutilizar formularios ni prefijos TEST en PREPRODUCCION."
            )
        if form_id in ids_prod or form_id.startswith("PROD-"):
            raise ValueError(
                "Aislamiento de entornos: formulario reservado a PRODUCCION bloqueado en PREPRODUCCION."
            )
        if form_id in ids_preprod:
            meta = ids_preprod[form_id]
            if not isinstance(meta, Mapping) or meta.get("estado") != "PREPRODUCCION_AUTORIZADO":
                raise ValueError(f"La instancia {form_id} no tiene estado PREPRODUCCION_AUTORIZADO.")
            if not _REAL_FORM_ID_RE.fullmatch(form_id):
                raise ValueError(f"Formato de form_id no válido en registro PREPRODUCCION: {form_id!r}")
            if notice_version is not None:
                esp = meta.get("notice_version_esperada")
                if esp and notice_version != esp:
                    raise ValueError(
                        f"notice_version ({notice_version!r}) no coincide con la autorizada en PREPRODUCCION: {esp!r}."
                    )
            if timezone_str is not None:
                tz_esp = meta.get("timezone_esperada")
                if tz_esp and timezone_str != tz_esp:
                    raise ValueError(
                        f"timezone ({timezone_str!r}) no coincide con la autorizada en PREPRODUCCION: {tz_esp!r}."
                    )
            return {
                "modo": "INSTANCIA_REAL_PREPROD_AUTORIZADA",
                "entorno": "PREPRODUCCION",
                "form_id": form_id,
                "alias": meta.get("alias", form_id),
                "estado": meta["estado"],
                "operativo": True,
            }
        if bloques["PREPRODUCCION"].get("permitir_prefijo_simulado", True) and _SIMULATED_PREPROD_FORM_ID_RE.fullmatch(form_id):
            return {
                "modo": "SIMULADO_PREPRODUCCION",
                "entorno": "PREPRODUCCION",
                "form_id": form_id,
                "alias": form_id,
                "estado": "PREPROD_SIMULADO",
                "operativo": True,
            }
        raise ValueError(
            f"form_id {form_id!r} no está autorizado para PREPRODUCCION ni usa prefijo PREPROD-."
        )

    # ent == "PRODUCCION"
    if form_id in ids_test or _SIMULATED_FORM_ID_RE.fullmatch(form_id):
        raise ValueError(
            "Aislamiento de entornos: prohibido reutilizar formularios TEST en PRODUCCION."
        )
    if form_id in ids_preprod or _SIMULATED_PREPROD_FORM_ID_RE.fullmatch(form_id):
        raise ValueError(
            "Aislamiento de entornos: prohibido reutilizar formularios PREPRODUCCION en PRODUCCION."
        )
    if not permitir_perfil_bloqueado:
        raise ValueError(
            "Entorno PRODUCCION bloqueado: no se permite operar, autorizar ni importar datos reales en P3-A."
        )
    if form_id in ids_prod:
        meta = ids_prod[form_id]
        if notice_version is not None and not _NOTICE_PROD_RE.fullmatch(notice_version):
            raise ValueError("En PRODUCCION, notice_version debe comenzar por 'PROD-'.")
        if timezone_str is not None and timezone_str not in ZONAS_HORARIAS_VALIDAS:
            raise ValueError(f"timezone no admitida en PRODUCCION: {timezone_str!r}")
        return {
            "modo": "INSTANCIA_PRODUCCION_BLOQUEADA",
            "entorno": "PRODUCCION",
            "form_id": form_id,
            "alias": meta.get("alias", form_id),
            "estado": "PRODUCCION_BLOQUEADO",
            "operativo": False,
        }
    raise ValueError(
        f"form_id {form_id!r} no figura como instancia reservada de PRODUCCION en entornos_forms_registry.json."
    )


def _normalizar_opciones(options: Any) -> list[dict[str, Any]]:
    if not isinstance(options, list):
        raise ValueError("Lista de opciones mal formada en choiceQuestion.")
    normalizadas: list[dict[str, Any]] = []
    for opt in options:
        if not isinstance(opt, Mapping):
            raise ValueError("Opción individual mal formada en choiceQuestion.")
        entry: dict[str, Any] = {
            "value": opt.get("value"),
            "is_other": bool(opt.get("isOther", False)),
            "go_to_section_id": opt.get("goToSectionId"),
            "go_to_action": opt.get("goToAction"),
        }
        normalizadas.append(entry)
    return normalizadas


def normalizar_estructura_formulario(form: Mapping[str, Any]) -> dict[str, Any]:
    """Extrae la representación estructural canónica de un JSON `forms.get` de Google Forms API."""
    if not isinstance(form, Mapping) or not _texto_no_vacio(form.get("formId")):
        raise ValueError("El objeto del formulario requiere un 'formId' válido.")
    items = form.get("items")
    if not isinstance(items, list):
        raise ValueError("El formulario no contiene una lista 'items' válida.")

    sections: list[dict[str, Any]] = [
        {
            "index": 1,
            "section_id": "__FIRST__",
            "title": (form.get("info") or {}).get("title") if isinstance(form.get("info"), Mapping) else None,
            "question_ids": [],
        }
    ]
    current_section = sections[0]
    questions: dict[str, dict[str, Any]] = {}
    conditional_jumps: dict[str, dict[str, dict[str, Any]]] = {}

    for item_pos, item in enumerate(items):
        if not isinstance(item, Mapping):
            raise ValueError(f"Elemento de formulario en posición {item_pos} mal formado.")
        if "pageBreakItem" in item:
            sec_idx = len(sections) + 1
            sec_id = item.get("itemId")
            if not _texto_no_vacio(sec_id):
                sec_id = f"__SEC_{sec_idx:02d}__"
            current_section = {
                "index": sec_idx,
                "section_id": sec_id,
                "title": item.get("title"),
                "question_ids": [],
            }
            sections.append(current_section)
            continue

        if "questionItem" in item:
            q_obj = item["questionItem"].get("question")
            if not isinstance(q_obj, Mapping):
                raise ValueError(f"questionItem sin objeto question válido en posición {item_pos}.")
            qid = q_obj.get("questionId")
            if not _texto_no_vacio(qid) or qid in questions:
                raise ValueError(f"questionId ausente o duplicado: {qid!r}")
            q_type = "UNKNOWN"
            options: list[dict[str, Any]] = []
            shuffle = False
            scale: dict[str, Any] | None = None
            if "choiceQuestion" in q_obj:
                cq = q_obj["choiceQuestion"]
                q_type = str(cq.get("type", "CHOICE_UNKNOWN"))
                shuffle = bool(cq.get("shuffle", False))
                options = _normalizar_opciones(cq.get("options", []))
            elif "textQuestion" in q_obj:
                tq = q_obj["textQuestion"]
                q_type = "PARAGRAPH_TEXT" if bool(tq.get("paragraph", False)) else "TEXT"
            elif "scaleQuestion" in q_obj:
                sq = q_obj["scaleQuestion"]
                q_type = "SCALE"
                scale = {
                    "low": sq.get("low"),
                    "high": sq.get("high"),
                    "low_label": sq.get("lowLabel"),
                    "high_label": sq.get("highLabel"),
                }
            elif "dateQuestion" in q_obj:
                q_type = "DATE"
            elif "timeQuestion" in q_obj:
                q_type = "TIME"
            elif "fileUploadQuestion" in q_obj:
                q_type = "FILE_UPLOAD"

            jumps: dict[str, dict[str, Any]] = {}
            for opt in options:
                if opt["go_to_section_id"] is not None or opt["go_to_action"] is not None:
                    val = str(opt["value"])
                    jumps[val] = {
                        "go_to_section_id": opt["go_to_section_id"],
                        "go_to_action": opt["go_to_action"],
                    }
            if jumps:
                conditional_jumps[qid] = jumps

            questions[qid] = {
                "question_id": qid,
                "section_id": current_section["section_id"],
                "title": item.get("title"),
                "description": item.get("description"),
                "question_type": q_type,
                "required": bool(q_obj.get("required", False)),
                "shuffle": shuffle,
                "options": [
                    {"value": o["value"], "is_other": o["is_other"]}
                    for o in options
                ],
                "scale": scale,
            }
            current_section["question_ids"].append(qid)
            continue

        if "questionGroupItem" in item:
            qgi = item["questionGroupItem"]
            grid = qgi.get("grid", {})
            cols = grid.get("columns", {})
            q_type = f"GRID_{cols.get('type', 'UNKNOWN')}"
            shuffle = bool(cols.get("shuffle", False))
            options = _normalizar_opciones(cols.get("options", [])) if "options" in cols else []
            for row_q in qgi.get("questions", []):
                qid = row_q.get("questionId")
                if not _texto_no_vacio(qid) or qid in questions:
                    raise ValueError(f"questionId de rejilla ausente o duplicado: {qid!r}")
                row_title = (row_q.get("rowQuestion") or {}).get("title")
                questions[qid] = {
                    "question_id": qid,
                    "section_id": current_section["section_id"],
                    "title": row_title,
                    "description": item.get("description"),
                    "question_type": q_type,
                    "required": bool(row_q.get("required", False)),
                    "shuffle": shuffle,
                    "options": [
                        {"value": o["value"], "is_other": o["is_other"]}
                        for o in options
                    ],
                    "scale": None,
                }
                current_section["question_ids"].append(qid)

    return {
        "form_id": form["formId"],
        "sections": sections,
        "questions": questions,
        "conditional_jumps": conditional_jumps,
    }


def _payload_huella(
    *,
    form_id: str,
    contract_version: str,
    spec_version: str,
    notice_version: str,
    decision_question_id: str,
    consent_question_id: str,
    questions: Mapping[str, Mapping[str, Any]],
    sections: list[dict[str, Any]],
    conditional_jumps: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "form_id": form_id,
        "contract_version": contract_version,
        "spec_version": spec_version,
        "notice_version": notice_version,
        "decision_question_id": decision_question_id,
        "consent_question_id": consent_question_id,
        "questions": dict(questions),
        "sections": sections,
        "conditional_jumps": dict(conditional_jumps),
    }


def _validar_estructura_contra_especificacion_a(
    estructura: Mapping[str, Any],
    spec_v1: Mapping[str, Any],
    *,
    estricto_opciones: bool = True,
) -> tuple[dict[str, str], dict[str, str], dict[str, dict[str, Any]]]:
    """Empareja inicialmente las 80 preguntas de un `forms.get` con la especificación P2.01."""
    preguntas_spec = spec_v1["preguntas"]
    por_titulo = {p["enunciado_forms"]: p for p in preguntas_spec}
    if len(por_titulo) != 80:
        raise ValueError("La especificación de referencia debe contener 80 enunciados únicos.")

    qs_live = estructura["questions"]
    if len(qs_live) != 80:
        raise ValueError(
            f"Se esperaban exactamente 80 preguntas en el formulario y se encontraron {len(qs_live)}."
        )

    question_ids: dict[str, str] = {}
    qid_to_var: dict[str, str] = {}
    frozen_questions: dict[str, dict[str, Any]] = {}

    for qid, q_live in qs_live.items():
        titulo = q_live["title"]
        if titulo not in por_titulo:
            raise ValueError(f"Pregunta desconocida o con enunciado alterado ({qid}): {titulo!r}")
        p_spec = por_titulo[titulo]
        clave = p_spec["clave_piloto"]
        if clave in question_ids:
            raise ValueError(f"Pregunta duplicada en el formulario para {clave!r}.")
        if q_live["question_type"] == "FILE_UPLOAD":
            raise ValueError(f"Pregunta de carga de archivo prohibida en Formulario A ({qid}).")
        if q_live["shuffle"]:
            raise ValueError(f"Orden aleatorio de opciones prohibido en Formulario A ({clave} / {qid}).")
        for opt in q_live["options"]:
            if opt["is_other"]:
                raise ValueError(f"Opción 'Otra' prohibida en {clave} ({qid}).")
            if isinstance(opt["value"], str) and ";" in opt["value"]:
                raise ValueError(f"Carácter ';' prohibido en opción de {clave} ({qid}).")

        if estricto_opciones:
            tipo_esp = p_spec["tipo_forms"]
            if tipo_esp in ("RADIO", "CHECKBOX"):
                tipos_ok = {tipo_esp, f"GRID_{tipo_esp}"} if clave.startswith(("tipi_", "ecr12_", "valor_", "ras7_")) else {tipo_esp}
                if q_live["question_type"] not in tipos_ok:
                    raise ValueError(
                        f"Tipo de pregunta incompatible en {clave} ({qid}): "
                        f"esperado {sorted(tipos_ok)}, observado {q_live['question_type']!r}."
                    )
                opts_esp = list(p_spec["opciones"].keys())
                opts_obs = [o["value"] for o in q_live["options"]]
                if opts_obs != opts_esp:
                    raise ValueError(
                        f"Opciones de {clave} ({qid}) no coinciden con {SPEC_VERSION}: "
                        f"esperadas {opts_esp!r}, observadas {opts_obs!r}."
                    )
            elif tipo_esp == "TEXT":
                if q_live["question_type"] != "TEXT":
                    raise ValueError(
                        f"Tipo de pregunta incompatible en {clave} ({qid}): "
                        f"esperado 'TEXT', observado {q_live['question_type']!r}."
                    )

            oblig_esp = not p_spec["obligatoria_forms"].startswith("No")
            if q_live["required"] != oblig_esp:
                raise ValueError(
                    f"Regla de obligatoriedad incompatible en {clave} ({qid}): "
                    f"esperado required={oblig_esp}, observado required={q_live['required']}."
                )

        question_ids[clave] = qid
        qid_to_var[qid] = clave
        frozen_questions[qid] = {
            "variable": clave,
            "codigo": p_spec["codigo"],
            **q_live,
        }

    faltantes = {p["clave_piloto"] for p in preguntas_spec} - set(question_ids)
    if faltantes:
        raise ValueError(f"Faltan preguntas obligatorias de la especificación: {sorted(faltantes)}")

    # Ordenar question_ids según el orden canónico A01..A80 para legibilidad.
    ordered_qids = {p["clave_piloto"]: question_ids[p["clave_piloto"]] for p in preguntas_spec}
    return ordered_qids, qid_to_var, frozen_questions


def construir_manifiesto_desde_forms_get(
    form: Mapping[str, Any],
    *,
    notice_version: str,
    entorno: str = "TEST",
    timezone_str: str = "Europe/Madrid",
    revisado_por: str = "Equipo TFG",
    evidencia_revision: str = "Verificación estructural P2.03",
    estado: str | None = None,
    fecha_congelacion: str | None = None,
    registry: Mapping[str, Any] | None = None,
    registry_path: str | Path | None = None,
    spec_v1: Mapping[str, Any] | None = None,
    estricto_opciones: bool = True,
) -> dict[str, Any]:
    """Construye y congela un manifiesto v2.0 completo a partir del JSON oficial `forms.get`."""
    ent = str(entorno or "").strip().upper()
    if ent not in ("TEST", "PREPRODUCCION"):
        raise ValueError(
            "Solo se permite congelar manifiestos operativos en entorno 'TEST' o 'PREPRODUCCION' "
            "(PRODUCCION permanece bloqueado)."
        )
    patron_aviso = _NOTICE_RE_POR_ENTORNO[ent]
    prefijo_esperado = "TEST-" if ent == "TEST" else "PREPROD-"
    if not patron_aviso.fullmatch(str(notice_version or "")):
        raise ValueError(f"En entorno {ent}, notice_version debe comenzar por '{prefijo_esperado}'.")
    if timezone_str not in ZONAS_HORARIAS_VALIDAS:
        raise ValueError(f"timezone no admitida: {timezone_str!r}. Use {ZONAS_HORARIAS_VALIDAS}.")

    estructura = normalizar_estructura_formulario(form)
    form_id = estructura["form_id"]
    reg_info = validar_form_id_entorno(
        form_id,
        entorno=ent,
        notice_version=notice_version,
        timezone_str=timezone_str,
        registry=registry,
        registry_path=registry_path,
    )

    spec_doc = dict(spec_v1) if spec_v1 is not None else cargar_especificacion_v1()
    question_ids, qid_to_var, frozen_questions = _validar_estructura_contra_especificacion_a(
        estructura,
        spec_doc,
        estricto_opciones=estricto_opciones,
    )

    decision_qid = question_ids["participacion"]
    consent_qid = question_ids["consentimiento"]
    # Verificar doble consentimiento y descripción exacta de versión con forms_consent.py
    forms_consent.consent_controls(
        form,
        {"responses": []},
        {
            "form_id": form_id,
            "notice_version": notice_version,
            "decision_question_id": decision_qid,
            "consent_question_id": consent_qid,
        },
    )

    payload = _payload_huella(
        form_id=form_id,
        contract_version=contract_hm.CONTRACT_VERSION,
        spec_version=SPEC_VERSION,
        notice_version=notice_version,
        decision_question_id=decision_qid,
        consent_question_id=consent_qid,
        questions=frozen_questions,
        sections=estructura["sections"],
        conditional_jumps=estructura["conditional_jumps"],
    )
    huella = _sha256_canonico(payload)
    fecha = fecha_congelacion or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    estado_final = estado or ("CONGELADO_TEST" if ent == "TEST" else "CONGELADO_PREPRODUCCION")

    return {
        "manifest_version": MANIFEST_VERSION,
        "entorno": ent,
        "perfil": "GIT",
        "form_id": form_id,
        "alias_instancia": reg_info["alias"],
        "modo_autorizacion": reg_info["modo"],
        "contract_version": contract_hm.CONTRACT_VERSION,
        "spec_version": SPEC_VERSION,
        "notice_version": notice_version,
        "timezone": timezone_str,
        "decision_question_id": decision_qid,
        "consent_question_id": consent_qid,
        "question_ids": question_ids,
        "question_id_to_variable": qid_to_var,
        "questions": frozen_questions,
        "sections": estructura["sections"],
        "conditional_jumps": estructura["conditional_jumps"],
        "normalized_spec_sha256": huella,
        "revision": {
            "fecha_congelacion": fecha,
            "estado": estado_final,
            "revisado_por": revisado_por,
            "evidencia_revision": evidencia_revision,
        },
    }


def es_manifiesto_v2(manifest: Mapping[str, Any]) -> bool:
    return isinstance(manifest, Mapping) and (
        "manifest_version" in manifest or "normalized_spec_sha256" in manifest or "questions" in manifest
    )


def verificar_formulario_contra_manifiesto(
    form: Mapping[str, Any],
    manifest: Mapping[str, Any],
    *,
    entorno_esperado: str | None = None,
    registry: Mapping[str, Any] | None = None,
    registry_path: str | Path | None = None,
) -> ResultadoVerificacion:
    """Contrasta un JSON `forms.get` contra el manifiesto congelado v2.0 (fail-closed)."""
    diferencias: list[DiferenciaEstructura] = []
    form_id_man = str(manifest.get("form_id", ""))
    notice_man = str(manifest.get("notice_version", ""))
    entorno_man = str(manifest.get("entorno", "")).strip().upper()
    estado_reg = "NO_AUTORIZADO"

    # 1. Metadatos de entorno, contrato y autorización de instancia por entorno
    entornos_admitidos = ("TEST", "PREPRODUCCION")
    if entorno_esperado is not None:
        ent_esp = str(entorno_esperado).strip().upper()
        if entorno_man != ent_esp or ent_esp not in entornos_admitidos or manifest.get("perfil") != "GIT":
            diferencias.append(
                DiferenciaEstructura(
                    "ENTORNO_NO_VALIDO",
                    "manifest.entorno/perfil",
                    f"El manifiesto no corresponde al entorno operativo esperado '{ent_esp}' con perfil 'GIT'.",
                    {"entorno": ent_esp, "perfil": "GIT"},
                    {"entorno": manifest.get("entorno"), "perfil": manifest.get("perfil")},
                )
            )
    elif entorno_man not in entornos_admitidos or manifest.get("perfil") != "GIT":
        diferencias.append(
            DiferenciaEstructura(
                "ENTORNO_NO_VALIDO",
                "manifest.entorno/perfil",
                "Solo se admite entorno operativo 'TEST' o 'PREPRODUCCION' con perfil 'GIT' (PRODUCCION bloqueado).",
                {"entorno": list(entornos_admitidos), "perfil": "GIT"},
                {"entorno": manifest.get("entorno"), "perfil": manifest.get("perfil")},
            )
        )
    if manifest.get("manifest_version") != MANIFEST_VERSION:
        diferencias.append(
            DiferenciaEstructura(
                "VERSION_MANIFIESTO",
                "manifest_version",
                "Versión de manifiesto no soportada.",
                MANIFEST_VERSION,
                manifest.get("manifest_version"),
            )
        )
    if manifest.get("contract_version") != contract_hm.CONTRACT_VERSION:
        diferencias.append(
            DiferenciaEstructura(
                "VERSION_CONTRATO",
                "contract_version",
                "Versión de contrato incompatible.",
                contract_hm.CONTRACT_VERSION,
                manifest.get("contract_version"),
            )
        )
    if manifest.get("spec_version") != SPEC_VERSION:
        diferencias.append(DiferenciaEstructura(
            "VERSION_ESPECIFICACION", "spec_version",
            "Revisión del instrumento incompatible; congele el manifiesto vigente y no mezcle ensayos anteriores.",
            SPEC_VERSION, manifest.get("spec_version"),
        ))
    ent_eval = (
        str(entorno_esperado).strip().upper()
        if entorno_esperado is not None
        else (entorno_man if entorno_man in entornos_admitidos else "TEST")
    )
    patron_aviso = _NOTICE_RE_POR_ENTORNO.get(ent_eval, _NOTICE_TEST_RE)
    prefijo_aviso = "TEST-" if ent_eval == "TEST" else ("PREPROD-" if ent_eval == "PREPRODUCCION" else "PROD-")
    if not patron_aviso.fullmatch(notice_man):
        diferencias.append(
            DiferenciaEstructura(
                "AVISO_NO_TEST" if ent_eval == "TEST" else "AVISO_ENTORNO_INVALIDO",
                "notice_version",
                f"En entorno {ent_eval}, notice_version debe comenzar por '{prefijo_aviso}'.",
                f"{prefijo_aviso}*",
                notice_man,
            )
        )
    tz_man = manifest.get("timezone")
    if tz_man not in ZONAS_HORARIAS_VALIDAS:
        diferencias.append(
            DiferenciaEstructura(
                "ZONA_HORARIA",
                "timezone",
                "Zona horaria no admitida.",
                list(ZONAS_HORARIAS_VALIDAS),
                tz_man,
            )
        )

    try:
        reg_info = validar_form_id_entorno(
            form_id_man,
            entorno=ent_eval,
            notice_version=notice_man if patron_aviso.fullmatch(notice_man) else None,
            timezone_str=tz_man if tz_man in ZONAS_HORARIAS_VALIDAS else None,
            registry=registry,
            registry_path=registry_path,
        )
        estado_reg = reg_info["estado"]
    except ValueError as err:
        diferencias.append(
            DiferenciaEstructura(
                "FORM_ID_NO_AUTORIZADO",
                "form_id",
                str(err),
                "Instancia TEST autorizada",
                form_id_man,
            )
        )

    # 2. Integridad interna del manifiesto (biyección questionId <-> variable y huella)
    q_ids = manifest.get("question_ids")
    qid_to_var = manifest.get("question_id_to_variable")
    frozen_qs = manifest.get("questions")
    frozen_sections = manifest.get("sections")
    frozen_jumps = manifest.get("conditional_jumps")
    huella_esperada = manifest.get("normalized_spec_sha256")
    spec = forms_hm.load_forms_spec()
    expected_vars = set(spec.titles) - {"fecha_respuesta"}

    if not isinstance(q_ids, Mapping) or set(q_ids) != expected_vars or len(set(q_ids.values())) != 80:
        diferencias.append(
            DiferenciaEstructura(
                "MAPA_QUESTION_IDS_INVALIDO",
                "question_ids",
                "El mapa question_ids debe cubrir de forma biyectiva exactamente las 80 variables.",
                80,
                len(q_ids) if isinstance(q_ids, Mapping) else None,
            )
        )
    if isinstance(q_ids, Mapping) and isinstance(qid_to_var, Mapping):
        inverso_esperado = {qid: var for var, qid in q_ids.items()}
        if dict(qid_to_var) != inverso_esperado:
            diferencias.append(
                DiferenciaEstructura(
                    "BIYECCION_ROTA",
                    "question_id_to_variable",
                    "question_id_to_variable no es el inverso exacto de question_ids.",
                )
            )
        if manifest.get("decision_question_id") != q_ids.get("participacion"):
            diferencias.append(
                DiferenciaEstructura(
                    "DECISION_QID_INCOHERENTE",
                    "decision_question_id",
                    "decision_question_id no coincide con question_ids['participacion'].",
                )
            )
        if manifest.get("consent_question_id") != q_ids.get("consentimiento"):
            diferencias.append(
                DiferenciaEstructura(
                    "CONSENT_QID_INCOHERENTE",
                    "consent_question_id",
                    "consent_question_id no coincide con question_ids['consentimiento'].",
                )
            )

    if isinstance(frozen_qs, Mapping) and isinstance(frozen_sections, list) and isinstance(frozen_jumps, Mapping):
        huella_interna = _sha256_canonico(
            _payload_huella(
                form_id=form_id_man,
                contract_version=str(manifest.get("contract_version", "")),
                spec_version=str(manifest.get("spec_version", "")),
                notice_version=notice_man,
                decision_question_id=str(manifest.get("decision_question_id", "")),
                consent_question_id=str(manifest.get("consent_question_id", "")),
                questions=frozen_qs,
                sections=frozen_sections,
                conditional_jumps=frozen_jumps,
            )
        )
        if huella_interna != huella_esperada:
            diferencias.append(
                DiferenciaEstructura(
                    "HUELLA_MANIFIESTO_ALTERADA",
                    "normalized_spec_sha256",
                    "La huella SHA-256 almacenada en el manifiesto no coincide con su propio contenido.",
                    huella_interna,
                    huella_esperada,
                )
            )
    else:
        diferencias.append(
            DiferenciaEstructura(
                "ESTRUCTURA_MANIFIESTO_INCOMPLETA",
                "manifest",
                "Faltan bloques obligatorios (questions, sections o conditional_jumps).",
            )
        )

    # 3. Normalizar y comparar el formulario recibido desde Google Forms API
    huella_observada: str | None = None
    try:
        live = normalizar_estructura_formulario(form)
    except ValueError as err:
        diferencias.append(
            DiferenciaEstructura("FORMULARIO_MAL_FORMADO", "form", str(err))
        )
        return ResultadoVerificacion(
            valido=False,
            form_id=form_id_man,
            notice_version=notice_man,
            estado_registro=estado_reg,
            huella_esperada=huella_esperada if isinstance(huella_esperada, str) else None,
            huella_observada=None,
            diferencias=tuple(diferencias),
            resumen=f"Verificación fallida ({len(diferencias)} diferencias).",
        )

    if live["form_id"] != form_id_man:
        diferencias.append(
            DiferenciaEstructura(
                "FORM_ID_DISTINTO",
                "form.formId",
                "El formId devuelto por Google Forms no coincide con el manifiesto.",
                form_id_man,
                live["form_id"],
            )
        )

    if isinstance(frozen_qs, Mapping):
        live_qs = live["questions"]
        for qid in sorted(set(frozen_qs) - set(live_qs)):
            var = frozen_qs[qid].get("variable", qid)
            diferencias.append(
                DiferenciaEstructura(
                    "PREGUNTA_ELIMINADA",
                    f"{var} ({qid})",
                    "Pregunta congelada ausente en el formulario actual.",
                )
            )
        for qid in sorted(set(live_qs) - set(frozen_qs)):
            diferencias.append(
                DiferenciaEstructura(
                    "PREGUNTA_ANADIDA",
                    qid,
                    "Pregunta nueva no autorizada presente en el formulario actual.",
                    None,
                    live_qs[qid].get("title"),
                )
            )

        for qid in sorted(set(frozen_qs) & set(live_qs)):
            esp = frozen_qs[qid]
            obs = live_qs[qid]
            etiqueta = f"{esp.get('variable', qid)} ({qid})"
            for attr, codigo_diff in (
                ("title", "TITULO_MODIFICADO"),
                ("question_type", "TIPO_MODIFICADO"),
                ("required", "OBLIGATORIEDAD_MODIFICADA"),
                ("shuffle", "ORDEN_ALEATORIO_MODIFICADO"),
                ("options", "OPCIONES_MODIFICADAS"),
                ("scale", "ESCALA_MODIFICADA"),
                ("section_id", "SECCION_MODIFICADA"),
                ("description", "DESCRIPCION_MODIFICADA"),
            ):
                if esp.get(attr) != obs.get(attr):
                    diferencias.append(
                        DiferenciaEstructura(
                            codigo_diff,
                            etiqueta,
                            f"Cambio no autorizado en '{attr}'.",
                            esp.get(attr),
                            obs.get(attr),
                        )
                    )

        # Comparar secciones
        if live["sections"] != frozen_sections:
            diferencias.append(
                DiferenciaEstructura(
                    "SECCIONES_MODIFICADAS",
                    "sections",
                    "La estructura o el orden de las secciones ha cambiado.",
                    len(frozen_sections) if isinstance(frozen_sections, list) else None,
                    len(live["sections"]),
                )
            )

        # Comparar saltos condicionales
        if isinstance(frozen_jumps, Mapping):
            live_jumps = live["conditional_jumps"]
            if live_jumps != dict(frozen_jumps):
                todas_claves = sorted(set(frozen_jumps) | set(live_jumps))
                for qid in todas_claves:
                    if frozen_jumps.get(qid) != live_jumps.get(qid):
                        var = frozen_qs.get(qid, {}).get("variable", qid)
                        diferencias.append(
                            DiferenciaEstructura(
                                "SALTO_CONDICIONAL_MODIFICADO",
                                f"{var} ({qid})",
                                "Los saltos condicionales (goToSectionId/goToAction) difieren del manifiesto.",
                                frozen_jumps.get(qid),
                                live_jumps.get(qid),
                            )
                        )

        # Recomputar huella normalizada sobre el formulario vivo (con variable/codigo del manifiesto)
        if set(live_qs) == set(frozen_qs):
            live_enriquecido = {
                qid: {
                    "variable": frozen_qs[qid]["variable"],
                    "codigo": frozen_qs[qid]["codigo"],
                    **live_qs[qid],
                }
                for qid in live_qs
            }
            huella_observada = _sha256_canonico(
                _payload_huella(
                    form_id=live["form_id"],
                    contract_version=str(manifest.get("contract_version", "")),
                    spec_version=str(manifest.get("spec_version", "")),
                    notice_version=notice_man,
                    decision_question_id=str(manifest.get("decision_question_id", "")),
                    consent_question_id=str(manifest.get("consent_question_id", "")),
                    questions=live_enriquecido,
                    sections=live["sections"],
                    conditional_jumps=live["conditional_jumps"],
                )
            )
            if huella_observada != huella_esperada:
                diferencias.append(
                    DiferenciaEstructura(
                        "HUELLA_DISTINTA",
                        "normalized_spec_sha256",
                        "La huella normalizada del formulario no coincide con el manifiesto congelado.",
                        huella_esperada,
                        huella_observada,
                    )
                )

    # 4. Verificación estricta de consentimiento con forms_consent
    try:
        forms_consent.consent_controls(form, {"responses": []}, manifest)
    except (ValueError, KeyError, TypeError) as err:
        diferencias.append(
            DiferenciaEstructura("CONSENTIMIENTO_NO_VALIDO", "A01/A02", str(err))
        )

    valido = len(diferencias) == 0
    resumen = (
        f"Formulario {form_id_man} verificado sin cambios respecto al manifiesto congelado "
        f"(huella {huella_observada[:12]}…)."
        if valido and huella_observada
        else f"BLOQUEO: detectadas {len(diferencias)} diferencias estructurales frente al manifiesto congelado."
    )
    return ResultadoVerificacion(
        valido=valido,
        form_id=form_id_man,
        notice_version=notice_man,
        estado_registro=estado_reg,
        huella_esperada=huella_esperada if isinstance(huella_esperada, str) else None,
        huella_observada=huella_observada,
        diferencias=tuple(diferencias),
        resumen=resumen,
    )


def _construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m tfg.data.forms_manifest",
        description="Congelación y verificación estructural de manifiestos de Google Forms A (P2.03).",
    )
    sub = parser.add_subparsers(dest="accion", required=True)

    p_cong = sub.add_parser("congelar", help="Congelar manifiesto v2.0 desde un JSON forms.get")
    p_cong.add_argument("--form", type=Path, required=True, help="JSON devuelto por forms.get")
    p_cong.add_argument("--notice-version", required=True, help="Versión del aviso (prefijo TEST-)")
    p_cong.add_argument("--output", type=Path, required=True, help="Archivo destino del manifiesto JSON")
    p_cong.add_argument("--timezone", default="Europe/Madrid", choices=ZONAS_HORARIAS_VALIDAS)
    p_cong.add_argument("--revisado-por", default="Equipo TFG")
    p_cong.add_argument("--evidencia", default="Congelación P2.03 desde forms.get")
    p_cong.add_argument("--registry", type=Path, help="Ruta alternativa al registro TEST")
    p_cong.add_argument("--sobrescribir", action="store_true")
    p_cong.add_argument("--json", action="store_true", dest="como_json")

    p_ver = sub.add_parser("verificar", help="Contrastar un JSON forms.get contra un manifiesto congelado")
    p_ver.add_argument("--form", type=Path, required=True, help="JSON devuelto por forms.get")
    p_ver.add_argument("--manifest", type=Path, required=True, help="Manifiesto congelado v2.0")
    p_ver.add_argument("--registry", type=Path, help="Ruta alternativa al registro TEST")
    p_ver.add_argument("--json", action="store_true", dest="como_json")

    p_reg = sub.add_parser("registro", help="Mostrar registro de instancias TEST autorizadas y bloqueadas")
    p_reg.add_argument("--registry", type=Path, help="Ruta alternativa al registro TEST")
    p_reg.add_argument("--json", action="store_true", dest="como_json")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _construir_parser()
    args = parser.parse_args(argv)
    try:
        if args.accion == "registro":
            reg = cargar_registro_test(args.registry)
            if args.como_json:
                print(json.dumps(reg, ensure_ascii=False, indent=2))
            else:
                print(f"Registro TEST v{reg.get('registry_version')} ({DEFAULT_REGISTRY_PATH.name})")
                print("Autorizadas:")
                for fid, info in reg["instancias_test_autorizadas"].items():
                    print(f"  - {fid} | {info['alias']} | {info['estado']} | aviso={info['notice_version_esperada']}")
                print("Bloqueadas en TEST:")
                for fid, info in reg["instancias_bloqueadas_en_test"].items():
                    print(f"  - {fid} | {info['alias']} | {info['motivo_bloqueo']}")
            return 0

        if args.accion == "congelar":
            form = json.loads(args.form.read_text(encoding="utf-8-sig"))
            manifiesto = construir_manifiesto_desde_forms_get(
                form,
                notice_version=args.notice_version,
                timezone_str=args.timezone,
                revisado_por=args.revisado_por,
                evidencia_revision=args.evidencia,
                registry_path=args.registry,
            )
            from tfg.custodia.config import escribir_archivo_privado
            from tfg.custodia.store import ErrorCustodia
            try:
                escribir_archivo_privado(args.output.absolute(),
                                         json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n",
                                         sobrescribir=args.sobrescribir)
            except (ErrorCustodia, OSError):
                print("No se pudo guardar el manifiesto. Revisar destino externo y ACL.", file=sys.stderr)
                return 2
            resumen = {
                "estado": "CONGELADO",
                "output": str(args.output),
                "form_id": manifiesto["form_id"],
                "notice_version": manifiesto["notice_version"],
                "preguntas": len(manifiesto["question_ids"]),
                "secciones": len(manifiesto["sections"]),
                "saltos_condicionales": len(manifiesto["conditional_jumps"]),
                "normalized_spec_sha256": manifiesto["normalized_spec_sha256"],
            }
            print(json.dumps(resumen, ensure_ascii=False, indent=2))
            return 0

        if args.accion == "verificar":
            form = json.loads(args.form.read_text(encoding="utf-8-sig"))
            manifiesto = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
            res = verificar_formulario_contra_manifiesto(form, manifiesto, registry_path=args.registry)
            if args.como_json:
                print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
            else:
                print(res.resumen)
                for diff in res.diferencias:
                    print(f"  [{diff.codigo}] {diff.elemento}: {diff.detalle}")
            return 0 if res.valido else 1
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as err:
        print(f"Error en forms_manifest: {err}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
