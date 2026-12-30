"""Copias completas cifradas, verificación y restauración integral de custodia (Bloque P3-B).

Decisión criptográfica (sin criptografía casera):
- Cifrado autenticado estándar AES-256-GCM (NIST SP 800-38D), clave de 256 bits, nonce aleatorio
  CSPRNG de 96 bits, etiqueta de autenticación GHASH de 128 bits y AAD vinculada a la cabecera.
- Ejecutado por biblioteca estándar mantenida: PyCA `cryptography` (`AESGCM`) si está instalada,
  o directamente OpenSSL 3.x (`EVP_aes_256_gcm` vía `libcrypto-3` incluida en Python 3.12).
- Para el sobre cifrado independiente de recuperación de la clave HMAC (`.tfgkey`), derivación
  de clave con Scrypt (RFC 7914, `hashlib.scrypt` sobre OpenSSL 3.x) + AES-256-GCM con AAD.

Garantías operativas:
- Instantánea coordinada consistente de base principal + diario + informes E2 bajo bloqueo
  SHARED simultáneo (`Custodia.instantanea_completa`), junto con configuración (sin secretos),
  manifiesto congelado y estado de sincronización.
- Excluye estrictamente tokens OAuth y la clave HMAC en claro del paquete de datos.
- Clave de cifrado de copias separada de la clave HMAC y del directorio de copias.
- Validación anti-path-traversal, anti-zip-bomb, integridad SQLite, cadenas HMAC y firmas
  individuales de informes antes de activar ninguna restauración.
- Bloqueo fail-closed si no se puede acreditar el estado más reciente del diario.
- Limpieza garantizada de archivos temporales en `finally:` y recuperación explícita ante fallos
  posteriores al commit de activación.
"""
from __future__ import annotations

from . import ntfs

import base64
from contextlib import closing
import ctypes
from ctypes import util as ctypes_util
from datetime import datetime, timezone
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import struct
import sys
import tempfile
import zipfile
from typing import Any, Callable, Mapping

from .config import (
    CONTRATO_VERSION,
    ENTORNO_PREPRODUCCION,
    ENTORNO_TEST,
    ConfigCustodia,
    crear_directorio_privado,
    escribir_archivo_privado,
    generar_clave_archivo,
    guardar_configuracion,
    huella_publica_clave_archivo,
    validar_destino_configuracion,
    validar_entorno_operativo,
    validar_ruta_externa_segura,
)
from .store import (
    Custodia,
    ErrorCustodia,
    _clave,
    _exigir,
    _firma_copia,
    _mac,
    _ruta,
)

MAGIC_COPIA_COMPLETA = b"TFGBKP2\x00"
FORMATO_VERSION_P3B = "2.0-P3B"
TIPO_COPIA_COMPLETA = "COPIA_COMPLETA_CIFRADA_P3B"
EXTENSION_COPIA_COMPLETA = ".tfgbkp"

MAGIC_SOBRE_CLAVE = b"TFGKEY1\x00"
FORMATO_SOBRE_CLAVE = "KEY-RECOVERY-1.0-P3B"
EXTENSION_SOBRE_CLAVE = ".tfgkey"

MAGIC_ESTADO_PROTECCION = b"TFGPROT1"
FORMATO_ESTADO_PROTECCION = "PROT-STATE-1.0-P3B1"
EXTENSION_ESTADO_PROTECCION = ".tfgprot"

FORMATO_TESTIGO_PROTECCION = "TESTIGO-PROT-1.0-P3B1"

REGISTRO_COPIAS_NOMBRE = "registro_copias_p3b.json"

_MIEMBROS_PERMITIDOS_PROTECCION = frozenset({
    "estado_proteccion.json",
    "diario.sqlite",
})

_EVP_CTRL_GCM_SET_IVLEN = 0x9
_EVP_CTRL_GCM_GET_TAG = 0x10
_EVP_CTRL_GCM_SET_TAG = 0x11

_MAX_HEADER_BYTES = 65_536
_MAX_UNCOMPRESSED_BUNDLE_BYTES = 512 * 1024 * 1024  # 512 MiB anti-zip-bomb
_SCRYPT_N = 32_768
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_MAXMEM = 64 * 1024 * 1024

_MIEMBROS_PERMITIDOS_BUNDLE = frozenset({
    "inventario.json",
    "componentes/base.sqlite",
    "componentes/diario.sqlite",
    "componentes/informes.sqlite",
    "componentes/configuracion.json",
    "componentes/manifiesto.json",
    "componentes/estado_sincronizacion.json",
})

_LIBCRYPTO_CACHE: ctypes.CDLL | None = None
_HAS_PYCA_CRYPTOGRAPHY: bool | None = None


# ---------------------------------------------------------------------------
# 1. Cifrado autenticado estándar AES-256-GCM (PyCA cryptography o OpenSSL 3.x)
# ---------------------------------------------------------------------------


def _usar_pyca() -> bool:
    global _HAS_PYCA_CRYPTOGRAPHY
    if _HAS_PYCA_CRYPTOGRAPHY is None:
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: F401

            _HAS_PYCA_CRYPTOGRAPHY = True
        except ImportError:
            _HAS_PYCA_CRYPTOGRAPHY = False
    return _HAS_PYCA_CRYPTOGRAPHY


def _cargar_libcrypto() -> ctypes.CDLL:
    global _LIBCRYPTO_CACHE
    if _LIBCRYPTO_CACHE is not None:
        return _LIBCRYPTO_CACHE

    candidatos: list[Path | str] = []
    if os.name == "nt":
        dll_dir = Path(sys.base_prefix) / "DLLs"
        if dll_dir.is_dir():
            candidatos.extend(sorted(dll_dir.glob("libcrypto-3*.dll")))
            candidatos.extend(sorted(dll_dir.glob("libcrypto-*.dll")))
        candidatos.extend(["libcrypto-3-x64.dll", "libcrypto-3.dll"])
    else:
        encontrada = ctypes_util.find_library("crypto")
        if encontrada:
            candidatos.append(encontrada)
        candidatos.extend(["libcrypto.so.3", "libcrypto.dylib", "libcrypto.so.1.1"])

    lib: ctypes.CDLL | None = None
    for cand in candidatos:
        try:
            lib = ctypes.CDLL(str(cand))
            break
        except OSError:
            continue
    if lib is None:
        raise ErrorCustodia("No se encontró OpenSSL libcrypto ni cryptography para AES-256-GCM")

    lib.EVP_CIPHER_CTX_new.argtypes = []
    lib.EVP_CIPHER_CTX_new.restype = ctypes.c_void_p
    lib.EVP_CIPHER_CTX_free.argtypes = [ctypes.c_void_p]
    lib.EVP_CIPHER_CTX_free.restype = None
    lib.EVP_aes_256_gcm.argtypes = []
    lib.EVP_aes_256_gcm.restype = ctypes.c_void_p
    lib.EVP_CIPHER_CTX_ctrl.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    lib.EVP_CIPHER_CTX_ctrl.restype = ctypes.c_int

    lib.EVP_EncryptInit_ex.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.c_char_p,
    ]
    lib.EVP_EncryptInit_ex.restype = ctypes.c_int
    lib.EVP_EncryptUpdate.argtypes = [
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_int),
        ctypes.c_char_p,
        ctypes.c_int,
    ]
    lib.EVP_EncryptUpdate.restype = ctypes.c_int
    lib.EVP_EncryptFinal_ex.argtypes = [
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_int),
    ]
    lib.EVP_EncryptFinal_ex.restype = ctypes.c_int

    lib.EVP_DecryptInit_ex.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.c_char_p,
    ]
    lib.EVP_DecryptInit_ex.restype = ctypes.c_int
    lib.EVP_DecryptUpdate.argtypes = [
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_int),
        ctypes.c_char_p,
        ctypes.c_int,
    ]
    lib.EVP_DecryptUpdate.restype = ctypes.c_int
    lib.EVP_DecryptFinal_ex.argtypes = [
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_int),
    ]
    lib.EVP_DecryptFinal_ex.restype = ctypes.c_int

    _LIBCRYPTO_CACHE = lib
    return lib


def backend_cifrado_activo() -> str:
    """Devuelve el nombre del backend estándar AES-256-GCM en uso."""
    if _usar_pyca():
        return "PyCA-cryptography-AES-256-GCM"
    _cargar_libcrypto()
    return "OpenSSL-EVP-AES-256-GCM"


def cifrar_aead_aes256gcm(
    clave: bytes,
    texto_plano: bytes,
    *,
    aad: bytes = b"",
    nonce: bytes | None = None,
) -> tuple[bytes, bytes, bytes]:
    """Cifra con AES-256-GCM (NIST SP 800-38D). Devuelve (nonce_12b, ciphertext, tag_16b)."""
    _exigir(isinstance(clave, bytes) and len(clave) == 32, "La clave AES-256-GCM debe medir 32 bytes")
    _exigir(isinstance(texto_plano, (bytes, bytearray)), "Datos a cifrar inválidos")
    _exigir(isinstance(aad, (bytes, bytearray)), "AAD inválida")
    iv = secrets.token_bytes(12) if nonce is None else bytes(nonce)
    _exigir(len(iv) == 12, "El nonce AES-256-GCM debe medir exactamente 12 bytes")

    pt = bytes(texto_plano)
    aad_b = bytes(aad)

    if _usar_pyca():
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM

        ct_y_tag = AESGCM(clave).encrypt(iv, pt, aad_b)
        return iv, ct_y_tag[:-16], ct_y_tag[-16:]

    lib = _cargar_libcrypto()
    ctx = lib.EVP_CIPHER_CTX_new()
    _exigir(bool(ctx), "No se pudo inicializar contexto OpenSSL AES-256-GCM")
    try:
        _exigir(lib.EVP_EncryptInit_ex(ctx, lib.EVP_aes_256_gcm(), None, None, None) == 1)
        _exigir(lib.EVP_CIPHER_CTX_ctrl(ctx, _EVP_CTRL_GCM_SET_IVLEN, len(iv), None) == 1)
        _exigir(lib.EVP_EncryptInit_ex(ctx, None, None, clave, iv) == 1)
        outlen = ctypes.c_int(0)
        if aad_b:
            _exigir(lib.EVP_EncryptUpdate(ctx, None, ctypes.byref(outlen), aad_b, len(aad_b)) == 1)
        ct_parts: list[bytes] = []
        if pt:
            out_buf = ctypes.create_string_buffer(len(pt) + 16)
            _exigir(lib.EVP_EncryptUpdate(ctx, out_buf, ctypes.byref(outlen), pt, len(pt)) == 1)
            ct_parts.append(out_buf.raw[: outlen.value])
        final_buf = ctypes.create_string_buffer(16)
        flen = ctypes.c_int(0)
        _exigir(lib.EVP_EncryptFinal_ex(ctx, final_buf, ctypes.byref(flen)) == 1)
        if flen.value:
            ct_parts.append(final_buf.raw[: flen.value])
        tag_buf = ctypes.create_string_buffer(16)
        _exigir(lib.EVP_CIPHER_CTX_ctrl(ctx, _EVP_CTRL_GCM_GET_TAG, 16, tag_buf) == 1)
        return iv, b"".join(ct_parts), tag_buf.raw
    finally:
        lib.EVP_CIPHER_CTX_free(ctx)


def descifrar_aead_aes256gcm(
    clave: bytes,
    nonce: bytes,
    ciphertext: bytes,
    tag: bytes,
    *,
    aad: bytes = b"",
) -> bytes:
    """Descifra y verifica etiqueta GHASH AES-256-GCM. Falla cerrado ante alteración o clave errónea."""
    _exigir(isinstance(clave, bytes) and len(clave) == 32, "La clave AES-256-GCM debe medir 32 bytes")
    _exigir(isinstance(nonce, bytes) and len(nonce) == 12, "Nonce AES-256-GCM inválido")
    _exigir(isinstance(tag, bytes) and len(tag) == 16, "Etiqueta de autenticación GCM inválida")
    _exigir(isinstance(ciphertext, (bytes, bytearray)), "Texto cifrado inválido")
    _exigir(isinstance(aad, (bytes, bytearray)), "AAD inválida")

    ct = bytes(ciphertext)
    aad_b = bytes(aad)

    if _usar_pyca():
        from cryptography.exceptions import InvalidTag
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM

        try:
            return AESGCM(clave).decrypt(nonce, ct + tag, aad_b)
        except InvalidTag:
            raise ErrorCustodia(
                "Autenticación AES-256-GCM fallida: clave incorrecta, cabecera modificada o paquete alterado"
            ) from None

    lib = _cargar_libcrypto()
    ctx = lib.EVP_CIPHER_CTX_new()
    _exigir(bool(ctx), "No se pudo inicializar contexto OpenSSL AES-256-GCM")
    try:
        _exigir(lib.EVP_DecryptInit_ex(ctx, lib.EVP_aes_256_gcm(), None, None, None) == 1)
        _exigir(lib.EVP_CIPHER_CTX_ctrl(ctx, _EVP_CTRL_GCM_SET_IVLEN, len(nonce), None) == 1)
        _exigir(lib.EVP_DecryptInit_ex(ctx, None, None, clave, nonce) == 1)
        outlen = ctypes.c_int(0)
        if aad_b:
            _exigir(lib.EVP_DecryptUpdate(ctx, None, ctypes.byref(outlen), aad_b, len(aad_b)) == 1)
        pt_parts: list[bytes] = []
        if ct:
            out_buf = ctypes.create_string_buffer(len(ct) + 16)
            _exigir(lib.EVP_DecryptUpdate(ctx, out_buf, ctypes.byref(outlen), ct, len(ct)) == 1)
            pt_parts.append(out_buf.raw[: outlen.value])
        tag_c = ctypes.create_string_buffer(tag, 16)
        _exigir(lib.EVP_CIPHER_CTX_ctrl(ctx, _EVP_CTRL_GCM_SET_TAG, 16, tag_c) == 1)
        final_buf = ctypes.create_string_buffer(16)
        flen = ctypes.c_int(0)
        ok = lib.EVP_DecryptFinal_ex(ctx, final_buf, ctypes.byref(flen))
        if ok != 1:
            raise ErrorCustodia(
                "Autenticación AES-256-GCM fallida: clave incorrecta, cabecera modificada o paquete alterado"
            )
        if flen.value:
            pt_parts.append(final_buf.raw[: flen.value])
        return b"".join(pt_parts)
    finally:
        lib.EVP_CIPHER_CTX_free(ctx)


# ---------------------------------------------------------------------------
# 2. Claves separadas de copia y sobre autorizado de recuperación de clave HMAC
# ---------------------------------------------------------------------------


def _huella_clave_copia(clave: bytes) -> str:
    return hashlib.sha256(b"TFG-BKP-KEY-FP-V1\0" + clave).hexdigest()[:16]


def _huella_clave_hmac_bytes(clave: bytes) -> str:
    return hashlib.sha256(b"TFG-KEY-FP-V1\0" + clave).hexdigest()[:16]


def _sha256_bytes(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _sha256_archivo(ruta: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    tam = 0
    with ruta.open("rb") as fh:
        for bloque in iter(lambda: fh.read(65536), b""):
            tam += len(bloque)
            h.update(bloque)
    return tam, h.hexdigest()


def _json_canonico(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def generar_clave_copia(ruta: str | Path, *, config: ConfigCustodia | None = None) -> dict[str, Any]:
    """Genera una clave de cifrado de copias de 32 bytes separada del paquete y de la clave HMAC."""
    destino = validar_ruta_externa_segura(ruta, es_directorio=False)
    if config is not None:
        for nombre, carpeta in config.carpetas_sensibles_diagnostico():
            _exigir(
                not destino.is_relative_to(carpeta),
                f"La clave de cifrado de copias no puede ubicarse junto a '{nombre}'",
            )
    generar_clave_archivo(destino)
    datos = destino.read_bytes()
    return {
        "ruta_clave_copia": str(destino),
        "longitud_bytes": len(datos),
        "huella_clave_copia_sha256": _huella_clave_copia(datos),
        "backend_cifrado": backend_cifrado_activo(),
        "aviso": (
            "Clave de cifrado de copias generada fuera del repositorio y separada de dir_copias "
            "y de la clave HMAC. Consérvela en custodia independiente del soporte de copias."
        ),
    }


def validar_clave_copia_externa(
    ruta_clave_copia: str | Path,
    *,
    config: ConfigCustodia | None = None,
    ruta_paquete: Path | None = None,
    clave_hmac_bytes: bytes | None = None,
) -> tuple[Path, bytes, str]:
    """Valida que la clave de cifrado de copias exista, mida 32 bytes y esté separada de datos y clave HMAC."""
    ruta = _ruta(ruta_clave_copia, existente=True)
    if ruta_paquete is not None:
        paq_parent = ruta_paquete.resolve().parent
        _exigir(
            ruta.parent != paq_parent and not ruta.is_relative_to(paq_parent),
            "La clave de cifrado de copias debe almacenarse separada del directorio de paquetes cifrados",
        )
    if config is not None:
        _exigir(
            ruta not in config.archivos_protegidos(),
            "La clave de cifrado de copias no puede coincidir con la clave HMAC ni con archivos de custodia",
        )
        for nombre, carpeta in config.carpetas_sensibles_diagnostico():
            _exigir(
                not ruta.is_relative_to(carpeta),
                f"La clave de cifrado de copias debe residir separada de la carpeta '{nombre}'",
            )
    with ruta.open("rb") as fh:
        datos = fh.read(33)
    _exigir(len(datos) == 32, "La clave de cifrado de copias debe medir exactamente 32 bytes")
    _exigir(len(set(datos)) >= 8, "La clave de cifrado de copias presenta entropía insuficiente")
    if clave_hmac_bytes is not None:
        _exigir(
            not hmac.compare_digest(datos, clave_hmac_bytes),
            "La clave de cifrado de copias debe ser distinta de la clave HMAC de la instancia",
        )
    return ruta, datos, _huella_clave_copia(datos)


def validar_destino_copia_completa_nuevo(
    config: ConfigCustodia,
    ruta_copia: str | Path,
) -> Path:
    """Restringe las copias completas cifradas a archivos .tfgbkp nuevos dentro de config.dir_copias."""
    dir_copias = validar_ruta_externa_segura(config.dir_copias, es_directorio=True)
    destino = validar_ruta_externa_segura(ruta_copia, es_directorio=False)
    _exigir(
        destino.suffix.casefold() == EXTENSION_COPIA_COMPLETA,
        f"El paquete de copia completa debe tener extensión {EXTENSION_COPIA_COMPLETA}",
    )
    _exigir(
        destino != dir_copias and destino.is_relative_to(dir_copias),
        "Las copias completas cifradas solo pueden guardarse dentro del directorio autorizado dir_copias",
    )
    _exigir(
        destino not in config.archivos_protegidos(),
        "El destino de copia completa coincide con un archivo protegido",
    )
    otros = [
        (n, c) for n, c in config.directorios_protegidos() if n != "copias"
    ] + config.directorios_oauth()
    for nombre, carpeta in otros:
        _exigir(
            not destino.is_relative_to(carpeta),
            f"El destino de copia completa no puede invadir '{nombre}'",
        )
    _exigir(not destino.exists(), "El paquete de copia completa ya existe; no se sobrescribirá")
    return destino


def envolver_clave_hmac_para_custodia(
    config: ConfigCustodia,
    ruta_sobre_salida: str | Path,
    frase_custodia: str,
    *,
    confirmada: bool = False,
) -> dict[str, Any]:
    """Crea un sobre cifrado independiente (.tfgkey, Scrypt + AES-256-GCM) para custodia offline de la clave HMAC."""
    _exigir(confirmada, "La creación del sobre de custodia de clave HMAC requiere confirmación explícita")
    validar_entorno_operativo(config.entorno)
    _exigir(config.archivo_clave is not None, "Se requiere un archivo_clave dedicado para generar el sobre de custodia")
    assert config.archivo_clave is not None
    _exigir(
        isinstance(frase_custodia, str) and len(frase_custodia.strip()) >= 16,
        "La frase de recuperación de custodia debe tener al menos 16 caracteres",
    )

    sobre = validar_ruta_externa_segura(ruta_sobre_salida, es_directorio=False)
    _exigir(
        sobre.suffix.casefold() == EXTENSION_SOBRE_CLAVE,
        f"El sobre cifrado de clave HMAC debe tener extensión {EXTENSION_SOBRE_CLAVE}",
    )
    _exigir(not sobre.exists(), "El sobre de custodia de clave ya existe; no se sobrescribirá")
    for nombre, carpeta in config.carpetas_sensibles_diagnostico():
        _exigir(
            not sobre.is_relative_to(carpeta),
            f"El sobre de custodia de clave HMAC debe almacenarse fuera de '{nombre}' (separado de copias y datos)",
        )

    clave_hmac = _clave(config.archivo_clave, (config.base, config.diario))
    huella_hmac = _huella_clave_hmac_bytes(clave_hmac)
    salt = secrets.token_bytes(32)
    wrap_key = hashlib.scrypt(
        frase_custodia.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        maxmem=_SCRYPT_MAXMEM,
        dklen=32,
    )
    nonce = secrets.token_bytes(12)
    header = {
        "formato_version": FORMATO_SOBRE_CLAVE,
        "algoritmo": "SCRYPT-AES-256-GCM",
        "backend_cifrado": backend_cifrado_activo(),
        "scrypt_n": _SCRYPT_N,
        "scrypt_r": _SCRYPT_R,
        "scrypt_p": _SCRYPT_P,
        "salt_b64": base64.b64encode(salt).decode("ascii"),
        "nonce_b64": base64.b64encode(nonce).decode("ascii"),
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "version_contrato": config.version_contrato,
        "huella_clave_hmac_sha256": huella_hmac,
        "fecha_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }
    header_bytes = _json_canonico(header).encode("utf-8")
    prefijo = MAGIC_SOBRE_CLAVE + struct.pack(">I", len(header_bytes)) + header_bytes
    _, ct, tag = cifrar_aead_aes256gcm(wrap_key, clave_hmac, aad=prefijo, nonce=nonce)
    guardado = escribir_archivo_privado(sobre, prefijo + ct + tag, sobrescribir=False)
    return {
        "sobre_creado": True,
        "ruta_sobre": str(guardado),
        "formato_version": FORMATO_SOBRE_CLAVE,
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "huella_clave_hmac_sha256": huella_hmac,
        "aviso": (
            "Sobre cifrado de recuperación de clave HMAC generado de forma independiente a las copias. "
            "Almacénelo en un soporte de custodia física/cifrada separado del paquete .tfgbkp y de la frase."
        ),
    }


def recuperar_clave_hmac_desde_sobre(
    ruta_sobre: str | Path,
    ruta_clave_salida: str | Path,
    frase_custodia: str,
    *,
    huella_esperada: str | None = None,
    entorno_esperado: str | None = None,
    confirmada: bool = False,
) -> dict[str, Any]:
    """Recupera la clave HMAC original desde un sobre cifrado .tfgkey hacia un archivo nuevo privado."""
    _exigir(confirmada, "La recuperación de la clave HMAC requiere confirmación explícita")
    _exigir(isinstance(frase_custodia, str) and bool(frase_custodia.strip()), "Falta la frase de recuperación")

    sobre = _ruta(ruta_sobre, existente=True)
    destino = validar_ruta_externa_segura(ruta_clave_salida, es_directorio=False)
    _exigir(not destino.exists(), "El archivo de clave de destino ya existe; no se sobrescribirá")
    _exigir(destino.parent != sobre.parent, "Recupere la clave HMAC en una carpeta separada del sobre")

    raw = sobre.read_bytes()
    _exigir(len(raw) > len(MAGIC_SOBRE_CLAVE) + 4 + 16, "Sobre de clave HMAC truncado o inválido")
    _exigir(raw[: len(MAGIC_SOBRE_CLAVE)] == MAGIC_SOBRE_CLAVE, "Formato de sobre de clave HMAC no reconocido")
    hdr_len = struct.unpack(">I", raw[len(MAGIC_SOBRE_CLAVE) : len(MAGIC_SOBRE_CLAVE) + 4])[0]
    _exigir(0 < hdr_len <= _MAX_HEADER_BYTES, "Cabecera de sobre de clave fuera de límites")
    hdr_end = len(MAGIC_SOBRE_CLAVE) + 4 + hdr_len
    _exigir(len(raw) > hdr_end + 16, "Sobre de clave HMAC incompleto")

    prefijo = raw[:hdr_end]
    ct = raw[hdr_end:-16]
    tag = raw[-16:]
    try:
        header = json.loads(raw[len(MAGIC_SOBRE_CLAVE) + 4 : hdr_end].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("Cabecera JSON de sobre de clave corrupta") from None

    _exigir(
        isinstance(header, dict) and header.get("formato_version") == FORMATO_SOBRE_CLAVE,
        "Versión de sobre de clave HMAC no compatible",
    )
    if entorno_esperado is not None:
        _exigir(
            header.get("entorno") == entorno_esperado,
            "El sobre de clave HMAC pertenece a un entorno distinto al esperado",
        )
    try:
        salt = base64.b64decode(header["salt_b64"], validate=True)
        nonce = base64.b64decode(header["nonce_b64"], validate=True)
        n_param = int(header["scrypt_n"])
        r_param = int(header["scrypt_r"])
        p_param = int(header["scrypt_p"])
    except (KeyError, ValueError, TypeError):
        raise ErrorCustodia("Parámetros criptográficos del sobre de clave inválidos") from None

    _exigir(len(salt) == 32 and len(nonce) == 12 and n_param >= 16384 and r_param >= 8 and p_param >= 1)
    wrap_key = hashlib.scrypt(
        frase_custodia.encode("utf-8"),
        salt=salt,
        n=n_param,
        r=r_param,
        p=p_param,
        maxmem=max(_SCRYPT_MAXMEM, 128 * n_param * r_param * 2),
        dklen=32,
    )
    clave_rec = descifrar_aead_aes256gcm(wrap_key, nonce, ct, tag, aad=prefijo)
    _exigir(len(clave_rec) == 32, "La clave HMAC recuperada no mide 32 bytes")
    huella_rec = _huella_clave_hmac_bytes(clave_rec)
    _exigir(
        hmac.compare_digest(huella_rec, str(header.get("huella_clave_hmac_sha256") or "")),
        "La huella de la clave recuperada no coincide con el sobre",
    )
    if huella_esperada is not None:
        _exigir(
            hmac.compare_digest(huella_rec, huella_esperada.strip()),
            "La clave HMAC recuperada no coincide con la huella esperada por la instancia",
        )

    guardado = escribir_archivo_privado(destino, clave_rec, sobrescribir=False)
    return {
        "recuperada": True,
        "ruta_clave_hmac": str(guardado),
        "entorno": header.get("entorno"),
        "instancia_id": header.get("instancia_id"),
        "huella_clave_hmac_sha256": huella_rec,
    }


# ---------------------------------------------------------------------------
# 3. Registro operativo sanitizado de copias y errores de recuperación pendientes
# ---------------------------------------------------------------------------


def _ruta_registro_copias(config: ConfigCustodia) -> Path:
    return config.dir_copias / REGISTRO_COPIAS_NOMBRE


def _leer_registro_copias(config: ConfigCustodia) -> dict[str, Any]:
    ruta = _ruta_registro_copias(config)
    vacio: dict[str, Any] = {
        "schema_version": "1.0-P3B",
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "ultima_copia_creada": None,
        "ultima_copia_verificada": None,
        "historial_copias": [],
        "errores_recuperacion_pendientes": [],
    }
    if not ruta.is_file() or ruta.is_symlink() or ruta.is_junction():
        return vacio
    try:
        ntfs.exigir(ruta, escritura=False)
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return vacio
    if not isinstance(datos, dict):
        return vacio
    for k, v in vacio.items():
        datos.setdefault(k, v)
    return datos


def _guardar_registro_copias(config: ConfigCustodia, datos: Mapping[str, Any]) -> None:
    if not config.dir_copias.is_dir():
        return
    ruta = _ruta_registro_copias(config)
    contenido = json.dumps(dict(datos), ensure_ascii=False, indent=2) + "\n"
    escribir_archivo_privado(ruta, contenido, sobrescribir=True)


def registrar_error_recuperacion_pendiente(
    config: ConfigCustodia,
    *,
    base_activa: str,
    diario_activo: str,
    ruta_config_pendiente: str,
    motivo: str,
    comando_recuperacion: str,
) -> None:
    """Registra un fallo posterior a la activación para mostrarlo en el panel operativo de copias."""
    try:
        reg = _leer_registro_copias(config)
        entrada = {
            "id_error": secrets.token_hex(6),
            "fecha_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "estado": "PENDIENTE",
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "base_activa": base_activa,
            "diario_activo": diario_activo,
            "ruta_config_pendiente": ruta_config_pendiente,
            "motivo": motivo,
            "comando_recuperacion": comando_recuperacion,
        }
        pend = list(reg.get("errores_recuperacion_pendientes", []))
        pend.append(entrada)
        reg["errores_recuperacion_pendientes"] = pend[-20:]
        _guardar_registro_copias(config, reg)
    except (ErrorCustodia, OSError):
        pass


def marcar_errores_recuperacion_resueltos(
    config: ConfigCustodia,
    base_activa: str,
    *,
    ruta_config_guardada: str | None = None,
) -> int:
    """Marca como resueltos los errores de recuperación pendientes asociados a `base_activa`."""
    resueltos = 0
    try:
        reg = _leer_registro_copias(config)
        pend = reg.get("errores_recuperacion_pendientes", [])
        for item in pend:
            if item.get("estado") == "PENDIENTE" and item.get("base_activa") == base_activa:
                item["estado"] = "RESUELTO"
                item["resuelto_utc"] = (
                    datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
                )
                if ruta_config_guardada is not None:
                    item["ruta_config_resuelta"] = ruta_config_guardada
                resueltos += 1
        if resueltos:
            _guardar_registro_copias(config, reg)
    except (ErrorCustodia, OSError):
        pass
    return resueltos


# ---------------------------------------------------------------------------
# 4. Directorio temporal privado con limpieza garantizada
# ---------------------------------------------------------------------------


def _crear_dir_staging_temporal(config: ConfigCustodia | None, *, raiz_respaldo: Path | None = None) -> Path:
    if config is not None and config.dir_temporales is not None:
        base_tmp = validar_ruta_externa_segura(config.dir_temporales, es_directorio=True)
        crear_directorio_privado(base_tmp)
    elif config is not None:
        base_tmp = validar_ruta_externa_segura(config.dir_copias, es_directorio=True)
        crear_directorio_privado(base_tmp)
    elif raiz_respaldo is not None:
        base_tmp = validar_ruta_externa_segura(raiz_respaldo, es_directorio=True)
        crear_directorio_privado(base_tmp)
    else:
        raise ErrorCustodia("No hay un directorio temporal privado autorizado para la operación de copia")
    if os.name == "nt":
        ruta_tmp = base_tmp / (".p3b_tmp_" + secrets.token_hex(12))
        ntfs.crear_carpeta(ruta_tmp)
        return ruta_tmp
    ruta_tmp = Path(tempfile.mkdtemp(prefix=".p3b_tmp_", dir=str(base_tmp)))
    if os.name == "posix":
        os.chmod(ruta_tmp, 0o700)
    return ruta_tmp


def _limpiar_dir_staging(ruta_tmp: Path | None) -> None:
    if ruta_tmp is None:
        return
    try:
        shutil.rmtree(ruta_tmp, ignore_errors=False)
    except OSError:
        shutil.rmtree(ruta_tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# 5. Empaquetado seguro ZIP interno y lectura anti-traversal
# ---------------------------------------------------------------------------


def _empaquetar_zip_canonico(
    miembros: list[tuple[str, bytes]],
    *,
    miembros_permitidos: frozenset[str] = _MIEMBROS_PERMITIDOS_BUNDLE,
) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for nombre, contenido in miembros:
            _exigir(nombre in miembros_permitidos, f"Miembro no permitido en paquete: {nombre}")
            info = zipfile.ZipInfo(filename=nombre, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            zf.writestr(info, contenido)
    return buf.getvalue()


def _extraer_zip_seguro(
    zip_bytes: bytes,
    dir_staging: Path,
    *,
    miembros_permitidos: frozenset[str] = _MIEMBROS_PERMITIDOS_BUNDLE,
) -> dict[str, Path]:
    """Valida todos los miembros contra traversal/enlaces/zip-bomb antes de extraer a staging privado."""
    extraidos: dict[str, Path] = {}
    dir_staging_res = dir_staging.resolve()
    try:
        zf_ctx = zipfile.ZipFile(io.BytesIO(zip_bytes), mode="r")
    except zipfile.BadZipFile:
        raise ErrorCustodia("El contenido descifrado del paquete no es un contenedor válido") from None

    with zf_ctx as zf:
        infos = zf.infolist()
        _exigir(bool(infos), "El paquete de copia completa está vacío")
        total_descomprimido = 0
        vistos: set[str] = set()
        for info in infos:
            nombre = info.filename
            _exigir(nombre not in vistos, f"Entrada duplicada detectada en el paquete: {nombre}")
            vistos.add(nombre)
            _exigir(
                "\\" not in nombre
                and not nombre.startswith("/")
                and ".." not in Path(nombre).parts
                and ":" not in nombre,
                "Ruta insegura o salto de directorio detectado dentro del paquete",
            )
            # Rechazar enlaces simbólicos UNIX en ZIP (S_IFLNK = 0o120000)
            modo_unix = (info.external_attr >> 16) & 0o170000
            _exigir(modo_unix != 0o120000, "Enlace simbólico prohibido dentro del paquete")
            _exigir(not info.is_dir(), "Entradas de directorio no permitidas en el paquete")
            _exigir(
                nombre in miembros_permitidos,
                f"Archivo inesperado o no autorizado dentro del paquete: {nombre}",
            )
            total_descomprimido += int(info.file_size)
            _exigir(
                total_descomprimido <= _MAX_UNCOMPRESSED_BUNDLE_BYTES,
                "Tamaño descomprimido del paquete fuera de los límites seguros",
            )

        for info in infos:
            destino = (dir_staging_res / info.filename).resolve()
            _exigir(
                destino.is_relative_to(dir_staging_res) and destino != dir_staging_res,
                "Intento de extracción fuera del directorio aislado bloqueado",
            )
            crear_directorio_privado(destino.parent)
            datos = zf.read(info)
            _exigir(len(datos) == info.file_size, "Tamaño real inconsistente al extraer componente")
            escribir_archivo_privado(destino, datos, sobrescribir=False)
            extraidos[info.filename] = destino

    return extraidos


def leer_cabecera_copia_completa(ruta_paquete: str | Path) -> dict[str, Any]:
    """Lee y valida la cabecera pública de un paquete .tfgbkp sin descifrar ni abrir SQLite."""
    ruta = _ruta(ruta_paquete, existente=True)
    with ruta.open("rb") as fh:
        magic = fh.read(len(MAGIC_COPIA_COMPLETA))
        _exigir(magic == MAGIC_COPIA_COMPLETA, "El archivo no corresponde a una copia completa cifrada P3-B")
        len_raw = fh.read(4)
        _exigir(len(len_raw) == 4, "Paquete de copia completa truncado")
        hdr_len = struct.unpack(">I", len_raw)[0]
        _exigir(0 < hdr_len <= _MAX_HEADER_BYTES, "Cabecera de copia completa fuera de límites")
        hdr_bytes = fh.read(hdr_len)
        _exigir(len(hdr_bytes) == hdr_len, "Cabecera de copia completa incompleta")
    try:
        header = json.loads(hdr_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("Cabecera JSON de copia completa dañada") from None
    _exigir(isinstance(header, dict), "Cabecera de copia completa mal formada")
    _exigir(
        header.get("formato_version") == FORMATO_VERSION_P3B,
        f"Versión de copia completa no compatible (se exige {FORMATO_VERSION_P3B})",
    )
    _exigir(header.get("algoritmo") == "AES-256-GCM", "Algoritmo de cifrado no reconocido")
    return header


def _descifrar_paquete_bytes(ruta_paquete: Path, clave_copia: bytes) -> tuple[dict[str, Any], bytes]:
    raw = ruta_paquete.read_bytes()
    min_len = len(MAGIC_COPIA_COMPLETA) + 4 + 16
    _exigir(len(raw) > min_len, "Paquete de copia completa truncado o vacío")
    _exigir(raw[: len(MAGIC_COPIA_COMPLETA)] == MAGIC_COPIA_COMPLETA, "Formato de paquete no reconocido")
    hdr_len = struct.unpack(">I", raw[len(MAGIC_COPIA_COMPLETA) : len(MAGIC_COPIA_COMPLETA) + 4])[0]
    _exigir(0 < hdr_len <= _MAX_HEADER_BYTES, "Cabecera fuera de límites")
    hdr_end = len(MAGIC_COPIA_COMPLETA) + 4 + hdr_len
    _exigir(len(raw) > hdr_end + 16, "Paquete de copia completa truncado")

    prefijo = raw[:hdr_end]
    ct = raw[hdr_end:-16]
    tag = raw[-16:]
    try:
        header = json.loads(raw[len(MAGIC_COPIA_COMPLETA) + 4 : hdr_end].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("Cabecera JSON del paquete corrupta") from None
    _exigir(
        isinstance(header, dict)
        and header.get("formato_version") == FORMATO_VERSION_P3B
        and header.get("algoritmo") == "AES-256-GCM",
        "Versión o algoritmo del paquete de copia completa no compatible",
    )
    try:
        nonce = base64.b64decode(header["nonce_b64"], validate=True)
    except (KeyError, ValueError, TypeError):
        raise ErrorCustodia("Nonce ausente o mal formado en la cabecera del paquete") from None

    plaintext = descifrar_aead_aes256gcm(clave_copia, nonce, ct, tag, aad=prefijo)
    return header, plaintext


# ---------------------------------------------------------------------------
# 6. Creación de copia completa cifrada coordinada
# ---------------------------------------------------------------------------


def crear_copia_completa(
    sesion: Custodia,
    config: ConfigCustodia,
    ruta_clave_copia: str | Path,
    *,
    destino: str | Path | None = None,
    nombre: str | None = None,
    hook_post_instantanea: Callable[[Path], None] | None = None,
) -> dict[str, Any]:
    """Crea una copia completa cifrada (AES-256-GCM) coordinada de toda la instancia de custodia.

    Respalda en un único punto consistente:
    - base principal (E1),
    - diario de protección,
    - base de informes (E2, si está inicializada),
    - configuración completa sin secretos (incluyendo campos Google Forms),
    - manifiesto congelado (si está configurado y presente),
    - estado de sincronización Google/E2.

    Excluye estrictamente tokens OAuth y clave HMAC en claro.
    """
    validar_entorno_operativo(config.entorno)
    _exigir(isinstance(sesion, Custodia) and isinstance(getattr(sesion, "_key", None), bytes))

    crear_directorio_privado(config.dir_copias)
    if destino is not None:
        ruta_paquete = validar_destino_copia_completa_nuevo(config, destino)
    else:
        etiqueta = nombre.strip() if nombre else (
            "copia_completa_"
            + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            + "_"
            + secrets.token_hex(3)
            + EXTENSION_COPIA_COMPLETA
        )
        if not etiqueta.endswith(EXTENSION_COPIA_COMPLETA):
            etiqueta += EXTENSION_COPIA_COMPLETA
        _exigir(
            bool(re.fullmatch(r"[A-Za-z0-9._-]{1,88}", etiqueta)),
            "Nombre de copia completa no válido (sin códigos, rutas ni caracteres especiales)",
        )
        ruta_paquete = validar_destino_copia_completa_nuevo(config, config.dir_copias / etiqueta)

    _, clave_copia, huella_clave_copia = validar_clave_copia_externa(
        ruta_clave_copia,
        config=config,
        ruta_paquete=ruta_paquete,
        clave_hmac_bytes=sesion._key,
    )
    huella_hmac = _huella_clave_hmac_bytes(sesion._key)

    dir_staging: Path | None = None
    try:
        dir_staging = _crear_dir_staging_temporal(config)
        tmp_base = dir_staging / "base.sqlite"
        tmp_diario = dir_staging / "diario.sqlite"
        tmp_inf = dir_staging / "informes.sqlite"

        snap = sesion.instantanea_completa(
            tmp_base,
            tmp_diario,
            archivo_informes=config.informes,
            destino_informes=tmp_inf,
        )
        if hook_post_instantanea is not None:
            hook_post_instantanea(dir_staging)

        base_bytes = tmp_base.read_bytes()
        diario_bytes = tmp_diario.read_bytes()
        inf_bytes = tmp_inf.read_bytes() if snap["incluye_e2"] and tmp_inf.is_file() else None
        if snap["incluye_e2"]:
            _exigir(inf_bytes is not None, "Falta la instantánea de informes E2")

        # Configuración completa sin secretos (conserva toda la configuración Google Forms)
        config_dict = config.to_dict()
        config_bytes = (json.dumps(config_dict, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")

        # Manifiesto congelado (si está configurado y presente en disco)
        manifiesto_bytes: bytes | None = None
        if config.google_ruta_manifiesto is not None and config.google_ruta_manifiesto.is_file():
            raw_man = config.google_ruta_manifiesto.read_bytes()
            man_obj = json.loads(raw_man.decode("utf-8-sig"))
            _exigir(
                isinstance(man_obj, dict) and str(man_obj.get("entorno", "")).upper() == config.entorno,
                "El manifiesto congelado configurado no coincide con el entorno de la instancia",
            )
            manifiesto_bytes = raw_man

        # Estado de sincronización capturado dentro de la misma instantánea bloqueada
        estado_sync = {
            "capturado_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "google_form_id": config.google_form_id,
            "incluye_e2": snap["incluye_e2"],
            "informes_aceptados": snap["informes_aceptados"],
            "forms_control": snap["forms_control"],
            "sync_historial_count": len(snap["sync_historial"]),
            "ultima_sincronizacion": snap["sync_historial"][-1] if snap["sync_historial"] else None,
            "sync_historial": snap["sync_historial"],
            "nota_oauth": (
                "Los tokens OAuth se excluyen deliberadamente de las copias ordinarias. "
                "Tras una recuperación en un nuevo equipo, vuelva a ejecutar 'gestor google autorizar'."
            ),
        }
        sync_bytes = (json.dumps(estado_sync, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")

        fecha_utc = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        componentes_meta: dict[str, dict[str, Any]] = {
            "base": {
                "archivo": "componentes/base.sqlite",
                "presente": True,
                "tamano_bytes": len(base_bytes),
                "sha256": _sha256_bytes(base_bytes),
            },
            "diario": {
                "archivo": "componentes/diario.sqlite",
                "presente": True,
                "tamano_bytes": len(diario_bytes),
                "sha256": _sha256_bytes(diario_bytes),
            },
            "informes": {
                "archivo": "componentes/informes.sqlite",
                "presente": inf_bytes is not None,
                "tamano_bytes": len(inf_bytes) if inf_bytes is not None else 0,
                "sha256": _sha256_bytes(inf_bytes) if inf_bytes is not None else None,
            },
            "configuracion": {
                "archivo": "componentes/configuracion.json",
                "presente": True,
                "tamano_bytes": len(config_bytes),
                "sha256": _sha256_bytes(config_bytes),
            },
            "manifiesto": {
                "archivo": "componentes/manifiesto.json",
                "presente": manifiesto_bytes is not None,
                "tamano_bytes": len(manifiesto_bytes) if manifiesto_bytes is not None else 0,
                "sha256": _sha256_bytes(manifiesto_bytes) if manifiesto_bytes is not None else None,
            },
            "estado_sincronizacion": {
                "archivo": "componentes/estado_sincronizacion.json",
                "presente": True,
                "tamano_bytes": len(sync_bytes),
                "sha256": _sha256_bytes(sync_bytes),
            },
        }

        inventario_sin_firma: dict[str, Any] = {
            "formato_version": FORMATO_VERSION_P3B,
            "tipo_copia": TIPO_COPIA_COMPLETA,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "version_contrato": config.version_contrato,
            "uuid": snap["uuid"],
            "generacion": snap["generacion"],
            "revision": snap["revision"],
            "secuencia_diario": snap["secuencia_diario"],
            "ultimo_hecho_hex": snap["ultimo_hecho_hex"],
            "incluye_e2": snap["incluye_e2"],
            "informes_aceptados": snap["informes_aceptados"],
            "incluye_manifiesto": manifiesto_bytes is not None,
            "excluye_clave_hmac": True,
            "excluye_tokens_oauth": True,
            "huella_clave_hmac_sha256": huella_hmac,
            "huella_clave_backup_sha256": huella_clave_copia,
            "componentes": componentes_meta,
        }
        firma_inv = _mac(sesion._key, "copia-completa-p3b", _json_canonico(inventario_sin_firma)).hex()
        inventario = {**inventario_sin_firma, "firma_inventario_hmac_hex": firma_inv}
        inv_bytes = (json.dumps(inventario, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")

        miembros: list[tuple[str, bytes]] = [
            ("inventario.json", inv_bytes),
            ("componentes/base.sqlite", base_bytes),
            ("componentes/diario.sqlite", diario_bytes),
            ("componentes/configuracion.json", config_bytes),
            ("componentes/estado_sincronizacion.json", sync_bytes),
        ]
        if inf_bytes is not None:
            miembros.append(("componentes/informes.sqlite", inf_bytes))
        if manifiesto_bytes is not None:
            miembros.append(("componentes/manifiesto.json", manifiesto_bytes))

        bundle_zip_bytes = _empaquetar_zip_canonico(miembros)

        nonce = secrets.token_bytes(12)
        header = {
            "formato_version": FORMATO_VERSION_P3B,
            "tipo_copia": TIPO_COPIA_COMPLETA,
            "algoritmo": "AES-256-GCM",
            "backend_cifrado": backend_cifrado_activo(),
            "nonce_b64": base64.b64encode(nonce).decode("ascii"),
            "huella_clave_backup_sha256": huella_clave_copia,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "version_contrato": config.version_contrato,
        }
        header_bytes = _json_canonico(header).encode("utf-8")
        prefijo = MAGIC_COPIA_COMPLETA + struct.pack(">I", len(header_bytes)) + header_bytes
        _, ct, tag = cifrar_aead_aes256gcm(clave_copia, bundle_zip_bytes, aad=prefijo, nonce=nonce)

        # Escritura atómica mediante temporal privado en dir_copias + os.replace sin sobrescribir.
        paquete_final = prefijo + ct + tag
        tmp_out = ruta_paquete.with_name(f".{ruta_paquete.name}.{secrets.token_hex(6)}.tmp")
        try:
            escribir_archivo_privado(tmp_out, paquete_final, sobrescribir=False)
            _exigir(not ruta_paquete.exists(), "El destino de copia completa ya existe")
            os.replace(tmp_out, ruta_paquete)
            ntfs.exigir(ruta_paquete)
            if os.name == "posix":
                os.chmod(ruta_paquete, 0o600)
        except BaseException:
            tmp_out.unlink(missing_ok=True)
            raise

        tam_paq, sha_paq = _sha256_archivo(ruta_paquete)

        # Actualizar registro operativo sanitizado (fuera de SQLite para no alterar main.revision).
        reg = _leer_registro_copias(config)
        resumen_reg = {
            "nombre": ruta_paquete.name,
            "archivo_paquete": str(ruta_paquete),
            "tipo_copia": TIPO_COPIA_COMPLETA,
            "formato_version": FORMATO_VERSION_P3B,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "revision": snap["revision"],
            "secuencia_diario": snap["secuencia_diario"],
            "incluye_e2": snap["incluye_e2"],
            "informes_aceptados": snap["informes_aceptados"],
            "incluye_manifiesto": manifiesto_bytes is not None,
            "tamano_bytes": tam_paq,
            "sha256_paquete": sha_paq,
            "estado_verificacion": "CREADA_SIN_VERIFICACION_EXTERNA",
        }
        reg["ultima_copia_creada"] = resumen_reg
        hist = [h for h in reg.get("historial_copias", []) if h.get("nombre") != ruta_paquete.name]
        hist.append(resumen_reg)
        reg["historial_copias"] = hist[-50:]
        _guardar_registro_copias(config, reg)

        return {
            "tipo_copia": TIPO_COPIA_COMPLETA,
            "formato_version": FORMATO_VERSION_P3B,
            "algoritmo_cifrado": "AES-256-GCM",
            "backend_cifrado": backend_cifrado_activo(),
            "archivo_copia": str(ruta_paquete),
            "tamano_bytes": tam_paq,
            "sha256_paquete": sha_paq,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "revision": snap["revision"],
            "secuencia_diario": snap["secuencia_diario"],
            "incluye_base": True,
            "incluye_diario": True,
            "incluye_informes": snap["incluye_e2"],
            "informes_aceptados": snap["informes_aceptados"],
            "incluye_configuracion": True,
            "incluye_manifiesto": manifiesto_bytes is not None,
            "incluye_estado_sincronizacion": True,
            "excluye_clave_hmac": True,
            "excluye_tokens_oauth": True,
            "huella_clave_hmac_sha256": huella_hmac,
            "huella_clave_backup_sha256": huella_clave_copia,
            "inventario": inventario,
            "aviso_alcance": (
                "Copia completa cifrada P3-B creada de forma consistente. "
                "Excluye la clave HMAC en claro y los tokens OAuth; conserve la clave de copias "
                "y el sobre cifrado de recuperación HMAC en soportes independientes."
            ),
        }
    finally:
        _limpiar_dir_staging(dir_staging)


# ---------------------------------------------------------------------------
# 7. Validación interna de SQLite + diario vigente + firmas individuales E2
# ---------------------------------------------------------------------------


def _validar_diario_cadena(diario_path: Path, key: bytes) -> dict[str, Any]:
    """Valida integrity_check, foreign_key_check, cadena HMAC completa y sello de un diario SQLite."""
    ruta = _ruta(diario_path, existente=True)
    try:
        with closing(sqlite3.connect(ruta.as_uri() + "?mode=ro", uri=True)) as db_d:
            _exigir(db_d.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "El diario no supera integrity_check")
            _exigir(not db_d.execute("PRAGMA foreign_key_check").fetchall(), "El diario presenta claves externas inválidas")
            ctrl = db_d.execute("SELECT uuid, generacion, revision, secuencia, sello FROM control WHERE id=1").fetchone()
            _exigir(ctrl is not None, "El diario no contiene fila control válida")
            hechos = db_d.execute(
                "SELECT seq, clase, referencia, persona, episodio, destino, fecha, firma FROM hechos ORDER BY seq"
            ).fetchall()
    except ErrorCustodia:
        raise
    except (sqlite3.Error, OSError):
        raise ErrorCustodia("El diario de protección está corrupto o no es una base SQLite válida") from None

    anterior = b""
    firmas_por_seq: dict[int, bytes] = {0: b""}
    hechos_detalle: list[dict[str, Any]] = []
    for idx, fila in enumerate(hechos, start=1):
        _exigir(fila[0] == idx, "Secuencia discontinua en diario.hechos")
        calc = _mac(key, "diario", ctrl[0], anterior.hex(), *fila[:-1])
        _exigir(
            isinstance(fila[-1], bytes)
            and len(fila[-1]) == 32
            and hmac.compare_digest(calc, fila[-1]),
            "Firma encadenada inválida en diario.hechos",
        )
        anterior = calc
        firmas_por_seq[idx] = anterior
        hechos_detalle.append({"seq": idx, "clase": fila[1], "fecha_utc": fila[6]})
    _exigir(len(hechos) == ctrl[3], "El diario de protección está incompleto frente a control.secuencia")
    sello_calc = _mac(key, "estado", ctrl[0], ctrl[1], ctrl[2], ctrl[3], anterior.hex())
    _exigir(
        isinstance(ctrl[4], bytes)
        and len(ctrl[4]) == 32
        and hmac.compare_digest(sello_calc, ctrl[4]),
        "Sello HMAC del diario inválido para la clave HMAC configurada",
    )
    return {
        "uuid": ctrl[0],
        "generacion": ctrl[1],
        "revision": int(ctrl[2]),
        "secuencia": int(ctrl[3]),
        "ultimo_hecho": anterior,
        "firmas_por_seq": firmas_por_seq,
        "hechos_detalle": hechos_detalle,
    }


def _copiar_sqlite_en_linea(origen: Path, destino: Path) -> None:
    """Copia atómicamente una base SQLite mediante Backup API verificando integridad."""
    src_p = _ruta(origen, existente=True)
    dst_p = validar_ruta_externa_segura(destino, es_directorio=False)
    _exigir(not dst_p.exists(), "El destino SQLite ya existe; no se sobrescribirá")
    crear_directorio_privado(dst_p.parent)
    tmp_dst = dst_p.with_name(f".{dst_p.name}.{secrets.token_hex(6)}.tmp")
    try:
        with closing(sqlite3.connect(src_p.as_uri() + "?mode=ro", uri=True)) as src_db:
            with closing(sqlite3.connect(str(tmp_dst))) as dst_db:
                ntfs.exigir(tmp_dst)
                src_db.backup(dst_db)
                _exigir(
                    dst_db.execute("PRAGMA integrity_check").fetchall() == [("ok",)],
                    "Copia en línea SQLite falló integrity_check",
                )
                _exigir(
                    not dst_db.execute("PRAGMA foreign_key_check").fetchall(),
                    "Copia en línea SQLite falló foreign_key_check",
                )
        os.replace(tmp_dst, dst_p)
        ntfs.exigir(dst_p)
        if os.name == "posix":
            os.chmod(dst_p, 0o600)
    except BaseException:
        tmp_dst.unlink(missing_ok=True)
        raise


# ---------------------------------------------------------------------------
# 7b. Conservación independiente y cifrada del último estado de protección
#     (.tfgprot) y testigo independiente verificable (P3-B.1)
# ---------------------------------------------------------------------------


def _cargar_y_validar_testigo_proteccion(
    ruta_testigo: str | Path,
    clave_hmac: bytes,
) -> dict[str, Any]:
    """Lee y valida criptográficamente un testigo independiente de estado de protección."""
    ruta = _ruta(ruta_testigo, existente=True)
    try:
        ntfs.exigir(ruta, escritura=False)
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("Testigo independiente de protección corrupto o ilegible") from None
    _exigir(isinstance(datos, dict), "Testigo de protección mal formado")
    _exigir(
        datos.get("formato_version") == FORMATO_TESTIGO_PROTECCION,
        "Versión de testigo de protección no compatible",
    )
    firma = str(datos.get("firma_testigo_hmac_hex") or "")
    sin_firma = {k: v for k, v in datos.items() if k != "firma_testigo_hmac_hex"}
    calc = _mac(clave_hmac, "testigo-proteccion-p3b1", _json_canonico(sin_firma)).hex()
    _exigir(
        len(firma) == 64 and hmac.compare_digest(firma, calc),
        "Firma HMAC del testigo independiente de protección inválida o alterada",
    )
    huella_hmac = _huella_clave_hmac_bytes(clave_hmac)
    _exigir(
        hmac.compare_digest(str(datos.get("huella_clave_hmac_sha256") or ""), huella_hmac),
        "El testigo independiente pertenece a una clave HMAC distinta",
    )
    return datos


def exportar_estado_proteccion_cifrado(
    sesion: Custodia,
    config: ConfigCustodia,
    ruta_clave_copia: str | Path,
    ruta_paquete_salida: str | Path,
    *,
    ruta_testigo_salida: str | Path | None = None,
    ruta_testigo_anterior: str | Path | None = None,
) -> dict[str, Any]:
    """Exporta de forma independiente y cifrada (AES-256-GCM) el estado actual del diario (.tfgprot)
    y emite un testigo verificable con firma HMAC de (uuid, generacion, revision, secuencia, cadena).

    - No modifica `main.instancia.revision`.
    - El paquete `.tfgprot` debe guardarse fuera de las carpetas de datos/claves activas y separado
      de la clave de copias; el testigo opcional debe guardarse en un canal/carpeta independiente.
    """
    validar_entorno_operativo(config.entorno)
    _exigir(isinstance(sesion, Custodia) and isinstance(getattr(sesion, "_key", None), bytes))

    paq_out = validar_ruta_externa_segura(ruta_paquete_salida, es_directorio=False)
    _exigir(
        paq_out.suffix.casefold() == EXTENSION_ESTADO_PROTECCION,
        f"El paquete de estado de protección debe tener extensión {EXTENSION_ESTADO_PROTECCION}",
    )
    _exigir(not paq_out.exists(), "El archivo .tfgprot de salida ya existe; no se sobrescribirá")
    for nombre, carpeta in config.carpetas_sensibles_diagnostico():
        if nombre == "copias":
            continue
        _exigir(
            not paq_out.is_relative_to(carpeta),
            f"El paquete de estado de protección .tfgprot no puede ubicarse dentro de '{nombre}'",
        )

    _, clave_copia, huella_clave_copia = validar_clave_copia_externa(
        ruta_clave_copia,
        config=config,
        ruta_paquete=paq_out,
        clave_hmac_bytes=sesion._key,
    )
    huella_hmac = _huella_clave_hmac_bytes(sesion._key)

    testigo_out: Path | None = None
    if ruta_testigo_salida is not None:
        testigo_out = validar_ruta_externa_segura(ruta_testigo_salida, es_directorio=False)
        _exigir(testigo_out.suffix.casefold() == ".json", "El testigo independiente debe ser un archivo .json")
        _exigir(not testigo_out.exists(), "El archivo de testigo ya existe; no se sobrescribirá")
        _exigir(
            testigo_out.parent != paq_out.parent,
            "El testigo independiente debe conservarse en un canal/carpeta separado del paquete .tfgprot",
        )
        for nombre, carpeta in config.carpetas_sensibles_diagnostico():
            _exigir(
                not testigo_out.is_relative_to(carpeta),
                f"El testigo independiente debe conservarse fuera de '{nombre}'",
            )

    prev_testigo_sha: str | None = None
    prev_testigo_datos: dict[str, Any] | None = None
    if ruta_testigo_anterior is not None:
        prev_p = _ruta(ruta_testigo_anterior, existente=True)
        prev_testigo_datos = _cargar_y_validar_testigo_proteccion(prev_p, sesion._key)
        _, prev_testigo_sha = _sha256_archivo(prev_p)

    dir_staging: Path | None = None
    try:
        dir_staging = _crear_dir_staging_temporal(config)
        tmp_diario = dir_staging / "diario.sqlite"

        # Captura coordinada bajo bloqueo SHARED en main + diario
        with sesion._transaccion() as db_tx:
            sesion._comprobar(restaurando=False)
            ctrl = db_tx.execute(
                "SELECT uuid, generacion, revision, secuencia, sello FROM diario.control WHERE id=1"
            ).fetchone()
            _exigir(ctrl is not None, "No se pudo leer diario.control")
            ult_row = db_tx.execute(
                "SELECT firma FROM diario.hechos ORDER BY seq DESC LIMIT 1"
            ).fetchone()
            ultimo_hecho_hex = ult_row[0].hex() if ult_row is not None else ""
            # Reservar la instantánea interna con acceso privado incluso con umask 022.
            tmp_diario.touch(mode=0o600, exist_ok=False)
            ntfs.exigir(tmp_diario)
            with closing(sqlite3.connect(str(tmp_diario))) as dst_d:
                db_tx.backup(dst_d, name="diario")
                _exigir(dst_d.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Instantánea de diario corrupta")
                _exigir(not dst_d.execute("PRAGMA foreign_key_check").fetchall(), "Instantánea de diario con FK inválidas")
            ctrl_post = db_tx.execute(
                "SELECT uuid, generacion, revision, secuencia, sello FROM diario.control WHERE id=1"
            ).fetchone()
            _exigir(ctrl_post == ctrl, "El diario cambió durante la captura del estado de protección")

        # Verificar cadena completa sobre la instantánea capturada
        diario_info = _validar_diario_cadena(tmp_diario, sesion._key)
        _exigir(
            diario_info["uuid"] == ctrl[0]
            and diario_info["generacion"] == ctrl[1]
            and diario_info["revision"] == int(ctrl[2])
            and diario_info["secuencia"] == int(ctrl[3])
            and diario_info["ultimo_hecho"].hex() == ultimo_hecho_hex,
            "Discordancia interna al verificar la instantánea de estado de protección",
        )
        if prev_testigo_datos is not None:
            _exigir(
                prev_testigo_datos["uuid"] == diario_info["uuid"]
                and int(prev_testigo_datos["secuencia_diario"]) <= diario_info["secuencia"],
                "El testigo anterior es incompatible o posterior al estado actual del diario",
            )
            firma_prev = diario_info["firmas_por_seq"].get(int(prev_testigo_datos["secuencia_diario"]), b"")
            _exigir(
                hmac.compare_digest(firma_prev, bytes.fromhex(str(prev_testigo_datos["ultimo_hecho_hex"]))),
                "El estado actual del diario no extiende criptográficamente el testigo anterior",
            )

        diario_bytes = tmp_diario.read_bytes()
        sha_diario = _sha256_bytes(diario_bytes)
        fecha_utc = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

        meta_sin_firma: dict[str, Any] = {
            "formato_version": FORMATO_ESTADO_PROTECCION,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "version_contrato": config.version_contrato,
            "uuid": diario_info["uuid"],
            "generacion": diario_info["generacion"],
            "revision": diario_info["revision"],
            "secuencia_diario": diario_info["secuencia"],
            "ultimo_hecho_hex": ultimo_hecho_hex,
            "tamano_diario_bytes": len(diario_bytes),
            "sha256_diario": sha_diario,
            "huella_clave_hmac_sha256": huella_hmac,
            "huella_clave_backup_sha256": huella_clave_copia,
        }
        firma_meta = _mac(sesion._key, "estado-proteccion-p3b1", _json_canonico(meta_sin_firma)).hex()
        meta = {**meta_sin_firma, "firma_estado_hmac_hex": firma_meta}
        meta_bytes = (json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")

        zip_bytes = _empaquetar_zip_canonico(
            [("estado_proteccion.json", meta_bytes), ("diario.sqlite", diario_bytes)],
            miembros_permitidos=_MIEMBROS_PERMITIDOS_PROTECCION,
        )

        nonce = secrets.token_bytes(12)
        header = {
            "formato_version": FORMATO_ESTADO_PROTECCION,
            "algoritmo": "AES-256-GCM",
            "backend_cifrado": backend_cifrado_activo(),
            "nonce_b64": base64.b64encode(nonce).decode("ascii"),
            "huella_clave_backup_sha256": huella_clave_copia,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "version_contrato": config.version_contrato,
        }
        header_bytes = _json_canonico(header).encode("utf-8")
        prefijo = MAGIC_ESTADO_PROTECCION + struct.pack(">I", len(header_bytes)) + header_bytes
        _, ct, tag = cifrar_aead_aes256gcm(clave_copia, zip_bytes, aad=prefijo, nonce=nonce)

        crear_directorio_privado(paq_out.parent)
        tmp_out = paq_out.with_name(f".{paq_out.name}.{secrets.token_hex(6)}.tmp")
        try:
            escribir_archivo_privado(tmp_out, prefijo + ct + tag, sobrescribir=False)
            _exigir(not paq_out.exists(), "El archivo .tfgprot ya existe")
            os.replace(tmp_out, paq_out)
            ntfs.exigir(paq_out)
            if os.name == "posix":
                os.chmod(paq_out, 0o600)
        except BaseException:
            tmp_out.unlink(missing_ok=True)
            raise

        tam_paq, sha_paq = _sha256_archivo(paq_out)

        testigo_sin_firma: dict[str, Any] = {
            "formato_version": FORMATO_TESTIGO_PROTECCION,
            "fecha_utc": fecha_utc,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "version_contrato": config.version_contrato,
            "uuid": diario_info["uuid"],
            "generacion": diario_info["generacion"],
            "revision": diario_info["revision"],
            "secuencia_diario": diario_info["secuencia"],
            "ultimo_hecho_hex": ultimo_hecho_hex,
            "sha256_diario": sha_diario,
            "sha256_paquete_proteccion": sha_paq,
            "huella_clave_hmac_sha256": huella_hmac,
            "huella_clave_backup_sha256": huella_clave_copia,
            "testigo_anterior_sha256": prev_testigo_sha,
        }
        firma_testigo = _mac(sesion._key, "testigo-proteccion-p3b1", _json_canonico(testigo_sin_firma)).hex()
        testigo = {**testigo_sin_firma, "firma_testigo_hmac_hex": firma_testigo}

        ruta_testigo_guardada: str | None = None
        if testigo_out is not None:
            crear_directorio_privado(testigo_out.parent)
            escribir_archivo_privado(
                testigo_out,
                json.dumps(testigo, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                sobrescribir=False,
            )
            ruta_testigo_guardada = str(testigo_out)

        return {
            "exportado": True,
            "formato_version": FORMATO_ESTADO_PROTECCION,
            "ruta_estado_proteccion": str(paq_out),
            "tamano_bytes": tam_paq,
            "sha256_paquete_proteccion": sha_paq,
            "ruta_testigo": ruta_testigo_guardada,
            "entorno": config.entorno,
            "instancia_id": config.instancia_id,
            "generacion": diario_info["generacion"],
            "revision": diario_info["revision"],
            "secuencia_diario": diario_info["secuencia"],
            "ultimo_hecho_hex": ultimo_hecho_hex,
            "testigo": testigo,
            "aviso": (
                "Estado de protección cifrado (.tfgprot) y testigo verificable generados sin alterar la revisión. "
                "Conserve el testigo en un canal independiente del alojamiento y del paquete .tfgprot; "
                "el testigo acredita integridad, no actualidad. Sin diario vigente y autoridad independiente antirretroceso, la activación en desastre queda bloqueada."
            ),
        }
    finally:
        _limpiar_dir_staging(dir_staging)


def _extraer_y_validar_estado_proteccion_cifrado(
    ruta_paquete_prot: Path,
    clave_copia: bytes,
    clave_hmac: bytes,
    dir_staging: Path,
) -> tuple[dict[str, Any], dict[str, Any], Path, str]:
    """Descifra y valida íntegramente un paquete .tfgprot en un subdirectorio privado de staging."""
    paq = _ruta(ruta_paquete_prot, existente=True)
    _, sha_paq = _sha256_archivo(paq)
    raw = paq.read_bytes()
    _exigir(len(raw) > len(MAGIC_ESTADO_PROTECCION) + 4 + 16, "Paquete .tfgprot truncado o inválido")
    _exigir(raw[: len(MAGIC_ESTADO_PROTECCION)] == MAGIC_ESTADO_PROTECCION, "Formato .tfgprot no reconocido")
    hdr_len = struct.unpack(">I", raw[len(MAGIC_ESTADO_PROTECCION) : len(MAGIC_ESTADO_PROTECCION) + 4])[0]
    _exigir(0 < hdr_len <= _MAX_HEADER_BYTES, "Cabecera de paquete .tfgprot fuera de límites")
    hdr_end = len(MAGIC_ESTADO_PROTECCION) + 4 + hdr_len
    _exigir(len(raw) > hdr_end + 16, "Paquete .tfgprot incompleto")
    prefijo = raw[:hdr_end]
    ct = raw[hdr_end:-16]
    tag = raw[-16:]
    try:
        header = json.loads(raw[len(MAGIC_ESTADO_PROTECCION) + 4 : hdr_end].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("Cabecera JSON de .tfgprot corrupta") from None
    _exigir(
        isinstance(header, dict)
        and header.get("formato_version") == FORMATO_ESTADO_PROTECCION
        and header.get("algoritmo") == "AES-256-GCM",
        "Versión o algoritmo de .tfgprot no compatible",
    )
    try:
        nonce = base64.b64decode(header["nonce_b64"], validate=True)
    except (KeyError, ValueError, TypeError):
        raise ErrorCustodia("Nonce inválido en cabecera .tfgprot") from None

    zip_bytes = descifrar_aead_aes256gcm(clave_copia, nonce, ct, tag, aad=prefijo)
    sub_dir = dir_staging / "estado_proteccion_externo"
    crear_directorio_privado(sub_dir)
    extraidos = _extraer_zip_seguro(
        zip_bytes,
        sub_dir,
        miembros_permitidos=_MIEMBROS_PERMITIDOS_PROTECCION,
    )
    _exigir(
        set(extraidos.keys()) == set(_MIEMBROS_PERMITIDOS_PROTECCION),
        "El paquete .tfgprot no contiene exactamente estado_proteccion.json y diario.sqlite",
    )
    try:
        meta = json.loads(extraidos["estado_proteccion.json"].read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("estado_proteccion.json corrupto en .tfgprot") from None
    _exigir(isinstance(meta, dict) and meta.get("formato_version") == FORMATO_ESTADO_PROTECCION)
    for campo in ("entorno", "instancia_id", "version_contrato", "fecha_utc", "huella_clave_backup_sha256"):
        _exigir(header.get(campo) == meta.get(campo), f"Discordancia entre cabecera y metadatos .tfgprot en '{campo}'")

    firma = str(meta.get("firma_estado_hmac_hex") or "")
    sin_firma = {k: v for k, v in meta.items() if k != "firma_estado_hmac_hex"}
    calc = _mac(clave_hmac, "estado-proteccion-p3b1", _json_canonico(sin_firma)).hex()
    _exigir(
        len(firma) == 64 and hmac.compare_digest(firma, calc),
        "Firma HMAC de estado_proteccion.json inválida en .tfgprot",
    )
    st_diario = extraidos["diario.sqlite"]
    tam_d, sha_d = _sha256_archivo(st_diario)
    _exigir(
        tam_d == int(meta.get("tamano_diario_bytes", -1)) and sha_d == meta.get("sha256_diario"),
        "El archivo diario.sqlite dentro de .tfgprot está alterado",
    )
    info_d = _validar_diario_cadena(st_diario, clave_hmac)
    _exigir(
        info_d["uuid"] == meta["uuid"]
        and info_d["generacion"] == meta["generacion"]
        and info_d["revision"] == int(meta["revision"])
        and info_d["secuencia"] == int(meta["secuencia_diario"])
        and info_d["ultimo_hecho"].hex() == meta["ultimo_hecho_hex"],
        "Discordancia entre diario.sqlite y los metadatos firmados de .tfgprot",
    )
    return meta, info_d, st_diario, sha_paq


def _verificar_copia_en_staging(
    *,
    ruta_paquete: Path,
    clave_copia: bytes,
    clave_hmac: bytes,
    dir_staging: Path,
    config_objetivo: ConfigCustodia | None = None,
    diario_referencia: Path | None = None,
    estado_proteccion_cifrado: Path | None = None,
    testigo_proteccion: Path | None = None,
) -> tuple[dict[str, Any], dict[str, Path], Path | None]:
    """Descifra, extrae en staging privado y ejecuta todas las verificaciones criptográficas y de consistencia."""
    header, zip_bytes = _descifrar_paquete_bytes(ruta_paquete, clave_copia)
    extraidos = _extraer_zip_seguro(zip_bytes, dir_staging)

    _exigir("inventario.json" in extraidos, "Falta inventario.json en el paquete de copia completa")
    try:
        inventario = json.loads(extraidos["inventario.json"].read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorCustodia("inventario.json corrupto o ilegible") from None
    _exigir(isinstance(inventario, dict), "inventario.json mal formado")
    _exigir(
        inventario.get("formato_version") == FORMATO_VERSION_P3B
        and inventario.get("tipo_copia") == TIPO_COPIA_COMPLETA,
        "Versión o tipo de inventario no compatible con P3-B",
    )
    for campo_hdr in ("entorno", "instancia_id", "version_contrato", "fecha_utc", "huella_clave_backup_sha256"):
        _exigir(
            header.get(campo_hdr) == inventario.get(campo_hdr),
            f"Discordancia entre cabecera pública e inventario cifrado en '{campo_hdr}'",
        )
    _exigir(
        inventario.get("excluye_clave_hmac") is True and inventario.get("excluye_tokens_oauth") is True,
        "El inventario no acredita la exclusión de clave HMAC y tokens OAuth",
    )

    # Verificar firma HMAC del inventario con la clave HMAC de la instancia
    firma_inv = str(inventario.get("firma_inventario_hmac_hex") or "")
    inv_sin_firma = {k: v for k, v in inventario.items() if k != "firma_inventario_hmac_hex"}
    firma_calc = _mac(clave_hmac, "copia-completa-p3b", _json_canonico(inv_sin_firma)).hex()
    _exigir(
        len(firma_inv) == 64 and hmac.compare_digest(firma_inv, firma_calc),
        "Firma HMAC del inventario inválida: clave HMAC incorrecta o inventario alterado",
    )
    huella_hmac_actual = _huella_clave_hmac_bytes(clave_hmac)
    _exigir(
        hmac.compare_digest(str(inventario.get("huella_clave_hmac_sha256") or ""), huella_hmac_actual),
        "La huella de la clave HMAC no coincide con el inventario del respaldo",
    )

    # Verificar presencia, tamaño exacto y SHA-256 de TODOS los componentes declarados
    comps = inventario.get("componentes")
    _exigir(isinstance(comps, dict), "Sección 'componentes' mal formada en inventario")
    requeridos = ("base", "diario", "informes", "configuracion", "manifiesto", "estado_sincronizacion")
    _exigir(set(comps.keys()) == set(requeridos), "Conjunto de componentes inválido en inventario")

    esperados_en_zip = {"inventario.json"}
    for nombre_comp in requeridos:
        meta = comps[nombre_comp]
        _exigir(isinstance(meta, dict), f"Metadatos inválidos para componente '{nombre_comp}'")
        archivo_rel = str(meta.get("archivo") or "")
        presente = bool(meta.get("presente"))
        if nombre_comp in ("base", "diario", "configuracion", "estado_sincronizacion"):
            _exigir(presente, f"Falta el componente obligatorio '{nombre_comp}' en la copia completa")
        if presente:
            _exigir(archivo_rel in extraidos, f"Falta el archivo '{archivo_rel}' declarado en el inventario")
            esperados_en_zip.add(archivo_rel)
            tam_obs, sha_obs = _sha256_archivo(extraidos[archivo_rel])
            _exigir(
                tam_obs == int(meta.get("tamano_bytes", -1)) and sha_obs == meta.get("sha256"),
                f"Corrupción detectada en componente '{nombre_comp}' (tamaño o SHA-256 no coincide)",
            )
        else:
            _exigir(archivo_rel not in extraidos, f"Archivo inesperado '{archivo_rel}' marcado como ausente")

    _exigir(set(extraidos.keys()) == esperados_en_zip, "El paquete contiene archivos no declarados en el inventario")

    # Validar configuración interna (sin secretos) y manifiesto (si presente)
    try:
        cfg_interna_dict = json.loads(extraidos["componentes/configuracion.json"].read_text(encoding="utf-8"))
        cfg_interna = ConfigCustodia.from_dict(cfg_interna_dict)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ErrorCustodia) as err:
        raise ErrorCustodia(f"Configuración interna del respaldo inválida: {err}") from None
    _exigir(
        cfg_interna.entorno == inventario["entorno"]
        and cfg_interna.instancia_id == inventario["instancia_id"]
        and cfg_interna.version_contrato == inventario["version_contrato"],
        "La configuración interna del respaldo no coincide con el inventario",
    )

    if "componentes/manifiesto.json" in extraidos:
        try:
            man_int = json.loads(extraidos["componentes/manifiesto.json"].read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            raise ErrorCustodia("Manifiesto interno del respaldo corrupto") from None
        _exigir(
            isinstance(man_int, dict) and str(man_int.get("entorno", "")).upper() == inventario["entorno"],
            "El manifiesto interno del respaldo no coincide con el entorno",
        )
        if cfg_interna.google_form_id is not None:
            _exigir(
                man_int.get("form_id") == cfg_interna.google_form_id,
                "El manifiesto interno del respaldo no coincide con el google_form_id de la configuración",
            )

    # Validar consistencia criptográfica completa de las 3 bases dentro de staging
    st_base = extraidos["componentes/base.sqlite"]
    st_diario = extraidos["componentes/diario.sqlite"]
    st_inf = extraidos.get("componentes/informes.sqlite")

    diario_copia_info = _validar_diario_cadena(st_diario, clave_hmac)
    with closing(sqlite3.connect(st_base.as_uri() + "?mode=ro", uri=True)) as db_b:
        db_b.execute("PRAGMA foreign_keys=ON")
        _exigir(db_b.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "base.sqlite en copia dañada")
        _exigir(not db_b.execute("PRAGMA foreign_key_check").fetchall(), "base.sqlite con claves externas inválidas")
        inst_b = db_b.execute(
            "SELECT uuid, generacion, revision, secuencia, sello FROM instancia WHERE id=1"
        ).fetchone()
        _exigir(inst_b is not None, "base.sqlite sin fila instancia")
        tiene_e2_base = (
            db_b.execute(
                "SELECT 1 FROM sqlite_master WHERE name IN ('forms_control', 'forms_historial', 'forms_cuarentena')"
            ).fetchone()
            is not None
        )
        tiene_vinc = (
            db_b.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='gestor_vinculo_entorno'"
            ).fetchone()
            is not None
        )
        fila_vinc = (
            db_b.execute(
                "SELECT entorno, instancia_id, version_contrato, sello FROM gestor_vinculo_entorno WHERE id=1"
            ).fetchone()
            if tiene_vinc
            else None
        )
        revisiones_e2: set[bytes] = (
            {
                r[0]
                for r in db_b.execute(
                    "SELECT revision FROM forms_historial WHERE envio_id IS NOT NULL"
                ).fetchall()
            }
            if tiene_e2_base
            else set()
        )

    # Coherencia base <-> diario dentro de la copia
    _exigir(
        inst_b[0] == diario_copia_info["uuid"] == inventario["uuid"]
        and inst_b[1] == diario_copia_info["generacion"] == inventario["generacion"]
        and int(inst_b[2]) == diario_copia_info["revision"] == int(inventario["revision"])
        and int(inst_b[3]) == diario_copia_info["secuencia"] == int(inventario["secuencia_diario"]),
        "Inconsistencia interna entre base, diario e inventario del respaldo",
    )
    sello_base_calc = _mac(
        clave_hmac,
        "estado",
        inst_b[0],
        inst_b[1],
        inst_b[2],
        inst_b[3],
        diario_copia_info["ultimo_hecho"].hex(),
    )
    _exigir(
        hmac.compare_digest(sello_base_calc, inst_b[4]),
        "Sello interno de base.sqlite inválido frente al diario de la copia",
    )

    # Validar vínculo HMAC de entorno/instancia/contrato dentro de la copia
    if tiene_vinc:
        _exigir(fila_vinc is not None, "Tabla gestor_vinculo_entorno vacía en la copia")
        ent_v, inst_v, cont_v, sello_v = fila_vinc
        sello_v_calc = _mac(clave_hmac, "vinculo-entorno", inst_b[0], ent_v, inst_v, cont_v)
        _exigir(
            isinstance(sello_v, bytes) and len(sello_v) == 32 and hmac.compare_digest(sello_v_calc, sello_v),
            "Sello HMAC del vínculo de entorno inválido en la copia",
        )
        inst_inv_esp = inventario["instancia_id"] if inventario["instancia_id"] is not None else "test-local-default"
        _exigir(
            ent_v == inventario["entorno"]
            and cont_v == inventario["version_contrato"]
            and inst_v == inst_inv_esp,
            "Discordancia entre gestor_vinculo_entorno de la base y el inventario del respaldo",
        )
    else:
        _exigir(
            inventario["entorno"] == ENTORNO_TEST
            and inventario["instancia_id"] is None
            and inventario["version_contrato"] == CONTRATO_VERSION,
            "Copia sin gestor_vinculo_entorno solo válida para TEST legado",
        )

    # Validar informes E2 y firmas HMAC individuales de cada informe
    _exigir(
        tiene_e2_base == bool(inventario["incluye_e2"]),
        "Discordancia sobre presencia de esquema E2 entre base e inventario",
    )
    informes_validados = 0
    if tiene_e2_base:
        _exigir(st_inf is not None and st_inf.is_file(), "Falta informes.sqlite en una copia con esquema E2")
        with closing(sqlite3.connect(st_inf.as_uri() + "?mode=ro", uri=True)) as db_i:
            _exigir(db_i.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "informes.sqlite dañado")
            _exigir(not db_i.execute("PRAGMA foreign_key_check").fetchall(), "informes.sqlite con FK inválidas")
            ident = db_i.execute("SELECT sello FROM identidad").fetchall()
            sello_rec = _mac(clave_hmac, "recepcion", inst_b[0])
            _exigir(
                len(ident) == 1
                and isinstance(ident[0][0], bytes)
                and len(ident[0][0]) == 32
                and hmac.compare_digest(sello_rec, ident[0][0]),
                "Identidad HMAC de informes.sqlite no coincide con la copia",
            )
            filas_i = db_i.execute(
                "SELECT revision, entrada, control, t0, t1, firma FROM informes"
            ).fetchall()
            _exigir(
                len(filas_i) == len(revisiones_e2) == int(inventario["informes_aceptados"]),
                "Recuento de informes en informes.sqlite no coincide con base/inventario",
            )
            vistas_i: set[bytes] = set()
            for rev, entrada, control, t0, t1, firma in filas_i:
                _exigir(rev in revisiones_e2 and rev not in vistas_i, "Revisiones discordantes en informes.sqlite")
                _exigir(
                    isinstance(firma, bytes)
                    and len(firma) == 32
                    and hmac.compare_digest(_mac(clave_hmac, "informe", rev.hex(), entrada, control, t0, t1), firma),
                    "Firma HMAC individual inválida en informes.sqlite; copia rechazada",
                )
                vistas_i.add(rev)
            _exigir(vistas_i == revisiones_e2, "Faltan revisiones esperadas en informes.sqlite")
            informes_validados = len(vistas_i)

    # Comprobar correspondencia con configuración objetivo (si se facilita)
    motivos_bloqueo: list[str] = []
    entorno_compatible = True
    if config_objetivo is not None:
        if config_objetivo.entorno != inventario["entorno"]:
            entorno_compatible = False
            motivos_bloqueo.append(
                f"Incompatibilidad de entorno: el respaldo es '{inventario['entorno']}' "
                f"y la configuración indicada es '{config_objetivo.entorno}'."
            )
        if config_objetivo.version_contrato != inventario["version_contrato"]:
            entorno_compatible = False
            motivos_bloqueo.append("Incompatibilidad de versión de contrato entre respaldo y configuración.")
        if config_objetivo.instancia_id != inventario["instancia_id"]:
            entorno_compatible = False
            motivos_bloqueo.append(
                f"Incompatibilidad de instancia: el respaldo pertenece a '{inventario['instancia_id']}' "
                f"y la configuración declara '{config_objetivo.instancia_id}'."
            )

    # Regla P3-B.1:
    # 1) Si existe un diario vigente local (config_objetivo.diario), SIEMPRE es la autoridad.
    #    Nunca se permite que un diario externo (.sqlite o .tfgprot) más antiguo o divergente lo sustituya.
    # 2) Sin diario vigente, NO existe ningún atajo para aceptar el diario de la copia ni un diario
    #    externo sin testigo independiente verificable; si no puede acreditarse la actualidad, solo se
    #    permite inspección aislada (nunca activación ni exportación).
    diario_vigente_path: Path | None = (
        config_objetivo.diario
        if (config_objetivo is not None and config_objetivo.diario.is_file())
        else None
    )
    diario_acreditado = False
    origen_diario_ref = "NINGUNO"
    diario_fuente_efectiva: Path | None = None
    eventos_posteriores: list[dict[str, Any]] = []
    secuencia_diario_vigente: int | None = None
    revision_diario_vigente: int | None = None
    generacion_diario_vigente: str | None = None
    testigo_verificado: dict[str, Any] | None = None

    if diario_referencia is not None and estado_proteccion_cifrado is not None:
        motivos_bloqueo.append(
            "Indique únicamente un origen externo de estado de protección (.tfgprot o diario_referencia), no ambos."
        )

    # Validar testigo independiente si se proporciona
    if testigo_proteccion is not None:
        if not Path(testigo_proteccion).is_file():
            motivos_bloqueo.append("El archivo de testigo independiente de protección indicado no existe.")
        else:
            try:
                testigo_verificado = _cargar_y_validar_testigo_proteccion(testigo_proteccion, clave_hmac)
            except ErrorCustodia as err:
                motivos_bloqueo.append(f"Testigo independiente de protección inválido: {err}")
            else:
                if (
                    testigo_verificado.get("entorno") != inventario["entorno"]
                    or testigo_verificado.get("instancia_id") != inventario["instancia_id"]
                    or testigo_verificado.get("version_contrato") != inventario["version_contrato"]
                    or testigo_verificado.get("uuid") != inventario["uuid"]
                ):
                    motivos_bloqueo.append(
                        "El testigo independiente de protección pertenece a otro entorno, instancia o UUID."
                    )
                    testigo_verificado = None

    def _cargar_origen_externo() -> tuple[dict[str, Any] | None, Path | None, str | None, str | None]:
        """Devuelve (info_diario, path_sqlite, sha_paq_prot, sha_diario_ext) si se facilitó origen externo."""
        if estado_proteccion_cifrado is not None:
            if not Path(estado_proteccion_cifrado).is_file():
                motivos_bloqueo.append("El paquete cifrado de estado de protección (.tfgprot) indicado no existe.")
                return None, None, None, None
            try:
                meta_p, info_p, st_p, sha_paq_p = _extraer_y_validar_estado_proteccion_cifrado(
                    Path(estado_proteccion_cifrado),
                    clave_copia,
                    clave_hmac,
                    dir_staging,
                )
            except ErrorCustodia as err:
                motivos_bloqueo.append(f"Paquete de estado de protección .tfgprot inválido: {err}")
                return None, None, None, None
            if (
                meta_p.get("entorno") != inventario["entorno"]
                or meta_p.get("instancia_id") != inventario["instancia_id"]
                or meta_p.get("version_contrato") != inventario["version_contrato"]
            ):
                motivos_bloqueo.append(
                    "El paquete de estado de protección .tfgprot pertenece a otro entorno o instancia."
                )
                return None, None, None, None
            return info_p, st_p, sha_paq_p, str(meta_p.get("sha256_diario"))
        if diario_referencia is not None:
            ref_p = Path(diario_referencia)
            if not ref_p.is_file():
                motivos_bloqueo.append("El diario externo de referencia indicado no existe.")
                return None, None, None, None
            try:
                info_r = _validar_diario_cadena(ref_p, clave_hmac)
            except ErrorCustodia as err:
                motivos_bloqueo.append(f"El diario externo de referencia está dañado o es incompatible: {err}")
                return None, None, None, None
            _, sha_d_ext = _sha256_archivo(ref_p)
            return info_r, ref_p, None, sha_d_ext
        return None, None, None, None

    def _comprobar_diario_contra_copia(info_aut: dict[str, Any]) -> bool:
        if info_aut["uuid"] != inventario["uuid"]:
            motivos_bloqueo.append("El diario acreditado pertenece a una instancia (uuid) distinta a la copia.")
            return False
        if info_aut["revision"] != int(inventario["revision"]):
            motivos_bloqueo.append(
                f"Incompatibilidad de revisión: la copia tiene revisión {inventario['revision']} "
                f"y el diario acreditado tiene revisión {info_aut['revision']} (cambios ordinarios posteriores "
                "no reconstruibles por el diario)."
            )
            return False
        if info_aut["secuencia"] < int(inventario["secuencia_diario"]):
            motivos_bloqueo.append(
                f"Diario incompleto o desactualizado: el diario (secuencia {info_aut['secuencia']}) "
                f"es anterior al respaldo (secuencia {inventario['secuencia_diario']})."
            )
            return False
        firma_en_seq = info_aut["firmas_por_seq"].get(int(inventario["secuencia_diario"]), b"")
        if not hmac.compare_digest(firma_en_seq, diario_copia_info["ultimo_hecho"]):
            motivos_bloqueo.append(
                "Divergencia criptográfica entre el historial del diario del respaldo y el diario acreditado."
            )
            return False
        return True

    if diario_vigente_path is not None:
        # AUTORIDAD PRIMARIA: el diario vigente de la instancia SIEMPRE manda.
        origen_diario_ref = "DIARIO_VIGENTE_AUTORIDAD"
        try:
            vig_info = _validar_diario_cadena(diario_vigente_path, clave_hmac)
        except ErrorCustodia as err:
            motivos_bloqueo.append(f"El diario vigente de la instancia está dañado o es incompatible: {err}")
        else:
            secuencia_diario_vigente = vig_info["secuencia"]
            revision_diario_vigente = vig_info["revision"]
            generacion_diario_vigente = vig_info["generacion"]
            diario_fuente_efectiva = diario_vigente_path

            # Si además se pasó un diario externo (.sqlite o .tfgprot), jamás puede sustituir ni
            # quedar obsoleto/divergente frente al diario vigente (comparación completa).
            if (diario_referencia is not None or estado_proteccion_cifrado is not None) and not (
                diario_referencia is not None and estado_proteccion_cifrado is not None
            ):
                ext_info, _, _, _ = _cargar_origen_externo()
                if ext_info is not None:
                    if (
                        ext_info["uuid"] != vig_info["uuid"]
                        or ext_info["generacion"] != vig_info["generacion"]
                        or ext_info["revision"] != vig_info["revision"]
                        or ext_info["secuencia"] != vig_info["secuencia"]
                        or not hmac.compare_digest(ext_info["ultimo_hecho"], vig_info["ultimo_hecho"])
                    ):
                        motivos_bloqueo.append(
                            "Diario externo obsoleto o divergente frente al diario vigente de la instancia "
                            f"(vigente: gen={vig_info['generacion'][:8]} rev={vig_info['revision']} seq={vig_info['secuencia']}; "
                            f"externo: gen={ext_info['generacion'][:8]} rev={ext_info['revision']} seq={ext_info['secuencia']}). "
                            "No se permite sustituir la autoridad del diario vigente."
                        )

            # Si además se facilitó un testigo independiente, comprobar que el diario vigente no está atrasado.
            if testigo_verificado is not None:
                t_seq = int(testigo_verificado["secuencia_diario"])
                t_rev = int(testigo_verificado["revision"])
                t_ult = bytes.fromhex(str(testigo_verificado["ultimo_hecho_hex"]))
                if vig_info["revision"] < t_rev or vig_info["secuencia"] < t_seq:
                    motivos_bloqueo.append(
                        f"El diario vigente local (rev={vig_info['revision']} seq={vig_info['secuencia']}) "
                        f"está atrasado respecto al testigo independiente (rev={t_rev} seq={t_seq})."
                    )
                else:
                    firma_en_t = vig_info["firmas_por_seq"].get(t_seq, b"")
                    if not hmac.compare_digest(firma_en_t, t_ult):
                        motivos_bloqueo.append(
                            "Divergencia criptográfica entre el diario vigente local y el testigo independiente."
                        )

            if _comprobar_diario_contra_copia(vig_info) and len(motivos_bloqueo) == 0:
                diario_acreditado = True
                eventos_posteriores = [
                    h
                    for h in vig_info["hechos_detalle"]
                    if h["seq"] > int(inventario["secuencia_diario"])
                ]
    else:
        # SIN DIARIO VIGENTE LOCAL (p. ej. pérdida total del alojamiento):
        # Jamás acreditar a ciegas; exige estado externo (.tfgprot o diario) + testigo independiente verificable.
        if testigo_proteccion is None:
            origen_diario_ref = "NO_ACREDITADO_SIN_TESTIGO_INDEPENDIENTE"
            motivos_bloqueo.append(
                "Sin diario vigente ni testigo independiente de protección verificable no puede acreditarse "
                "el estado más reciente de retiradas y revocaciones. Activación y exportación bloqueadas; "
                "use 'inspeccionar_copia_aislada' ('copia completa-inspeccionar') solo para inspección aislada."
            )
        elif testigo_verificado is not None:
            if diario_referencia is None and estado_proteccion_cifrado is None:
                origen_diario_ref = "FALTA_ESTADO_PROTECCION_EXTERNO"
                motivos_bloqueo.append(
                    "Falta el paquete cifrado de estado de protección (.tfgprot) o diario externo para "
                    "acreditarlo frente al testigo independiente."
                )
            elif not (diario_referencia is not None and estado_proteccion_cifrado is not None):
                ext_info, ext_path, sha_paq_p, sha_d_ext = _cargar_origen_externo()
                if ext_info is not None and ext_path is not None:
                    secuencia_diario_vigente = ext_info["secuencia"]
                    revision_diario_vigente = ext_info["revision"]
                    generacion_diario_vigente = ext_info["generacion"]
                    t_seq = int(testigo_verificado["secuencia_diario"])
                    t_rev = int(testigo_verificado["revision"])
                    t_gen = str(testigo_verificado["generacion"])
                    t_ult = bytes.fromhex(str(testigo_verificado["ultimo_hecho_hex"]))

                    # Acreditar estrictamente que el estado externo coincide con (o extiende) el testigo
                    testigo_ok = True
                    if ext_info["uuid"] != testigo_verificado["uuid"]:
                        testigo_ok = False
                        motivos_bloqueo.append("UUID del estado externo no coincide con el testigo independiente.")
                    elif ext_info["generacion"] != t_gen:
                        testigo_ok = False
                        motivos_bloqueo.append(
                            "Generación del estado externo no coincide con el testigo independiente acreditado."
                        )
                    elif ext_info["revision"] != t_rev:
                        testigo_ok = False
                        motivos_bloqueo.append(
                            f"Revisión del estado externo ({ext_info['revision']}) incompatible con el testigo ({t_rev})."
                        )
                    elif ext_info["secuencia"] < t_seq:
                        testigo_ok = False
                        motivos_bloqueo.append(
                            f"Estado de protección externo obsoleto (secuencia {ext_info['secuencia']}) frente al "
                            f"testigo independiente acreditado (secuencia {t_seq})."
                        )
                    else:
                        firma_en_t = ext_info["firmas_por_seq"].get(t_seq, b"")
                        if not hmac.compare_digest(firma_en_t, t_ult):
                            testigo_ok = False
                            motivos_bloqueo.append(
                                "La cadena criptográfica del estado externo no coincide con el testigo independiente."
                            )
                        elif ext_info["secuencia"] == t_seq:
                            if sha_paq_p is not None and testigo_verificado.get("sha256_paquete_proteccion"):
                                if sha_paq_p != testigo_verificado["sha256_paquete_proteccion"]:
                                    testigo_ok = False
                                    motivos_bloqueo.append(
                                        "La huella SHA-256 del paquete .tfgprot no coincide con el testigo independiente."
                                    )
                            if sha_d_ext is not None and testigo_verificado.get("sha256_diario"):
                                if sha_d_ext != testigo_verificado["sha256_diario"]:
                                    testigo_ok = False
                                    motivos_bloqueo.append(
                                        "La huella SHA-256 del diario externo no coincide con el testigo independiente."
                                    )

                    if testigo_ok and _comprobar_diario_contra_copia(ext_info) and len(motivos_bloqueo) == 0:
                        # P3-B.2: dos archivos auténticos pueden ser AMBOS antiguos.
                        # Un HMAC y la coincidencia entre instantáneas solo prueban integridad,
                        # no actualidad ni exclusión de una generación activa en otro equipo.
                        # Hasta disponer de una autoridad independiente, vigente y antirretroceso,
                        # el desastre total es exclusivamente inspección aislada.
                        origen_diario_ref = "INTEGRIDAD_EXTERNA_OK_ACTUALIDAD_NO_ACREDITADA"
                        motivos_bloqueo.append(
                            "El estado externo y su testigo son auténticos, pero no prueban que sean "
                            "los últimos ni que el alojamiento original esté desactivado. "
                            "Activación bloqueada: falta una autoridad independiente vigente y antirretroceso. "
                            "Use completa-inspeccionar para inspección aislada."
                        )

    compatible = entorno_compatible and diario_acreditado and len(motivos_bloqueo) == 0
    tam_paq, sha_paq = _sha256_archivo(ruta_paquete)

    resultado = {
        "tipo_copia": TIPO_COPIA_COMPLETA,
        "formato_version": FORMATO_VERSION_P3B,
        "archivo_copia": str(ruta_paquete),
        "tamano_bytes": tam_paq,
        "sha256_paquete": sha_paq,
        "autenticacion_aead_ok": True,
        "integridad_componentes_ok": True,
        "integridad_bases_ok": True,
        "firmas_informes_ok": True,
        "informes_validados": informes_validados,
        "vinculo_entorno_ok": entorno_compatible,
        "diario_vigente_autoridad_presente": diario_vigente_path is not None,
        "diario_vigente_acreditado": diario_acreditado,
        "origen_diario_acreditado": origen_diario_ref,
        "testigo_independiente_verificado": testigo_verificado is not None,
        "diario_referencia_usado": (
            str(diario_fuente_efectiva.resolve())
            if (diario_fuente_efectiva is not None and diario_fuente_efectiva.is_file() and not diario_fuente_efectiva.is_relative_to(dir_staging))
            else ("ESTADO_PROTECCION_CIFRADO_EN_STAGING" if (diario_fuente_efectiva is not None and estado_proteccion_cifrado is not None) else None)
        ),
        "entorno": inventario["entorno"],
        "instancia_id": inventario["instancia_id"],
        "version_contrato": inventario["version_contrato"],
        "fecha_utc": inventario["fecha_utc"],
        "revision_copia": int(inventario["revision"]),
        "secuencia_copia": int(inventario["secuencia_diario"]),
        "generacion_copia": inventario["generacion"],
        "revision_diario_vigente": revision_diario_vigente,
        "secuencia_diario_vigente": secuencia_diario_vigente,
        "generacion_diario_vigente": generacion_diario_vigente,
        "eventos_proteccion_posteriores_count": len(eventos_posteriores),
        "eventos_proteccion_posteriores": eventos_posteriores,
        "incluye_e2": bool(inventario["incluye_e2"]),
        "incluye_manifiesto": bool(inventario["incluye_manifiesto"]),
        "excluye_clave_hmac": True,
        "excluye_tokens_oauth": True,
        "compatible_restauracion": compatible,
        "motivos_bloqueo": motivos_bloqueo,
        "configuracion_respaldada": cfg_interna.to_dict(),
        "inventario": inventario,
    }
    return resultado, extraidos, diario_fuente_efectiva


def inspeccionar_copia_aislada(
    ruta_paquete: str | Path,
    ruta_clave_copia: str | Path,
    *,
    archivo_clave_hmac: str | Path | None = None,
    config: ConfigCustodia | None = None,
) -> dict[str, Any]:
    """Inspección aislada de solo lectura de una copia completa sin evidencia del diario más reciente.

    - Valida AEAD, inventario HMAC, las 3 bases SQLite y las firmas individuales de informes E2
      dentro de un staging temporal privado que se destruye en `finally:`.
    - NUNCA activa una generación, NUNCA crea archivos persistentes y NUNCA permite exportar X/y.
    """
    paq = _ruta(ruta_paquete, existente=True)
    clave_hmac_path = archivo_clave_hmac if archivo_clave_hmac is not None else (
        config.archivo_clave if config is not None else None
    )
    clave_hmac = _clave(clave_hmac_path, (paq,))
    _, clave_copia, _ = validar_clave_copia_externa(
        ruta_clave_copia,
        config=config,
        ruta_paquete=paq,
        clave_hmac_bytes=clave_hmac,
    )

    dir_staging: Path | None = None
    try:
        dir_staging = _crear_dir_staging_temporal(config, raiz_respaldo=paq.parent)
        res, extraidos, _ = _verificar_copia_en_staging(
            ruta_paquete=paq,
            clave_copia=clave_copia,
            clave_hmac=clave_hmac,
            dir_staging=dir_staging,
            config_objetivo=config,
        )
        # Leer únicamente contadores agregados en la fecha de la copia (sin PII ni códigos)
        st_base = extraidos["componentes/base.sqlite"]
        with closing(sqlite3.connect(st_base.as_uri() + "?mode=ro", uri=True)) as db_b:
            conteos = {
                "participantes_en_copia": int(db_b.execute("SELECT COUNT(*) FROM personas").fetchone()[0]),
                "episodios_en_copia": int(db_b.execute("SELECT COUNT(*) FROM episodios").fetchone()[0]),
                "retiradas_en_copia": int(db_b.execute("SELECT COUNT(*) FROM retiradas").fetchone()[0]),
                "invitaciones_revocadas_en_copia": int(
                    db_b.execute("SELECT COUNT(*) FROM invitaciones WHERE revocada_utc IS NOT NULL").fetchone()[0]
                ),
                "informes_aceptados_en_copia": int(res["informes_validados"]),
            }
        return {
            "modo_operacion": "INSPECCION_AISLADA_SOLO_LECTURA",
            "activacion_permitida": False,
            "exportacion_permitida": False,
            "diario_mas_reciente_acreditado": False,
            "archivo_copia": res["archivo_copia"],
            "formato_version": res["formato_version"],
            "autenticacion_aead_ok": res["autenticacion_aead_ok"],
            "integridad_componentes_ok": res["integridad_componentes_ok"],
            "integridad_bases_ok": res["integridad_bases_ok"],
            "firmas_informes_ok": res["firmas_informes_ok"],
            "entorno": res["entorno"],
            "instancia_id": res["instancia_id"],
            "version_contrato": res["version_contrato"],
            "fecha_copia_utc": res["fecha_utc"],
            "revision_copia": res["revision_copia"],
            "secuencia_copia": res["secuencia_copia"],
            "generacion_copia": res["generacion_copia"],
            "conteos_en_fecha_copia": conteos,
            "motivos_no_activacion": res["motivos_bloqueo"] or [
                "Inspección aislada de solo lectura: no activa generaciones ni habilita exportación."
            ],
            "aviso": (
                "INSPECCIÓN AISLADA DE SOLO LECTURA: el paquete es criptográficamente íntegro en la "
                "fecha de su creación, pero sin evidencia independiente y verificable del último estado "
                "de protección NO puede garantizarse que no existan retiradas posteriores. "
                "Activación y exportación de datos explícitamente bloqueadas."
            ),
        }
    finally:
        _limpiar_dir_staging(dir_staging)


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
    """Verifica autenticidad AEAD, integridad, 3 bases SQLite, firmas E2 y diario acreditado sin activar."""
    paq = _ruta(ruta_paquete, existente=True)
    clave_hmac_path = archivo_clave_hmac if archivo_clave_hmac is not None else (
        config.archivo_clave if config is not None else None
    )
    clave_hmac = _clave(clave_hmac_path, (paq,))
    _, clave_copia, _ = validar_clave_copia_externa(
        ruta_clave_copia,
        config=config,
        ruta_paquete=paq,
        clave_hmac_bytes=clave_hmac,
    )

    dir_staging: Path | None = None
    try:
        dir_staging = _crear_dir_staging_temporal(config, raiz_respaldo=paq.parent)
        res, _, _ = _verificar_copia_en_staging(
            ruta_paquete=paq,
            clave_copia=clave_copia,
            clave_hmac=clave_hmac,
            dir_staging=dir_staging,
            config_objetivo=config,
            diario_referencia=Path(diario_referencia) if diario_referencia is not None else None,
            estado_proteccion_cifrado=(
                Path(estado_proteccion_cifrado) if estado_proteccion_cifrado is not None else None
            ),
            testigo_proteccion=Path(testigo_proteccion) if testigo_proteccion is not None else None,
        )
    finally:
        _limpiar_dir_staging(dir_staging)

    # Registrar última copia verificada en el registro operativo de dir_copias (si aplica)
    if config is not None and config.dir_copias.is_dir():
        try:
            reg = _leer_registro_copias(config)
            ver_utc = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
            estado_ver = "VERIFICADA_COMPATIBLE" if res["compatible_restauracion"] else "VERIFICADA_BLOQUEADA"
            info_ver = {
                "nombre": paq.name,
                "archivo_paquete": str(paq),
                "fecha_copia_utc": res["fecha_utc"],
                "verificada_utc": ver_utc,
                "entorno": res["entorno"],
                "instancia_id": res["instancia_id"],
                "revision": res["revision_copia"],
                "secuencia_diario": res["secuencia_copia"],
                "incluye_e2": res["incluye_e2"],
                "sha256_paquete": res["sha256_paquete"],
                "estado_verificacion": estado_ver,
                "compatible_restauracion": res["compatible_restauracion"],
                "motivos_bloqueo": res["motivos_bloqueo"],
            }
            reg["ultima_copia_verificada"] = info_ver
            for h in reg.get("historial_copias", []):
                if h.get("nombre") == paq.name:
                    h["verificada_utc"] = ver_utc
                    h["estado_verificacion"] = estado_ver
            _guardar_registro_copias(config, reg)
        except (ErrorCustodia, OSError):
            pass

    return res


def consultar_inventario_copias(
    config: ConfigCustodia,
    *,
    ruta_paquete: str | Path | None = None,
    ruta_clave_copia: str | Path | None = None,
) -> dict[str, Any]:
    """Lista copias completas (.tfgbkp), copias E1 (.sqlite), última verificada y errores pendientes."""
    reg = _leer_registro_copias(config)
    copias_completas: list[dict[str, Any]] = []
    copias_e1: list[dict[str, Any]] = []

    if config.dir_copias.is_dir():
        for p in sorted(config.dir_copias.iterdir()):
            if not p.is_file() or p.is_symlink() or p.is_junction():
                continue
            if p.suffix.casefold() == EXTENSION_COPIA_COMPLETA:
                entry: dict[str, Any] = {
                    "nombre": p.name,
                    "archivo": str(p),
                    "tipo_copia": TIPO_COPIA_COMPLETA,
                    "tamano_bytes": p.stat().st_size,
                }
                try:
                    hdr = leer_cabecera_copia_completa(p)
                    entry.update({
                        "cabecera_valida": True,
                        "formato_version": hdr.get("formato_version"),
                        "fecha_utc": hdr.get("fecha_utc"),
                        "entorno": hdr.get("entorno"),
                        "instancia_id": hdr.get("instancia_id"),
                        "algoritmo": hdr.get("algoritmo"),
                    })
                except ErrorCustodia as err:
                    entry["cabecera_valida"] = False
                    entry["error_cabecera"] = str(err)
                copias_completas.append(entry)
            elif p.suffix.casefold() == ".sqlite":
                copias_e1.append({
                    "nombre": p.name,
                    "archivo": str(p),
                    "tipo_copia": "SOLO_BASE_PRINCIPAL_E1",
                    "tiene_firma_mac": Path(str(p) + ".mac").is_file(),
                    "tamano_bytes": p.stat().st_size,
                    "alcance_limitado": "Solo base principal E1 (no incluye diario ni informes E2).",
                })

    detalle_paquete = None
    if ruta_paquete is not None and ruta_clave_copia is not None:
        detalle_paquete = verificar_copia_completa(config, ruta_paquete, ruta_clave_copia)

    errores_pendientes = [
        e for e in reg.get("errores_recuperacion_pendientes", []) if e.get("estado") == "PENDIENTE"
    ]
    return {
        "entorno": config.entorno,
        "instancia_id": config.instancia_id,
        "dir_copias": str(config.dir_copias),
        "copias_completas_count": len(copias_completas),
        "copias_completas": copias_completas,
        "copias_e1_limitadas_count": len(copias_e1),
        "copias_e1_limitadas": copias_e1,
        "ultima_copia_creada": reg.get("ultima_copia_creada"),
        "ultima_copia_verificada": reg.get("ultima_copia_verificada"),
        "errores_recuperacion_pendientes_count": len(errores_pendientes),
        "errores_recuperacion_pendientes": errores_pendientes,
        "detalle_verificacion": detalle_paquete,
    }


# ---------------------------------------------------------------------------
# 8. Simulación y restauración integral (en alojamiento actual o reconstrucción total)
# ---------------------------------------------------------------------------


def _validar_raiz_destino_restauracion(
    raiz_destino: str | Path,
    *,
    config_origen: ConfigCustodia | None,
    config_respaldada: ConfigCustodia,
    archivo_clave_hmac: Path | None,
) -> Path:
    """Garantiza que raiz_destino sea nueva/vacía, externa y sin solape con custodia activa u OAuth."""
    raiz = validar_ruta_externa_segura(raiz_destino, es_directorio=True)
    if raiz.exists():
        _exigir(raiz.is_dir(), "raiz_destino existe y no es un directorio")
        _exigir(not any(raiz.iterdir()), "raiz_destino debe estar vacío para evitar sobrescrituras")

    prohibidos: list[tuple[str, Path]] = []
    if config_origen is not None:
        prohibidos.extend(config_origen.carpetas_sensibles_diagnostico())
    prohibidos.extend(config_respaldada.directorios_oauth())
    if archivo_clave_hmac is not None:
        prohibidos.append(("archivo_clave_hmac", archivo_clave_hmac.parent))

    for nombre, carpeta in prohibidos:
        _exigir(
            raiz != carpeta and not raiz.is_relative_to(carpeta) and not carpeta.is_relative_to(raiz),
            f"raiz_destino no puede solaparse ni anidarse con '{nombre}'",
        )
    return raiz


def _construir_config_restaurada(
    cfg_base_respaldada: ConfigCustodia,
    raiz_destino: Path,
    *,
    diario_final: Path,
    archivo_clave_hmac: Path | None,
    ruta_manifiesto_final: Path | None,
) -> ConfigCustodia:
    suf = "test" if cfg_base_respaldada.entorno == ENTORNO_TEST else "preprod"
    return ConfigCustodia(
        entorno=cfg_base_respaldada.entorno,
        instancia_id=cfg_base_respaldada.instancia_id,
        version_contrato=cfg_base_respaldada.version_contrato,
        descripcion=cfg_base_respaldada.descripcion,
        base=raiz_destino / "base" / f"custodia_{suf}.sqlite",
        diario=diario_final,
        informes=raiz_destino / "informes" / f"informes_{suf}.sqlite",
        archivo_clave=archivo_clave_hmac,
        dir_copias=raiz_destino / "copias",
        dir_lotes=raiz_destino / "lotes",
        dir_exportaciones=raiz_destino / "exportaciones",
        dir_temporales=(raiz_destino / "temporales")
        if (cfg_base_respaldada.dir_temporales is not None or cfg_base_respaldada.entorno == ENTORNO_PREPRODUCCION)
        else None,
        zona_horaria=cfg_base_respaldada.zona_horaria,
        version_aviso_defecto=cfg_base_respaldada.version_aviso_defecto,
        google_form_id=cfg_base_respaldada.google_form_id,
        google_form_url=cfg_base_respaldada.google_form_url,
        google_ruta_credenciales=cfg_base_respaldada.google_ruta_credenciales,
        google_ruta_token=cfg_base_respaldada.google_ruta_token,
        google_ruta_manifiesto=ruta_manifiesto_final,
        google_retencion_lote_horas=cfg_base_respaldada.google_retencion_lote_horas,
        google_project_id=cfg_base_respaldada.google_project_id,
        google_cuenta_autorizada_esperada=cfg_base_respaldada.google_cuenta_autorizada_esperada,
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
    """Simula íntegramente la restauración sin crear archivos en destino ni activar generaciones."""
    ver = verificar_copia_completa(
        config,
        ruta_paquete,
        ruta_clave_copia,
        archivo_clave_hmac=archivo_clave_hmac,
        diario_referencia=diario_referencia,
        estado_proteccion_cifrado=estado_proteccion_cifrado,
        testigo_proteccion=testigo_proteccion,
    )
    cfg_resp = ConfigCustodia.from_dict(ver["configuracion_respaldada"])
    validar_entorno_operativo(cfg_resp.entorno)

    clave_hmac_path = (
        Path(archivo_clave_hmac).resolve()
        if archivo_clave_hmac is not None
        else (config.archivo_clave if config is not None else cfg_resp.archivo_clave)
    )
    raiz = _validar_raiz_destino_restauracion(
        raiz_destino,
        config_origen=config,
        config_respaldada=cfg_resp,
        archivo_clave_hmac=clave_hmac_path,
    )

    suf = "test" if cfg_resp.entorno == ENTORNO_TEST else "preprod"
    original_disponible = (
        config is not None and (config.diario.is_file() or config.base.is_file())
    )
    motivos_bloqueo = list(ver["motivos_bloqueo"])
    if reconstruir_alojamiento_nuevo and original_disponible:
        if not transferir_desde_original:
            motivos_bloqueo.append(
                "El alojamiento original sigue disponible y activo; no se permite reconstruir un "
                "segundo alojamiento paralelo que dejaría dos instancias operativas. Utilice "
                "restauración sobre el diario vigente o solicite explícitamente transferencia "
                "controlada de generación (transferir_desde_original=True / --transferir-generacion)."
            )
            diario_final = raiz / "diario" / (
                "diario_proteccion.sqlite" if cfg_resp.entorno == ENTORNO_TEST else f"diario_proteccion_{suf}.sqlite"
            )
            modo_restauracion = "RECONSTRUCCION_BLOQUEADA_ORIGINAL_ACTIVO"
        else:
            if not config.diario.is_file():
                motivos_bloqueo.append(
                    "La transferencia controlada requiere acceso al diario vigente original para desactivar la generación anterior."
                )
            diario_final = raiz / "diario" / (
                "diario_proteccion.sqlite" if cfg_resp.entorno == ENTORNO_TEST else f"diario_proteccion_{suf}.sqlite"
            )
            modo_restauracion = "TRANSFERENCIA_CONTROLADA_ALOJAMIENTO_NUEVO"
    elif not original_disponible:
        diario_final = raiz / "diario" / (
            "diario_proteccion.sqlite" if cfg_resp.entorno == ENTORNO_TEST else f"diario_proteccion_{suf}.sqlite"
        )
        modo_restauracion = "RECONSTRUCCION_BLOQUEADA_SIN_AUTORIDAD_VIGENTE"
    else:
        assert config is not None
        diario_final = config.diario
        modo_restauracion = "RESTAURACION_SOBRE_DIARIO_VIGENTE"

    ruta_man_final = (
        raiz / "manifiestos" / "manifiesto_restaurado.json"
        if ver["incluye_manifiesto"]
        else cfg_resp.google_ruta_manifiesto
    )
    nueva_cfg = _construir_config_restaurada(
        cfg_resp,
        raiz,
        diario_final=diario_final,
        archivo_clave_hmac=clave_hmac_path,
        ruta_manifiesto_final=ruta_man_final,
    )
    ruta_cfg_prop = (
        Path(ruta_config_salida)
        if ruta_config_salida is not None
        else (
            raiz / (
                "config_custodia_test.json"
                if cfg_resp.entorno == ENTORNO_TEST
                else "config_custodia_preproduccion.json"
            )
        )
    )
    validar_destino_configuracion(nueva_cfg, ruta_cfg_prop, sobrescribir=sobrescribir_config)
    if config is not None and sobrescribir_config:
        validar_destino_configuracion(config, ruta_cfg_prop, sobrescribir=True)

    compatible_sim = ver["compatible_restauracion"] and len(motivos_bloqueo) == 0
    return {
        "simulacion": True,
        "cambios_aplicados": False,
        "modo_restauracion": modo_restauracion,
        "estado_simulacion": "APTA_PARA_RESTAURAR" if compatible_sim else "BLOQUEADA",
        "compatible_restauracion": compatible_sim,
        "motivos_bloqueo": motivos_bloqueo,
        "verificacion": ver,
        "eventos_proteccion_a_reaplicar": ver["eventos_proteccion_posteriores_count"],
        "config_propuesta": nueva_cfg.to_dict(),
        "ruta_config_propuesta": str(ruta_cfg_prop.resolve()),
        "nota_oauth": (
            "Toda la configuración de Google Forms se conserva. Los tokens OAuth excluidos "
            "requieren reautorización ('gestor google autorizar') tras activar la instancia restaurada."
        ),
    }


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
    hook_pre_activacion: Callable[[Path], None] | None = None,
    hook_guardar_config: Callable[[ConfigCustodia, Path], Path] | None = None,
) -> dict[str, Any]:
    """Restaura íntegramente una copia completa cifrada hacia un destino nuevo, aislado y protegido.

    Reglas P3-B.1:
    - El diario vigente es siempre la autoridad cuando existe; ningún diario externo antiguo puede sustituirlo.
    - P3-B.2: un estado .tfgprot y su testigo autenticados no prueban actualidad. Sin diario vigente
      la activación queda bloqueada (use `inspeccionar_copia_aislada`), hasta contar con autoridad antirretroceso.
    - No permite crear dos instancias operativas paralelas: si el original sigue disponible, exige
      restauración sobre diario vigente o transferencia controlada explícita (`transferir_desde_original=True`)
      que desactiva realmente la generación original antes de completar el traslado.
    - Nunca afirma que una base anterior fue desactivada si el host original no estuvo accesible.
    """
    _exigir(confirmada, "La restauración completa requiere confirmación explícita")
    paq = _ruta(ruta_paquete, existente=True)
    clave_hmac_path = (
        Path(archivo_clave_hmac).resolve()
        if archivo_clave_hmac is not None
        else (config.archivo_clave if config is not None else None)
    )
    clave_hmac = _clave(clave_hmac_path, (paq,))
    _, clave_copia, _ = validar_clave_copia_externa(
        ruta_clave_copia,
        config=config,
        ruta_paquete=paq,
        clave_hmac_bytes=clave_hmac,
    )

    dir_staging: Path | None = None
    raiz_creada_por_nosotros = False
    directorios_preparados = False
    activacion_confirmada = False
    try:
        dir_staging = _crear_dir_staging_temporal(config, raiz_respaldo=paq.parent)
        ver, extraidos, diario_fuente_efectiva = _verificar_copia_en_staging(
            ruta_paquete=paq,
            clave_copia=clave_copia,
            clave_hmac=clave_hmac,
            dir_staging=dir_staging,
            config_objetivo=config,
            diario_referencia=Path(diario_referencia) if diario_referencia is not None else None,
            estado_proteccion_cifrado=(
                Path(estado_proteccion_cifrado) if estado_proteccion_cifrado is not None else None
            ),
            testigo_proteccion=Path(testigo_proteccion) if testigo_proteccion is not None else None,
        )
        if not ver["compatible_restauracion"]:
            raise ErrorCustodia("Restauración completa bloqueada: " + " ".join(ver["motivos_bloqueo"]))
        _exigir(
            diario_fuente_efectiva is not None and diario_fuente_efectiva.is_file(),
            "No se acreditó una fuente válida de diario de protección para restaurar",
        )

        cfg_resp = ConfigCustodia.from_dict(ver["configuracion_respaldada"])
        validar_entorno_operativo(cfg_resp.entorno)

        raiz = _validar_raiz_destino_restauracion(
            raiz_destino,
            config_origen=config,
            config_respaldada=cfg_resp,
            archivo_clave_hmac=clave_hmac_path,
        )
        suf = "test" if cfg_resp.entorno == ENTORNO_TEST else "preprod"

        original_disponible = (
            config is not None and (config.diario.is_file() or config.base.is_file())
        )
        if reconstruir_alojamiento_nuevo and original_disponible:
            _exigir(
                transferir_desde_original,
                "El alojamiento original sigue disponible y activo; reconstruir un nuevo alojamiento "
                "paralelo dejaría dos instancias operativas. Utilice restauración sobre el diario vigente "
                "o solicite explícitamente transferencia controlada (transferir_desde_original=True / --transferir-generacion).",
            )
            _exigir(
                config is not None and config.diario.is_file(),
                "La transferencia controlada requiere el diario vigente original para desactivar la instancia anterior",
            )
            diario_final = raiz / "diario" / (
                "diario_proteccion.sqlite" if cfg_resp.entorno == ENTORNO_TEST else f"diario_proteccion_{suf}.sqlite"
            )
            modo_restauracion = "TRANSFERENCIA_CONTROLADA_ALOJAMIENTO_NUEVO"
        elif not original_disponible:
            raise ErrorCustodia("Reconstrucción bloqueada: no existe autoridad vigente del diario original")
        else:
            assert config is not None
            diario_final = config.diario
            modo_restauracion = "RESTAURACION_SOBRE_DIARIO_VIGENTE"

        ruta_man_final = (
            raiz / "manifiestos" / "manifiesto_restaurado.json"
            if ver["incluye_manifiesto"]
            else cfg_resp.google_ruta_manifiesto
        )
        nueva_cfg = _construir_config_restaurada(
            cfg_resp,
            raiz,
            diario_final=diario_final,
            archivo_clave_hmac=clave_hmac_path,
            ruta_manifiesto_final=ruta_man_final,
        )
        ruta_cfg_destino = (
            Path(ruta_config_salida)
            if ruta_config_salida is not None
            else (
                raiz / (
                    "config_custodia_test.json"
                    if cfg_resp.entorno == ENTORNO_TEST
                    else "config_custodia_preproduccion.json"
                )
            )
        )
        ruta_cfg_validada = validar_destino_configuracion(
            nueva_cfg,
            ruta_cfg_destino,
            sobrescribir=sobrescribir_config,
        )
        if config is not None and sobrescribir_config:
            validar_destino_configuracion(config, ruta_cfg_validada, sobrescribir=True)

        # Preparar directorios nuevos aislados (solo tras superar todas las validaciones de destino)
        raiz_existia = raiz.exists()
        raiz_creada_por_nosotros = not raiz_existia
        nueva_cfg.preparar_directorios()
        directorios_preparados = True

        # Copiar componentes auxiliares (manifiesto e informes E2)
        if ver["incluye_manifiesto"] and ruta_man_final is not None:
            escribir_archivo_privado(
                ruta_man_final,
                extraidos["componentes/manifiesto.json"].read_bytes(),
                sobrescribir=False,
            )

        archivo_informes_para_tx: Path | None = None
        if ver["incluye_e2"]:
            escribir_archivo_privado(
                nueva_cfg.informes,
                extraidos["componentes/informes.sqlite"].read_bytes(),
                sobrescribir=False,
            )
            archivo_informes_para_tx = nueva_cfg.informes

        # En reconstrucción tras pérdida total (sin host original), copiar el diario acreditado al destino nuevo
        if modo_restauracion == "RECONSTRUCCION_DESASTRE_ALOJAMIENTO_NUEVO":
            _copiar_sqlite_en_linea(diario_fuente_efectiva, diario_final)

        # Generar firma .mac temporal en staging para el arranque transaccional de Custodia.restaurar
        st_base = extraidos["componentes/base.sqlite"]
        st_base_mac = Path(str(st_base) + ".mac")
        escribir_archivo_privado(st_base_mac, _firma_copia(clave_hmac, st_base), sobrescribir=False)

        if hook_pre_activacion is not None:
            hook_pre_activacion(raiz)

        # Último control antes de avanzar la generación del diario.
        ntfs.comprobar_perfil(nueva_cfg)
        ntfs.exigir(raiz, arbol=True)
        if ruta_cfg_validada.parent.exists():
            ntfs.exigir(ruta_cfg_validada.parent)

        # Activación atómica según el modo:
        # - En TRANSFERENCIA_CONTROLADA_ALOJAMIENTO_NUEVO, activamos primero sobre el `config.diario`
        #   original para avanzar su generación y desactivar irreversiblemente `config.base`; luego
        #   trasladamos ese diario ya avanzado a `diario_final` y comprobamos la desactivación real.
        diario_para_activacion = (
            config.diario
            if modo_restauracion in ("RESTAURACION_SOBRE_DIARIO_VIGENTE", "TRANSFERENCIA_CONTROLADA_ALOJAMIENTO_NUEVO")
            else diario_final
        )
        with Custodia.restaurar(
            st_base,
            nueva_cfg.base,
            diario_para_activacion,
            archivo_clave=clave_hmac_path,
            archivo_informes=archivo_informes_para_tx,
            vinculo_entorno=(nueva_cfg.entorno, nueva_cfg.instancia_id, nueva_cfg.version_contrato),
        ) as ses_rest:
            activacion_confirmada = True
            from . import consultas

            estado_rest = consultas.estado_sesion(ses_rest)
            panel_rest = consultas.panel_seguimiento(ses_rest)

        if modo_restauracion == "TRANSFERENCIA_CONTROLADA_ALOJAMIENTO_NUEVO":
            assert config is not None
            _copiar_sqlite_en_linea(config.diario, diario_final)
            # Comprobar que la base original (si existe) quedó REALMENTE desactivada y la nueva abre limpia
            if config.base.is_file():
                base_orig_sigue_abriendo = False
                try:
                    with Custodia.abrir(config.base, config.diario, archivo_clave=clave_hmac_path):
                        base_orig_sigue_abriendo = True
                except ErrorCustodia:
                    base_orig_sigue_abriendo = False
                _exigir(
                    not base_orig_sigue_abriendo,
                    "Error crítico: la generación original no quedó desactivada tras la transferencia",
                )
            with Custodia.abrir(nueva_cfg.base, diario_final, archivo_clave=clave_hmac_path) as ses_verif_tr:
                estado_rest = consultas.estado_sesion(ses_verif_tr)
                panel_rest = consultas.panel_seguimiento(ses_verif_tr)
            generacion_anterior_desactivada = True
            estado_generacion_anterior = "DESACTIVADA_EN_TRANSFERENCIA_CONTROLADA"
        elif modo_restauracion == "RESTAURACION_SOBRE_DIARIO_VIGENTE":
            generacion_anterior_desactivada = True
            estado_generacion_anterior = "DESACTIVADA_CONFIRMADA"
        else:
            # En desastre con pérdida del host original nunca afirmamos haber desactivado un soporte ausente.
            generacion_anterior_desactivada = False
            estado_generacion_anterior = "NO_VERIFICABLE_HOST_ORIGINAL_AUSENTE"

        # Guardar archivo JSON de configuración (con recuperación explícita ante fallo post-commit)
        config_actualizada: str | None = None
        config_pendiente = False
        ruta_config_pendiente: str | None = None
        motivo_config_pendiente: str | None = None
        recuperacion_configuracion: dict[str, Any] | None = None

        guardar_fn = hook_guardar_config or (
            lambda c, p: guardar_configuracion(c, p, sobrescribir=sobrescribir_config)
        )
        try:
            config_actualizada = str(guardar_fn(nueva_cfg, ruta_cfg_validada))
        except (ErrorCustodia, OSError):
            config_pendiente = True
            ruta_config_pendiente = str(ruta_cfg_validada)
            nota_gen = (
                "la generación anterior quedó desactivada"
                if generacion_anterior_desactivada
                else "la generación anterior no pudo desactivarse localmente porque el host original no estaba disponible"
            )
            motivo_config_pendiente = (
                f"La activación SQLite de la copia completa YA se confirmó (nueva generación activa y {nota_gen}), "
                "pero falló la escritura del archivo JSON de configuración."
            )
            cmd_rec = (
                f'python -m tfg.custodia.gestor copia recuperar-config '
                f'--config "<config_referencia.json>" '
                f'--base-activa "{nueva_cfg.base}" '
                f'--raiz-restaurada "{raiz}" '
                f'--diario-activo "{diario_final}" '
                f'--config-salida "{ruta_config_pendiente}" --confirmar'
            )
            recuperacion_configuracion = {
                "base_activa_confirmada": str(nueva_cfg.base),
                "diario_activo": str(diario_final),
                "informes_activos": str(nueva_cfg.informes) if ver["incluye_e2"] else None,
                "raiz_restaurada": str(raiz),
                "ruta_config_pendiente": ruta_config_pendiente,
                "opcion_menu": "Opción 10 -> d (Recuperar archivo JSON de configuración)",
                "comando_cli": cmd_rec,
            }
            if config is not None:
                registrar_error_recuperacion_pendiente(
                    config,
                    base_activa=str(nueva_cfg.base),
                    diario_activo=str(diario_final),
                    ruta_config_pendiente=ruta_config_pendiente,
                    motivo=motivo_config_pendiente,
                    comando_recuperacion=cmd_rec,
                )
            registrar_error_recuperacion_pendiente(
                nueva_cfg,
                base_activa=str(nueva_cfg.base),
                diario_activo=str(diario_final),
                ruta_config_pendiente=ruta_config_pendiente,
                motivo=motivo_config_pendiente,
                comando_recuperacion=cmd_rec,
            )

        estado_final = "RESTAURADA_CONFIG_PENDIENTE" if config_pendiente else "RESTAURADA_COMPLETA"
        if config_pendiente:
            aviso = (
                f"ACTIVACIÓN CONFIRMADA CON CONFIGURACIÓN PENDIENTE: la instancia ACTIVA ahora es "
                f"'{nueva_cfg.base}' (diario '{diario_final}'; estado generación anterior: "
                f"{estado_generacion_anterior}), pero falló el guardado de '{ruta_config_pendiente}'. "
                f"Utilice 'copia recuperar-config' o recuperar_configuracion_restaurada."
            )
        elif not generacion_anterior_desactivada:
            aviso = (
                "Reconstrucción en alojamiento nuevo completada con estado de protección acreditado. "
                "ATENCIÓN: la generación anterior no pudo desactivarse localmente porque el alojamiento "
                "original no estaba accesible; NO vuelva a poner en marcha el soporte original si reaparece. "
                "Vuelva a autorizar el token OAuth ('gestor google autorizar') en el nuevo equipo."
            )
        else:
            aviso = (
                "Restauración completa cifrada P3-B finalizada con éxito. La generación anterior quedó "
                "desactivada de forma verificada, todos los bloqueos y retiradas posteriores del diario "
                "han quedado aplicados y la configuración Google Forms se ha conservado."
            )

        return {
            "restaurada": True,
            "estado_restauracion": estado_final,
            "modo_restauracion": modo_restauracion,
            "archivo_copia": str(paq),
            "base_activa": str(nueva_cfg.base),
            "diario_activo": str(diario_final),
            "informes_activos": str(nueva_cfg.informes) if ver["incluye_e2"] else None,
            "manifiesto_restaurado": str(ruta_man_final) if ver["incluye_manifiesto"] and ruta_man_final else None,
            "generacion_anterior_desactivada": generacion_anterior_desactivada,
            "estado_generacion_anterior": estado_generacion_anterior,
            "origen_diario_acreditado": ver["origen_diario_acreditado"],
            "eventos_proteccion_reaplicados": ver["eventos_proteccion_posteriores_count"],
            "retiradas_vigentes": panel_rest["retiradas_total"],
            "episodios_retirados": panel_rest["episodios_retirados"],
            "invitaciones_revocadas": panel_rest["invitaciones_revocadas"],
            "estado_tras_restauracion": estado_rest,
            "config_actualizada": config_actualizada,
            "config_pendiente": config_pendiente,
            "ruta_config_pendiente": ruta_config_pendiente,
            "motivo_config_pendiente": motivo_config_pendiente,
            "recuperacion_configuracion": recuperacion_configuracion,
            "nueva_config": nueva_cfg.to_dict(),
            "aviso": aviso,
        }
    except BaseException:
        # Si el fallo ocurrió DESPUÉS de preparar el destino nuevo pero ANTES de activar la nueva generación,
        # limpiar únicamente lo que creamos nosotros (nunca tocar un destino rechazado en validación).
        if directorios_preparados and not activacion_confirmada:
            try:
                raiz_p = Path(raiz_destino).resolve()
                if raiz_creada_por_nosotros and raiz_p.exists():
                    shutil.rmtree(raiz_p, ignore_errors=True)
                elif raiz_p.is_dir():
                    for sub in ("base", "diario", "informes", "copias", "lotes", "exportaciones", "temporales", "manifiestos"):
                        sub_p = raiz_p / sub
                        if sub_p.exists():
                            shutil.rmtree(sub_p, ignore_errors=True)
            except OSError:
                pass
        raise
    finally:
        _limpiar_dir_staging(dir_staging)
