import pytest
import json
import socket

from tfg.captacion.contrato import ficticia, Simulado, URL
from tfg.captacion.registro import abrir
from tfg.captacion.demo import demo
from tfg.custodia import ErrorCustodia, operacion_test as e1, servicios as sv


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def prohibido(*args, **kwargs):
        pytest.fail("Red prohibida")
    monkeypatch.setattr(socket.socket, "connect", prohibido)
    monkeypatch.setattr(socket, "getaddrinfo", prohibido)


def test_demo(tmp_path, monkeypatch):
    mensajes = []
    enviar = Simulado.enviar

    def registrar(self, destino, tipo, cuerpo):
        mensajes.append((destino, tipo, cuerpo))
        return enviar(self, destino, tipo, cuerpo)

    monkeypatch.setattr(Simulado, "enviar", registrar)
    assert demo(tmp_path / "demo") == dict(solicitudes=6, respuestas=12, filas_f4=6,
                                          sello_verificado=True, reales=0)
    secretos = {c for _, tipo, c in mensajes if tipo in ("invitacion", "personal")}
    direcciones = {x for x, _, _ in mensajes}
    assert len(secretos) == 24 and len(direcciones) == 12
    for destino in direcciones:
        tipos = [t for x, t, _ in mensajes if x == destino]
        assert tipos == ["contacto", "personal", "enlace", "invitacion"]
    assert all((URL in cuerpo) == (tipo == "enlace") for _, tipo, cuerpo in mensajes)
    for archivo in (tmp_path / "demo").rglob("*"):
        if archivo.is_file():
            datos = archivo.read_bytes()
            assert not any(v.encode() in datos for v in secretos)
            if archivo.name != "registro.sqlite":
                assert not any(v.encode() in datos for v in direcciones)
    from tfg.compatibility.f4_hm import cargar_paquete_hm
    with abrir(tmp_path / "demo") as instancia:
        rid = instancia.panel()[0]["episodio"]
        persona = sv.listar_invitaciones(instancia.s, episodio=rid)[0]["person_id"]
        instancia.s.retirar(persona)
        assert instancia.panel()[0]["estado"] == "RETIRADA"
        with pytest.raises(ValueError, match="vigente_test=False"):
            cargar_paquete_hm(instancia.c.dir_exportaciones / "e0_test", sesion_custodia=instancia.s)


@pytest.fixture
def a(tmp_path):
    with abrir(tmp_path / "ensayo", nueva=True) as instancia:
        yield instancia


def lista(a, n=1, modos=("NUEVA", "NUEVA"), *, revisar=True):
    d = ficticia(n)
    ref = a.importar(json.dumps(d))
    for i, destino in enumerate(d["correos"], 1):
        a.verificar(ref, i, destino, a.solicitar(ref, i, destino), "CONFIRMADA")
    if revisar:
        a.revisar(ref, "HM", modos, elegible=True, identidad=True)
    return ref


def entrega(a, ref, i, tipo, rid, n=1):
    args = ref, i, tipo, ficticia(n)["correos"][i-1], rid
    a.preparar(*args)
    return a.enviar(*args)


def intento(a, tipo):
    return a.panel()[0]["personas"][0]["intento_" + tipo]


def test_contrato(a):
    d = ficticia(1)
    x, y = d["correos"]
    externo = "ficticio" + "@" + "example.org"
    for cambio in (dict(conjunta=False, correos=[]), dict(correos=[x]), dict(correos=[x, x.upper()]),
                   dict(correos=[x, "incorrecta"]), dict(correos=[x, externo]), dict(aviso="otro"),
                   dict(formulario="otro"), dict(version="otra"), dict(extra=True), dict(recibida="ayer")):
        with pytest.raises(ErrorCustodia):
            a.importar(json.dumps(d | cambio))
    with pytest.raises(ErrorCustodia):
        a.transporte.enviar(externo, "contacto", "TEST")
    ref = a.importar(json.dumps(d))
    assert a.importar(json.dumps(d, sort_keys=True)) == ref
    a.importar(json.dumps(d | dict(respuesta="2", correos=[y, x])))
    a.importar(json.dumps(d | dict(respuesta="3", correos=[x, ficticia(2)["correos"][0]])))
    a.importar(json.dumps(d | dict(conjunta=False)))
    assert [r["estado"] for r in a.panel()] == ["MODIFICADA", "DUPLICADO", "ABIERTA"]
    for caso in a.panel()[:2]:
        with pytest.raises(ErrorCustodia):
            a.solicitar(caso["ref"], 1, x)


def test_independencia(a):
    d = ficticia(1)
    ref = a.importar(json.dumps(d))
    otro = a.importar(json.dumps(ficticia(2)))
    x, y = d["correos"]
    antiguo = a.solicitar(ref, 1, x, caduca=1)
    with pytest.raises(ErrorCustodia):
        a.verificar(ref, 1, x, antiguo, "CONFIRMADA")
    previo = intento(a, "contacto")
    reto = a.solicitar(ref, 1, x, reenviar=True, anterior=previo)
    with pytest.raises(ErrorCustodia):
        a.solicitar(ref, 1, x, reenviar=True, anterior=previo)
    z = ficticia(2)["correos"][0]
    a.solicitar(otro, 1, z)
    a.solicitar(ref, 2, y)
    for args in ((ref, 1, x, antiguo), (ref, 2, y, reto), (ref, 1, y, reto), (otro, 1, z, reto)):
        with pytest.raises(ErrorCustodia):
            a.verificar(*args, "CONFIRMADA")
    a.verificar(ref, 1, x, reto, "CONFIRMADA")
    with pytest.raises(ErrorCustodia):
        a.verificar(ref, 1, x, reto, "CONFIRMADA")
    a.corregir(ref, 1)
    a.corregir(ref, 1, z)
    nuevo = a.solicitar(ref, 1, z)
    with pytest.raises(ErrorCustodia):
        a.verificar(ref, 1, z, reto, "CONFIRMADA")
    for decision in (None, "RECHAZADA"):
        if decision:
            a.verificar(ref, 1, z, nuevo, decision)
        with pytest.raises(ErrorCustodia):
            a.revisar(ref, "HM", ("NUEVA", "NUEVA"), elegible=True, identidad=True)
        with pytest.raises(ErrorCustodia):
            a.emitir(ref)
    assert not sv.listar_participantes(a.s)


def test_revision(a):
    for n in (1, 2):
        ref = lista(a, n, revisar=False)
        a.revisar(ref, "MH", ("NUEVA", "NUEVA"), elegible=n == 1, identidad=n == 2)
        with pytest.raises(ErrorCustodia):
            a.emitir(ref)
    assert not sv.listar_episodios(a.s)


def test_reconocimiento_q14(a):
    ref = lista(a)
    rid = a.emitir(ref)
    personales = {i: entrega(a, ref, i, "personal", rid) for i in (1, 2)}
    otra = lista(a, 2, ("EXISTENTE", "NUEVA"))
    a.emitir(otra, {1: personales[1]})
    repetida = lista(a, 3, ("EXISTENTE", "EXISTENTE"))
    with pytest.raises(ErrorCustodia):
        a.emitir(repetida, {1: personales[1], 2: personales[1]})
    rid2 = a.emitir(repetida, personales)
    assert len(sv.listar_participantes(a.s)) == 3
    for n, r, ep in ((1, ref, rid), (3, repetida, rid2)):
        assert a.s.estado(ep) == "REVISION_Q14"
        with pytest.raises(ErrorCustodia):
            entrega(a, r, 1, "enlace", ep, n)


def test_emision_interrumpida(tmp_path, monkeypatch):
    raiz = tmp_path / "privado"
    def fallo(*args, **kwargs):
        raise RuntimeError()
    with abrir(raiz, nueva=True) as a:
        ref = lista(a)
        for funcion in ("alta_participante", "registrar_episodio"):
            with monkeypatch.context() as m:
                m.setattr(sv, funcion, fallo)
                with pytest.raises(ErrorCustodia):
                    a.emitir(ref)
            assert not sv.listar_participantes(a.s)
        with monkeypatch.context() as m:
            m.setattr(a, "_guardar", fallo)
            with pytest.raises(ErrorCustodia):
                a.emitir(ref)
    with abrir(raiz) as a:
        rid = a.emitir(ref)
        assert a.emitir(ref) == rid
        assert len(sv.listar_participantes(a.s)) == 2 and len(sv.listar_episodios(a.s)) == 1
        destino = ficticia(1)["correos"][0]
        with pytest.raises(ErrorCustodia):
            entrega(a, ref, 1, "personal", rid)
        with pytest.raises(ErrorCustodia):
            entrega(a, ref, 1, "enlace", rid)
        a.revocar(ref, 1, destino, rid)
        with pytest.raises(ErrorCustodia):
            a.reemitir(ref, 1, destino, rid)


def test_perdida_solo_invitacion(tmp_path):
    raiz = tmp_path / "privado"
    with abrir(raiz, nueva=True) as a:
        ref = lista(a)
        rid = a.emitir(ref)
        entrega(a, ref, 1, "personal", rid)
    with abrir(raiz) as a:
        destino = ficticia(1)["correos"][0]
        antes = sv.listar_invitaciones(a.s, solo_vigentes=True)
        a.revocar(ref, 1, destino, rid)
        a.reemitir(ref, 1, destino, rid)
        with pytest.raises(ErrorCustodia):
            a.reemitir(ref, 1, destino, rid)
        despues = sv.listar_invitaciones(a.s, solo_vigentes=True)
        assert len(antes) == len(despues) == 2
        assert len({v["invitation_id"] for v in antes + despues}) == 3
        entrega(a, ref, 1, "enlace", rid)
        assert entrega(a, ref, 1, "invitacion", rid)


def test_parcial_incierto(a, monkeypatch):
    ref = lista(a)
    rid = a.emitir(ref)
    entrega(a, ref, 1, "personal", rid)
    x, y = ficticia(1)["correos"]
    with pytest.raises(ErrorCustodia):
        a.preparar(ref, 1, "enlace", y, rid)
    entrega(a, ref, 1, "enlace", rid)
    args = ref, 1, "invitacion", x, rid
    a.preparar(*args)
    with monkeypatch.context() as m:
        m.setattr(a.transporte, "enviar", lambda *args: "ERROR")
        a.enviar(*args)
    previo = intento(a, "invitacion")
    a.conciliar(ref, 1, "invitacion", "NO_ENVIADO", intento=previo)
    for punto in ("antes", "despues"):
        a.preparar(*args)
        with monkeypatch.context() as m:
            def fallo(*args):
                raise RuntimeError()
            if punto == "antes":
                m.setattr(a.transporte, "enviar", fallo)
            else:
                evento = a._evento
                m.setattr(a, "_evento", lambda *args: fallo() if args[-1] == "SIMULADO" else evento(*args))
            with pytest.raises(ErrorCustodia):
                a.enviar(*args)
        with pytest.raises(ErrorCustodia):
            a.enviar(*args)
        with pytest.raises(ErrorCustodia):
            a.revocar(ref, 1, x, rid)
        with pytest.raises(ErrorCustodia):
            a.conciliar(ref, 1, "invitacion", "NO_ENVIADO", intento=previo)
        a.conciliar(ref, 1, "invitacion", "NO_ENVIADO" if punto == "antes" else "SIMULADO",
                    intento=intento(a, "invitacion"))
    with pytest.raises(ErrorCustodia):
        a.preparar(*args)
    assert a.panel()[0]["personas"][0]["enlace"] == "SIMULADO"


def test_bloqueos(a):
    for n, causa in enumerate(("cancelar", "retirar", "incidencia", "revocar"), 1):
        ref = lista(a, n)
        rid = a.emitir(ref)
        entrega(a, ref, 1, "personal", rid, n)
        args = ref, 1, "enlace", ficticia(n)["correos"][0], rid
        a.preparar(*args)
        inv = sv.listar_invitaciones(a.s, episodio=rid)[0]
        if causa == "cancelar":
            a.finalizar(ref, cancelar=True)
            assert not sv.listar_invitaciones(a.s, episodio=rid, solo_vigentes=True)
        elif causa == "retirar":
            wid = a.s.retirar(inv["person_id"])
            estado = sv.consultar_estado_retirada_p3c(a.s, wid)
            assert "E0_REGISTRO" in estado["destinos_pendientes"] and not estado["completa"]
            assert len(a.panel()[1]["tareas"]) == 7
        elif causa == "incidencia":
            a.s.incidencia("REVISION", "prueba", episodio=rid)
        else:
            for v in sv.listar_invitaciones(a.s, episodio=rid):
                sv.revocar_invitacion(a.s, invitation_id=v["invitation_id"], confirmada=True)
            with pytest.raises(ErrorCustodia):
                a.reemitir(ref, 1, args[3], rid)
        with pytest.raises(ErrorCustodia):
            a.enviar(*args)


def test_aislamiento(a, capsys, caplog):
    ref = lista(a)
    rid = a.emitir(ref)
    valores = list(ficticia(1)["correos"])
    for i in (1, 2):
        valores.append(entrega(a, ref, i, "personal", rid))
        entrega(a, ref, i, "enlace", rid)
        valores.append(entrega(a, ref, i, "invitacion", rid))
    assert len(set(valores)) == 6
    with pytest.raises(ErrorCustodia) as err:
        entrega(a, ref, 1, "invitacion", rid)
    visible = str((a.panel(), a.historial(ref), capsys.readouterr(), caplog.text, err.value))
    assert not any(v in visible for v in valores)
    for p in a.c.base.parents[1].rglob("*"):
        if p.is_file():
            assert not any(v.encode() in p.read_bytes() for v in valores)
    assert not any(v.encode() in a.archivo.read_bytes() for v in valores[2:])


def test_produccion(tmp_path):
    raiz = tmp_path / "nueva"
    with abrir(raiz, nueva=True) as a:
        perfil = a.archivo.parent / "perfil.json"
    original = json.loads(perfil.read_text())
    for cambio in (dict(entorno="PRODUCCION"), dict(entorno="PREPRODUCCION"),
                   dict(institucional=True), dict(transporte="GRAPH")):
        perfil.write_text(json.dumps(original | cambio))
        with pytest.raises(ErrorCustodia), abrir(raiz):
            pytest.fail("Perfil admitido")
    perfil.write_text(json.dumps(original))
    cfg = raiz / "custodia/config.json"
    cfg.write_text(json.dumps(json.loads(cfg.read_text("utf8")) | dict(entorno="PRODUCCION")))
    with pytest.raises(ErrorCustodia), abrir(raiz):
        pytest.fail("Mezcla de perfiles")


def test_cierre_y_repeticion(a):
    ref = lista(a)
    rid = a.emitir(ref)
    for i, destino in enumerate(ficticia(1)["correos"], 1):
        for tipo in ("personal", "enlace", "invitacion"):
            entrega(a, ref, i, tipo, rid)
            with pytest.raises(ErrorCustodia):
                a.enviar(ref, i, tipo, destino, rid)
    a.finalizar(ref, cancelar=False)
    a.cierre_neutral(ref, 2, destino)
    with pytest.raises(ErrorCustodia):
        a.cierre_neutral(ref, 2, destino)
    assert set(a.panel()[0]["tareas"].values()) == {"PENDIENTE"}


def test_cli(tmp_path, monkeypatch, capsys):
    from tfg.captacion.__main__ import main
    raiz = str(tmp_path / "cli")
    comandos = iter(("ejemplo", "1", "panel", "salir"))
    monkeypatch.setattr("builtins.input", lambda _: next(comandos))
    assert main(["nueva", raiz]) == 0
    assert "ABIERTA" in capsys.readouterr().out
    assert main(["nueva", raiz]) == 1
    assert main(["PRODUCCION", raiz]) == 1


def test_contacto_incierto_y_canales(a, monkeypatch):
    x = ficticia(1)["correos"][0]
    ref = a.importar(json.dumps(ficticia(1)))
    with monkeypatch.context() as m:
        m.setattr(a.transporte, "_buzon", lambda *args: "INCIERTO")
        assert a.solicitar(ref, 1, x) is None
        with pytest.raises(ErrorCustodia):
            a.solicitar(ref, 1, x, reenviar=True)
    with pytest.raises(ErrorCustodia):
        a.corregir(ref, 1, ficticia(2)["correos"][0])
    a.conciliar(ref, 1, "contacto", "NO_ENVIADO", intento=intento(a, "contacto"))
    assert a.solicitar(ref, 1, x)
    with pytest.raises(ErrorCustodia):
        a.transporte.enviar(x, "invitacion", URL)
    with pytest.raises(ErrorCustodia):
        a.transporte.enviar(x, "personal", "texto")


def test_recuperar_perdida_despues_de_simular(a, monkeypatch):
    ref = lista(a)
    rid = a.emitir(ref)
    entrega(a, ref, 1, "personal", rid)
    x = ficticia(1)["correos"][0]
    entrega(a, ref, 1, "enlace", rid)
    anterior = entrega(a, ref, 1, "invitacion", rid)
    a.revocar(ref, 1, x, rid)
    with monkeypatch.context() as m:
        def interrupcion(*args):
            raise RuntimeError()
        m.setattr(a, "_guardar", interrupcion)
        with pytest.raises(ErrorCustodia):
            a.reemitir(ref, 1, x, rid)
    assert a.panel()[0]["personas"][0]["invitacion"] == "PENDIENTE"
    with pytest.raises(ErrorCustodia):
        a.reemitir(ref, 1, x, rid)
    assert len(sv.listar_invitaciones(a.s, solo_vigentes=True)) == 2
    nuevo = entrega(a, ref, 1, "invitacion", rid)
    assert bool(nuevo and nuevo != anterior)


@pytest.mark.parametrize("tabla", ["casos", "historial"])
def test_integridad_administrativa(a, tabla):
    ref = lista(a)
    if tabla == "casos":
        a.db.execute("UPDATE casos SET datos='{}'")
    else:
        a.db.execute("DELETE FROM historial")
    for consultar in (a.panel, lambda: a.historial(ref), lambda: a.emitir(ref)):
        with pytest.raises(ErrorCustodia, match="alterado"):
            consultar()
    assert not sv.listar_participantes(a.s)


def test_restauracion_parcial(tmp_path):
    raiz = tmp_path / "privado"
    with abrir(raiz, nueva=True) as a:
        ref = lista(a)
        copia = a.archivo.read_bytes()
        a.emitir(ref)
    a.archivo.write_bytes(copia)
    with pytest.raises(ErrorCustodia, match="desactualizado"), abrir(raiz):
        pytest.fail("No debe aceptar una copia obsoleta")


def test_dos_operadores(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    raiz = tmp_path / "privado"
    with abrir(raiz, nueva=True) as a:
        ref = lista(a)
    barrera = Barrier(2, timeout=30)

    def emitir():
        with abrir(raiz) as gestor:
            barrera.wait()
            return gestor.emitir(ref)

    with ThreadPoolExecutor(max_workers=2) as pool:
        uno, dos = [pool.submit(emitir) for _ in range(2)]
        assert uno.result() == dos.result()
    with abrir(raiz) as gestor:
        assert len(sv.listar_participantes(gestor.s)) == 2
        assert len(sv.listar_episodios(gestor.s)) == 1
        assert len(sv.listar_invitaciones(gestor.s)) == 2


def test_reemision_externa_no_autorizada(a):
    ref = lista(a)
    rid = a.emitir(ref)
    entrega(a, ref, 1, "personal", rid)
    inv = next(i for i in sv.listar_invitaciones(a.s) if i["role_hm"] == "H")
    sv.revocar_invitacion(a.s, invitation_id=inv["invitation_id"], confirmada=True)
    sv.reemitir_invitacion(a.s, rid, inv["person_id"], confirmada=True)
    assert a.panel()[0]["estado"] == "REVISION"
    with pytest.raises(ErrorCustodia):
        a.revocar(ref, 1, ficticia(1)["correos"][0], rid)


def test_consentimiento_entre_revision_y_revocacion(a, monkeypatch):
    ref = lista(a)
    rid = a.emitir(ref)
    entrega(a, ref, 1, "personal", rid)
    entrega(a, ref, 1, "enlace", rid)
    codigo = entrega(a, ref, 1, "invitacion", rid)
    revocar = e1.revocar_perdida

    def actividad_concurrente(*args, **kwargs):
        a.s.registrar_consentimiento(codigo, decision=True, version="TEST-P1")
        return revocar(*args, **kwargs)

    monkeypatch.setattr(e1, "revocar_perdida", actividad_concurrente)
    with pytest.raises(ErrorCustodia, match="no disponible"):
        a.revocar(ref, 1, ficticia(1)["correos"][0], rid)
    assert len(sv.listar_invitaciones(a.s, solo_vigentes=True)) == 2


def test_caida_real_tras_transporte(tmp_path):
    import subprocess
    import sys
    raiz = tmp_path / "caida"
    with abrir(raiz, nueva=True) as a:
        ref = lista(a)
    programa = """
import os, sys
from tfg.captacion.registro import abrir
from tfg.captacion.contrato import ficticia
with abrir(sys.argv[1]) as gestor:
    ref = gestor.panel()[0]["ref"]
    rid = gestor.emitir(ref)
    destino = ficticia(1)["correos"][0]
    for tipo in ("personal", "enlace", "invitacion"):
        gestor.preparar(ref, 1, tipo, destino, rid)
        if tipo == "invitacion":
            guardar = gestor._guardar
            def corte(d):
                guardar(d)
                if d["personas"][0]["invitacion"] == "SIMULADO":
                    os._exit(73)
            gestor._guardar = corte
        gestor.enviar(ref, 1, tipo, destino, rid)
"""
    proceso = subprocess.run([sys.executable, "-c", programa, str(raiz)], capture_output=True, timeout=60)
    assert proceso.returncode == 73 and not proceso.stdout and not proceso.stderr
    with abrir(raiz) as a:
        rid = a.emitir(ref)
        estado = a.panel()[0]["personas"][0]
        assert estado["enlace"] == "SIMULADO" and estado["invitacion"] == "INCIERTO"
        with pytest.raises(ErrorCustodia):
            a.enviar(ref, 1, "invitacion", ficticia(1)["correos"][0], rid)
        a.conciliar(ref, 1, "invitacion", "SIMULADO", intento=estado["intento_invitacion"])
        assert len(sv.listar_invitaciones(a.s)) == 2


@pytest.mark.parametrize("externa", [True, False])
def test_interrupcion_de_revocacion(a, monkeypatch, externa):
    ref = lista(a)
    rid = a.emitir(ref)
    x = ficticia(1)["correos"][0]
    for tipo in ("personal", "enlace", "invitacion"):
        entrega(a, ref, 1, tipo, rid)
    revocar = e1.revocar_perdida

    def corte(s, episodio, rol, iid):
        if externa:
            sv.revocar_invitacion(s, invitation_id=iid, confirmada=True)
        else:
            revocar(s, episodio, rol, iid)
        raise RuntimeError()

    monkeypatch.setattr(e1, "revocar_perdida", corte)
    with pytest.raises(ErrorCustodia):
        a.revocar(ref, 1, x, rid)
    if externa:
        with pytest.raises(ErrorCustodia, match="sin comprobante"):
            a.reemitir(ref, 1, x, rid)
    else:
        a.reemitir(ref, 1, x, rid)
        assert len(sv.listar_invitaciones(a.s, solo_vigentes=True)) == 2


def test_reanudar_cancelacion(tmp_path, monkeypatch):
    raiz = tmp_path / "privado"
    with abrir(raiz, nueva=True) as a:
        ref = lista(a)
        a.emitir(ref)
        revocar = sv.revocar_invitacion

        def corte(*args, **kwargs):
            revocar(*args, **kwargs)
            raise RuntimeError()

        with monkeypatch.context() as m:
            m.setattr(sv, "revocar_invitacion", corte)
            with pytest.raises(ErrorCustodia):
                a.finalizar(ref, cancelar=True)
        assert len(sv.listar_invitaciones(a.s, solo_vigentes=True)) == 1
    with abrir(raiz) as a:
        assert a.panel()[0]["estado"] == "CANCELADA"
        a.anular_pendientes(ref)
        a.anular_pendientes(ref)
        assert not sv.listar_invitaciones(a.s, solo_vigentes=True)
