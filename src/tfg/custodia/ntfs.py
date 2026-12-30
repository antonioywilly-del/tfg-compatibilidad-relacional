"""RSK-01. Controles locales sin reparación de objetos existentes ni registro de rutas."""
from __future__ import annotations

import ctypes as ct
from ctypes import wintypes as w
from contextlib import contextmanager
import os
from pathlib import Path
import stat

from .store import ErrorCustodia


class BloqueoNTFS(ErrorCustodia):
    pass


def _fallo(codigo):
    raise BloqueoNTFS(f"RSK-01 {codigo}. Detener la fase. Revisar cuenta normal, propietario y ACL. "
                      "Conservar la generación y los artefactos existentes.") from None


def _api():
    a = ct.WinDLL("advapi32", use_last_error=True)
    k = ct.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = k.GetCurrentThread.restype = w.HANDLE
    k.CloseHandle.argtypes = [w.HANDLE]
    k.LocalFree.argtypes = [ct.c_void_p]
    return a, k


@contextmanager
def _token():
    a, k = _api()
    h = w.HANDLE()
    # No aceptar que el hilo opere bajo una identidad distinta.
    if a.OpenThreadToken(w.HANDLE(k.GetCurrentThread()), 8, True, ct.byref(h)):
        k.CloseHandle(h)
        _fallo("HILO")
    if ct.get_last_error() != 1008:  # ERROR_NO_TOKEN
        _fallo("TOKEN")
    if not a.OpenProcessToken(w.HANDLE(k.GetCurrentProcess()), 8 | 2, ct.byref(h)):
        _fallo("TOKEN")
    try:
        yield a, k, h
    finally:
        k.CloseHandle(h)


def _validar_identidad(elevado, coincide, servicio):
    if elevado:
        _fallo("ELEVACION")
    if not coincide or servicio:
        _fallo("PROPIETARIO_PREDETERMINADO")


def operador():
    if os.name != "nt":
        return
    try:
        with _token() as (a, k, token):
            def info(clase):
                buf = ct.create_string_buffer(ct.sizeof(w.DWORD) if clase == 20 else 1024)
                n = w.DWORD()
                if not a.GetTokenInformation(token, clase, buf, len(buf), ct.byref(n)):
                    _fallo("TOKEN")
                return buf

            user, owner = info(1), info(4)  # TokenUser, TokenOwner
            sid = ct.c_void_p.from_buffer(user)
            _validar_identidad(w.DWORD.from_buffer(info(20)).value,
                               a.EqualSid(sid, ct.c_void_p.from_buffer(owner)),
                               any(a.IsWellKnownSid(sid, i) for i in (22, 23, 24)))
    except BloqueoNTFS:
        raise
    except Exception:
        _fallo("TOKEN_NO_VERIFICABLE")


def acceso_efectivo(descriptor, escritura, directorio):
    """AccessCheck usa el token con grupos, restricciones y ACE en orden real."""
    with _token() as (a, k, token):
        copia = w.HANDLE()
        if not a.DuplicateToken(token, 2, ct.byref(copia)):
            return False
        try:
            mapping = (w.DWORD * 4)(0x120089, 0x120116, 0x1200A0, 0x1F01FF)
            permisos = 0x120089 | (0x20 if directorio else 0)
            if escritura:
                permisos |= 0x120116 | (0 if directorio else 0x10000)
            privilegios = ct.create_string_buffer(4096)
            n = w.DWORD(len(privilegios))
            concedido, ok = w.DWORD(), w.BOOL()
            return bool(a.AccessCheck(descriptor, copia, permisos, ct.byref(mapping), privilegios,
                                      ct.byref(n), ct.byref(concedido), ct.byref(ok))
                        and ok.value and concedido.value & permisos == permisos)
        finally:
            k.CloseHandle(copia)


def _ubicacion(p):
    from .seguridad import sonda_volumen_sistema
    if not p.is_absolute() or '..' in p.parts or any(':' in s for s in p.parts[1:]):
        _fallo("RUTA")
    if sonda_volumen_sistema(p.anchor)["veredicto"] != "APTO":
        _fallo("VOLUMEN")
    for d in p.parents:
        if d.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            _fallo("ENLACE")


def crear_carpeta(p):
    """CreateDirectory con propietario y DACL protegida en el mismo acto. Solo para rutas nuevas."""
    from .seguridad import _sid_usuario_actual_windows
    operador()
    try:
        _ubicacion(p)
        sid = _sid_usuario_actual_windows()
        if not sid:
            _fallo("SID")
        a, k = _api()
        sd = ct.c_void_p()
        sddl = f"O:{sid}D:P(A;OICI;FA;;;{sid})"
        if not a.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, ct.byref(sd), None):
            _fallo("DESCRIPTOR")
        try:
            class Atributos(ct.Structure):
                _fields_ = [("size", w.DWORD), ("sd", ct.c_void_p), ("inherit", w.BOOL)]
            sa = Atributos(ct.sizeof(Atributos), sd, False)
            if not k.CreateDirectoryW(str(p), ct.byref(sa)):
                _fallo("CREACION")
        finally:
            k.LocalFree(sd)
        exigir(p)
    except BloqueoNTFS:
        raise
    except Exception:
        _fallo("CARPETA_NO_VERIFICABLE")


def _comprobar_resultado(r, carpeta):
    if not r["verificable"]:
        _fallo("NO_VERIFICABLE")
    if r["propietario_estado"] != "PROPIETARIO_ACTUAL":
        _fallo("PROPIETARIO")
    if r["veredicto"] != "APTO" or r["acceso_no_autorizado"] or r["dacl_nula"]:
        _fallo("ACL_CARPETA" if carpeta else "ACL_ARCHIVO")


def _es_reparse(st):
    return bool(st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def exigir(ruta, *, escritura=True, arbol=False):
    if os.name != "nt":
        return
    from .seguridad import sonda_acl_sistema
    operador()
    try:
        raiz = Path(ruta).absolute()
        _ubicacion(raiz)
        pendientes = [raiz]
        while pendientes:
            p = pendientes.pop()
            st = p.lstat()
            if _es_reparse(st):
                _fallo("ENLACE")
            carpeta = stat.S_ISDIR(st.st_mode)
            if not carpeta and (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1):
                _fallo("ARCHIVO")
            r = sonda_acl_sistema(p, requiere_escritura=escritura)
            _comprobar_resultado(r, carpeta)
            if carpeta and arbol:
                pendientes.extend(p.iterdir())
    except BloqueoNTFS:
        raise
    except Exception:
        _fallo("NO_VERIFICABLE")


def comprobar_perfil(config):
    if os.name == "nt":
        operador()
        from .store import _ROOT
        man = config.google_ruta_manifiesto
        if man and not man.is_relative_to(_ROOT / "configs") and man.exists():
            exigir(man, escritura=False)
        for nombre, carpeta in config.carpetas_sensibles_diagnostico():
            try:
                carpeta.lstat()
            except FileNotFoundError:
                continue
            except OSError:
                _fallo("NO_VERIFICABLE")
            try:
                exigir(carpeta, arbol=True, escritura=nombre not in ("clave", "google_credenciales"))
            except BloqueoNTFS as error:
                raise BloqueoNTFS(f"{nombre}. {error}") from None
