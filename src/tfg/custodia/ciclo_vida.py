"""Ciclo de vida de datos, retiradas trazables, propagación y conservación (Bloque P3-C).

Extiende directamente el sistema existente de custodia (`retiradas`, `propagaciones`, `diario.hechos`,
`invitaciones`, `incidencias` y `vigente_test`) SIN crear un mecanismo paralelo:
- Mismo `withdrawal_id` de E1 (clave foránea a `retiradas`) y sincronización con `propagaciones`/`diario`.
- 6 destinos trazables: `CUSTODIA`, `RECEPCION_GOOGLE`, `TEMPORALES`, `ANALISIS`, `EXPORTACIONES`, `COPIAS`.
- 4 estados diferenciados: `PENDIENTE`, `BLOQUEADO`, `EJECUTADO`, `VERIFICADO`.
- Correspondencia cifrada restringida de `responseId` dentro de custodia E1 (AES-256-GCM),
  nunca expuesta en `informes.sqlite`, análisis ni exportaciones; el cliente Google ordinario
  permanece estrictamente en solo lectura.
- Detección de exportaciones afectadas mediante el linaje existente (`control/elegibilidad.csv` +
  `traza-e3` + `vigente_test`), regeneración limpia sin fuga de personas y trazabilidad de reemplazos.
- Inventario parametrizable de conservación y limpieza local con previsualización y confirmación,
  distinguiendo explícitamente bloqueo lógico, eliminación física local y expiración de copias.
- Operaciones destructivas en `PRODUCCION` bloqueadas mientras no consten autorizaciones institucionales.
"""
from __future__ import annotations

from . import ntfs

import csv
from datetime import datetime, timezone
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import shutil
import time
from typing import Any, Callable, Mapping

from tfg.data import forms_hm, google_forms_client as gfc
from .config import (
    ENTORNO_PRODUCCION,
    PREFIJO_LOTE_TMP_GOOGLE,
    ConfigCustodia,
    validar_entorno_operativo,
    validar_ruta_externa_segura,
)
from . import consultas
from . import copias_completas
from .store import (
    Custodia,
    ErrorCustodia,
    _PERSONAL,
    _exigir,
    _mac,
    _ruta,
)

DESTINOS_P3C = (
    "CUSTODIA",
    "RECEPCION_GOOGLE",
    "TEMPORALES",
    "ANALISIS",
    "EXPORTACIONES",
    "COPIAS",
)

ESTADOS_PROPAGACION_P3C = (
    "PENDIENTE",
    "BLOQUEADO",
    "EJECUTADO",
    "VERIFICADO",
)

TIPOS_TRATAMIENTO_P3C = (
    "BLOQUEO_LOGICO",
    "ELIMINACION_FISICA",
    "EXPIRACION_COPIA",
    "VERIFICACION_REMOTA",
    "REGENERACION_DATASET",
    "BLOQUEO_OPERATIVO",
)

# Mapa entre destinos P3-C y los 4 destinos canónicos del diario inmutable E1
_DESTINO_P3C_A_E1 = {
    "CUSTODIA": "CUSTODIA",
    "RECEPCION_GOOGLE": "RECEPCION",
    "ANALISIS": "ANALISIS",
    "EXPORTACIONES": "EXPORTACIONES",
}

COPIAS_REMOTAS_GOOGLE_CHECKLIST = (
    "GOOGLE_FORMS_RESPUESTAS",
    "GOOGLE_SHEETS_NO_VINCULADA_O_DEPURADA",
    "GOOGLE_DRIVE_EXPORTACIONES_O_COPIAS",
    "GOOGLE_PAPELERA_Y_VERSIONES_REMOTAS",
)

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_DNI_RE = re.compile(r"\b\d{8}[A-Za-z]\b")
_TEL_RE = re.compile(r"(?<!\d)(?:\+34[\s-]?)?[6789]\d{8}(?!\d)")
_HEX64_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")
_RUTA_WIN_RE = re.compile(r"[A-Za-z]:\\")
_RESPONSABLE_RE = re.compile(r"^[A-Za-z0-9._ -]{2,64}$")

_PLANTILLA_POLITICA = (
    Path(__file__).resolve().parents[3] / "configs" / "politica_conservacion_p3c.template.json"
)

_DDL_P3C = (
    """CREATE TABLE IF NOT EXISTS gestor_propagacion_p3c (
        evento_id INTEGER PRIMARY KEY AUTOINCREMENT,
        withdrawal_id TEXT NOT NULL REFERENCES retiradas(withdrawal_id),
        destino TEXT NOT NULL CHECK(destino IN (
            'CUSTODIA','RECEPCION_GOOGLE','TEMPORALES','ANALISIS','EXPORTACIONES','COPIAS'
        )),
        estado TEXT NOT NULL CHECK(estado IN ('PENDIENTE','BLOQUEADO','EJECUTADO','VERIFICADO')),
        responsable TEXT NOT NULL CHECK(length(responsable) BETWEEN 2 AND 64),
        evidencia_sanitizada TEXT NOT NULL CHECK(length(evidencia_sanitizada) BETWEEN 4 AND 200),
        tipo_tratamiento TEXT NOT NULL CHECK(tipo_tratamiento IN (
            'BLOQUEO_LOGICO','ELIMINACION_FISICA','EXPIRACION_COPIA',
            'VERIFICACION_REMOTA','REGENERACION_DATASET','BLOQUEO_OPERATIVO'
        )),
        fecha_utc INTEGER NOT NULL CHECK(fecha_utc > 0)
    ) STRICT""",
    """CREATE TRIGGER IF NOT EXISTS gestor_prop_p3c_no_editar BEFORE UPDATE ON gestor_propagacion_p3c
       BEGIN SELECT RAISE(ABORT,'Registro de propagación P3-C inmutable'); END""",
    """CREATE TRIGGER IF NOT EXISTS gestor_prop_p3c_no_borrar BEFORE DELETE ON gestor_propagacion_p3c
       BEGIN SELECT RAISE(ABORT,'Registro de propagación P3-C inmutable'); END""",
    """CREATE TABLE IF NOT EXISTS gestor_correspondencia_remota (
        nativa_hmac BLOB PRIMARY KEY CHECK(length(nativa_hmac) = 32),
        form_id TEXT NOT NULL CHECK(length(form_id) BETWEEN 1 AND 128),
        envio_id TEXT UNIQUE REFERENCES envios(envio_id),
        nonce BLOB NOT NULL CHECK(length(nonce) = 12),
        ciphertext BLOB NOT NULL,
        tag BLOB NOT NULL CHECK(length(tag) = 16),
        registrada_utc INTEGER NOT NULL CHECK(registrada_utc > 0),
        estado_remoto TEXT NOT NULL DEFAULT 'ACTIVA' CHECK(estado_remoto IN (
            'ACTIVA','ELIMINACION_SOLICITADA','ELIMINADA_VERIFICADA','NO_LOCALIZADA'
        )),
        verificada_utc INTEGER
    ) STRICT""",
    """CREATE TABLE IF NOT EXISTS gestor_verificacion_google_p3c1 (
        evento_id INTEGER PRIMARY KEY REFERENCES gestor_propagacion_p3c(evento_id),
        withdrawal_id TEXT NOT NULL REFERENCES retiradas(withdrawal_id),
        form_id TEXT NOT NULL,
        objetivos_hmac TEXT NOT NULL CHECK(length(objetivos_hmac)=64),
        objetivos_count INTEGER NOT NULL CHECK(objetivos_count>0),
        firma BLOB NOT NULL CHECK(length(firma)=32)
    ) STRICT""",
    """CREATE TRIGGER IF NOT EXISTS gestor_verif_google_no_editar BEFORE UPDATE ON gestor_verificacion_google_p3c1
       BEGIN SELECT RAISE(ABORT,'Comprobante Google inmutable'); END""",
    """CREATE TRIGGER IF NOT EXISTS gestor_verif_google_no_borrar BEFORE DELETE ON gestor_verificacion_google_p3c1
       BEGIN SELECT RAISE(ABORT,'Comprobante Google inmutable'); END""",
    """CREATE TABLE IF NOT EXISTS gestor_reemplazos_exportacion (
        reemplazo_id INTEGER PRIMARY KEY AUTOINCREMENT,
        withdrawal_id TEXT NOT NULL REFERENCES retiradas(withdrawal_id),
        exportacion_reemplazada TEXT NOT NULL CHECK(length(exportacion_reemplazada) BETWEEN 1 AND 160),
        sello_reemplazado_hex TEXT NOT NULL CHECK(length(sello_reemplazado_hex) = 64),
        exportacion_nueva TEXT NOT NULL CHECK(length(exportacion_nueva) BETWEEN 1 AND 160),
        sello_nuevo_hex TEXT NOT NULL CHECK(length(sello_nuevo_hex) = 64),
        responsable TEXT NOT NULL CHECK(length(responsable) BETWEEN 2 AND 64),
        fecha_utc INTEGER NOT NULL CHECK(fecha_utc > 0)
    ) STRICT""",
    """CREATE TRIGGER IF NOT EXISTS gestor_reemp_no_editar BEFORE UPDATE ON gestor_reemplazos_exportacion
       BEGIN SELECT RAISE(ABORT,'Trazabilidad de reemplazo inmutable'); END""",
    """CREATE TRIGGER IF NOT EXISTS gestor_reemp_no_borrar BEFORE DELETE ON gestor_reemplazos_exportacion
       BEGIN SELECT RAISE(ABORT,'Trazabilidad de reemplazo inmutable'); END""",
)


def _iso_utc(epoch: int | None) -> str | None:
    if epoch is None:
        return None
    return datetime.fromtimestamp(int(epoch), tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _asegurar_tablas_p3c(db) -> None:
    for ddl in _DDL_P3C:
        db.execute(ddl)


def _tiene_tabla(db, nombre: str) -> bool:
    return (
        db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (nombre,),
        ).fetchone()
        is not None
    )


def validar_responsable_p3c(responsable: str) -> str:
    """Valida una etiqueta de rol/responsable sin aceptar correos, DNI ni códigos."""
    limpio = " ".join(str(responsable or "").strip().split())
    _exigir(bool(_RESPONSABLE_RE.fullmatch(limpio)), "Responsable inválido (use rol/etiqueta de 2-64 caracteres sin correo ni PII)")
    _exigir(not _EMAIL_RE.search(limpio), "El responsable no debe contener correos electrónicos")
    _exigir(not _DNI_RE.search(limpio), "El responsable no debe contener DNI")
    _exigir(not _PERSONAL.search(limpio) and not forms_hm.INVITATION_CODE_RE.search(limpio), "El responsable no debe contener códigos")
    return limpio


def validar_evidencia_p3c(evidencia: str) -> str:
    """Valida evidencia mínima sanitizada sin almacenar datos personales, códigos, secretos ni rutas."""
    limpio = " ".join(str(evidencia or "").strip().split())
    _exigir(4 <= len(limpio) <= 200, "La evidencia debe describir brevemente la comprobación (4 a 200 caracteres)")
    _exigir(not _PERSONAL.search(limpio), "La evidencia no puede contener códigos personales")
    _exigir(not forms_hm.INVITATION_CODE_RE.search(limpio), "La evidencia no puede contener códigos de invitación")
    _exigir(not _EMAIL_RE.search(limpio), "La evidencia no puede contener correos electrónicos")
    _exigir(not _DNI_RE.search(limpio), "La evidencia no puede contener DNI")
    _exigir(not _TEL_RE.search(limpio), "La evidencia no puede contener teléfonos")
    _exigir(not _HEX64_RE.search(limpio), "La evidencia no puede contener claves o secretos hexadecimales")
    _exigir(not _RUTA_WIN_RE.search(limpio), "La evidencia no puede incluir rutas locales de Windows")
    return limpio


def _clave_correspondencia(sesion: Custodia) -> bytes:
    """Deriva una clave de 256 bits dedicada para cifrar responseId únicamente dentro de custodia E1."""
    return _mac(sesion._key, "clave-correspondencia-google-p3c")


# ---------------------------------------------------------------------------
# 1. Verificación por códigos, previsualización y flujo ampliado de retirada
# ---------------------------------------------------------------------------


def verificar_identidad_retirada_por_codigo(
    sesion: Custodia,
    codigo: str,
) -> dict[str, Any]:
    """Verifica al solicitante usando el código personal o un código de invitación aprobado (sin pedir PII)."""
    limpio = str(codigo or "").strip().upper()
    if _PERSONAL.fullmatch(limpio):
        pid = sesion.reconocer(limpio)
        det = consultas.detalle_participante(sesion, pid)
        return {
            "verificado": True,
            "metodo_verificacion": "CODIGO_PERSONAL",
            "person_id": pid,
            "relationship_id_sugerido": None,
            "alcance_disponible": ["GLOBAL", "EPISODIO"],
            "num_episodios": len(det["episodios"]),
            "episodios": [
                {
                    "relationship_id": e["relationship_id"],
                    "role_hm": e["role_hm"],
                    "estado": e["estado"],
                }
                for e in det["episodios"]
            ],
            "nota_privacidad": (
                "Identidad seudónima verificada mediante código aprobado sin solicitar "
                "nombre, correo electrónico, teléfono ni documento identificativo."
            ),
        }

    if forms_hm.INVITATION_CODE_RE.fullmatch(limpio):
        huella = _mac(sesion._key, "invitacion", limpio)
        with sesion._transaccion() as db:
            fila = db.execute(
                """SELECT i.invitation_id, i.person_id, i.relationship_id, m.role_hm, i.revocada_utc
                   FROM invitaciones i
                   JOIN miembros m USING(relationship_id, person_id)
                   WHERE i.huella_invitacion = ?""",
                (huella,),
            ).fetchone()
        _exigir(fila is not None, "Código de invitación no reconocido en esta custodia")
        inv_id, pid, rid, rol, rev_utc = fila
        det = consultas.detalle_participante(sesion, pid)
        return {
            "verificado": True,
            "metodo_verificacion": "CODIGO_INVITACION",
            "person_id": pid,
            "relationship_id_sugerido": rid,
            "invitation_id_verificada": inv_id,
            "invitacion_ya_revocada": rev_utc is not None,
            "role_hm": rol,
            "alcance_disponible": ["EPISODIO", "GLOBAL"],
            "num_episodios": len(det["episodios"]),
            "episodios": [
                {
                    "relationship_id": e["relationship_id"],
                    "role_hm": e["role_hm"],
                    "estado": e["estado"],
                }
                for e in det["episodios"]
            ],
            "nota_privacidad": (
                "Identidad seudónima verificada mediante código de invitación sin solicitar "
                "datos identificativos adicionales ni exponer información de la otra persona."
            ),
        }

    raise ErrorCustodia(
        "Formato de código no reconocido (use código personal P-XXXX-... o código de invitación XXXX-XXXX-XXXX)"
    )


def _detectar_lotes_temporales_afectables(config: ConfigCustodia | None) -> list[str]:
    if config is None:
        return []
    hallados: list[str] = []
    if config.dir_lotes.is_dir():
        for p in sorted(config.dir_lotes.iterdir()):
            if p.is_file() and p.name.startswith(PREFIJO_LOTE_TMP_GOOGLE):
                hallados.append(p.name)
    if config.dir_temporales is not None and config.dir_temporales.is_dir():
        for p in sorted(config.dir_temporales.iterdir()):
            if p.name.startswith("."):
                continue
            hallados.append(p.name)
    return hallados


def previsualizar_retirada_p3c(
    sesion: Custodia,
    person_id: str,
    *,
    episodio: str | None = None,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Previsualiza todo el impacto de una retirada (episodios, invitaciones, informes, exportaciones y copias)
    sin exponer información íntima ni respuestas de otras personas.
    """
    pid = person_id.strip()
    rid = episodio.strip() if episodio else None
    afectados = consultas.episodios_afectados_retirada(sesion, pid, episodio=rid)
    ep_ids = [e["relationship_id"] for e in afectados]

    with sesion._transaccion() as db:
        previa_row = db.execute(
            "SELECT withdrawal_id, fecha_utc FROM retiradas WHERE person_id=? AND relationship_id IS ?",
            (pid, rid),
        ).fetchone()
        inv_abiertas_ids: list[str] = []
        inv_total = 0
        envios_afectados = 0
        respuestas_remotas_mapeadas = 0
        tiene_corr = _tiene_tabla(db, "gestor_correspondencia_remota")
        for eid in ep_ids:
            invs = db.execute(
                "SELECT invitation_id, revocada_utc FROM invitaciones WHERE relationship_id=?",
                (eid,),
            ).fetchall()
            inv_total += len(invs)
            for inv_id, rev_utc in invs:
                if rev_utc is None:
                    inv_abiertas_ids.append(inv_id)
            env_rows = db.execute(
                """SELECT e.envio_id FROM envios e
                   JOIN invitaciones i USING(invitation_id)
                   WHERE i.relationship_id=?""",
                (eid,),
            ).fetchall()
            envios_afectados += len(env_rows)
            if tiene_corr and env_rows:
                for (env_id,) in env_rows:
                    if db.execute(
                        "SELECT 1 FROM gestor_correspondencia_remota WHERE envio_id=?",
                        (env_id,),
                    ).fetchone():
                        respuestas_remotas_mapeadas += 1

    fid_efectivo = form_id or (config.google_form_id if config is not None else None)
    exportaciones_afectadas = (
        detectar_exportaciones_afectadas_por_episodios(
            sesion,
            config,
            ep_ids,
            form_id=fid_efectivo,
        )
        if config is not None
        else []
    )
    temporales = _detectar_lotes_temporales_afectables(config)
    copias_count = 0
    if config is not None and config.dir_copias.is_dir():
        copias_count = sum(
            1
            for p in config.dir_copias.iterdir()
            if p.is_file() and p.suffix.casefold() in (".tfgbkp", ".sqlite")
        )

    return {
        "person_id": pid,
        "alcance": "GLOBAL" if rid is None else "EPISODIO",
        "relationship_id": rid,
        "retirada_ya_registrada": previa_row is not None,
        "withdrawal_id_existente": previa_row[0] if previa_row else None,
        "episodios_afectados_count": len(afectados),
        "episodios_afectados": afectados,
        "invitaciones_totales_afectadas": inv_total,
        "invitaciones_abiertas_a_invalidar": len(inv_abiertas_ids),
        "informes_vinculados_afectados_count": envios_afectados,
        "respuestas_remotas_localizables_count": respuestas_remotas_mapeadas,
        "exportaciones_afectadas_count": len(exportaciones_afectadas),
        "exportaciones_afectadas": exportaciones_afectadas,
        "temporales_pendientes_revision": temporales,
        "copias_existentes_count": copias_count,
        "destinos_trazables_p3c": list(DESTINOS_P3C),
        "sin_exposicion_intima_terceros": True,
        "aviso": (
            "Previsualización de impacto sin exponer respuestas ni datos íntimos de terceros. "
            "Al confirmar se invalidarán invitaciones abiertas, se sellará el bloqueo lógico en custodia y diario, "
            "se invalidarán exportaciones previas y quedarán abiertos todos los destinos pendientes hasta su verificación."
        ),
    }


def registrar_solicitud_retirada_p3c(
    sesion: Custodia,
    person_id: str,
    *,
    episodio: str | None = None,
    config: ConfigCustodia | None = None,
    responsable: str = "CUSTODIO_TFG",
    confirmada: bool = False,
    revocar_invitaciones_abiertas: bool = True,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Registra una retirada (global o por episodio) unificada con E1 + diario y abre su trazabilidad P3-C.

    - Idempotente ante solicitudes repetidas (conserva el `withdrawal_id` y el historial existente).
    - Invalida inmediatamente las invitaciones abiertas afectadas antes de sellar el bloqueo lógico.
    - Inicializa los 6 destinos P3-C sin auto-confirmar ningún destino externo.
    """
    _exigir(confirmada, "La retirada requiere confirmación explícita tras revisar el impacto")
    if config is not None:
        validar_entorno_operativo(config.entorno)
    resp_ok = validar_responsable_p3c(responsable)
    pid = person_id.strip()
    rid = episodio.strip() if episodio else None

    previa = previsualizar_retirada_p3c(sesion, pid, episodio=rid, config=config, form_id=form_id)
    ep_ids = [e["relationship_id"] for e in previa["episodios_afectados"]]
    ya_existia = bool(previa["retirada_ya_registrada"])

    # Invalidar inmediatamente invitaciones abiertas afectadas (registrado en diario.hechos como REVOCAR)
    invitaciones_revocadas_ahora: list[str] = []
    if revocar_invitaciones_abiertas and not ya_existia:
        with sesion._transaccion() as db:
            abiertas = [
                r[0]
                for eid in ep_ids
                for r in db.execute(
                    "SELECT invitation_id FROM invitaciones_abiertas WHERE relationship_id=?",
                    (eid,),
                ).fetchall()
            ]
        for inv_id in abiertas:
            sesion.revocar_por_id(inv_id)
            invitaciones_revocadas_ahora.append(inv_id)

    withdrawal_id = sesion.retirar(pid, episodio=rid)

    # Inicializar eventos iniciales P3-C solo si aún no existen para esta retirada (idempotencia).
    # Usamos _transaccion(eventos=True) para persistir metadatos de propagación con bloqueo IMMEDIATE
    # sin alterar `main.instancia.revision` (preservando restaurabilidad de copias previas y vigencia).
    ahora = int(time.time())
    with sesion._transaccion(eventos=True) as db:
        _asegurar_tablas_p3c(db)
        existentes = {
            r[0]
            for r in db.execute(
                "SELECT DISTINCT destino FROM gestor_propagacion_p3c WHERE withdrawal_id=?",
                (withdrawal_id,),
            ).fetchall()
        }
        iniciales = [
            (
                "CUSTODIA",
                "VERIFICADO",
                "BLOQUEO_LOGICO",
                "Bloqueo logico sellado en custodia E1 y diario inmutable",
            ),
            (
                "RECEPCION_GOOGLE",
                "PENDIENTE",
                "VERIFICACION_REMOTA",
                "Pendiente localizar y verificar eliminacion o bloqueo en Google Forms y copias remotas",
            ),
            (
                "TEMPORALES",
                "PENDIENTE",
                "ELIMINACION_FISICA",
                "Pendiente revisar y purgar lotes temporales locales",
            ),
            (
                "ANALISIS",
                "PENDIENTE",
                "BLOQUEO_LOGICO",
                "Pendiente verificar exclusion en analisis y artefactos derivados",
            ),
            (
                "EXPORTACIONES",
                "PENDIENTE",
                "REGENERACION_DATASET",
                "Pendiente invalidar paquetes previos y regenerar dataset sin retirados",
            ),
            (
                "COPIAS",
                "BLOQUEADO",
                "EXPIRACION_COPIA",
                "Bloqueo protegido por diario al restaurar; pendiente verificar inventario y expiracion de copias",
            ),
        ]
        for dest, est, trat, evid in iniciales:
            if dest not in existentes:
                db.execute(
                    """INSERT INTO gestor_propagacion_p3c
                       (withdrawal_id, destino, estado, responsable, evidencia_sanitizada, tipo_tratamiento, fecha_utc)
                       VALUES (?,?,?,?,?,?,?)""",
                    (withdrawal_id, dest, est, resp_ok, evid, trat, ahora),
                )

    estado_completo = consultar_estado_retirada_p3c(
        sesion,
        withdrawal_id,
        config=config,
        form_id=form_id,
    )
    return {
        "withdrawal_id": withdrawal_id,
        "ya_existia": ya_existia,
        "person_id": pid,
        "alcance": previa["alcance"],
        "relationship_id": rid,
        "episodios_bloqueados": ep_ids,
        "invitaciones_revocadas_en_registro": len(invitaciones_revocadas_ahora),
        "estado_solicitud": estado_completo["estado_solicitud"],
        "destinos": estado_completo["destinos"],
        "destinos_pendientes": estado_completo["destinos_pendientes"],
        "exportaciones_afectadas": estado_completo["exportaciones_afectadas"],
        "aviso": (
            "La retirada ya constaba registrada (idempotencia conservada; estado de propagación intacto)."
            if ya_existia
            else (
                "Retirada registrada en custodia y diario, invitaciones abiertas invalidadas y "
                "propagación P3-C abierta en todos los destinos pendientes hasta su verificación."
            )
        ),
    }


# ---------------------------------------------------------------------------
# 2. Propagación trazable (6 destinos, 4 estados) sincronizada con E1 + diario
# ---------------------------------------------------------------------------


def registrar_propagacion_p3c(
    sesion: Custodia,
    withdrawal_id: str,
    destino: str,
    estado: str,
    *,
    responsable: str,
    evidencia: str,
    tipo_tratamiento: str | None = None,
    verificada_explicitamente: bool = False,
) -> dict[str, Any]:
    """Registra una transición auditable de propagación para un destino P3-C.

    - Exige evidencia mínima sanitizada y responsable en toda intervención.
    - Para pasar a `VERIFICADO` exige además `verificada_explicitamente=True` (nunca auto-confirma).
    - Al pasar a `VERIFICADO` en destinos con reflejo E1 (`RECEPCION_GOOGLE` -> `RECEPCION`,
      `ANALISIS`, `EXPORTACIONES`), registra automáticamente la confirmación en `propagaciones` + `diario.hechos`.
    """
    wid = withdrawal_id.strip()
    dest = destino.strip().upper()
    est = estado.strip().upper()
    _exigir(dest in DESTINOS_P3C, f"Destino P3-C no válido. Use uno de: {', '.join(DESTINOS_P3C)}")
    _exigir(
        est in ESTADOS_PROPAGACION_P3C,
        f"Estado de propagación no válido. Use uno de: {', '.join(ESTADOS_PROPAGACION_P3C)}",
    )
    resp_ok = validar_responsable_p3c(responsable)
    evid_ok = validar_evidencia_p3c(evidencia)

    if est == "VERIFICADO":
        _exigir(dest != "RECEPCION_GOOGLE",
                "RECEPCION_GOOGLE requiere verificación remota completa; no admite confirmación manual genérica")
        _exigir(
            verificada_explicitamente,
            "No se puede marcar VERIFICADO sin comprobación expresa (verificada_explicitamente=True)",
        )
        _exigir(
            len(evid_ok) >= 8,
            "Para marcar VERIFICADO se requiere evidencia mínima descriptiva (al menos 8 caracteres)",
        )

    trat_defecto = {
        "CUSTODIA": "BLOQUEO_LOGICO",
        "RECEPCION_GOOGLE": "VERIFICACION_REMOTA",
        "TEMPORALES": "ELIMINACION_FISICA",
        "ANALISIS": "BLOQUEO_LOGICO",
        "EXPORTACIONES": "REGENERACION_DATASET",
        "COPIAS": "EXPIRACION_COPIA",
    }[dest]
    trat = (tipo_tratamiento or trat_defecto).strip().upper()
    _exigir(trat in TIPOS_TRATAMIENTO_P3C, f"Tipo de tratamiento no válido: {trat}")

    # Comprobar existencia de la retirada en E1 (mismo mecanismo único)
    with sesion._transaccion() as db:
        existe = db.execute("SELECT 1 FROM retiradas WHERE withdrawal_id=?", (wid,)).fetchone()
        _exigir(existe is not None, "Retirada no encontrada en custodia")

    # Anotar evento inmutable en gestor_propagacion_p3c sin alterar main.instancia.revision
    ahora = int(time.time())
    with sesion._transaccion(eventos=True) as db:
        _asegurar_tablas_p3c(db)
        db.execute(
            """INSERT INTO gestor_propagacion_p3c
               (withdrawal_id, destino, estado, responsable, evidencia_sanitizada, tipo_tratamiento, fecha_utc)
               VALUES (?,?,?,?,?,?,?)""",
            (wid, dest, est, resp_ok, evid_ok, trat, ahora),
        )

    # Sincronizar con la tabla/diario E1 cuando el destino se verifica
    if est == "VERIFICADO" and dest in _DESTINO_P3C_A_E1:
        dest_e1 = _DESTINO_P3C_A_E1[dest]
        if dest_e1 != "CUSTODIA":
            sesion.confirmar_propagacion(wid, dest_e1)

    return consultar_estado_retirada_p3c(sesion, wid)


def _nativas_retirada(db, episodios):
    if not _tiene_tabla(db, "forms_historial"):
        return set()
    return {fila[0].hex() for eid in episodios for fila in db.execute(
        """SELECT DISTINCT h.nativa FROM forms_historial h JOIN envios e USING(envio_id)
           JOIN invitaciones i USING(invitation_id) WHERE i.relationship_id=? AND h.envio_id IS NOT NULL""", (eid,))}


def _sello_objetivos(sesion, nativas):
    return _mac(sesion._key, "objetivos-verificacion-google-p3c1", sorted(nativas)).hex()


def _comprobante_google_valido(sesion, db, wid, evento, episodios):
    if not _tiene_tabla(db, "gestor_verificacion_google_p3c1"):
        return False
    fila = db.execute("""SELECT form_id, objetivos_hmac, objetivos_count, firma
        FROM gestor_verificacion_google_p3c1 WHERE evento_id=? AND withdrawal_id=?""", (evento, wid)).fetchone()
    if fila is None:
        return False
    fid, sello, total, firma = fila
    nativas = _nativas_retirada(db, episodios)
    return (len(nativas) == total and sello == _sello_objetivos(sesion, nativas)
            and hmac.compare_digest(firma, _mac(sesion._key, "comprobante-google-p3c1", wid, evento, fid, sello, total)))


def consultar_estado_retirada_p3c(
    sesion: Custodia,
    withdrawal_id: str,
    *,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Reconcilia `retiradas`, `propagaciones` (diario E1) y `gestor_propagacion_p3c` en una vista unificada."""
    wid = withdrawal_id.strip()
    todas = consultas.listar_retiradas(sesion)
    ret = next((r for r in todas if r["withdrawal_id"] == wid), None)
    _exigir(ret is not None, "Retirada no encontrada")

    eventos_por_destino: dict[str, list[dict[str, Any]]] = {d: [] for d in DESTINOS_P3C}
    reemplazos: list[dict[str, Any]] = []
    google_comprobada = False
    with sesion._transaccion() as db:
        con_captacion = _tiene_tabla(db, "operaciones_test_v1") and any(
            db.execute("SELECT 1 FROM operaciones_test_v1 WHERE episodio=?", (rid,)).fetchone()
            for rid in ret["episodios_bloqueados"]
        )
        if _tiene_tabla(db, "gestor_propagacion_p3c"):
            filas = db.execute(
                """SELECT evento_id, destino, estado, responsable, evidencia_sanitizada,
                          tipo_tratamiento, fecha_utc
                   FROM gestor_propagacion_p3c
                   WHERE withdrawal_id=?
                   ORDER BY evento_id ASC""",
                (wid,),
            ).fetchall()
            for ev_id, dest, est, resp, evid, trat, f_utc in filas:
                eventos_por_destino[dest].append({
                    "evento_id": ev_id,
                    "estado": est,
                    "responsable": resp,
                    "evidencia_sanitizada": evid,
                    "tipo_tratamiento": trat,
                    "fecha_utc": _iso_utc(f_utc),
                })
        historial_google = eventos_por_destino["RECEPCION_GOOGLE"]
        if historial_google and historial_google[-1]["estado"] == "VERIFICADO":
            google_comprobada = _comprobante_google_valido(sesion, db, wid,
                historial_google[-1]["evento_id"], ret["episodios_bloqueados"])
        if _tiene_tabla(db, "gestor_reemplazos_exportacion"):
            r_rows = db.execute(
                """SELECT reemplazo_id, exportacion_reemplazada, sello_reemplazado_hex,
                          exportacion_nueva, sello_nuevo_hex, responsable, fecha_utc
                   FROM gestor_reemplazos_exportacion
                   WHERE withdrawal_id=?
                   ORDER BY reemplazo_id ASC""",
                (wid,),
            ).fetchall()
            for rid_r, exp_old, s_old, exp_new, s_new, resp_r, f_r in r_rows:
                reemplazos.append({
                    "reemplazo_id": rid_r,
                    "exportacion_reemplazada": exp_old,
                    "sello_reemplazado_hex": s_old,
                    "exportacion_nueva": exp_new,
                    "sello_nuevo_hex": s_new,
                    "responsable": resp_r,
                    "fecha_utc": _iso_utc(f_r),
                })

    confirmadas_e1 = set(ret["propagaciones_confirmadas"])
    destinos_resumen: dict[str, dict[str, Any]] = {}
    for dest in DESTINOS_P3C:
        hist = eventos_por_destino[dest]
        if hist:
            ult = hist[-1]
            estado_actual = ult["estado"]
            # Si una restauración desde copia antigua re-aplicó confirmaciones E1 desde el diario
            dest_e1 = _DESTINO_P3C_A_E1.get(dest)
            if dest_e1 in confirmadas_e1 and estado_actual != "VERIFICADO" and dest == "CUSTODIA":
                estado_actual = "VERIFICADO"
            if dest == "RECEPCION_GOOGLE" and estado_actual == "VERIFICADO" and not google_comprobada:
                estado_actual = "BLOQUEADO"
                ult = {**ult, "evidencia_sanitizada": "Confirmacion historica sin comprobante de barrido completo vigente; requiere reverificacion"}
            destinos_resumen[dest] = {
                "destino": dest,
                "estado": estado_actual,
                "responsable": ult["responsable"],
                "evidencia_sanitizada": ult["evidencia_sanitizada"],
                "tipo_tratamiento": ult["tipo_tratamiento"],
                "fecha_utc": ult["fecha_utc"],
                "historial_count": len(hist),
                "historial": hist,
            }
        else:
            # Reconciliación directa con E1/diario (incluye retiradas reaplicadas tras restauración P3-B)
            dest_e1 = _DESTINO_P3C_A_E1.get(dest)
            if dest == "CUSTODIA" and "CUSTODIA" in confirmadas_e1:
                est_rec = "VERIFICADO"
                evid_rec = "Bloqueo logico acreditado en custodia E1 y diario inmutable"
                trat_rec = "BLOQUEO_LOGICO"
            elif dest == "RECEPCION_GOOGLE":
                est_rec = "PENDIENTE"
                evid_rec = "Se requiere comprobante de verificacion remota completa; el diario E1 no acredita el barrido"
                trat_rec = "VERIFICACION_REMOTA"
            elif dest_e1 is not None and dest_e1 in confirmadas_e1:
                est_rec = "VERIFICADO"
                evid_rec = f"Confirmacion previa registrada en diario E1 ({dest_e1})"
                trat_rec = "BLOQUEO_LOGICO"
            elif dest == "COPIAS":
                est_rec = "BLOQUEADO"
                evid_rec = "Bloqueo protegido por diario ante restauraciones; verificacion de copias pendiente"
                trat_rec = "EXPIRACION_COPIA"
            else:
                est_rec = "PENDIENTE"
                evid_rec = "Actuacion y verificacion pendientes"
                trat_rec = "BLOQUEO_LOGICO"
            destinos_resumen[dest] = {
                "destino": dest,
                "estado": est_rec,
                "responsable": "DIARIO_E1" if est_rec == "VERIFICADO" else None,
                "evidencia_sanitizada": evid_rec,
                "tipo_tratamiento": trat_rec,
                "fecha_utc": ret["propagaciones_detalle_utc"].get(dest_e1) if dest_e1 else None,
                "historial_count": 0,
                "historial": [],
            }

    if con_captacion:
        # La custodia desconoce el registro privado. No puede certificar su borrado.
        for nombre in cargar_politica_conservacion()["categorias"]["captacion_e0"]["destinos"]:
            clave = "E0_" + nombre
            destinos_resumen[clave] = dict(
                destino=clave, estado="PENDIENTE", responsable=None, fecha_utc=None,
                evidencia_sanitizada="Verificar en captación", tipo_tratamiento="BLOQUEO_LOGICO",
                historial_count=0, historial=[])
    destinos_verificados = [d for d in destinos_resumen if destinos_resumen[d]["estado"] == "VERIFICADO"]
    destinos_pendientes = [d for d in destinos_resumen if destinos_resumen[d]["estado"] != "VERIFICADO"]
    destinos_por_estado = {
        est: [d for d in destinos_resumen if destinos_resumen[d]["estado"] == est]
        for est in ESTADOS_PROPAGACION_P3C
    }
    completa = len(destinos_pendientes) == 0

    fid_efectivo = form_id or (config.google_form_id if config is not None else None)
    exportaciones_afectadas = (
        detectar_exportaciones_afectadas_por_episodios(
            sesion,
            config,
            ret["episodios_bloqueados"],
            form_id=fid_efectivo,
        )
        if config is not None
        else []
    )

    return {
        "withdrawal_id": wid,
        "person_id": ret["person_id"],
        "relationship_id": ret["relationship_id"],
        "alcance": ret["alcance"],
        "fecha_registro_utc": ret["fecha_utc"],
        "episodios_bloqueados": ret["episodios_bloqueados"],
        "estado_solicitud": "COMPLETA" if completa else "ABIERTA",
        "completa": completa,
        "destinos": destinos_resumen,
        "destinos_verificados": destinos_verificados,
        "destinos_pendientes": destinos_pendientes,
        "destinos_por_estado": destinos_por_estado,
        "propagaciones_e1_confirmadas": ret["propagaciones_confirmadas"],
        "propagaciones_e1_pendientes": ret["propagaciones_pendientes"],
        "exportaciones_afectadas": exportaciones_afectadas,
        "reemplazos_exportacion": reemplazos,
    }


def panel_retiradas_p3c(
    sesion: Custodia,
    *,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Panel consolidado de todas las solicitudes de retirada y su estado ABIERTA/COMPLETA."""
    rets = consultas.listar_retiradas(sesion)
    detalles = [
        consultar_estado_retirada_p3c(sesion, r["withdrawal_id"], config=config, form_id=form_id)
        for r in rets
    ]
    abiertas = [d for d in detalles if not d["completa"]]
    completas = [d for d in detalles if d["completa"]]
    return {
        "total_solicitudes": len(detalles),
        "abiertas_count": len(abiertas),
        "completas_count": len(completas),
        "solicitudes": detalles,
    }


# ---------------------------------------------------------------------------
# 3. Correspondencia cifrada restringida Google Forms y borrado remoto autorizado
# ---------------------------------------------------------------------------


def registrar_correspondencia_remota_lote(
    sesion: Custodia,
    form_id: str,
    response_ids: list[str] | set[str],
) -> int:
    """Almacena cifrada (AES-256-GCM) dentro de custodia E1 la correspondencia nativa_hmac -> responseId
    únicamente para respuestas ya aceptadas (`envio_id IS NOT NULL`). Nunca escribe en informes ni análisis.
    """
    fid = str(form_id or "").strip()
    if not fid or not response_ids:
        return 0
    clave_map = _clave_correspondencia(sesion)
    ahora = int(time.time())
    registradas = 0
    with sesion._transaccion(escritura=True) as db:
        if not _tiene_tabla(db, "forms_historial"):
            return 0
        _asegurar_tablas_p3c(db)
        for resp_id in sorted({str(r).strip() for r in response_ids if str(r).strip()}):
            nativa = _mac(sesion._key, "nativa", fid, resp_id)
            fila = db.execute(
                "SELECT envio_id FROM forms_historial WHERE nativa=? AND envio_id IS NOT NULL",
                (nativa,),
            ).fetchone()
            if fila is None:
                continue
            envio_id = fila[0]
            ya = db.execute(
                "SELECT 1 FROM gestor_correspondencia_remota WHERE nativa_hmac=?",
                (nativa,),
            ).fetchone()
            if ya is not None:
                continue
            aad = nativa + b"|" + fid.encode("utf-8") + b"|" + envio_id.encode("utf-8")
            payload = json.dumps({"form_id": fid, "response_id": resp_id}, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
            nonce, ct, tag = copias_completas.cifrar_aead_aes256gcm(clave_map, payload, aad=aad)
            db.execute(
                """INSERT INTO gestor_correspondencia_remota
                   (nativa_hmac, form_id, envio_id, nonce, ciphertext, tag, registrada_utc, estado_remoto)
                   VALUES (?,?,?,?,?,?,?,'ACTIVA')""",
                (nativa, fid, envio_id, nonce, ct, tag, ahora),
            )
            registradas += 1
    return registradas


def localizar_respuestas_remotas_retirada(
    sesion: Custodia,
    withdrawal_id: str,
    *,
    form_id: str | None = None,
    respuestas_barrido_lectura: list[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Localiza los `responseId` de Google Forms asociados a una retirada usando:
    1) la correspondencia cifrada restringida en custodia E1, y/o
    2) contraste directo por HMAC sobre un barrido de solo lectura si la respuesta precedía a P3-C.

    Nunca expone `responseId` en la zona de análisis, informes ni exportaciones.
    """
    wid = withdrawal_id.strip()
    todas = consultas.listar_retiradas(sesion)
    ret = next((r for r in todas if r["withdrawal_id"] == wid), None)
    _exigir(ret is not None, "Retirada no encontrada")
    ep_ids = ret["episodios_bloqueados"]

    clave_map = _clave_correspondencia(sesion)
    localizadas: list[dict[str, Any]] = []
    nativas_pendientes: dict[bytes, dict[str, Any]] = {}

    with sesion._transaccion() as db:
        if not _tiene_tabla(db, "forms_historial"):
            return {
                "withdrawal_id": wid,
                "episodios_bloqueados": ep_ids,
                "respuestas_localizadas": [],
                "sin_correspondencia_local_count": 0,
                "copias_remotas_a_revisar": list(COPIAS_REMOTAS_GOOGLE_CHECKLIST),
                "aviso": "La recepción E2 no está inicializada en esta custodia.",
            }
        tiene_corr = _tiene_tabla(db, "gestor_correspondencia_remota")
        for eid in ep_ids:
            filas = db.execute(
                """SELECT h.nativa, h.envio_id, i.person_id
                   FROM forms_historial h
                   JOIN envios e USING(envio_id)
                   JOIN invitaciones i USING(invitation_id)
                   WHERE i.relationship_id=? AND h.envio_id IS NOT NULL""",
                (eid,),
            ).fetchall()
            for nativa, envio_id, pid_inv in filas:
                # En retirada global solo incluimos respuestas del participante o del episodio bloqueado;
                # en todos los casos el episodio completo queda bloqueado y excluido de análisis.
                encontrada = False
                if tiene_corr:
                    row_c = db.execute(
                        """SELECT form_id, nonce, ciphertext, tag, estado_remoto, verificada_utc
                           FROM gestor_correspondencia_remota
                           WHERE nativa_hmac=?""",
                        (nativa,),
                    ).fetchone()
                    if row_c is not None:
                        fid_c, nonce, ct, tag, est_rem, ver_utc = row_c
                        aad = nativa + b"|" + fid_c.encode("utf-8") + b"|" + envio_id.encode("utf-8")
                        pt = copias_completas.descifrar_aead_aes256gcm(clave_map, nonce, ct, tag, aad=aad)
                        datos = json.loads(pt.decode("utf-8"))
                        localizadas.append({
                            "relationship_id": eid,
                            "envio_id": envio_id,
                            "nativa_hmac_prefijo": nativa.hex()[:16],
                            "form_id": datos["form_id"],
                            "response_id": datos["response_id"],
                            "origen_localizacion": "CORRESPONDENCIA_CIFRADA_CUSTODIA",
                            "estado_remoto": est_rem,
                            "verificada_utc": _iso_utc(ver_utc),
                        })
                        encontrada = True
                if not encontrada:
                    nativas_pendientes[nativa] = {
                        "relationship_id": eid,
                        "envio_id": envio_id,
                        "person_id": pid_inv,
                    }

    # Contraste opcional mediante barrido de solo lectura (sin invertir HMAC)
    if nativas_pendientes and respuestas_barrido_lectura is not None and form_id:
        for resp in respuestas_barrido_lectura:
            rid_rem = str(resp.get("responseId") or "").strip()
            if not rid_rem:
                continue
            h_nat = _mac(sesion._key, "nativa", form_id, rid_rem)
            if h_nat in nativas_pendientes:
                meta = nativas_pendientes.pop(h_nat)
                localizadas.append({
                    "relationship_id": meta["relationship_id"],
                    "envio_id": meta["envio_id"],
                    "nativa_hmac_prefijo": h_nat.hex()[:16],
                    "form_id": form_id,
                    "response_id": rid_rem,
                    "origen_localizacion": "CONTRASTE_HMAC_BARRIDO_SOLO_LECTURA",
                    "estado_remoto": "ACTIVA",
                    "verificada_utc": None,
                })

    return {
        "withdrawal_id": wid,
        "episodios_bloqueados": ep_ids,
        "respuestas_localizadas": localizadas,
        "sin_correspondencia_local_count": len(nativas_pendientes),
        "copias_remotas_a_revisar": list(COPIAS_REMOTAS_GOOGLE_CHECKLIST),
        "cliente_ordinario_solo_lectura": True,
        "aviso": (
            "Los responseId localizados son de uso estrictamente restringido a custodia para "
            "ejecutar y verificar la eliminación o bloqueo remoto autorizado. Nunca deben copiarse "
            "en la zona de análisis, informes ni exportaciones."
        ),
    }


def ejecutar_y_verificar_eliminacion_remota_google(
    sesion: Custodia,
    config: ConfigCustodia,
    withdrawal_id: str,
    *,
    responsable: str,
    confirmada: bool = False,
    actuador_remoto_autorizado: Callable[[str, list[str]], dict[str, Any]] | None = None,
    verificador_lectura_completa: Callable[[str], dict[str, Any]] | None = None,
    copias_remotas_verificadas: Mapping[str, bool] | None = None,
    evidencia_manual: str | None = None,
) -> dict[str, Any]:
    """Ejecuta (vía mecanismo separado con permisos específicos) y verifica el borrado/bloqueo remoto en Google.

    Garantías estrictas:
    - Bloqueada en `PRODUCCION` mientras no consten autorizaciones institucionales.
    - El cliente ordinario de Google Forms sigue en solo lectura; el borrado remoto solo se invoca
      a través de un actuador separado explícitamente autorizado (o confirmación manual documentada).
    - NUNCA interpreta una descarga incompleta, caída de red o ausencia aislada como borrado verificado
      ni como autorización para borrar: ante fallo de red o barrido incompleto marca `RECEPCION_GOOGLE`
      como `BLOQUEADO` y mantiene la solicitud `ABIERTA`.
    - Exige comprobar todas las copias remotas (`COPIAS_REMOTAS_GOOGLE_CHECKLIST`) antes de `VERIFICADO`.
    """
    _exigir(confirmada, "La actuación remota en Google Forms requiere confirmación explícita")
    _exigir(
        config.entorno != ENTORNO_PRODUCCION,
        "Bloqueo de seguridad: las eliminaciones remotas en PRODUCCION permanecen bloqueadas sin autorización institucional",
    )
    validar_entorno_operativo(config.entorno)
    resp_ok = validar_responsable_p3c(responsable)
    wid = withdrawal_id.strip()

    loc = localizar_respuestas_remotas_retirada(sesion, wid, form_id=config.google_form_id)
    objetivos = loc["respuestas_localizadas"]
    if (not objetivos or loc["sin_correspondencia_local_count"] != 0
            or not config.google_form_id
            or any(o["form_id"] != config.google_form_id for o in objetivos)):
        registrar_propagacion_p3c(sesion, wid, "RECEPCION_GOOGLE", "BLOQUEADO",
            responsable=resp_ok, evidencia="Correspondencia remota incompleta o formulario no acreditado; no se ejecuta ni verifica borrado",
            tipo_tratamiento="BLOQUEO_OPERATIVO")
        raise ErrorCustodia("Correspondencia remota incompleta o formulario no acreditado; localice TODAS las respuestas antes de continuar")
    form_id = str(config.google_form_id)
    response_ids = [o["response_id"] for o in objetivos]
    nativas_objetivo = {_mac(sesion._key, "nativa", form_id, rid).hex() for rid in response_ids}
    _exigir(len(nativas_objetivo) == len(objetivos), "Identificadores remotos duplicados")
    with sesion._transaccion() as db:
        _exigir(nativas_objetivo == _nativas_retirada(db, loc["episodios_bloqueados"]),
                "Correspondencia remota incompleta o divergente")
    if actuador_remoto_autorizado is None:
        _exigir(bool(evidencia_manual), "Documente la actuación manual autorizada; no se presume ejecutada")
    if evidencia_manual is not None:
        evidencia_manual = validar_evidencia_p3c(evidencia_manual)

    # Fase 1: ejecución remota mediante mecanismo separado autorizado (p. ej. Apps Script con permiso específico)
    resultado_actuador: dict[str, Any] = {"ejecutado_por": "PROCEDIMIENTO_MANUAL_AUTORIZADO"}
    if actuador_remoto_autorizado is not None:
        try:
            res_act = actuador_remoto_autorizado(form_id, list(response_ids))
            _exigir(
                isinstance(res_act, dict) and res_act.get("ok") is True,
                "El actuador remoto autorizado no confirmó la ejecución",
            )
            resultado_actuador = {
                "ejecutado_por": str(res_act.get("mecanismo") or "ACTUADOR_SEPARADO_AUTORIZADO"),
                "eliminadas_reportadas": int(res_act.get("eliminadas", len(response_ids))),
            }
        except (ErrorCustodia, gfc.ErrorGoogleForms, OSError, RuntimeError, ValueError):
            registrar_propagacion_p3c(
                sesion,
                wid,
                "RECEPCION_GOOGLE",
                "BLOQUEADO",
                responsable=resp_ok,
                evidencia="Fallo durante actuacion remota en Google Forms; retirada permanece abierta sin asumir borrado",
                tipo_tratamiento="BLOQUEO_OPERATIVO",
            )
            raise ErrorCustodia(
                "Fallo durante la actuación remota en Google Forms. No se asume borrado; el destino queda BLOQUEADO."
            ) from None

    # Registrar estado intermedio EJECUTADO (todavía NO VERIFICADO)
    registrar_propagacion_p3c(
        sesion,
        wid,
        "RECEPCION_GOOGLE",
        "EJECUTADO",
        responsable=resp_ok,
        evidencia=validar_evidencia_p3c(
            evidencia_manual
            or f"Eliminacion remota ejecutada para {len(response_ids)} respuestas; pendiente verificacion completa"
        ),
        tipo_tratamiento="VERIFICACION_REMOTA",
    )

    # Fase 2: verificación posterior obligatoria mediante lectura completa (solo lectura)
    if verificador_lectura_completa is None:
        return {
            "withdrawal_id": wid,
            "estado_destino": "EJECUTADO",
            "verificacion_posterior_ejecutada": False,
            "resultado_actuador": resultado_actuador,
            "aviso": (
                "Actuación remota anotada como EJECUTADO. Falta ejecutar la verificación posterior "
                "mediante barrido completo de solo lectura y revisión de copias remotas para pasar a VERIFICADO."
            ),
        }

    try:
        barrido = verificador_lectura_completa(form_id)
    except (ErrorCustodia, gfc.ErrorGoogleForms, OSError, RuntimeError, ValueError):
        registrar_propagacion_p3c(
            sesion,
            wid,
            "RECEPCION_GOOGLE",
            "BLOQUEADO",
            responsable=resp_ok,
            evidencia="Error de red o lectura al verificar borrado remoto en Google Forms; no se interpreta como borrado",
            tipo_tratamiento="BLOQUEO_OPERATIVO",
        )
        raise ErrorCustodia(
            "Error de red o lectura durante la verificación posterior en Google Forms. "
            "Nunca se interpreta una caída de red como confirmación de borrado; destino marcado BLOQUEADO."
        ) from None

    # Nunca interpretar descarga incompleta como confirmación de borrado
    if (not isinstance(barrido, dict) or barrido.get("descarga_completa") is not True
            or not isinstance(barrido.get("responses"), list)
            or any(not isinstance(r, Mapping) or not isinstance(r.get("responseId"), str)
                   or not r["responseId"].strip() for r in barrido.get("responses", []))
            or ("form_id" in barrido and barrido["form_id"] != form_id)):
        registrar_propagacion_p3c(
            sesion,
            wid,
            "RECEPCION_GOOGLE",
            "BLOQUEADO",
            responsable=resp_ok,
            evidencia="Descarga incompleta en verificacion remota Google; imposible acreditar eliminacion",
            tipo_tratamiento="BLOQUEO_OPERATIVO",
        )
        raise ErrorCustodia(
            "Descarga incompleta durante la verificación posterior en Google Forms. "
            "Una descarga parcial nunca acredita borrado; el destino queda BLOQUEADO."
        )

    presentes = {
        str(r.get("responseId") or "").strip()
        for r in barrido.get("responses", [])
        if isinstance(r, Mapping) and r.get("responseId")
    }
    aun_presentes = [rid_r for rid_r in response_ids if rid_r in presentes]
    # También buscar códigos de invitación revocados/retirados en respuestas tardías no aceptadas.
    if config.google_ruta_manifiesto is not None:
        try:
            manifiesto = json.loads(config.google_ruta_manifiesto.read_text(encoding="utf-8-sig"))
            qid = manifiesto["question_ids"]["codigo"]
            with sesion._transaccion() as db:
                huellas = {r[0] for eid in loc["episodios_bloqueados"] for r in db.execute(
                    "SELECT huella_invitacion FROM invitaciones WHERE relationship_id=?", (eid,))}
            tardias = set()
            for r in barrido["responses"]:
                valores = r.get("answers", {}).get(qid, {}).get("textAnswers", {}).get("answers", [])
                for valor in valores:
                    codigo = valor.get("value", "").strip()
                    if forms_hm.INVITATION_CODE_RE.fullmatch(codigo) and sesion._huella(codigo) in huellas:
                        tardias.add(r["responseId"])
            aun_presentes = list(set(aun_presentes) | tardias)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            registrar_propagacion_p3c(sesion, wid, "RECEPCION_GOOGLE", "BLOQUEADO",
                responsable=resp_ok, evidencia="No se pudo contrastar el manifiesto y las invitaciones retiradas en el barrido",
                tipo_tratamiento="BLOQUEO_OPERATIVO")
            raise ErrorCustodia("No se pudo contrastar el manifiesto y las invitaciones retiradas") from None
    if aun_presentes:
        registrar_propagacion_p3c(
            sesion,
            wid,
            "RECEPCION_GOOGLE",
            "BLOQUEADO",
            responsable=resp_ok,
            evidencia=f"Verificacion posterior fallo: {len(aun_presentes)} respuestas siguen presentes en Google Forms",
            tipo_tratamiento="BLOQUEO_OPERATIVO",
        )
        raise ErrorCustodia(
            f"Verificación posterior negativa: {len(aun_presentes)} respuesta(s) siguen presentes en Google Forms."
        )

    # Comprobar TODAS las copias remotas (no únicamente Forms)
    checks = dict(copias_remotas_verificadas or {})
    faltantes_remotas = [c for c in COPIAS_REMOTAS_GOOGLE_CHECKLIST if checks.get(c) is not True]
    if faltantes_remotas:
        registrar_propagacion_p3c(
            sesion,
            wid,
            "RECEPCION_GOOGLE",
            "BLOQUEADO",
            responsable=resp_ok,
            evidencia=f"Ausencia verificada en Forms pero faltan copias remotas por comprobar ({len(faltantes_remotas)})",
            tipo_tratamiento="BLOQUEO_OPERATIVO",
        )
        return {
            "withdrawal_id": wid,
            "estado_destino": "BLOQUEADO",
            "verificacion_posterior_ejecutada": True,
            "ausentes_en_forms_verificadas": len(response_ids),
            "copias_remotas_pendientes": faltantes_remotas,
            "aviso": (
                "Las respuestas ya no aparecen en el barrido completo de Forms, pero quedan copias remotas "
                "sin comprobar (Sheets/Drive/papelera). RECEPCION_GOOGLE permanece BLOQUEADO hasta verificarlas."
            ),
        }

    # Comprobante firmado + correspondencia + evento + diario en una única transacción.
    ahora = int(time.time())
    with sesion._transaccion(eventos=True) as db:
        _asegurar_tablas_p3c(db)
        _exigir(nativas_objetivo == _nativas_retirada(db, loc["episodios_bloqueados"]),
                "El conjunto de respuestas cambió durante la verificación; repita el barrido")
        for obj in objetivos:
            nativa = _mac(sesion._key, "nativa", obj["form_id"], obj["response_id"])
            db.execute("""UPDATE gestor_correspondencia_remota SET estado_remoto='ELIMINADA_VERIFICADA',
                        verificada_utc=? WHERE nativa_hmac=?""", (ahora, nativa))
        cur = db.execute("""INSERT INTO gestor_propagacion_p3c
            (withdrawal_id,destino,estado,responsable,evidencia_sanitizada,tipo_tratamiento,fecha_utc)
            VALUES (?,'RECEPCION_GOOGLE','VERIFICADO',?,?,'VERIFICACION_REMOTA',?)""",
            (wid, resp_ok, f"Barrido completo sin {len(response_ids)} respuestas objetivo; checklist remoto 4/4 declarado", ahora))
        evento = cur.lastrowid
        sello = _sello_objetivos(sesion, nativas_objetivo)
        total = len(nativas_objetivo)
        firma = _mac(sesion._key, "comprobante-google-p3c1", wid, evento, form_id, sello, total)
        db.execute("INSERT INTO gestor_verificacion_google_p3c1 VALUES (?,?,?,?,?,?)",
                   (evento, wid, form_id, sello, total, firma))
        if not db.execute("SELECT 1 FROM propagaciones WHERE withdrawal_id=? AND destino='RECEPCION'", (wid,)).fetchone():
            sesion._evento("PROPAGAR", wid, destino="RECEPCION")
    estado_final = consultar_estado_retirada_p3c(sesion, wid, config=config)
    return {
        "withdrawal_id": wid,
        "estado_destino": "VERIFICADO",
        "verificacion_posterior_ejecutada": True,
        "ausentes_en_forms_verificadas": len(response_ids),
        "copias_remotas_verificadas": list(COPIAS_REMOTAS_GOOGLE_CHECKLIST),
        "resultado_actuador": resultado_actuador,
        "estado_retirada": estado_final,
    }


# ---------------------------------------------------------------------------
# 4. Detección por linaje de exportaciones afectadas, invalidación y regeneración
# ---------------------------------------------------------------------------


def detectar_exportaciones_afectadas_por_episodios(
    sesion: Custodia,
    config: ConfigCustodia,
    episodios_afectados: list[str],
    *,
    form_id: str | None = None,
) -> list[dict[str, Any]]:
    """Detecta qué exportaciones en `dir_exportaciones` contienen o auditan algún episodio afectado
    utilizando el linaje existente (`control/elegibilidad.csv`, `traza-e3` y `vigente_test`).
    """
    if not config.dir_exportaciones.is_dir():
        return []
    from . import flujo_test

    fid = form_id or config.google_form_id
    # Si no se pasó form_id, intentar leerlo del manifiesto configurado
    if not fid and config.google_ruta_manifiesto is not None and config.google_ruta_manifiesto.is_file():
        try:
            man = json.loads(config.google_ruta_manifiesto.read_text(encoding="utf-8-sig"))
            fid = str(man.get("form_id") or "").strip() or None
        except (OSError, json.JSONDecodeError):
            fid = None

    refs_objetivo: dict[str, str] = {}
    if fid:
        for rid in episodios_afectados:
            refs_objetivo[_mac(sesion._key, "traza-e3", fid, rid).hex()] = rid

    hallazgos: list[dict[str, Any]] = []
    for hijo in sorted(config.dir_exportaciones.iterdir()):
        if not hijo.is_dir() or hijo.is_symlink() or hijo.is_junction():
            continue
        sello_p = hijo / "control" / "sello"
        eleg_p = hijo / "control" / "elegibilidad.csv"
        if not sello_p.is_file():
            continue

        vigente = flujo_test.vigente_test(sesion, hijo, entorno_esperado=config.entorno)
        ntfs.exigir(hijo, arbol=True)
        sello_hex = sello_p.read_bytes().hex()
        episodios_en_matriz: list[str] = []
        episodios_en_auditoria: list[str] = []

        if eleg_p.is_file() and refs_objetivo:
            try:
                with eleg_p.open("r", encoding="utf-8", newline="") as fh:
                    reader = csv.DictReader(fh)
                    for row in reader:
                        ref = (row.get("referencia_privada") or "").strip()
                        if ref in refs_objetivo:
                            rid_match = refs_objetivo[ref]
                            episodios_en_auditoria.append(rid_match)
                            if (row.get("posicion") or "").strip() != "":
                                episodios_en_matriz.append(rid_match)
            except (OSError, csv.Error):
                pass

        contiene_en_matriz = len(episodios_en_matriz) > 0
        # Se reporta si contiene episodios afectados en X/y o si quedó invalidada ante vigente_test
        if contiene_en_matriz or not vigente or episodios_en_auditoria:
            hallazgos.append({
                "nombre": hijo.name,
                "directorio": str(hijo),
                "sello_hex": sello_hex,
                "vigente": vigente,
                "bloqueada_para_uso": not vigente,
                "contiene_datos_retirados_en_matriz": contiene_en_matriz,
                "episodios_afectados_en_matriz_count": len(episodios_en_matriz),
                "episodios_afectados_en_auditoria_count": len(episodios_en_auditoria),
                "estado_exportacion": (
                    "INVALIDADA_CON_DATOS_RETIRADOS"
                    if (contiene_en_matriz and not vigente)
                    else ("INVALIDADA_NO_VIGENTE" if not vigente else "VIGENTE_SIN_RETIRADOS_EN_MATRIZ")
                ),
            })
    return hallazgos


def regenerar_exportacion_sin_retirados(
    sesion: Custodia,
    config: ConfigCustodia,
    withdrawal_id: str,
    lote_path: str | Path,
    *,
    responsable: str = "CUSTODIO_TFG",
    destino: str | Path | None = None,
    nombre_salida: str | None = None,
    confirmada: bool = False,
) -> dict[str, Any]:
    """Regenera matrices X/y/M01 y particiones excluyendo los datos retirados, preservando el
    aislamiento por componentes y registrando qué exportaciones previas han quedado reemplazadas.
    """
    _exigir(confirmada, "La regeneración de exportación tras retirada requiere confirmación explícita")
    validar_entorno_operativo(config.entorno)
    resp_ok = validar_responsable_p3c(responsable)
    wid = withdrawal_id.strip()

    todas = consultas.listar_retiradas(sesion)
    ret = next((r for r in todas if r["withdrawal_id"] == wid), None)
    _exigir(ret is not None, "Retirada no encontrada")
    ep_ids = ret["episodios_bloqueados"]

    # Detectar form_id desde el lote para auditar linaje exacto
    ntfs.exigir(lote_path, escritura=False)
    lote_json = json.loads(Path(lote_path).read_text(encoding="utf-8-sig"))
    fid_lote = str(lote_json.get("manifiesto", {}).get("form_id") or config.google_form_id or "").strip()

    previas_afectadas = detectar_exportaciones_afectadas_por_episodios(
        sesion, config, ep_ids, form_id=fid_lote
    )
    invalidadas_previas = [e for e in previas_afectadas if not e["vigente"]]

    from . import servicios

    etiqueta = nombre_salida or (
        "regen_sin_retirados_"
        + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        + "_"
        + secrets.token_hex(2)
    )
    res_exp = servicios.procesar_y_exportar_test(
        sesion,
        config,
        lote_path,
        destino=destino,
        nombre_salida=etiqueta,
    )
    _exigir(res_exp["vigente"] is True, "La exportación regenerada no resultó vigente")

    dir_nuevo = Path(res_exp["directorio_salida"])
    sello_nuevo_hex = (dir_nuevo / "control" / "sello").read_bytes().hex()

    # Comprobar mediante linaje (elegibilidad.csv) que NINGÚN episodio retirado tiene posición en X/y
    refs_ret = {_mac(sesion._key, "traza-e3", fid_lote, rid).hex() for rid in ep_ids}
    with (dir_nuevo / "control" / "elegibilidad.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if (row.get("referencia_privada") or "").strip() in refs_ret:
                _exigir(
                    (row.get("posicion") or "").strip() == "" and row.get("motivo") == "RETIRADA",
                    "Error crítico: un episodio retirado apareció como elegible en la exportación regenerada",
                )

    # Registrar trazabilidad inmutable de versiones reemplazadas sin alterar main.instancia.revision
    # (manteniendo así vigente la exportación recién regenerada).
    ahora = int(time.time())
    reemplazadas_registradas: list[str] = []
    with sesion._transaccion(eventos=True) as db:
        _asegurar_tablas_p3c(db)
        for prev in invalidadas_previas:
            db.execute(
                """INSERT INTO gestor_reemplazos_exportacion
                   (withdrawal_id, exportacion_reemplazada, sello_reemplazado_hex,
                    exportacion_nueva, sello_nuevo_hex, responsable, fecha_utc)
                   VALUES (?,?,?,?,?,?,?)""",
                (
                    wid,
                    prev["nombre"],
                    prev["sello_hex"],
                    dir_nuevo.name,
                    sello_nuevo_hex,
                    resp_ok,
                    ahora,
                ),
            )
            reemplazadas_registradas.append(prev["nombre"])

    # Marcar EXPORTACIONES como EJECUTADO (requiere verificación explícita aparte o confirmación posterior)
    registrar_propagacion_p3c(
        sesion,
        wid,
        "EXPORTACIONES",
        "EJECUTADO",
        responsable=resp_ok,
        evidencia=f"Dataset regenerado ({dir_nuevo.name}) sin episodios retirados; {len(reemplazadas_registradas)} previas reemplazadas",
        tipo_tratamiento="REGENERACION_DATASET",
    )

    return {
        "regenerada": True,
        "withdrawal_id": wid,
        "directorio_nuevo": str(dir_nuevo),
        "nombre_nuevo": dir_nuevo.name,
        "sello_nuevo_hex": sello_nuevo_hex,
        "vigente": res_exp["vigente"],
        "elegibles": res_exp["resultado"]["elegibles"],
        "componentes": res_exp["resultado"]["componentes"],
        "episodios_retirados_excluidos_verificados": len(ep_ids),
        "exportaciones_reemplazadas": reemplazadas_registradas,
        "resumen_control": res_exp["resumen_control"],
        "aviso": (
            "Exportación regenerada excluyendo todos los episodios retirados y preservando el "
            "aislamiento por componentes. EXPORTACIONES queda en estado EJECUTADO hasta su "
            "verificación explícita y retirada física/archivo de los paquetes obsoletos."
        ),
    }


def evaluar_artefactos_modelos_afectados(
    sesion: Custodia,
    config: ConfigCustodia,
    dir_artefactos_modelos: str | Path,
) -> dict[str, Any]:
    """Evalúa trazabilidad de futuros artefactos de entrenamiento (sin entrenar modelos en P3-C).

    Inspecciona archivos `manifiesto_entrenamiento.json` bajo `dir_artefactos_modelos` que declaren
    `exportacion_sello_hex` o `exportacion_nombre` y marca como `INVALIDADO_REENTRENAMIENTO_REQUERIDO`
    cualquier artefacto cuyo dataset de origen haya sido invalidado o reemplazado por una retirada.
    """
    raiz = validar_ruta_externa_segura(dir_artefactos_modelos, es_directorio=True)
    if not raiz.is_dir():
        return {
            "directorio": str(raiz),
            "artefactos_detectados": 0,
            "invalidados_count": 0,
            "artefactos": [],
            "entrenamiento_ejecutado": False,
        }

    from . import flujo_test

    sellos_vigentes: set[str] = set()
    if config.dir_exportaciones.is_dir():
        for hijo in config.dir_exportaciones.iterdir():
            sello_p = hijo / "control" / "sello"
            if hijo.is_dir() and sello_p.is_file() and flujo_test.vigente_test(sesion, hijo, entorno_esperado=config.entorno):
                sellos_vigentes.add(sello_p.read_bytes().hex())

    sellos_reemplazados: set[str] = set()
    with sesion._transaccion() as db:
        if _tiene_tabla(db, "gestor_reemplazos_exportacion"):
            sellos_reemplazados = {
                r[0] for r in db.execute("SELECT sello_reemplazado_hex FROM gestor_reemplazos_exportacion").fetchall()
            }

    resultados: list[dict[str, Any]] = []
    for man_p in sorted(raiz.rglob("manifiesto_entrenamiento.json")):
        if man_p.is_symlink() or man_p.is_junction():
            continue
        try:
            datos = json.loads(man_p.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            continue
        sello_ref = str(datos.get("exportacion_sello_hex") or "").strip().lower()
        invalido = (not sello_ref) or (sello_ref in sellos_reemplazados) or (sello_ref not in sellos_vigentes)
        resultados.append({
            "artefacto": man_p.parent.name,
            "exportacion_origen": datos.get("exportacion_nombre"),
            "exportacion_sello_hex": sello_ref[:16] + "…" if sello_ref else None,
            "estado": "INVALIDADO_REENTRENAMIENTO_REQUERIDO" if invalido else "VIGENTE_TRAZABLE",
            "requiere_retirada_y_reentrenamiento": invalido,
        })

    return {
        "directorio": str(raiz),
        "artefactos_detectados": len(resultados),
        "invalidados_count": sum(1 for r in resultados if r["requiere_retirada_y_reentrenamiento"]),
        "artefactos": resultados,
        "entrenamiento_ejecutado": False,
    }


# ---------------------------------------------------------------------------
# 5. Política parametrizable de conservación, inventario y limpieza local
# ---------------------------------------------------------------------------


def cargar_politica_conservacion(ruta_politica: str | Path | None = None) -> dict[str, Any]:
    """Carga la política parametrizable de conservación (o la plantilla por defecto sin plazos inventados)."""
    ruta = Path(ruta_politica) if ruta_politica is not None else _PLANTILLA_POLITICA
    _exigir(ruta.is_file(), "Archivo de política de conservación no encontrado")
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    _exigir(
        isinstance(datos, dict) and isinstance(datos.get("categorias"), dict),
        "Política de conservación mal formada",
    )
    return datos


def inventario_ciclo_vida(
    sesion: Custodia | None,
    config: ConfigCustodia,
    *,
    ruta_politica: str | Path | None = None,
    dir_artefactos_modelos: str | Path | None = None,
) -> dict[str, Any]:
    """Inventario completo de lotes, temporales, informes, exportaciones, copias y futuros artefactos ML."""
    politica = cargar_politica_conservacion(ruta_politica)
    ahora = time.time()

    def _info_archivo(p: Path, categoria: str) -> dict[str, Any]:
        st = p.stat()
        edad_horas = round(max(0.0, (ahora - st.st_mtime) / 3600.0), 2)
        cat_pol = politica["categorias"].get(categoria, {})
        return {
            "nombre": p.name,
            "categoria": categoria,
            "tamano_bytes": st.st_size,
            "antiguedad_horas": edad_horas,
            "plazo_configurado_dias": cat_pol.get("plazo_dias"),
            "plazo_configurado_horas": cat_pol.get("plazo_horas"),
            "estado_aprobacion_politica": cat_pol.get("estado_aprobacion", "PENDIENTE_APROBACION_PROTOCOLO"),
            "tipo_tratamiento": cat_pol.get("tipo_tratamiento", "BLOQUEO_LOGICO"),
        }

    lotes_tmp: list[dict[str, Any]] = []
    lotes_ord: list[dict[str, Any]] = []
    if config.dir_lotes.is_dir():
        for p in sorted(config.dir_lotes.iterdir()):
            if not p.is_file() or p.is_symlink() or p.is_junction():
                continue
            if p.name.startswith(PREFIJO_LOTE_TMP_GOOGLE):
                lotes_tmp.append(_info_archivo(p, "lotes_temporales_google"))
            else:
                lotes_ord.append(_info_archivo(p, "lotes_locales"))

    exportaciones: list[dict[str, Any]] = []
    if config.dir_exportaciones.is_dir():
        from . import flujo_test

        for hijo in sorted(config.dir_exportaciones.iterdir()):
            if not hijo.is_dir() or hijo.is_symlink() or hijo.is_junction():
                continue
            sello_p = hijo / "control" / "sello"
            vigente = (
                flujo_test.vigente_test(sesion, hijo, entorno_esperado=config.entorno)
                if (sesion is not None and sello_p.is_file())
                else None
            )
            cat_pol = politica["categorias"].get("exportaciones_e3", {})
            exportaciones.append({
                "nombre": hijo.name,
                "tiene_sello": sello_p.is_file(),
                "vigente": vigente,
                "estado_aprobacion_politica": cat_pol.get("estado_aprobacion"),
                "tipo_tratamiento": cat_pol.get("tipo_tratamiento"),
            })

    copias: list[dict[str, Any]] = []
    if config.dir_copias.is_dir():
        for p in sorted(config.dir_copias.iterdir()):
            if not p.is_file() or p.is_symlink() or p.is_junction():
                continue
            if p.suffix.casefold() in (".tfgbkp", ".sqlite", ".tfgprot"):
                cat = "estados_proteccion_tfgprot" if p.suffix.casefold() == ".tfgprot" else "copias_completas_p3b"
                copias.append(_info_archivo(p, cat))

    informes_info = (
        _info_archivo(config.informes, "informes_e2") if config.informes.is_file() else None
    )
    modelos_info = (
        evaluar_artefactos_modelos_afectados(sesion, config, dir_artefactos_modelos)
        if (sesion is not None and dir_artefactos_modelos is not None)
        else {
            "artefactos_detectados": 0,
            "invalidados_count": 0,
            "artefactos": [],
            "entrenamiento_ejecutado": False,
        }
    )

    return {
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "operaciones_destructivas_produccion_bloqueadas": True,
        "lotes_temporales_google": lotes_tmp,
        "lotes_locales": lotes_ord,
        "informes_e2": informes_info,
        "exportaciones_e3": exportaciones,
        "copias": copias,
        "futuros_artefactos_modelos": modelos_info,
        "nota_tratamiento": (
            "Se distinguen bloqueo lógico (custodia/diario/informes), eliminación física local "
            "(temporales/exportaciones obsoletas, sin acreditar borrado irreversible de soporte) "
            "y expiración de copias cifradas."
        ),
    }


def previsualizar_limpieza_local(
    sesion: Custodia,
    config: ConfigCustodia,
    *,
    incluir_lotes_temporales: bool = True,
    incluir_exportaciones_invalidadas: bool = True,
    ruta_politica: str | Path | None = None,
) -> dict[str, Any]:
    """Previsualiza qué elementos locales son candidatos a eliminación física controlada (sin borrar nada)."""
    validar_entorno_operativo(config.entorno)
    inv = inventario_ciclo_vida(sesion, config, ruta_politica=ruta_politica)
    candidatos: list[dict[str, Any]] = []

    if incluir_lotes_temporales:
        for item in inv["lotes_temporales_google"]:
            candidatos.append({
                "tipo": "LOTE_TEMPORAL_GOOGLE",
                "nombre": item["nombre"],
                "ruta": str(config.dir_lotes / item["nombre"]),
                "tratamiento": "ELIMINACION_FISICA_LOCAL",
                "motivo": "Lote temporal de sincronización Google Forms sujeto a purga local",
            })

    if incluir_exportaciones_invalidadas:
        for exp in inv["exportaciones_e3"]:
            if exp["vigente"] is False:
                candidatos.append({
                    "tipo": "EXPORTACION_INVALIDADA",
                    "nombre": exp["nombre"],
                    "ruta": str(config.dir_exportaciones / exp["nombre"]),
                    "tratamiento": "ELIMINACION_FISICA_LOCAL",
                    "motivo": "Exportación invalidada ante vigente_test (p. ej. tras retirada)",
                })

    return {
        "simulacion": True,
        "cambios_aplicados": False,
        "entorno": config.entorno,
        "candidatos_count": len(candidatos),
        "candidatos": candidatos,
        "protegidos_nunca_eliminados": [
            "base principal E1",
            "diario de protección inmutable",
            "informes E2 verificados",
            "clave HMAC y credenciales OAuth",
            "exportaciones vigentes",
            "copias cifradas históricas (sujetas a expiración separada)",
        ],
        "aviso_alcance_borrado": (
            "La eliminación física local borra archivos del sistema de archivos del equipo, "
            "pero NO acredita borrado irreversible en SSD, copias cifradas externas ni instantáneas del SO."
        ),
    }


def ejecutar_limpieza_local(
    sesion: Custodia,
    config: ConfigCustodia,
    *,
    incluir_lotes_temporales: bool = True,
    incluir_exportaciones_invalidadas: bool = True,
    confirmada: bool = False,
    ruta_politica: str | Path | None = None,
) -> dict[str, Any]:
    """Ejecuta con confirmación explícita la limpieza local previsualizada (bloqueada en PRODUCCION)."""
    _exigir(confirmada, "La eliminación local requiere confirmación explícita tras previsualización")
    _exigir(
        config.entorno != ENTORNO_PRODUCCION,
        "Bloqueo de seguridad: las operaciones destructivas en PRODUCCION permanecen bloqueadas sin autorización",
    )
    validar_entorno_operativo(config.entorno)

    previa = previsualizar_limpieza_local(
        sesion,
        config,
        incluir_lotes_temporales=incluir_lotes_temporales,
        incluir_exportaciones_invalidadas=incluir_exportaciones_invalidadas,
        ruta_politica=ruta_politica,
    )
    eliminados: list[dict[str, Any]] = []
    dir_lotes_res = config.dir_lotes.resolve()
    dir_exp_res = config.dir_exportaciones.resolve()

    for cand in previa["candidatos"]:
        p = Path(cand["ruta"]).resolve()
        if cand["tipo"] == "LOTE_TEMPORAL_GOOGLE":
            _exigir(
                p.is_file() and not p.is_symlink() and p.is_relative_to(dir_lotes_res) and p.name.startswith(PREFIJO_LOTE_TMP_GOOGLE),
                "Destino no autorizado para purga de lote temporal",
            )
            p.unlink()
            eliminados.append({**cand, "resultado": "ELIMINADO_LOCALMENTE"})
        elif cand["tipo"] == "EXPORTACION_INVALIDADA":
            _exigir(
                p.is_dir() and not p.is_symlink() and not p.is_junction() and p.is_relative_to(dir_exp_res) and p != dir_exp_res,
                "Destino no autorizado para retirada de exportación invalidada",
            )
            shutil.rmtree(p)
            eliminados.append({**cand, "resultado": "ELIMINADO_LOCALMENTE"})

    return {
        "ejecutada": True,
        "entorno": config.entorno,
        "eliminados_count": len(eliminados),
        "eliminados": eliminados,
        "acredita_borrado_irreversible_en_soporte": False,
        "tipo_tratamiento_aplicado": "ELIMINACION_FISICA_LOCAL",
        "aviso": (
            f"Eliminación física local completada sobre {len(eliminados)} elemento(s) autorizado(s). "
            "No se han alterado custodia, diario, claves ni copias históricas; esta operación no declara "
            "borrado físico irreversible a nivel de medio SSD/copias."
        ),
    }
