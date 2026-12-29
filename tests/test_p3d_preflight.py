"""Aceptación P3-D. Todo se crea en tmp_path, sin credenciales externas ni acceso de red."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import socket
import sqlite3
from urllib.parse import urlparse, parse_qs

import pytest

from tfg.custodia import (ErrorCustodia, ciclo_vida, config, demo_test, gestor,
                          preflight as pf, servicios as sv)
from tfg.data import forms_manifest as fm, google_forms_client as gfc, forms_hm
from tests.test_forms_manifest import _construir_forms_get_completo
from tests.test_google_forms_client import _escribir_creds, _escribir_token


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def prohibido(*a, **kw):
        pytest.fail("Se intentó salir a red")
    monkeypatch.setattr(socket.socket, "connect", prohibido)
    monkeypatch.setattr(socket, "getaddrinfo", prohibido)


class Simulador:
    def __init__(self, form):
        self.form = form
        self.respuestas = []
        self.fallar = False
        self.consultas = 0

    def __call__(self, method, url, headers, body, timeout):
        assert method == "GET" and not body
        self.consultas += 1
        u = urlparse(url)
        if u.path.endswith("/responses"):
            segunda = bool(parse_qs(u.query).get("pageToken"))
            if segunda and self.fallar:
                return gfc.RespuestaHTTP(400, {}, b"{}")
            datos = ({"responses": self.respuestas[3:]} if segunda else
                     {"responses": self.respuestas[:3], "nextPageToken": "segunda"})
        else:
            assert u.path.endswith("/forms/" + self.form["formId"])
            datos = self.form
        return gfc.RespuestaHTTP(200, {}, json.dumps(datos).encode())


def instancia(tmp, ent="TEST"):
    prefijo = "TEST" if ent == "TEST" else "PREPROD"
    fid = prefijo + "-P3D-SIMULADO"
    aviso = prefijo + "-P3D-V1"
    form = _construir_forms_get_completo(form_id=fid, notice_version=aviso)
    man = fm.construir_manifiesto_desde_forms_get(form, entorno=ent, notice_version=aviso)
    ruta = tmp / "contrato" / "manifiesto.json"
    ruta.parent.mkdir(parents=True)
    ruta.write_text(json.dumps(man), encoding="utf8")
    oauth = tmp / "oauth"
    cliente = _escribir_creds(oauth / "cliente.json")
    tok = _escribir_token(oauth / "token.json")
    tok.write_text(json.dumps({**json.loads(tok.read_text()), "entorno": ent}), encoding="utf8")
    c = config.construir_config_desde_raiz(
        tmp / "custodia", entorno=ent, instancia_id=prefijo.lower() + "-p3d-prueba",
        usar_archivo_clave=True, version_aviso_defecto=aviso, zona_horaria="Europe/Madrid",
        google_form_id=fid, google_form_url="https://docs.google.com/forms/d/e/1FAIpQLSfP3D_SIM/viewform",
        google_ruta_manifiesto=ruta, google_ruta_credenciales=cliente, google_ruta_token=tok,
        google_project_id="tfg-forms-test-api", google_cuenta_autorizada_esperada="perfil-de-ensayo")
    archivo = tmp / "custodia" / "cfg.json"
    sv.inicializar_custodia(c, generar_clave=True, ruta_config_json=archivo)
    return c, archivo, Simulador(form), man["question_ids"]


def poblar(s, c, api, ids):
    spec = forms_hm.load_forms_spec()
    casos = []
    for i in range(7):
        h, m = sv.alta_participante(s), sv.alta_participante(s)
        assert sv.reconocer_participante(s, h["codigo_personal"])["person_id"] == h["person_id"]
        ep = sv.registrar_episodio(s, h["person_id"], m["person_id"])
        instante = datetime.now(timezone.utc).replace(microsecond=0)
        casos.append((h["person_id"], ep["relationship_id"]))
        for j, rol in enumerate("HM"):
            codigo = ep["invitaciones_emitidas"][rol]
            envio = sv.preparar_entrega_invitacion_test(c, relationship_id=ep["relationship_id"],
                                                        role_hm=rol, codigo_invitacion=codigo)
            assert not envio["codigo_en_url"] and codigo not in envio["enlace_formulario_limpio"]
            if i == 6 and j:
                continue
            api.respuestas.append(demo_test._respuesta_completa(
                spec, ids, codigo_invitacion=codigo, timestamp_creacion=instante,
                response_id=f"SINTETICA-{i}-{rol}", variante=2*i+j, ras_nivel=2 if j else 5))
    return casos


@pytest.mark.parametrize("ent", ["TEST", "PREPRODUCCION"])
def test_integral(tmp_path, ent):
    c, _, api, ids = instancia(tmp_path, ent)
    lote = c.dir_lotes / "simulado.json"
    clave = tmp_path / "externa" / "respaldo.key"
    sv.generar_clave_copia_completa(clave, config=c)
    prot = tmp_path / "boveda" / "estado.tfgprot"
    testigo = tmp_path / "canal" / "testigo.json"
    with sv.abrir_custodia(c) as s:
        casos = poblar(s, c, api, ids)
        persona, episodio = casos[0]
        api.fallar = True
        with pytest.raises(ErrorCustodia):
            sv.sincronizar_google_forms_test(s, c, guardar_lote=lote, http_fn=api)
        parcial = pf.diagnosticar(c, sesion=s)
        assert not lote.exists() and parcial["respuestas_aceptadas"] == 0
        assert parcial["evidencia"]["ultima_sincronizacion"]["estado"] == pf.B
        api.fallar = False
        uno = sv.sincronizar_google_forms_test(s, c, guardar_lote=lote, http_fn=api)
        assert uno["num_paginas_descargadas"] == 2 and uno["resumen"]["altas"] == 13
        dos = sv.sincronizar_google_forms_test(s, c, http_fn=api)
        assert dos["resumen"]["altas"] == 0 and dos["resumen"]["repetidas"] == 13
        exp = sv.procesar_y_exportar_test(s, c, lote, nombre_salida="privada_anterior")
        assert exp["vigente"] and exp["resumen_control"]["n"] == 6
        anterior = Path(exp["directorio_salida"])
        assert (anterior / "matriz" / "y.csv").read_text().splitlines()[0] == "M05_025"
        for nombre, esperado in [("y", 53.125), ("M01", 62.5)]:
            valores = (anterior / "matriz" / (nombre + ".csv")).read_text().splitlines()[1:]
            assert list(map(float, valores)) == [esperado] * 6
        paquete = Path(sv.crear_copia_completa(s, c, clave)["archivo_copia"])
        sv.exportar_estado_proteccion_cifrado(s, c, clave, prot, ruta_testigo_salida=testigo)
        assert sv.verificar_copia_completa(c, paquete, clave)["compatible_restauracion"]
        panel = pf.diagnosticar(c, sesion=s, proteccion=prot, testigo=testigo)
        assert panel["episodios_pendientes_falta_informe"] == 1
        e = panel["evidencia"]
        for campo in ("registro", "manifiesto", "oauth", "copias", "verificacion_registrada",
                      "testigo", "custodia", "informes_e2", "exportaciones"):
            assert e[campo]["estado"] == pf.A, (campo, e[campo])
        assert e["exportaciones"]["elegibles"] == 6 and e["exportaciones"]["con_particiones_preparadas"] == 1
        comprobar_salida(panel, c, persona, episodio, "SINTETICA-", "privada_anterior")
        wid = sv.registrar_solicitud_retirada_p3c(s, persona, episodio=episodio,
                                                 confirmada=True, config=c)["withdrawal_id"]
        despues = pf.diagnosticar(c, sesion=s, proteccion=prot, testigo=testigo)["evidencia"]
        assert despues["testigo"]["estado"] == pf.B
        assert despues["exportaciones"]["no_vigentes"] == 1
        assert despues["retiradas"]["google_sin_comprobante"] == 1
        with pytest.raises(ErrorCustodia):
            sv.registrar_propagacion_p3c(s, wid, destino="RECEPCION_GOOGLE", estado="VERIFICADO",
                responsable="CUSTODIO_TFG", evidencia="Texto generico sin verificacion", verificada_explicitamente=True)
        opciones = dict(responsable="CUSTODIO_TFG", evidencia_manual="Actuacion ficticia de ensayo",
                        copias_remotas_verificadas={k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST},
                        confirmada=True, http_fn=api)
        with pytest.raises(ErrorCustodia):
            sv.verificar_retirada_google_p3c1(s, c, wid, **opciones)
        api.respuestas = api.respuestas[2:]
        assert sv.verificar_retirada_google_p3c1(s, c, wid, **opciones)["estado_destino"] == "VERIFICADO"
        nueva = sv.regenerar_exportacion_sin_retirados(s, c, wid, lote, nombre_salida="limpia", confirmada=True)
        assert nueva["vigente"] and nueva["elegibles"] == 5
        final = pf.diagnosticar(c, sesion=s)["evidencia"]
        assert final["retiradas"]["google_sin_comprobante"] == 0
        assert final["exportaciones"]["elegibles"] == 5 and final["exportaciones"]["no_vigentes"] == 1
        assert not sv.consultar_vigencia_exportacion(s, anterior, config=c)["vigente"]
        (c.dir_exportaciones / "limpia" / "matriz" / "X.csv").write_bytes(b"alterado")
        assert pf.diagnosticar(c, sesion=s)["evidencia"]["exportaciones"]["vigentes"] == 0

    sin_diario = dict(archivo_clave_hmac=c.archivo_clave, estado_proteccion_cifrado=prot,
                      testigo_proteccion=testigo)
    ver = sv.verificar_copia_completa(None, paquete, clave, **sin_diario)
    assert ver["testigo_independiente_verificado"] and not ver["compatible_restauracion"]
    destino = tmp_path / "no_activar"
    with pytest.raises(ErrorCustodia):
        sv.restaurar_copia_completa(None, paquete, clave, destino, confirmada=True,
                                    reconstruir_alojamiento_nuevo=True, **sin_diario)
    assert not destino.exists()
    rest = sv.restaurar_copia_completa(c, paquete, clave, tmp_path / "restaurada", confirmada=True)
    nueva_cfg = config.cargar_configuracion(rest["config_actualizada"])
    with sv.abrir_custodia(nueva_cfg) as s:
        assert sv.consultar_episodio(s, episodio)["estado"] == "RETIRADA"
        assert pf.diagnosticar(nueva_cfg, sesion=s)["evidencia"]["retiradas"]["abiertas"] == 1
        # Un archivo antiguo reimportado en la copia no reactiva el episodio.
        repetido = nueva_cfg.dir_lotes / "repetido.json"
        repetido.write_bytes(lote.read_bytes())
        sv.recibir_lote_test(s, nueva_cfg, repetido)
        assert sv.consultar_episodio(s, episodio)["estado"] == "RETIRADA"


def comprobar_salida(panel, c, *extras):
    texto = json.dumps(panel, ensure_ascii=False) + "\n".join(pf.lineas(panel))
    for valor in (c.instancia_id, c.google_form_id, c.base.parent.name + os.sep, "NO-IMPRIMIR",
                  str(c.base.parent.parent), "responseId", "ya29.", *extras):
        assert valor not in texto
    assert panel["produccion_habilitada"] is False and panel["produccion"] == pf.B


@pytest.mark.parametrize("ent", ["TEST", "PREPRODUCCION"])
def test_sin_red_y_lectura_explicita(tmp_path, ent, capsys):
    c, ruta, api, _ = instancia(tmp_path, ent)
    local = pf.diagnosticar(c, http_fn=api)
    assert not api.consultas and local["lectura"] == "SIN RED"
    assert local["evidencia"]["conexion"]["estado"] == pf.N
    assert local["evidencia"]["informes_e2"]["estado"] == pf.P and not c.informes.exists()
    if os.name != "nt":
        assert local["evidencia"]["permisos_ntfs"]["estado"] == pf.N
        assert local["evidencia"]["cifrado_volumen"]["estado"] == pf.N
    assert gestor.main(["panel", "--config", str(ruta), "--json"]) == 0
    comprobar_salida(json.loads(capsys.readouterr().out), c)
    assert gestor.main(["preflight", "--config", str(ruta), "--json"]) in (1, 3)
    comprobar_salida(json.loads(capsys.readouterr().out), c)
    prueba = pf.diagnosticar(c, probar_lectura_autorizada=True, http_fn=api)
    assert prueba["evidencia"]["conexion"]["estado"] == pf.A and api.consultas == 1
    assert prueba["lectura"] == "SIMULADA"
    api.form["items"][0]["title"] = "CAMBIO"
    api.form["formId"] = "TEST-OTRO"
    assert pf.diagnosticar(c, probar_lectura_autorizada=True, http_fn=api)["evidencia"]["conexion"]["estado"] == pf.B
    assert pf.diagnosticar(c, probar_lectura_autorizada=True)["evidencia"]["conexion"]["estado"] == pf.B


@pytest.mark.parametrize("riesgo", ["token", "mapa", "huella", "registro", "proyecto", "copia", "politica"])
def test_controles_negativos(tmp_path, riesgo, monkeypatch):
    from dataclasses import replace
    c, _, api, _ = instancia(tmp_path)
    opts = {}
    if riesgo == "token":
        p = c.google_ruta_token
        p.write_text(json.dumps({**json.loads(p.read_text()), "entorno": "PREPRODUCCION"}))
        campo = "oauth"
    elif riesgo == "proyecto":
        c = replace(c, google_project_id="proyecto-distinto")
        campo = "oauth"
    elif riesgo == "registro":
        def rechazar(*a, **kw):
            raise ValueError("Registro revocado")
        monkeypatch.setattr(fm, "validar_form_id_entorno", rechazar)
        campo = "registro"
    elif riesgo == "copia":
        (c.dir_copias / "PRIVADA.tfgbkp").write_bytes(b"truncada")
        campo = "copias"
    elif riesgo == "politica":
        opts["politica"] = tmp_path / "PRIVADA.json"
        opts["politica"].write_text("rota")
        campo = "conservacion"
    else:
        p = c.google_ruta_manifiesto
        m = json.loads(p.read_text(encoding="utf8"))
        if riesgo == "mapa":
            m["question_ids"]["codigo"] = m["decision_question_id"]
        else:
            m["normalized_spec_sha256"] = "0"*64
        p.write_text(json.dumps(m))
        campo = "manifiesto"
    r = pf.diagnosticar(c, probar_lectura_autorizada=campo in ("oauth", "manifiesto", "registro"),
                        http_fn=api, **opts)
    assert r["evidencia"][campo]["estado"] == pf.B and r["estado_ensayo"] == pf.B
    assert not api.consultas
    comprobar_salida(r, c, "PRIVADA")


def test_menu_y_aislamiento(tmp_path):
    c, _, _, _ = instancia(tmp_path / "a")
    otro, _, _, _ = instancia(tmp_path / "b", "PREPRODUCCION")
    assert pf.diagnosticar(c, otras=[c])["evidencia"]["aislamiento"]["estado"] == pf.B
    assert pf.diagnosticar(c, otras=[otro])["evidencia"]["aislamiento"]["estado"] == pf.A
    salida = []
    respuestas = iter(["6", "n", "0"])
    menu = gestor.MenuCustodia(config_inicial=c, input_fn=lambda _: next(respuestas), output_fn=salida.append)
    assert menu.ejecutar() == 0
    txt = "\n".join(salida)
    assert "P3-D" in txt and "PRODUCCION BLOQUEADA" in txt
    assert str(c.base) not in txt and c.google_form_id not in txt


@pytest.mark.parametrize("mal", ["diario", "config", "produccion", "otro_diario"])
def test_cli_bloqueada_sin_fugas(tmp_path, mal, capsys):
    c, ruta, _, _ = instancia(tmp_path)
    if mal == "diario":
        c.diario.rename(c.diario.with_suffix(".ausente"))
    elif mal == "otro_diario":
        d, _, _, _ = instancia(tmp_path / "otra", "PREPRODUCCION")
        c.diario.write_bytes(d.diario.read_bytes())
    elif mal == "config":
        ruta = tmp_path / "PRIVADA"
    else:
        ruta.write_text(json.dumps(config.plantilla_configuracion_produccion()))
    assert gestor.main(["preflight", "--config", str(ruta), "--json"]) == 1
    out = capsys.readouterr()
    r = json.loads(out.out)
    assert not out.err and r["estado_ensayo"] == pf.B
    comprobar_salida(r, c, "PRIVADA")
    if mal == "diario":
        assert not c.diario.exists()


def test_e2_alterado_y_error_interno(tmp_path, monkeypatch):
    c, _, api, ids = instancia(tmp_path)
    with sv.abrir_custodia(c) as s:
        poblar(s, c, api, ids)
        sv.sincronizar_google_forms_test(s, c, http_fn=api)
    db = sqlite3.connect(c.informes)
    try:
        db.execute("DELETE FROM informes")
        db.commit()
    finally:
        db.close()
    def fallar(*a, **kw):
        raise RuntimeError("PRIVADA")
    monkeypatch.setattr(sv, "consultar_inventario_copias", fallar)
    r = pf.diagnosticar(c)
    for k in ("informes_e2", "copias", "exportaciones"):
        assert r["evidencia"][k]["estado"] == pf.B
    comprobar_salida(r, c, "PRIVADA")


def test_declaracion_documental_no_activa(tmp_path, capsys):
    from tfg.custodia.seguridad import CATALOGO_REQUISITOS_INSTITUCIONALES
    c, archivo, _, _ = instancia(tmp_path)
    ruta = tmp_path / "declaraciones.json"
    requisitos = {x["codigo"]: {"estado": "ACREDITADO", "referencia_evidencia": "PRIVADA"}
                  for x in CATALOGO_REQUISITOS_INSTITUCIONALES}
    ruta.write_text(json.dumps({"schema_version": "1.0", "requisitos": requisitos}))
    assert gestor.main(["preflight", "--config", str(archivo), "--requisitos", str(ruta), "--json"]) != 0
    r = json.loads(capsys.readouterr().out)
    comprobar_salida(r, c, "PRIVADA")
    assert r["institucional"]["declaraciones"]["referencias_declaradas"] > 0
    assert r["institucional"]["desastre_total"]["estado"] == pf.B
    assert len(r["metodologia"]["pendientes"]) == 7 and not r["metodologia"]["ratified"]


def test_diagnostico_sin_mutar_estado(tmp_path):
    c, _, _, _ = instancia(tmp_path)
    def foto():
        return {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    previo = foto()
    pf.diagnosticar(c)
    assert previo == foto()
