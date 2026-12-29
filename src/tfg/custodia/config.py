"""Configuración externa y validaciones estrictas de entorno TEST para el gestor de custodia."""
from __future__ import annotations

from dataclasses import dataclass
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
CONTRATO_VERSION = "0.2.0-hm-draft / custodia-v1-TEST"
ZONAS_HORARIAS_VALIDAS = ("UTC", "Europe/Madrid", "Atlantic/Canary")
_AVISO_TEST_RE = re.compile(r"TEST-[A-Za-z0-9._-]{1,40}")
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
    "version_contrato",
    "base",
    "diario",
    "informes",
    "archivo_clave",
    "dir_copias",
    "dir_lotes",
    "dir_exportaciones",
    "zona_horaria",
    "version_aviso_defecto",
    "descripcion",
    "google_form_id",
    "google_form_url",
    "google_ruta_credenciales",
    "google_ruta_token",
    "google_ruta_manifiesto",
    "google_retencion_lote_horas",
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
        d.mkdir(mode=0o700, exist_ok=True)
        if os.name == "posix":
            os.chmod(d, 0o700)
    if os.name == "posix":
        os.chmod(p, 0o700)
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
            total = 0
            while total < len(datos):
                total += os.write(fd, datos[total:])
        finally:
            os.close(fd)
        return destino

    tmp = destino.with_name(f".{destino.name}.{secrets.token_hex(6)}.tmp")
    fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | bin_flag, 0o600)
    try:
        if os.name == "posix":
            os.fchmod(fd, 0o600)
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
        if os.name == "posix":
            os.chmod(destino, 0o600)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return destino


def validar_version_contrato(version: Any) -> str:
    """Exige exactamente la versión vigente del contrato de custodia TEST."""
    _exigir(
        isinstance(version, str) and version == CONTRATO_VERSION,
        f"Versión de contrato inválida: se exige exactamente '{CONTRATO_VERSION}'",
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


def validar_version_aviso_test(version: Any) -> str:
    _exigir(
        isinstance(version, str) and bool(_AVISO_TEST_RE.fullmatch(version)),
        "La versión del aviso debe tener prefijo TEST- (p. ej. TEST-1)",
    )
    return version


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
    """Configuración persistente de una custodia local en entorno TEST."""

    base: Path
    diario: Path
    informes: Path
    dir_copias: Path
    dir_lotes: Path
    dir_exportaciones: Path
    archivo_clave: Path | None = None
    entorno: str = ENTORNO_TEST
    version_contrato: str = CONTRATO_VERSION
    zona_horaria: str = "UTC"
    version_aviso_defecto: str = "TEST-1"
    descripcion: str = "Custodia operativa local TEST (datos ficticios)"
    google_form_id: str | None = None
    google_form_url: str | None = None
    google_ruta_credenciales: Path | None = None
    google_ruta_token: Path | None = None
    google_ruta_manifiesto: Path | None = None
    google_retencion_lote_horas: int = 24

    def __post_init__(self) -> None:
        validar_entorno_test(self.entorno)
        object.__setattr__(self, "entorno", ENTORNO_TEST)
        validar_version_contrato(self.version_contrato)
        _exigir(
            self.zona_horaria in ZONAS_HORARIAS_VALIDAS,
            "Zona horaria no admitida (use UTC, Europe/Madrid o Atlantic/Canary)",
        )
        validar_version_aviso_test(self.version_aviso_defecto)
        retencion = validar_retencion_lote_horas(self.google_retencion_lote_horas)

        google_form_id = None
        if self.google_form_id is not None and str(self.google_form_id).strip():
            fid = str(self.google_form_id).strip()
            try:
                forms_manifest.validar_form_id_test(fid)
            except ValueError as err:
                raise ErrorCustodia(str(err)) from None
            google_form_id = fid

        google_form_url = (
            validar_url_google_forms_sin_codigo(self.google_form_url)
            if self.google_form_url is not None and str(self.google_form_url).strip()
            else None
        )

        base = validar_ruta_externa_segura(self.base, es_directorio=False)
        diario = validar_ruta_externa_segura(self.diario, es_directorio=False)
        informes = validar_ruta_externa_segura(self.informes, es_directorio=False)
        dir_copias = validar_ruta_externa_segura(self.dir_copias, es_directorio=True)
        dir_lotes = validar_ruta_externa_segura(self.dir_lotes, es_directorio=True)
        dir_exportaciones = validar_ruta_externa_segura(self.dir_exportaciones, es_directorio=True)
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
        if archivo_clave is not None:
            directorios_criticos.append(("clave", archivo_clave.parent))

        _verificar_directorios_sin_solape_ni_anidamiento(directorios_criticos)

        # Credenciales y token OAuth no pueden ubicarse dentro de carpetas operativas de custodia,
        # ni las carpetas operativas de custodia (incl. una base restaurada) pueden invadir OAuth.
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
                google_man not in {base, diario, informes, archivo_clave},
                "Separación requerida: 'google_ruta_manifiesto' no puede coincidir con un archivo de custodia",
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
        object.__setattr__(self, "archivo_clave", archivo_clave)
        object.__setattr__(self, "google_form_id", google_form_id)
        object.__setattr__(self, "google_form_url", google_form_url)
        object.__setattr__(self, "google_ruta_credenciales", google_cred)
        object.__setattr__(self, "google_ruta_token", google_tok)
        object.__setattr__(self, "google_ruta_manifiesto", google_man)
        object.__setattr__(self, "google_retencion_lote_horas", retencion)

    def directorios_protegidos(self) -> list[tuple[str, Path]]:
        dirs: list[tuple[str, Path]] = [
            ("base", self.base.parent),
            ("diario", self.diario.parent),
            ("informes", self.informes.parent),
            ("lotes", self.dir_lotes),
            ("copias", self.dir_copias),
            ("exportaciones", self.dir_exportaciones),
        ]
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
            version_contrato=self.version_contrato,
            descripcion=self.descripcion,
            base=Path(nueva_base),
            diario=self.diario,
            informes=self.informes,
            archivo_clave=self.archivo_clave,
            dir_copias=self.dir_copias,
            dir_lotes=self.dir_lotes,
            dir_exportaciones=self.dir_exportaciones,
            zona_horaria=self.zona_horaria,
            version_aviso_defecto=self.version_aviso_defecto,
            google_form_id=self.google_form_id,
            google_form_url=self.google_form_url,
            google_ruta_credenciales=self.google_ruta_credenciales,
            google_ruta_token=self.google_ruta_token,
            google_ruta_manifiesto=self.google_ruta_manifiesto,
            google_retencion_lote_horas=self.google_retencion_lote_horas,
        )

    def preparar_directorios(self) -> None:
        """Crea las carpetas externas configuradas con permisos privados 0o700 en POSIX."""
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
        if any(
            v is not None
            for v in (
                self.google_form_id,
                self.google_form_url,
                self.google_ruta_credenciales,
                self.google_ruta_token,
                self.google_ruta_manifiesto,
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
        return salida

    @classmethod
    def from_dict(cls, datos: dict[str, Any]) -> ConfigCustodia:
        _exigir(isinstance(datos, dict), "La configuración debe ser un objeto JSON")
        _verificar_sin_secretos_en_dict(datos)
        validar_entorno_test(datos.get("entorno"))
        version_contrato = validar_version_contrato(datos.get("version_contrato"))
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

        return cls(
            entorno=ENTORNO_TEST,
            version_contrato=version_contrato,
            descripcion=str(datos.get("descripcion") or "Custodia operativa local TEST (datos ficticios)"),
            base=Path(datos["base"]),
            diario=Path(datos["diario"]),
            informes=Path(datos["informes"]),
            archivo_clave=clave,
            dir_copias=Path(datos["dir_copias"]),
            dir_lotes=Path(datos["dir_lotes"]),
            dir_exportaciones=Path(datos["dir_exportaciones"]),
            zona_horaria=str(datos.get("zona_horaria") or "UTC"),
            version_aviso_defecto=str(datos.get("version_aviso_defecto") or "TEST-1"),
            google_form_id=datos.get("google_form_id"),
            google_form_url=datos.get("google_form_url"),
            google_ruta_credenciales=_ruta_opt("google_ruta_credenciales"),
            google_ruta_token=_ruta_opt("google_ruta_token"),
            google_ruta_manifiesto=_ruta_opt("google_ruta_manifiesto"),
            google_retencion_lote_horas=datos.get("google_retencion_lote_horas", 24),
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


def construir_config_desde_raiz(
    raiz: str | Path,
    *,
    usar_archivo_clave: bool = True,
    zona_horaria: str = "UTC",
    version_aviso_defecto: str = "TEST-1",
    descripcion: str = "Custodia operativa local TEST (datos ficticios)",
) -> ConfigCustodia:
    """Propone una distribución limpia con carpetas separadas bajo una raíz externa."""
    raiz_segura = validar_ruta_externa_segura(raiz, es_directorio=True)
    return ConfigCustodia(
        entorno=ENTORNO_TEST,
        base=raiz_segura / "base" / "custodia_test.sqlite",
        diario=raiz_segura / "diario" / "diario_proteccion.sqlite",
        informes=raiz_segura / "informes" / "informes_test.sqlite",
        archivo_clave=(raiz_segura / "clave" / "custodia_test.key") if usar_archivo_clave else None,
        dir_copias=raiz_segura / "copias",
        dir_lotes=raiz_segura / "lotes",
        dir_exportaciones=raiz_segura / "exportaciones",
        zona_horaria=zona_horaria,
        version_aviso_defecto=version_aviso_defecto,
        descripcion=descripcion,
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
    else:
        _primer_ancestro_existente(destino.parent)
    if destino.exists():
        if not sobrescribir:
            raise ErrorCustodia("El archivo de configuración ya existe; indique sobrescritura explícita")
        try:
            previo = json.loads(destino.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            raise ErrorCustodia(
                "El destino ya existe y no es un archivo de configuración JSON válido; no se sobrescribirá"
            ) from None
        _exigir(
            isinstance(previo, dict) and previo.get("entorno") == ENTORNO_TEST,
            "Solo se permite sobrescribir un archivo de configuración TEST previo",
        )
    return destino


def guardar_configuracion(config: ConfigCustodia, ruta_json: str | Path, *, sobrescribir: bool = False) -> Path:
    """Guarda la configuración TEST en una ruta externa a Git, sin claves ni sobrescribir protegidos."""
    destino = validar_destino_configuracion(config, ruta_json, sobrescribir=sobrescribir)
    contenido = json.dumps(config.to_dict(), ensure_ascii=False, indent=2) + "\n"
    return escribir_archivo_privado(destino, contenido, sobrescribir=sobrescribir)


def cargar_configuracion(ruta_json: str | Path) -> ConfigCustodia:
    """Carga y valida una configuración TEST desde un archivo JSON externo."""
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
        "google_ruta_manifiesto": "C:\\CustodiaTFG_TEST\\google_oauth\\manifiesto_form_a_test_api_v2.json",
        "google_retencion_lote_horas": 24,
    }
