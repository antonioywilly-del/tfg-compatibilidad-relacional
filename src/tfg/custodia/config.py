"""Configuración externa y validaciones estrictas de entornos (TEST, PREPRODUCCION y PRODUCCION bloqueada)."""
from __future__ import annotations

from . import ntfs

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import time
from typing import Any
from urllib.parse import urlparse

from tfg.data import forms_hm, forms_manifest
from .store import ErrorCustodia, _ROOT, _exigir, _ruta

ENTORNO_TEST = "TEST"
ENTORNO_PREPRODUCCION = "PREPRODUCCION"
ENTORNO_PRODUCCION = "PRODUCCION"
ENTORNOS_CONOCIDOS = (ENTORNO_TEST, ENTORNO_PREPRODUCCION, ENTORNO_PRODUCCION)
ENTORNOS_OPERATIVOS = (ENTORNO_TEST, ENTORNO_PREPRODUCCION)

CONTRATO_VERSION = "0.2.0-hm-draft / custodia-v1-TEST"
CONTRATO_PREPRODUCCION = "0.2.0-hm-draft / custodia-v1-PREPRODUCCION"
CONTRATO_PRODUCCION = "0.2.0-hm-draft / custodia-v1-PRODUCCION-BLOQUEADA"
CONTRATOS_POR_ENTORNO = {
    ENTORNO_TEST: CONTRATO_VERSION,
    ENTORNO_PREPRODUCCION: CONTRATO_PREPRODUCCION,
    ENTORNO_PRODUCCION: CONTRATO_PRODUCCION,
}

ZONAS_HORARIAS_VALIDAS = ("UTC", "Europe/Madrid", "Atlantic/Canary")
_AVISO_TEST_RE = re.compile(r"TEST-[A-Za-z0-9._-]{1,40}")
_AVISO_PREPROD_RE = re.compile(r"PREPROD-[A-Za-z0-9._-]{1,40}")
_AVISO_PROD_RE = re.compile(r"PROD-[A-Za-z0-9._-]{1,40}")
_AVISO_RE_POR_ENTORNO = {
    ENTORNO_TEST: _AVISO_TEST_RE,
    ENTORNO_PREPRODUCCION: _AVISO_PREPROD_RE,
    ENTORNO_PRODUCCION: _AVISO_PROD_RE,
}
_INSTANCIA_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{2,63}")
_HEX64_RE = re.compile(r"[a-fA-F0-9]{64}")
PREFIJO_LOTE_TMP_GOOGLE = "google_sync_tmp_"
MAX_RETENCION_LOTE_HORAS = 168
_CLAVES_PROHIBIDAS = frozenset({
    "clave", "clave_hex", "hmac", "hmac_hex", "secret", "secreto",
    "token", "oauth", "credentials", "credenciales", "password", "contrasena",
    "api_key", "private_key", "refresh_token", "access_token",
    "client_secret", "oauth_token",
})
_CAMPOS_CONFIG = frozenset({
    "entorno",
    "instancia_id",
    "version_contrato",
    "base",
    "diario",
    "informes",
    "archivo_clave",
    "dir_copias",
    "dir_lotes",
    "dir_exportaciones",
    "dir_temporales",
    "zona_horaria",
    "version_aviso_defecto",
    "descripcion",
    "google_form_id",
    "google_form_url",
    "google_ruta_credenciales",
    "google_ruta_token",
    "google_ruta_manifiesto",
    "google_retencion_lote_horas",
    "google_project_id",
    "google_cuenta_autorizada_esperada",
})


def _primer_ancestro_existente(ruta: Path) -> Path:
    actual = ruta
    while not actual.exists():
        padre = actual.parent
        if padre == actual:
            raise ErrorCustodia("Ruta externa sin raíz accesible en el sistema")
        actual = padre
    return actual


def validar_ruta_externa_segura(valor: str | Path, *, es_directorio: bool = False) -> Path:
    """Valida una ruta absoluta externa a Git, OneDrive, red UNC y enlaces/uniones."""
    try:
        p = Path(valor)
    except (TypeError, ValueError) as exc:
        raise ErrorCustodia("Ruta no válida") from None
    _exigir(p.is_absolute(), "Se requiere una ruta absoluta externa")
    _exigir(not str(p).startswith(("//", "\\\\")), "No se permiten rutas de red UNC")
    _exigir(not p.is_symlink() and not p.is_junction(), "No se permiten enlaces simbólicos ni uniones")
    # Revisar todos los ancestros existentes para bloquear uniones/enlaces intermedios.
    for ancestro in (p, *p.parents):
        if ancestro.exists():
            _exigir(
                not ancestro.is_symlink() and not ancestro.is_junction(),
                "No se permiten rutas a través de enlaces simbólicos o uniones",
            )
    candidatos = [p]
    try:
        candidatos.append(p.resolve())
    except OSError:
        raise ErrorCustodia("No se pudo resolver la ruta externa") from None
    for q in candidatos:
        _exigir(not q.is_relative_to(_ROOT), "No se permiten rutas dentro del repositorio Git del TFG")
        _exigir(
            not any(s.casefold().startswith("onedrive") for s in q.parts),
            "No se permiten rutas bajo OneDrive o carpetas sincronizadas",
        )
        _exigir(
            not any((d / ".git").exists() for d in (q, *q.parents)),
            "No se permiten rutas dentro de ningún repositorio Git",
        )
        for env in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
            base = os.environ.get(env)
            if base:
                _exigir(
                    not q.is_relative_to(Path(base).resolve()),
                    "No se permiten rutas dentro de una carpeta OneDrive",
                )
    resuelta = p.resolve()
    if es_directorio and resuelta.exists():
        _exigir(resuelta.is_dir(), "La ruta indicada existe pero no es un directorio")
    if not es_directorio and resuelta.exists():
        _exigir(not resuelta.is_dir(), "La ruta de archivo apunta a un directorio")
    return resuelta


def validar_entorno_test(entorno: Any) -> str:
    """Rechaza estrictamente producción/real o cualquier valor distinto de TEST."""
    _exigir(isinstance(entorno, str), "El entorno debe ser una cadena válida")
    limpio = entorno.strip().upper()
    if limpio != ENTORNO_TEST:
        raise ErrorCustodia(
            "Entorno rechazado: este gestor opera exclusivamente en modo TEST "
            "con datos ficticios. Producción/REAL está bloqueado."
        )
    return ENTORNO_TEST


def validar_entorno_operativo(entorno: Any) -> str:
    """Admite únicamente entornos operativos ficticios (TEST o PREPRODUCCION); bloquea PRODUCCION."""
    _exigir(isinstance(entorno, str), "El entorno debe ser una cadena válida")
    limpio = entorno.strip().upper()
    if limpio == ENTORNO_PRODUCCION:
        raise ErrorCustodia(
            "Operación bloqueada: el entorno PRODUCCION permanece deshabilitado hasta "
            "completar P3-B, P3-C, P3-D, diagnóstico de seguridad Windows APTO y aprobaciones institucionales."
        )
    if limpio not in ENTORNOS_OPERATIVOS:
        raise ErrorCustodia(
            f"Entorno operativo rechazado ({entorno!r}): solo se admiten TEST o PREPRODUCCION con datos ficticios."
        )
    return limpio


def validar_entorno_perfil(entorno: Any) -> str:
    """Valida el nombre de entorno para perfiles de configuración (TEST, PREPRODUCCION o PRODUCCION bloqueado)."""
    _exigir(isinstance(entorno, str), "El entorno debe ser una cadena válida")
    limpio = entorno.strip().upper()
    if limpio not in ENTORNOS_CONOCIDOS:
        raise ErrorCustodia(
            "Entorno no reconocido: utilice TEST, PREPRODUCCION o PRODUCCION (perfil bloqueado)."
        )
    return limpio


def validar_instancia_id(instancia_id: Any, *, entorno: str) -> str:
    """Valida el identificador único de instancia y evita confusión nominal entre entornos."""
    _exigir(
        isinstance(instancia_id, str) and bool(_INSTANCIA_ID_RE.fullmatch(instancia_id.strip())),
        "instancia_id debe tener entre 3 y 64 caracteres alfanuméricos (o '.', '_', '-')",
    )
    limpio = instancia_id.strip()
    cf = limpio.casefold()
    if entorno == ENTORNO_PRODUCCION:
        _exigir(
            "test" not in cf and "preprod" not in cf,
            "Un perfil PRODUCCION no puede usar un instancia_id con referencia a TEST o PREPRODUCCION",
        )
    elif entorno == ENTORNO_PREPRODUCCION:
        _exigir(
            not (cf.startswith("test") or cf.endswith("test") or "-test-" in cf or "_test_" in cf),
            "Una instancia PREPRODUCCION no puede usar un instancia_id etiquetado como TEST",
        )
    return limpio


def crear_directorio_privado(carpeta: str | Path) -> Path:
    """Crea una carpeta con permisos privados 0o700 en POSIX sin depender de umask."""
    p = Path(carpeta)
    pendientes: list[Path] = []
    actual = p
    while not actual.exists():
        pendientes.append(actual)
        padre = actual.parent
        if padre == actual:
            break
        actual = padre
    for d in reversed(pendientes):
        if os.name == "nt":
            ntfs.crear_carpeta(d)
        else:
            d.mkdir(mode=0o700, exist_ok=True)
        if os.name == "posix":
            os.chmod(d, 0o700)
    if os.name == "posix":
        os.chmod(p, 0o700)
    ntfs.exigir(p)
    return p


def escribir_archivo_privado(
    ruta: str | Path,
    contenido: bytes | str,
    *,
    sobrescribir: bool = False,
) -> Path:
    """Escribe un archivo con permisos privados 0o600 en POSIX sin depender de umask."""
    destino = validar_ruta_externa_segura(ruta, es_directorio=False)
    crear_directorio_privado(destino.parent)
    datos = contenido.encode("utf-8") if isinstance(contenido, str) else contenido
    bin_flag = getattr(os, "O_BINARY", 0)

    if not sobrescribir:
        _exigir(not destino.exists(), "El archivo de destino ya existe; no se sobrescribirá")
        fd = os.open(destino, os.O_CREAT | os.O_EXCL | os.O_WRONLY | bin_flag, 0o600)
        try:
            if os.name == "posix":
                os.fchmod(fd, 0o600)
            ntfs.exigir(destino)
            total = 0
            while total < len(datos):
                total += os.write(fd, datos[total:])
        finally:
            os.close(fd)
        return destino

    if destino.exists():
        ntfs.exigir(destino)
    tmp = destino.with_name(f".{destino.name}.{secrets.token_hex(6)}.tmp")
    fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | bin_flag, 0o600)
    try:
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        ntfs.exigir(tmp)
        total = 0
        while total < len(datos):
            total += os.write(fd, datos[total:])
    except BaseException:
        os.close(fd)
        tmp.unlink(missing_ok=True)
        raise
    os.close(fd)
    try:
        os.replace(tmp, destino)
        ntfs.exigir(destino)
        if os.name == "posix":
            os.chmod(destino, 0o600)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return destino


def validar_version_contrato(version: Any, *, entorno: str = ENTORNO_TEST) -> str:
    """Exige exactamente la versión vigente del contrato correspondiente al entorno."""
    ent = validar_entorno_perfil(entorno)
    esperada = CONTRATOS_POR_ENTORNO[ent]
    _exigir(
        isinstance(version, str) and version == esperada,
        f"Versión de contrato inválida para {ent}: se exige exactamente '{esperada}'",
    )
    return version


def _verificar_directorios_sin_solape_ni_anidamiento(
    directorios: list[tuple[str, Path]],
) -> None:
    for i, (nombre_a, dir_a) in enumerate(directorios):
        for nombre_b, dir_b in directorios[i + 1 :]:
            if dir_a == dir_b:
                raise ErrorCustodia(
                    f"Separación requerida: '{nombre_a}' y '{nombre_b}' "
                    "deben estar en carpetas distintas"
                )
            if dir_a.is_relative_to(dir_b) or dir_b.is_relative_to(dir_a):
                raise ErrorCustodia(
                    f"Separación requerida: '{nombre_a}' y '{nombre_b}' "
                    "no pueden estar anidados uno dentro del otro"
                )


def validar_version_aviso(version: Any, *, entorno: str = ENTORNO_TEST) -> str:
    ent = validar_entorno_perfil(entorno)
    patron = _AVISO_RE_POR_ENTORNO[ent]
    prefijo = "TEST-" if ent == ENTORNO_TEST else ("PREPROD-" if ent == ENTORNO_PREPRODUCCION else "PROD-")
    _exigir(
        isinstance(version, str) and bool(patron.fullmatch(version)),
        f"La versión del aviso para {ent} debe tener prefijo {prefijo} (p. ej. {prefijo}1)",
    )
    return version


def validar_version_aviso_test(version: Any) -> str:
    return validar_version_aviso(version, entorno=ENTORNO_TEST)


def validar_ruta_manifiesto_segura(valor: str | Path) -> Path:
    """Valida la ruta absoluta de un manifiesto JSON congelado (en configs/ o externa, nunca OneDrive)."""
    try:
        p = Path(valor)
    except (TypeError, ValueError):
        raise ErrorCustodia("Ruta de manifiesto no válida") from None
    _exigir(p.is_absolute(), "La ruta del manifiesto debe ser absoluta")
    _exigir(not str(p).startswith(("//", "\\\\")), "No se permiten rutas de red UNC para el manifiesto")
    _exigir(not p.is_symlink() and not p.is_junction(), "No se permiten enlaces simbólicos ni uniones")
    for ancestro in (p, *p.parents):
        if ancestro.exists():
            _exigir(
                not ancestro.is_symlink() and not ancestro.is_junction(),
                "No se permiten rutas de manifiesto a través de enlaces simbólicos o uniones",
            )
    try:
        resuelta = p.resolve()
    except OSError:
        raise ErrorCustodia("No se pudo resolver la ruta del manifiesto") from None
    for q in (p, resuelta):
        _exigir(
            not any(s.casefold().startswith("onedrive") for s in q.parts),
            "No se permiten rutas de manifiesto bajo OneDrive",
        )
        for env in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
            base = os.environ.get(env)
            if base:
                _exigir(
                    not q.is_relative_to(Path(base).resolve()),
                    "No se permiten rutas de manifiesto dentro de OneDrive",
                )
    _exigir(resuelta.suffix.casefold() == ".json", "El manifiesto debe tener extensión .json")
    if resuelta.exists():
        _exigir(not resuelta.is_dir(), "La ruta del manifiesto apunta a un directorio")
    return resuelta


def validar_url_google_forms_sin_codigo(url: Any) -> str:
    """Valida una URL de respuesta de Google Forms sin parámetros prefill ni códigos incrustados."""
    _exigir(isinstance(url, str) and bool(url.strip()), "URL de Google Forms vacía o inválida")
    limpia = url.strip()
    parsed = urlparse(limpia)
    _exigir(
        parsed.scheme == "https"
        and parsed.netloc == "docs.google.com"
        and parsed.path.startswith("/forms/"),
        "La URL del formulario debe pertenecer a https://docs.google.com/forms/...",
    )
    query_cf = (parsed.query or "").casefold()
    frag_cf = (parsed.fragment or "").casefold()
    _exigir(
        "entry." not in query_cf and "entry." not in frag_cf,
        "No se permite incrustar parámetros de prerrelleno (entry.*) en la URL del formulario",
    )
    _exigir(
        forms_hm.INVITATION_CODE_RE.search(limpia) is None,
        "No se permite incrustar códigos de invitación en la URL del formulario",
    )
    return limpia


def validar_retencion_lote_horas(horas: Any) -> int:
    _exigir(
        isinstance(horas, int) and not isinstance(horas, bool) and 0 <= horas <= MAX_RETENCION_LOTE_HORAS,
        f"google_retencion_lote_horas debe ser un entero entre 0 y {MAX_RETENCION_LOTE_HORAS}",
    )
    return int(horas)


def _verificar_sin_secretos_en_dict(datos: dict[str, Any]) -> None:
    for k, v in datos.items():
        if not isinstance(k, str):
            raise ErrorCustodia("Configuración con claves inválidas")
        if k.startswith("_"):
            continue
        k_norm = k.strip().casefold()
        if k_norm == "google_ruta_token":
            if v is not None:
                _exigir(
                    isinstance(v, str)
                    and Path(v).is_absolute()
                    and Path(v).suffix.casefold() == ".json",
                    "google_ruta_token debe ser únicamente la ruta externa a un archivo .json, nunca un token incrustado",
                )
            continue
        if k_norm in _CLAVES_PROHIBIDAS or any(
            palabra in k_norm for palabra in ("secret", "password", "token", "oauth", "hmac")
        ):
            raise ErrorCustodia(
                "No se permiten claves, tokens ni secretos dentro del archivo de configuración"
            )
        if k not in _CAMPOS_CONFIG:
            raise ErrorCustodia(f"Campo no permitido en configuración: {k}")
        if isinstance(v, str) and _HEX64_RE.fullmatch(v.strip()):
            raise ErrorCustodia(
                "Se ha detectado una cadena hexadecimal de 64 caracteres prohibida en la configuración"
            )


@dataclass(frozen=True)
class ConfigCustodia:
    """Configuración persistente de una instancia de custodia (TEST, PREPRODUCCION o perfil PRODUCCION bloqueado)."""

    base: Path
    diario: Path
    informes: Path
    dir_copias: Path
    dir_lotes: Path
    dir_exportaciones: Path
    archivo_clave: Path | None = None
    entorno: str = ENTORNO_TEST
    version_contrato: str | None = None
    zona_horaria: str = "UTC"
    version_aviso_defecto: str | None = None
    descripcion: str = "Custodia operativa local TEST (datos ficticios)"
    google_form_id: str | None = None
    google_form_url: str | None = None
    google_ruta_credenciales: Path | None = None
    google_ruta_token: Path | None = None
    google_ruta_manifiesto: Path | None = None
    google_retencion_lote_horas: int = 24
    instancia_id: str | None = None
    dir_temporales: Path | None = None
    google_project_id: str | None = None
    google_cuenta_autorizada_esperada: str | None = None

    def __post_init__(self) -> None:
        ent = validar_entorno_perfil(self.entorno)
        object.__setattr__(self, "entorno", ent)

        contrato = (
            self.version_contrato
            if self.version_contrato is not None
            else CONTRATOS_POR_ENTORNO[ent]
        )
        validar_version_contrato(contrato, entorno=ent)
        object.__setattr__(self, "version_contrato", contrato)

        aviso = (
            self.version_aviso_defecto
            if self.version_aviso_defecto is not None
            else ("TEST-1" if ent == ENTORNO_TEST else ("PREPROD-1" if ent == ENTORNO_PREPRODUCCION else "PROD-1"))
        )
        validar_version_aviso(aviso, entorno=ent)
        object.__setattr__(self, "version_aviso_defecto", aviso)

        _exigir(
            self.zona_horaria in ZONAS_HORARIAS_VALIDAS,
            "Zona horaria no admitida (use UTC, Europe/Madrid o Atlantic/Canary)",
        )
        retencion = validar_retencion_lote_horas(self.google_retencion_lote_horas)

        inst_id = None
        if self.instancia_id is not None and str(self.instancia_id).strip():
            inst_id = validar_instancia_id(self.instancia_id, entorno=ent)
        elif ent in (ENTORNO_PREPRODUCCION, ENTORNO_PRODUCCION):
            raise ErrorCustodia(
                f"El entorno {ent} exige un identificador explícito de instancia ('instancia_id')"
            )

        if ent in (ENTORNO_PREPRODUCCION, ENTORNO_PRODUCCION):
            _exigir(
                self.archivo_clave is not None,
                f"El entorno {ent} exige un archivo_clave exclusivo dedicado (no se permite omitirlo)",
            )
            _exigir(
                self.dir_temporales is not None,
                f"El entorno {ent} exige una carpeta dedicada y protegida 'dir_temporales'",
            )

        google_form_id = None
        if self.google_form_id is not None and str(self.google_form_id).strip():
            fid = str(self.google_form_id).strip()
            try:
                forms_manifest.validar_form_id_entorno(
                    fid,
                    entorno=ent,
                    permitir_perfil_bloqueado=(ent == ENTORNO_PRODUCCION),
                )
            except ValueError as err:
                raise ErrorCustodia(str(err)) from None
            google_form_id = fid

        google_form_url = (
            validar_url_google_forms_sin_codigo(self.google_form_url)
            if self.google_form_url is not None and str(self.google_form_url).strip()
            else None
        )

        google_project_id = (
            str(self.google_project_id).strip()
            if self.google_project_id is not None and str(self.google_project_id).strip()
            else None
        )
        if google_project_id is not None:
            _exigir(
                bool(re.fullmatch(r"[a-zA-Z0-9._-]{3,64}", google_project_id)),
                "google_project_id no tiene un formato válido",
            )

        google_cuenta = (
            str(self.google_cuenta_autorizada_esperada).strip()
            if self.google_cuenta_autorizada_esperada is not None
            and str(self.google_cuenta_autorizada_esperada).strip()
            else None
        )
        if google_cuenta is not None:
            _exigir(
                "@" not in google_cuenta and len(google_cuenta) <= 80,
                "google_cuenta_autorizada_esperada debe describir un dominio/tipo institucional, nunca un correo personal",
            )

        base = validar_ruta_externa_segura(self.base, es_directorio=False)
        diario = validar_ruta_externa_segura(self.diario, es_directorio=False)
        informes = validar_ruta_externa_segura(self.informes, es_directorio=False)
        dir_copias = validar_ruta_externa_segura(self.dir_copias, es_directorio=True)
        dir_lotes = validar_ruta_externa_segura(self.dir_lotes, es_directorio=True)
        dir_exportaciones = validar_ruta_externa_segura(self.dir_exportaciones, es_directorio=True)
        dir_temporales = (
            validar_ruta_externa_segura(self.dir_temporales, es_directorio=True)
            if self.dir_temporales is not None
            else None
        )
        archivo_clave = (
            validar_ruta_externa_segura(self.archivo_clave, es_directorio=False)
            if self.archivo_clave is not None
            else None
        )
        google_cred = (
            validar_ruta_externa_segura(self.google_ruta_credenciales, es_directorio=False)
            if self.google_ruta_credenciales is not None
            else None
        )
        if google_cred is not None:
            _exigir(google_cred.suffix.casefold() == ".json", "google_ruta_credenciales debe ser un archivo .json")
        google_tok = (
            validar_ruta_externa_segura(self.google_ruta_token, es_directorio=False)
            if self.google_ruta_token is not None
            else None
        )
        if google_tok is not None:
            _exigir(google_tok.suffix.casefold() == ".json", "google_ruta_token debe ser un archivo .json")
        if google_cred is not None and google_tok is not None:
            _exigir(
                google_cred != google_tok,
                "google_ruta_credenciales y google_ruta_token no pueden apuntar al mismo archivo",
            )
        google_man = (
            validar_ruta_manifiesto_segura(self.google_ruta_manifiesto)
            if self.google_ruta_manifiesto is not None
            else None
        )

        # Todos los directorios operativos deben ser estrictamente distintos y no anidados.
        directorios_criticos: list[tuple[str, Path]] = [
            ("base", base.parent),
            ("diario", diario.parent),
            ("informes", informes.parent),
            ("lotes", dir_lotes),
            ("copias", dir_copias),
            ("exportaciones", dir_exportaciones),
        ]
        if dir_temporales is not None:
            directorios_criticos.append(("temporales", dir_temporales))
        if archivo_clave is not None:
            directorios_criticos.append(("clave", archivo_clave.parent))

        _verificar_directorios_sin_solape_ni_anidamiento(directorios_criticos)

        # Credenciales y token OAuth no pueden ubicarse dentro de carpetas operativas de custodia,
        # ni las carpetas operativas de custodia (incl. una base restaurada o temporales) pueden invadir OAuth.
        for etiqueta, ruta_oauth in (("google_ruta_credenciales", google_cred), ("google_ruta_token", google_tok)):
            if ruta_oauth is not None:
                for nombre_dir, carpeta_op in directorios_criticos:
                    _exigir(
                        not ruta_oauth.is_relative_to(carpeta_op),
                        f"Separación requerida: '{etiqueta}' no puede residir dentro de '{nombre_dir}'",
                    )
                    _exigir(
                        not carpeta_op.is_relative_to(ruta_oauth.parent),
                        f"Separación requerida: '{nombre_dir}' no puede invadir el directorio OAuth de '{etiqueta}'",
                    )
        if google_man is not None:
            for nombre_dir, carpeta_op in directorios_criticos:
                _exigir(
                    not google_man.is_relative_to(carpeta_op),
                    f"Separación requerida: 'google_ruta_manifiesto' no puede residir dentro de '{nombre_dir}'",
                )
            _exigir(
                google_man not in {base, diario, informes, archivo_clave, google_cred, google_tok},
                "Separación requerida: 'google_ruta_manifiesto' no puede coincidir con un archivo de custodia ni OAuth",
            )

        # Mismo volumen local para transacciones adjuntas SQLite (base, diario, informes).
        dev_base = _primer_ancestro_existente(base.parent).stat().st_dev
        dev_diario = _primer_ancestro_existente(diario.parent).stat().st_dev
        dev_informes = _primer_ancestro_existente(informes.parent).stat().st_dev
        _exigir(
            dev_base == dev_diario == dev_informes,
            "La base principal, el diario y la base de informes deben residir en el mismo volumen local",
        )

        object.__setattr__(self, "base", base)
        object.__setattr__(self, "diario", diario)
        object.__setattr__(self, "informes", informes)
        object.__setattr__(self, "dir_copias", dir_copias)
        object.__setattr__(self, "dir_lotes", dir_lotes)
        object.__setattr__(self, "dir_exportaciones", dir_exportaciones)
        object.__setattr__(self, "dir_temporales", dir_temporales)
        object.__setattr__(self, "archivo_clave", archivo_clave)
        object.__setattr__(self, "google_form_id", google_form_id)
        object.__setattr__(self, "google_form_url", google_form_url)
        object.__setattr__(self, "google_ruta_credenciales", google_cred)
        object.__setattr__(self, "google_ruta_token", google_tok)
        object.__setattr__(self, "google_ruta_manifiesto", google_man)
        object.__setattr__(self, "google_retencion_lote_horas", retencion)
        object.__setattr__(self, "instancia_id", inst_id)
        object.__setattr__(self, "google_project_id", google_project_id)
        object.__setattr__(self, "google_cuenta_autorizada_esperada", google_cuenta)

    def es_operativo(self) -> bool:
        """Indica si el entorno admite operaciones ficticias (True en TEST/PREPRODUCCION, False en PRODUCCION)."""
        return self.entorno in ENTORNOS_OPERATIVOS

    def directorios_protegidos(self) -> list[tuple[str, Path]]:
        dirs: list[tuple[str, Path]] = [
            ("base", self.base.parent),
            ("diario", self.diario.parent),
            ("informes", self.informes.parent),
            ("lotes", self.dir_lotes),
            ("copias", self.dir_copias),
            ("exportaciones", self.dir_exportaciones),
        ]
        if self.dir_temporales is not None:
            dirs.append(("temporales", self.dir_temporales))
        if self.archivo_clave is not None:
            dirs.append(("clave", self.archivo_clave.parent))
        return dirs

    def directorios_oauth(self) -> list[tuple[str, Path]]:
        dirs: list[tuple[str, Path]] = []
        if self.google_ruta_credenciales is not None:
            dirs.append(("google_credenciales", self.google_ruta_credenciales.parent))
        if self.google_ruta_token is not None:
            dirs.append(("google_token", self.google_ruta_token.parent))
        return dirs

    def carpetas_sensibles_diagnostico(self) -> list[tuple[str, Path]]:
        """Devuelve todas las carpetas sensibles sujetas a diagnóstico de seguridad Windows."""
        return self.directorios_protegidos() + self.directorios_oauth()

    def archivos_protegidos(self) -> set[Path]:
        protegidos = {self.base, self.diario, self.informes}
        if self.archivo_clave is not None:
            protegidos.add(self.archivo_clave)
        extras = set()
        for p in protegidos:
            for suf in ("-journal", "-wal", "-shm", ".mac"):
                extras.add(Path(str(p) + suf))
        for p_google in (
            self.google_ruta_credenciales,
            self.google_ruta_token,
            self.google_ruta_manifiesto,
        ):
            if p_google is not None:
                protegidos.add(p_google)
        return protegidos | extras

    def con_base(self, nueva_base: str | Path) -> ConfigCustodia:
        """Devuelve una nueva ConfigCustodia cambiando únicamente `base` y preservando todos los campos."""
        return ConfigCustodia(
            entorno=self.entorno,
            instancia_id=self.instancia_id,
            version_contrato=self.version_contrato,
            descripcion=self.descripcion,
            base=Path(nueva_base),
            diario=self.diario,
            informes=self.informes,
            archivo_clave=self.archivo_clave,
            dir_copias=self.dir_copias,
            dir_lotes=self.dir_lotes,
            dir_exportaciones=self.dir_exportaciones,
            dir_temporales=self.dir_temporales,
            zona_horaria=self.zona_horaria,
            version_aviso_defecto=self.version_aviso_defecto,
            google_form_id=self.google_form_id,
            google_form_url=self.google_form_url,
            google_ruta_credenciales=self.google_ruta_credenciales,
            google_ruta_token=self.google_ruta_token,
            google_ruta_manifiesto=self.google_ruta_manifiesto,
            google_retencion_lote_horas=self.google_retencion_lote_horas,
            google_project_id=self.google_project_id,
            google_cuenta_autorizada_esperada=self.google_cuenta_autorizada_esperada,
        )

    def preparar_directorios(self) -> None:
        """Crea las carpetas externas configuradas con permisos privados 0o700 en POSIX."""
        validar_entorno_operativo(self.entorno)
        for _, carpeta in self.directorios_protegidos():
            crear_directorio_privado(carpeta)
        # Revalidar volumen efectivo tras crear los directorios.
        dev_base = self.base.parent.stat().st_dev
        _exigir(
            dev_base == self.diario.parent.stat().st_dev == self.informes.parent.stat().st_dev,
            "Base, diario e informes no comparten el mismo volumen local",
        )

    def to_dict(self) -> dict[str, Any]:
        """Serializa la configuración sin incluir claves, códigos ni secretos."""
        salida: dict[str, Any] = {
            "entorno": self.entorno,
            "version_contrato": self.version_contrato,
            "descripcion": self.descripcion,
            "base": str(self.base),
            "diario": str(self.diario),
            "informes": str(self.informes),
            "archivo_clave": str(self.archivo_clave) if self.archivo_clave is not None else None,
            "dir_copias": str(self.dir_copias),
            "dir_lotes": str(self.dir_lotes),
            "dir_exportaciones": str(self.dir_exportaciones),
            "zona_horaria": self.zona_horaria,
            "version_aviso_defecto": self.version_aviso_defecto,
        }
        if self.instancia_id is not None:
            salida["instancia_id"] = self.instancia_id
        if self.dir_temporales is not None:
            salida["dir_temporales"] = str(self.dir_temporales)
        if any(
            v is not None
            for v in (
                self.google_form_id,
                self.google_form_url,
                self.google_ruta_credenciales,
                self.google_ruta_token,
                self.google_ruta_manifiesto,
                self.google_project_id,
                self.google_cuenta_autorizada_esperada,
            )
        ) or self.google_retencion_lote_horas != 24:
            salida["google_form_id"] = self.google_form_id
            salida["google_form_url"] = self.google_form_url
            salida["google_ruta_credenciales"] = (
                str(self.google_ruta_credenciales) if self.google_ruta_credenciales is not None else None
            )
            salida["google_ruta_token"] = (
                str(self.google_ruta_token) if self.google_ruta_token is not None else None
            )
            salida["google_ruta_manifiesto"] = (
                str(self.google_ruta_manifiesto) if self.google_ruta_manifiesto is not None else None
            )
            salida["google_retencion_lote_horas"] = self.google_retencion_lote_horas
            if self.google_project_id is not None:
                salida["google_project_id"] = self.google_project_id
            if self.google_cuenta_autorizada_esperada is not None:
                salida["google_cuenta_autorizada_esperada"] = self.google_cuenta_autorizada_esperada
        return salida

    @classmethod
    def from_dict(cls, datos: dict[str, Any]) -> ConfigCustodia:
        _exigir(isinstance(datos, dict), "La configuración debe ser un objeto JSON")
        _verificar_sin_secretos_en_dict(datos)
        ent = validar_entorno_perfil(datos.get("entorno"))
        version_contrato = validar_version_contrato(datos.get("version_contrato"), entorno=ent)
        requeridos = ("base", "diario", "informes", "dir_copias", "dir_lotes", "dir_exportaciones")
        for campo in requeridos:
            _exigir(
                isinstance(datos.get(campo), str) and bool(datos[campo].strip()),
                f"Falta la ruta obligatoria '{campo}' en la configuración",
            )
        clave = datos.get("archivo_clave")
        if clave is not None:
            _exigir(isinstance(clave, str) and bool(clave.strip()), "Ruta de archivo_clave inválida")
            clave = Path(clave)

        def _ruta_opt(nombre: str) -> Path | None:
            val = datos.get(nombre)
            if val is None:
                return None
            _exigir(isinstance(val, str) and bool(val.strip()), f"Ruta de {nombre} inválida")
            return Path(val)

        aviso_def = "TEST-1" if ent == ENTORNO_TEST else ("PREPROD-1" if ent == ENTORNO_PREPRODUCCION else "PROD-1")
        desc_def = (
            "Custodia operativa local TEST (datos ficticios)"
            if ent == ENTORNO_TEST
            else (
                "Custodia de preproducción aislada (datos ficticios, condiciones equivalentes a producción)"
                if ent == ENTORNO_PREPRODUCCION
                else "Perfil PRODUCCION preparado y BLOQUEADO (sin datos reales)"
            )
        )

        return cls(
            entorno=ent,
            instancia_id=datos.get("instancia_id"),
            version_contrato=version_contrato,
            descripcion=str(datos.get("descripcion") or desc_def),
            base=Path(datos["base"]),
            diario=Path(datos["diario"]),
            informes=Path(datos["informes"]),
            archivo_clave=clave,
            dir_copias=Path(datos["dir_copias"]),
            dir_lotes=Path(datos["dir_lotes"]),
            dir_exportaciones=Path(datos["dir_exportaciones"]),
            dir_temporales=_ruta_opt("dir_temporales"),
            zona_horaria=str(datos.get("zona_horaria") or "UTC"),
            version_aviso_defecto=str(datos.get("version_aviso_defecto") or aviso_def),
            google_form_id=datos.get("google_form_id"),
            google_form_url=datos.get("google_form_url"),
            google_ruta_credenciales=_ruta_opt("google_ruta_credenciales"),
            google_ruta_token=_ruta_opt("google_ruta_token"),
            google_ruta_manifiesto=_ruta_opt("google_ruta_manifiesto"),
            google_retencion_lote_horas=datos.get("google_retencion_lote_horas", 24),
            google_project_id=datos.get("google_project_id"),
            google_cuenta_autorizada_esperada=datos.get("google_cuenta_autorizada_esperada"),
        )


def validar_destino_lote_nuevo(
    config: ConfigCustodia,
    ruta_lote: str | Path,
    *,
    archivos_extra_protegidos: tuple[Path, ...] = (),
    directorios_extra_protegidos: tuple[Path, ...] = (),
) -> Path:
    """Valida que un lote a guardar sea un .json NUEVO estrictamente dentro de config.dir_lotes."""
    dir_lotes = validar_ruta_externa_segura(config.dir_lotes, es_directorio=True)
    destino = validar_ruta_externa_segura(ruta_lote, es_directorio=False)
    _exigir(
        destino.suffix.casefold() == ".json",
        "El destino de guardado del lote debe tener extensión .json",
    )
    _exigir(
        destino != dir_lotes and destino.is_relative_to(dir_lotes),
        "El lote solo puede guardarse en un archivo .json nuevo dentro de dir_lotes",
    )
    protegidos = set(config.archivos_protegidos())
    for p_ext in archivos_extra_protegidos:
        try:
            protegidos.add(Path(p_ext).resolve())
        except OSError:
            pass
    _exigir(
        destino not in protegidos,
        "El destino del lote coincide con un archivo protegido (base, clave, OAuth o manifiesto)",
    )
    otros_dirs = [
        (nombre, carpeta)
        for nombre, carpeta in config.directorios_protegidos()
        if nombre != "lotes"
    ] + config.directorios_oauth()
    for nombre, carpeta in otros_dirs:
        _exigir(
            not destino.is_relative_to(carpeta),
            f"El destino del lote no puede ubicarse dentro del directorio protegido '{nombre}'",
        )
    for d_ext in directorios_extra_protegidos:
        try:
            d_res = Path(d_ext).resolve()
        except OSError:
            continue
        _exigir(
            not destino.is_relative_to(d_res),
            "El destino del lote no puede ubicarse dentro de un directorio OAuth protegido",
        )
    _exigir(
        not destino.exists(),
        "El archivo de lote ya existe; no se permite sobrescribir destinos existentes",
    )
    return destino


def purgar_lotes_temporales_google(
    config: ConfigCustodia,
    *,
    forzar_todos: bool = False,
    ahora_epoch: float | None = None,
) -> dict[str, Any]:
    """Elimina lotes temporales de sincronización Google vencidos dentro de dir_lotes con protección."""
    dir_lotes = validar_ruta_externa_segura(config.dir_lotes, es_directorio=True)
    ahora = time.time() if ahora_epoch is None else float(ahora_epoch)
    limite_seg = 0 if forzar_todos else int(config.google_retencion_lote_horas) * 3600
    protegidos = config.archivos_protegidos()
    otros_dirs = [
        carpeta for nombre, carpeta in config.directorios_protegidos() if nombre != "lotes"
    ] + [carpeta for _, carpeta in config.directorios_oauth()]
    eliminados: list[str] = []
    conservados: list[str] = []
    if dir_lotes.is_dir():
        for archivo in sorted(dir_lotes.iterdir()):
            if (
                not archivo.is_file()
                or archivo.is_symlink()
                or archivo.is_junction()
                or not archivo.name.startswith(PREFIJO_LOTE_TMP_GOOGLE)
                or archivo.suffix.casefold() != ".json"
            ):
                continue
            res = archivo.resolve()
            if (
                res.parent != dir_lotes
                or not res.is_relative_to(dir_lotes)
                or res in protegidos
                or any(res.is_relative_to(d) for d in otros_dirs)
            ):
                continue
            antiguedad = max(0.0, ahora - archivo.stat().st_mtime)
            if forzar_todos or limite_seg == 0 or antiguedad >= limite_seg:
                archivo.unlink(missing_ok=True)
                eliminados.append(archivo.name)
            else:
                conservados.append(archivo.name)
    return {
        "retencion_horas": config.google_retencion_lote_horas,
        "forzado": forzar_todos,
        "eliminados_count": len(eliminados),
        "eliminados": eliminados,
        "conservados_count": len(conservados),
        "conservados": conservados,
    }


def validar_destino_copia_nuevo(
    config: ConfigCustodia,
    ruta_copia: str | Path,
) -> Path:
    """Valida que una copia firmada nueva sea un .sqlite inexistente estrictamente dentro de config.dir_copias."""
    dir_copias = validar_ruta_externa_segura(config.dir_copias, es_directorio=True)
    destino = validar_ruta_externa_segura(ruta_copia, es_directorio=False)
    _exigir(
        destino.suffix.casefold() == ".sqlite",
        "El archivo de copia firmada debe tener extensión .sqlite",
    )
    _exigir(
        destino != dir_copias and destino.is_relative_to(dir_copias),
        "Las copias firmadas solo pueden crearse dentro del directorio autorizado dir_copias",
    )
    _exigir(
        destino not in config.archivos_protegidos(),
        "El destino de copia coincide con un archivo protegido de custodia u OAuth",
    )
    otros_dirs = [
        (nombre, carpeta)
        for nombre, carpeta in config.directorios_protegidos()
        if nombre != "copias"
    ] + config.directorios_oauth()
    for nombre, carpeta in otros_dirs:
        _exigir(
            not destino.is_relative_to(carpeta),
            f"El destino de copia no puede invadir el directorio protegido '{nombre}'",
        )
    firma = validar_ruta_externa_segura(str(destino) + ".mac", es_directorio=False)
    _exigir(
        not destino.exists() and not firma.exists(),
        "El archivo de copia o su firma .mac ya existen; no se permite sobrescribir",
    )
    return destino


def validar_destino_exportacion_nuevo(
    config: ConfigCustodia,
    *,
    destino: str | Path | None = None,
    nombre_salida: str | None = None,
    directorios_extra_protegidos: tuple[Path, ...] = (),
) -> Path:
    """Valida que el destino de exportación sea una carpeta NUEVA estrictamente dentro de config.dir_exportaciones."""
    dir_exp = validar_ruta_externa_segura(config.dir_exportaciones, es_directorio=True)
    if destino is not None:
        dir_destino = validar_ruta_externa_segura(destino, es_directorio=False)
        _exigir(
            dir_destino != dir_exp and dir_destino.is_relative_to(dir_exp),
            "Las exportaciones solo pueden guardarse en una carpeta nueva dentro de dir_exportaciones",
        )
    else:
        prefijo = "export_PREPROD_" if config.entorno == ENTORNO_PREPRODUCCION else "export_TEST_"
        etiqueta = nombre_salida.strip() if nombre_salida else (
            prefijo
            + time.strftime("%Y%m%d_%H%M%S", time.gmtime())
            + "_"
            + secrets.token_hex(2)
        )
        _exigir(
            bool(re.fullmatch(r"[A-Za-z0-9._-]{1,64}", etiqueta)),
            "Nombre de exportación no válido (use letras, números, punto, guion o guion bajo)",
        )
        dir_destino = validar_ruta_externa_segura(dir_exp / etiqueta, es_directorio=False)
        _exigir(
            dir_destino != dir_exp and dir_destino.is_relative_to(dir_exp),
            "El destino de exportación debe permanecer dentro de dir_exportaciones",
        )

    _exigir(not dir_destino.exists(), "El directorio de destino ya existe; indique uno nuevo")
    _exigir(
        dir_destino not in config.archivos_protegidos(),
        "El destino de exportación coincide con un archivo protegido",
    )
    prohibidos = [
        (nombre, carpeta)
        for nombre, carpeta in config.directorios_protegidos()
        if nombre != "exportaciones"
    ] + config.directorios_oauth()
    for nombre, carpeta in prohibidos:
        _exigir(
            not dir_destino.is_relative_to(carpeta) and not carpeta.is_relative_to(dir_destino),
            f"El destino de exportación no puede solaparse con el directorio protegido '{nombre}'",
        )
    for d_ext in directorios_extra_protegidos:
        try:
            d_res = Path(d_ext).resolve()
        except OSError:
            continue
        _exigir(
            not dir_destino.is_relative_to(d_res) and not d_res.is_relative_to(dir_destino),
            "El destino de exportación no puede solaparse con un directorio OAuth protegido",
        )
    return dir_destino


def validar_destino_temporal_nuevo(config: ConfigCustodia, ruta_tmp: str | Path) -> Path:
    """Valida que un archivo temporal se cree exclusivamente dentro de config.dir_temporales."""
    _exigir(
        config.dir_temporales is not None,
        "La configuración no define dir_temporales protegido",
    )
    assert config.dir_temporales is not None
    dir_tmp = validar_ruta_externa_segura(config.dir_temporales, es_directorio=True)
    destino = validar_ruta_externa_segura(ruta_tmp, es_directorio=False)
    _exigir(
        destino != dir_tmp and destino.is_relative_to(dir_tmp),
        "Los archivos temporales solo pueden residir dentro de dir_temporales",
    )
    _exigir(destino not in config.archivos_protegidos(), "El destino temporal coincide con un archivo protegido")
    _exigir(not destino.exists(), "El archivo temporal de destino ya existe")
    return destino


def validar_destino_restauracion_nuevo(config: ConfigCustodia, destino_nuevo: str | Path) -> tuple[Path, ConfigCustodia]:
    """Valida un destino .sqlite nuevo para restauración preservando toda la configuración y OAuth."""
    destino = validar_ruta_externa_segura(destino_nuevo, es_directorio=False)
    _exigir(destino.suffix.casefold() == ".sqlite", "El destino de restauración debe tener extensión .sqlite")
    _exigir(not destino.exists(), "El destino de restauración debe ser un archivo nuevo inexistente")
    nueva_config = config.con_base(destino)
    return destino, nueva_config


def huella_publica_clave_archivo(ruta_clave: str | Path) -> str:
    """Calcula una huella SHA-256 truncada no reversible de una clave externa de 32 bytes sin exponerla."""
    ruta = _ruta(ruta_clave, existente=True)
    with ruta.open("rb") as fh:
        datos = fh.read(33)
    _exigir(len(datos) == 32, "El archivo de clave externa debe medir exactamente 32 bytes")
    return hashlib.sha256(b"TFG-KEY-FP-V1\0" + datos).hexdigest()[:16]


def validar_aislamiento_entre_configs(
    config_a: ConfigCustodia,
    config_b: ConfigCustodia,
) -> dict[str, Any]:
    """Verifica aislamiento estricto entre dos instancias/entornos (rutas, OAuth, manifiesto, form_id y clave)."""
    conflictos: list[str] = []
    if config_a.instancia_id and config_b.instancia_id and config_a.instancia_id == config_b.instancia_id:
        conflictos.append(
            f"Ambas instancias comparten el mismo instancia_id ('{config_a.instancia_id}')."
        )
    if config_a.google_form_id and config_b.google_form_id and config_a.google_form_id == config_b.google_form_id:
        conflictos.append(
            f"Ambas instancias reutilizan el mismo google_form_id ('{config_a.google_form_id}')."
        )
    if (
        config_a.google_ruta_manifiesto is not None
        and config_b.google_ruta_manifiesto is not None
        and config_a.google_ruta_manifiesto == config_b.google_ruta_manifiesto
    ):
        conflictos.append("Ambas instancias apuntan al mismo archivo de manifiesto congelado.")

    archivos_a = config_a.archivos_protegidos()
    archivos_b = config_b.archivos_protegidos()
    for compartido in sorted(archivos_a & archivos_b):
        conflictos.append(f"Archivo protegido compartido entre entornos: {compartido.name}")

    dirs_a = config_a.carpetas_sensibles_diagnostico()
    dirs_b = config_b.carpetas_sensibles_diagnostico()
    for nom_a, pa in dirs_a:
        for nom_b, pb in dirs_b:
            if pa == pb or pa.is_relative_to(pb) or pb.is_relative_to(pa):
                conflictos.append(
                    f"Solapamiento o anidamiento de directorios entre {config_a.entorno}:{nom_a} y {config_b.entorno}:{nom_b}."
                )

    if (
        config_a.archivo_clave is not None
        and config_b.archivo_clave is not None
        and config_a.archivo_clave.is_file()
        and config_b.archivo_clave.is_file()
    ):
        try:
            fp_a = huella_publica_clave_archivo(config_a.archivo_clave)
            fp_b = huella_publica_clave_archivo(config_b.archivo_clave)
            if fp_a == fp_b:
                conflictos.append(
                    "Reutilización de clave HMAC detectada entre instancias (misma huella criptográfica de clave)."
                )
        except ErrorCustodia:
            conflictos.append("No se pudo verificar la unicidad criptográfica de las claves externas.")

    return {
        "aisladas": len(conflictos) == 0,
        "entorno_a": config_a.entorno,
        "entorno_b": config_b.entorno,
        "num_conflictos": len(conflictos),
        "conflictos": conflictos,
    }


def construir_config_desde_raiz(
    raiz: str | Path,
    *,
    entorno: str = ENTORNO_TEST,
    instancia_id: str | None = None,
    usar_archivo_clave: bool = True,
    incluir_temporales: bool | None = None,
    zona_horaria: str = "UTC",
    version_aviso_defecto: str | None = None,
    descripcion: str | None = None,
    google_form_id: str | None = None,
    google_form_url: str | None = None,
    google_ruta_credenciales: str | Path | None = None,
    google_ruta_token: str | Path | None = None,
    google_ruta_manifiesto: str | Path | None = None,
    google_retencion_lote_horas: int = 24,
    google_project_id: str | None = None,
    google_cuenta_autorizada_esperada: str | None = None,
) -> ConfigCustodia:
    """Propone una distribución limpia con carpetas separadas bajo una raíz externa."""
    ent = validar_entorno_perfil(entorno)
    raiz_segura = validar_ruta_externa_segura(raiz, es_directorio=True)
    sufijo_ent = "test" if ent == ENTORNO_TEST else ("preprod" if ent == ENTORNO_PREPRODUCCION else "prod")
    con_tmp = (ent in (ENTORNO_PREPRODUCCION, ENTORNO_PRODUCCION)) if incluir_temporales is None else bool(incluir_temporales)
    if ent in (ENTORNO_PREPRODUCCION, ENTORNO_PRODUCCION):
        usar_archivo_clave = True
        con_tmp = True
        if instancia_id is None:
            instancia_id = f"{sufijo_ent}-instancia-01"
    aviso = version_aviso_defecto or (
        "TEST-1" if ent == ENTORNO_TEST else ("PREPROD-FORM-A-V1" if ent == ENTORNO_PREPRODUCCION else "PROD-FORM-A-V1")
    )
    desc = descripcion or (
        "Custodia operativa local TEST (datos ficticios)"
        if ent == ENTORNO_TEST
        else (
            "Custodia de preproducción aislada (datos ficticios, condiciones equivalentes a producción)"
            if ent == ENTORNO_PREPRODUCCION
            else "Perfil PRODUCCION preparado y BLOQUEADO (sin recogida de datos reales)"
        )
    )
    return ConfigCustodia(
        entorno=ent,
        instancia_id=instancia_id,
        version_contrato=CONTRATOS_POR_ENTORNO[ent],
        base=raiz_segura / "base" / f"custodia_{sufijo_ent}.sqlite",
        diario=raiz_segura / "diario" / f"diario_proteccion_{sufijo_ent}.sqlite" if ent != ENTORNO_TEST else raiz_segura / "diario" / "diario_proteccion.sqlite",
        informes=raiz_segura / "informes" / f"informes_{sufijo_ent}.sqlite",
        archivo_clave=(raiz_segura / "clave" / f"custodia_{sufijo_ent}.key") if usar_archivo_clave else None,
        dir_copias=raiz_segura / "copias",
        dir_lotes=raiz_segura / "lotes",
        dir_exportaciones=raiz_segura / "exportaciones",
        dir_temporales=(raiz_segura / "temporales") if con_tmp else None,
        zona_horaria=zona_horaria,
        version_aviso_defecto=aviso,
        descripcion=desc,
        google_form_id=google_form_id,
        google_form_url=google_form_url,
        google_ruta_credenciales=Path(google_ruta_credenciales) if google_ruta_credenciales is not None else None,
        google_ruta_token=Path(google_ruta_token) if google_ruta_token is not None else None,
        google_ruta_manifiesto=Path(google_ruta_manifiesto) if google_ruta_manifiesto is not None else None,
        google_retencion_lote_horas=google_retencion_lote_horas,
        google_project_id=google_project_id,
        google_cuenta_autorizada_esperada=google_cuenta_autorizada_esperada,
    )


def generar_clave_archivo(ruta: str | Path) -> Path:
    """Genera una clave binaria aleatoria de 32 bytes con permisos privados sin sobrescribir."""
    destino = validar_ruta_externa_segura(ruta, es_directorio=False)
    crear_directorio_privado(destino.parent)
    _exigir(not destino.exists(), "El archivo de clave ya existe; no se sobrescribirá")
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0)
    fd = os.open(destino, flags, 0o600)
    try:
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        ntfs.exigir(destino)
        datos = secrets.token_bytes(32)
        escritos = os.write(fd, datos)
        _exigir(escritos == 32, "No se pudo escribir la clave completa de 32 bytes")
    finally:
        os.close(fd)
    return destino


def validar_destino_configuracion(
    config: ConfigCustodia,
    ruta_json: str | Path,
    *,
    sobrescribir: bool = False,
) -> Path:
    """Valida anticipadamente una ruta destino JSON de configuración sin escribir nada."""
    destino = validar_ruta_externa_segura(ruta_json, es_directorio=False)
    _exigir(
        destino.suffix.casefold() == ".json",
        "El archivo de configuración debe tener extensión .json",
    )
    _exigir(
        destino not in config.archivos_protegidos(),
        "La ruta de configuración no puede coincidir con ningún archivo protegido de custodia",
    )
    for nombre, carpeta in config.directorios_protegidos() + config.directorios_oauth():
        _exigir(
            not destino.is_relative_to(carpeta),
            f"El archivo de configuración no puede guardarse dentro del directorio protegido '{nombre}'",
        )
    if destino.parent.exists():
        _exigir(destino.parent.is_dir(), "El directorio padre de la configuración no es una carpeta válida")
        ntfs.exigir(destino.parent)
    else:
        _primer_ancestro_existente(destino.parent)
    if destino.exists():
        if not sobrescribir:
            raise ErrorCustodia("El archivo de configuración ya existe; indique sobrescritura explícita")
        try:
            ntfs.exigir(destino)
            previo = json.loads(destino.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            raise ErrorCustodia(
                "El destino ya existe y no es un archivo de configuración JSON válido; no se sobrescribirá"
            ) from None
        _exigir(
            isinstance(previo, dict) and previo.get("entorno") == config.entorno,
            f"Solo se permite sobrescribir un archivo de configuración previo del mismo entorno ({config.entorno})",
        )
    return destino


def guardar_configuracion(config: ConfigCustodia, ruta_json: str | Path, *, sobrescribir: bool = False) -> Path:
    """Guarda la configuración en una ruta externa a Git, sin claves ni sobrescribir protegidos."""
    destino = validar_destino_configuracion(config, ruta_json, sobrescribir=sobrescribir)
    contenido = json.dumps(config.to_dict(), ensure_ascii=False, indent=2) + "\n"
    return escribir_archivo_privado(destino, contenido, sobrescribir=sobrescribir)


def cargar_configuracion(ruta_json: str | Path) -> ConfigCustodia:
    """Carga y valida una configuración desde un archivo JSON externo."""
    ruta = _ruta(ruta_json, existente=True)
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ErrorCustodia("No se pudo leer el archivo de configuración JSON") from None
    return ConfigCustodia.from_dict(datos)


def plantilla_configuracion() -> dict[str, Any]:
    """Devuelve la plantilla de configuración TEST sin claves, datos reales ni rutas de Git."""
    return {
        "_aviso": (
            "Plantilla de configuración exclusivamente TEST. Sustituya las rutas de ejemplo "
            "por directorios absolutos locales fuera de Git y de OneDrive. Nunca escriba claves "
            "HMAC ni códigos de participantes en este archivo."
        ),
        "entorno": ENTORNO_TEST,
        "version_contrato": CONTRATO_VERSION,
        "descripcion": "Sesión de ensayo local TEST (sin participantes reales)",
        "base": "C:\\CustodiaTFG_TEST\\sesion_01\\base\\custodia_test.sqlite",
        "diario": "C:\\CustodiaTFG_TEST\\sesion_01\\diario\\diario_proteccion.sqlite",
        "informes": "C:\\CustodiaTFG_TEST\\sesion_01\\informes\\informes_test.sqlite",
        "archivo_clave": "C:\\CustodiaTFG_TEST\\sesion_01\\clave\\custodia_test.key",
        "dir_copias": "C:\\CustodiaTFG_TEST\\sesion_01\\copias",
        "dir_lotes": "C:\\CustodiaTFG_TEST\\sesion_01\\lotes",
        "dir_exportaciones": "C:\\CustodiaTFG_TEST\\sesion_01\\exportaciones",
        "zona_horaria": "Europe/Madrid",
        "version_aviso_defecto": "TEST-FORM-A-V1",
        "google_form_id": "1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI",
        "google_form_url": "https://docs.google.com/forms/d/e/1FAIpQLSfKGAkOnVXsyvoUdFND6XfhOAPLDDZKYcs0ZtsdvgMKiFP3AA/viewform",
        "google_ruta_credenciales": "C:\\CustodiaTFG_TEST\\google_oauth\\client_secret_test.json",
        "google_ruta_token": "C:\\CustodiaTFG_TEST\\google_oauth\\token_forms_test.json",
        "google_ruta_manifiesto": "C:\\CustodiaTFG_TEST\\google_oauth\\manifiesto_form_a_test_api_v2_v1_2.json",
        "google_retencion_lote_horas": 24,
    }


def plantilla_configuracion_preproduccion() -> dict[str, Any]:
    """Devuelve la plantilla de configuración PREPRODUCCION (datos ficticios, condiciones equivalentes a producción)."""
    return {
        "_aviso": (
            "Plantilla de configuración PREPRODUCCION (P3-A). Reproduce la separación y seguridad "
            "de producción usando ÚNICAMENTE datos ficticios. No reutilice rutas, claves, manifiestos "
            "ni credenciales OAuth de TEST ni de PRODUCCION. Nunca escriba secretos en este JSON."
        ),
        "entorno": ENTORNO_PREPRODUCCION,
        "instancia_id": "preprod-ensayo-01",
        "version_contrato": CONTRATO_PREPRODUCCION,
        "descripcion": "Instancia de preproducción vacía y aislada (datos ficticios, sin recogida real)",
        "base": "C:\\CustodiaTFG_PREPROD\\instancia_01\\base\\custodia_preprod.sqlite",
        "diario": "C:\\CustodiaTFG_PREPROD\\instancia_01\\diario\\diario_proteccion_preprod.sqlite",
        "informes": "C:\\CustodiaTFG_PREPROD\\instancia_01\\informes\\informes_preprod.sqlite",
        "archivo_clave": "C:\\CustodiaTFG_PREPROD\\instancia_01\\clave\\custodia_preprod.key",
        "dir_copias": "C:\\CustodiaTFG_PREPROD\\instancia_01\\copias",
        "dir_lotes": "C:\\CustodiaTFG_PREPROD\\instancia_01\\lotes",
        "dir_exportaciones": "C:\\CustodiaTFG_PREPROD\\instancia_01\\exportaciones",
        "dir_temporales": "C:\\CustodiaTFG_PREPROD\\instancia_01\\temporales",
        "zona_horaria": "Europe/Madrid",
        "version_aviso_defecto": "PREPROD-FORM-A-V1",
        "google_form_id": "PREPROD-FORM-A-SIM-01",
        "google_form_url": None,
        "google_ruta_credenciales": "C:\\CustodiaTFG_PREPROD\\oauth_preprod\\client_secret_preprod.json",
        "google_ruta_token": "C:\\CustodiaTFG_PREPROD\\oauth_preprod\\token_forms_preprod.json",
        "google_ruta_manifiesto": "C:\\CustodiaTFG_PREPROD\\manifiestos\\manifiesto_form_a_preprod_v2.json",
        "google_retencion_lote_horas": 0,
        "google_project_id": "tfg-forms-preprod-pendiente",
        "google_cuenta_autorizada_esperada": "CUENTA_ENSAYO_SEPARADA_PREPROD",
    }


def plantilla_configuracion_produccion() -> dict[str, Any]:
    """Devuelve la plantilla del perfil PRODUCCION preparado y BLOQUEADO (sin datos reales ni secretos)."""
    return {
        "_aviso": (
            "PERFIL PRODUCCION BLOQUEADO (P3-A). Este archivo describe únicamente la topología "
            "prevista para una futura recogida real autorizada. El gestor bloquea toda inicialización, "
            "apertura o importación en PRODUCCION hasta completar P3-B, P3-C, P3-D, diagnóstico de "
            "seguridad Windows APTO y aprobaciones institucionales (CEUMA, DPD, tutor y F2.07). "
            "No migrar nunca datos ficticios ni reutilizar claves, formularios o credenciales de TEST."
        ),
        "entorno": ENTORNO_PRODUCCION,
        "instancia_id": "prod-estudio-a-bloqueada",
        "version_contrato": CONTRATO_PRODUCCION,
        "descripcion": "Perfil PRODUCCION preparado y BLOQUEADO (0 participantes reales)",
        "base": "C:\\CustodiaTFG_PROD\\estudio_a\\base\\custodia_prod.sqlite",
        "diario": "C:\\CustodiaTFG_PROD\\estudio_a\\diario\\diario_proteccion_prod.sqlite",
        "informes": "C:\\CustodiaTFG_PROD\\estudio_a\\informes\\informes_prod.sqlite",
        "archivo_clave": "C:\\CustodiaTFG_PROD\\estudio_a\\clave\\custodia_prod.key",
        "dir_copias": "C:\\CustodiaTFG_PROD\\estudio_a\\copias",
        "dir_lotes": "C:\\CustodiaTFG_PROD\\estudio_a\\lotes",
        "dir_exportaciones": "C:\\CustodiaTFG_PROD\\estudio_a\\exportaciones",
        "dir_temporales": "C:\\CustodiaTFG_PROD\\estudio_a\\temporales",
        "zona_horaria": "Europe/Madrid",
        "version_aviso_defecto": "PROD-FORM-A-V1",
        "google_form_id": "1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q",
        "google_form_url": None,
        "google_ruta_credenciales": "C:\\CustodiaTFG_PROD\\oauth_prod\\client_secret_prod.json",
        "google_ruta_token": "C:\\CustodiaTFG_PROD\\oauth_prod\\token_forms_prod.json",
        "google_ruta_manifiesto": "C:\\CustodiaTFG_PROD\\manifiestos\\manifiesto_form_a_prod_v2.json",
        "google_retencion_lote_horas": 0,
        "google_project_id": "tfg-forms-uma-prod-pendiente",
        "google_cuenta_autorizada_esperada": "CUENTA_INSTITUCIONAL_UMA_F2_07",
    }
