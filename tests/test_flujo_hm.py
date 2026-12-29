"""Ensayos con páginas JSON fijas. No se preparan envíos, vínculos ni objetivos a mano."""
import csv
from datetime import datetime
from fractions import Fraction
import json
import math
from pathlib import Path
import secrets
import sqlite3

import pytest

from tfg.custodia import Custodia, ErrorCustodia, store
from tfg.custodia import flujo_test as flujo
from tfg.data import scoring
from tfg.evaluation import matriz_hm as mx
from tfg.features import hm_derived as hm


LOTE = Path(__file__).parent / "fixtures" / "forms_a_e3_test.json"
# Los primeros dos pares se conectan por el tercer episodio, que no tiene Q.
PARES = ((0, 0), (1, 1), (0, 1), (2, 2), (2, 3), (2, 4),
         (3, 5), (4, 6), (5, 7), (6, 8), (7, 9), (8, 10))


def leer(p):
    return json.loads(p.read_text(encoding="utf-8"))


def filas(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def modificar(tmp_path, funcion):
    data = leer(LOTE)
    for pagina in data["paginas"]:
        for resp in pagina["responses"]:
            funcion(resp, data["manifiesto"]["question_ids"])
    p = tmp_path / "modificado_TEST.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    p.chmod(0o600)
    return p


class Escenario:
    def __init__(self, s, tmp):
        self.s, self.tmp = s, tmp
        self.informes = tmp / "recepcion" / "informes.sqlite"
        self.a = tmp / "exportar" / "primera"
        self.b = tmp / "exportar" / "segunda"
        def altas(n):
            return [s.reconocer(s.alta()) for _ in range(n)]

        self.h, self.m = altas(9), altas(11)
        self.episodios = []
        # Solo en esta fixture se reproducen los códigos TEST del lote externo congelado.
        # Las huellas, altas, miembros e invitaciones se crean con la API de E1.
        with pytest.MonkeyPatch.context() as patch:
            emision = datetime.fromisoformat("2025-12-01T10:00:00+00:00")
            patch.setattr(store, "_utc", lambda fecha: int(emision.timestamp()))
            secuencia = iter(range(1, 1000))
            patch.setattr(store, "_id", lambda: f"{next(secuencia):032x}")
            for letra, (h, m) in zip("ABCDEFGHJKLM", PARES, strict=True):
                codigos = iter("TEST-E33" + rol + "-AAA" + letra for rol in ("H", "M"))
                patch.setattr(store, "_codigo", lambda n: next(codigos))
                r, _ = s.nuevo_episodio({"H": self.h[h], "M": self.m[m]})
                self.episodios.append(r)
        assert s._db.execute("SELECT count(*) FROM envios").fetchone() == (0,)
        assert s._db.execute("SELECT count(*) FROM consentimientos").fetchone() == (0,)

    def ejecutar(self, lote=LOTE, destino=None):
        return flujo.ejecutar_test(self.s, self.informes, lote, destino or self.a)

    def registro(self, i, destino=None):
        ref = store._mac(self.s._key, "traza-e3", "TEST-EXTERNO-A", self.episodios[i]).hex()
        return next(row for row in filas((destino or self.a) / "control" / "elegibilidad.csv")
                    if row["referencia_privada"] == ref)


@pytest.fixture
def e(tmp_path, monkeypatch):
    for carpeta in ("custodia", "diario", "recepcion", "exportar"):
        (tmp_path / carpeta).mkdir(mode=0o700)
    monkeypatch.setenv("TFG_CUSTODIA_HMAC_HEX", secrets.token_hex(32))
    with Custodia.crear(tmp_path / "custodia" / "base.sqlite", tmp_path / "diario" / "ret.sqlite") as s:
        yield Escenario(s, tmp_path)


def test_lote_externo(e):
    r = e.ejecutar()
    assert r.recepcion.altas == 24 and r.recepcion.sin_recuerdo == 1
    assert r.recepcion.pares_concordantes == 12
    assert (r.elegibles, r.componentes, r.reserva, r.estado) == (11, 8, 2, "PREPARADA_TEST")
    assert flujo.vigente_test(e.s, e.a)


def test_resoluciones_disc01_disc02_disc03_en_matriz_hm(e):
    """Verifica DISC-01 (edad sin límites), DISC-02 (S08 ECR-12 vacío) y DISC-03 (indecisión modelo/mascotas)."""
    e.ejecutar()
    h, m = [a[2] for a in _informes(e)]

    # DISC-01: ambos límites de edad en blanco -> desviación 0 -> ajuste_edad = 1.0
    h1, m1 = dict(h, preferencia_edad_min=None, preferencia_edad_max=None), dict(m)
    x1 = mx.codificar_t0(h1, m1, 2, 2)
    assert x1 is not None and x1[mx.X_COLUMNAS.index("ajuste_edad")] == pytest.approx(1.0)

    # DISC-03: no_decidido en modelo_relacion y preferencia_mascotas activa indicadores explícitos sin REVISION_T0
    h3 = dict(h, modelo_relacion="no_decidido", preferencia_mascotas="no_decidido")
    x3 = mx.codificar_t0(h3, m, 2, 2)
    assert x3 is not None
    assert x3[mx.X_COLUMNAS.index("coincide_modelo_relacion")] == 0
    assert x3[mx.X_COLUMNAS.index("indecision_modelo_relacion")] == 1
    assert x3[mx.X_COLUMNAS.index("ajuste_mascotas")] == 0
    assert x3[mx.X_COLUMNAS.index("indecision_mascotas")] == 1
    # Omisión (None) sigue yendo a REVISION_T0 (nunca se equipara con indecisión)
    assert mx.codificar_t0(dict(h, modelo_relacion=None), m, 2, 2) is None
    assert mx.codificar_t0(dict(h, preferencia_mascotas=None), m, 2, 2) is None

    # DISC-02: bloque ECR-12 completo en blanco (primera relación) -> ausente_apego_bloque=1 + imputación solo en train
    h_sin_ecr = dict(h)
    for k in scoring.ECR12_ITEMS:
        h_sin_ecr[k] = None
    h_sin_ecr["apego_ansiedad"] = None
    h_sin_ecr["apego_evitacion"] = None
    x2 = mx.codificar_t0(h_sin_ecr, m, 2, 2)
    assert x2 is not None
    assert x2[mx.APEGO_ANX] is None and x2[mx.APEGO_EVI] is None and x2[mx.IND_APEGO] == 1
    # ECR-12 parcialmente incompleto (p. ej. 11/12) sigue yendo a REVISION_T0
    h_parcial = dict(h, ecr12_05=None, apego_evitacion=None)
    assert mx.codificar_t0(h_parcial, m, 2, 2) is None
    # Ajuste/transformación imputa apego ausente con mediana de entrenamiento y deja finitos los 49 valores
    x_obs = mx.codificar_t0(h, m, 2, 2)
    aj = mx.ajustar([x_obs, x2])
    assert aj is not None and aj.mediana_apego_ansiedad == x_obs[mx.APEGO_ANX]
    z2 = mx.transformar(x2, aj)
    assert all(math.isfinite(v) for v in z2) and z2[mx.IND_APEGO] == 1
    # Si todo el entrenamiento carece de apego -> ajustar() devuelve None (fail-closed)
    assert mx.ajustar([x2]) is None
    m, c = e.a / "matriz", e.a / "control"
    x, y, b = (filas(m / fichero) for fichero in ("X.csv", "y.csv", "M01.csv"))
    assert len(x) == len(y) == len(b) == 11
    assert tuple(x[0]) == mx.X_COLUMNAS and len(x[0]) == 49
    pos = int(e.registro(0)["posicion"])
    assert y[pos] == {"M05_025": "53.125"} and b[pos] == {"M01": "62.5"}
    assert float(x[pos]["jaccard_intereses"]) == pytest.approx(1 / 4)
    assert sum(int(v) for k, v in x[pos].items() if k.startswith("bl_")) == 1
    assert sum(int(row["indecision_hijos"]) for row in x) == 1
    assert sum(int(row["indecision_matrimonio"]) for row in x) == 1
    assert sum(int(row["ausente_jaccard"]) for row in x) == 1
    assert e.registro(2)["motivo"] == "SIN_RECUERDO" and not e.registro(2)["posicion"]
    datos = leer(c / "resumen.json")
    assert datos["q_sem"] is None and not datos["ratified"] and not datos["entrenamiento_modelos"]
    assert set(leer(c / "linaje.json")) == set(mx.X_COLUMNAS)
    for fichero in (*m.glob("*.csv"), *(e.a / "desarrollo").rglob("*.csv")):
        contenido = fichero.read_text()
        assert not any(v in contenido for v in (*e.h, *e.m, *e.episodios, "TEST-", "person_id"))
        if fichero.name.startswith("X"):
            mx.auditar_columnas(filas(fichero)[0])


def test_reapertura_y_reimportacion(e):
    e.ejecutar()
    with Custodia.abrir(*e.s._archivos) as otra:
        res = flujo.ejecutar_test(otra, e.informes, LOTE, e.b)
        assert res.recepcion.repetidas == 24 and res.recepcion.altas == 0
        assert flujo.vigente_test(otra, e.a) and flujo.vigente_test(otra, e.b)
    for p in e.a.rglob("*"):
        if p.is_file():
            assert p.read_bytes() == (e.b / p.relative_to(e.a)).read_bytes()
    with pytest.raises(ErrorCustodia):
        e.ejecutar()


def test_componentes_antes_de_filtrar_y_aislamiento(e):
    e.ejecutar()
    c = e.a / "control"
    grupos = filas(c / "particiones.csv")
    a, b = [int(e.registro(i)["posicion"]) for i in (0, 1)]
    assert grupos[a]["componente"] == grupos[b]["componente"]
    assert grupos[a]["bloque"] == grupos[b]["bloque"]
    bloques, personas = {}, {}
    for i, (h, m) in enumerate(PARES):
        pos = e.registro(i)["posicion"]
        if pos:
            fila = grupos[int(pos)]
            bloque = int(fila["bloque"])
            assert bloques.setdefault(fila["componente"], bloque) == bloque
            for persona in (e.h[h], e.m[m]):
                assert personas.setdefault(persona, bloque) == bloque
    for i, fila in enumerate(grupos):
        n_train = n_valid = 0
        for k in range(1, 5):
            aj = leer(c / f"ajuste_{k}.json")
            n_train += i in aj["posiciones_ajuste"]
            n_valid += i in aj["posiciones_validacion"]
            for nombre in ("ajuste", "validacion"):
                carpeta = e.a / "desarrollo" / f"pliegue_{k}"
                indices = aj[f"posiciones_{nombre}"]
                assert len(filas(carpeta / f"X_{nombre}.csv")) == len(indices)
                objetivos = filas(e.a / "matriz" / "y.csv")
                assert filas(carpeta / f"y_{nombre}.csv") == [objetivos[j] for j in indices]
        assert (n_train, n_valid) == ((0, 0) if fila["bloque"] == "0" else (3, 1))


def _informes(e, i=0):
    from contextlib import closing
    with closing(sqlite3.connect(e.informes)) as db:
        revisiones = e.s._db.execute("""
            SELECT h.revision FROM forms_historial h JOIN envios USING(envio_id)
            JOIN invitaciones USING(invitation_id) JOIN miembros USING(relationship_id,person_id)
            WHERE relationship_id=? ORDER BY role_hm""", (e.episodios[i],))
        return [tuple(map(json.loads, db.execute("SELECT entrada,control,t0,t1 FROM informes "
                                                "WHERE revision=?", (r,)).fetchone()))
                for (r,) in revisiones]


def _t1(suma):
    orientados = [1 + min(4, max(0, suma - 7 - 4 * i)) for i in range(7)]
    valores = [6 - v if i in (4, 7) else v for i, v in enumerate(orientados, 1)]
    return {**dict(zip(scoring.RAS7_ITEMS, valores, strict=True)), "satisfaccion_ras": suma / 7}


def test_dec073_841_combinaciones_con_oraculo_v043():
    for a in range(7, 36):
        for b in range(7, 36):
            lo, hi = sorted((a, b))
            # Fórmula independiente con las sumas orientadas, como en T12.9.12.
            principal = Fraction(25 * (5 * (lo - 7) + 3 * (hi - 7)), 56)
            base = Fraction(25 * (a + b - 14), 14)
            r = mx.objetivos("valora", _t1(a), "valora", _t1(b))
            assert r == pytest.approx((float(principal), float(base)), abs=1e-12, rel=0)
            assert r == mx.objetivos("valora", _t1(b), "valora", _t1(a))
    assert mx.objetivos("valora", _t1(35), "valora", _t1(14)) == (53.125, 62.5)
    assert mx.objetivos("valora", _t1(14), "valora", _t1(35)) == (53.125, 62.5)


def test_objetivos_unificados_empate_inversion_no_doble_inversion_y_fraccionarios():
    from tfg.data.target_candidates import compute_primary_q_from_items

    # 100/25 = 53.125 y M01 = 62.5; inversión H/M idéntica; sin doble inversión en ítems 4 y 7
    raw_100 = [5, 5, 5, 1, 5, 5, 1]
    raw_25 = [2, 2, 2, 4, 2, 2, 4]
    t1_100 = {**dict(zip(scoring.RAS7_ITEMS, raw_100, strict=True)), "satisfaccion_ras": 5.0}
    t1_25 = {**dict(zip(scoring.RAS7_ITEMS, raw_25, strict=True)), "satisfaccion_ras": 2.0}
    res_hm = mx.objetivos("valora", t1_100, "valora", t1_25)
    res_mh = mx.objetivos("valora", t1_25, "valora", t1_100)
    assert res_hm == (53.125, 62.5)
    assert res_mh == res_hm
    assert res_hm[0] == compute_primary_q_from_items(raw_100, raw_25, items_already_oriented=False)

    # Empates: M05_025 == M01 tanto en extremos como en empate con perfiles brutos distintos
    assert mx.objetivos("valora", _t1(7), "valora", _t1(7)) == (0.0, 0.0)
    assert mx.objetivos("valora", _t1(21), "valora", _t1(21)) == (50.0, 50.0)
    assert mx.objetivos("valora", _t1(35), "valora", _t1(35)) == (100.0, 100.0)
    raw_50_distinto = [5, 1, 4, 4, 2, 3, 2]
    t1_50_distinto = {**dict(zip(scoring.RAS7_ITEMS, raw_50_distinto, strict=True)), "satisfaccion_ras": 3.0}
    assert mx.objetivos("valora", _t1(21), "valora", t1_50_distinto) == (50.0, 50.0)

    # Incompleto (<7/7 ítems) devuelve None; fraccionario se rechaza sin truncar
    t1_incompleto = {**t1_100, "ras7_04": None}
    assert mx.objetivos("valora", t1_incompleto, "valora", t1_25) is None
    t1_fracc = {**t1_100, "ras7_03": 4.5}
    with pytest.raises(ValueError):
        mx.objetivos("valora", t1_fracc, "valora", t1_25)


def test_derivados_con_patron_independiente_t12_14(e):
    e.ejecutar()
    h, m = [a[2] for a in _informes(e)]
    for p, edad, lo, hi, dist, ocio, rutina, familia, intereses, estilo in (
        (h, 30, 22, 25, 1, 1, 0, 4, {0, 1, 2}, "colaborador"),
        (m, 27, 25, 31, 5, 2, 2, 5, {0, 3}, "evitativo"),
    ):
        p.update(edad=edad, preferencia_edad_min=lo, preferencia_edad_max=hi, distancia_maxima_km=dist,
                 frecuencia_ocio_nocturno=hm.OCIO_NOCTURNO_CHOICES[ocio],
                 preferencia_ocio_nocturno_pareja=hm.OCIO_NOCTURNO_CHOICES[1],
                 horario_vital=hm.HORARIO_VITAL_CHOICES[rutina],
                 preferencia_rutina_pareja=hm.HORARIO_VITAL_CHOICES[2],
                 valor_familia=familia, preferencia_valor_familia_pareja=[3],
                 estilo_conflicto=estilo)
        for j, nombre in enumerate(hm.INTEREST_FIELDS_HM):
            p[nombre] = int(j in intereses)
    h["ritmo_relacion"], m["ritmo_relacion"] = hm.RITMO_RELACION_CHOICES[:2]
    x = mx.codificar_t0(h, m, 3, 3)
    assert x == pytest.approx(mx.codificar_t0(m, h, 3, 3))
    assert x[18:28] == pytest.approx((.25, math.exp(-.5), math.exp(-.7), math.sqrt(.75),
                                      1, math.sqrt(.5), math.sqrt(.375), .5, .75, .5))
    assert x[mx.X_COLUMNAS.index("bl_colaborador__evitativo")] == 1
    h["preferencia_valor_familia_pareja"] = [3, 5]
    assert mx.codificar_t0(h, m, 3, 3)[24] == pytest.approx(math.sqrt(.75))


def test_cambiar_solo_t1_modifica_y_pero_no_x(e):
    e.ejecutar()
    h, m = _informes(e)
    x, q, media = flujo._evaluar(h, m)[1]
    cambio = (*h[:3], _t1(7))
    nuevo = flujo._evaluar(cambio, m)[1]
    assert nuevo[0] == x and nuevo[1:] != (q, media)
    for k in ("ras7_01", "q_sem", "ruptura", "person_id", "codigo", "component_id"):
        with pytest.raises(ValueError):
            mx.codificar_t0({**h[2], k: 1}, m[2], 2, 2)
        with pytest.raises(ValueError):
            mx.auditar_columnas((*mx.X_COLUMNAS, k))


def test_linaje_no_admite_control_ni_t1(monkeypatch):
    monkeypatch.setitem(hm.HM_DERIVED_LINEAGE, "ajuste_edad", ("h_ras7_01",))
    with pytest.raises(ValueError):
        mx.auditar_columnas(mx.X_COLUMNAS)


def test_aislar_preprocesamiento_de_reserva_y_validacion(e):
    e.ejecutar()
    x = [tuple(float(v) if v else None for v in f.values()) for f in filas(e.a / "matriz" / "X.csv")]
    bloques = [int(g["bloque"]) for g in filas(e.a / "control" / "particiones.csv")]
    planes = mx.preparar_pliegues(x, bloques)
    for k, (train, valid, ajuste) in planes.items():
        alterado = list(x)
        for i, bloque in enumerate(bloques):
            if bloque in (k, 0):
                f = list(x[i])
                f[0], f[18], f[45] = 6.0, .999, 0
                alterado[i] = tuple(f)
        assert mx.preparar_pliegues(alterado, bloques)[k][2] == ajuste
        assert ajuste.n_ajuste == len(train)
        assert set(train).isdisjoint(valid)
        for i in valid:
            z = mx.transformar(alterado[i], ajuste)
            assert all(math.isfinite(v) for v in z)
            assert all(z[j] == alterado[i][j] for j in range(49) if j not in mx.CONTINUAS)
    # No aprender la mediana de otra partición si todo el entrenamiento carece de Jaccard.
    ausentes = list(x)
    for i in planes[1][0]:
        f = list(ausentes[i])
        f[18], f[45] = None, 1
        ausentes[i] = tuple(f)
    assert mx.preparar_pliegues(ausentes, bloques) is None


def test_incompletos_omision_y_no_consentimiento(e):
    def cambios(r, ids):
        n = int(r["responseId"][-2:])
        a = r["answers"]
        if n == 0:
            del a[ids["consentimiento"]]
        elif n == 2:
            del a[ids["ras7_03"]]
        elif n == 6:
            a[ids["valoracion_general"]]["textAnswers"]["answers"][0]["value"] = "Prefiero no valorar la relación"
            for k in scoring.RAS7_ITEMS:
                del a[ids[k]]
        elif n == 8:
            del a[ids["consentimiento"]]
            a[ids["participacion"]]["textAnswers"]["answers"][0]["value"] = "No, prefiero salir"
        elif n == 10:
            del a[ids["deseo_hijos"]]
    modificado = modificar(e.tmp, cambios)
    r = e.ejecutar(modificado)
    assert (r.recepcion.negativas, r.recepcion.sin_evidencia, r.recepcion.altas) == (1, 1, 22)
    for i, estado in enumerate(("FALTA_INFORME", "RAS_INCOMPLETA", "SIN_RECUERDO",
                                "OMISION_T1", "FALTA_INFORME", "REVISION_T0")):
        assert e.registro(i)["motivo"] == estado and e.registro(i)["posicion"] == ""
    assert len(filas(e.a / "matriz" / "y.csv")) == 6


def test_q14_en_historial_y_otro_par(e):
    nuevo, _ = e.s.nuevo_episodio({"M": e.m[2], "H": e.h[2]})
    e.ejecutar()
    assert e.s.estado(nuevo) == e.registro(3)["motivo"] == "REVISION_Q14"
    assert e.registro(4)["motivo"] == "ELEGIBLE_TEST"
    assert len(filas(e.a / "matriz" / "X.csv")) == 10


@pytest.mark.parametrize("global_", [False, True])
def test_retirada_antes_de_reexportar_invalida_copia_y_excluye(e, global_):
    e.ejecutar()
    e.s.retirar(e.h[2], episodio=None if global_ else e.episodios[3])
    assert not flujo.vigente_test(e.s, e.a)
    r = e.ejecutar(destino=e.b)
    assert r.elegibles == (8 if global_ else 10)
    assert e.registro(3, e.b)["motivo"] == "RETIRADA"
    assert e.registro(4, e.b)["motivo"] == ("RETIRADA" if global_ else "ELEGIBLE_TEST")
    assert flujo.vigente_test(e.s, e.b)


def test_edicion_no_reutiliza_q(e):
    e.ejecutar()
    def editar(r, ids):
        if r["responseId"] == "TEST-RESP-00":
            del r["answers"][ids["consentimiento"]]
    r = e.ejecutar(modificar(e.tmp, editar), e.b)
    assert r.recepcion.ediciones == 1 and r.elegibles == 10
    assert not flujo.vigente_test(e.s, e.a)
    assert e.registro(0, e.b)["motivo"] == "REVISION"


def test_sin_folds_si_no_hay_cinco_componentes(e):
    for i in range(3, 9):
        e.s.retirar(e.h[i])
    r = e.ejecutar()
    assert r.estado == "COMPONENTES_INSUFICIENTES" and r.componentes == 2
    assert not (e.a / "desarrollo").exists()


def test_fallo_exportando_permite_repetir_sin_altas(e, monkeypatch):
    with monkeypatch.context() as mp:
        def error(*args):
            raise OSError("detalle privado")
        mp.setattr(flujo, "_guardar_json", error)
        with pytest.raises(ErrorCustodia) as exc:
            e.ejecutar()
        assert exc.value.__context__ is None and "detalle privado" not in str(exc.value)
    assert not list(e.a.parent.iterdir())
    reintento = e.ejecutar()
    assert reintento.recepcion.repetidas == 24 and reintento.recepcion.altas == 0


def test_detecta_modificacion_tras_exportar(e):
    e.ejecutar()
    (e.a / "matriz" / "X.csv").write_text("q_sem\n100\n", encoding="utf-8")
    assert not flujo.vigente_test(e.s, e.a)


def test_pagina_truncada_sin_publicacion(e):
    lote = leer(LOTE)
    lote["paginas"].pop()
    parcial = e.tmp / "parcial_TEST.json"
    parcial.write_text(json.dumps(lote), encoding="utf-8")
    parcial.chmod(0o600)
    with pytest.raises(ErrorCustodia):
        e.ejecutar(parcial)
    assert not e.a.exists() and not e.informes.exists()


def test_grupos_falsos_misma_persona_no_puede_cruzar():
    with pytest.raises(ValueError):
        mx.repartir([("H", f"M{i}") for i in range(5)], list("ABCDE"))


def test_un_ausente_del_barrido_no_se_recupera_de_la_cache(e):
    e.ejecutar()
    datos = leer(LOTE)
    datos["paginas"][0]["responses"].pop(0)
    p = e.tmp / "incompleto_TEST.json"
    p.write_text(json.dumps(datos), encoding="utf-8")
    p.chmod(0o600)
    r = e.ejecutar(p, e.b)
    assert r.elegibles == 10 and r.recepcion.altas == 0
    assert e.registro(0, e.b)["motivo"] == "AUSENTE_EN_BARRIDO"
    assert e.s.estado(e.episodios[0]) == "CANDIDATA_CONDICIONAL"
    assert e.ejecutar(destino=e.b.with_name("tercera")).elegibles == 11


def test_preprocesamiento_exportado_coincide_con_sus_posiciones(e):
    e.ejecutar()
    x = [tuple(float(v) if v else None for v in f.values()) for f in filas(e.a / "matriz" / "X.csv")]
    for k in range(1, 5):
        params = leer(e.a / "control" / f"ajuste_{k}.json")
        ajuste = mx.ajustar([x[i] for i in params["posiciones_ajuste"]])
        for nombre in ("ajuste", "validacion"):
            tabla = filas(e.a / "desarrollo" / f"pliegue_{k}" / f"X_{nombre}.csv")
            for i, fila in zip(params["posiciones_" + nombre], tabla, strict=True):
                assert tuple(map(float, fila.values())) == pytest.approx(mx.transformar(x[i], ajuste))


def test_comando_con_almacen_persistente(e):
    import os
    import subprocess
    import sys

    base, diario = e.s._archivos
    cmd = [sys.executable, "-B", "-m", "tfg.custodia.flujo_test",
           "--base", str(base), "--diario", str(diario), "--informes", str(e.informes),
           "--lote", str(LOTE), "--destino", str(e.a)]
    resultado = subprocess.run(cmd, env={**os.environ, "PYTHONPATH": str(store._ROOT / "src")},
                               text=True, capture_output=True, timeout=90)
    assert resultado.returncode == 0
    resumen = json.loads(resultado.stdout)
    assert resumen["elegibles"] == 11 and resumen["estado"] == "PREPARADA_TEST"
    assert not any(v in resultado.stdout for v in (*e.h, *e.m, *e.episodios, "TEST-"))
    assert flujo.vigente_test(e.s, e.a)


def test_resoluciones_disc01_disc02_disc03_en_matriz_hm(e):
    """Verifica DISC-01 (edad sin límites), DISC-02 (S08 ECR-12 vacío) y DISC-03 (indecisión modelo/mascotas)."""
    e.ejecutar()
    h, m = [a[2] for a in _informes(e)]

    # DISC-01: ambos límites de edad en blanco -> desviación 0 -> ajuste_edad = 1.0
    h1, m1 = dict(h, preferencia_edad_min=None, preferencia_edad_max=None), dict(m)
    x1 = mx.codificar_t0(h1, m1, 2, 2)
    assert x1 is not None and x1[mx.X_COLUMNAS.index("ajuste_edad")] == pytest.approx(1.0)

    # DISC-03: no_decidido en modelo_relacion y preferencia_mascotas activa indicadores explícitos sin REVISION_T0
    h3 = dict(h, modelo_relacion="no_decidido", preferencia_mascotas="no_decidido")
    x3 = mx.codificar_t0(h3, m, 2, 2)
    assert x3 is not None
    assert x3[mx.X_COLUMNAS.index("coincide_modelo_relacion")] == 0
    assert x3[mx.X_COLUMNAS.index("indecision_modelo_relacion")] == 1
    assert x3[mx.X_COLUMNAS.index("ajuste_mascotas")] == 0
    assert x3[mx.X_COLUMNAS.index("indecision_mascotas")] == 1
    # Omisión (None) sigue yendo a REVISION_T0 (nunca se equipara con indecisión)
    assert mx.codificar_t0(dict(h, modelo_relacion=None), m, 2, 2) is None
    assert mx.codificar_t0(dict(h, preferencia_mascotas=None), m, 2, 2) is None

    # DISC-02: bloque ECR-12 completo en blanco (primera relación) -> ausente_apego_bloque=1 + imputación solo en train
    h_sin_ecr = dict(h)
    for k in scoring.ECR12_ITEMS:
        h_sin_ecr[k] = None
    h_sin_ecr["apego_ansiedad"] = None
    h_sin_ecr["apego_evitacion"] = None
    x2 = mx.codificar_t0(h_sin_ecr, m, 2, 2)
    assert x2 is not None
    assert x2[mx.APEGO_ANX] is None and x2[mx.APEGO_EVI] is None and x2[mx.IND_APEGO] == 1
    # ECR-12 parcialmente incompleto (p. ej. 11/12) sigue yendo a REVISION_T0
    h_parcial = dict(h, ecr12_05=None, apego_evitacion=None)
    assert mx.codificar_t0(h_parcial, m, 2, 2) is None
    # Ajuste/transformación imputa apego ausente con mediana de entrenamiento y deja finitos los 49 valores
    x_obs = mx.codificar_t0(h, m, 2, 2)
    aj = mx.ajustar([x_obs, x2])
    assert aj is not None and aj.mediana_apego_ansiedad == x_obs[mx.APEGO_ANX]
    z2 = mx.transformar(x2, aj)
    assert all(math.isfinite(v) for v in z2) and z2[mx.IND_APEGO] == 1
    # Si todo el entrenamiento carece de apego -> ajustar() devuelve None (fail-closed)
    assert mx.ajustar([x2]) is None
