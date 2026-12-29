"""Ensayos E2 sin API, ficheros de usuario, credenciales ni datos de participantes."""
from contextlib import closing
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import secrets
import sqlite3

import pytest

from tfg.custodia import Custodia, ErrorCustodia, recepcion, store
from tfg.custodia.recepcion import recibir_test
from tfg.data import forms_consent as consentimiento
from tfg.data.forms_hm import load_forms_spec


class Fuente:
    def __init__(self, *paginas):
        self.paginas = paginas
        self.llamadas = []

    def __call__(self, **params):
        self.llamadas.append(params)
        i = int(params.get("pageToken", "0"))
        pagina = self.paginas[i]
        if isinstance(pagina, Exception):
            raise pagina
        datos = {"responses": deepcopy(pagina)}
        if i + 1 < len(self.paginas):
            datos["nextPageToken"] = str(i + 1)
        return datos


def _pregunta(campo, qid, titulo):
    item = {"title": titulo, "questionItem": {"question": {"questionId": qid}}}
    if campo in {"participacion", "consentimiento"}:
        es_decision = campo == "participacion"
        opciones = ([consentimiento.YES, consentimiento.NO] if es_decision
                    else [consentimiento.CONSENT_TEXT])
        item["questionItem"]["question"].update(
            required=True, choiceQuestion={"type": "RADIO" if es_decision else "CHECKBOX",
                                           "options": [{"value": v} for v in opciones]})
        if not es_decision:
            item["description"] = "Versión de la información: TEST-1"
    return item


class Lote:
    def __init__(self, carpeta, s):
        self.s = s
        self.archivo = carpeta / "recepcion" / "informes.sqlite"
        self.spec = load_forms_spec()
        self.ids = {k: f"q{i}" for i, k in enumerate(self.spec.titles) if k != "fecha_respuesta"}
        self.man = dict(entorno="TEST", perfil="GIT", form_id="TEST-A", notice_version="TEST-1",
                        timezone="UTC", question_ids=self.ids, decision_question_id=self.ids["participacion"],
                        consent_question_id=self.ids["consentimiento"])
        items = [_pregunta(k, q, self.spec.titles[k]) for k, q in self.ids.items()
                 if not k.startswith("tipi_")]
        rejilla = [{"questionId": self.ids[k], "rowQuestion": {"title": self.spec.titles[k]}}
                   for k in self.ids if k.startswith("tipi_")]
        items.append({"questionGroupItem": {"questions": rejilla}})
        self.form = {"formId": "TEST-A", "items": items[::-1]}
        self.t = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(days=1)
        self.h, self.m = self.persona(), self.persona()
        self.r, self.cs = self.crear(self.h, self.m)

    def persona(self):
        return self.s.reconocer(self.s.alta())

    def crear(self, h, m):
        # La emisión precede a las respuestas ficticias con independencia del reloj local.
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(store, "_utc", lambda fecha: int(self.t.timestamp()) - 600)
            return self.s.nuevo_episodio({"M": m, "H": h})

    def respuesta(self, rol="H", *, rid=None, opciones=None, codigos=None, finalizada=False):
        fila = dict(
            participacion=consentimiento.YES, consentimiento=consentimiento.CONSENT_TEXT,
            codigo=(codigos or self.cs)[rol], mayor_ahora="Sí", mayor_inicio="Sí",
            desde_espana="Sí", minimo_3m="Sí",
            respuesta_propia="Sí, he respondido de forma individual",
            referencia_confirmada="Sí, puedo identificarla y es mi primera respuesta",
            estado_declarado="Seguimos juntos", inicio_declarado=(self.t.date()-timedelta(days=500)).isoformat(),
            edad="28", situacion_laboral="Estudiaba sin trabajar",
            distancia_declarada="Desde 20 km hasta menos de 50 km",
            filtro_intereses="Sí, quiero indicar cuáles", intereses=["Música", "Mascotas"],
            valoracion_general="Sí, puedo valorarla en su conjunto",
            preferencia_valor_familia_pareja=["2 · Poca", "3 · Moderada"],
        )
        if finalizada:
            fila.update(estado_declarado="La relación ha terminado", maximo_12m="Sí",
                        fin_declarado=(self.t.date()-timedelta(days=60)).isoformat())
        for item in self.spec.ras_spec["items"]:
            fila[item["campo"]] = item["opciones"]["4"]
        for k in self.ids:
            if k.startswith(("tipi_", "ecr12_")):
                fila[k] = "4 · Ni de acuerdo ni en desacuerdo"
        if opciones:
            fila.update(opciones)
        answers = {}
        for k, valor in reversed(list(fila.items())):
            if valor is None:
                continue
            valores = valor if isinstance(valor, list) else [valor]
            q = self.ids[k]
            answers[q] = {"questionId": q, "textAnswers": {"answers": [{"value": x} for x in valores]}}
        stamp = self.t.isoformat().replace("+00:00", "Z")
        return {"responseId": rid or "resp-" + rol, "createTime": stamp,
                "lastSubmittedTime": stamp, "answers": answers}

    def recibir(self, *paginas):
        return recibir_test(self.s, self.archivo, self.form, self.man, Fuente(*paginas))

    def checkpoint(self):
        return self.s._db.execute("SELECT ultima_ns,revisiones FROM forms_control").fetchall()

    def n(self, tabla):
        return self.s._db.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]

    def informes(self):
        with closing(sqlite3.connect(self.archivo)) as db:
            return db.execute("SELECT entrada,control,t0,t1 FROM informes").fetchall()


@pytest.fixture
def lote(tmp_path, monkeypatch):
    for nombre in ("base", "diario", "recepcion", "copia"):
        (tmp_path / nombre).mkdir(mode=0o700)
    monkeypatch.setenv("TFG_CUSTODIA_HMAC_HEX", secrets.token_hex(32))
    with Custodia.crear(tmp_path / "base" / "base.sqlite", tmp_path / "diario" / "diario.sqlite") as s:
        yield Lote(tmp_path, s)


@pytest.mark.parametrize("finalizada", [False, True])
def test_dos_ids_misma_marca_rejilla_casillas_y_repeticion(lote, finalizada):
    l = lote
    a = l.respuesta(finalizada=finalizada)
    b = l.respuesta("M", finalizada=finalizada)
    fuente = Fuente([b], [], [a, b])
    res = recibir_test(l.s, l.archivo, l.form, l.man, fuente)
    assert (res.leidas, res.altas, res.repetidas, res.pares_concordantes) == (3, 2, 1, 1)
    assert fuente.llamadas == [{"formId": "TEST-A", "pageSize": 100},
                               {"formId": "TEST-A", "pageSize": 100, "pageToken": "1"},
                               {"formId": "TEST-A", "pageSize": 100, "pageToken": "2"}]
    assert l.s.estado(l.r) == "CANDIDATA_CONDICIONAL"
    assert l.checkpoint() == [(int(l.t.timestamp()) * 10**9, 2)]
    antes = l.s._estado("main.instancia")
    a["answers"][l.ids["intereses"]]["textAnswers"]["answers"].reverse()
    a["answers"] = dict(reversed(list(a["answers"].items())))
    a["lastSubmittedTime"] = a["lastSubmittedTime"].replace("Z", ".000000000+00:00")
    repeticion = l.recibir([a, b])
    assert repeticion.repetidas == 2 and not repeticion.altas
    assert l.s._estado("main.instancia") == antes and l.n("incidencias") == 0
    assert l.n("envios") == l.n("consentimientos") == len(l.informes()) == 2
    for _, control, t0, t1 in l.informes():
        assert json.loads(control)["estado_declarado"] == ("finalizada" if finalizada else "vigente")
        assert "ras7_01" not in t0 and "tipi_01" not in t1
        assert json.loads(t1)["satisfaccion_ras"] is not None and "q_sem" not in t1


def test_dos_formularios_con_mismo_response_id(lote):
    l = lote
    assert l.recibir([l.respuesta(rid="nativo")]).altas == 1
    l.form["formId"] = l.man["form_id"] = "TEST-B"
    _, cs = l.crear(l.persona(), l.persona())
    assert l.recibir([l.respuesta(rid="nativo", codigos=cs)]).altas == 1
    assert len(l.checkpoint()) == 2 and l.n("envios") == 2


def test_id_tardio_misma_marca_y_reapertura(lote):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    assert l.recibir([a]).altas == 1 and l.s.estado(l.r) == "FALTA_INFORME"
    with Custodia.abrir(*l.s._archivos) as otra:
        r = recibir_test(otra, l.archivo, l.form, l.man, Fuente([a], [b]))
        assert r.repetidas == r.altas == r.pares_concordantes == 1
        assert otra.estado(l.r) == "CANDIDATA_CONDICIONAL"
    assert l.n("envios") == 2


@pytest.mark.parametrize("opciones,negativa", [
    ({"participacion": consentimiento.NO, "consentimiento": None}, True),
    ({"consentimiento": None}, False),
    ({"participacion": None}, False),
    ({"participacion": consentimiento.NO}, False),
])
def test_sin_autorizacion_no_vincula_ni_copia(lote, opciones, negativa):
    l = lote
    a = l.respuesta(opciones=opciones)
    r = l.recibir([a, a])
    assert (r.negativas, r.sin_evidencia) == (int(negativa), int(not negativa))
    assert not r.altas and l.n("consentimientos") == l.n("envios") == 0
    assert l.informes() == [] and l.cs["H"] not in l.s.registro()
    assert l.recibir([a]).repetidas == 1 and l.n("incidencias") == int(not negativa)


@pytest.mark.parametrize("ruta,estado", [
    ("No la recuerdo lo suficiente para valorarla", "sin_recuerdo"),
    ("Prefiero no valorar la relación", "omision"),
    ("Sí, puedo valorarla en su conjunto", "valora"),
])
def test_s15_y_ras_incompleta_sin_imputar(lote, ruta, estado):
    l = lote
    vals = {k: None for k in l.ids if k.startswith("ras7_")}
    if estado == "valora":
        vals = {"ras7_04": None}
    r = l.recibir([l.respuesta(opciones={**vals, "valoracion_general": ruta})])
    assert r.altas == 1 and not r.negativas
    assert r.sin_recuerdo == int(estado == "sin_recuerdo") and r.omisiones == int(estado == "omision")
    entrada, _, _, t1 = l.informes()[0]
    assert json.loads(entrada)["ruta_t1"] == estado and json.loads(t1)["satisfaccion_ras"] is None


@pytest.mark.parametrize("opciones", [
    {"valoracion_general": None},
    {"valoracion_general": "Prefiero no valorar la relación"},
    {"maximo_12m": "Sí"}, {"estado_declarado": "Sin definir"},
])
def test_residuales_o_salto_incoherente(lote, opciones):
    l = lote
    r = l.recibir([l.respuesta(opciones=opciones)])
    assert r.revision == 1 and not l.informes() and l.n("incidencias") == 1


def test_fallo_ultima_pagina_y_token_circular(lote):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    l.recibir([a])
    previo = l.checkpoint()
    def bucle(**params):
        return {"responses": [b], "nextPageToken": "mismo"}

    for lector in (Fuente([a, b], OSError("no-publicar")), bucle):
        with pytest.raises(ErrorCustodia) as exc:
            recibir_test(l.s, l.archivo, l.form, l.man, lector)
        assert "no-publicar" not in str(exc.value) and exc.value.__context__ is None
        assert l.checkpoint() == previo and l.n("envios") == len(l.informes()) == 1
    assert l.recibir([a], [b]).altas == 1


def test_rollback_despues_del_checkpoint(lote, monkeypatch):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    l.recibir([a])
    previo, estado = l.checkpoint(), l.s._estado("main.instancia")
    confirmar = recepcion._confirmar

    def fallo(*args):
        confirmar(*args)
        raise RuntimeError("corte simulado")

    with monkeypatch.context() as mp:
        mp.setattr(recepcion, "_confirmar", fallo)
        with pytest.raises(ErrorCustodia):
            l.recibir([a], [b])
    assert l.s._estado("main.instancia") == estado and l.checkpoint() == previo
    assert l.n("envios") == l.n("consentimientos") == len(l.informes()) == 1
    assert l.s.estado(l.r) == "FALTA_INFORME"
    assert l.recibir([a, b]).pares_concordantes == 1


@pytest.mark.parametrize("cambio", ["tiempo", "mismo_instante", "sin_consentimiento", "otro_codigo"])
def test_edicion_se_aisla_sin_reemplazar_original(lote, cambio):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    a["createTime"] = a["lastSubmittedTime"] = a["createTime"].replace("Z", ".000000001Z")
    l.recibir([a, b])
    reg = l.s.registro()
    assert l.cs["H"] in reg
    editada = deepcopy(a)
    if cambio != "mismo_instante":
        editada["lastSubmittedTime"] = a["lastSubmittedTime"].replace("001Z", "002Z")
    if cambio == "sin_consentimiento":
        del editada["answers"][l.ids["consentimiento"]]
    elif cambio == "otro_codigo":
        editada["answers"][l.ids["codigo"]] = b["answers"][l.ids["codigo"]]
    elif cambio == "mismo_instante":
        editada["answers"][l.ids["edad"]]["textAnswers"]["answers"][0]["value"] = "31"
    r = l.recibir([editada, b])
    assert r.ediciones == 1 and not r.altas and l.s.estado(l.r) == "REVISION"
    assert l.cs["H"] not in reg and l.cs["M"] in reg
    assert l.n("envios") == len(l.informes()) == 2 and l.n("incidencias") == 1
    assert l.recibir([a, editada, b]).repetidas == 3 and l.n("incidencias") == 1
    assert all(json.loads(t0)["edad"] == 28 for _, _, t0, _ in l.informes())
    assert l.checkpoint()[0][0] % 1000 == (1 if cambio == "mismo_instante" else 2)


def test_primera_lectura_ya_editada_o_con_dos_versiones(lote):
    l = lote
    a = l.respuesta()
    a["lastSubmittedTime"] = a["lastSubmittedTime"].replace("Z", ".001Z")
    b = l.respuesta("M")
    c = l.respuesta("M", opciones={"edad": "37"})
    res = l.recibir([a, c], [b])
    assert res.ediciones == 3 and l.n("envios") == 0 and not l.informes()
    assert l.recibir([b, a, c]).repetidas == 3


@pytest.mark.parametrize("simultaneo", [False, True])
def test_reenvio_por_otra_identidad_no_elige_ganador(lote, simultaneo):
    l = lote
    a, otro = l.respuesta(), l.respuesta(rid="otro-id")
    if not simultaneo:
        assert l.recibir([a]).altas == 1
    r = l.recibir([otro, a])
    assert r.reenvios == (2 if simultaneo else 1) and not r.altas
    assert l.n("envios") == (0 if simultaneo else 1) and l.s.estado(l.r) == "REVISION"
    assert l.recibir([a, otro]).repetidas == 2 and l.n("incidencias") == r.reenvios


@pytest.mark.parametrize("error", ["perfil", "id", "formulario", "mapa", "titulo", "fecha", "sin_id"])
def test_estructura_invalida_no_crea_checkpoint(lote, error):
    l = lote
    a = l.respuesta()
    if error == "perfil":
        l.man["perfil"] = "OTRO"
    elif error == "id":
        l.man["question_ids"]["edad"] = l.ids["codigo"]
    elif error == "formulario":
        a["formId"] = "TEST-OTRO"
    elif error == "mapa":
        l.ids["zona"], l.ids["estudios"] = l.ids["estudios"], l.ids["zona"]
    elif error == "titulo":
        l.form["items"][0]["questionGroupItem"]["questions"][0]["rowQuestion"]["title"] = "Otro"
    elif error == "fecha":
        a["lastSubmittedTime"] = "sin-zona"
    else:
        del a["responseId"]
    with pytest.raises(ErrorCustodia):
        l.recibir([a])
    assert not l.archivo.exists() and l.n("envios") == 0


def test_question_id_interno_no_coincide_y_codigo_desconocido(lote):
    l = lote
    a = l.respuesta()
    a["answers"][l.ids["edad"]]["questionId"] = l.ids["codigo"]
    b = l.respuesta("M", opciones={"codigo": "sin-formato"})
    r = l.recibir([a, b])
    assert r.revision == 2 and l.n("envios") == l.n("consentimientos") == 0
    assert l.recibir([a, b]).repetidas == 2 and l.n("incidencias") == 2


def test_q14_y_discordancia_no_descartan_tercer_par(lote):
    l = lote
    otro, cs2 = l.crear(l.h, l.m)
    tercero, cs3 = l.crear(l.h, l.persona())
    discordante, cs4 = l.crear(l.persona(), l.persona())
    filas = [l.respuesta(rol, rid=f"{i}-{rol}", codigos=cs, finalizada=(i == 3 and rol == "H"))
             for i, cs in enumerate((l.cs, cs2, cs3, cs4)) for rol in ("M", "H")]
    res = l.recibir(filas)
    assert res.altas == 8 and res.pares_concordantes == 1
    assert l.s.estado(l.r) == l.s.estado(otro) == "REVISION_Q14"
    assert l.s.estado(tercero) == "CANDIDATA_CONDICIONAL"
    assert l.s.estado(discordante) == "REVISION"
    assert l.recibir(filas).repetidas == 8 and l.n("incidencias") == 1


def test_retirada_anterior_y_posterior_a_la_lectura(lote):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    l.recibir([a])
    l.s.retirar(l.h, episodio=l.r)
    r = l.recibir([a, b])
    assert r.repetidas == r.revision == 1 and l.n("envios") == 1
    assert l.s.estado(l.r) == "RETIRADA" and not l.s.registro().get(l.cs["H"])


def test_consentimiento_previo_negativo_no_se_renueva(lote):
    l = lote
    l.s.registrar_consentimiento(l.cs["H"], decision=False, version="TEST-1", desde=l.t)
    assert l.recibir([l.respuesta()]).revision == 1
    assert l.n("consentimientos") == 1 and l.n("envios") == 0


def test_separacion_privacidad_y_sin_impresiones(lote, capsys):
    l = lote
    dato = "REFERENCIA-SINTETICA-PRIVADA"
    b = l.respuesta("M", rid="respuesta-privada", opciones={"edad": dato})
    r = l.recibir([l.respuesta(rid=dato), b])
    assert r.revision == r.altas == 1
    assert not any(capsys.readouterr())
    for secreto in (dato, "respuesta-privada", *l.cs.values()):
        assert secreto not in repr(r)
        assert all(secreto.encode() not in p.read_bytes() for p in (*l.s._archivos, l.archivo))
    for secreto in (l.h, l.m, l.r):
        assert secreto.encode() not in l.archivo.read_bytes()
    assert b"tipi_01" not in l.s._archivos[0].read_bytes()


def test_datos_separados_manipulados_no_avanza_control(lote):
    l = lote
    a = l.respuesta()
    l.recibir([a])
    control = l.checkpoint()
    with closing(sqlite3.connect(l.archivo)) as db:
        db.execute("UPDATE informes SET t0='{}'")
        db.commit()
    with pytest.raises(ErrorCustodia):
        l.recibir([a, l.respuesta("M")])
    assert l.checkpoint() == control and l.n("envios") == 1


def test_copia_e1_y_diario_con_recepcion(lote, tmp_path):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    l.recibir([a, b])
    copia = tmp_path / "copia" / "antes.sqlite"
    l.s.copia(copia)
    l.s.retirar(l.h)
    base, diario = l.s._archivos
    # P1.2: una copia con esquema E2 exige archivo_informes antes de cambiar la generación activa.
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(copia, base.with_name("sin_informes.sqlite"), diario)
    assert not base.with_name("sin_informes.sqlite").exists()
    assert l.s.estado(l.r) == "RETIRADA"
    with Custodia.restaurar(
        copia, base.with_name("recuperada.sqlite"), diario, archivo_informes=l.archivo
    ) as otra:
        resultado = recibir_test(otra, l.archivo, l.form, l.man, Fuente([a, b]))
        assert resultado.repetidas == 2 and not resultado.altas
        assert otra.estado(l.r) == "RETIRADA" and l.cs["H"] not in otra.registro()


def test_primera_importacion_interrumpida_no_deja_fichero(lote, monkeypatch):
    l = lote
    with monkeypatch.context() as mp:
        mp.setattr(recepcion, "_confirmar", lambda *args: (_ for _ in ()).throw(OSError()))
        with pytest.raises(ErrorCustodia):
            l.recibir([l.respuesta()])
    assert not l.archivo.exists() and l.n("envios") == 0
    assert not l.s._db.execute("SELECT 1 FROM sqlite_master WHERE name='forms_control'").fetchone()
    assert l.recibir([l.respuesta()]).altas == 1


@pytest.mark.parametrize("error", [{"error": {"code": 500}}, {"response": []}, {"nextPageToken": None}])
def test_respuesta_de_error_ultima_pagina_no_confirma(lote, error):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    l.recibir([a])
    previo = l.checkpoint()

    def fuente(**params):
        if "pageToken" in params:
            return error
        return {"responses": [a, b], "nextPageToken": "siguiente"}

    with pytest.raises(ErrorCustodia):
        recibir_test(l.s, l.archivo, l.form, l.man, fuente)
    assert l.checkpoint() == previo and l.n("envios") == 1 and len(l.informes()) == 1


def test_cierre_administrativo_no_habilita_la_edicion(lote):
    l = lote
    a, b = l.respuesta(), l.respuesta("M")
    l.recibir([a, b])
    del a["answers"][l.ids["consentimiento"]]
    l.recibir([a, b])
    inc = l.s._db.execute("SELECT incident_id FROM incidencias WHERE tipo='EDICION'").fetchone()[0]
    l.s.actualizar_incidencia(inc, "RESUELTA")
    assert l.s.estado(l.r) == "REVISION" and l.cs["H"] not in l.s.registro()
    l.s.retirar(l.h)
    assert l.s.estado(l.r) == "RETIRADA"


def test_utc_windows_sin_base_iana(lote, monkeypatch):
    from tfg.data import forms_api

    def falta_zona(nombre):
        raise KeyError("sin base IANA")

    monkeypatch.setattr(forms_api, "ZoneInfo", falta_zona)
    assert lote.recibir([lote.respuesta()]).altas == 1


def test_cambio_de_dia_civil_en_la_zona_del_estudio(lote, monkeypatch):
    from tfg.data import forms_api

    # Simular el desplazamiento sin exigir la instalación de tzdata al ejecutar pytest.
    monkeypatch.setattr(forms_api, "ZoneInfo", lambda zona: timezone(timedelta(hours=1)))
    l = lote
    l.man["timezone"] = "Europe/Madrid"
    fija = l.t.replace(hour=23, minute=30, second=0)
    l.t = fija
    _, cs = l.crear(l.persona(), l.persona())
    assert l.recibir([l.respuesta(codigos=cs)]).altas == 1
    assert json.loads(l.informes()[0][0])["dia_local"] == (fija.date() + timedelta(days=1)).isoformat()


def test_espacios_en_texto_libre_movil_disc05(lote):
    l = lote
    r_h = l.respuesta(opciones={
        "codigo": f"  {l.cs['H']} ",
        "inicio_declarado": f" {(l.t.date() - timedelta(days=500)).isoformat()} ",
        "edad": " 28 ",
    })
    assert l.recibir([r_h]).altas == 1
    assert json.loads(l.informes()[0][2])["edad"] == 28
    # Espacios en etiqueta cerrada siguen rechazándose (FORMATO -> revision)
    r_m = l.respuesta("M", opciones={"estado_declarado": " Seguimos juntos "})
    assert l.recibir([r_m]).revision == 1


def test_truncamiento_milisegundos_google_forms_api_no_es_edicion(lote):
    """Google Forms API v1 serializa createTime en ms (.007Z) y lastSubmittedTime en µs (.007519Z)."""
    l = lote
    r_h = l.respuesta("H")
    base = r_h["createTime"].replace("Z", "")
    r_h["createTime"] = base + ".007Z"
    r_h["lastSubmittedTime"] = base + ".007519Z"
    res = l.recibir([r_h])
    assert res.altas == 1 and res.ediciones == 0

    # Si lastSubmittedTime supera el milisegundo (.008Z), SÍ debe aislarse como EDICION
    r_m = l.respuesta("M")
    r_m["createTime"] = base + ".007Z"
    r_m["lastSubmittedTime"] = base + ".008001Z"
    res2 = l.recibir([r_m])
    assert res2.altas == 0 and res2.ediciones == 1

