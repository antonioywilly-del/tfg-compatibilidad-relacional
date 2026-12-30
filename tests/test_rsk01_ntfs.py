"""Regresiones de propiedad y acceso. Sin perfiles externos ni permisos de administrador."""
import json
import os
from pathlib import Path
import socket
from types import SimpleNamespace

import pytest

from tfg.custodia import config, gestor, ntfs, seguridad, servicios
from tests.test_p3d_preflight import instancia, poblar


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def prohibida(*args, **kwargs):
        pytest.fail("Red inesperada")
    monkeypatch.setattr(socket.socket, "connect", prohibida)
    monkeypatch.setattr(socket, "getaddrinfo", prohibida)


@pytest.mark.parametrize("token", [(True, True, False), (False, False, False), (False, True, True)])
def test_bloqueo_antes_del_init(token, tmp_path, monkeypatch, capsys):
    destino = tmp_path / "sin_crear"
    monkeypatch.setattr(ntfs, "operador", lambda: ntfs._validar_identidad(*token))
    assert gestor.main(["init", "--raiz", str(destino), "--generar-clave"]) == 1
    msg = capsys.readouterr().err
    assert "RSK-01" in msg and str(destino) not in msg
    assert not destino.exists()


@pytest.mark.parametrize("cambio", [
    {"propietario_estado": "ADMINISTRATORS"}, {"propietario_estado": "SYSTEM"},
    {"verificable": False}, {"dacl_nula": True}, {"acceso_no_autorizado": True},
    {"veredicto": "BLOQUEADO"}, {"veredicto": "NO_VERIFICABLE"},
])
def test_bloqueo_derivado_profundo(tmp_path, monkeypatch, cambio):
    p = tmp_path / "control" / "resumen.json"
    p.parent.mkdir()
    p.write_bytes(b"anterior")
    llamadas = []
    def sonda(x, **kw):
        llamadas.append(x)
        base = dict(propietario_estado="PROPIETARIO_ACTUAL", verificable=True,
                    dacl_nula=False, acceso_no_autorizado=False, veredicto="APTO")
        return {**base, **cambio} if x == p else base
    monkeypatch.setattr(ntfs, "os", SimpleNamespace(name="nt"))
    monkeypatch.setattr(ntfs, "operador", lambda: None)
    monkeypatch.setattr(ntfs, "_es_reparse", lambda st: False)
    monkeypatch.setattr(ntfs, "_ubicacion", lambda x: None)
    monkeypatch.setattr(seguridad, "sonda_acl_sistema", sonda)
    with pytest.raises(ntfs.BloqueoNTFS) as err:
        ntfs.exigir(tmp_path, arbol=True)
    assert p in llamadas and str(p) not in str(err.value)
    assert p.read_bytes() == b"anterior"


def test_no_sustituir_config_insegura(tmp_path, monkeypatch):
    destino = tmp_path / "perfil.json"
    destino.write_bytes(b"anterior")
    original = ntfs.exigir
    def control(p, **kw):
        if p == destino:
            raise ntfs.BloqueoNTFS("RSK-01")
        original(p, **kw)
    monkeypatch.setattr(ntfs, "exigir", control)
    with pytest.raises(ntfs.BloqueoNTFS):
        config.escribir_archivo_privado(destino, b"cambio", sobrescribir=True)
    assert destino.read_bytes() == b"anterior"
    assert list(tmp_path.iterdir()) == [destino]


def test_fallo_e2_y_e3_reanudables(tmp_path, monkeypatch):
    c, _, api, ids = instancia(tmp_path)
    original = ntfs.exigir
    lote = c.dir_lotes / "ensayo.json"
    with servicios.abrir_custodia(c) as s:
        poblar(s, c, api, ids)
        def control(p, **kw):
            if Path(p).name == fallo:
                raise ntfs.BloqueoNTFS("RSK-01")
            original(p, **kw)
        fallo = c.informes.name
        monkeypatch.setattr(ntfs, "exigir", control)
        with pytest.raises(servicios.ErrorCustodia):
            servicios.sincronizar_google_forms_test(s, c, http_fn=api)
        assert not c.informes.exists()
        fallo = "resumen.json"
        servicios.sincronizar_google_forms_test(s, c, guardar_lote=lote, http_fn=api)
        with pytest.raises(ntfs.BloqueoNTFS):
            servicios.procesar_y_exportar_test(s, c, lote, nombre_salida="primera")
        assert not list(c.dir_exportaciones.iterdir())
        fallo = None
        resultado = servicios.procesar_y_exportar_test(s, c, lote, nombre_salida="segunda")
        assert resultado["vigente"] and resultado["resumen_control"]["n"] == 6
        clave = tmp_path / "separada" / "clave.key"
        servicios.generar_clave_copia_completa(clave, config=c)
        previa = clave.read_bytes()
        fallo = c.informes.name
        with pytest.raises(servicios.ErrorCustodia):
            servicios.crear_copia_completa(s, c, clave)
        assert not list(c.dir_copias.glob("*.tfgbkp"))
        fallo = None
        paquete = servicios.crear_copia_completa(s, c, clave)["archivo_copia"]
        assert servicios.verificar_copia_completa(c, paquete, clave)["compatible_restauracion"]
        assert clave.read_bytes() == previa


def test_gestor_demo_y_arbol(tmp_path, capsys):
    raiz = tmp_path / "solo_ficticio"
    assert gestor.main(["demo", "--raiz", str(raiz), "--json"]) == 0
    r = json.loads(capsys.readouterr().out)
    assert r["demo_ok"] and r["restauracion_conserva_retirada"]
    assert r["vigente_antes_retirada"] and not r["vigente_despues_retirada"]
    assert r["recepcion_segunda"]["altas"] == 0
    assert list(raiz.rglob("resumen.json"))
    ntfs.exigir(raiz, arbol=True)


@pytest.mark.skipif(os.name != "nt", reason="Requiere token Windows y NTFS local")
def test_windows_real_herencia_privada_y_enlace(tmp_path):
    ntfs.operador()
    raiz = config.crear_directorio_privado(tmp_path / "privado")
    # mkdir ordinario comprueba que los hijos heredan incluso sin modo especial de Python.
    hija = raiz / "hija"
    hija.mkdir()
    archivo = hija / "ficticio.txt"
    archivo.write_bytes(b"TEST")
    for p in (raiz, hija, archivo):
        r = seguridad.sonda_acl_sistema(p)
        assert r["propietario_estado"] == "PROPIETARIO_ACTUAL"
        assert r["permisos_usuario_actual"] == "LECTURA_ESCRITURA"
        assert r["veredicto"] == "APTO" and not r["acceso_no_autorizado"]
        assert r["herencia_bloqueada"] == (p == raiz)
    ntfs.exigir(raiz, arbol=True)
    (hija / "alias").hardlink_to(archivo)
    with pytest.raises(ntfs.BloqueoNTFS):
        ntfs.exigir(raiz, arbol=True)


@pytest.mark.skipif(os.name != "nt", reason="Requiere Windows y NTFS")
def test_windows_carpeta_sin_herencia_bloqueada(tmp_path):
    """Crear un objeto negativo nuevo sin tocar ACL de objetos previos."""
    import ctypes as ct
    from ctypes import wintypes as w
    ntfs.operador()
    carpeta = tmp_path / "sin_herencia"
    sid = seguridad._sid_usuario_actual_windows()
    assert sid
    class SA(ct.Structure):
        _fields_ = [("size", w.DWORD), ("sd", ct.c_void_p), ("inherit", w.BOOL)]
    a, k = ntfs._api()
    sd = ct.c_void_p()
    assert a.ConvertStringSecurityDescriptorToSecurityDescriptorW(
        f"O:{sid}D:P(A;;FA;;;{sid})", 1, ct.byref(sd), None)
    try:
        sa = SA(ct.sizeof(SA), sd, False)
        assert k.CreateDirectoryW(str(carpeta), ct.byref(sa))
    finally:
        k.LocalFree(sd)
    assert seguridad.sonda_acl_sistema(carpeta)["veredicto"] == "BLOQUEADO"
    with pytest.raises(ntfs.BloqueoNTFS):
        config.generar_clave_archivo(carpeta / "no_crear.key")
    assert not list(carpeta.iterdir())
    assert seguridad.sonda_acl_sistema(carpeta)["veredicto"] == "BLOQUEADO"
