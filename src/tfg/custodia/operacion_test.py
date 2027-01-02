"""Adaptación E1 v1 aditiva. Solo recibe referencias opacas, roles y códigos privados."""
import hmac
import re

from . import servicios as sv
from .store import _exigir, _mac


def vincular(s, config, registro, *, crear):
    _exigir(config.entorno == "TEST")
    sv.validar_correspondencia_sesion_config(s, config)
    with s._transaccion(escritura=crear) as db:
        _exigir(db.execute("SELECT entorno FROM gestor_vinculo_entorno").fetchone() == ("TEST",))
        if crear:
            _exigir(not db.execute("SELECT 1 FROM personas").fetchone())
            db.execute("CREATE TABLE registro_test_v1(id TEXT PRIMARY KEY, generacion TEXT NOT NULL) STRICT")
            db.execute("INSERT INTO registro_test_v1 SELECT ?,generacion FROM instancia", (registro,))
            db.execute("""CREATE TABLE operaciones_test_v1(
                operacion TEXT PRIMARY KEY CHECK(length(operacion)=48),
                episodio TEXT NOT NULL UNIQUE REFERENCES episodios,
                sello BLOB NOT NULL) STRICT""")
            for accion in ("DELETE", "UPDATE"):
                db.execute(f"""CREATE TRIGGER proteger_operacion_{accion} BEFORE {accion}
                    ON operaciones_test_v1 BEGIN SELECT RAISE(ABORT,'Operación inmutable'); END""")
            db.execute("""CREATE TABLE reemisiones_test_v1(
                anterior TEXT PRIMARY KEY REFERENCES invitaciones,
                nueva TEXT NOT NULL UNIQUE REFERENCES invitaciones,
                sello BLOB NOT NULL) STRICT""")
            db.execute("""CREATE TABLE perdidas_test_v1(
                invitacion TEXT PRIMARY KEY REFERENCES invitaciones, sello BLOB NOT NULL) STRICT""")
        _exigir(db.execute("SELECT registro_test_v1.id FROM registro_test_v1 "
                           "JOIN instancia USING(generacion)").fetchone() == (registro,))


def _firma(s, db, operacion, rid, revision):
    miembros = db.execute("SELECT role_hm,person_id FROM miembros WHERE relationship_id=? "
                          "ORDER BY role_hm", (rid,)).fetchall()
    _exigir(len(miembros) == 2)
    return _mac(s._key, "e0-operacion-v1", operacion, rid, miembros, revision)


def comprobante(s, db, operacion, revision):
    fila = db.execute("SELECT episodio,sello FROM operaciones_test_v1 WHERE operacion=?", (operacion,)).fetchone()
    if fila:
        _exigir(hmac.compare_digest(fila[1], _firma(s, db, operacion, fila[0], revision)))
    return fila[0] if fila else None


def registrar(s, operacion, seleccion, revision):
    """El llamador mantiene el bloqueo administrativo hasta conciliar el resultado."""
    with s._lote_recepcion() as db:
        _exigir(db.execute("SELECT entorno FROM gestor_vinculo_entorno").fetchone() == ("TEST",))
        _exigir(re.fullmatch("[0-9a-f]{48}", operacion))
        _exigir(re.fullmatch("[0-9a-f]{48}", revision))
        _exigir(not comprobante(s, db, operacion, revision))
        _exigir(set(seleccion) == {"H", "M"})
        personas, personales = {}, {}
        for rol, (modo, codigo) in seleccion.items():
            if modo == "NUEVA" and codigo is None:
                alta = sv.alta_participante(s)
                personas[rol] = alta["person_id"]
                personales[rol] = alta["codigo_personal"]
            else:
                _exigir(modo == "EXISTENTE" and isinstance(codigo, str))
                personas[rol] = sv.reconocer_participante(s, codigo)["person_id"]
        _exigir(not db.execute("SELECT 1 FROM incidencias WHERE estado <> 'RESUELTA' AND "
                               "(relationship_id IS NULL OR relationship_id IN "
                               "(SELECT relationship_id FROM miembros WHERE person_id IN (?,?)))",
                               (personas["H"], personas["M"])).fetchone(), "Incidencia pendiente")
        ep = sv.registrar_episodio(s, personas["H"], personas["M"])
        rid = ep["relationship_id"]
        db.execute("INSERT INTO operaciones_test_v1 VALUES (?,?,?)",
                   (operacion, rid, _firma(s, db, operacion, rid, revision)))
        return personales, ep["invitaciones_emitidas"]


def revocar_perdida(s, episodio, rol, iid):
    """Comprobar el último estado, revocar y acreditar la causa en el mismo commit del diario."""
    with s._transaccion(eventos=True) as db:
        _exigir(db.execute("SELECT entorno FROM gestor_vinculo_entorno").fetchone() == ("TEST",))
        _exigir(db.execute("SELECT 1 FROM operaciones_test_v1 WHERE episodio=?", (episodio,)).fetchone())
        actual, _ = vigente(s, db, episodio, rol)
        _exigir(actual == iid)
        s._evento("REVOCAR", iid)
        db.execute("INSERT INTO perdidas_test_v1 VALUES (?,?)",
                   (iid, _mac(s._key, "e0-perdida-v1", episodio, rol, iid)))


def exigir_perdida(s, db, episodio, rol, iid):
    fila = db.execute("SELECT sello FROM perdidas_test_v1 WHERE invitacion=?", (iid,)).fetchone()
    _exigir(fila and hmac.compare_digest(fila[0], _mac(s._key, "e0-perdida-v1", episodio, rol, iid)),
            "Revocación sin comprobante de pérdida")


def registrar_cambio(s, db, anterior, nueva):
    firma = _mac(s._key, "e0-reemision-v1", anterior, nueva)
    db.execute("INSERT INTO reemisiones_test_v1 VALUES (?,?,?)", (anterior, nueva, firma))


def cambio_acreditado(s, db, anterior, nueva):
    fila = db.execute("SELECT sello FROM reemisiones_test_v1 WHERE anterior=? AND nueva=?",
                      (anterior, nueva)).fetchone()
    return bool(fila and hmac.compare_digest(fila[0], _mac(s._key, "e0-reemision-v1", anterior, nueva)))


def vigente(s, db, episodio, rol):
    from .consultas import _estado_episodio_en_tx

    estado = _estado_episodio_en_tx(db, episodio, s._hay_cuarentena(db))
    _exigir(estado in ("SIN_ENVIOS", "FALTA_INFORME"), "Episodio bloqueado")
    _exigir(not db.execute("SELECT 1 FROM incidencias WHERE relationship_id IS NULL "
                           "AND estado <> 'RESUELTA'").fetchone())
    fila = db.execute("""SELECT invitation_id,person_id FROM invitaciones_abiertas i
        WHERE relationship_id=? AND role_hm=?
        AND NOT EXISTS (SELECT 1 FROM envios WHERE invitation_id=i.invitation_id)
        AND NOT EXISTS (SELECT 1 FROM consentimientos WHERE invitation_id=i.invitation_id)""",
                      (episodio, rol)).fetchone()
    _exigir(fila, "Invitación no disponible")
    return fila
