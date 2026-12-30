"""Diagnóstico de seguridad en Windows, validación de secretos y base de comprobaciones institucionales (P3-A).

Principios de diseño (fail-closed, estrictamente de solo lectura):
- Nunca modifica ACL NTFS, nunca activa BitLocker ni cambia configuraciones globales del sistema.
- Diferencia explícitamente tres veredictos: APTO, BLOQUEADO y NO_VERIFICABLE.
  Un resultado NO_VERIFICABLE nunca habilita producción.
- Inspecciona permisos NTFS y propietario en Windows mediante Win32 API (advapi32.dll) por SIDs
  canónicos (independiente del idioma del sistema operativo y sin exponer nombres personales).
- Consulta tipo de unidad, sistema de archivos (NTFS) y estado BitLocker en modo estrictamente
  de solo lectura.
- Valida presencia, asociación criptográfica, exclusividad y acceso seguro a claves HMAC y
  credenciales/tokens OAuth sin rotar claves automáticamente ni imprimir secretos.
- Modela la base de comprobaciones institucionales sin inventar ni conceder autorizaciones.
"""
from __future__ import annotations

from contextlib import closing
import ctypes
from ctypes import wintypes
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
from typing import Any, Callable, Mapping, Sequence

from tfg.data import google_forms_client as gfc
from .config import (
    ENTORNO_PREPRODUCCION,
    ENTORNO_PRODUCCION,
    ENTORNO_TEST,
    ConfigCustodia,
    huella_publica_clave_archivo,
    validar_aislamiento_entre_configs,
    validar_ruta_externa_segura,
)
from .store import ErrorCustodia, _mac, _ruta

ESTADO_APTO = "APTO"
ESTADO_BLOQUEADO = "BLOQUEADO"
ESTADO_NO_VERIFICABLE = "NO_VERIFICABLE"
ESTADOS_DIAGNOSTICO = (ESTADO_APTO, ESTADO_BLOQUEADO, ESTADO_NO_VERIFICABLE)

# Constantes Win32 de seguridad NTFS (solo lectura)
_SE_FILE_OBJECT = 1
_OWNER_SECURITY_INFORMATION = 0x00000001
_DACL_SECURITY_INFORMATION = 0x00000004
_SE_DACL_PROTECTED = 0x1000
_ACL_SIZE_INFORMATION = 2
_ACCESS_ALLOWED_ACE_TYPE = 0
_ACCESS_DENIED_ACE_TYPE = 1
_INHERIT_ONLY_ACE = 0x08
_TOKEN_QUERY = 0x0008
_TOKEN_USER = 1

# Máscaras de acceso NTFS relevantes
_FILE_READ_DATA = 0x0001
_FILE_WRITE_DATA = 0x0002
_FILE_APPEND_DATA = 0x0004
_GENERIC_READ = 0x80000000
_GENERIC_WRITE = 0x40000000
_GENERIC_ALL = 0x10000000
_FILE_ALL_ACCESS = 0x001F01FF
_MASK_LECTURA = _FILE_READ_DATA | _GENERIC_READ | _GENERIC_ALL
_MASK_ESCRITURA = _FILE_WRITE_DATA | _FILE_APPEND_DATA | _GENERIC_WRITE | _GENERIC_ALL

# SIDs bien conocidos de Windows (independientes de idioma, sin PII)
_SID_SYSTEM = "S-1-5-18"
_SID_ADMINISTRATORS = "S-1-5-32-544"
_SID_CREATOR_OWNER = "S-1-3-0"
_SID_OWNER_RIGHTS = "S-1-3-4"
_SIDS_NO_AUTORIZADOS_CONOCIDOS: dict[str, str] = {
    "S-1-1-0": "EVERYONE",
    "S-1-5-11": "AUTHENTICATED_USERS",
    "S-1-5-32-545": "BUILTIN_USERS",
    "S-1-5-32-546": "BUILTIN_GUESTS",
    "S-1-5-7": "ANONYMOUS_LOGON",
    "S-1-5-4": "INTERACTIVE",
    "S-1-5-2": "NETWORK",
    "S-1-5-15": "THIS_ORGANIZATION",
}

# Tipos de unidad Win32 (GetDriveTypeW)
_DRIVE_TYPES: dict[int, str] = {
    0: "DESCONOCIDO",
    1: "SIN_RAIZ",
    2: "EXTRAIBLE",
    3: "DISCO_LOCAL_FIJO",
    4: "UNIDAD_RED_MAPEADA",
    5: "OPTICO",
    6: "DISCO_RAM",
}

# Propiedad Shell System.Volume.BitLockerProtection (Microsoft Property System)
_BITLOCKER_SHELL_MAP: dict[int, tuple[str, str]] = {
    0: (ESTADO_NO_VERIFICABLE, "ESTADO_DESCONOCIDO"),
    1: (ESTADO_APTO, "CIFRADO_PROTEGIDO"),
    2: (ESTADO_BLOQUEADO, "SIN_CIFRADO_BITLOCKER"),
    3: (ESTADO_BLOQUEADO, "CIFRADO_EN_PROGRESO"),
    4: (ESTADO_BLOQUEADO, "DESCIFRADO_EN_PROGRESO"),
    5: (ESTADO_BLOQUEADO, "PROTECCION_SUSPENDIDA"),
    6: (ESTADO_BLOQUEADO, "VOLUMEN_BLOQUEADO"),
    7: (ESTADO_BLOQUEADO, "ESPERANDO_ACTIVACION"),
    8: (ESTADO_BLOQUEADO, "ESPERANDO_ACTIVACION_DISPOSITIVO"),
}

_RE_USUARIO_WIN = re.compile(r"([A-Za-z]:\\Users\\)[^\\]+", re.IGNORECASE)
_RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_RE_HEX64 = re.compile(r"\b[a-fA-F0-9]{64}\b")

# Catálogo base de comprobaciones institucionales y técnicas para futura producción (sin conceder autorizaciones)
CATALOGO_REQUISITOS_INSTITUCIONALES: tuple[dict[str, str], ...] = (
    {
        "codigo": "CEUMA_RESOLUCION_FAVORABLE",
        "categoria": "ETICA",
        "descripcion": "Resolución ética favorable formal del CEUMA para Estudio A (y expediente conjunto si aplica).",
        "bloque_objetivo": "P3-D",
    },
    {
        "codigo": "DPD_UMA_EIPD_RAT",
        "categoria": "PRIVACIDAD_RGPD",
        "descripcion": "Conformidad del DPD UMA sobre EIPD, RAT y aviso legal definitivo (sustituyendo borrador DRAFT).",
        "bloque_objetivo": "P3-D",
    },
    {
        "codigo": "TUTOR_RATIFICACION_METODOLOGICA",
        "categoria": "ACADEMICA",
        "descripcion": "Ratificación formal del tutor sobre PEND-01..PEND-07, reglas Q14/EDICION y objetivo M05_025/M01.",
        "bloque_objetivo": "P3-D",
    },
    {
        "codigo": "CUENTA_GOOGLE_UMA_F2_07",
        "categoria": "INFRAESTRUCTURA_INSTITUCIONAL",
        "descripcion": "Cuenta institucional UMA y proyecto Google Cloud autorizado (F2.07) con manifiesto PROD-* congelado.",
        "bloque_objetivo": "P3-D",
    },
    {
        "codigo": "BLOQUE_P3_B_COPIAS_COMPLETAS",
        "categoria": "CONTINUIDAD",
        "descripcion": "Copias de seguridad completas verificables (base + diario + informes + custodia cifrada de clave).",
        "bloque_objetivo": "P3-B",
    },
    {
        "codigo": "BLOQUE_P3_C_RETIRADAS_PRODUCCION",
        "categoria": "DERECHOS_RGPD",
        "descripcion": "Procedimiento operativo de retiradas completas y supresión irreversible en producción.",
        "bloque_objetivo": "P3-C",
    },
    {
        "codigo": "BLOQUE_P3_D_APERTURA_CONTROLADA",
        "categoria": "GOBERNANZA",
        "descripcion": "Protocolo formal de apertura controlada y validación final previa al primer participante real.",
        "bloque_objetivo": "P3-D",
    },
)


def combinar_veredictos(veredictos: Sequence[str]) -> str:
    """Combina veredictos con política fail-closed: BLOQUEADO > NO_VERIFICABLE > APTO."""
    if not veredictos:
        return ESTADO_NO_VERIFICABLE
    conjunto = set(veredictos)
    if ESTADO_BLOQUEADO in conjunto:
        return ESTADO_BLOQUEADO
    if ESTADO_NO_VERIFICABLE in conjunto:
        return ESTADO_NO_VERIFICABLE
    if conjunto == {ESTADO_APTO}:
        return ESTADO_APTO
    return ESTADO_NO_VERIFICABLE


def sanitizar_ruta_publica(ruta: str | Path | None) -> str | None:
    """Oculta el nombre de perfil personal bajo C:\\Users\\<usuario> y cualquier secreto/correo."""
    if ruta is None:
        return None
    texto = str(ruta)
    texto = _RE_USUARIO_WIN.sub(r"\1<USUARIO>", texto)
    texto = _RE_EMAIL.sub("<CORREO_OMITIDO>", texto)
    texto = _RE_HEX64.sub("<HEX_OMITIDO>", texto)
    return texto


def _extraer_raiz_volumen(ruta: Path) -> str:
    drive = ruta.drive
    if drive:
        return drive.upper() + "\\"
    return str(ruta.anchor or "/")


# ---------------------------------------------------------------------------
# Sondas Win32 de solo lectura (NTFS ACL, tipo de volumen, sistema de archivos, BitLocker)
# ---------------------------------------------------------------------------


class _ACL_SIZE_INFORMATION_STRUCT(ctypes.Structure):
    _fields_ = [
        ("AceCount", wintypes.DWORD),
        ("AclBytesInUse", wintypes.DWORD),
        ("AclBytesFree", wintypes.DWORD),
    ]


class _ACE_HEADER(ctypes.Structure):
    _fields_ = [
        ("AceType", ctypes.c_ubyte),
        ("AceFlags", ctypes.c_ubyte),
        ("AceSize", wintypes.WORD),
    ]


class _ACCESS_ACE(ctypes.Structure):
    _fields_ = [
        ("Header", _ACE_HEADER),
        ("Mask", wintypes.DWORD),
        ("SidStart", wintypes.DWORD),
    ]


class _SID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Sid", ctypes.c_void_p),
        ("Attributes", wintypes.DWORD),
    ]


class _TOKEN_USER_STRUCT(ctypes.Structure):
    _fields_ = [("User", _SID_AND_ATTRIBUTES)]


def _sid_ptr_a_str(advapi32: Any, kernel32: Any, sid_ptr: ctypes.c_void_p) -> str | None:
    if not sid_ptr:
        return None
    str_ptr = ctypes.c_void_p()
    ok = advapi32.ConvertSidToStringSidW(sid_ptr, ctypes.byref(str_ptr))
    if not ok or not str_ptr.value:
        return None
    try:
        return ctypes.wstring_at(str_ptr.value)
    finally:
        kernel32.LocalFree(str_ptr)


def _sid_usuario_actual_windows() -> str | None:
    if os.name != "nt":
        return None
    advapi32 = ctypes.windll.advapi32
    kernel32 = ctypes.windll.kernel32
    advapi32.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
    advapi32.OpenProcessToken.restype = wintypes.BOOL
    advapi32.GetTokenInformation.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    advapi32.GetTokenInformation.restype = wintypes.BOOL
    advapi32.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    advapi32.ConvertSidToStringSidW.restype = wintypes.BOOL
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]

    token = wintypes.HANDLE()
    if not advapi32.OpenProcessToken(kernel32.GetCurrentProcess(), _TOKEN_QUERY, ctypes.byref(token)):
        return None
    try:
        needed = wintypes.DWORD(0)
        advapi32.GetTokenInformation(token, _TOKEN_USER, None, 0, ctypes.byref(needed))
        if needed.value == 0:
            return None
        buf = ctypes.create_string_buffer(needed.value)
        if not advapi32.GetTokenInformation(token, _TOKEN_USER, buf, needed.value, ctypes.byref(needed)):
            return None
        tu = ctypes.cast(buf, ctypes.POINTER(_TOKEN_USER_STRUCT)).contents
        return _sid_ptr_a_str(advapi32, kernel32, tu.User.Sid)
    finally:
        kernel32.CloseHandle(token)


def sonda_acl_sistema(ruta: Path, *, requiere_escritura: bool = True) -> dict[str, Any]:
    """Inspecciona propietario y permisos efectivos de una ruta en modo estrictamente de solo lectura."""
    if not ruta.exists():
        return {
            "existe": False,
            "verificable": False,
            "veredicto": ESTADO_NO_VERIFICABLE,
            "propietario_estado": "NO_EXISTE",
            "permisos_usuario_actual": "NO_VERIFICABLE",
            "dacl_nula": False,
            "herencia_bloqueada": None,
            "acceso_no_autorizado": False,
            "principales_no_autorizados": [],
            "principales_autorizados": [],
            "motivos": ["La ruta todavía no existe en disco; no se puede verificar su ACL."],
        }

    # Comprobar enlaces/uniones en la ruta o ancestros
    for ancestro in (ruta, *ruta.parents):
        if ancestro.exists() and (ancestro.is_symlink() or ancestro.is_junction()):
            return {
                "existe": True,
                "verificable": True,
                "veredicto": ESTADO_BLOQUEADO,
                "propietario_estado": "ENLACE_PROHIBIDO",
                "permisos_usuario_actual": "NO_APLICABLE",
                "dacl_nula": False,
                "herencia_bloqueada": False,
                "acceso_no_autorizado": True,
                "principales_no_autorizados": ["ENLACE_SIMBOLICO_O_UNION"],
                "principales_autorizados": [],
                "motivos": ["Ruta o ancestro con enlace simbólico o unión de Windows prohibida."],
            }

    if os.name != "nt":
        # En POSIX se comprueba propietario y modo 0o077, pero NTFS/Windows queda NO_VERIFICABLE.
        st = ruta.stat()
        propietario_ok = st.st_uid == os.geteuid()
        sin_terceros = (st.st_mode & 0o077) == 0
        motivos = []
        if not propietario_ok:
            motivos.append("El propietario POSIX no coincide con el usuario actual.")
        if not sin_terceros:
            motivos.append("Permisos POSIX abiertos a grupo u otros (se exige 0700/0600).")
        if motivos:
            return {
                "existe": True,
                "verificable": True,
                "veredicto": ESTADO_BLOQUEADO,
                "propietario_estado": "PROPIETARIO_ACTUAL" if propietario_ok else "OTRO_PROPIETARIO",
                "permisos_usuario_actual": "VERIFICADO_POSIX",
                "dacl_nula": False,
                "herencia_bloqueada": None,
                "acceso_no_autorizado": not sin_terceros,
                "principales_no_autorizados": ["GRUPO_U_OTROS_POSIX"] if not sin_terceros else [],
                "principales_autorizados": ["USUARIO_ACTUAL"] if propietario_ok else [],
                "motivos": motivos,
            }
        return {
            "existe": True,
            "verificable": False,
            "veredicto": ESTADO_NO_VERIFICABLE,
            "propietario_estado": "PROPIETARIO_ACTUAL",
            "permisos_usuario_actual": "LECTURA_ESCRITURA",
            "dacl_nula": False,
            "herencia_bloqueada": None,
            "acceso_no_autorizado": False,
            "principales_no_autorizados": [],
            "principales_autorizados": ["USUARIO_ACTUAL"],
            "motivos": ["Sistema no Windows: los permisos NTFS de Windows no son verificables aquí."],
        }

    # Inspección nativa Windows NTFS vía advapi32.dll (solo lectura, sin PII)
    sid_actual = _sid_usuario_actual_windows()
    if not sid_actual:
        return {
            "existe": True,
            "verificable": False,
            "veredicto": ESTADO_NO_VERIFICABLE,
            "propietario_estado": "NO_VERIFICABLE",
            "permisos_usuario_actual": "NO_VERIFICABLE",
            "dacl_nula": False,
            "herencia_bloqueada": None,
            "acceso_no_autorizado": False,
            "principales_no_autorizados": [],
            "principales_autorizados": [],
            "motivos": ["No se pudo obtener el SID del usuario actual en Windows."],
        }

    advapi32 = ctypes.windll.advapi32
    kernel32 = ctypes.windll.kernel32
    advapi32.GetNamedSecurityInfoW.argtypes = [
        wintypes.LPCWSTR,
        ctypes.c_int,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
    ]
    advapi32.GetNamedSecurityInfoW.restype = wintypes.DWORD
    advapi32.GetSecurityDescriptorControl.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(wintypes.WORD),
        ctypes.POINTER(wintypes.DWORD),
    ]
    advapi32.GetSecurityDescriptorControl.restype = wintypes.BOOL
    advapi32.GetAclInformation.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.c_int,
    ]
    advapi32.GetAclInformation.restype = wintypes.BOOL
    advapi32.GetAce.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)]
    advapi32.GetAce.restype = wintypes.BOOL
    advapi32.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    advapi32.ConvertSidToStringSidW.restype = wintypes.BOOL
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]

    group_ptr = ctypes.c_void_p()
    owner_ptr = ctypes.c_void_p()
    dacl_ptr = ctypes.c_void_p()
    sd_ptr = ctypes.c_void_p()
    err = advapi32.GetNamedSecurityInfoW(
        str(ruta),
        _SE_FILE_OBJECT,
        _OWNER_SECURITY_INFORMATION | 2 | _DACL_SECURITY_INFORMATION,  # AccessCheck exige grupo
        ctypes.byref(owner_ptr),
        ctypes.byref(group_ptr),
        ctypes.byref(dacl_ptr),
        None,
        ctypes.byref(sd_ptr),
    )
    if err != 0 or not sd_ptr.value:
        return {
            "existe": True,
            "verificable": False,
            "veredicto": ESTADO_NO_VERIFICABLE,
            "propietario_estado": "NO_VERIFICABLE",
            "permisos_usuario_actual": "NO_VERIFICABLE",
            "dacl_nula": False,
            "herencia_bloqueada": None,
            "acceso_no_autorizado": False,
            "principales_no_autorizados": [],
            "principales_autorizados": [],
            "motivos": [f"No se pudo leer el descriptor de seguridad NTFS (código Win32 {err})."],
        }

    try:
        owner_sid = _sid_ptr_a_str(advapi32, kernel32, owner_ptr)
        if owner_sid == sid_actual:
            propietario_estado = "PROPIETARIO_ACTUAL"
        elif owner_sid == _SID_ADMINISTRATORS:
            propietario_estado = "ADMINISTRATORS"
        elif owner_sid == _SID_SYSTEM:
            propietario_estado = "SYSTEM"
        elif owner_sid is None:
            propietario_estado = "NO_VERIFICABLE"
        else:
            propietario_estado = "OTRO_PROPIETARIO"

        control = wintypes.WORD(0)
        revision = wintypes.DWORD(0)
        herencia_bloqueada: bool | None = None
        if advapi32.GetSecurityDescriptorControl(sd_ptr, ctypes.byref(control), ctypes.byref(revision)):
            herencia_bloqueada = bool(control.value & _SE_DACL_PROTECTED)

        if not dacl_ptr.value:
            return {
                "existe": True,
                "verificable": True,
                "veredicto": ESTADO_BLOQUEADO,
                "propietario_estado": propietario_estado,
                "permisos_usuario_actual": "ACCESO_SIN_RESTRICCIONES",
                "dacl_nula": True,
                "herencia_bloqueada": herencia_bloqueada,
                "acceso_no_autorizado": True,
                "principales_no_autorizados": ["DACL_NULA_TODOS"],
                "principales_autorizados": [],
                "motivos": ["La ruta tiene una DACL NTFS nula (acceso abierto a todos los usuarios)."],
            }

        acl_info = _ACL_SIZE_INFORMATION_STRUCT()
        if not advapi32.GetAclInformation(
            dacl_ptr,
            ctypes.byref(acl_info),
            ctypes.sizeof(acl_info),
            _ACL_SIZE_INFORMATION,
        ):
            return {
                "existe": True,
                "verificable": False,
                "veredicto": ESTADO_NO_VERIFICABLE,
                "propietario_estado": propietario_estado,
                "permisos_usuario_actual": "NO_VERIFICABLE",
                "dacl_nula": False,
                "herencia_bloqueada": herencia_bloqueada,
                "acceso_no_autorizado": False,
                "principales_no_autorizados": [],
                "principales_autorizados": [],
                "motivos": ["No se pudo enumerar las entradas ACE de la DACL NTFS."],
            }

        allow_masks: dict[str, int] = {}
        fiable = herencia_bloqueada is not None and bool(group_ptr.value)
        propaga = False
        directa = 0
        es_directorio = ruta.is_dir()

        for idx in range(acl_info.AceCount):
            ace_ptr = ctypes.c_void_p()
            if not advapi32.GetAce(dacl_ptr, idx, ctypes.byref(ace_ptr)) or not ace_ptr.value:
                fiable = False
                break
            ace = ctypes.cast(ace_ptr, ctypes.POINTER(_ACCESS_ACE)).contents
            flags = ace.Header.AceFlags
            # Perfil cerrado. Ni ACE desconocida ni DENY se reducen a una resta de máscaras.
            if ace.Header.AceType != _ACCESS_ALLOWED_ACE_TYPE or flags & ~0x1F:
                fiable = False
                break
            sid_ptr = ctypes.c_void_p(ace_ptr.value + _ACCESS_ACE.SidStart.offset)
            sid_str = _sid_ptr_a_str(advapi32, kernel32, sid_ptr)
            if not sid_str:
                fiable = False
                break
            mask = int(ace.Mask)
            allow_masks[sid_str] = allow_masks.get(sid_str, 0) | mask
            if sid_str in (sid_actual, _SID_OWNER_RIGHTS):
                if not flags & _INHERIT_ONLY_ACE:
                    directa |= mask
                if flags & 7 == 3 and mask & 0x1301BF == 0x1301BF:  # OI + CI, sin NO_PROPAGATE
                    propaga = True

        principales_autorizados: list[str] = []
        principales_no_autorizados: list[str] = []
        otros_no_aut_count = 0

        for sid_str, mask in allow_masks.items():
            if sid_str == sid_actual:
                principales_autorizados.append("USUARIO_ACTUAL")
            elif sid_str == _SID_OWNER_RIGHTS and owner_sid == sid_actual:
                principales_autorizados.append("OWNER_RIGHTS")
            elif sid_str == _SID_SYSTEM:
                principales_autorizados.append("SYSTEM")
            elif sid_str == _SID_ADMINISTRATORS:
                principales_autorizados.append("ADMINISTRATORS")
            elif sid_str in _SIDS_NO_AUTORIZADOS_CONOCIDOS:
                principales_no_autorizados.append(_SIDS_NO_AUTORIZADOS_CONOCIDOS[sid_str])
            else:
                otros_no_aut_count += 1

        if otros_no_aut_count > 0:
            principales_no_autorizados.append(f"OTROS_PRINCIPALES_LOCALES({otros_no_aut_count})")

        # Evaluar permisos efectivos del usuario actual (incluyendo OWNER_RIGHTS S-1-3-4 si es el propietario)
        from . import ntfs
        tiene_lectura = bool(directa & _MASK_LECTURA) and ntfs.acceso_efectivo(sd_ptr, False, es_directorio)
        tiene_escritura = bool(directa & _MASK_ESCRITURA) and ntfs.acceso_efectivo(sd_ptr, True, es_directorio)
        if tiene_lectura and tiene_escritura:
            perm_user = "LECTURA_ESCRITURA"
        elif tiene_lectura:
            perm_user = "SOLO_LECTURA"
        else:
            perm_user = "SIN_ACCESO_EXPLICITO"

        motivos: list[str] = []
        bloqueado = False

        if not fiable or (es_directorio and requiere_escritura and not propaga):
            bloqueado = True
            motivos.append("DACL no admitida o sin permisos privados heredables para archivos y carpetas.")
        if propietario_estado not in ("PROPIETARIO_ACTUAL",):
            bloqueado = True
            motivos.append(
                f"El propietario NTFS ({propietario_estado}) no coincide con el usuario custodio actual."
            )
        if principales_no_autorizados:
            bloqueado = True
            motivos.append(
                "Permisos NTFS concedidos a principales no autorizados: "
                + ", ".join(sorted(principales_no_autorizados))
            )
        if not tiene_lectura:
            bloqueado = True
            motivos.append("El usuario actual no dispone de permiso efectivo explícito de lectura NTFS.")
        elif requiere_escritura and not tiene_escritura:
            bloqueado = True
            motivos.append("El usuario actual no dispone de permiso efectivo explícito de escritura NTFS.")

        if herencia_bloqueada is False and not bloqueado:
            motivos.append(
                "Advertencia: la herencia NTFS sigue activa (aunque no se detectan terceros en la DACL actual)."
            )

        veredicto = ESTADO_BLOQUEADO if bloqueado else ESTADO_APTO
        return {
            "existe": True,
            "verificable": True,
            "veredicto": veredicto,
            "propietario_estado": propietario_estado,
            "permisos_usuario_actual": perm_user,
            "dacl_nula": False,
            "herencia_bloqueada": herencia_bloqueada,
            "acceso_no_autorizado": bool(principales_no_autorizados),
            "principales_no_autorizados": sorted(principales_no_autorizados),
            "principales_autorizados": sorted(set(principales_autorizados)),
            "motivos": motivos,
        }
    finally:
        kernel32.LocalFree(sd_ptr)


def sonda_volumen_sistema(raiz_volumen: str) -> dict[str, Any]:
    """Consulta tipo de unidad y sistema de archivos en modo estrictamente de solo lectura."""
    if os.name != "nt":
        return {
            "volumen": raiz_volumen,
            "tipo_unidad": "NO_WINDOWS",
            "sistema_archivos": "NO_WINDOWS",
            "veredicto": ESTADO_NO_VERIFICABLE,
            "motivos": ["Sistema no Windows: no es posible certificar unidad local NTFS."],
        }
    if not re.fullmatch(r"[A-Za-z]:\\", raiz_volumen):
        return {
            "volumen": raiz_volumen,
            "tipo_unidad": "FORMATO_NO_ESTANDAR",
            "sistema_archivos": "DESCONOCIDO",
            "veredicto": ESTADO_BLOQUEADO,
            "motivos": ["El volumen no corresponde a una unidad local estándar (p. ej. C:\\)."],
        }
    k32 = ctypes.windll.kernel32
    k32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
    k32.GetDriveTypeW.restype = wintypes.UINT
    k32.GetVolumeInformationW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.LPWSTR,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPWSTR,
        wintypes.DWORD,
    ]
    k32.GetVolumeInformationW.restype = wintypes.BOOL

    drive_code = int(k32.GetDriveTypeW(raiz_volumen))
    tipo_unidad = _DRIVE_TYPES.get(drive_code, "DESCONOCIDO")
    fs_buf = ctypes.create_unicode_buffer(64)
    fs_ok = bool(k32.GetVolumeInformationW(raiz_volumen, None, 0, None, None, None, fs_buf, 64))
    sistema_archivos = fs_buf.value.upper() if fs_ok and fs_buf.value else "DESCONOCIDO"

    motivos: list[str] = []
    if drive_code in (0, 1):
        veredicto = ESTADO_NO_VERIFICABLE
        motivos.append(f"Tipo de unidad no verificable ({tipo_unidad}).")
    elif drive_code != 3:
        veredicto = ESTADO_BLOQUEADO
        motivos.append(f"Unidad no permitida para custodia ({tipo_unidad}); se exige disco local fijo.")
    elif not fs_ok or sistema_archivos == "DESCONOCIDO":
        veredicto = ESTADO_NO_VERIFICABLE
        motivos.append("No se pudo determinar el sistema de archivos del volumen.")
    elif sistema_archivos != "NTFS":
        veredicto = ESTADO_BLOQUEADO
        motivos.append(f"Sistema de archivos '{sistema_archivos}' incompatible: se requiere NTFS.")
    else:
        veredicto = ESTADO_APTO

    return {
        "volumen": raiz_volumen,
        "tipo_unidad": tipo_unidad,
        "sistema_archivos": sistema_archivos,
        "veredicto": veredicto,
        "motivos": motivos,
    }


def _consultar_bitlocker_shell(raiz_volumen: str) -> int | None:
    """Consulta la propiedad de solo lectura System.Volume.BitLockerProtection sin privilegios admin."""
    if os.name != "nt" or not re.fullmatch(r"[A-Za-z]:\\", raiz_volumen):
        return None
    unidad_segura = raiz_volumen[:2] + "\\"
    cmd = [
        "powershell",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        (
            "$sh = New-Object -ComObject Shell.Application; "
            f"$v = $sh.NameSpace('{unidad_segura}').Self.ExtendedProperty('System.Volume.BitLockerProtection'); "
            "if ($null -ne $v) { Write-Output $v }"
        ),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=6, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    salida = proc.stdout.strip()
    if salida.isdigit():
        return int(salida)
    return None


def _consultar_bitlocker_manage_bde(raiz_volumen: str) -> tuple[str, str, str] | None:
    """Fallback estrictamente de solo lectura vía manage-bde -status."""
    if os.name != "nt" or not re.fullmatch(r"[A-Za-z]:\\", raiz_volumen):
        return None
    unidad = raiz_volumen[:2]
    try:
        proc = subprocess.run(
            ["manage-bde", "-status", unidad],
            capture_output=True,
            text=True,
            timeout=6,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    texto = (proc.stdout or "") + "\n" + (proc.stderr or "")
    cf = texto.casefold()
    if proc.returncode != 0 or "error:" in cf or "deneg" in cf or "denied" in cf:
        return None
    if (
        ("protection on" in cf or "protección activada" in cf or "proteccion activada" in cf)
        and ("100%" in cf or "100,0%" in cf or "100.0%" in cf or "fully encrypted" in cf or "cifrado por completo" in cf)
    ):
        return ESTADO_APTO, "CIFRADO_PROTEGIDO", "manage-bde -status"
    if (
        "protection off" in cf
        or "protección desactivada" in cf
        or "proteccion desactivada" in cf
        or "fully decrypted" in cf
        or "descifrado por completo" in cf
    ):
        return ESTADO_BLOQUEADO, "SIN_CIFRADO_BITLOCKER", "manage-bde -status"
    if "encryption in progress" in cf or "cifrado en curso" in cf:
        return ESTADO_BLOQUEADO, "CIFRADO_EN_PROGRESO", "manage-bde -status"
    return ESTADO_NO_VERIFICABLE, "ESTADO_NO_INTERPRETABLE", "manage-bde -status"


def sonda_cifrado_volumen_sistema(raiz_volumen: str) -> dict[str, Any]:
    """Consulta el estado de cifrado de volumen (BitLocker) sin modificar ninguna configuración."""
    if os.name != "nt":
        return {
            "volumen": raiz_volumen,
            "estado_cifrado": "NO_WINDOWS",
            "fuente": "sistema",
            "veredicto": ESTADO_NO_VERIFICABLE,
            "motivos": ["Sistema no Windows: no es posible verificar BitLocker."],
        }
    codigo_shell = _consultar_bitlocker_shell(raiz_volumen)
    if codigo_shell is not None and codigo_shell in _BITLOCKER_SHELL_MAP:
        veredicto, estado = _BITLOCKER_SHELL_MAP[codigo_shell]
        if veredicto != ESTADO_NO_VERIFICABLE:
            motivos = (
                []
                if veredicto == ESTADO_APTO
                else [f"El volumen {raiz_volumen} no tiene cifrado BitLocker activo y protegido ({estado})."]
            )
            return {
                "volumen": raiz_volumen,
                "estado_cifrado": estado,
                "codigo_shell_bitlocker": codigo_shell,
                "fuente": "System.Volume.BitLockerProtection",
                "veredicto": veredicto,
                "motivos": motivos,
            }

    bde = _consultar_bitlocker_manage_bde(raiz_volumen)
    if bde is not None:
        veredicto, estado, fuente = bde
        motivos = (
            []
            if veredicto == ESTADO_APTO
            else [f"El volumen {raiz_volumen} reporta estado de cifrado {estado} ({fuente})."]
        )
        return {
            "volumen": raiz_volumen,
            "estado_cifrado": estado,
            "fuente": fuente,
            "veredicto": veredicto,
            "motivos": motivos,
        }

    return {
        "volumen": raiz_volumen,
        "estado_cifrado": "NO_VERIFICABLE",
        "fuente": "ninguna_disponible",
        "veredicto": ESTADO_NO_VERIFICABLE,
        "motivos": [
            f"No se pudo verificar el estado de cifrado BitLocker en {raiz_volumen} "
            "(se requieren privilegios de consulta o servicio disponible). Un estado desconocido bloquea producción."
        ],
    }


# ---------------------------------------------------------------------------
# Validación de secretos (HMAC + OAuth) y política de recuperación/sustitución
# ---------------------------------------------------------------------------


def _verificar_asociacion_clave_sqlite(config: ConfigCustodia, clave_bytes: bytes) -> dict[str, Any]:
    """Comprueba en modo solo lectura si la clave HMAC valida base, diario e informes existentes."""
    if not config.base.is_file() and not config.diario.is_file():
        return {
            "verificado": True,
            "instancia_inicializada": False,
            "veredicto": ESTADO_APTO,
            "detalle": "Instancia todavía sin inicializar; la clave se asociará al crear la base vacía.",
        }
    if not (config.base.is_file() and config.diario.is_file()):
        return {
            "verificado": False,
            "instancia_inicializada": True,
            "veredicto": ESTADO_BLOQUEADO,
            "detalle": "Estado inconsistente: falta la base principal o el diario de protección.",
        }
    try:
        with closing(sqlite3.connect(config.base.as_uri() + "?mode=ro", uri=True)) as db_base:
            inst = db_base.execute(
                "SELECT uuid, generacion, revision, secuencia, sello FROM instancia WHERE id=1"
            ).fetchone()
            tiene_vinc = (
                db_base.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='gestor_vinculo_entorno'"
                ).fetchone()
                is not None
            )
            vinc = (
                db_base.execute(
                    "SELECT entorno, instancia_id, version_contrato, sello FROM gestor_vinculo_entorno WHERE id=1"
                ).fetchone()
                if tiene_vinc
                else None
            )
        with closing(sqlite3.connect(config.diario.as_uri() + "?mode=ro", uri=True)) as db_diario:
            ctrl = db_diario.execute(
                "SELECT uuid, generacion, revision, secuencia, sello FROM control WHERE id=1"
            ).fetchone()
            ultimo = b""
            if ctrl and ctrl[3]:
                fila_u = db_diario.execute(
                    "SELECT firma FROM hechos WHERE seq=?", (ctrl[3],)
                ).fetchone()
                if not fila_u:
                    return {
                        "verificado": False,
                        "instancia_inicializada": True,
                        "veredicto": ESTADO_BLOQUEADO,
                        "detalle": "Diario de protección incompleto al validar asociación de clave.",
                    }
                ultimo = fila_u[0]
        if not inst or not ctrl:
            return {
                "verificado": False,
                "instancia_inicializada": True,
                "veredicto": ESTADO_BLOQUEADO,
                "detalle": "Faltan registros de control en base o diario.",
            }
        sello_diario = _mac(clave_bytes, "estado", ctrl[0], ctrl[1], ctrl[2], ctrl[3], ultimo.hex())
        sello_base = _mac(clave_bytes, "estado", inst[0], inst[1], inst[2], inst[3], ultimo.hex())
        if not (
            hmac.compare_digest(sello_diario, ctrl[4])
            and hmac.compare_digest(sello_base, inst[4])
            and inst[0] == ctrl[0]
        ):
            return {
                "verificado": False,
                "instancia_inicializada": True,
                "veredicto": ESTADO_BLOQUEADO,
                "detalle": "La clave HMAC no corresponde a los sellos de esta base y diario.",
            }
        if vinc is not None:
            sello_vinc = _mac(clave_bytes, "vinculo-entorno", inst[0], vinc[0], vinc[1], vinc[2])
            if not (isinstance(vinc[3], bytes) and hmac.compare_digest(sello_vinc, vinc[3])):
                return {
                    "verificado": False,
                    "instancia_inicializada": True,
                    "veredicto": ESTADO_BLOQUEADO,
                    "detalle": "Sello de vínculo de entorno inválido para la clave configurada.",
                }
            if vinc[0] != config.entorno:
                return {
                    "verificado": False,
                    "instancia_inicializada": True,
                    "veredicto": ESTADO_BLOQUEADO,
                    "detalle": (
                        f"Mezcla de entornos bloqueada: la base pertenece a '{vinc[0]}' "
                        f"y la configuración es '{config.entorno}'."
                    ),
                }
            if config.instancia_id and vinc[1] != config.instancia_id:
                return {
                    "verificado": False,
                    "instancia_inicializada": True,
                    "veredicto": ESTADO_BLOQUEADO,
                    "detalle": "La base pertenece a una instancia distinta a la configurada.",
                }
        elif config.entorno != ENTORNO_TEST:
            return {
                "verificado": False,
                "instancia_inicializada": True,
                "veredicto": ESTADO_BLOQUEADO,
                "detalle": (
                    f"La base carece de sello de entorno y no puede abrirse ni reutilizarse en {config.entorno}."
                ),
            }

        if config.informes.is_file():
            with closing(sqlite3.connect(config.informes.as_uri() + "?mode=ro", uri=True)) as db_inf:
                ident = db_inf.execute("SELECT sello FROM identidad").fetchall()
            esperado_inf = _mac(clave_bytes, "recepcion", inst[0])
            if not (len(ident) == 1 and isinstance(ident[0][0], bytes) and hmac.compare_digest(esperado_inf, ident[0][0])):
                return {
                    "verificado": False,
                    "instancia_inicializada": True,
                    "veredicto": ESTADO_BLOQUEADO,
                    "detalle": "La base externa de informes no coincide con la clave ni con la instancia.",
                }

        return {
            "verificado": True,
            "instancia_inicializada": True,
            "veredicto": ESTADO_APTO,
            "detalle": "La clave HMAC coincide con base, diario, vínculo de entorno e informes existentes.",
        }
    except (OSError, sqlite3.Error, ErrorCustodia):
        return {
            "verificado": False,
            "instancia_inicializada": True,
            "veredicto": ESTADO_BLOQUEADO,
            "detalle": "Error al verificar la asociación criptográfica de la clave con SQLite.",
        }


def validar_secretos_instancia(
    config: ConfigCustodia,
    *,
    otras_configs: Sequence[ConfigCustodia] = (),
    sonda_acl: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Valida presencia, asociación, exclusividad y acceso seguro a clave HMAC y secretos OAuth.

    No rota claves automáticamente ni expone material secreto en la salida.
    """
    acl_fn = sonda_acl or sonda_acl_sistema
    hallazgos: list[str] = []
    veredictos: list[str] = []

    # 1. Clave HMAC
    hmac_info: dict[str, Any] = {
        "modo": "ARCHIVO_DEDICADO" if config.archivo_clave is not None else "VARIABLE_ENTORNO",
        "ruta_sanitizada": sanitizar_ruta_publica(config.archivo_clave),
        "presente": False,
        "longitud_valida_32b": False,
        "entropia_minima_ok": False,
        "huella_publica_sha256": None,
        "exclusiva_frente_a_otras_instancias": True,
        "asociacion_instancia": None,
        "acl_archivo": None,
        "veredicto": ESTADO_BLOQUEADO,
    }

    clave_bytes: bytes | None = None
    if config.archivo_clave is None:
        if config.entorno == ENTORNO_TEST:
            raw_env = os.environ.get("TFG_CUSTODIA_HMAC_HEX", "")
            if re.fullmatch(r"[a-fA-F0-9]{64}", raw_env):
                clave_bytes = bytes.fromhex(raw_env)
                hmac_info["presente"] = True
                hmac_info["longitud_valida_32b"] = True
                hmac_info["entropia_minima_ok"] = len(set(clave_bytes)) >= 8
                hmac_info["huella_publica_sha256"] = hashlib.sha256(b"TFG-KEY-FP-V1\0" + clave_bytes).hexdigest()[:16]
                hmac_info["veredicto"] = ESTADO_APTO if hmac_info["entropia_minima_ok"] else ESTADO_BLOQUEADO
                hallazgos.append(
                    "TEST utiliza variable de entorno TFG_CUSTODIA_HMAC_HEX; para preproducción/producción "
                    "se exige archivo de clave exclusivo dedicado."
                )
            else:
                hallazgos.append("Falta clave HMAC válida en TFG_CUSTODIA_HMAC_HEX.")
                hmac_info["veredicto"] = ESTADO_BLOQUEADO
        else:
            hallazgos.append(f"El entorno {config.entorno} exige archivo_clave exclusivo.")
            hmac_info["veredicto"] = ESTADO_BLOQUEADO
    else:
        try:
            validar_ruta_externa_segura(config.archivo_clave, es_directorio=False)
        except ErrorCustodia as err:
            hallazgos.append(f"Ruta de archivo_clave no segura: {err}")
            hmac_info["veredicto"] = ESTADO_BLOQUEADO
        else:
            if not config.archivo_clave.is_file():
                hallazgos.append("El archivo de clave HMAC configurado todavía no existe en disco.")
                hmac_info["veredicto"] = ESTADO_BLOQUEADO
            else:
                hmac_info["presente"] = True
                try:
                    ruta_seg = _ruta(config.archivo_clave, existente=True)
                    with ruta_seg.open("rb") as fh:
                        datos_k = fh.read(33)
                    if len(datos_k) == 32:
                        hmac_info["longitud_valida_32b"] = True
                        clave_bytes = datos_k
                        entropia_ok = len(set(datos_k)) >= 8
                        hmac_info["entropia_minima_ok"] = entropia_ok
                        hmac_info["huella_publica_sha256"] = huella_publica_clave_archivo(ruta_seg)
                        if not entropia_ok:
                            hallazgos.append("La clave HMAC presenta entropía insuficiente (bytes repetidos o nulos).")
                    else:
                        hallazgos.append("El archivo de clave HMAC no mide exactamente 32 bytes.")
                except (OSError, ErrorCustodia) as err:
                    hallazgos.append(f"No se pudo validar el archivo de clave HMAC: {err}")

                acl_clave = acl_fn(config.archivo_clave, requiere_escritura=False)
                hmac_info["acl_archivo"] = {
                    "veredicto": acl_clave["veredicto"],
                    "propietario_estado": acl_clave["propietario_estado"],
                    "acceso_no_autorizado": acl_clave["acceso_no_autorizado"],
                    "principales_no_autorizados": acl_clave["principales_no_autorizados"],
                    "motivos": acl_clave["motivos"],
                }

                # Comprobar exclusividad frente a otras instancias conocidas
                if clave_bytes is not None and hmac_info["huella_publica_sha256"]:
                    for otra in otras_configs:
                        if otra.archivo_clave is not None and otra.archivo_clave.is_file():
                            try:
                                fp_otra = huella_publica_clave_archivo(otra.archivo_clave)
                                if fp_otra == hmac_info["huella_publica_sha256"]:
                                    hmac_info["exclusiva_frente_a_otras_instancias"] = False
                                    hallazgos.append(
                                        f"Clave HMAC duplicada respecto a la instancia '{otra.entorno}'."
                                    )
                            except ErrorCustodia:
                                pass

                asoc = _verificar_asociacion_clave_sqlite(config, clave_bytes) if clave_bytes is not None else {
                    "verificado": False,
                    "instancia_inicializada": config.base.is_file(),
                    "veredicto": ESTADO_BLOQUEADO,
                    "detalle": "Sin clave válida para comprobar asociación con SQLite.",
                }
                hmac_info["asociacion_instancia"] = asoc
                if asoc["veredicto"] != ESTADO_APTO:
                    hallazgos.append(asoc["detalle"])

                ver_clave = combinar_veredictos([
                    ESTADO_APTO if hmac_info["longitud_valida_32b"] else ESTADO_BLOQUEADO,
                    ESTADO_APTO if hmac_info["entropia_minima_ok"] else ESTADO_BLOQUEADO,
                    ESTADO_APTO if hmac_info["exclusiva_frente_a_otras_instancias"] else ESTADO_BLOQUEADO,
                    asoc["veredicto"],
                    acl_clave["veredicto"],
                ])
                hmac_info["veredicto"] = ver_clave

    veredictos.append(hmac_info["veredicto"])

    # 2. Credenciales y token OAuth (externos al repositorio, permisos mínimos)
    oauth_configurado = any(
        p is not None for p in (config.google_ruta_credenciales, config.google_ruta_token)
    )
    oauth_info: dict[str, Any] = {
        "configurado": oauth_configurado,
        "ruta_credenciales_sanitizada": sanitizar_ruta_publica(config.google_ruta_credenciales),
        "ruta_token_sanitizada": sanitizar_ruta_publica(config.google_ruta_token),
        "credenciales_presentes": bool(config.google_ruta_credenciales and config.google_ruta_credenciales.is_file()),
        "token_presente": bool(config.google_ruta_token and config.google_ruta_token.is_file()),
        "credenciales_validas": False,
        "token_valido": False,
        "scopes_minimos_ok": False,
        "entorno_token_coincide": None,
        "project_id_coincide": None,
        "acl_credenciales": None,
        "acl_token": None,
        "veredicto": ESTADO_APTO if (not oauth_configurado and config.entorno == ENTORNO_TEST) else ESTADO_BLOQUEADO,
    }

    if not oauth_configurado:
        if config.entorno == ENTORNO_PRODUCCION:
            oauth_info["veredicto"] = ESTADO_BLOQUEADO
            hallazgos.append("PRODUCCION requiere rutas externas dedicadas de credenciales y token OAuth institucional.")
        elif config.entorno == ENTORNO_PREPRODUCCION:
            # Preproducción puede ensayar circuitos locales ficticios sin OAuth, o con OAuth dedicado.
            oauth_info["veredicto"] = ESTADO_NO_VERIFICABLE
            hallazgos.append(
                "PREPRODUCCION sin credenciales OAuth configuradas: válido para ensayo local de lotes ficticios, "
                "pero OAuth queda NO_VERIFICABLE respecto a producción."
            )
    else:
        sub_oauth: list[str] = []
        if config.google_ruta_credenciales is None or config.google_ruta_token is None:
            sub_oauth.append(ESTADO_BLOQUEADO)
            hallazgos.append("Configuración OAuth incompleta: debe definir credenciales y token por separado.")
        else:
            diag_g = gfc.diagnostico_credenciales(
                config.google_ruta_credenciales,
                config.google_ruta_token,
                entorno=config.entorno,
            )
            oauth_info["credenciales_validas"] = bool(diag_g.get("credenciales_validas"))
            oauth_info["token_valido"] = bool(diag_g.get("token_valido"))
            scopes_tok = diag_g.get("scopes_token")
            oauth_info["scopes_minimos_ok"] = (
                isinstance(scopes_tok, list) and set(scopes_tok) == set(gfc.SCOPES_FORMS_SOLO_LECTURA)
            )
            if diag_g.get("project_id") and config.google_project_id:
                coincide_proj = diag_g["project_id"] == config.google_project_id
                oauth_info["project_id_coincide"] = coincide_proj
                if not coincide_proj:
                    sub_oauth.append(ESTADO_BLOQUEADO)
                    hallazgos.append("El project_id de las credenciales OAuth no coincide con google_project_id.")

            if not oauth_info["credenciales_validas"]:
                sub_oauth.append(ESTADO_BLOQUEADO)
                hallazgos.extend(diag_g.get("advertencias", []))
            else:
                acl_cred = acl_fn(config.google_ruta_credenciales, requiere_escritura=False)
                oauth_info["acl_credenciales"] = {
                    "veredicto": acl_cred["veredicto"],
                    "propietario_estado": acl_cred["propietario_estado"],
                    "acceso_no_autorizado": acl_cred["acceso_no_autorizado"],
                    "principales_no_autorizados": acl_cred["principales_no_autorizados"],
                }
                sub_oauth.append(acl_cred["veredicto"])

            if not config.google_ruta_token.is_file():
                sub_oauth.append(ESTADO_BLOQUEADO)
                hallazgos.append("El archivo de token OAuth configurado no existe todavía.")
            elif not oauth_info["token_valido"] or not oauth_info["scopes_minimos_ok"]:
                oauth_info["entorno_token_coincide"] = False if any("Aislamiento de entornos" in a for a in diag_g.get("advertencias", [])) else None
                sub_oauth.append(ESTADO_BLOQUEADO)
                hallazgos.extend(diag_g.get("advertencias", []))
            else:
                oauth_info["entorno_token_coincide"] = True
                acl_tok = acl_fn(config.google_ruta_token, requiere_escritura=True)
                oauth_info["acl_token"] = {
                    "veredicto": acl_tok["veredicto"],
                    "propietario_estado": acl_tok["propietario_estado"],
                    "acceso_no_autorizado": acl_tok["acceso_no_autorizado"],
                    "principales_no_autorizados": acl_tok["principales_no_autorizados"],
                }
                sub_oauth.append(acl_tok["veredicto"])

            # Exclusividad OAuth frente a otras instancias
            for otra in otras_configs:
                for campo_o in ("google_ruta_credenciales", "google_ruta_token"):
                    p_a = getattr(config, campo_o)
                    p_b = getattr(otra, campo_o)
                    if p_a is not None and p_b is not None and p_a == p_b:
                        sub_oauth.append(ESTADO_BLOQUEADO)
                        hallazgos.append(f"Archivo OAuth compartido ({campo_o}) con entorno '{otra.entorno}'.")

            oauth_info["veredicto"] = combinar_veredictos(sub_oauth) if sub_oauth else ESTADO_BLOQUEADO

    veredictos.append(oauth_info["veredicto"])

    # 3. Verificación de aislamiento frente a otras configuraciones de referencia
    aislamiento_instancias = [
        validar_aislamiento_entre_configs(config, otra) for otra in otras_configs
    ]
    for res_ais in aislamiento_instancias:
        if not res_ais["aisladas"]:
            veredictos.append(ESTADO_BLOQUEADO)
            hallazgos.extend(res_ais["conflictos"])

    return {
        "entorno": config.entorno,
        "veredicto": combinar_veredictos(veredictos),
        "rotacion_automatica_claves_habilitada": False,
        "clave_hmac": hmac_info,
        "oauth": oauth_info,
        "aislamiento_frente_a_otras_instancias": aislamiento_instancias,
        "hallazgos": list(dict.fromkeys(hallazgos)),
    }


def politica_recuperacion_y_sustitucion_claves() -> dict[str, Any]:
    """Documentación estructurada del procedimiento seguro de custodia, recuperación y sustitución de claves."""
    return {
        "rotacion_automatica_habilitada": False,
        "motivo_sin_rotacion_automatica": (
            "La clave HMAC de 32 bytes sella huellas irreversibles de códigos personales, invitaciones, "
            "respuestas nativas, cadena de diario, firmas de informes E2, copias .mac y paquetes E3. "
            "Sustituirla automáticamente sin migración formal rompería la verificación criptográfica existente."
        ),
        "custodia_preventiva_clave": [
            "Generar exactamente una clave exclusiva de 32 bytes por instancia y entorno fuera de Git y OneDrive.",
            "Conservar una copia de recuperación cifrada fuera de línea (soporte cifrado/custodia física autorizada UMA), separada de copias SQLite y del diario.",
            "Registrar únicamente la huella pública SHA-256 truncada (nunca la clave en claro) en el inventario operativo.",
        ],
        "procedimiento_recuperacion_perdida_archivo": [
            "Detener cualquier operación del gestor sobre la instancia afectada.",
            "Recuperar el archivo de 32 bytes desde la copia cifrada fuera de línea hacia una carpeta privada con ACL NTFS exclusiva.",
            "Ejecutar el diagnóstico de seguridad y secretos para confirmar coincidencia exacta con base, diario e informes sin reescribir datos.",
        ],
        "procedimiento_sustitucion_por_compromiso": [
            "Congelar inmediatamente la instancia comprometida (no sobrescribir bases, diario ni firmas previas).",
            "Notificar incidente de seguridad conforme al protocolo institucional UMA/DPD antes de emitir nuevas claves.",
            "Inicializar una nueva instancia vacía independiente con nueva clave exclusiva y nueva política de credenciales OAuth; nunca re-firmar ni mutar el diario histórico de la instancia anterior.",
        ],
    }


# ---------------------------------------------------------------------------
# Base de comprobaciones institucionales (sin inventar ni conceder autorizaciones)
# ---------------------------------------------------------------------------


def evaluar_requisitos_institucionales(
    ruta_requisitos_json: str | Path | None = None,
) -> dict[str, Any]:
    """Evalúa el estado documental de requisitos institucionales sin inventar ni conceder autorizaciones.

    En P3-A, producción permanece SIEMPRE bloqueada independientemente de cualquier archivo local,
    los ensayos P3-B, P3-C y P3-D no acreditan aprobación ni aptitud para personas reales.
    """
    registrados: dict[str, dict[str, Any]] = {}
    aviso_archivo: str | None = None
    if ruta_requisitos_json is not None:
        ruta = Path(ruta_requisitos_json)
        if ruta.is_file():
            try:
                raw = json.loads(ruta.read_text(encoding="utf-8-sig"))
                if isinstance(raw, dict) and isinstance(raw.get("requisitos"), dict):
                    for k, v in raw["requisitos"].items():
                        if isinstance(k, str) and isinstance(v, dict):
                            registrados[k] = v
                else:
                    aviso_archivo = "Archivo de requisitos institucionales con estructura no válida; tratado como pendiente."
            except (OSError, json.JSONDecodeError):
                aviso_archivo = "No se pudo leer el archivo de requisitos institucionales; tratado como pendiente."
        else:
            aviso_archivo = "El archivo de requisitos institucionales indicado no existe; todos constan pendientes."

    items: list[dict[str, Any]] = []
    pendientes: list[str] = []
    for req in CATALOGO_REQUISITOS_INSTITUCIONALES:
        cod = req["codigo"]
        reg = registrados.get(cod, {})
        # Nunca conceder automáticamente autorizaciones en P3-A: solo distinguir
        # PENDIENTE vs EVIDENCIA_REGISTRADA_SIN_ACTIVAR (para trazabilidad documental).
        evidencia = reg.get("referencia_evidencia")
        estado_decl = str(reg.get("estado") or "PENDIENTE").strip().upper()
        if req["bloque_objetivo"] in ("P3-B", "P3-C", "P3-D") and cod.startswith("BLOQUE_P3_"):
            estado_efectivo = f"PENDIENTE_{req['bloque_objetivo'].replace('-', '_')}"
            bloquea = True
        elif estado_decl == "ACREDITADO" and isinstance(evidencia, str) and evidencia.strip():
            # Aun si se documenta evidencia externa, en P3-A no se habilita producción automáticamente.
            estado_efectivo = "EVIDENCIA_DOCUMENTADA_PENDIENTE_VALIDACION_P3D"
            bloquea = True
        else:
            estado_efectivo = "PENDIENTE"
            bloquea = True
        if bloquea:
            pendientes.append(cod)
        items.append(
            {
                "codigo": cod,
                "categoria": req["categoria"],
                "bloque_objetivo": req["bloque_objetivo"],
                "estado": estado_efectivo,
                "bloquea_produccion": bloquea,
                "descripcion": req["descripcion"],
            }
        )

    return {
        "autorizacion_institucional_concedida": False,
        "produccion_habilitada": False,
        "veredicto": ESTADO_BLOQUEADO,
        "pendientes_count": len(pendientes),
        "pendientes": pendientes,
        "requisitos": items,
        "aviso_archivo": aviso_archivo,
        "nota_gobernanza": (
            "P3-A prepara la verificación técnica y el catálogo de requisitos institucionales, "
            "pero NO inventa ni concede autorizaciones CEUMA/DPD/tutor/UMA ni habilita recogida real."
        ),
    }


# ---------------------------------------------------------------------------
# Diagnóstico integral de seguridad Windows + entorno + secretos + bloqueo producción
# ---------------------------------------------------------------------------


def diagnosticar_seguridad_windows(
    config: ConfigCustodia,
    *,
    otras_configs: Sequence[ConfigCustodia] = (),
    ruta_requisitos_institucionales: str | Path | None = None,
    sonda_acl: Callable[..., dict[str, Any]] | None = None,
    sonda_volumen: Callable[[str], dict[str, Any]] | None = None,
    sonda_cifrado: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Ejecuta el diagnóstico completo de solo lectura en Windows para una instancia ConfigCustodia.

    Verifica:
    - Propietario, permisos efectivos NTFS y acceso de usuarios no autorizados en todas las
      carpetas sensibles (base, diario, informes, clave, lotes, copias, exportaciones,
      temporales y OAuth) y archivos sensibles existentes.
    - Tipo de unidad, sistema de archivos NTFS y cifrado BitLocker de todos los volúmenes implicados.
    - Presencia, asociación criptográfica, exclusividad y protección de secretos (HMAC y OAuth).
    - Base de requisitos institucionales y listado explícito de motivos por los que producción sigue bloqueada.
    """
    acl_fn = sonda_acl or sonda_acl_sistema
    vol_fn = sonda_volumen or sonda_volumen_sistema
    cif_fn = sonda_cifrado or sonda_cifrado_volumen_sistema

    carpetas_evaluadas: list[dict[str, Any]] = []
    veredictos_carpetas: list[str] = []
    volumenes_vistos: dict[str, list[str]] = {}

    # 1. Comprobar todas las carpetas sensibles (incluidos temporales, copias y OAuth)
    carpetas_sensibles = list(config.carpetas_sensibles_diagnostico())
    if config.dir_temporales is None:
        # Señalar explícitamente si falta carpeta temporal dedicada protegida (p. ej. TEST legado)
        carpetas_evaluadas.append(
            {
                "nombre": "temporales",
                "ruta_sanitizada": None,
                "existe": False,
                "veredicto": ESTADO_NO_VERIFICABLE if config.entorno == ENTORNO_TEST else ESTADO_BLOQUEADO,
                "propietario_estado": "NO_CONFIGURADA",
                "permisos_usuario_actual": "NO_VERIFICABLE",
                "acceso_no_autorizado": False,
                "principales_no_autorizados": [],
                "herencia_bloqueada": None,
                "motivos": [
                    "No se ha configurado una carpeta dir_temporales dedicada y protegida "
                    "(obligatoria en PREPRODUCCION y PRODUCCION)."
                ],
            }
        )
        veredictos_carpetas.append(
            ESTADO_NO_VERIFICABLE if config.entorno == ENTORNO_TEST else ESTADO_BLOQUEADO
        )

    for nombre, carpeta in carpetas_sensibles:
        vol_root = _extraer_raiz_volumen(carpeta)
        volumenes_vistos.setdefault(vol_root, []).append(nombre)
        req_escritura = nombre not in ("clave", "google_credenciales")
        res_acl = acl_fn(carpeta, requiere_escritura=req_escritura)
        ver_carpeta = res_acl["veredicto"]
        # Si una carpeta crítica de PREPRODUCCION/PRODUCCION no existe aún, nunca es APTO.
        if not res_acl["existe"] and config.entorno == ENTORNO_PRODUCCION:
            ver_carpeta = ESTADO_NO_VERIFICABLE
        carpetas_evaluadas.append(
            {
                "nombre": nombre,
                "ruta_sanitizada": sanitizar_ruta_publica(carpeta),
                "volumen": vol_root,
                "existe": res_acl["existe"],
                "veredicto": ver_carpeta,
                "propietario_estado": res_acl["propietario_estado"],
                "permisos_usuario_actual": res_acl["permisos_usuario_actual"],
                "dacl_nula": res_acl.get("dacl_nula", False),
                "herencia_bloqueada": res_acl.get("herencia_bloqueada"),
                "acceso_no_autorizado": res_acl["acceso_no_autorizado"],
                "principales_no_autorizados": res_acl["principales_no_autorizados"],
                "motivos": res_acl["motivos"],
            }
        )
        veredictos_carpetas.append(ver_carpeta)

    # 2. Comprobar archivos sensibles existentes (bases SQLite, clave HMAC, credenciales y token)
    archivos_sensibles: list[tuple[str, Path | None, bool]] = [
        ("base", config.base, True),
        ("diario", config.diario, True),
        ("informes", config.informes, True),
        ("archivo_clave", config.archivo_clave, False),
        ("google_credenciales", config.google_ruta_credenciales, False),
        ("google_token", config.google_ruta_token, True),
    ]
    archivos_evaluados: list[dict[str, Any]] = []
    veredictos_archivos: list[str] = []
    for nombre_f, ruta_f, req_esc in archivos_sensibles:
        if ruta_f is None or not ruta_f.exists():
            continue
        res_f = acl_fn(ruta_f, requiere_escritura=req_esc)
        archivos_evaluados.append(
            {
                "nombre": nombre_f,
                "ruta_sanitizada": sanitizar_ruta_publica(ruta_f),
                "veredicto": res_f["veredicto"],
                "propietario_estado": res_f["propietario_estado"],
                "permisos_usuario_actual": res_f["permisos_usuario_actual"],
                "acceso_no_autorizado": res_f["acceso_no_autorizado"],
                "principales_no_autorizados": res_f["principales_no_autorizados"],
                "motivos": res_f["motivos"],
            }
        )
        veredictos_archivos.append(res_f["veredicto"])

    # Recorrer también derivados, sin publicar nombres, rutas ni texto de excepción.
    if os.name == "nt" and sonda_acl is None:
        from . import ntfs
        try:
            ntfs.comprobar_perfil(config)
        except ErrorCustodia:
            veredictos_archivos.append(ESTADO_BLOQUEADO)
            archivos_evaluados.append({
                "nombre": "derivados", "veredicto": ESTADO_BLOQUEADO,
                "propietario_estado": "REVISAR", "permisos_usuario_actual": "REVISAR",
                "ruta_sanitizada": None, "acceso_no_autorizado": None,
                "principales_no_autorizados": [], "motivos": ["RSK-01. Revisar cuenta y árbol privado."],
            })

    # 3. Comprobar volúmenes locales, NTFS y cifrado BitLocker (solo lectura)
    volumenes_evaluados: list[dict[str, Any]] = []
    veredictos_volumenes: list[str] = []
    for vol_root, etiquetas in sorted(volumenes_vistos.items()):
        info_vol = vol_fn(vol_root)
        info_cif = cif_fn(vol_root)
        ver_v = combinar_veredictos([info_vol["veredicto"], info_cif["veredicto"]])
        volumenes_evaluados.append(
            {
                "volumen": vol_root,
                "carpetas_alojadas": sorted(set(etiquetas)),
                "tipo_unidad": info_vol["tipo_unidad"],
                "sistema_archivos": info_vol["sistema_archivos"],
                "estado_cifrado": info_cif["estado_cifrado"],
                "fuente_cifrado": info_cif.get("fuente"),
                "veredicto": ver_v,
                "motivos": list(dict.fromkeys(info_vol.get("motivos", []) + info_cif.get("motivos", []))),
            }
        )
        veredictos_volumenes.append(ver_v)

    # 4. Validar secretos (HMAC + OAuth + exclusividad)
    secretos = validar_secretos_instancia(
        config,
        otras_configs=otras_configs,
        sonda_acl=acl_fn,
    )

    # 5. Evaluar requisitos institucionales (sin inventar aprobaciones)
    institucional = evaluar_requisitos_institucionales(ruta_requisitos_institucionales)

    # 6. Veredictos parciales y globales (fail-closed)
    veredicto_carpetas = combinar_veredictos(veredictos_carpetas + veredictos_archivos)
    veredicto_volumenes = combinar_veredictos(veredictos_volumenes)
    veredicto_seguridad_windows = combinar_veredictos([veredicto_carpetas, veredicto_volumenes])
    veredicto_tecnico_global = combinar_veredictos([veredicto_seguridad_windows, secretos["veredicto"]])

    # Construir motivos explícitos por los que PRODUCCION permanece bloqueada
    motivos_bloqueo_produccion: list[str] = []
    if veredicto_carpetas == ESTADO_BLOQUEADO:
        motivos_bloqueo_produccion.append(
            "Carpetas o archivos sensibles con propietario o permisos NTFS inseguros / acceso de terceros."
        )
    elif veredicto_carpetas == ESTADO_NO_VERIFICABLE:
        motivos_bloqueo_produccion.append(
            "Permisos NTFS o existencia de carpetas sensibles en estado NO_VERIFICABLE (desconocido nunca habilita producción)."
        )
    if veredicto_volumenes == ESTADO_BLOQUEADO:
        motivos_bloqueo_produccion.append(
            "Algún volumen no cumple unidad local fija NTFS o carece de cifrado BitLocker activo y protegido."
        )
    elif veredicto_volumenes == ESTADO_NO_VERIFICABLE:
        motivos_bloqueo_produccion.append(
            "El estado de cifrado de disco (BitLocker) o del volumen es NO_VERIFICABLE (nunca habilita producción)."
        )
    if secretos["veredicto"] != ESTADO_APTO:
        motivos_bloqueo_produccion.append(
            f"Validación de secretos (HMAC/OAuth) en estado {secretos['veredicto']}."
        )
    motivos_bloqueo_produccion.extend(
        [
            "P3-B, P3-C y P3-D son de ensayo. Falta autoridad de recuperación total y validación institucional.",
            "Faltan autorizaciones institucionales formales pendientes: "
            + ", ".join(institucional["pendientes"])
            + ".",
        ]
    )

    return {
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "solo_lectura_sin_cambios_sistema": True,
        "produccion_habilitada": False,
        "veredicto_seguridad_windows": veredicto_seguridad_windows,
        "veredicto_carpetas_ntfs": veredicto_carpetas,
        "veredicto_volumenes_y_cifrado": veredicto_volumenes,
        "veredicto_secretos": secretos["veredicto"],
        "veredicto_tecnico_global": veredicto_tecnico_global,
        "veredicto_produccion": ESTADO_BLOQUEADO,
        "resumen_conteos": {
            "carpetas_total": len(carpetas_evaluadas),
            "carpetas_apto": sum(1 for c in carpetas_evaluadas if c["veredicto"] == ESTADO_APTO),
            "carpetas_bloqueado": sum(1 for c in carpetas_evaluadas if c["veredicto"] == ESTADO_BLOQUEADO),
            "carpetas_no_verificable": sum(1 for c in carpetas_evaluadas if c["veredicto"] == ESTADO_NO_VERIFICABLE),
            "volumenes_total": len(volumenes_evaluados),
            "volumenes_apto": sum(1 for v in volumenes_evaluados if v["veredicto"] == ESTADO_APTO),
            "volumenes_bloqueado": sum(1 for v in volumenes_evaluados if v["veredicto"] == ESTADO_BLOQUEADO),
            "volumenes_no_verificable": sum(1 for v in volumenes_evaluados if v["veredicto"] == ESTADO_NO_VERIFICABLE),
        },
        "carpetas_sensibles": carpetas_evaluadas,
        "archivos_sensibles": archivos_evaluados,
        "volumenes": volumenes_evaluados,
        "secretos": secretos,
        "requisitos_institucionales": institucional,
        "motivos_bloqueo_produccion": motivos_bloqueo_produccion,
        "politica_claves": politica_recuperacion_y_sustitucion_claves(),
    }
