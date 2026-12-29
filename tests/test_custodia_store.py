"""Pruebas E1. Solo identificadores y decisiones ficticias en tmp_path."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
import os
import pickle
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
from threading import Barrier

import pytest

from tfg.custodia import Custodia, ErrorCustodia
from tfg.custodia import store
from tfg.data.forms_hm import INVITATION_CODE_RE, resolve_invitation


@pytest.fixture
def rutas(tmp_path, monkeypatch):
    for nombre in ("base", "diario", "copia", "restaurada", "secreto"):
        (tmp_path / nombre).mkdir(mode=0o700)
    monkeypatch.setenv("TFG_CUSTODIA_HMAC_HEX", secrets.token_hex(32))
    return (tmp_path / "base" / "piloto.sqlite", tmp_path / "diario" / "retiros.sqlite",
            tmp_path / "copia" / "copia.sqlite", tmp_path / "restaurada" / "base.sqlite")


@pytest.fixture
def sesion(rutas):
    with Custodia.crear(*rutas[:2]) as s:
        yield s


def personas(s, n=2):
    return [s.reconocer(s.alta()) for _ in range(n)]


def episodio(s):
    h, m = personas(s)
    r, codigos = s.nuevo_episodio({"M": m, "H": h})
    return h, m, r, codigos


def consentir(s, codigo, **opciones):
    return s.registrar_consentimiento(codigo, decision=True, version="TEST-1", **opciones)


def informar(s, codigo, referencia):
    evidencia = consentir(s, codigo)
    s.registrar_envio(codigo, referencia=referencia, evidencia=evidencia)
    return evidencia


def cuenta(base, tabla):
    with closing(sqlite3.connect(base)) as db:
        return db.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]


def test_persiste_entre_procesos_y_no_guarda_secretos(rutas):
    base, diario = rutas[:2]
    with Custodia.crear(base, diario) as s:
        codigo = s.alta()
        assert re.fullmatch(r"P-[A-HJ-NP-Z2-9]{4}(?:-[A-HJ-NP-Z2-9]{4}){3}", codigo)
        pid = s.reconocer(codigo)
        r, cs = s.nuevo_episodio({"H": pid, "M": personas(s, 1)[0]})
        informar(s, cs["H"], "evento-sintetico-privado")
        s.incidencia("REENVIO", "otra-referencia-sintetica", episodio=r)
        s.retirar(pid)
    programa = (
        "import sys,json\nfrom tfg.custodia import Custodia\n"
        "base,diario,codigo,pid=json.load(sys.stdin)\n"
        "with Custodia.abrir(base,diario) as s:\n"
        "    assert s.reconocer(codigo)==pid\n"
    )
    proceso = subprocess.run([sys.executable, "-B", "-c", programa], capture_output=True,
                             text=True, input=json.dumps([str(base), str(diario), codigo, pid]),
                             env={**os.environ, "PYTHONPATH": str(store._ROOT / "src")}, timeout=45)
    assert proceso.returncode == 0 and not proceso.stdout
    clave = os.environ["TFG_CUSTODIA_HMAC_HEX"]
    for ruta in (base, diario):
        contenido = ruta.read_bytes()
        for secreto in (codigo, *cs.values(), clave, "evento-sintetico-privado",
                        "otra-referencia-sintetica"):
            assert secreto.encode("ascii") not in contenido
        assert bytes.fromhex(clave) not in contenido
    with closing(sqlite3.connect(base)) as db:
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        assert all(row[5] for row in db.execute("PRAGMA table_list")
                   if row[2] == "table" and not row[1].startswith("sqlite_"))


def test_clave_archivo_externo_y_longitud(rutas, tmp_path, monkeypatch):
    base, diario = rutas[:2]
    monkeypatch.delenv("TFG_CUSTODIA_HMAC_HEX")
    with pytest.raises(ErrorCustodia):
        Custodia.crear(base, diario)
    for p, n in [(base.parent / "key", 32), (tmp_path / "secreto" / "key", 31),
                 (tmp_path / "secreto" / "key", 33)]:
        p.write_bytes(secrets.token_bytes(n))
        p.chmod(0o600)
        with pytest.raises(ErrorCustodia):
            Custodia.crear(base, diario, archivo_clave=p)
    assert not base.exists() and not diario.exists()
    p.write_bytes(secrets.token_bytes(32))
    with Custodia.crear(base, diario, archivo_clave=p) as s:
        c = s.alta()
        pid = s.reconocer(c)
    with Custodia.abrir(base, diario, archivo_clave=p) as s:
        assert s.reconocer(c) == pid
    p.write_bytes(secrets.token_bytes(32))
    with pytest.raises(ErrorCustodia):
        Custodia.abrir(base, diario, archivo_clave=p)


def test_rutas_restringidas_y_no_sobrescritura(rutas, tmp_path, monkeypatch):
    base, diario = rutas[:2]
    git = tmp_path / "repositorio"
    git.mkdir(mode=0o700)
    (git / ".git").mkdir()
    sync = tmp_path / "OneDrive - ficticio"
    sync.mkdir(mode=0o700)
    otro = tmp_path / "sincronizado"
    otro.mkdir(mode=0o700)
    monkeypatch.setenv("OneDriveCommercial", str(otro))
    for ruta in (":memory:", "relativa.db", git / "x", sync / "x", otro / "x", diario.parent / "x"):
        with pytest.raises(ErrorCustodia):
            Custodia.crear(ruta, diario)
    assert not diario.exists()
    with Custodia.crear(base, diario):
        pass
    with pytest.raises(ErrorCustodia):
        Custodia.crear(base, diario)
    with pytest.raises(ErrorCustodia):
        Custodia.abrir(base, diario.parent / "ausente")
    assert not (diario.parent / "ausente").exists()


def test_rol_explicito_registro_opaco_y_revocacion(sesion):
    s = sesion
    m, h = sorted(personas(s))
    r, cs = s.nuevo_episodio({"M": m, "H": h})
    reg = s.registro()
    assert cs["H"] != cs["M"]
    for rol, pid in [("M", m), ("H", h)]:
        codigo = cs[rol]
        assert INVITATION_CODE_RE.fullmatch(codigo)
        assert codigo not in reg
        consentir(s, codigo)
        assert resolve_invitation(codigo, reg) == (pid, r, rol)
        assert codigo not in repr(reg)
    for f in (len, iter, pickle.dumps):
        with pytest.raises(TypeError):
            f(reg)
    with pytest.raises(ErrorCustodia):
        s.emitir(r, h)
    s.revocar(cs["H"])
    assert cs["H"] not in reg
    with pytest.raises(KeyError) as exc:
        reg[cs["H"]]
    assert cs["H"] not in str(exc.value)
    otro = s.emitir(r, h)
    assert otro != cs["H"] and otro not in reg
    consentir(s, otro)
    assert resolve_invitation(otro, reg) == (h, r, "H")
    assert cs["M"] in reg


def test_q14_entre_sesiones_y_tercer_par_independiente(rutas):
    base, diario = rutas[:2]
    with Custodia.crear(base, diario) as s:
        p1, p2, p3 = personas(s, 3)
        r1, c1 = s.nuevo_episodio({"H": p1, "M": p2})
        for rol, c in c1.items():
            informar(s, c, "primero-" + rol)
        assert s.estado(r1) == "CANDIDATA_CONDICIONAL"
    with Custodia.abrir(base, diario) as s:
        r2, c2 = s.nuevo_episodio({"M": p2, "H": p1})
        r3, c3 = s.nuevo_episodio({"H": p1, "M": p3})
        for lote, codigos in [("segundo-", c2), ("tercero-", c3)]:
            for rol, c in codigos.items():
                informar(s, c, lote + rol)
        assert len({*c1.values(), *c2.values(), *c3.values()}) == 6
        assert r1 != r2 and s.estado(r1) == s.estado(r2) == "REVISION_Q14"
        assert s.estado(r3) == "CANDIDATA_CONDICIONAL"
    assert [cuenta(base, t) for t in ("personas", "pares", "episodios", "miembros",
                                      "invitaciones", "envios")] == [3, 2, 3, 6, 6, 6]


def test_rechazar_miembros_incompatibles_y_fallo_segunda_invitacion(sesion, rutas, monkeypatch):
    s = sesion
    a, b, c = personas(s, 3)
    for datos in ({"H": a, "M": a}, {"H": a}, {"H": a, "X": b}, {"H": a, "M": "0"*32}):
        with pytest.raises(ErrorCustodia):
            s.nuevo_episodio(datos)
    with monkeypatch.context() as mp:
        mp.setattr(store, "_codigo", lambda n: "AAAA-AAAA-AAAA")
        with pytest.raises(ErrorCustodia):
            s.nuevo_episodio({"H": a, "M": b})
    assert all(cuenta(rutas[0], t) == 0 for t in ("pares", "episodios", "miembros", "invitaciones"))
    r, _ = s.nuevo_episodio({"H": a, "M": b})
    with pytest.raises(ErrorCustodia):
        s.nuevo_episodio({"M": a, "H": b})
    with pytest.raises(ErrorCustodia):
        s.emitir(r, c)
    with pytest.raises(ErrorCustodia):
        s.retirar(c, episodio=r)


def test_integridad_sql_diferida_y_filas_inmutables(sesion):
    s = sesion
    h, _, r, _ = episodio(s)
    db = s._db  # acceso interno intencionado para comprobar las barreras SQL
    assert db.execute("PRAGMA foreign_keys").fetchone() == (1,)
    assert db.execute("PRAGMA diario.journal_mode").fetchone() == ("delete",)
    destino = secrets.token_hex(16)
    db.execute("BEGIN")
    db.execute("INSERT INTO episodios(relationship_id,pair_id) SELECT ?,pair_id FROM episodios "
               "WHERE relationship_id=?", (destino, r))
    db.execute("INSERT INTO miembros VALUES (?,?,'H')", (destino, h))
    with pytest.raises(sqlite3.IntegrityError):
        db.commit()
    db.rollback()
    for sql in ("UPDATE miembros SET role_hm='X'", "DELETE FROM invitaciones",
                "DELETE FROM miembros", "UPDATE personas SET person_id='X'"):
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(sql)


def test_consentimiento_vigente_negativa_y_evidencia_cruzada(sesion, monkeypatch):
    s = sesion
    _, _, r, cs = episodio(s)
    reg = s.registro()
    instante = int(datetime.now(timezone.utc).timestamp())
    monkeypatch.setattr(store, "_utc", lambda fecha: instante)
    assert s.estado(r) == "SIN_ENVIOS"
    evidencia = consentir(s, cs["H"])
    with pytest.raises(ErrorCustodia):
        s.registrar_envio(cs["M"], evidencia=evidencia, referencia="sin-evidencia")
    informar(s, cs["M"], "uno")
    assert s.estado(r) == "FALTA_INFORME"
    with pytest.raises(ErrorCustodia):
        s.registrar_envio(cs["M"], evidencia=evidencia, referencia="cruzada")
    s.registrar_envio(cs["H"], evidencia=evidencia, referencia="dos")
    assert s.estado(r) == "CANDIDATA_CONDICIONAL"
    s.registrar_consentimiento(cs["H"], decision=False, version="TEST-2")
    assert cs["H"] not in reg and s.estado(r) == "REVISION"
    with pytest.raises(ErrorCustodia):
        s.registrar_envio(cs["H"], evidencia=evidencia, referencia="tras-negativa")
    with pytest.raises(ErrorCustodia):
        consentir(s, cs["H"])
    assert cs["H"] not in reg  # una repetición simultánea no anula la negativa


def test_caducidad_y_fechas_no_admisibles(sesion, monkeypatch):
    s = sesion
    ahora = datetime.now(timezone.utc)
    pasado = ahora - timedelta(days=2)
    with monkeypatch.context() as mp:
        mp.setattr(store, "_utc", lambda fecha: int(pasado.timestamp()))
        _, _, _, cs = episodio(s)
    codigo = cs["H"]
    consentir(s, codigo, desde=pasado, hasta=ahora - timedelta(days=1))
    assert codigo not in s.registro()
    for opciones in ({"ambito": "OTRO"}, {"desde": ahora.replace(tzinfo=None)},
                     {"desde": ahora + timedelta(days=1)}, {"desde": pasado, "hasta": pasado}):
        with pytest.raises(ErrorCustodia):
            consentir(s, codigo, **opciones)
    with pytest.raises(ErrorCustodia):
        s.registrar_consentimiento(codigo, decision=1, version="TEST")


def test_reenvio_no_selecciona_y_no_duplicar_incidencia(sesion, rutas):
    s = sesion
    _, _, r, cs = episodio(s)
    ev = informar(s, cs["H"], "envio-1")
    informar(s, cs["M"], "envio-2")
    with pytest.raises(ErrorCustodia):
        s.registrar_envio(cs["H"], evidencia=ev, referencia="envio-1")
    inc = s.incidencia("DUPLICADO", "evento-1", episodio=r)
    assert s.estado(r) == "REVISION"
    s.actualizar_incidencia(inc, "EN_REVISION")
    s.actualizar_incidencia(inc, "RESUELTA")
    assert inc == s.incidencia("DUPLICADO", "evento-1", episodio=r)
    assert cuenta(rutas[0], "incidencias") == 1
    assert s.estado(r) == "CANDIDATA_CONDICIONAL"
    s.registrar_envio(cs["H"], evidencia=ev, referencia="reenvio")
    assert s.estado(r) == "REVISION" and cuenta(rutas[0], "envios") == 3


def test_retirada_de_episodio_y_global(sesion, rutas):
    s = sesion
    a, b, c, d = personas(s, 4)
    uno, cs = s.nuevo_episodio({"H": a, "M": b})
    dos, otras = s.nuevo_episodio({"H": a, "M": c})
    for codigo in (*cs.values(), *otras.values()):
        consentir(s, codigo)
    reg = s.registro()
    ref = s.retirar(a, episodio=uno)
    assert ref == s.retirar(a, episodio=uno)
    assert all(codigo not in reg for codigo in cs.values())
    assert all(codigo in reg for codigo in otras.values())
    assert s.propagaciones(ref) == {"CUSTODIA"}
    for _ in range(2):
        s.confirmar_propagacion(ref, "ANALISIS")
    assert s.propagaciones(ref) == {"CUSTODIA", "ANALISIS"}
    with pytest.raises(ErrorCustodia):
        s.confirmar_propagacion(ref, "OTRO")
    global_id = s.retirar(a)
    assert s.retirar(a) == global_id != ref
    assert s.estado(uno) == s.estado(dos) == "RETIRADA"
    assert all(codigo not in reg for codigo in otras.values())
    with pytest.raises(ErrorCustodia):
        s.nuevo_episodio({"H": a, "M": d})
    with pytest.raises(ErrorCustodia):
        consentir(s, cs["M"])
    assert cuenta(rutas[0], "retiradas") == 2 and cuenta(rutas[0], "propagaciones") == 3


def test_copia_reaplica_diario_y_desactiva_sesion_vieja(sesion, rutas):
    base, diario, copia, destino = rutas
    s = sesion
    a, _, r, cs = episodio(s)
    _, _, otro, otras = episodio(s)
    for codigo in (*cs.values(), *otras.values()):
        consentir(s, codigo)
    s.copia(copia)
    with pytest.raises(ErrorCustodia):
        s.copia(copia)
    ref = s.retirar(a, episodio=r)
    s.confirmar_propagacion(ref, "EXPORTACIONES")
    s.revocar(otras["M"])
    with Custodia.restaurar(copia, destino, diario) as t:
        assert t.estado(r) == "RETIRADA"
        assert not any(c in t.registro() for c in cs.values())
        assert t.propagaciones(ref) == {"CUSTODIA", "EXPORTACIONES"}
        assert otras["M"] not in t.registro() and otras["H"] in t.registro()
        assert t.estado(otro) == "SIN_ENVIOS"
        with pytest.raises(ErrorCustodia):
            s.estado(r)
        with pytest.raises(ErrorCustodia):
            s.alta()
    with pytest.raises(ErrorCustodia):
        Custodia.abrir(base, diario)
    with Custodia.abrir(destino, diario) as t:
        assert t.retirar(a, episodio=r) == ref
    segundo = destino.with_name("otra.sqlite")
    with Custodia.restaurar(copia, segundo, diario) as t:
        assert t.estado(r) == "RETIRADA"
        assert cuenta(segundo, "retiradas") == 1
        assert cuenta(segundo, "propagaciones") == 2


def test_copia_alterada_clave_incorrecta_diario_ajeno_y_nulo(sesion, rutas, monkeypatch):
    s = sesion
    base, diario, copia, destino = rutas
    s.copia(copia)
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(None, base, diario)
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(copia, base, diario)
    with monkeypatch.context() as mp:
        mp.setenv("TFG_CUSTODIA_HMAC_HEX", secrets.token_hex(32))
        with pytest.raises(ErrorCustodia):
            Custodia.restaurar(copia, destino, diario)
        with pytest.raises(ErrorCustodia):
            Custodia.abrir(base, diario)
    ajeno = diario.with_name("otro.sqlite")
    with Custodia.crear(base.with_name("otra.sqlite"), ajeno):
        pass
    for d in (ajeno, diario.with_name("falta.sqlite")):
        with pytest.raises(ErrorCustodia):
            Custodia.restaurar(copia, destino, d)
        assert not destino.exists()
    with copia.open("ab") as f:
        f.write(b"x")
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(copia, destino, diario)
    assert not destino.exists()
    assert s.alta().startswith("P-")


def test_restaurar_sin_perder_una_negativa_posterior(sesion, rutas):
    s = sesion
    _, diario, copia, destino = rutas
    _, _, _, cs = episodio(s)
    consentir(s, cs["M"])
    s.copia(copia)
    s.registrar_consentimiento(cs["M"], decision=False, version="TEST-2")
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(copia, destino, diario)
    assert not destino.exists() and cs["M"] not in s.registro()


def test_diario_atrasado_o_incompleto_impide_apertura(rutas):
    base, diario = rutas[:2]
    antiguo = diario.with_name("anterior.sqlite")
    with Custodia.crear(base, diario) as s:
        h, _, _, _ = episodio(s)
        shutil.copyfile(diario, antiguo)
        antiguo.chmod(0o600)
        s.retirar(h)
    with pytest.raises(ErrorCustodia):
        Custodia.abrir(base, antiguo)
    with closing(sqlite3.connect(diario)) as db:
        db.execute("DROP TRIGGER no_borrar")
        db.execute("DELETE FROM hechos WHERE seq=1")
        db.commit()
    with pytest.raises(ErrorCustodia):
        Custodia.abrir(base, diario)


def test_retirada_sin_asiento_bloquea_apertura_y_copia(rutas):
    base, diario, copia, _ = rutas
    with Custodia.crear(base, diario) as s:
        pid = personas(s, 1)[0]
        with closing(sqlite3.connect(base)) as externo:
            externo.execute("INSERT INTO retiradas VALUES (?,?,NULL,1)", (secrets.token_hex(16), pid))
            externo.commit()
        with pytest.raises(ErrorCustodia):
            s.copia(copia)
    with pytest.raises(ErrorCustodia):
        Custodia.abrir(base, diario)
    assert not copia.exists()


def test_fallo_en_diario_revierte_las_dos_bases(sesion, rutas):
    s = sesion
    a, _, r, cs = episodio(s)
    consentir(s, cs["H"])
    s._db.execute("CREATE TRIGGER diario.fallo BEFORE INSERT ON hechos WHEN NEW.clase='PROPAGAR' "
                  "BEGIN SELECT RAISE(ABORT,'fallo de prueba'); END")
    with pytest.raises(ErrorCustodia):
        s.retirar(a)
    assert s.estado(r) == "SIN_ENVIOS" and cs["H"] in s.registro()
    assert cuenta(rutas[0], "retiradas") == 0 and cuenta(rutas[1], "hechos") == 0


def test_dos_escritores_una_sola_vigente(sesion, rutas):
    a, _, r, cs = episodio(sesion)
    sesion.revocar(cs["H"])
    barrera = Barrier(2)

    def competir():
        with Custodia.abrir(*rutas[:2]) as local:
            barrera.wait(timeout=15)
            try:
                local.emitir(r, a)
            except ErrorCustodia:
                return False
            return True

    with ThreadPoolExecutor(max_workers=2) as pool:
        resultados = [pool.submit(competir) for _ in range(2)]
        assert sorted(f.result(timeout=30) for f in resultados) == [False, True]
    assert cuenta(rutas[0], "invitaciones") == 3


def test_errores_no_revelan_entradas_ni_rutas(sesion, rutas):
    s = sesion
    _, _, _, cs = episodio(s)
    secreto = "dato-ficticio-privado"
    for llamada in (lambda: s.reconocer(secreto), lambda: s.retirar(secreto),
                    lambda: s.incidencia(secreto, secreto),
                    lambda: s.registrar_envio(cs["M"], evidencia=secreto, referencia=secreto),
                    lambda: Custodia.abrir(rutas[0].with_name(secreto), rutas[1])):
        with pytest.raises(ErrorCustodia) as err:
            llamada()
        assert secreto not in str(err.value) and cs["M"] not in repr(err.value)
        assert str(rutas[0].parent) not in str(err.value)
        assert err.value.__context__ is None
    for codigo in (s.alta(), cs["H"]):
        with pytest.raises(ErrorCustodia):
            s.registrar_consentimiento(cs["M"], decision=True, version=codigo)
        assert codigo.encode("ascii") not in rutas[0].read_bytes()

def test_version_de_aviso_exigida_por_lote(sesion):
    s = sesion
    _, _, _, cs = episodio(s)
    reg = s.registro(version="TEST-1")
    consentir(s, cs["H"])
    s.registrar_consentimiento(cs["M"], decision=True, version="TEST-2")
    assert cs["H"] in reg and cs["M"] not in reg
    assert cs["M"] in s.registro(version="TEST-2")


def test_destino_con_archivos_residuales_no_se_reutiliza(rutas):
    base, diario = rutas[:2]
    resto = base.with_name(base.name + "-wal")
    resto.write_bytes(b"ficticio")
    with pytest.raises(ErrorCustodia):
        Custodia.crear(base, diario)
    assert resto.read_bytes() == b"ficticio" and not base.exists() and not diario.exists()


def test_pend01_registra_version_nueva_y_no_modifica_custodia_anterior(sesion, rutas, tmp_path, monkeypatch):
    from tfg.data.forms_hm import FORM_VERSION
    _, _, _, cs = episodio(sesion)
    informar(sesion, cs["H"], "revision-nueva")
    with sesion._transaccion() as db:
        assert db.execute("SELECT version_formulario FROM envios").fetchall() == [(FORM_VERSION,)]
    old_sql = tmp_path / "schema_antiguo.sql"
    old_sql.write_text(store._SCHEMA.read_text(encoding="utf-8").replace(FORM_VERSION, "PILOT_CSV_20261219"), encoding="utf-8")
    monkeypatch.setattr(store, "_SCHEMA", old_sql)
    antigua = tmp_path / "antigua"; antigua.mkdir(mode=0o700)
    diario = tmp_path / "diario_antiguo"; diario.mkdir(mode=0o700)
    with Custodia.crear(antigua / "base.sqlite", diario / "diario.sqlite") as s:
        _, _, _, codigos = episodio(s)
        ev = consentir(s, codigos["H"])
        with pytest.raises(ErrorCustodia, match="revisión anterior"):
            s.registrar_envio(codigos["H"], evidencia=ev, referencia="no-mezclar")
        with s._transaccion() as db:
            assert db.execute("SELECT count(*) FROM envios").fetchone() == (0,)
