"""Servicios operativos compartidos entre el menú interactivo y los subcomandos CLI.

Reutiliza íntegramente Custodia (E1), recibir_test/forms_api (E2) y ejecutar_test/vigente_test (E3).
Toda operación aplica entorno TEST estricto, confirmación en acciones sensibles y sanitización.
"""
from __future__ import annotations

from . import ntfs

from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
import hmac
import json
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import time
from typing import Any

from tfg.data import forms_api, forms_hm, forms_manifest, google_forms_client as gfc
from .config import (
    CONTRATO_VERSION,
    ENTORNO_PREPRODUCCION,
    ENTORNO_PRODUCCION,
    ENTORNO_TEST,
    PREFIJO_LOTE_TMP_GOOGLE,
    ConfigCustodia,
    cargar_configuracion,
    construir_config_desde_raiz,
    crear_directorio_privado,
    escribir_archivo_privado,
    generar_clave_archivo,
    guardar_configuracion,
    purgar_lotes_temporales_google,
    validar_aislamiento_entre_configs,
    validar_destino_configuracion,
    validar_destino_copia_nuevo,
    validar_destino_exportacion_nuevo,
    validar_destino_lote_nuevo,
    validar_destino_restauracion_nuevo,
    validar_entorno_operativo,
    validar_entorno_test,
    validar_ruta_externa_segura,
    validar_version_aviso,
    validar_version_aviso_test,
)
from . import ciclo_vida
from . import consultas
from . import copias_completas
from . import recepcion
from . import seguridad
from .store import (
    Custodia,
    ErrorCustodia,
    _PERSONAL,
    _clave,
    _exigir,
    _firma_copia,
    _mac,
    _ruta,
)

MOTIVOS_INCIDENCIA = (
    "VERIFICACION_ADMINISTRATIVA",
    "DUPLICADO_CONFIRMADO",
    "INCIDENCIA_OPERATIVA_TEST",
    "ESCALADO_PENDIENTE_REGLA",
    "DERIVADO_REVISION_METODOLOGICA",
    "OTRO_CONTROLADO",
)

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_DNI_RE = re.compile(r"\b\d{8}[A-Za-z]\b")
_TEL_RE = re.compile(r"(?<!\d)(?:\+34[\s-]?)?[6789]\d{8}(?!\d)")
_HEX64_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")
_RUTA_WIN_RE = re.compile(r"[A-Za-z]:\\")

_DDL_NOTAS = (
    """CREATE TABLE IF NOT EXISTS gestor_notas_incidencia (
        nota_id INTEGER PRIMARY KEY AUTOINCREMENT,
        incident_id TEXT NOT NULL REFERENCES incidencias(incident_id),
        accion TEXT NOT NULL CHECK(accion IN ('REGISTRO','REVISION','RESOLUCION')),
        codigo_motivo TEXT NOT NULL CHECK(codigo_motivo IN (
            'VERIFICACION_ADMINISTRATIVA',
            'DUPLICADO_CONFIRMADO',
            'INCIDENCIA_OPERATIVA_TEST',
            'ESCALADO_PENDIENTE_REGLA',
            'DERIVADO_REVISION_METODOLOGICA',
            'OTRO_CONTROLADO'
        )),
        detalle_sanitizado TEXT NOT NULL CHECK(length(detalle_sanitizado) <= 160),
        fecha_utc INTEGER NOT NULL CHECK(fecha_utc > 0)
    ) STRICT""",
    """CREATE TRIGGER IF NOT EXISTS gestor_notas_no_editar BEFORE UPDATE ON gestor_notas_incidencia
       BEGIN SELECT RAISE(ABORT,'Anotación administrativa inmutable'); END""",
    """CREATE TRIGGER IF NOT EXISTS gestor_notas_no_borrar BEFORE DELETE ON gestor_notas_incidencia
       BEGIN SELECT RAISE(ABORT,'Anotación administrativa inmutable'); END""",
)

_DDL_SYNC_GOOGLE = (
    """CREATE TABLE IF NOT EXISTS gestor_sync_google (
        sync_id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha_utc INTEGER NOT NULL CHECK(fecha_utc > 0),
        form_id TEXT NOT NULL CHECK(length(form_id) BETWEEN 1 AND 128),
        estado TEXT NOT NULL CHECK(estado IN (
            'OK', 'ERROR_AUTH', 'ERROR_VERIFICACION', 'ERROR_RED', 'ERROR_RECEPCION'
        )),
        huella_verificada TEXT,
        paginas INTEGER NOT NULL CHECK(paginas >= 0),
        descargadas INTEGER NOT NULL CHECK(descargadas >= 0),
        aceptadas INTEGER NOT NULL CHECK(aceptadas >= 0),
        repetidas INTEGER NOT NULL CHECK(repetidas >= 0),
        rechazadas INTEGER NOT NULL CHECK(rechazadas >= 0),
        en_cuarentena INTEGER NOT NULL CHECK(en_cuarentena >= 0),
        ausentes_inesperadas INTEGER NOT NULL CHECK(ausentes_inesperadas >= 0),
        ausentes_retiradas INTEGER NOT NULL CHECK(ausentes_retiradas >= 0),
        detalle_sanitizado TEXT NOT NULL CHECK(length(detalle_sanitizado) <= 160)
    ) STRICT""",
    """CREATE TRIGGER IF NOT EXISTS gestor_sync_no_editar BEFORE UPDATE ON gestor_sync_google
       BEGIN SELECT RAISE(ABORT,'Registro de sincronización inmutable'); END""",
    """CREATE TRIGGER IF NOT EXISTS gestor_sync_no_borrar BEFORE DELETE ON gestor_sync_google
       BEGIN SELECT RAISE(ABORT,'Registro de sincronización inmutable'); END""",
)

INSTRUCCIONES_ENTREGA_PRIVADA = (
    "ENTORNO TEST: entregue cada código de invitación de forma privada y separada del enlace "
    "del formulario únicamente a la persona correspondiente en este ensayo. Nunca incruste el "
    "código en la URL ni utilice el correo electrónico como identificador, y no guarde el código "
    "en logs, hojas ni archivos compartidos. La entrega a participantes reales está deshabilitada."
)

AVISO_IDENTIDAD_CODIGO = (
    "Presentar un código personal permite mantener continuidad seudónima entre episodios, "
    "pero NO verifica por sí solo la identidad física de la persona portadora. "
    "No se solicitan ni almacenan nombres, DNI, correos, teléfonos ni inferencias de género."
)


def sanitizar_nota_administrativa(texto: str) -> str:
    """Valida una anotación breve controlada rechazando códigos, PII, claves o rutas."""
    _exigir(isinstance(texto, str), "La anotación administrativa debe ser texto")
    limpio = " ".join(texto.strip().split())
    _exigir(len(limpio) <= 160, "La anotación controlada no puede superar 160 caracteres")
    if not limpio:
        return ""
    for patron, motivo in (
        (_PERSONAL, "No se permiten códigos personales en la anotación"),
        (forms_hm.INVITATION_CODE_RE, "No se permiten códigos de invitación en la anotación"),
        (_EMAIL_RE, "No se permiten direcciones de correo en la anotación"),
        (_DNI_RE, "No se permiten números de DNI/documento en la anotación"),
        (_TEL_RE, "No se permiten números de teléfono en la anotación"),
        (_HEX64_RE, "No se permiten claves hexadecimales en la anotación"),
        (_RUTA_WIN_RE, "No se permiten rutas locales de Windows en la anotación"),
    ):
        _exigir(patron.search(limpio) is None, motivo)
    return limpio


def _asegurar_tabla_notas(db) -> None:
    for ddl in _DDL_NOTAS:
        db.execute(ddl)


def _asegurar_tabla_sync_google(db) -> None:
    for ddl in _DDL_SYNC_GOOGLE:
        db.execute(ddl)


def _sanitizar_detalle_sync(texto: str) -> str:
    limpio = " ".join(str(texto or "").strip().split())
    for patron in (_PERSONAL, forms_hm.INVITATION_CODE_RE, _EMAIL_RE, _DNI_RE, _TEL_RE, _HEX64_RE):
        limpio = patron.sub("[OMITIDO]", limpio)
    if _RUTA_WIN_RE.search(limpio):
        limpio = "Error operativo en rutas o acceso local TEST."
    return limpio[:160]


def _registrar_sync_google(
    s: Custodia,
    *,
    form_id: str,
    estado: str,
    huella_verificada: str | None = None,
    paginas: int = 0,
    descargadas: int = 0,
    aceptadas: int = 0,
    repetidas: int = 0,
    rechazadas: int = 0,
    en_cuarentena: int = 0,
    ausentes_inesperadas: int = 0,
    ausentes_retiradas: int = 0,
    detalle: str = "",
) -> int:
    fid = (str(form_id or "DESCONOCIDO").strip() or "DESCONOCIDO")[:128]
    det = _sanitizar_detalle_sync(detalle)
    with s._transaccion(escritura=True) as db:
        _asegurar_tabla_sync_google(db)
        cur = db.execute(
            """INSERT INTO gestor_sync_google (
                   fecha_utc, form_id, estado, huella_verificada,
                   paginas, descargadas, aceptadas, repetidas, rechazadas,
                   en_cuarentena, ausentes_inesperadas, ausentes_retiradas,
                   detalle_sanitizado
               ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                int(time.time()),
                fid,
                estado,
                huella_verificada,
                max(0, int(paginas)),
                max(0, int(descargadas)),
                max(0, int(aceptadas)),
                max(0, int(repetidas)),
                max(0, int(rechazadas)),
                max(0, int(en_cuarentena)),
                max(0, int(ausentes_inesperadas)),
                max(0, int(ausentes_retiradas)),
                det,
            ),
        )
        return int(cur.lastrowid)


_DDL_VINCULO_ENTORNO = (
    """CREATE TABLE IF NOT EXISTS gestor_vinculo_entorno (
        id INTEGER PRIMARY KEY CHECK(id = 1),
        entorno TEXT NOT NULL CHECK(entorno IN ('TEST', 'PREPRODUCCION')),
        instancia_id TEXT NOT NULL CHECK(length(instancia_id) BETWEEN 1 AND 64),
        version_contrato TEXT NOT NULL CHECK(length(version_contrato) BETWEEN 1 AND 128),
        sello BLOB NOT NULL CHECK(length(sello) = 32)
    ) STRICT""",
    """CREATE TRIGGER IF NOT EXISTS gestor_vinculo_no_editar BEFORE UPDATE ON gestor_vinculo_entorno
       BEGIN SELECT RAISE(ABORT,'Vínculo de entorno inmutable'); END""",
    """CREATE TRIGGER IF NOT EXISTS gestor_vinculo_no_borrar BEFORE DELETE ON gestor_vinculo_entorno
       BEGIN SELECT RAISE(ABORT,'Vínculo de entorno inmutable'); END""",
)


def _registrar_vinculo_entorno(sesion: Custodia, config: ConfigCustodia) -> None:
    """Sella con HMAC el entorno, instancia_id y contrato dentro de la nueva base vacía."""
    inst_id = config.instancia_id or ("test-local-default" if config.entorno == ENTORNO_TEST else "preprod-default")
    with sesion._transaccion(escritura=True) as db:
        for ddl in _DDL_VINCULO_ENTORNO:
            db.execute(ddl)
        uuid = sesion._estado("main.instancia")[0]
        sello = _mac(sesion._key, "vinculo-entorno", uuid, config.entorno, inst_id, config.version_contrato)
        db.execute(
            "INSERT INTO gestor_vinculo_entorno (id, entorno, instancia_id, version_contrato, sello) VALUES (1,?,?,?,?)",
            (config.entorno, inst_id, config.version_contrato, sello),
        )


def _instancia_esperada_para_config(config: ConfigCustodia) -> str | None:
    if config.instancia_id is not None:
        return config.instancia_id
    return "test-local-default" if config.entorno == ENTORNO_TEST else None


def _verificar_vinculo_entorno_al_abrir(sesion: Custodia, config: ConfigCustodia) -> None:
    """Impide abrir una base TEST en PREPRODUCCION (o viceversa) o una base de otra instancia/contrato."""
    with sesion._transaccion() as db:
        tiene = consultas._tiene_tabla(db, "gestor_vinculo_entorno")
        if not tiene:
            # Compatibilidad con bases TEST legadas creadas antes de P3-A; prohibido reutilizarlas
            # en PREPRODUCCION, PRODUCCION o configuraciones con instancia_id explícito.
            _exigir(
                config.entorno == ENTORNO_TEST
                and config.instancia_id is None
                and config.version_contrato == CONTRATO_VERSION,
                f"La base indicada no tiene vínculo de entorno sellado y solo es compatible con TEST legado (no con {config.entorno}).",
            )
            return
        fila = db.execute(
            "SELECT entorno, instancia_id, version_contrato, sello FROM gestor_vinculo_entorno WHERE id=1"
        ).fetchone()
        _exigir(fila is not None, "Vínculo de entorno ausente o dañado en la base")
        ent_db, inst_db, contrato_db, sello_db = fila
        uuid = sesion._estado("main.instancia")[0]
        esperado = _mac(sesion._key, "vinculo-entorno", uuid, ent_db, inst_db, contrato_db)
        _exigir(
            isinstance(sello_db, bytes) and len(sello_db) == 32 and hmac.compare_digest(esperado, sello_db),
            "El sello HMAC del vínculo de entorno no es válido para esta clave o base",
        )
        _exigir(
            ent_db == config.entorno,
            f"Mezcla de entornos rechazada: la base pertenece a '{ent_db}' y no puede abrirse en '{config.entorno}'",
        )
        _exigir(
            contrato_db == config.version_contrato,
            "Versión de contrato incompatible entre la base abierta y la configuración",
        )
        inst_esp = _instancia_esperada_para_config(config)
        _exigir(
            inst_db == inst_esp,
            "La base pertenece a una instancia distinta a la declarada en la configuración",
        )


def validar_correspondencia_sesion_config(sesion: Custodia, config: ConfigCustodia) -> None:
    """Comprueba que la sesión abierta corresponde exactamente a la instancia de ConfigCustodia.

    Impide que una sesión abierta opere sobre destinos (copias, lotes, informes, exportaciones)
    pertenecientes a otra instancia u otro entorno.
    """
    validar_entorno_operativo(config.entorno)
    ntfs.comprobar_perfil(config)
    _exigir(isinstance(sesion, Custodia), "Sesión de custodia no válida")
    _exigir(
        isinstance(getattr(sesion, "_key", None), bytes) and len(sesion._key) == 32,
        "La sesión de custodia no está abierta o carece de clave activa",
    )
    archivos_ses = getattr(sesion, "_archivos", None)
    identidad_ses = getattr(sesion, "_identidad", None)
    _exigir(
        isinstance(archivos_ses, tuple) and len(archivos_ses) == 2 and identidad_ses is not None,
        "Sesión de custodia sin identidad de archivos verificable",
    )
    _exigir(
        config.base.resolve() == archivos_ses[0] and config.diario.resolve() == archivos_ses[1],
        "Correspondencia rechazada: la sesión abierta pertenece a una base o diario distinto al de la configuración",
    )
    try:
        identidad_cfg = (
            (config.base.stat().st_dev, config.base.stat().st_ino),
            (config.diario.stat().st_dev, config.diario.stat().st_ino),
        )
    except OSError:
        raise ErrorCustodia("No se pudo verificar la identidad de archivos de la configuración") from None
    _exigir(
        identidad_cfg == identidad_ses,
        "Correspondencia rechazada: la identidad física de base/diario no coincide con la sesión abierta",
    )
    dir_clave_cfg = config.archivo_clave.parent if config.archivo_clave is not None else None
    _exigir(
        getattr(sesion, "_dir_clave", None) == dir_clave_cfg,
        "Correspondencia rechazada: el origen de la clave HMAC no coincide con la sesión abierta",
    )
    clave_cfg = _clave(config.archivo_clave, (config.base, config.diario))
    _exigir(
        hmac.compare_digest(sesion._key, clave_cfg),
        "Correspondencia rechazada: la clave HMAC de la configuración no coincide con la sesión abierta",
    )
    _verificar_vinculo_entorno_al_abrir(sesion, config)


def _verificar_instancia_vacia(sesion: Custodia) -> dict[str, int]:
    """Verifica que una instancia recién inicializada esté completamente vacía (sin migración ficticia)."""
    with sesion._transaccion() as db:
        conteos = {
            tabla: int(db.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0])
            for tabla in ("personas", "pares", "episodios", "invitaciones", "consentimientos", "envios", "incidencias", "retiradas")
        }
    _exigir(
        all(v == 0 for v in conteos.values()),
        "La instancia inicializada debe estar completamente vacía (sin datos migrados)",
    )
    return conteos


def _registrar_nota_incidencia(
    s: Custodia,
    incident_id: str,
    accion: str,
    codigo_motivo: str,
    nota_sanitizada: str,
) -> None:
    _exigir(codigo_motivo in MOTIVOS_INCIDENCIA, "Código de motivo controlado no válido")
    detalle = sanitizar_nota_administrativa(nota_sanitizada)
    with s._transaccion(escritura=True) as db:
        _asegurar_tabla_notas(db)
        db.execute(
            """INSERT INTO gestor_notas_incidencia
               (incident_id, accion, codigo_motivo, detalle_sanitizado, fecha_utc)
               VALUES (?,?,?,?,?)""",
            (incident_id, accion, codigo_motivo, detalle, int(time.time())),
        )


# ---------------------------------------------------------------------------
# 3.1. Configuración inicial, apertura y diagnóstico
# ---------------------------------------------------------------------------


def inicializar_custodia(
    config: ConfigCustodia,
    *,
    generar_clave: bool = False,
    ruta_config_json: Path | None = None,
    sobrescribir_config: bool = False,
) -> dict[str, Any]:
    """Inicializa una custodia vacía nueva (TEST o PREPRODUCCION) sin sobrescribir ni migrar datos."""
    validar_entorno_operativo(config.entorno)
    _exigir(not config.base.exists(), "La base principal ya existe; utilice apertura en lugar de inicialización")
    _exigir(not config.diario.exists(), "El diario de protección ya existe; no se sobrescribirá")
    _exigir(not config.informes.exists(), "La base de informes ya existe; inicialice una instancia limpia y vacía")

    if ruta_config_json is not None:
        validar_destino_configuracion(config, ruta_config_json, sobrescribir=sobrescribir_config)
    config.preparar_directorios()
    ntfs.comprobar_perfil(config)

    clave_generada = False
    if generar_clave:
        _exigir(
            config.archivo_clave is not None,
            "Para generar un archivo de clave debe especificar archivo_clave",
        )
        generar_clave_archivo(config.archivo_clave)
        clave_generada = True

    with Custodia.crear(config.base, config.diario, archivo_clave=config.archivo_clave) as sesion:
        _registrar_vinculo_entorno(sesion, config)
        conteos_iniciales = _verificar_instancia_vacia(sesion)
        estado = consultas.estado_sesion(sesion)

    ruta_guardada = None
    if ruta_config_json is not None:
        ruta_guardada = str(
            guardar_configuracion(config, ruta_config_json, sobrescribir=sobrescribir_config)
        )

    return {
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "version_contrato": config.version_contrato,
        "clave_generada": clave_generada,
        "instancia_vacia_verificada": True,
        "conteos_iniciales": conteos_iniciales,
        "config_guardada_en": ruta_guardada,
        "integridad": estado,
        "rutas": config.to_dict(),
        "aviso_seguridad": (
            f"Custodia {config.entorno} inicializada vacía (0 participantes). HMAC-SHA-256 no cifra el "
            "archivo SQLite; ejecute el diagnóstico de seguridad Windows (entorno diagnosticar) para "
            "verificar propietario, ACL NTFS y BitLocker. Producción permanece bloqueada."
        ),
    }


def abrir_custodia(config: ConfigCustodia) -> Custodia:
    """Abre una custodia operativa existente (TEST o PREPRODUCCION). Bloquea PRODUCCION y cruces de entorno."""
    validar_entorno_operativo(config.entorno)
    _exigir(config.base.is_file(), "No existe la base principal indicada")
    _exigir(config.diario.is_file(), "No existe el diario de protección indicado")
    ntfs.comprobar_perfil(config)
    sesion = Custodia.abrir(config.base, config.diario, archivo_clave=config.archivo_clave)
    try:
        _verificar_vinculo_entorno_al_abrir(sesion, config)
    except BaseException:
        sesion.cerrar()
        raise
    return sesion


def diagnostico_sesion(sesion: Custodia | None, config: ConfigCustodia | None) -> dict[str, Any]:
    """Devuelve diagnóstico seguro del entorno activo sin revelar claves ni secretos."""
    if sesion is not None and config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    entorno_act = config.entorno if config is not None else ENTORNO_TEST
    contrato_act = config.version_contrato if config is not None else CONTRATO_VERSION
    info: dict[str, Any] = {
        "entorno": entorno_act,
        "instancia_id": config.instancia_id if config is not None else None,
        "produccion_habilitada": False,
        "conexion_google_habilitada": bool(
            config is not None
            and config.es_operativo()
            and config.google_ruta_credenciales is not None
            and config.google_ruta_token is not None
        ),
        "version_contrato": contrato_act,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "sqlite_version": sqlite3.sqlite_version,
        "sesion_abierta": sesion is not None,
        "advertencias_seguridad": [
            f"Entorno configurado: {entorno_act} (datos ficticios). Producción/REAL permanece bloqueada.",
            "HMAC-SHA-256 protege huellas e integridad con clave, pero NO cifra las bases SQLite.",
            "Ejecute 'entorno diagnosticar' (opción 14 -> a) para verificar propietario NTFS, ACL y BitLocker en Windows.",
            "P3-D permite ensayos ficticios. Faltan autorizaciones y recuperación total con autoridad independiente.",
        ],
    }
    if config is not None:
        info["ubicaciones"] = {
            "base": str(config.base),
            "base_existe": config.base.is_file(),
            "diario": str(config.diario),
            "diario_existe": config.diario.is_file(),
            "informes": str(config.informes),
            "informes_existe": config.informes.is_file(),
            "archivo_clave_configurado": str(config.archivo_clave) if config.archivo_clave else "Variable de entorno TFG_CUSTODIA_HMAC_HEX",
            "archivo_clave_existe": config.archivo_clave.is_file() if config.archivo_clave else None,
            "dir_copias": str(config.dir_copias),
            "dir_lotes": str(config.dir_lotes),
            "dir_exportaciones": str(config.dir_exportaciones),
            "dir_temporales": str(config.dir_temporales) if config.dir_temporales else None,
            "zona_horaria": config.zona_horaria,
            "version_aviso_defecto": config.version_aviso_defecto,
        }
    if sesion is not None:
        info["integridad_custodia"] = consultas.estado_sesion(sesion)
    return info


def diagnosticar_entorno_y_seguridad(
    config: ConfigCustodia,
    *,
    sesion: Custodia | None = None,
    otras_configs: tuple[ConfigCustodia, ...] | list[ConfigCustodia] = (),
    ruta_requisitos_institucionales: str | Path | None = None,
    sonda_acl: Any = None,
    sonda_volumen: Any = None,
    sonda_cifrado: Any = None,
) -> dict[str, Any]:
    """Diagnóstico integral P3-A de entorno, seguridad Windows, secretos y bloqueo de producción."""
    diag = seguridad.diagnosticar_seguridad_windows(
        config,
        otras_configs=otras_configs,
        ruta_requisitos_institucionales=ruta_requisitos_institucionales,
        sonda_acl=sonda_acl,
        sonda_volumen=sonda_volumen,
        sonda_cifrado=sonda_cifrado,
    )
    # Comprobar coherencia del manifiesto si está configurado y presente
    man_info: dict[str, Any] = {
        "configurado": config.google_ruta_manifiesto is not None,
        "presente": bool(config.google_ruta_manifiesto and config.google_ruta_manifiesto.is_file()),
        "entorno_manifiesto": None,
        "form_id_manifiesto": None,
        "coherente_con_entorno": None,
        "detalle": None,
    }
    if config.google_ruta_manifiesto is not None and config.google_ruta_manifiesto.is_file():
        try:
            man_data = json.loads(config.google_ruta_manifiesto.read_text(encoding="utf-8-sig"))
            man_ent = str(man_data.get("entorno") or "").strip().upper()
            man_fid = str(man_data.get("form_id") or "").strip()
            man_info["entorno_manifiesto"] = man_ent
            man_info["form_id_manifiesto"] = man_fid
            coherente = man_ent == config.entorno and (
                config.google_form_id is None or man_fid == config.google_form_id
            )
            man_info["coherente_con_entorno"] = coherente
            if not coherente:
                man_info["detalle"] = (
                    f"Conflicto de manifiesto: pertenece a '{man_ent}' / '{man_fid}', "
                    f"incompatible con entorno '{config.entorno}'."
                )
                diag["veredicto_tecnico_global"] = seguridad.ESTADO_BLOQUEADO
                diag["motivos_bloqueo_produccion"].insert(0, man_info["detalle"])
        except (OSError, json.JSONDecodeError):
            man_info["coherente_con_entorno"] = False
            man_info["detalle"] = "No se pudo leer o parsear el manifiesto congelado configurado."
            diag["veredicto_tecnico_global"] = seguridad.ESTADO_BLOQUEADO
    diag["manifiesto"] = man_info

    if sesion is not None:
        validar_correspondencia_sesion_config(sesion, config)
        diag["integridad_custodia"] = consultas.estado_sesion(sesion)
    return diag


def preparar_preproduccion(
    raiz: str | Path,
    *,
    instancia_id: str = "preprod-ensayo-01",
    zona_horaria: str = "Europe/Madrid",
    version_aviso_defecto: str = "PREPROD-FORM-A-V1",
    descripcion: str | None = None,
    google_form_id: str | None = None,
    google_form_url: str | None = None,
    google_ruta_credenciales: str | Path | None = None,
    google_ruta_token: str | Path | None = None,
    google_ruta_manifiesto: str | Path | None = None,
    google_retencion_lote_horas: int = 0,
    google_project_id: str | None = None,
    google_cuenta_autorizada_esperada: str | None = None,
    ruta_config_json: str | Path | None = None,
    configs_referencia_aislamiento: tuple[ConfigCustodia, ...] | list[ConfigCustodia] = (),
    ruta_requisitos_institucionales: str | Path | None = None,
    sonda_acl: Any = None,
    sonda_volumen: Any = None,
    sonda_cifrado: Any = None,
) -> dict[str, Any]:
    """Inicializa una instancia PREPRODUCCION vacía, aislada y comprobable con clave exclusiva."""
    raiz_seg = validar_ruta_externa_segura(raiz, es_directorio=True)
    conf = construir_config_desde_raiz(
        raiz_seg,
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id=instancia_id,
        usar_archivo_clave=True,
        incluir_temporales=True,
        zona_horaria=zona_horaria,
        version_aviso_defecto=version_aviso_defecto,
        descripcion=descripcion,
        google_form_id=google_form_id,
        google_form_url=google_form_url,
        google_ruta_credenciales=google_ruta_credenciales,
        google_ruta_token=google_ruta_token,
        google_ruta_manifiesto=google_ruta_manifiesto,
        google_retencion_lote_horas=google_retencion_lote_horas,
        google_project_id=google_project_id,
        google_cuenta_autorizada_esperada=google_cuenta_autorizada_esperada,
    )

    # Validar aislamiento estricto frente a cualquier instancia TEST/PRODUCCION antes de crear nada.
    for ref_cfg in configs_referencia_aislamiento:
        res_ais = validar_aislamiento_entre_configs(conf, ref_cfg)
        _exigir(
            res_ais["aisladas"],
            "Aislamiento insuficiente frente a instancia existente: " + "; ".join(res_ais["conflictos"]),
        )

    ruta_cfg = Path(ruta_config_json) if ruta_config_json is not None else (raiz_seg / "config_custodia_preproduccion.json")
    init_res = inicializar_custodia(
        conf,
        generar_clave=True,
        ruta_config_json=ruta_cfg,
        sobrescribir_config=False,
    )
    diag = diagnosticar_entorno_y_seguridad(
        conf,
        otras_configs=configs_referencia_aislamiento,
        ruta_requisitos_institucionales=ruta_requisitos_institucionales,
        sonda_acl=sonda_acl,
        sonda_volumen=sonda_volumen,
        sonda_cifrado=sonda_cifrado,
    )
    return {
        "entorno": ENTORNO_PREPRODUCCION,
        "instancia_id": conf.instancia_id,
        "preparada_vacia": True,
        "datos_migrados_desde_test": False,
        "produccion_habilitada": False,
        "config_guardada_en": init_res["config_guardada_en"],
        "conteos_iniciales": init_res["conteos_iniciales"],
        "integridad": init_res["integridad"],
        "rutas": init_res["rutas"],
        "diagnostico_seguridad": diag,
    }


def comprobar_aislamiento_configuraciones(
    config_a: ConfigCustodia,
    config_b: ConfigCustodia,
) -> dict[str, Any]:
    """Comprueba que dos configuraciones de custodia no comparten archivos, directorios, formularios ni claves."""
    return validar_aislamiento_entre_configs(config_a, config_b)


# ---------------------------------------------------------------------------
# 3.2. Gestión de participantes
# ---------------------------------------------------------------------------


def alta_participante(sesion: Custodia) -> dict[str, Any]:
    """Da de alta una persona nueva y devuelve su código personal una sola vez."""
    codigo_personal = sesion.alta()
    person_id = sesion.reconocer(codigo_personal)
    return {
        "person_id": person_id,
        "codigo_personal": codigo_personal,
        "nota_codigo_unico": (
            "Guarde o entregue el código personal ahora en el contexto privado TEST: "
            "no se almacena en claro en la base, logs ni exportaciones y no puede recuperarse."
        ),
        "aviso_identidad": AVISO_IDENTIDAD_CODIGO,
    }


def reconocer_participante(sesion: Custodia, codigo_personal: str) -> dict[str, Any]:
    """Reconoce a un participante ya registrado sin crear una segunda identidad."""
    person_id = sesion.reconocer(codigo_personal.strip())
    detalle = consultas.detalle_participante(sesion, person_id)
    detalle["aviso_identidad"] = AVISO_IDENTIDAD_CODIGO
    return detalle


def listar_participantes(sesion: Custodia) -> list[dict[str, Any]]:
    return consultas.listar_participantes(sesion)


# ---------------------------------------------------------------------------
# 3.3. Gestión de parejas y episodios
# ---------------------------------------------------------------------------


def registrar_episodio(sesion: Custodia, person_h_id: str, person_m_id: str) -> dict[str, Any]:
    """Registra un episodio nuevo con posiciones explícitas H/M y emite dos invitaciones."""
    episodio_id, invitaciones = sesion.nuevo_episodio(
        {"H": person_h_id.strip(), "M": person_m_id.strip()}
    )
    detalle = consultas.detalle_episodio(sesion, episodio_id)
    aviso_q14 = (
        "ATENCIÓN Q14: este par ya tenía al menos otro episodio registrado. "
        "Todos los episodios del par se conservan en estado REVISION_Q14 sin seleccionar "
        "por satisfacción ni por orden de llegada."
        if detalle["en_q14"]
        else None
    )
    return {
        "relationship_id": episodio_id,
        "pair_id": detalle["pair_id"],
        "estado": detalle["estado"],
        "en_q14": detalle["en_q14"],
        "episodios_en_par": detalle["episodios_en_par"],
        "aviso_q14": aviso_q14,
        "miembros": {"H": person_h_id.strip(), "M": person_m_id.strip()},
        "invitaciones_emitidas": invitaciones,
        "nota_codigos": (
            "Los códigos de invitación se muestran una sola vez al emitirlos y no se guardan "
            "en claro en la base, logs, listados ni configuraciones."
        ),
        "instrucciones_entrega": INSTRUCCIONES_ENTREGA_PRIVADA,
    }


def listar_pares(sesion: Custodia) -> list[dict[str, Any]]:
    return consultas.listar_pares(sesion)


def listar_episodios(sesion: Custodia) -> list[dict[str, Any]]:
    return consultas.listar_episodios(sesion)


def consultar_episodio(sesion: Custodia, relationship_id: str) -> dict[str, Any]:
    return consultas.detalle_episodio(sesion, relationship_id.strip())


# ---------------------------------------------------------------------------
# 3.4. Invitaciones
# ---------------------------------------------------------------------------


def listar_invitaciones(
    sesion: Custodia,
    *,
    episodio: str | None = None,
    solo_vigentes: bool = False,
) -> list[dict[str, Any]]:
    return consultas.listar_invitaciones(
        sesion,
        episodio=episodio.strip() if episodio else None,
        solo_vigentes=solo_vigentes,
    )


def revocar_invitacion(
    sesion: Custodia,
    *,
    invitation_id: str | None = None,
    codigo: str | None = None,
    confirmada: bool = False,
    solo_sin_uso: bool = False,
) -> dict[str, Any]:
    """Revoca una invitación abierta por ID interno o por código en claro, sin reconstruir códigos."""
    _exigir(confirmada, "La revocación requiere confirmación explícita")
    _exigir(
        bool(invitation_id) ^ bool(codigo),
        "Indique exactamente invitation_id o codigo para revocar la invitación",
    )
    if invitation_id:
        inv_id = invitation_id.strip()
        sesion.revocar_por_id(inv_id, solo_sin_uso=solo_sin_uso)
        return {
            "revocada": True,
            "invitation_id": inv_id,
            "aviso": "Invitación revocada en base y diario. No puede reactivarse ni recuperarse el código anterior.",
        }
    _exigir(not solo_sin_uso, "La revocación condicionada requiere ID")
    sesion.revocar(codigo.strip())
    return {
        "revocada": True,
        "invitation_id": None,
        "aviso": "Invitación revocada en base y diario. No se guarda el código presentado.",
    }


def reemitir_invitacion(
    sesion: Custodia,
    relationship_id: str,
    person_id: str,
    *,
    confirmada: bool = False,
) -> dict[str, Any]:
    """Reemite una nueva invitación solo si no existe otra abierta ni bloqueo."""
    _exigir(confirmada, "La reemisión requiere confirmación explícita")
    rid = relationship_id.strip()
    pid = person_id.strip()
    nuevo_codigo = sesion.emitir(rid, pid)
    detalle = consultas.detalle_episodio(sesion, rid)
    rol = next((r for r, info in detalle["miembros"].items() if info["person_id"] == pid), None)
    return {
        "relationship_id": rid,
        "person_id": pid,
        "role_hm": rol,
        "codigo_invitacion": nuevo_codigo,
        "estado_episodio": detalle["estado"],
        "nota_codigo_unico": (
            "El nuevo código se muestra una sola vez y requiere nueva evidencia de consentimiento "
            "si procede. No recupera el código revocado."
        ),
        "instrucciones_entrega": INSTRUCCIONES_ENTREGA_PRIVADA,
    }


# ---------------------------------------------------------------------------
# 3.5. Consentimientos
# ---------------------------------------------------------------------------


def consultar_consentimientos(
    sesion: Custodia,
    *,
    episodio: str | None = None,
    invitation_id: str | None = None,
) -> dict[str, Any]:
    return consultas.consultar_consentimientos(
        sesion,
        episodio=episodio.strip() if episodio else None,
        invitation_id=invitation_id.strip() if invitation_id else None,
    )


def simular_consentimiento_test(
    sesion: Custodia,
    codigo_invitacion: str,
    *,
    decision: bool,
    version: str,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    confirmada_simulacion_test: bool = False,
    entorno: str = ENTORNO_TEST,
) -> dict[str, Any]:
    """Registra una evidencia de consentimiento explícitamente marcada como simulación ficticia."""
    _exigir(
        confirmada_simulacion_test,
        "Debe confirmar explícitamente que se trata de una simulación ficticia (no consentimiento real)",
    )
    ent = validar_entorno_operativo(entorno)
    validar_version_aviso(version, entorno=ent)
    evidence_id = sesion.registrar_consentimiento(
        codigo_invitacion.strip(),
        decision=decision,
        version=version,
        desde=desde,
        hasta=hasta,
    )
    return {
        "evidence_id": evidence_id,
        "decision": decision,
        "version": version,
        "ambito": "ESTUDIO_A",
        "entorno": ent,
        "simulacion_test": True,
        "aviso": (
            "SOLO_SIMULACION_TEST: esta acción sirve únicamente para demostraciones en ensayo. "
            "En recogida, las evidencias deben proceder del flujo de recepción del formulario."
        ),
    }


# ---------------------------------------------------------------------------
# 3.6. Recepción de lotes ficticios
# ---------------------------------------------------------------------------


def inspeccionar_lote_test(
    lote_path: str | Path,
    *,
    entorno_esperado: str | None = None,
) -> dict[str, Any]:
    """Valida el manifiesto y la estructura de un lote JSON externo ficticio antes de recibirlo."""
    if entorno_esperado is not None:
        validar_entorno_operativo(entorno_esperado)
    ruta = Path(lote_path)
    fixture = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "forms_a_e3_test.json"
    es_fixture = False
    try:
        es_fixture = (not ruta.is_symlink()) and ruta.resolve() == fixture.resolve()
    except OSError:
        es_fixture = False
    if es_fixture and entorno_esperado == ENTORNO_PREPRODUCCION:
        raise ErrorCustodia(
            "Aislamiento de entornos: la fixture TEST no puede reutilizarse directamente en PREPRODUCCION"
        )

    try:
        from . import flujo_test

        formulario, manifiesto, listar, ids = flujo_test._leer(fixture if es_fixture else ruta)
        spec = forms_hm.load_forms_spec()
        forms_api._contrato(formulario, manifiesto, spec, entorno_esperado=entorno_esperado)
        # Recorrer páginas en memoria para validar paginación y contar sin escribir nada.
        paginas = 0
        respuestas = 0
        marcas = set()
        token = None
        vistos_tokens = set()
        while True:
            params = {"formId": manifiesto["form_id"], "pageSize": 100}
            if token is not None:
                params["pageToken"] = token
            pagina = listar(**params)
            paginas += 1
            resps = pagina.get("responses", [])
            respuestas += len(resps)
            for r in resps:
                if isinstance(r, dict) and "lastSubmittedTime" in r:
                    marcas.add(r["lastSubmittedTime"])
            token = pagina.get("nextPageToken") or ""
            if not token:
                break
            _exigir(token not in vistos_tokens, "Ciclo de paginación detectado")
            vistos_tokens.add(token)
    except ErrorCustodia:
        raise
    except Exception:
        raise ErrorCustodia(
            "Lote TEST inválido: verifique que el archivo es externo, cumple el contrato "
            "Forms TEST (entorno=TEST, perfil=GIT, prefijo TEST-) y tiene las 80 preguntas."
        ) from None

    return {
        "lote": str(fixture if es_fixture else ruta.resolve()),
        "es_fixture_referencia": es_fixture,
        "entorno": manifiesto["entorno"],
        "perfil": manifiesto["perfil"],
        "form_id": manifiesto["form_id"],
        "notice_version": manifiesto["notice_version"],
        "timezone": manifiesto["timezone"],
        "manifest_version": manifiesto.get("manifest_version", "1.0-simulado"),
        "normalized_spec_sha256": manifiesto.get("normalized_spec_sha256"),
        "num_paginas": paginas,
        "num_respuestas": respuestas,
        "ids_unicos": len(ids),
        "respuestas_con_misma_marca_temporal": respuestas > len(marcas),
        "valido": True,
    }


def consultar_registro_formularios_test(
    registry_path: str | Path | None = None,
) -> dict[str, Any]:
    """Devuelve el registro explícito de instancias Google Forms autorizadas y bloqueadas en TEST."""
    try:
        return forms_manifest.cargar_registro_test(registry_path)
    except (OSError, ValueError, json.JSONDecodeError) as err:
        raise ErrorCustodia(f"No se pudo cargar el registro de formularios TEST: {err}") from None


def congelar_manifiesto_formulario_test(
    ruta_form_json: str | Path,
    ruta_salida: str | Path,
    *,
    notice_version: str,
    timezone_str: str = "Europe/Madrid",
    revisado_por: str = "Equipo TFG",
    evidencia_revision: str = "Congelación P2.03 desde forms.get",
    registry_path: str | Path | None = None,
    sobrescribir: bool = False,
) -> dict[str, Any]:
    """Congela un manifiesto v2.0 desde un JSON `forms.get` verificando el registro TEST."""
    origen = Path(ruta_form_json)
    destino = Path(ruta_salida)
    _exigir(origen.is_file(), "El archivo JSON del formulario no existe")
    _exigir(destino.suffix.casefold() == ".json", "El manifiesto de salida debe tener extensión .json")
    try:
        form = json.loads(origen.read_text(encoding="utf-8-sig"))
        manifiesto = forms_manifest.construir_manifiesto_desde_forms_get(
            form,
            notice_version=notice_version,
            timezone_str=timezone_str,
            revisado_por=revisado_por,
            evidencia_revision=evidencia_revision,
            registry_path=registry_path,
        )
        escribir_archivo_privado(destino, json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n",
                                 sobrescribir=sobrescribir)
    except FileExistsError:
        raise ErrorCustodia("El manifiesto de destino ya existe; use --sobrescribir si procede") from None
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as err:
        raise ErrorCustodia(f"No se pudo congelar el manifiesto del formulario: {err}") from None
    return {
        "estado": "CONGELADO_TEST",
        "output": str(destino.resolve()),
        "form_id": manifiesto["form_id"],
        "alias_instancia": manifiesto["alias_instancia"],
        "notice_version": manifiesto["notice_version"],
        "timezone": manifiesto["timezone"],
        "preguntas": len(manifiesto["question_ids"]),
        "secciones": len(manifiesto["sections"]),
        "saltos_condicionales": len(manifiesto["conditional_jumps"]),
        "normalized_spec_sha256": manifiesto["normalized_spec_sha256"],
    }


def verificar_formulario_manifiesto_test(
    ruta_form_json: str | Path,
    ruta_manifiesto: str | Path,
    *,
    registry_path: str | Path | None = None,
) -> dict[str, Any]:
    """Contrasta un JSON `forms.get` contra un manifiesto congelado v2.0."""
    origen = Path(ruta_form_json)
    man_path = Path(ruta_manifiesto)
    _exigir(origen.is_file(), "El archivo JSON del formulario no existe")
    _exigir(man_path.is_file(), "El archivo de manifiesto congelado no existe")
    try:
        form = json.loads(origen.read_text(encoding="utf-8-sig"))
        manifiesto = json.loads(man_path.read_text(encoding="utf-8-sig"))
        resultado = forms_manifest.verificar_formulario_contra_manifiesto(
            form,
            manifiesto,
            registry_path=registry_path,
        )
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as err:
        raise ErrorCustodia(f"No se pudo verificar el formulario contra el manifiesto: {err}") from None
    return resultado.to_dict()


# ---------------------------------------------------------------------------
# 3.6b. Integración autenticada con Google Forms API en modo TEST (P2.04 / P2.05)
# ---------------------------------------------------------------------------


def autorizar_google_forms_test(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    *,
    abrir_navegador: bool = True,
    http_fn: gfc.HttpTransport | None = None,
    callback_url_fn: Any = None,
) -> dict[str, Any]:
    """Ejecuta autorización OAuth 2.0 de escritorio (solo lectura Forms) y guarda el token fuera de Git."""
    try:
        kwargs: dict[str, Any] = {"abrir_navegador": abrir_navegador}
        if http_fn is not None:
            kwargs["http_fn"] = http_fn
        if callback_url_fn is not None:
            kwargs["callback_url_fn"] = callback_url_fn
        return gfc.autorizar_escritorio(ruta_credenciales, ruta_token, **kwargs)
    except (ErrorCustodia, gfc.ErrorGoogleForms) as err:
        raise ErrorCustodia(str(err)) from None


def diagnosticar_google_forms_test(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    *,
    form_id: str | None = None,
    probar_lectura: bool = False,
    registry_path: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Diagnostica credenciales/token y, opcionalmente, verifica lectura real sobre un formId TEST."""
    diag = gfc.diagnostico_credenciales(ruta_credenciales, ruta_token)
    if probar_lectura:
        _exigir(bool(form_id and form_id.strip()), "Indique --form-id para probar la lectura en Google Forms API")
        try:
            kwargs: dict[str, Any] = {"registry_path": registry_path}
            if http_fn is not None:
                kwargs["http_fn"] = http_fn
            cliente = gfc.GoogleFormsClient(ruta_credenciales, ruta_token, **kwargs)
            diag["prueba_lectura"] = cliente.probar_lectura(form_id.strip())
        except gfc.ErrorAutenticacionGoogle as err:
            diag["requiere_reautorizacion"] = err.requiere_reautorizacion
            diag["prueba_lectura"] = {"conexion_ok": False, "motivo": str(err)}
        except (ErrorCustodia, gfc.ErrorGoogleForms) as err:
            diag["prueba_lectura"] = {"conexion_ok": False, "motivo": str(err)}
    return diag


def congelar_manifiesto_desde_google_test(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    form_id: str,
    notice_version: str,
    ruta_salida: str | Path,
    *,
    timezone_str: str = "Europe/Madrid",
    revisado_por: str = "Equipo TFG",
    evidencia_revision: str = "Captura autenticada forms.get en P2",
    registry_path: str | Path | None = None,
    sobrescribir: bool = False,
    guardar_form_json: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Consulta `forms.get(formId)` autenticado y congela el manifiesto v2.0 sin inventar IDs."""
    destino = Path(ruta_salida)
    _exigir(destino.suffix.casefold() == ".json", "El manifiesto de salida debe tener extensión .json")
    try:
        kwargs: dict[str, Any] = {"registry_path": registry_path}
        if http_fn is not None:
            kwargs["http_fn"] = http_fn
        cliente = gfc.GoogleFormsClient(ruta_credenciales, ruta_token, **kwargs)
        formulario = cliente.obtener_formulario(form_id.strip())
        if guardar_form_json is not None:
            escribir_archivo_privado(
                guardar_form_json,
                json.dumps(formulario, ensure_ascii=False, indent=2) + "\n",
                sobrescribir=sobrescribir,
            )
        manifiesto = forms_manifest.construir_manifiesto_desde_forms_get(
            formulario,
            notice_version=notice_version,
            timezone_str=timezone_str,
            revisado_por=revisado_por,
            evidencia_revision=evidencia_revision,
            registry_path=registry_path,
        )
        escribir_archivo_privado(destino, json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n",
                                 sobrescribir=sobrescribir)
    except FileExistsError:
        raise ErrorCustodia("El manifiesto de destino ya existe; use --sobrescribir si procede") from None
    except (ErrorCustodia, gfc.ErrorGoogleForms, ValueError, OSError) as err:
        raise ErrorCustodia(f"No se pudo congelar el manifiesto desde Google Forms API: {err}") from None
    return {
        "estado": "CONGELADO_DESDE_GOOGLE_API_TEST",
        "output": str(destino.resolve()),
        "form_id": manifiesto["form_id"],
        "alias_instancia": manifiesto["alias_instancia"],
        "notice_version": manifiesto["notice_version"],
        "timezone": manifiesto["timezone"],
        "preguntas": len(manifiesto["question_ids"]),
        "secciones": len(manifiesto["sections"]),
        "saltos_condicionales": len(manifiesto["conditional_jumps"]),
        "normalized_spec_sha256": manifiesto["normalized_spec_sha256"],
    }


def verificar_formulario_google_test(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    ruta_manifiesto: str | Path,
    *,
    registry_path: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Descarga `forms.get` vivo y lo contrasta contra el manifiesto congelado v2.0."""
    man_path = Path(ruta_manifiesto)
    _exigir(man_path.is_file(), "El archivo de manifiesto congelado no existe")
    try:
        manifiesto = json.loads(man_path.read_text(encoding="utf-8-sig"))
        kwargs: dict[str, Any] = {"registry_path": registry_path}
        if http_fn is not None:
            kwargs["http_fn"] = http_fn
        cliente = gfc.GoogleFormsClient(ruta_credenciales, ruta_token, **kwargs)
        formulario = cliente.obtener_formulario(str(manifiesto["form_id"]))
        res = forms_manifest.verificar_formulario_contra_manifiesto(
            formulario,
            manifiesto,
            registry_path=registry_path,
        )
    except (ErrorCustodia, gfc.ErrorGoogleForms, ValueError, KeyError, OSError, json.JSONDecodeError) as err:
        raise ErrorCustodia(f"No se pudo verificar el formulario en Google Forms API: {err}") from None
    return res.to_dict()


def _resolver_referencias_google(
    config: ConfigCustodia | None,
    *,
    ruta_credenciales: str | Path | None = None,
    ruta_token: str | Path | None = None,
    ruta_manifiesto: str | Path | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    if config is not None:
        validar_entorno_operativo(config.entorno)
    cred = ruta_credenciales if ruta_credenciales is not None else (
        config.google_ruta_credenciales if config is not None else None
    )
    tok = ruta_token if ruta_token is not None else (
        config.google_ruta_token if config is not None else None
    )
    man = ruta_manifiesto if ruta_manifiesto is not None else (
        config.google_ruta_manifiesto if config is not None else None
    )
    fid = form_id if form_id is not None else (
        config.google_form_id if config is not None else None
    )
    return {
        "credenciales": Path(cred) if cred is not None else None,
        "token": Path(tok) if tok is not None else None,
        "manifiesto": Path(man) if man is not None else None,
        "form_id": str(fid).strip() if fid is not None and str(fid).strip() else None,
    }


def _reconciliar_respuestas_ausentes(
    sesion: Custodia,
    form_id: str,
    paginas: list[dict[str, Any]],
) -> dict[str, Any]:
    """Comprueba tras una descarga COMPLETA si desapareció alguna respuesta previamente aceptada.

    Nunca debe llamarse tras una descarga fallida o parcial: una descarga incompleta no demuestra borrado.
    """
    presentes_nativas = {
        _mac(sesion._key, "nativa", form_id, str(resp["responseId"]))
        for pag in paginas
        for resp in pag.get("responses", [])
        if isinstance(resp, dict) and resp.get("responseId")
    }
    form_mac = _mac(sesion._key, "formulario", form_id)
    with sesion._transaccion() as db:
        if not consultas._tiene_tabla(db, "forms_historial"):
            return {
                "verificada_descarga_completa": True,
                "aceptadas_revisadas": 0,
                "ausentes_inesperadas_count": 0,
                "ausentes_retiradas_count": 0,
                "episodios_ausentes_inesperados": [],
                "episodios_ausentes_retirados": [],
                "incidencias_creadas": [],
            }
        filas = db.execute(
            """SELECT h.nativa, h.revision, i.relationship_id, m.role_hm,
                      EXISTS (SELECT 1 FROM bloqueos b WHERE b.relationship_id = i.relationship_id) AS retirado
               FROM forms_historial h
               JOIN envios e USING(envio_id)
               JOIN invitaciones i USING(invitation_id)
               JOIN miembros m USING(relationship_id, person_id)
               WHERE h.formulario = ? AND h.estado = 'ACEPTADA'
               ORDER BY i.relationship_id ASC, m.role_hm ASC""",
            (form_mac,),
        ).fetchall()

    inesperadas: list[dict[str, Any]] = []
    retiradas: list[dict[str, Any]] = []
    incidencias_creadas: list[str] = []
    for nativa, rev, rid, rol, retirado in filas:
        if nativa in presentes_nativas:
            continue
        ref_evento = f"ausente-forms-{rev.hex()[:16]}"
        if retirado:
            retiradas.append({"relationship_id": rid, "role_hm": rol, "referencia": ref_evento})
            continue
        inesperadas.append({"relationship_id": rid, "role_hm": rol, "referencia": ref_evento})
        antes = {i["incident_id"] for i in consultas.listar_incidencias(sesion, episodio=rid)}
        inc_id = sesion.incidencia("VINCULACION", ref_evento, episodio=rid)
        if inc_id not in antes:
            _registrar_nota_incidencia(
                sesion,
                inc_id,
                "REGISTRO",
                "VERIFICACION_ADMINISTRATIVA",
                "Respuesta aceptada ausente en barrido completo de Google Forms sin retirada previa",
            )
            incidencias_creadas.append(inc_id)

    return {
        "verificada_descarga_completa": True,
        "aceptadas_revisadas": len(filas),
        "ausentes_inesperadas_count": len(inesperadas),
        "ausentes_retiradas_count": len(retiradas),
        "episodios_ausentes_inesperados": inesperadas,
        "episodios_ausentes_retirados": retiradas,
        "incidencias_creadas": incidencias_creadas,
    }


def sincronizar_google_forms_test(
    sesion: Custodia,
    config: ConfigCustodia,
    ruta_credenciales: str | Path | None = None,
    ruta_token: str | Path | None = None,
    ruta_manifiesto: str | Path | None = None,
    *,
    guardar_lote: str | Path | None = None,
    conservar_lote_temporal: bool = False,
    registry_path: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Sincronización manual completa desde Google Forms API (TEST o PREPRODUCCION) hacia custodia E1 + E2."""
    validar_correspondencia_sesion_config(sesion, config)
    entorno_act = validar_entorno_operativo(config.entorno)
    refs = _resolver_referencias_google(
        config,
        ruta_credenciales=ruta_credenciales,
        ruta_token=ruta_token,
        ruta_manifiesto=ruta_manifiesto,
    )
    _exigir(refs["credenciales"] is not None, "Falta la ruta externa de credenciales OAuth de Google")
    _exigir(refs["token"] is not None, "Falta la ruta externa del token OAuth de Google")
    _exigir(refs["manifiesto"] is not None, "Falta la ruta del manifiesto congelado del formulario")

    man_path = refs["manifiesto"]
    _exigir(man_path.is_file(), "El archivo de manifiesto congelado no existe")
    try:
        manifiesto = json.loads(man_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as err:
        raise ErrorCustodia(f"No se pudo leer el manifiesto congelado: {err}") from None

    entorno_man = str(manifiesto.get("entorno") or "").strip().upper()
    _exigir(
        entorno_man == entorno_act,
        f"Aislamiento de entornos: el manifiesto pertenece a '{entorno_man or 'DESCONOCIDO'}' "
        f"y la instancia activa es '{entorno_act}'",
    )

    form_id_man = str(manifiesto.get("form_id") or "").strip()
    _exigir(bool(form_id_man), "El manifiesto congelado no indica un form_id válido")
    if refs["form_id"] is not None:
        _exigir(
            refs["form_id"] == form_id_man,
            f"El form_id configurado en la sesión {entorno_act} no coincide con el manifiesto congelado",
        )

    try:
        forms_manifest.validar_form_id_entorno(
            form_id_man,
            entorno=entorno_act,
            notice_version=manifiesto.get("notice_version"),
            timezone_str=manifiesto.get("timezone"),
            registry_path=registry_path,
        )
    except ValueError as err:
        _registrar_sync_google(
            sesion,
            form_id=form_id_man,
            estado="ERROR_VERIFICACION",
            detalle=str(err),
        )
        raise ErrorCustodia(f"Sincronización Google Forms {entorno_act} bloqueada: {err}") from None

    # Validar destino de guardado de lote ANTES de descargar o escribir nada.
    archivos_extra = tuple(
        p for p in (refs["credenciales"], refs["token"], refs["manifiesto"]) if p is not None
    )
    dirs_extra = tuple(
        p.parent for p in (refs["credenciales"], refs["token"]) if p is not None
    )
    destino_lote: Path | None = None
    if guardar_lote is not None:
        destino_lote = validar_destino_lote_nuevo(
            config,
            guardar_lote,
            archivos_extra_protegidos=archivos_extra,
            directorios_extra_protegidos=dirs_extra,
        )
    elif conservar_lote_temporal and config.google_retencion_lote_horas > 0:
        etiqueta = (
            f"{PREFIJO_LOTE_TMP_GOOGLE}"
            + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            + "_"
            + secrets.token_hex(3)
            + ".json"
        )
        destino_lote = validar_destino_lote_nuevo(
            config,
            config.dir_lotes / etiqueta,
            archivos_extra_protegidos=archivos_extra,
            directorios_extra_protegidos=dirs_extra,
        )

    try:
        kwargs: dict[str, Any] = {"entorno": entorno_act, "registry_path": registry_path}
        if http_fn is not None:
            kwargs["http_fn"] = http_fn
        cliente = gfc.GoogleFormsClient(refs["credenciales"], refs["token"], **kwargs)
        formulario, paginas, verif = cliente.descargar_lote_validable_e2(manifiesto)
    except gfc.ErrorAutenticacionGoogle as err:
        _registrar_sync_google(
            sesion,
            form_id=form_id_man,
            estado="ERROR_AUTH",
            detalle=str(err),
        )
        raise ErrorCustodia(f"Sincronización Google Forms TEST bloqueada: {err}") from None
    except gfc.ErrorRedGoogle as err:
        _registrar_sync_google(
            sesion,
            form_id=form_id_man,
            estado="ERROR_RED",
            detalle="Descarga incompleta o error de red; no se infiere borrado de respuestas",
        )
        raise ErrorCustodia(
            f"Sincronización Google Forms TEST interrumpida por error de red (sin inferir borrados): {err}"
        ) from None
    except (ErrorCustodia, gfc.ErrorGoogleForms, ValueError, KeyError, OSError, json.JSONDecodeError) as err:
        _registrar_sync_google(
            sesion,
            form_id=form_id_man,
            estado="ERROR_VERIFICACION",
            detalle=str(err),
        )
        raise ErrorCustodia(f"Sincronización Google Forms TEST bloqueada: {err}") from None

    # Purgar lotes temporales vencidos antes de escribir el nuevo lote validado sin sobrescribir.
    purga = purgar_lotes_temporales_google(config)
    ruta_lote_guardado: str | None = None
    if destino_lote is not None:
        destino_lote = validar_destino_lote_nuevo(
            config,
            destino_lote,
            archivos_extra_protegidos=archivos_extra,
            directorios_extra_protegidos=dirs_extra,
        )
        lote_json = {"manifiesto": manifiesto, "formulario": formulario, "paginas": paginas}
        guardado = escribir_archivo_privado(
            destino_lote,
            json.dumps(lote_json, ensure_ascii=False),
            sobrescribir=False,
        )
        ruta_lote_guardado = str(guardado)

    crear_directorio_privado(config.informes.parent)
    listar = gfc.crear_listador_desde_paginas(form_id_man, paginas)

    antes_ep = {e["relationship_id"]: e["estado"] for e in consultas.listar_episodios(sesion)}
    antes_hist = _conteos_historial_e2(sesion)
    antes_inc = {i["incident_id"] for i in consultas.listar_incidencias(sesion)}
    try:
        resumen = recepcion.recibir_test(
            sesion,
            config.informes,
            formulario,
            manifiesto,
            listar,
            entorno_esperado=entorno_act,
        )
    except ErrorCustodia as err:
        _registrar_sync_google(
            sesion,
            form_id=form_id_man,
            estado="ERROR_RECEPCION",
            huella_verificada=verif.huella_observada,
            paginas=len(paginas),
            detalle=str(err),
        )
        raise

    if resumen.altas > 0:
        rids_pag = [
            str(r["responseId"])
            for pag in paginas
            for r in pag.get("responses", [])
            if isinstance(r, dict) and r.get("responseId")
        ]
        if rids_pag:
            ciclo_vida.registrar_correspondencia_remota_lote(sesion, form_id_man, rids_pag)

    reconciliacion = _reconciliar_respuestas_ausentes(sesion, form_id_man, paginas)
    despues_ep_lista = consultas.listar_episodios(sesion)
    despues_hist = _conteos_historial_e2(sesion)
    despues_inc = consultas.listar_incidencias(sesion)
    incidencias_nuevas = [i for i in despues_inc if i["incident_id"] not in antes_inc]

    codigos_inv_nuevos = max(0, despues_hist.get("CODIGO_INVALIDO", 0) - antes_hist.get("CODIGO_INVALIDO", 0))
    rechazadas_sync = (
        resumen.negativas
        + resumen.sin_evidencia
        + resumen.reenvios
        + resumen.revision
    )
    sync_id = _registrar_sync_google(
        sesion,
        form_id=form_id_man,
        estado="OK",
        huella_verificada=verif.huella_observada,
        paginas=len(paginas),
        descargadas=resumen.leidas,
        aceptadas=resumen.altas,
        repetidas=resumen.repetidas,
        rechazadas=rechazadas_sync,
        en_cuarentena=resumen.ediciones,
        ausentes_inesperadas=reconciliacion["ausentes_inesperadas_count"],
        ausentes_retiradas=reconciliacion["ausentes_retiradas_count"],
        detalle=(
            f"Sync completa OK: {resumen.leidas} leidas, {resumen.altas} altas, "
            f"{resumen.repetidas} repetidas, {resumen.ediciones} cuarentena"
        ),
    )

    episodios_afectados = [
        {
            "relationship_id": e["relationship_id"],
            "estado_anterior": antes_ep.get(e["relationship_id"]),
            "estado_actual": e["estado"],
            "total_envios": e["total_envios"],
            "en_cuarentena": e["en_cuarentena"],
            "en_q14": e["en_q14"],
        }
        for e in despues_ep_lista
        if antes_ep.get(e["relationship_id"]) != e["estado"]
        or any(i["relationship_id"] == e["relationship_id"] for i in incidencias_nuevas)
    ]

    return {
        "sincronizacion_ok": True,
        "sync_id": sync_id,
        "entorno": entorno_act,
        "form_id": form_id_man,
        "notice_version": manifiesto["notice_version"],
        "huella_verificada": verif.huella_observada,
        "num_paginas_descargadas": len(paginas),
        "lote_guardado": ruta_lote_guardado,
        "purga_lotes_temporales": purga,
        "resumen": asdict(resumen),
        "codigos_invalidos_nuevos": codigos_inv_nuevos,
        "rechazadas_en_esta_sync": rechazadas_sync,
        "incidencias_nuevas_count": len(incidencias_nuevas),
        "incidencias_nuevas": [
            {
                "incident_id": i["incident_id"],
                "tipo": i["tipo"],
                "relationship_id": i["relationship_id"],
                "estado": i["estado"],
                "motivo_sanitizado": i["motivo_sanitizado"],
            }
            for i in incidencias_nuevas
        ],
        "reconciliacion_ausencias": reconciliacion,
        "episodios_afectados": episodios_afectados,
        "historial_acumulado": despues_hist,
    }


def estado_sincronizacion_google_test(
    sesion: Custodia,
    config: ConfigCustodia | None = None,
    *,
    limite: int = 10,
) -> dict[str, Any]:
    """Devuelve el estado de sincronización Google Forms TEST y configuración externa asociada."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    estado = consultas.estado_sincronizacion_google(sesion, limite=limite)
    if config is not None:
        lotes_tmp = []
        if config.dir_lotes.is_dir():
            lotes_tmp = sorted(
                p.name
                for p in config.dir_lotes.iterdir()
                if p.is_file() and p.name.startswith(PREFIJO_LOTE_TMP_GOOGLE)
            )
        estado["configuracion_google"] = {
            "form_id": config.google_form_id,
            "form_url_configurada": config.google_form_url is not None,
            "ruta_credenciales": str(config.google_ruta_credenciales) if config.google_ruta_credenciales else None,
            "credenciales_presentes": bool(
                config.google_ruta_credenciales and config.google_ruta_credenciales.is_file()
            ),
            "ruta_token": str(config.google_ruta_token) if config.google_ruta_token else None,
            "token_presente": bool(config.google_ruta_token and config.google_ruta_token.is_file()),
            "ruta_manifiesto": str(config.google_ruta_manifiesto) if config.google_ruta_manifiesto else None,
            "manifiesto_presente": bool(
                config.google_ruta_manifiesto and config.google_ruta_manifiesto.is_file()
            ),
            "retencion_lote_horas": config.google_retencion_lote_horas,
            "lotes_temporales_actuales": len(lotes_tmp),
        }
    return estado


def resultados_agregados_google_test(
    sesion: Custodia,
    config: ConfigCustodia | None = None,
) -> dict[str, Any]:
    """Devuelve contadores agregados de importación P2.06 sin contenido íntimo ni códigos."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    datos = consultas.resultados_agregados_importacion(sesion)
    if config is not None:
        datos["form_id_configurado"] = config.google_form_id
        datos["retencion_lote_horas"] = config.google_retencion_lote_horas
    return datos


def reconciliar_google_forms_test(
    sesion: Custodia,
    config: ConfigCustodia,
    *,
    ejecutar_sincronizacion: bool = False,
    ruta_credenciales: str | Path | None = None,
    ruta_token: str | Path | None = None,
    ruta_manifiesto: str | Path | None = None,
    registry_path: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Revisa incidencias, cuarentenas, retiradas pendientes y opcionalmente reconcilia con Google Forms."""
    validar_correspondencia_sesion_config(sesion, config)
    sync_res = None
    if ejecutar_sincronizacion:
        sync_res = sincronizar_google_forms_test(
            sesion,
            config,
            ruta_credenciales=ruta_credenciales,
            ruta_token=ruta_token,
            ruta_manifiesto=ruta_manifiesto,
            registry_path=registry_path,
            http_fn=http_fn,
        )
    incidencias = consultas.listar_incidencias(sesion)
    abiertas = [i for i in incidencias if i["estado"] != "RESUELTA"]
    por_tipo: dict[str, int] = {}
    for inc in abiertas:
        por_tipo[inc["tipo"]] = por_tipo.get(inc["tipo"], 0) + 1
    episodios = consultas.listar_episodios(sesion)
    cuarentena = [e for e in episodios if e["en_cuarentena"]]
    q14 = [e for e in episodios if e["en_q14"]]
    retiradas = consultas.listar_retiradas(sesion)
    retiradas_pendientes = [r for r in retiradas if r["propagaciones_pendientes"]]
    return {
        "entorno": "TEST",
        "sincronizacion_ejecutada": sync_res is not None,
        "resultado_sincronizacion": sync_res,
        "incidencias_abiertas_total": len(abiertas),
        "incidencias_abiertas_por_tipo": por_tipo,
        "incidencias_abiertas": abiertas,
        "episodios_en_cuarentena": [e["relationship_id"] for e in cuarentena],
        "episodios_en_q14": [e["relationship_id"] for e in q14],
        "retiradas_con_propagacion_pendiente": [
            {
                "withdrawal_id": r["withdrawal_id"],
                "alcance": r["alcance"],
                "propagaciones_pendientes": r["propagaciones_pendientes"],
            }
            for r in retiradas_pendientes
        ],
        "reglas_reconciliacion": [
            "Las ediciones posteriores nunca sobrescriben el informe aceptado: permanecen en cuarentena.",
            "Una respuesta ausente en una descarga fallida o parcial nunca demuestra borrado.",
            "Las parejas repetidas (Q14) y ediciones quedan bloqueadas hasta regla metodológica aprobada.",
            "Los códigos incorrectos, revocados o ya usados no se incorporan al estudio.",
        ],
    }


def configurar_google_forms_test(
    config: ConfigCustodia,
    *,
    google_form_id: str | None = None,
    google_form_url: str | None = None,
    google_ruta_credenciales: str | Path | None = None,
    google_ruta_token: str | Path | None = None,
    google_ruta_manifiesto: str | Path | None = None,
    google_retencion_lote_horas: int | None = None,
    ruta_config_json: str | Path | None = None,
) -> tuple[ConfigCustodia, Path | None]:
    """Actualiza las referencias externas de Google Forms TEST en ConfigCustodia sin guardar secretos."""
    nueva = ConfigCustodia(
        entorno=config.entorno,
        instancia_id=config.instancia_id,
        version_contrato=config.version_contrato,
        descripcion=config.descripcion,
        base=config.base,
        diario=config.diario,
        informes=config.informes,
        archivo_clave=config.archivo_clave,
        dir_copias=config.dir_copias,
        dir_lotes=config.dir_lotes,
        dir_exportaciones=config.dir_exportaciones,
        dir_temporales=config.dir_temporales,
        zona_horaria=config.zona_horaria,
        version_aviso_defecto=config.version_aviso_defecto,
        google_form_id=google_form_id if google_form_id is not None else config.google_form_id,
        google_form_url=google_form_url if google_form_url is not None else config.google_form_url,
        google_ruta_credenciales=(
            Path(google_ruta_credenciales)
            if google_ruta_credenciales is not None
            else config.google_ruta_credenciales
        ),
        google_ruta_token=(
            Path(google_ruta_token)
            if google_ruta_token is not None
            else config.google_ruta_token
        ),
        google_ruta_manifiesto=(
            Path(google_ruta_manifiesto)
            if google_ruta_manifiesto is not None
            else config.google_ruta_manifiesto
        ),
        google_retencion_lote_horas=(
            google_retencion_lote_horas
            if google_retencion_lote_horas is not None
            else config.google_retencion_lote_horas
        ),
        google_project_id=config.google_project_id,
        google_cuenta_autorizada_esperada=config.google_cuenta_autorizada_esperada,
    )
    guardada = None
    if ruta_config_json is not None:
        guardada = guardar_configuracion(nueva, ruta_config_json, sobrescribir=True)
    return nueva, guardada


def preparar_entrega_invitacion_test(
    config: ConfigCustodia | None,
    *,
    relationship_id: str,
    role_hm: str,
    codigo_invitacion: str,
) -> dict[str, Any]:
    """Prepara entrega separada de enlace limpio + código individual sin URL prefill ni correo."""
    url = config.google_form_url if config is not None else None
    return {
        "relationship_id": relationship_id,
        "role_hm": role_hm,
        "enlace_formulario_limpio": url,
        "codigo_invitacion_separado": codigo_invitacion,
        "codigo_en_url": False,
        "usa_correo_como_identificador": False,
        "instrucciones": INSTRUCCIONES_ENTREGA_PRIVADA,
    }


def plan_propagacion_retirada_google_test(
    sesion: Custodia,
    config: ConfigCustodia | None,
    withdrawal_id: str,
) -> dict[str, Any]:
    """Devuelve el procedimiento operativo P2.07 de retirada en custodia, Google Forms, copias y datasets."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    wid = withdrawal_id.strip()
    todas = consultas.listar_retiradas(sesion)
    ret = next((r for r in todas if r["withdrawal_id"] == wid), None)
    _exigir(ret is not None, "Retirada no encontrada")

    lotes_tmp = 0
    if config is not None and config.dir_lotes.is_dir():
        lotes_tmp = sum(
            1
            for p in config.dir_lotes.iterdir()
            if p.is_file() and p.name.startswith(PREFIJO_LOTE_TMP_GOOGLE)
        )

    return {
        "entorno": "TEST",
        "withdrawal_id": ret["withdrawal_id"],
        "person_id": ret["person_id"],
        "alcance": ret["alcance"],
        "episodios_bloqueados": ret["episodios_bloqueados"],
        "propagaciones_confirmadas": ret["propagaciones_confirmadas"],
        "propagaciones_pendientes": ret["propagaciones_pendientes"],
        "lotes_temporales_google_detectados": lotes_tmp,
        "limitacion_api_rest": (
            "La Google Forms REST API usada por el gestor es estrictamente de solo lectura "
            "(forms.body.readonly y forms.responses.readonly) y no elimina respuestas en Google."
        ),
        "procedimiento_ensayo_p2": [
            {
                "destino": "CUSTODIA",
                "estado": "CONFIRMADA" if "CUSTODIA" in ret["propagaciones_confirmadas"] else "PENDIENTE",
                "accion": "Bloqueo lógico irreversible ya aplicado en E1 y sellado en el diario inmutable.",
            },
            {
                "destino": "RECEPCION",
                "estado": "CONFIRMADA" if "RECEPCION" in ret["propagaciones_confirmadas"] else "PENDIENTE",
                "accion": (
                    "Eliminar manualmente la respuesta ficticia en Formulario A · TEST API "
                    "(interfaz de Google Forms o Apps Script controlado Form.deleteResponse(responseId)), "
                    "purgar lotes temporales locales en dir_lotes y ejecutar una sincronización completa "
                    "para verificar su ausencia. Advertencia: eliminar en Forms NO borra filas de ninguna "
                    "hoja vinculada (por eso el formulario no tiene hoja vinculada)."
                ),
            },
            {
                "destino": "ANALISIS",
                "estado": "CONFIRMADA" if "ANALISIS" in ret["propagaciones_confirmadas"] else "PENDIENTE",
                "accion": (
                    "Verificar que ningún conjunto en memoria o cuaderno de análisis retiene el episodio "
                    "bloqueado y regenerar cualquier matriz derivada desde una exportación limpia."
                ),
            },
            {
                "destino": "EXPORTACIONES",
                "estado": "CONFIRMADA" if "EXPORTACIONES" in ret["propagaciones_confirmadas"] else "PENDIENTE",
                "accion": (
                    "Comprobar con vigente_test que los paquetes previos quedan invalidados, retirar los "
                    "paquetes afectados de dir_exportaciones y regenerar una exportación vigente sin el episodio."
                ),
            },
        ],
        "nota_copias_y_p3": (
            "Las copias firmadas de E1 quedan protegidas por el diario inmutable (al restaurar se "
            "reaplica la retirada). El borrado físico irreversible en producción pertenece a P3 "
            "y exige política formal aprobada por tutor y DPD."
        ),
    }


def _resolver_destino_exportacion_nuevo(
    config: ConfigCustodia,
    *,
    destino: str | Path | None = None,
    nombre_salida: str | None = None,
    directorios_extra_protegidos: tuple[Path, ...] = (),
) -> Path:
    """Delega en la validación centralizada de config.py (restringida a dir_exportaciones)."""
    return validar_destino_exportacion_nuevo(
        config,
        destino=destino,
        nombre_salida=nombre_salida,
        directorios_extra_protegidos=directorios_extra_protegidos,
    )


def exportar_desde_google_forms_test(
    sesion: Custodia,
    config: ConfigCustodia,
    ruta_credenciales: str | Path | None = None,
    ruta_token: str | Path | None = None,
    ruta_manifiesto: str | Path | None = None,
    *,
    destino: str | Path | None = None,
    nombre_salida: str | None = None,
    registry_path: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Circuito completo sin intervención manual: Google Forms API TEST -> E1+E2 -> E3 (X/y/pliegues)."""
    validar_correspondencia_sesion_config(sesion, config)
    refs = _resolver_referencias_google(
        config,
        ruta_credenciales=ruta_credenciales,
        ruta_token=ruta_token,
        ruta_manifiesto=ruta_manifiesto,
    )
    archivos_extra = tuple(
        p for p in (refs["credenciales"], refs["token"], refs["manifiesto"]) if p is not None
    )
    dirs_extra = tuple(
        p.parent for p in (refs["credenciales"], refs["token"]) if p is not None
    )
    etiqueta_tmp = (
        f"{PREFIJO_LOTE_TMP_GOOGLE}e3_"
        + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        + "_"
        + secrets.token_hex(3)
        + ".json"
    )
    # Validar ambos destinos (lote temporal nuevo en dir_lotes y carpeta nueva de exportación) ANTES de descargar.
    ruta_tmp = validar_destino_lote_nuevo(
        config,
        config.dir_lotes / etiqueta_tmp,
        archivos_extra_protegidos=archivos_extra,
        directorios_extra_protegidos=dirs_extra,
    )
    dir_destino = _resolver_destino_exportacion_nuevo(
        config,
        destino=destino,
        nombre_salida=nombre_salida,
        directorios_extra_protegidos=dirs_extra,
    )
    lote_creado = False
    try:
        sync_res = sincronizar_google_forms_test(
            sesion,
            config,
            ruta_credenciales=ruta_credenciales,
            ruta_token=ruta_token,
            ruta_manifiesto=ruta_manifiesto,
            guardar_lote=ruta_tmp,
            registry_path=registry_path,
            http_fn=http_fn,
        )
        lote_creado = bool(sync_res.get("lote_guardado"))
        exp_res = procesar_y_exportar_test(
            sesion,
            config,
            ruta_tmp,
            destino=dir_destino,
        )
    finally:
        if (
            lote_creado
            and config.google_retencion_lote_horas == 0
            and ruta_tmp.is_file()
            and not ruta_tmp.is_symlink()
            and not ruta_tmp.is_junction()
            and ruta_tmp.resolve().parent == config.dir_lotes
            and ruta_tmp.name.startswith(PREFIJO_LOTE_TMP_GOOGLE)
        ):
            ruta_tmp.unlink(missing_ok=True)
    purga = purgar_lotes_temporales_google(config)
    return {
        "sin_intervencion_manual_en_datos": True,
        "entorno": config.entorno,
        "sincronizacion": sync_res,
        "exportacion": exp_res,
        "vigente": exp_res["vigente"],
        "directorio_salida": exp_res["directorio_salida"],
        "estado_publicacion": exp_res["resultado"]["estado"],
        "elegibles": exp_res["resultado"]["elegibles"],
        "componentes": exp_res["resultado"]["componentes"],
        "reserva": exp_res["resultado"]["reserva"],
        "purga_lotes_temporales": purga,
    }


def _conteos_historial_e2(sesion: Custodia) -> dict[str, int]:
    with sesion._transaccion() as db:
        if not consultas._tiene_tabla(db, "forms_historial"):
            return {}
        return dict(
            db.execute("SELECT estado, count(*) FROM forms_historial GROUP BY estado").fetchall()
        )


def recibir_lote_test(
    sesion: Custodia,
    config: ConfigCustodia,
    lote_path: str | Path,
) -> dict[str, Any]:
    """Ejecuta recibir_test sobre un lote JSON ficticio externo y devuelve resumen detallado."""
    validar_correspondencia_sesion_config(sesion, config)
    entorno_act = validar_entorno_operativo(config.entorno)
    previa = inspeccionar_lote_test(lote_path, entorno_esperado=entorno_act)
    from . import flujo_test

    crear_directorio_privado(config.informes.parent)
    ruta_lote = Path(previa["lote"])
    formulario, manifiesto, listar, ids_lote = flujo_test._leer(ruta_lote)

    antes_ep = {e["relationship_id"]: e["estado"] for e in consultas.listar_episodios(sesion)}
    antes_inc = {i["incident_id"] for i in consultas.listar_incidencias(sesion)}
    antes_hist = _conteos_historial_e2(sesion)

    resumen = recepcion.recibir_test(
        sesion,
        config.informes,
        formulario,
        manifiesto,
        listar,
        entorno_esperado=entorno_act,
    )
    if resumen.altas > 0 and ids_lote:
        ciclo_vida.registrar_correspondencia_remota_lote(
            sesion,
            str(manifiesto["form_id"]),
            ids_lote,
        )

    despues_ep_lista = consultas.listar_episodios(sesion)
    despues_inc = consultas.listar_incidencias(sesion)
    despues_hist = _conteos_historial_e2(sesion)

    incidencias_nuevas = [i for i in despues_inc if i["incident_id"] not in antes_inc]
    episodios_afectados = [
        {
            "relationship_id": e["relationship_id"],
            "estado_anterior": antes_ep.get(e["relationship_id"]),
            "estado_actual": e["estado"],
            "total_envios": e["total_envios"],
            "en_cuarentena": e["en_cuarentena"],
            "en_q14": e["en_q14"],
        }
        for e in despues_ep_lista
        if antes_ep.get(e["relationship_id"]) != e["estado"]
        or any(i["relationship_id"] == e["relationship_id"] for i in incidencias_nuevas)
    ]

    return {
        "lote_inspeccionado": previa,
        "resumen": asdict(resumen),
        "codigos_invalidos_nuevos": max(
            0,
            despues_hist.get("CODIGO_INVALIDO", 0) - antes_hist.get("CODIGO_INVALIDO", 0),
        ),
        "rechazos_consentimiento_nuevos": max(
            0,
            despues_hist.get("CONSENTIMIENTO", 0) - antes_hist.get("CONSENTIMIENTO", 0),
        ),
        "incidencias_nuevas_count": len(incidencias_nuevas),
        "incidencias_nuevas": [
            {
                "incident_id": i["incident_id"],
                "tipo": i["tipo"],
                "relationship_id": i["relationship_id"],
                "estado": i["estado"],
                "motivo_sanitizado": i["motivo_sanitizado"],
            }
            for i in incidencias_nuevas
        ],
        "episodios_afectados": episodios_afectados,
        "historial_acumulado": despues_hist,
    }


# ---------------------------------------------------------------------------
# 3.7. Panel de seguimiento
# ---------------------------------------------------------------------------


def panel_seguimiento(sesion: Custodia, config: ConfigCustodia | None = None) -> dict[str, Any]:
    """Devuelve cifras agregadas del panel y vigencia de exportaciones presentes si hay config."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    datos = consultas.panel_seguimiento(sesion)
    exportaciones: list[dict[str, Any]] = []
    if config is not None and config.dir_exportaciones.is_dir():
        candidatos = [
            hijo
            for hijo in sorted(config.dir_exportaciones.iterdir())
            if hijo.is_dir() and (hijo / "control" / "resumen.json").is_file()
        ]
        if candidatos:
            from . import flujo_test

            for hijo in candidatos:
                vigente = flujo_test.vigente_test(sesion, hijo)
                estado_exp = None
                n_elegibles = None
                try:
                    resumen = json.loads((hijo / "control" / "resumen.json").read_text(encoding="utf-8"))
                    estado_exp = resumen.get("estado")
                    n_elegibles = resumen.get("n")
                except (OSError, json.JSONDecodeError):
                    pass
                exportaciones.append(
                    {
                        "nombre": hijo.name,
                        "directorio": str(hijo),
                        "vigente": vigente,
                        "estado_exportacion": estado_exp,
                        "elegibles_exportados": n_elegibles,
                    }
                )
    datos["exportaciones_conocidas"] = exportaciones
    return datos


# ---------------------------------------------------------------------------
# 3.8. Gestión de incidencias
# ---------------------------------------------------------------------------


def listar_incidencias(
    sesion: Custodia,
    *,
    episodio: str | None = None,
    estado: str | None = None,
) -> list[dict[str, Any]]:
    return consultas.listar_incidencias(
        sesion,
        episodio=episodio.strip() if episodio else None,
        estado=estado.strip().upper() if estado else None,
    )


def registrar_incidencia_administrativa(
    sesion: Custodia,
    *,
    tipo: str,
    referencia_evento: str,
    episodio: str | None = None,
    codigo_motivo: str = "INCIDENCIA_OPERATIVA_TEST",
    nota_sanitizada: str = "",
    confirmada: bool = False,
) -> dict[str, Any]:
    """Registra una incidencia administrativa manteniendo la idempotencia del backend."""
    _exigir(confirmada, "Registrar una incidencia administrativa requiere confirmación explícita")
    tipo_norm = tipo.strip().upper()
    _exigir(tipo_norm in consultas.TIPOS_INCIDENCIA, "Tipo de incidencia no permitido")
    _exigir(codigo_motivo in MOTIVOS_INCIDENCIA, "Código de motivo controlado no válido")
    nota_limpia = sanitizar_nota_administrativa(nota_sanitizada)
    rid = episodio.strip() if episodio else None

    antes = {i["incident_id"] for i in consultas.listar_incidencias(sesion)}
    incident_id = sesion.incidencia(tipo_norm, referencia_evento.strip(), episodio=rid)
    ya_existia = incident_id in antes
    if not ya_existia:
        _registrar_nota_incidencia(sesion, incident_id, "REGISTRO", codigo_motivo, nota_limpia)

    actual = next(
        i for i in consultas.listar_incidencias(sesion) if i["incident_id"] == incident_id
    )
    return {
        "incident_id": incident_id,
        "creada": not ya_existia,
        "ya_existia": ya_existia,
        "incidencia": actual,
    }


def actualizar_incidencia_administrativa(
    sesion: Custodia,
    incident_id: str,
    nuevo_estado: str,
    *,
    codigo_motivo: str,
    nota_sanitizada: str = "",
    confirmada: bool = False,
) -> dict[str, Any]:
    """Actualiza estado de una incidencia con confirmación y anotación controlada.

    Nunca rehabilita cuarentena de ediciones, retiradas ni bloqueos Q14.
    Bloquea cerrar administrativamente casos sin regla aprobada (EDICION, Q14).
    """
    _exigir(confirmada, "Actualizar una incidencia requiere confirmación explícita")
    inc_id = incident_id.strip()
    estado_norm = nuevo_estado.strip().upper()
    _exigir(estado_norm in ("EN_REVISION", "RESUELTA"), "Solo se permite avanzar a EN_REVISION o RESUELTA")
    _exigir(codigo_motivo in MOTIVOS_INCIDENCIA, "Código de motivo controlado no válido")
    nota_limpia = sanitizar_nota_administrativa(nota_sanitizada)

    todas = consultas.listar_incidencias(sesion)
    objetivo = next((i for i in todas if i["incident_id"] == inc_id), None)
    _exigir(objetivo is not None, "Incidencia no encontrada")
    _exigir(objetivo["estado"] != "RESUELTA", "La incidencia ya está resuelta y no puede reabrirse")

    if estado_norm == "RESUELTA" and objetivo["tipo"] in ("EDICION", "Q14"):
        raise ErrorCustodia(
            f"Bloqueo operativo: no se permite resolver administrativamente una incidencia de tipo "
            f"'{objetivo['tipo']}' sin una regla metodológica aprobada. "
            "Puede dejarla en EN_REVISION con anotación controlada."
        )

    sesion.actualizar_incidencia(inc_id, estado_norm)
    accion = "RESOLUCION" if estado_norm == "RESUELTA" else "REVISION"
    _registrar_nota_incidencia(sesion, inc_id, accion, codigo_motivo, nota_limpia)

    actualizada = next(
        i for i in consultas.listar_incidencias(sesion) if i["incident_id"] == inc_id
    )
    aviso_bloqueo = None
    if actualizada["relationship_id"] is not None:
        ep = consultas.detalle_episodio(sesion, actualizada["relationship_id"])
        if ep["retirado"] or ep["en_q14"] or ep["en_cuarentena"] or ep["estado"] in ("RETIRADA", "REVISION_Q14", "REVISION"):
            aviso_bloqueo = (
                f"El episodio sigue en estado {ep['estado']}: cerrar una incidencia administrativa "
                "nunca rehabilita retiradas, cuarentenas de edición, reenvíos ni bloqueos Q14."
            )

    return {
        "incidencia": actualizada,
        "aviso_bloqueo": aviso_bloqueo,
    }


# ---------------------------------------------------------------------------
# 3.9. Retiradas y protección
# ---------------------------------------------------------------------------


def previsualizar_retirada(
    sesion: Custodia,
    person_id: str,
    *,
    episodio: str | None = None,
) -> dict[str, Any]:
    """Muestra qué episodios se bloquearían antes de confirmar una retirada."""
    pid = person_id.strip()
    rid = episodio.strip() if episodio else None
    afectados = consultas.episodios_afectados_retirada(sesion, pid, episodio=rid)
    return {
        "person_id": pid,
        "alcance": "GLOBAL" if rid is None else "EPISODIO",
        "relationship_id": rid,
        "episodios_que_se_bloquearan": afectados,
        "destinos_pendientes_tras_registro": ["RECEPCION", "ANALISIS", "EXPORTACIONES"],
        "aviso": (
            "Esta operación aplica un BLOQUEO LÓGICO irreversible en custodia y diario, "
            "no un borrado físico automático de archivos, formularios ni copias históricas. "
            "Los destinos RECEPCION, ANALISIS y EXPORTACIONES requerirán comprobación posterior."
        ),
    }


def registrar_retirada(
    sesion: Custodia,
    person_id: str,
    *,
    episodio: str | None = None,
    confirmada: bool = False,
    config: ConfigCustodia | None = None,
) -> dict[str, Any]:
    """Registra una retirada de episodio o global previa confirmación explícita."""
    _exigir(confirmada, "La retirada requiere confirmación explícita tras revisar los episodios afectados")
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    pid = person_id.strip()
    rid = episodio.strip() if episodio else None
    previa = previsualizar_retirada(sesion, pid, episodio=rid)

    withdrawal_id = sesion.retirar(pid, episodio=rid)
    confirmadas = sorted(sesion.propagaciones(withdrawal_id))
    pendientes = [d for d in consultas.DESTINOS_PROPAGACION if d not in confirmadas]

    exportaciones_invalidadas: list[str] = []
    if config is not None and config.dir_exportaciones.is_dir():
        candidatos = [
            hijo
            for hijo in sorted(config.dir_exportaciones.iterdir())
            if hijo.is_dir() and (hijo / "control" / "sello").is_file()
        ]
        if candidatos:
            from . import flujo_test

            for hijo in candidatos:
                if not flujo_test.vigente_test(sesion, hijo):
                    exportaciones_invalidadas.append(str(hijo))

    return {
        "withdrawal_id": withdrawal_id,
        "person_id": pid,
        "alcance": previa["alcance"],
        "relationship_id": rid,
        "episodios_bloqueados": [e["relationship_id"] for e in previa["episodios_que_se_bloquearan"]],
        "propagaciones_confirmadas": confirmadas,
        "propagaciones_pendientes": pendientes,
        "exportaciones_no_vigentes_detectadas": exportaciones_invalidadas,
        "aviso": (
            "Retirada registrada en custodia y diario (bloqueo lógico, NO borrado definitivo). "
            "Los paquetes analíticos previos quedan invalidados ante vigente_test; "
            "ningún archivo ni copia histórica se ha borrado automáticamente."
        ),
    }


def confirmar_propagacion_retirada(
    sesion: Custodia,
    withdrawal_id: str,
    destino: str,
    *,
    verificada_manualmente: bool = False,
) -> dict[str, Any]:
    """Anota la confirmación de propagación solo tras comprobación expresa en ese destino."""
    _exigir(
        verificada_manualmente,
        "No se puede confirmar una propagación sin declarar comprobación expresa del efecto en ese destino",
    )
    dest = destino.strip().upper()
    _exigir(
        dest in ("RECEPCION", "ANALISIS", "EXPORTACIONES"),
        "Destino de propagación no válido (use RECEPCION, ANALISIS o EXPORTACIONES)",
    )
    wid = withdrawal_id.strip()
    sesion.confirmar_propagacion(wid, dest)
    confirmadas = sorted(sesion.propagaciones(wid))
    pendientes = [d for d in consultas.DESTINOS_PROPAGACION if d not in confirmadas]
    return {
        "withdrawal_id": wid,
        "destino_confirmado": dest,
        "propagaciones_confirmadas": confirmadas,
        "propagaciones_pendientes": pendientes,
        "aviso": (
            "Confirmación registrada en custodia y diario. Esta acción documenta una verificación "
            "ya efectuada; no borra archivos ni ejecuta acciones externas."
        ),
    }


def listar_retiradas(sesion: Custodia) -> list[dict[str, Any]]:
    return consultas.listar_retiradas(sesion)


# ---------------------------------------------------------------------------
# 3.10. Procesamiento y generación de datasets + vigencia
# ---------------------------------------------------------------------------


def procesar_y_exportar_test(
    sesion: Custodia,
    config: ConfigCustodia,
    lote_path: str | Path,
    *,
    destino: str | Path | None = None,
    nombre_salida: str | None = None,
) -> dict[str, Any]:
    """Ejecuta el flujo E3 completo (ejecutar_test) y comprueba vigencia antes de entregarlo."""
    validar_correspondencia_sesion_config(sesion, config)
    entorno_act = validar_entorno_operativo(config.entorno)
    previa = inspeccionar_lote_test(lote_path, entorno_esperado=entorno_act)
    from . import flujo_test

    crear_directorio_privado(config.informes.parent)
    crear_directorio_privado(config.dir_exportaciones)

    dir_destino = _resolver_destino_exportacion_nuevo(
        config,
        destino=destino,
        nombre_salida=nombre_salida,
    )

    resultado = flujo_test.ejecutar_test(
        sesion,
        config.informes,
        Path(previa["lote"]),
        dir_destino,
        entorno_esperado=entorno_act,
    )
    vigente = flujo_test.vigente_test(sesion, dir_destino, entorno_esperado=entorno_act)

    ntfs.exigir(dir_destino, arbol=True)
    try:
        resumen_archivo = json.loads((dir_destino / "control" / "resumen.json").read_text(encoding="utf-8"))
    except OSError:
        raise ErrorCustodia("E3_LECTURA. Comprobar ACL y vigencia del paquete antes de repetir.") from None
    advertencias: list[str] = []
    if resultado.estado == "COMPONENTES_INSUFICIENTES":
        advertencias.append(
            "Menos de 5 componentes conexas elegibles: se publican matrices maestras y control, "
            "pero no pliegues de desarrollo."
        )
    elif resultado.estado == "JACCARD_SIN_AJUSTE":
        advertencias.append(
            "Jaccard ausente por completo en algún entrenamiento: no se publican pliegues preparados."
        )
    if not vigente:
        advertencias.append("ATENCIÓN: vigente_test devolvió False; no utilizar esta exportación.")

    return {
        "recepcion_confirmada": True,
        "publicacion_completa": True,
        "vigente": vigente,
        "directorio_salida": str(dir_destino),
        "resultado": asdict(resultado),
        "resumen_control": resumen_archivo,
        "advertencias": advertencias,
        "nota_metodologica": (
            "29 predictores relacionales T0 → 49 características provisionales hasta ratificación "
            "(46 base canónicas + 3 indicadores P2.01 DISC-02/DISC-03) en X.csv; "
            "M05_025 principal provisional, M01 referencia, q_sem=None, ratified=False, "
            "sin entrenamiento de modelos ni uso de la reserva para selección."
        ),
    }


def consultar_vigencia_exportacion(
    sesion: Custodia,
    directorio: str | Path,
    *,
    entorno_esperado: str | None = None,
    config: ConfigCustodia | None = None,
) -> dict[str, Any]:
    """Comprueba si una exportación sigue vigente mediante vigente_test (y coincide con la instancia)."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
        entorno_esperado = config.entorno if entorno_esperado is None else entorno_esperado
    ruta = validar_ruta_externa_segura(directorio, es_directorio=True)
    _exigir(ruta.is_dir(), "El directorio de exportación indicado no existe")
    from . import flujo_test

    vigente = flujo_test.vigente_test(sesion, ruta, entorno_esperado=entorno_esperado)

    resumen = None
    ntfs.exigir(ruta, arbol=True)
    resumen_path = ruta / "control" / "resumen.json"
    if resumen_path.is_file():
        try:
            resumen = json.loads(resumen_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            resumen = None

    archivos_esperados = {
        "X.csv": (ruta / "matriz" / "X.csv").is_file(),
        "y.csv": (ruta / "matriz" / "y.csv").is_file(),
        "M01.csv": (ruta / "matriz" / "M01.csv").is_file(),
        "elegibilidad.csv": (ruta / "control" / "elegibilidad.csv").is_file(),
        "particiones.csv": (ruta / "control" / "particiones.csv").is_file(),
        "linaje.json": (ruta / "control" / "linaje.json").is_file(),
        "resumen.json": resumen_path.is_file(),
        "sello": (ruta / "control" / "sello").is_file(),
        "desarrollo": (ruta / "desarrollo").is_dir(),
    }

    motivo = (
        "Paquete íntegro y vigente para esta sesión de custodia TEST."
        if vigente
        else (
            "EXPORTACIÓN INVALIDADA O NO VIGENTE: puede deberse a una retirada, revocación o "
            "cambio posterior en custodia/diario, caducidad de consentimiento, alteración de "
            "archivos o pertenencia a otra instancia/clave. No debe reutilizarse como vigente."
        )
    )
    return {
        "directorio": str(ruta),
        "vigente": vigente,
        "estado_vigencia": "VIGENTE" if vigente else "INVALIDADA_O_NO_VIGENTE",
        "motivo": motivo,
        "archivos_presentes": archivos_esperados,
        "resumen_control": resumen,
    }


# ---------------------------------------------------------------------------
# 3.11. Copias de seguridad y restauración
# ---------------------------------------------------------------------------


def crear_copia_base(
    sesion: Custodia,
    config: ConfigCustodia,
    *,
    destino: str | Path | None = None,
    nombre: str | None = None,
) -> dict[str, Any]:
    """Crea una copia firmada (.sqlite + .mac) de la base principal dentro de dir_copias."""
    validar_correspondencia_sesion_config(sesion, config)
    validar_entorno_operativo(config.entorno)
    crear_directorio_privado(config.dir_copias)
    if destino is not None:
        ruta_copia = validar_destino_copia_nuevo(config, destino)
    else:
        prefijo = "copia_base_PREPROD_" if config.entorno == ENTORNO_PREPRODUCCION else "copia_base_TEST_"
        etiqueta = nombre.strip() if nombre else (
            prefijo
            + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            + "_"
            + secrets.token_hex(2)
            + ".sqlite"
        )
        if not etiqueta.endswith(".sqlite"):
            etiqueta += ".sqlite"
        _exigir(
            bool(re.fullmatch(r"[A-Za-z0-9._-]{1,80}", etiqueta)),
            "Nombre de copia no válido",
        )
        ruta_copia = validar_destino_copia_nuevo(config, config.dir_copias / etiqueta)

    sesion.copia(ruta_copia)
    estado = consultas.estado_sesion(sesion)
    return {
        "tipo_copia": "SOLO_BASE_PRINCIPAL_E1",
        "archivo_copia": str(ruta_copia),
        "archivo_firma": str(ruta_copia) + ".mac",
        "revision": estado["revision"],
        "secuencia_diario": estado["secuencia_diario"],
        "incluye_diario": False,
        "incluye_informes": False,
        "aviso_alcance": (
            "Esta copia firmada cubre ÚNICAMENTE la base principal de custodia (E1). "
            "NO incluye el diario de protección ni la base privada de informes (E2). "
            "Mantenga diario, clave e informes protegidos por separado."
        ),
    }


def _inspeccionar_copia_interna(config: ConfigCustodia, copia_path: Path) -> dict[str, Any]:
    """Comprueba firma HMAC, integridad SQLite, compatibilidad con diario y requisito E2."""
    origen = _ruta(copia_path, existente=True)
    firma_path = _ruta(str(origen) + ".mac", existente=True)
    diario = _ruta(config.diario, existente=True)

    key = _clave(config.archivo_clave, (origen, diario))
    _exigir(
        origen.parent not in (diario.parent, config.archivo_clave.parent if config.archivo_clave else None),
        "La copia debe estar separada de diario y clave",
    )
    firma_ok = (
        firma_path.stat().st_size == 32
        and hmac.compare_digest(_firma_copia(key, origen), firma_path.read_bytes())
    )
    _exigir(firma_ok, "Firma HMAC (.mac) de la copia no válida o clave incompatible")

    with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as db_copia:
        db_copia.execute("PRAGMA foreign_keys=ON")
        integridad_ok = db_copia.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        fk_ok = not db_copia.execute("PRAGMA foreign_key_check").fetchall()
        _exigir(integridad_ok and fk_ok, "La copia SQLite no supera integrity_check o foreign_key_check")
        inst_copia = db_copia.execute(
            "SELECT uuid, generacion, revision, secuencia, sello FROM instancia WHERE id=1"
        ).fetchone()
        _exigir(inst_copia is not None, "La copia no contiene tabla instancia válida")
        tiene_vinculo = (
            db_copia.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='gestor_vinculo_entorno'"
            ).fetchone()
            is not None
        )
        fila_vinculo = (
            db_copia.execute(
                "SELECT entorno, instancia_id, version_contrato, sello FROM gestor_vinculo_entorno WHERE id=1"
            ).fetchone()
            if tiene_vinculo
            else None
        )
        tiene_e2 = (
            db_copia.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='forms_control'"
            ).fetchone()
            is not None
        )
        revisiones_esperadas: set[bytes] = (
            {
                r[0]
                for r in db_copia.execute(
                    "SELECT revision FROM forms_historial WHERE envio_id IS NOT NULL"
                ).fetchall()
            }
            if tiene_e2
            else set()
        )
        envios_e2 = len(revisiones_esperadas)

    with closing(sqlite3.connect(diario.as_uri() + "?mode=ro", uri=True)) as db_diario:
        integridad_diario = db_diario.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        _exigir(integridad_diario, "El diario de protección no supera integrity_check")
        inst_diario = db_diario.execute(
            "SELECT uuid, generacion, revision, secuencia, sello FROM control WHERE id=1"
        ).fetchone()
        _exigir(inst_diario is not None, "El diario de protección no contiene control válido")
        hechos = db_diario.execute(
            "SELECT seq, clase, referencia, persona, episodio, destino, fecha, firma "
            "FROM hechos ORDER BY seq"
        ).fetchall()
        anterior = b""
        firma_en_seq_copia = b""
        for idx, fila_h in enumerate(hechos, start=1):
            _exigir(fila_h[0] == idx, "Secuencia discontinua en el diario de protección")
            firma_calc = _mac(key, "diario", inst_diario[0], anterior.hex(), *fila_h[:-1])
            _exigir(
                isinstance(fila_h[-1], bytes)
                and len(fila_h[-1]) == 32
                and hmac.compare_digest(firma_calc, fila_h[-1]),
                "El diario de protección presenta una firma encadenada inválida",
            )
            anterior = firma_calc
            if idx == inst_copia[3]:
                firma_en_seq_copia = anterior
        _exigir(len(hechos) == inst_diario[3], "El diario de protección está incompleto")
        sello_diario = _mac(
            key,
            "estado",
            inst_diario[0],
            inst_diario[1],
            inst_diario[2],
            inst_diario[3],
            anterior.hex(),
        )
        _exigir(
            hmac.compare_digest(sello_diario, inst_diario[4]),
            "El sello del diario de protección no es válido para la clave configurada",
        )
        if inst_copia[0] == inst_diario[0] and inst_copia[3] <= inst_diario[3]:
            sello_copia_calc = _mac(
                key,
                "estado",
                inst_copia[0],
                inst_copia[1],
                inst_copia[2],
                inst_copia[3],
                firma_en_seq_copia.hex(),
            )
            _exigir(
                hmac.compare_digest(sello_copia_calc, inst_copia[4]),
                "El sello interno de la copia no es válido para la clave y el diario",
            )

    compatible_uuid = inst_copia[0] == inst_diario[0]
    compatible_revision = inst_copia[2] == inst_diario[2]
    compatible_secuencia = inst_copia[3] <= inst_diario[3]
    eventos_a_reaplicar = max(0, inst_diario[3] - inst_copia[3]) if compatible_secuencia else None

    # Validar el vínculo HMAC de entorno, instancia y contrato de la copia frente a config.
    vinculo_compatible = True
    motivo_bloqueo_vinculo = None
    entorno_copia: str | None = None
    instancia_copia: str | None = None
    contrato_copia: str | None = None
    if not tiene_vinculo:
        if not (
            config.entorno == ENTORNO_TEST
            and config.instancia_id is None
            and config.version_contrato == CONTRATO_VERSION
        ):
            vinculo_compatible = False
            motivo_bloqueo_vinculo = (
                "La copia legada sin vínculo de entorno solo es compatible con una configuración "
                f"TEST legada (rechazada para entorno '{config.entorno}' / instancia '{config.instancia_id or '-'}')."
            )
    else:
        if fila_vinculo is None:
            vinculo_compatible = False
            motivo_bloqueo_vinculo = "La copia contiene tabla de vínculo de entorno vacía o incompleta."
        else:
            entorno_copia, instancia_copia, contrato_copia, sello_vinc = fila_vinculo
            sello_vinc_esperado = _mac(
                key,
                "vinculo-entorno",
                inst_copia[0],
                entorno_copia,
                instancia_copia,
                contrato_copia,
            )
            inst_esp = _instancia_esperada_para_config(config)
            if not (
                isinstance(sello_vinc, bytes)
                and len(sello_vinc) == 32
                and hmac.compare_digest(sello_vinc_esperado, sello_vinc)
            ):
                vinculo_compatible = False
                motivo_bloqueo_vinculo = (
                    "El sello HMAC del vínculo de entorno/instancia de la copia no es válido para la clave."
                )
            elif entorno_copia != config.entorno:
                vinculo_compatible = False
                motivo_bloqueo_vinculo = (
                    f"Mezcla de entornos bloqueada: la copia pertenece a '{entorno_copia}' "
                    f"y no puede restaurarse con una configuración '{config.entorno}'."
                )
            elif contrato_copia != config.version_contrato:
                vinculo_compatible = False
                motivo_bloqueo_vinculo = (
                    f"Versión de contrato incompatible: la copia es '{contrato_copia}' "
                    f"y la configuración exige '{config.version_contrato}'."
                )
            elif instancia_copia != inst_esp:
                vinculo_compatible = False
                motivo_bloqueo_vinculo = (
                    f"Instancia incompatible dentro del mismo entorno: la copia pertenece a "
                    f"'{instancia_copia}' y la configuración declara '{inst_esp}'."
                )

    informes_requerido = tiene_e2
    informes_compatible = True
    motivo_bloqueo_informes = None
    if informes_requerido:
        if not config.informes.is_file():
            informes_compatible = False
            motivo_bloqueo_informes = (
                "La copia incluye historial de recepción E2, pero falta el archivo externo de informes. "
                "Una copia E1 cubre solo la base principal y no puede restaurar informes perdidos."
            )
        else:
            try:
                inf_seguro = _ruta(config.informes, existente=True)
                _exigir(
                    inf_seguro.parent.stat().st_dev == diario.parent.stat().st_dev,
                    "Volumen incompatible para la base externa de informes",
                )
                with closing(
                    sqlite3.connect(inf_seguro.as_uri() + "?mode=ro", uri=True)
                ) as db_inf:
                    ok_inf = db_inf.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                    fk_inf = not db_inf.execute("PRAGMA foreign_key_check").fetchall()
                    sello_esperado = _mac(key, "recepcion", inst_copia[0])
                    ident = db_inf.execute("SELECT sello FROM identidad").fetchall()
                    ident_ok = (
                        len(ident) == 1
                        and isinstance(ident[0][0], bytes)
                        and len(ident[0][0]) == 32
                        and hmac.compare_digest(sello_esperado, ident[0][0])
                    )
                    filas_inf = db_inf.execute(
                        "SELECT revision, entrada, control, t0, t1, firma FROM informes"
                    ).fetchall()
                    if not (ok_inf and fk_inf and ident_ok and len(filas_inf) == envios_e2):
                        informes_compatible = False
                        motivo_bloqueo_informes = (
                            "El archivo de informes externo no coincide en integridad, identidad o "
                            "recuento con la copia de custodia; la restauración consistente queda bloqueada."
                        )
                    else:
                        vistas_inf: set[bytes] = set()
                        firmas_ok = True
                        for rev, entrada, control, t0, t1, firma in filas_inf:
                            if rev not in revisiones_esperadas or rev in vistas_inf:
                                firmas_ok = False
                                break
                            if not (
                                isinstance(firma, bytes)
                                and len(firma) == 32
                                and hmac.compare_digest(
                                    _mac(key, "informe", rev.hex(), entrada, control, t0, t1),
                                    firma,
                                )
                            ):
                                firmas_ok = False
                                break
                            vistas_inf.add(rev)
                        if not (firmas_ok and vistas_inf == revisiones_esperadas):
                            informes_compatible = False
                            motivo_bloqueo_informes = (
                                "El archivo de informes externo presenta revisiones discordantes o "
                                "firmas HMAC inválidas; restauración bloqueada antes de activar "
                                "una nueva generación."
                            )
            except (ErrorCustodia, sqlite3.Error, OSError):
                informes_compatible = False
                motivo_bloqueo_informes = (
                    "No se pudo verificar la base externa de informes; restauración consistente bloqueada."
                )

    compatible_restauracion = (
        compatible_uuid
        and compatible_revision
        and compatible_secuencia
        and informes_compatible
        and vinculo_compatible
    )
    motivos_incompatibilidad: list[str] = []
    if not compatible_uuid:
        motivos_incompatibilidad.append("La copia pertenece a una instancia distinta a la del diario actual.")
    if not compatible_revision:
        motivos_incompatibilidad.append(
            "La copia es anterior a cambios ordinarios (altas, negativas o incidencias) que el diario no reconstruye."
        )
    if not compatible_secuencia:
        motivos_incompatibilidad.append("La copia tiene una secuencia superior a la del diario actual.")
    if motivo_bloqueo_vinculo:
        motivos_incompatibilidad.append(motivo_bloqueo_vinculo)
    if motivo_bloqueo_informes:
        motivos_incompatibilidad.append(motivo_bloqueo_informes)

    return {
        "tipo_copia": "SOLO_BASE_PRINCIPAL_E1",
        "archivo_copia": str(origen),
        "firma_valida": True,
        "integridad_sqlite_ok": True,
        "revision_copia": inst_copia[2],
        "secuencia_copia": inst_copia[3],
        "revision_diario": inst_diario[2],
        "secuencia_diario": inst_diario[3],
        "eventos_proteccion_a_reaplicar": eventos_a_reaplicar,
        "incluye_recepcion_e2": tiene_e2,
        "informes_aceptados_en_copia": envios_e2,
        "informes_compatible": informes_compatible,
        "vinculo_entorno_presente": tiene_vinculo,
        "vinculo_entorno_compatible": vinculo_compatible,
        "entorno_copia": entorno_copia,
        "instancia_id_copia": instancia_copia,
        "version_contrato_copia": contrato_copia,
        "compatible_restauracion": compatible_restauracion,
        "motivos_bloqueo": motivos_incompatibilidad,
        "aviso_alcance": (
            "Una copia E1 protege únicamente la base principal. La copia completa de todos los "
            "almacenes (base + diario + informes + clave cifrada) requiere una política independiente "
            "autorizada antes de producción."
        ),
    }


def verificar_copia_base(config: ConfigCustodia, copia_path: str | Path) -> dict[str, Any]:
    """Consulta y comprueba una copia firmada sin modificar ninguna base."""
    try:
        return _inspeccionar_copia_interna(config, Path(copia_path))
    except ErrorCustodia:
        raise
    except (OSError, sqlite3.Error, ValueError, TypeError):
        raise ErrorCustodia("No se pudo verificar la copia de seguridad indicada") from None


def restaurar_copia_base(
    config: ConfigCustodia,
    copia_path: str | Path,
    destino_nuevo: str | Path,
    *,
    confirmada: bool = False,
    ruta_config_actualizar: Path | None = None,
) -> dict[str, Any]:
    """Restaura una copia firmada hacia un destino nuevo verificando diario, clave e informes.

    Valida anticipadamente ruta_config_actualizar antes del commit SQLite. Si la escritura
    del JSON falla después del commit, devuelve estado RESTAURADA_CONFIG_PENDIENTE sin ocultar
    que la nueva base ya quedó activa y ofreciendo el mecanismo verificable de recuperación.
    """
    _exigir(confirmada, "La restauración requiere confirmación explícita")
    validar_entorno_operativo(config.entorno)
    verificacion = verificar_copia_base(config, copia_path)
    if not verificacion["compatible_restauracion"]:
        detalle = " ".join(verificacion["motivos_bloqueo"])
        raise ErrorCustodia(f"Restauración bloqueada: {detalle}")

    # Validación centralizada del destino nuevo: .sqlite inexistente, mismo volumen y preservando
    # íntegramente todos los campos Google y P3-A de ConfigCustodia (solo cambia `base`).
    destino, nueva_config_previa = validar_destino_restauracion_nuevo(config, destino_nuevo)
    ruta_cfg_validada: Path | None = None
    if ruta_config_actualizar is not None:
        # Validar anticipadamente contra la configuración anterior y la nueva antes del commit SQLite.
        validar_destino_configuracion(config, ruta_config_actualizar, sobrescribir=True)
        ruta_cfg_validada = validar_destino_configuracion(
            nueva_config_previa,
            ruta_config_actualizar,
            sobrescribir=True,
        )

    crear_directorio_privado(destino.parent)

    # La verificación criptográfica de informes y del vínculo de entorno/instancia/contrato se
    # ejecuta también dentro de la propia transacción de Custodia.restaurar ANTES de confirmar
    # la nueva generación en diario.
    with Custodia.restaurar(
        Path(copia_path),
        destino,
        config.diario,
        archivo_clave=config.archivo_clave,
        archivo_informes=config.informes if verificacion["incluye_recepcion_e2"] else None,
        vinculo_entorno=(config.entorno, config.instancia_id, config.version_contrato),
    ) as sesion_restaurada:
        estado = consultas.estado_sesion(sesion_restaurada)
        panel = consultas.panel_seguimiento(sesion_restaurada)

    nueva_config = nueva_config_previa
    config_actualizada = None
    config_pendiente = False
    ruta_config_pendiente = None
    motivo_config_pendiente = None
    recuperacion_configuracion = None

    if ruta_cfg_validada is not None:
        try:
            config_actualizada = str(
                guardar_configuracion(nueva_config, ruta_cfg_validada, sobrescribir=True)
            )
        except (ErrorCustodia, OSError):
            config_pendiente = True
            ruta_config_pendiente = str(ruta_cfg_validada)
            motivo_config_pendiente = (
                "La restauración SQLite YA se confirmó y la nueva base está ACTIVA "
                "(la generación anterior quedó desactivada), pero falló la escritura del "
                "archivo JSON de configuración."
            )
            recuperacion_configuracion = {
                "base_activa_verificada": str(destino),
                "ruta_config_pendiente": ruta_config_pendiente,
                "opcion_menu": "Opción 10 -> d (Recuperar archivo JSON de configuración)",
                "comando_cli": (
                    f'python -m tfg.custodia.gestor copia recuperar-config '
                    f'--config "{ruta_config_pendiente}" '
                    f'--base-activa "{destino}" '
                    f'--config-salida "{ruta_config_pendiente}" --confirmar'
                ),
            }
            copias_completas.registrar_error_recuperacion_pendiente(
                config,
                base_activa=str(destino),
                diario_activo=str(config.diario),
                ruta_config_pendiente=ruta_config_pendiente,
                motivo=motivo_config_pendiente,
                comando_recuperacion=recuperacion_configuracion["comando_cli"],
            )

    estado_restauracion = (
        "RESTAURADA_CONFIG_PENDIENTE" if config_pendiente else "RESTAURADA_COMPLETA"
    )
    aviso = (
        f"RESTAURACIÓN CONFIRMADA CON CONFIGURACIÓN PENDIENTE: la base ACTIVA ahora es "
        f"'{destino}' y la generación anterior ha quedado desactivada, pero no se pudo "
        f"actualizar '{ruta_config_pendiente}'. Use recuperar_configuracion_restaurada "
        f"(menú 10 -> d o CLI 'copia recuperar-config') para escribir la configuración "
        f"apuntando al nuevo destino."
        if config_pendiente
        else (
            "Restauración completada hacia un destino nuevo. Las retiradas, propagaciones y "
            "revocaciones del diario han quedado reaplicadas y la generación anterior ha sido "
            "desactivada. Utilice en adelante el nuevo destino."
        )
    )

    return {
        "restaurada": True,
        "estado_restauracion": estado_restauracion,
        "archivo_copia": verificacion["archivo_copia"],
        "base_activa": str(destino),
        "destino_nuevo": str(destino),
        "generacion_anterior_desactivada": True,
        "eventos_proteccion_reaplicados": verificacion["eventos_proteccion_a_reaplicar"],
        "estado_tras_restauracion": estado,
        "retiradas_vigentes": panel["retiradas_total"],
        "episodios_retirados": panel["episodios_retirados"],
        "invitaciones_revocadas": panel["invitaciones_revocadas"],
        "informes_verificados": verificacion["incluye_recepcion_e2"],
        "config_actualizada": config_actualizada,
        "config_pendiente": config_pendiente,
        "ruta_config_pendiente": ruta_config_pendiente,
        "motivo_config_pendiente": motivo_config_pendiente,
        "recuperacion_configuracion": recuperacion_configuracion,
        "nueva_config": nueva_config.to_dict(),
        "aviso": aviso,
    }


def recuperar_configuracion_restaurada(
    config_referencia: ConfigCustodia,
    base_activa: str | Path,
    ruta_config_destino: str | Path,
    *,
    confirmada: bool = False,
    sobrescribir: bool = True,
    diario_activo: str | Path | None = None,
    informes_activos: str | Path | None = None,
    raiz_restaurada: str | Path | None = None,
    config_completa_restaurada: ConfigCustodia | dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Verifica la base ya restaurada contra el diario y escribe/reabre su archivo JSON.

    Soporta tanto restauraciones E1 (solo cambia `base`) como restauraciones completas P3-B
    (donde además pueden cambiar `raiz_restaurada`, `diario_activo` e `informes_activos`).
    """
    _exigir(confirmada, "La recuperación de configuración requiere confirmación explícita")
    validar_entorno_operativo(config_referencia.entorno)
    base_verif = _ruta(base_activa, existente=True)

    if config_completa_restaurada is not None:
        nueva_config = (
            config_completa_restaurada
            if isinstance(config_completa_restaurada, ConfigCustodia)
            else ConfigCustodia.from_dict(config_completa_restaurada)
        )
        _exigir(
            nueva_config.base == base_verif,
            "La base activa indicada no coincide con la configuración restaurada suministrada",
        )
    elif raiz_restaurada is not None:
        raiz_p = validar_ruta_externa_segura(raiz_restaurada, es_directorio=True)
        suf = "test" if config_referencia.entorno == ENTORNO_TEST else "preprod"
        diario_p = _ruta(diario_activo, existente=True) if diario_activo is not None else config_referencia.diario
        inf_p = (
            Path(informes_activos).resolve()
            if informes_activos is not None
            else (raiz_p / "informes" / f"informes_{suf}.sqlite")
        )
        man_cand = raiz_p / "manifiestos" / "manifiesto_restaurado.json"
        man_final = man_cand if man_cand.is_file() else config_referencia.google_ruta_manifiesto
        nueva_config = ConfigCustodia(
            entorno=config_referencia.entorno,
            instancia_id=config_referencia.instancia_id,
            version_contrato=config_referencia.version_contrato,
            descripcion=config_referencia.descripcion,
            base=base_verif,
            diario=diario_p,
            informes=inf_p,
            archivo_clave=config_referencia.archivo_clave,
            dir_copias=raiz_p / "copias",
            dir_lotes=raiz_p / "lotes",
            dir_exportaciones=raiz_p / "exportaciones",
            dir_temporales=(raiz_p / "temporales")
            if (config_referencia.dir_temporales is not None or config_referencia.entorno == ENTORNO_PREPRODUCCION)
            else None,
            zona_horaria=config_referencia.zona_horaria,
            version_aviso_defecto=config_referencia.version_aviso_defecto,
            google_form_id=config_referencia.google_form_id,
            google_form_url=config_referencia.google_form_url,
            google_ruta_credenciales=config_referencia.google_ruta_credenciales,
            google_ruta_token=config_referencia.google_ruta_token,
            google_ruta_manifiesto=man_final,
            google_retencion_lote_horas=config_referencia.google_retencion_lote_horas,
            google_project_id=config_referencia.google_project_id,
            google_cuenta_autorizada_esperada=config_referencia.google_cuenta_autorizada_esperada,
        )
    elif diario_activo is not None or informes_activos is not None:
        datos = config_referencia.to_dict()
        datos["base"] = str(base_verif)
        if diario_activo is not None:
            datos["diario"] = str(_ruta(diario_activo, existente=True))
        if informes_activos is not None:
            datos["informes"] = str(Path(informes_activos).resolve())
        nueva_config = ConfigCustodia.from_dict(datos)
    else:
        nueva_config = config_referencia.con_base(base_verif)

    # Comprobar antes de escribir que base_activa ES realmente la generación activa en diario.
    with abrir_custodia(nueva_config) as sesion_verif:
        estado = consultas.estado_sesion(sesion_verif)

    ruta_guardada = guardar_configuracion(
        nueva_config,
        ruta_config_destino,
        sobrescribir=sobrescribir,
    )
    # Relectura y reapertura real para demostrar que el archivo recuperado abre el nuevo destino.
    recargada = cargar_configuracion(ruta_guardada)
    with abrir_custodia(recargada) as sesion_reabierta:
        estado_reabierta = consultas.estado_sesion(sesion_reabierta)

    # Marcar resueltos los errores de recuperación pendientes en el registro de copias (si existen).
    errores_resueltos = copias_completas.marcar_errores_recuperacion_resueltos(
        config_referencia,
        base_activa=str(recargada.base),
        ruta_config_guardada=str(ruta_guardada),
    )
    if recargada.dir_copias != config_referencia.dir_copias:
        errores_resueltos += copias_completas.marcar_errores_recuperacion_resueltos(
            recargada,
            base_activa=str(recargada.base),
            ruta_config_guardada=str(ruta_guardada),
        )

    return {
        "recuperada": True,
        "base_activa": str(recargada.base),
        "diario_activo": str(recargada.diario),
        "config_guardada": str(ruta_guardada),
        "integridad_verificada": estado["integridad_ok"] and estado_reabierta["integridad_ok"],
        "errores_recuperacion_resueltos": errores_resueltos,
        "estado_sesion": estado_reabierta,
        "nueva_config": recargada.to_dict(),
        "aviso": (
            f"Configuración recuperada y verificada en '{ruta_guardada}'. "
            f"Reapertura comprobada sobre la base activa '{recargada.base}'."
        ),
    }


# ---------------------------------------------------------------------------
# P3-B: Copias completas cifradas (AES-256-GCM), verificación y restauración integral
# ---------------------------------------------------------------------------


def generar_clave_copia_completa(
    ruta: str | Path,
    *,
    config: ConfigCustodia | None = None,
) -> dict[str, Any]:
    """Genera una clave de cifrado de copias completas (256 bits) separada del paquete y la custodia."""
    return copias_completas.generar_clave_copia(ruta, config=config)


def crear_copia_completa(
    sesion: Custodia,
    config: ConfigCustodia,
    ruta_clave_copia: str | Path,
    *,
    destino: str | Path | None = None,
    nombre: str | None = None,
    hook_post_instantanea: Any = None,
) -> dict[str, Any]:
    """Crea una copia completa cifrada coordinada validando antes sesión <-> configuración."""
    validar_correspondencia_sesion_config(sesion, config)
    return copias_completas.crear_copia_completa(
        sesion,
        config,
        ruta_clave_copia,
        destino=destino,
        nombre=nombre,
        hook_post_instantanea=hook_post_instantanea,
    )


def consultar_inventario_copias(
    config: ConfigCustodia,
    *,
    ruta_paquete: str | Path | None = None,
    ruta_clave_copia: str | Path | None = None,
) -> dict[str, Any]:
    """Consulta el inventario de copias completas y E1, última verificada y errores pendientes."""
    return copias_completas.consultar_inventario_copias(
        config,
        ruta_paquete=ruta_paquete,
        ruta_clave_copia=ruta_clave_copia,
    )


def exportar_estado_proteccion_cifrado(
    sesion: Custodia,
    config: ConfigCustodia,
    ruta_clave_copia: str | Path,
    ruta_paquete_salida: str | Path,
    *,
    ruta_testigo_salida: str | Path | None = None,
    ruta_testigo_anterior: str | Path | None = None,
) -> dict[str, Any]:
    """Exporta el último estado de protección cifrado (.tfgprot) y emite un testigo verificable."""
    validar_correspondencia_sesion_config(sesion, config)
    return copias_completas.exportar_estado_proteccion_cifrado(
        sesion,
        config,
        ruta_clave_copia,
        ruta_paquete_salida,
        ruta_testigo_salida=ruta_testigo_salida,
        ruta_testigo_anterior=ruta_testigo_anterior,
    )


def inspeccionar_copia_aislada(
    ruta_paquete: str | Path,
    ruta_clave_copia: str | Path,
    *,
    archivo_clave_hmac: str | Path | None = None,
    config: ConfigCustodia | None = None,
) -> dict[str, Any]:
    """Inspección aislada de solo lectura sin activar generación ni habilitar exportación."""
    return copias_completas.inspeccionar_copia_aislada(
        ruta_paquete,
        ruta_clave_copia,
        archivo_clave_hmac=archivo_clave_hmac,
        config=config,
    )


def verificar_copia_completa(
    config: ConfigCustodia | None,
    ruta_paquete: str | Path,
    ruta_clave_copia: str | Path,
    *,
    archivo_clave_hmac: str | Path | None = None,
    diario_referencia: str | Path | None = None,
    estado_proteccion_cifrado: str | Path | None = None,
    testigo_proteccion: str | Path | None = None,
) -> dict[str, Any]:
    """Verifica autenticidad AEAD, integridad de componentes, 3 bases SQLite, firmas E2 y diario acreditado."""
    return copias_completas.verificar_copia_completa(
        config,
        ruta_paquete,
        ruta_clave_copia,
        archivo_clave_hmac=archivo_clave_hmac,
        diario_referencia=diario_referencia,
        estado_proteccion_cifrado=estado_proteccion_cifrado,
        testigo_proteccion=testigo_proteccion,
    )


def simular_restauracion_completa(
    config: ConfigCustodia | None,
    ruta_paquete: str | Path,
    ruta_clave_copia: str | Path,
    raiz_destino: str | Path,
    *,
    archivo_clave_hmac: str | Path | None = None,
    diario_referencia: str | Path | None = None,
    estado_proteccion_cifrado: str | Path | None = None,
    testigo_proteccion: str | Path | None = None,
    reconstruir_alojamiento_nuevo: bool = False,
    transferir_desde_original: bool = False,
    ruta_config_salida: str | Path | None = None,
    sobrescribir_config: bool = False,
) -> dict[str, Any]:
    """Simula la restauración completa sin modificar destinos ni activar generaciones."""
    return copias_completas.simular_restauracion_completa(
        config,
        ruta_paquete,
        ruta_clave_copia,
        raiz_destino,
        archivo_clave_hmac=archivo_clave_hmac,
        diario_referencia=diario_referencia,
        estado_proteccion_cifrado=estado_proteccion_cifrado,
        testigo_proteccion=testigo_proteccion,
        reconstruir_alojamiento_nuevo=reconstruir_alojamiento_nuevo,
        transferir_desde_original=transferir_desde_original,
        ruta_config_salida=ruta_config_salida,
        sobrescribir_config=sobrescribir_config,
    )


def restaurar_copia_completa(
    config: ConfigCustodia | None,
    ruta_paquete: str | Path,
    ruta_clave_copia: str | Path,
    raiz_destino: str | Path,
    *,
    confirmada: bool = False,
    archivo_clave_hmac: str | Path | None = None,
    diario_referencia: str | Path | None = None,
    estado_proteccion_cifrado: str | Path | None = None,
    testigo_proteccion: str | Path | None = None,
    reconstruir_alojamiento_nuevo: bool = False,
    transferir_desde_original: bool = False,
    ruta_config_salida: str | Path | None = None,
    sobrescribir_config: bool = False,
    hook_pre_activacion: Any = None,
    hook_guardar_config: Any = None,
) -> dict[str, Any]:
    """Ejecuta la restauración completa cifrada P3-B/P3-B.1 con confirmación explícita."""
    return copias_completas.restaurar_copia_completa(
        config,
        ruta_paquete,
        ruta_clave_copia,
        raiz_destino,
        confirmada=confirmada,
        archivo_clave_hmac=archivo_clave_hmac,
        diario_referencia=diario_referencia,
        estado_proteccion_cifrado=estado_proteccion_cifrado,
        testigo_proteccion=testigo_proteccion,
        reconstruir_alojamiento_nuevo=reconstruir_alojamiento_nuevo,
        transferir_desde_original=transferir_desde_original,
        ruta_config_salida=ruta_config_salida,
        sobrescribir_config=sobrescribir_config,
        hook_pre_activacion=hook_pre_activacion,
        hook_guardar_config=hook_guardar_config,
    )


def envolver_clave_hmac_para_custodia(
    config: ConfigCustodia,
    ruta_sobre_salida: str | Path,
    frase_custodia: str,
    *,
    confirmada: bool = False,
) -> dict[str, Any]:
    """Crea un sobre cifrado (.tfgkey, Scrypt + AES-256-GCM) para custodia offline de la clave HMAC."""
    return copias_completas.envolver_clave_hmac_para_custodia(
        config,
        ruta_sobre_salida,
        frase_custodia,
        confirmada=confirmada,
    )


def recuperar_clave_hmac_desde_sobre(
    ruta_sobre: str | Path,
    ruta_clave_salida: str | Path,
    frase_custodia: str,
    *,
    huella_esperada: str | None = None,
    entorno_esperado: str | None = None,
    confirmada: bool = False,
) -> dict[str, Any]:
    """Recupera la clave HMAC original desde un sobre cifrado (.tfgkey) hacia un archivo privado."""
    return copias_completas.recuperar_clave_hmac_desde_sobre(
        ruta_sobre,
        ruta_clave_salida,
        frase_custodia,
        huella_esperada=huella_esperada,
        entorno_esperado=entorno_esperado,
        confirmada=confirmada,
    )


# ---------------------------------------------------------------------------
# P3-C: Retiradas trazables, propagación por destinos, Google remoto y ciclo de vida
# ---------------------------------------------------------------------------


def verificar_identidad_retirada_por_codigo(
    sesion: Custodia,
    codigo: str,
) -> dict[str, Any]:
    """Verifica la solicitud mediante código personal o código de invitación sin pedir PII."""
    return ciclo_vida.verificar_identidad_retirada_por_codigo(sesion, codigo)


def previsualizar_retirada_p3c(
    sesion: Custodia,
    person_id: str,
    *,
    episodio: str | None = None,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Previsualiza el impacto integral de la retirada sin exponer información íntima de terceros."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.previsualizar_retirada_p3c(
        sesion,
        person_id,
        episodio=episodio,
        config=config,
        form_id=form_id,
    )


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
    """Registra una retirada trazable unificada con E1+diario e inicializa los 6 destinos P3-C."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.registrar_solicitud_retirada_p3c(
        sesion,
        person_id,
        episodio=episodio,
        config=config,
        responsable=responsable,
        confirmada=confirmada,
        revocar_invitaciones_abiertas=revocar_invitaciones_abiertas,
        form_id=form_id,
    )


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
    """Registra una transición auditable de propagación y sincroniza con diario E1 al verificarse."""
    return ciclo_vida.registrar_propagacion_p3c(
        sesion,
        withdrawal_id,
        destino,
        estado,
        responsable=responsable,
        evidencia=evidencia,
        tipo_tratamiento=tipo_tratamiento,
        verificada_explicitamente=verificada_explicitamente,
    )


def consultar_estado_retirada_p3c(
    sesion: Custodia,
    withdrawal_id: str,
    *,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Consulta el estado unificado ABIERTA/COMPLETA y la matriz de los 6 destinos P3-C."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.consultar_estado_retirada_p3c(
        sesion,
        withdrawal_id,
        config=config,
        form_id=form_id,
    )


def panel_retiradas_p3c(
    sesion: Custodia,
    *,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Devuelve el panel agregado de todas las solicitudes de retirada y destinos pendientes."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.panel_retiradas_p3c(sesion, config=config, form_id=form_id)


def localizar_respuestas_remotas_retirada(
    sesion: Custodia,
    withdrawal_id: str,
    *,
    config: ConfigCustodia | None = None,
    form_id: str | None = None,
    respuestas_barrido_lectura: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Localiza responseId asociados a una retirada desde custodia cifrada o contraste HMAC de solo lectura."""
    if config is not None:
        validar_correspondencia_sesion_config(sesion, config)
    fid = form_id or (config.google_form_id if config is not None else None)
    return ciclo_vida.localizar_respuestas_remotas_retirada(
        sesion,
        withdrawal_id,
        form_id=fid,
        respuestas_barrido_lectura=respuestas_barrido_lectura,
    )


def ejecutar_y_verificar_eliminacion_remota_google(
    sesion: Custodia,
    config: ConfigCustodia,
    withdrawal_id: str,
    *,
    responsable: str,
    confirmada: bool = False,
    actuador_remoto_autorizado: Any = None,
    verificador_lectura_completa: Any = None,
    copias_remotas_verificadas: Any = None,
    evidencia_manual: str | None = None,
) -> dict[str, Any]:
    """Ejecuta (vía mecanismo separado autorizado) y verifica la eliminación remota en Google."""
    validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.ejecutar_y_verificar_eliminacion_remota_google(
        sesion,
        config,
        withdrawal_id,
        responsable=responsable,
        confirmada=confirmada,
        actuador_remoto_autorizado=actuador_remoto_autorizado,
        verificador_lectura_completa=verificador_lectura_completa,
        copias_remotas_verificadas=copias_remotas_verificadas,
        evidencia_manual=evidencia_manual,
    )


def verificar_retirada_google_p3c1(
    sesion: Custodia, config: ConfigCustodia, withdrawal_id: str, *,
    responsable: str, evidencia_manual: str, copias_remotas_verificadas: dict[str, bool],
    confirmada: bool = False, registry_path: str | Path | None = None,
    http_fn: gfc.HttpTransport | None = None,
) -> dict[str, Any]:
    """Verifica una actuación remota manual sin modificar Google; no acepta un lote local como prueba."""
    validar_correspondencia_sesion_config(sesion, config)
    entorno = validar_entorno_operativo(config.entorno)
    refs = _resolver_referencias_google(config)
    _exigir(confirmada and all(refs.get(k) is not None for k in ("credenciales", "token", "manifiesto", "form_id")),
            "Se requiere confirmación, formulario, manifiesto y OAuth configurados")
    def barrer(fid):
        manifiesto = json.loads(refs["manifiesto"].read_text(encoding="utf-8-sig"))
        _exigir(manifiesto.get("form_id") == fid and manifiesto.get("entorno") == entorno,
                "Manifiesto no corresponde al formulario y entorno activo")
        kwargs = {"entorno": entorno, "registry_path": registry_path}
        if http_fn is not None:
            kwargs["http_fn"] = http_fn
        cliente = gfc.GoogleFormsClient(refs["credenciales"], refs["token"], **kwargs)
        _, paginas, _ = cliente.descargar_lote_validable_e2(manifiesto)
        _exigir(bool(paginas) and not paginas[-1].get("nextPageToken")
                and all(p.get("formId") == fid and isinstance(p.get("responses"), list) for p in paginas),
                "Barrido remoto incompleto o formulario divergente")
        return {"descarga_completa": True, "form_id": fid,
                "responses": [r for p in paginas for r in p["responses"]]}
    return ejecutar_y_verificar_eliminacion_remota_google(
        sesion, config, withdrawal_id, responsable=responsable, confirmada=True,
        verificador_lectura_completa=barrer, copias_remotas_verificadas=copias_remotas_verificadas,
        evidencia_manual=evidencia_manual,
    )


def detectar_exportaciones_afectadas(
    sesion: Custodia,
    config: ConfigCustodia,
    withdrawal_id: str,
    *,
    form_id: str | None = None,
) -> dict[str, Any]:
    """Detecta por linaje qué exportaciones contienen o auditan episodios de una retirada."""
    validar_correspondencia_sesion_config(sesion, config)
    estado = ciclo_vida.consultar_estado_retirada_p3c(sesion, withdrawal_id, config=config, form_id=form_id)
    return {
        "withdrawal_id": withdrawal_id.strip(),
        "episodios_bloqueados": estado["episodios_bloqueados"],
        "exportaciones_afectadas": estado["exportaciones_afectadas"],
        "exportaciones_afectadas_count": len(estado["exportaciones_afectadas"]),
        "reemplazos_registrados": estado["reemplazos_exportacion"],
    }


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
    """Regenera un dataset limpio sin los datos retirados y registra trazabilidad de reemplazos."""
    validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.regenerar_exportacion_sin_retirados(
        sesion,
        config,
        withdrawal_id,
        lote_path,
        responsable=responsable,
        destino=destino,
        nombre_salida=nombre_salida,
        confirmada=confirmada,
    )


def evaluar_artefactos_modelos_afectados(
    sesion: Custodia,
    config: ConfigCustodia,
    dir_artefactos_modelos: str | Path,
) -> dict[str, Any]:
    """Evalúa trazabilidad de futuros artefactos de entrenamiento frente a exportaciones invalidadas."""
    validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.evaluar_artefactos_modelos_afectados(sesion, config, dir_artefactos_modelos)


def cargar_politica_conservacion(ruta_politica: str | Path | None = None) -> dict[str, Any]:
    """Carga la política parametrizable de conservación P3-C."""
    return ciclo_vida.cargar_politica_conservacion(ruta_politica)


def inventario_ciclo_vida(
    sesion: Custodia | None,
    config: ConfigCustodia,
    *,
    ruta_politica: str | Path | None = None,
    dir_artefactos_modelos: str | Path | None = None,
) -> dict[str, Any]:
    """Genera el inventario completo de lotes, informes, exportaciones, copias y futuros modelos."""
    if sesion is not None:
        validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.inventario_ciclo_vida(
        sesion,
        config,
        ruta_politica=ruta_politica,
        dir_artefactos_modelos=dir_artefactos_modelos,
    )


def previsualizar_limpieza_local(
    sesion: Custodia,
    config: ConfigCustodia,
    *,
    incluir_lotes_temporales: bool = True,
    incluir_exportaciones_invalidadas: bool = True,
    ruta_politica: str | Path | None = None,
) -> dict[str, Any]:
    """Previsualiza los candidatos locales a eliminación física controlada."""
    validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.previsualizar_limpieza_local(
        sesion,
        config,
        incluir_lotes_temporales=incluir_lotes_temporales,
        incluir_exportaciones_invalidadas=incluir_exportaciones_invalidadas,
        ruta_politica=ruta_politica,
    )


def ejecutar_limpieza_local(
    sesion: Custodia,
    config: ConfigCustodia,
    *,
    incluir_lotes_temporales: bool = True,
    incluir_exportaciones_invalidadas: bool = True,
    confirmada: bool = False,
    ruta_politica: str | Path | None = None,
) -> dict[str, Any]:
    """Ejecuta con confirmación la limpieza local autorizada (bloqueada en PRODUCCION)."""
    validar_correspondencia_sesion_config(sesion, config)
    return ciclo_vida.ejecutar_limpieza_local(
        sesion,
        config,
        incluir_lotes_temporales=incluir_lotes_temporales,
        incluir_exportaciones_invalidadas=incluir_exportaciones_invalidadas,
        confirmada=confirmada,
        ruta_politica=ruta_politica,
    )
