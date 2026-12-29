"""Consultas seguras de solo lectura sobre las tablas reales del backend de custodia.

No crea una segunda base maestra ni estados persistentes paralelos.
Nunca devuelve códigos en claro, huellas HMAC, respuestas del cuestionario ni valores RAS.
"""
from __future__ import annotations

from datetime import datetime, timezone
import time
from typing import Any

from .store import Custodia, ErrorCustodia, _exigir

DESTINOS_PROPAGACION = ("CUSTODIA", "RECEPCION", "ANALISIS", "EXPORTACIONES")
TIPOS_INCIDENCIA = (
    "REENVIO",
    "DUPLICADO",
    "EDICION",
    "CODIGO_INVALIDO",
    "CONSENTIMIENTO",
    "VINCULACION",
    "TEMPORAL",
    "Q14",
    "REVISION",
)
ESTADOS_INCIDENCIA = ("ACTIVA", "EN_REVISION", "RESUELTA")

_DESCRIPCION_TIPO_INCIDENCIA = {
    "REENVIO": "Reenvío detectado con una invitación ya utilizada (en revisión sin seleccionar)",
    "DUPLICADO": "Evento o envío duplicado registrado para control",
    "EDICION": "Edición posterior detectada en Forms; respuesta en cuarentena (pendiente de regla aprobada)",
    "CODIGO_INVALIDO": "Código desconocido, revocado, bloqueado o previo a la emisión",
    "CONSENTIMIENTO": "Evidencia de consentimiento ausente, insuficiente o incompatible",
    "VINCULACION": "Incidencia de vinculación o barrido incompleto del episodio",
    "TEMPORAL": "Discordancia temporal o de calendario entre los dos miembros del episodio",
    "Q14": "Par repetido en más de un episodio (Q14; pendiente de regla aprobada)",
    "REVISION": "Incidencia general de revisión o advertencia H/M",
}


def _iso_utc(epoch: int | None) -> str | None:
    if epoch is None:
        return None
    return datetime.fromtimestamp(int(epoch), tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _tiene_tabla(db, nombre: str) -> bool:
    return (
        db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (nombre,),
        ).fetchone()
        is not None
    )


def _tiene_vista(db, nombre: str) -> bool:
    return (
        db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='view' AND name=?",
            (nombre,),
        ).fetchone()
        is not None
    )


def _estado_episodio_en_tx(db, relationship_id: str, hay_cuarentena: bool) -> str:
    fila = db.execute(
        "SELECT estado FROM control_episodio WHERE relationship_id=?",
        (relationship_id,),
    ).fetchone()
    _exigir(fila is not None, "Episodio no encontrado")
    estado = fila[0]
    if estado not in ("RETIRADA", "REVISION_Q14") and hay_cuarentena:
        if db.execute(
            "SELECT 1 FROM forms_cuarentena WHERE relationship_id=?",
            (relationship_id,),
        ).fetchone():
            return "REVISION"
    return estado


def _invitaciones_en_cuarentena(db, hay_cuarentena: bool) -> set[str]:
    if not hay_cuarentena:
        return set()
    filas = db.execute(
        """SELECT DISTINCT i.invitation_id
           FROM forms_cuarentena q
           JOIN invitaciones i USING(huella_invitacion)"""
    ).fetchall()
    return {r[0] for r in filas}


def _episodios_en_cuarentena(db, hay_cuarentena: bool) -> set[str]:
    if not hay_cuarentena:
        return set()
    filas = db.execute("SELECT DISTINCT relationship_id FROM forms_cuarentena").fetchall()
    return {r[0] for r in filas}


def estado_sesion(s: Custodia) -> dict[str, Any]:
    """Devuelve metadatos seguros de integridad y contadores básicos sin secretos."""
    with s._transaccion() as db:
        user_version = db.execute("PRAGMA main.user_version").fetchone()[0]
        integridad_main = db.execute("PRAGMA main.integrity_check").fetchall() == [("ok",)]
        integridad_diario = db.execute("PRAGMA diario.integrity_check").fetchall() == [("ok",)]
        fk_main = not db.execute("PRAGMA main.foreign_key_check").fetchall()
        fk_diario = not db.execute("PRAGMA diario.foreign_key_check").fetchall()
        fila_inst = db.execute("SELECT revision, secuencia FROM main.instancia WHERE id=1").fetchone()
        hay_e2 = _tiene_tabla(db, "forms_control")
        hay_notas = _tiene_tabla(db, "gestor_notas_incidencia")
        hechos_diario = db.execute("SELECT count(*) FROM diario.hechos").fetchone()[0]
        return {
            "user_version": user_version,
            "revision": fila_inst[0],
            "secuencia_diario": fila_inst[1],
            "hechos_diario": hechos_diario,
            "integridad_ok": integridad_main and integridad_diario and fk_main and fk_diario,
            "integridad_base": integridad_main and fk_main,
            "integridad_diario": integridad_diario and fk_diario,
            "recepcion_e2_inicializada": hay_e2,
            "notas_administrativas_activas": hay_notas,
        }


def listar_participantes(s: Custodia) -> list[dict[str, Any]]:
    """Lista referencias internas seudónimas y estado de participantes sin códigos ni PII."""
    with s._transaccion() as db:
        filas = db.execute(
            """SELECT p.person_id,
                      p.alta_utc,
                      (SELECT m.role_hm FROM miembros m WHERE m.person_id = p.person_id LIMIT 1) AS rol_fijado,
                      (SELECT count(*) FROM miembros m WHERE m.person_id = p.person_id) AS num_episodios,
                      EXISTS (
                          SELECT 1 FROM retiradas r
                          WHERE r.person_id = p.person_id AND r.relationship_id IS NULL
                      ) AS retirada_global,
                      (SELECT count(*) FROM retiradas r
                       WHERE r.person_id = p.person_id AND r.relationship_id IS NOT NULL) AS retiradas_episodio
               FROM personas p
               ORDER BY p.alta_utc ASC, p.person_id ASC"""
        ).fetchall()
        return [
            {
                "person_id": r[0],
                "alta_utc": r[1],
                "rol_fijado": r[2],
                "num_episodios": r[3],
                "retirada_global": bool(r[4]),
                "retiradas_episodio": r[5],
                "estado": "RETIRADA_GLOBAL" if r[4] else "ACTIVA",
            }
            for r in filas
        ]


def detalle_participante(s: Custodia, person_id: str) -> dict[str, Any]:
    """Consulta el estado seudónimo de un participante existente y sus episodios."""
    with s._transaccion() as db:
        persona = db.execute(
            "SELECT person_id, alta_utc FROM personas WHERE person_id=?",
            (person_id,),
        ).fetchone()
        _exigir(persona is not None, "Participante no encontrado")
        hay_q = _tiene_vista(db, "forms_cuarentena")
        retirada_global = db.execute(
            "SELECT withdrawal_id, fecha_utc FROM retiradas WHERE person_id=? AND relationship_id IS NULL",
            (person_id,),
        ).fetchone()
        miembros = db.execute(
            """SELECT m.relationship_id, m.role_hm, e.pair_id, e.alta_utc
               FROM miembros m
               JOIN episodios e USING(relationship_id)
               WHERE m.person_id=?
               ORDER BY e.alta_utc ASC, m.relationship_id ASC""",
            (person_id,),
        ).fetchall()
        episodios = []
        rol_fijado = None
        for rid, rol, pair_id, alta_utc in miembros:
            rol_fijado = rol
            episodios.append(
                {
                    "relationship_id": rid,
                    "pair_id": pair_id,
                    "role_hm": rol,
                    "alta_utc": alta_utc,
                    "estado": _estado_episodio_en_tx(db, rid, hay_q),
                }
            )
        return {
            "person_id": persona[0],
            "alta_utc": persona[1],
            "rol_fijado": rol_fijado,
            "retirada_global": retirada_global is not None,
            "retirada_global_id": retirada_global[0] if retirada_global else None,
            "retirada_global_utc": _iso_utc(retirada_global[1]) if retirada_global else None,
            "estado": "RETIRADA_GLOBAL" if retirada_global else "ACTIVA",
            "episodios": episodios,
        }


def listar_pares(s: Custodia) -> list[dict[str, Any]]:
    """Lista pares canónicos no ordenados y señala si tienen repetición Q14."""
    with s._transaccion() as db:
        filas = db.execute(
            """SELECT p.pair_id, p.person_a_id, p.person_b_id, count(e.relationship_id) AS n_ep
               FROM pares p
               LEFT JOIN episodios e USING(pair_id)
               GROUP BY p.pair_id
               ORDER BY n_ep DESC, p.pair_id ASC"""
        ).fetchall()
        return [
            {
                "pair_id": r[0],
                "person_a_id": r[1],
                "person_b_id": r[2],
                "num_episodios": r[3],
                "en_q14": r[3] > 1,
            }
            for r in filas
        ]


def listar_episodios(s: Custodia) -> list[dict[str, Any]]:
    """Lista todos los episodios con estado real del backend (incl. Q14, retirada y cuarentena)."""
    with s._transaccion() as db:
        hay_q = _tiene_vista(db, "forms_cuarentena")
        en_cuarentena = _episodios_en_cuarentena(db, hay_q)
        bloqueados = {r[0] for r in db.execute("SELECT relationship_id FROM bloqueos").fetchall()}
        filas = db.execute(
            """SELECT e.relationship_id,
                      e.pair_id,
                      e.alta_utc,
                      (SELECT m.person_id FROM miembros m
                       WHERE m.relationship_id = e.relationship_id AND m.role_hm = 'H') AS miembro_h,
                      (SELECT m.person_id FROM miembros m
                       WHERE m.relationship_id = e.relationship_id AND m.role_hm = 'M') AS miembro_m,
                      (SELECT count(*) FROM episodios e2 WHERE e2.pair_id = e.pair_id) AS ep_en_par,
                      (SELECT count(*) FROM invitaciones i
                       WHERE i.relationship_id = e.relationship_id AND i.revocada_utc IS NULL) AS inv_vigentes,
                      (SELECT count(*) FROM invitaciones i
                       WHERE i.relationship_id = e.relationship_id AND i.revocada_utc IS NOT NULL) AS inv_revocadas,
                      (SELECT count(*) FROM envios ev
                       JOIN invitaciones i USING(invitation_id)
                       WHERE i.relationship_id = e.relationship_id) AS total_envios,
                      (SELECT count(*) FROM incidencias inc
                       WHERE inc.relationship_id = e.relationship_id AND inc.estado <> 'RESUELTA') AS inc_abiertas
               FROM episodios e
               ORDER BY e.alta_utc ASC, e.relationship_id ASC"""
        ).fetchall()
        salida = []
        for r in filas:
            rid = r[0]
            estado = _estado_episodio_en_tx(db, rid, hay_q)
            salida.append(
                {
                    "relationship_id": rid,
                    "pair_id": r[1],
                    "alta_utc": r[2],
                    "estado": estado,
                    "miembro_h": r[3],
                    "miembro_m": r[4],
                    "episodios_en_par": r[5],
                    "en_q14": r[5] > 1,
                    "retirado": rid in bloqueados,
                    "en_cuarentena": rid in en_cuarentena,
                    "invitaciones_vigentes": r[6],
                    "invitaciones_revocadas": r[7],
                    "total_envios": r[8],
                    "incidencias_abiertas": r[9],
                }
            )
        return salida


def _estado_consentimiento_invitacion(
    ultimo_cons: tuple | None,
    *,
    revocada_utc: int | None,
    episodio_bloqueado: bool,
    en_cuarentena: bool,
    ahora: int,
) -> str:
    if episodio_bloqueado:
        return "RETIRADO"
    if en_cuarentena:
        return "EN_CUARENTENA"
    if ultimo_cons is None:
        return "NO_RECIBIDO"
    _, _, _, desde, hasta, decision = ultimo_cons
    if decision == 0:
        return "NEGATIVO"
    if hasta is not None and hasta <= ahora:
        return "CADUCADO"
    if desde > ahora:
        return "PENDIENTE_VIGENCIA"
    if revocada_utc is not None:
        return "REVOCADA"
    return "VALIDO"


def listar_invitaciones(
    s: Custodia,
    *,
    episodio: str | None = None,
    solo_vigentes: bool = False,
) -> list[dict[str, Any]]:
    """Consulta invitaciones y su estado de consentimiento sin exponer códigos ni huellas."""
    with s._transaccion() as db:
        hay_q = _tiene_vista(db, "forms_cuarentena")
        inv_cuarentena = _invitaciones_en_cuarentena(db, hay_q)
        bloqueados = {r[0] for r in db.execute("SELECT relationship_id FROM bloqueos").fetchall()}
        ahora = int(time.time())
        sql = """
            SELECT i.invitation_id, i.relationship_id, i.person_id, m.role_hm,
                   i.emitida_utc, i.revocada_utc,
                   (SELECT count(*) FROM envios e WHERE e.invitation_id = i.invitation_id) AS n_envios
            FROM invitaciones i
            JOIN miembros m USING(relationship_id, person_id)
        """
        args: list[Any] = []
        if episodio is not None:
            sql += " WHERE i.relationship_id=?"
            args.append(episodio)
        sql += " ORDER BY i.emitida_utc ASC, i.invitation_id ASC"
        filas = db.execute(sql, args).fetchall()
        salida = []
        for inv_id, rid, pid, rol, emitida, revocada, n_envios in filas:
            bloqueado = rid in bloqueados
            cuarentena = inv_id in inv_cuarentena
            if revocada is not None:
                estado_inv = "REVOCADA"
            elif bloqueado:
                estado_inv = "BLOQUEADA_RETIRADA"
            elif cuarentena:
                estado_inv = "CUARENTENA"
            else:
                estado_inv = "VIGENTE"
            if solo_vigentes and estado_inv != "VIGENTE":
                continue
            ultimo_cons = db.execute(
                """SELECT evidence_id, ambito, version, desde, hasta, decision
                   FROM consentimientos
                   WHERE invitation_id=?
                   ORDER BY orden DESC LIMIT 1""",
                (inv_id,),
            ).fetchone()
            estado_cons = _estado_consentimiento_invitacion(
                ultimo_cons,
                revocada_utc=revocada,
                episodio_bloqueado=bloqueado,
                en_cuarentena=cuarentena,
                ahora=ahora,
            )
            salida.append(
                {
                    "invitation_id": inv_id,
                    "relationship_id": rid,
                    "person_id": pid,
                    "role_hm": rol,
                    "emitida_utc": _iso_utc(emitida),
                    "revocada_utc": _iso_utc(revocada),
                    "estado_invitacion": estado_inv,
                    "estado_consentimiento": estado_cons,
                    "version_consentimiento": ultimo_cons[2] if ultimo_cons else None,
                    "vigencia_desde_utc": _iso_utc(ultimo_cons[3]) if ultimo_cons else None,
                    "vigencia_hasta_utc": _iso_utc(ultimo_cons[4]) if ultimo_cons else None,
                    "num_envios": n_envios,
                }
            )
        return salida


def consultar_consentimientos(
    s: Custodia,
    *,
    episodio: str | None = None,
    invitation_id: str | None = None,
) -> dict[str, Any]:
    """Consulta existencia, versión, vigencia y estado de consentimientos por episodio/invitación."""
    with s._transaccion() as db:
        hay_q = _tiene_vista(db, "forms_cuarentena")
        hay_e2 = _tiene_tabla(db, "forms_historial")
        inv_cuarentena = _invitaciones_en_cuarentena(db, hay_q)
        bloqueados = {r[0] for r in db.execute("SELECT relationship_id FROM bloqueos").fetchall()}
        ahora = int(time.time())

        sql = """
            SELECT i.invitation_id, i.relationship_id, i.person_id, m.role_hm,
                   i.emitida_utc, i.revocada_utc
            FROM invitaciones i
            JOIN miembros m USING(relationship_id, person_id)
        """
        condiciones, args = [], []
        if episodio is not None:
            condiciones.append("i.relationship_id=?")
            args.append(episodio)
        if invitation_id is not None:
            condiciones.append("i.invitation_id=?")
            args.append(invitation_id)
        if condiciones:
            sql += " WHERE " + " AND ".join(condiciones)
        sql += " ORDER BY i.relationship_id ASC, m.role_hm ASC, i.emitida_utc ASC"

        registros = []
        for inv_id, rid, pid, rol, emitida, revocada in db.execute(sql, args).fetchall():
            bloqueado = rid in bloqueados
            cuarentena = inv_id in inv_cuarentena
            historial = db.execute(
                """SELECT evidence_id, ambito, version, desde, hasta, decision
                   FROM consentimientos
                   WHERE invitation_id=?
                   ORDER BY orden ASC""",
                (inv_id,),
            ).fetchall()
            ultimo = historial[-1] if historial else None
            estado = _estado_consentimiento_invitacion(
                ultimo,
                revocada_utc=revocada,
                episodio_bloqueado=bloqueado,
                en_cuarentena=cuarentena,
                ahora=ahora,
            )
            registros.append(
                {
                    "invitation_id": inv_id,
                    "relationship_id": rid,
                    "person_id": pid,
                    "role_hm": rol,
                    "emitida_utc": _iso_utc(emitida),
                    "revocada_utc": _iso_utc(revocada),
                    "estado_consentimiento": estado,
                    "existe_evidencia": ultimo is not None,
                    "evidence_id_vigente": ultimo[0] if ultimo else None,
                    "ambito": ultimo[1] if ultimo else None,
                    "version": ultimo[2] if ultimo else None,
                    "desde_utc": _iso_utc(ultimo[3]) if ultimo else None,
                    "hasta_utc": _iso_utc(ultimo[4]) if ultimo else None,
                    "decision": bool(ultimo[5]) if ultimo else None,
                    "num_evidencias_registradas": len(historial),
                }
            )

        resumen_recepcion = {"negativas_no_vinculadas": 0, "sin_evidencia_insuficiente": 0, "rechazos_consentimiento": 0}
        if hay_e2:
            conteos = dict(
                db.execute("SELECT estado, count(*) FROM forms_historial GROUP BY estado").fetchall()
            )
            resumen_recepcion = {
                "negativas_no_vinculadas": conteos.get("NEGATIVA", 0),
                "sin_evidencia_insuficiente": conteos.get("SIN_EVIDENCIA", 0),
                "rechazos_consentimiento": conteos.get("CONSENTIMIENTO", 0),
            }

        return {
            "registros": registros,
            "resumen_recepcion_no_vinculada": resumen_recepcion,
        }


def _notas_de_incidencias(db, incident_ids: list[str]) -> dict[str, list[dict[str, Any]]]:
    if not incident_ids or not _tiene_tabla(db, "gestor_notas_incidencia"):
        return {}
    placeholders = ",".join("?" for _ in incident_ids)
    filas = db.execute(
        f"""SELECT incident_id, accion, codigo_motivo, detalle_sanitizado, fecha_utc
            FROM gestor_notas_incidencia
            WHERE incident_id IN ({placeholders})
            ORDER BY nota_id ASC""",
        incident_ids,
    ).fetchall()
    mapa: dict[str, list[dict[str, Any]]] = {}
    for inc_id, accion, motivo, detalle, fecha in filas:
        mapa.setdefault(inc_id, []).append(
            {
                "accion": accion,
                "codigo_motivo": motivo,
                "detalle_sanitizado": detalle,
                "fecha_utc": _iso_utc(fecha),
            }
        )
    return mapa


def listar_incidencias(
    s: Custodia,
    *,
    episodio: str | None = None,
    estado: str | None = None,
) -> list[dict[str, Any]]:
    """Lista incidencias abiertas y cerradas con motivo sanitizado y notas administrativas."""
    if estado is not None:
        _exigir(estado in ESTADOS_INCIDENCIA, "Estado de incidencia no válido")
    with s._transaccion() as db:
        hay_q = _tiene_vista(db, "forms_cuarentena")
        sql = "SELECT incident_id, tipo, relationship_id, estado, alta_utc FROM incidencias"
        condiciones, args = [], []
        if episodio is not None:
            condiciones.append("relationship_id=?")
            args.append(episodio)
        if estado is not None:
            condiciones.append("estado=?")
            args.append(estado)
        if condiciones:
            sql += " WHERE " + " AND ".join(condiciones)
        sql += " ORDER BY alta_utc ASC, incident_id ASC"
        filas = db.execute(sql, args).fetchall()
        notas = _notas_de_incidencias(db, [f[0] for f in filas])
        salida = []
        for inc_id, tipo, rid, est, alta in filas:
            estado_ep = _estado_episodio_en_tx(db, rid, hay_q) if rid else None
            bloqueo_no_resoluble = tipo in ("EDICION", "Q14")
            salida.append(
                {
                    "incident_id": inc_id,
                    "tipo": tipo,
                    "relationship_id": rid,
                    "estado": est,
                    "alta_utc": alta,
                    "motivo_sanitizado": _DESCRIPCION_TIPO_INCIDENCIA.get(tipo, "Incidencia controlada"),
                    "estado_episodio": estado_ep,
                    "bloqueo_pendiente_regla": bloqueo_no_resoluble,
                    "notas_administrativas": notas.get(inc_id, []),
                }
            )
        return salida


def detalle_episodio(s: Custodia, relationship_id: str) -> dict[str, Any]:
    """Consulta segura de un episodio y sus dos miembros sin códigos, respuestas ni RAS."""
    with s._transaccion() as db:
        ep = db.execute(
            "SELECT relationship_id, pair_id, alta_utc FROM episodios WHERE relationship_id=?",
            (relationship_id,),
        ).fetchone()
        _exigir(ep is not None, "Episodio no encontrado")
        hay_q = _tiene_vista(db, "forms_cuarentena")
        estado = _estado_episodio_en_tx(db, relationship_id, hay_q)
        ep_en_par = db.execute(
            "SELECT count(*) FROM episodios WHERE pair_id=?",
            (ep[1],),
        ).fetchone()[0]
        bloqueado = (
            db.execute(
                "SELECT 1 FROM bloqueos WHERE relationship_id=?",
                (relationship_id,),
            ).fetchone()
            is not None
        )
        en_cuarentena = relationship_id in _episodios_en_cuarentena(db, hay_q)
        inv_cuarentena = _invitaciones_en_cuarentena(db, hay_q)
        ahora = int(time.time())

        miembros_out = {}
        for rol, pid in db.execute(
            "SELECT role_hm, person_id FROM miembros WHERE relationship_id=? ORDER BY role_hm",
            (relationship_id,),
        ).fetchall():
            invs = []
            for inv_id, emitida, revocada in db.execute(
                """SELECT invitation_id, emitida_utc, revocada_utc
                   FROM invitaciones
                   WHERE relationship_id=? AND person_id=?
                   ORDER BY emitida_utc ASC""",
                (relationship_id, pid),
            ).fetchall():
                ultimo_cons = db.execute(
                    """SELECT evidence_id, ambito, version, desde, hasta, decision
                       FROM consentimientos WHERE invitation_id=? ORDER BY orden DESC LIMIT 1""",
                    (inv_id,),
                ).fetchone()
                n_envios = db.execute(
                    "SELECT count(*) FROM envios WHERE invitation_id=?",
                    (inv_id,),
                ).fetchone()[0]
                cuar = inv_id in inv_cuarentena
                estado_inv = (
                    "REVOCADA"
                    if revocada is not None
                    else "BLOQUEADA_RETIRADA"
                    if bloqueado
                    else "CUARENTENA"
                    if cuar
                    else "VIGENTE"
                )
                invs.append(
                    {
                        "invitation_id": inv_id,
                        "emitida_utc": _iso_utc(emitida),
                        "revocada_utc": _iso_utc(revocada),
                        "estado_invitacion": estado_inv,
                        "estado_consentimiento": _estado_consentimiento_invitacion(
                            ultimo_cons,
                            revocada_utc=revocada,
                            episodio_bloqueado=bloqueado,
                            en_cuarentena=cuar,
                            ahora=ahora,
                        ),
                        "version_consentimiento": ultimo_cons[2] if ultimo_cons else None,
                        "num_envios": n_envios,
                    }
                )
            miembros_out[rol] = {
                "person_id": pid,
                "role_hm": rol,
                "invitaciones": invs,
                "total_envios": sum(x["num_envios"] for x in invs),
            }

        incidencias = db.execute(
            "SELECT incident_id, tipo, estado, alta_utc FROM incidencias WHERE relationship_id=? ORDER BY alta_utc ASC",
            (relationship_id,),
        ).fetchall()
        retiradas = db.execute(
            """SELECT r.withdrawal_id, r.person_id, r.relationship_id, r.fecha_utc
               FROM retiradas r
               JOIN miembros m ON m.person_id = r.person_id AND m.relationship_id = ?
               WHERE r.relationship_id IS NULL OR r.relationship_id = ?
               ORDER BY r.fecha_utc ASC""",
            (relationship_id, relationship_id),
        ).fetchall()

        return {
            "relationship_id": ep[0],
            "pair_id": ep[1],
            "alta_utc": ep[2],
            "estado": estado,
            "en_q14": ep_en_par > 1,
            "episodios_en_par": ep_en_par,
            "retirado": bloqueado,
            "en_cuarentena": en_cuarentena,
            "candidato_condicional": estado == "CANDIDATA_CONDICIONAL",
            "nota_elegibilidad": (
                "CANDIDATA_CONDICIONAL en custodia NO equivale a elegible para X/y: "
                "los filtros de concordancia H/M, RAS 7/7, T0 y componentes se evalúan al exportar."
            ),
            "miembros": miembros_out,
            "incidencias": [
                {
                    "incident_id": i[0],
                    "tipo": i[1],
                    "estado": i[2],
                    "alta_utc": i[3],
                    "motivo_sanitizado": _DESCRIPCION_TIPO_INCIDENCIA.get(i[1], "Incidencia controlada"),
                }
                for i in incidencias
            ],
            "retiradas_que_afectan": [
                {
                    "withdrawal_id": r[0],
                    "person_id": r[1],
                    "alcance": "GLOBAL" if r[2] is None else "EPISODIO",
                    "fecha_utc": _iso_utc(r[3]),
                }
                for r in retiradas
            ],
        }


def episodios_afectados_retirada(
    s: Custodia,
    person_id: str,
    *,
    episodio: str | None = None,
) -> list[dict[str, Any]]:
    """Previsualiza los episodios que quedarían bloqueados por una retirada."""
    with s._transaccion() as db:
        _exigir(
            db.execute("SELECT 1 FROM personas WHERE person_id=?", (person_id,)).fetchone() is not None,
            "Participante no encontrado",
        )
        hay_q = _tiene_vista(db, "forms_cuarentena")
        if episodio is not None:
            fila = db.execute(
                "SELECT relationship_id, role_hm FROM miembros WHERE relationship_id=? AND person_id=?",
                (episodio, person_id),
            ).fetchone()
            _exigir(fila is not None, "El participante no pertenece al episodio indicado")
            filas = [fila]
        else:
            filas = db.execute(
                "SELECT relationship_id, role_hm FROM miembros WHERE person_id=? ORDER BY relationship_id",
                (person_id,),
            ).fetchall()
        return [
            {
                "relationship_id": rid,
                "role_hm": rol,
                "estado_actual": _estado_episodio_en_tx(db, rid, hay_q),
            }
            for rid, rol in filas
        ]


def listar_retiradas(s: Custodia) -> list[dict[str, Any]]:
    """Lista retiradas registradas con propagaciones confirmadas y pendientes."""
    with s._transaccion() as db:
        filas = db.execute(
            """SELECT withdrawal_id, person_id, relationship_id, fecha_utc
               FROM retiradas
               ORDER BY fecha_utc ASC, withdrawal_id ASC"""
        ).fetchall()
        salida = []
        for wid, pid, rid, fecha in filas:
            props = {
                r[0]: _iso_utc(r[1])
                for r in db.execute(
                    "SELECT destino, fecha_utc FROM propagaciones WHERE withdrawal_id=?",
                    (wid,),
                ).fetchall()
            }
            if rid is None:
                afectados = [
                    r[0]
                    for r in db.execute(
                        "SELECT relationship_id FROM miembros WHERE person_id=? ORDER BY relationship_id",
                        (pid,),
                    ).fetchall()
                ]
            else:
                afectados = [rid]
            salida.append(
                {
                    "withdrawal_id": wid,
                    "person_id": pid,
                    "relationship_id": rid,
                    "alcance": "GLOBAL" if rid is None else "EPISODIO",
                    "fecha_utc": _iso_utc(fecha),
                    "episodios_bloqueados": afectados,
                    "propagaciones_confirmadas": sorted(props.keys()),
                    "propagaciones_detalle_utc": props,
                    "propagaciones_pendientes": [d for d in DESTINOS_PROPAGACION if d not in props],
                }
            )
        return salida


def panel_seguimiento(s: Custodia) -> dict[str, Any]:
    """Cifras agregadas del panel de seguimiento usando los estados reales del backend."""
    with s._transaccion() as db:
        hay_q = _tiene_vista(db, "forms_cuarentena")
        hay_e2 = _tiene_tabla(db, "forms_historial")

        n_personas = db.execute("SELECT count(*) FROM personas").fetchone()[0]
        n_ret_global = db.execute(
            "SELECT count(*) FROM retiradas WHERE relationship_id IS NULL"
        ).fetchone()[0]
        n_pares = db.execute("SELECT count(*) FROM pares").fetchone()[0]
        n_pares_q14 = db.execute(
            "SELECT count(*) FROM (SELECT pair_id FROM episodios GROUP BY pair_id HAVING count(*) > 1)"
        ).fetchone()[0]
        n_inv_total = db.execute("SELECT count(*) FROM invitaciones").fetchone()[0]
        n_inv_rev = db.execute(
            "SELECT count(*) FROM invitaciones WHERE revocada_utc IS NOT NULL"
        ).fetchone()[0]
        n_inv_abiertas = db.execute("SELECT count(*) FROM invitaciones_abiertas").fetchone()[0]
        inv_cuar = _invitaciones_en_cuarentena(db, hay_q)
        # Invitaciones válidas operativas = abiertas (no revocadas ni retiradas) y fuera de cuarentena
        n_inv_validas = sum(
            1
            for (inv_id,) in db.execute("SELECT invitation_id FROM invitaciones_abiertas").fetchall()
            if inv_id not in inv_cuar
        )
        n_envios = db.execute("SELECT count(*) FROM envios").fetchone()[0]

        estados_ep: dict[str, int] = {
            "SIN_ENVIOS": 0,
            "FALTA_INFORME": 0,
            "CANDIDATA_CONDICIONAL": 0,
            "REVISION": 0,
            "REVISION_Q14": 0,
            "RETIRADA": 0,
        }
        episodio_ids = [r[0] for r in db.execute("SELECT relationship_id FROM episodios").fetchall()]
        for rid in episodio_ids:
            est = _estado_episodio_en_tx(db, rid, hay_q)
            estados_ep[est] = estados_ep.get(est, 0) + 1

        inc_por_estado = dict(
            db.execute("SELECT estado, count(*) FROM incidencias GROUP BY estado").fetchall()
        )
        n_retiradas = db.execute("SELECT count(*) FROM retiradas").fetchone()[0]
        n_prop_pend = 0
        for (wid,) in db.execute("SELECT withdrawal_id FROM retiradas").fetchall():
            confirmadas = db.execute(
                "SELECT count(*) FROM propagaciones WHERE withdrawal_id=?",
                (wid,),
            ).fetchone()[0]
            n_prop_pend += max(0, len(DESTINOS_PROPAGACION) - confirmadas)

        historial_e2: dict[str, int] = {}
        respuestas_recibidas = n_envios
        if hay_e2:
            historial_e2 = dict(
                db.execute("SELECT estado, count(*) FROM forms_historial GROUP BY estado").fetchall()
            )
            respuestas_recibidas = sum(historial_e2.values())

        episodios_con_ambos = db.execute(
            """SELECT count(*) FROM (
                   SELECT i.relationship_id
                   FROM envios e
                   JOIN invitaciones i USING(invitation_id)
                   GROUP BY i.relationship_id
                   HAVING count(*) >= 2
               )"""
        ).fetchone()[0]

        respuestas_aceptadas = historial_e2.get("ACEPTADA", n_envios)
        respuestas_en_cuarentena = historial_e2.get("EDICION", 0)
        respuestas_rechazadas_total = sum(
            historial_e2.get(k, 0)
            for k in (
                "CODIGO_INVALIDO",
                "NEGATIVA",
                "SIN_EVIDENCIA",
                "CONSENTIMIENTO",
                "FORMATO",
                "REENVIO",
                "REVISION",
            )
        )

        ultima_sync = None
        if _tiene_tabla(db, "gestor_sync_google"):
            row = db.execute(
                """SELECT sync_id, fecha_utc, form_id, estado, huella_verificada,
                          paginas, descargadas, aceptadas, repetidas, rechazadas,
                          en_cuarentena, ausentes_inesperadas, ausentes_retiradas,
                          detalle_sanitizado
                   FROM gestor_sync_google
                   ORDER BY sync_id DESC LIMIT 1"""
            ).fetchone()
            if row is not None:
                ultima_sync = {
                    "sync_id": row[0],
                    "fecha_utc": _iso_utc(row[1]),
                    "form_id": row[2],
                    "estado": row[3],
                    "huella_verificada": row[4],
                    "paginas": row[5],
                    "descargadas": row[6],
                    "aceptadas": row[7],
                    "repetidas": row[8],
                    "rechazadas": row[9],
                    "en_cuarentena": row[10],
                    "ausentes_inesperadas": row[11],
                    "ausentes_retiradas": row[12],
                    "detalle_sanitizado": row[13],
                }

        pendientes_respuesta = estados_ep["SIN_ENVIOS"] * 2 + estados_ep["FALTA_INFORME"]

        return {
            "participantes": n_personas,
            "participantes_retirados_globales": n_ret_global,
            "pares": n_pares,
            "pares_repetidos_q14": n_pares_q14,
            "episodios_total": len(episodio_ids),
            "episodios_por_estado": estados_ep,
            "episodios_con_ambos_informes": episodios_con_ambos,
            "episodios_candidatos_condicionales": estados_ep["CANDIDATA_CONDICIONAL"],
            "episodios_en_revision_total": estados_ep["REVISION"] + estados_ep["REVISION_Q14"],
            "episodios_en_revision": estados_ep["REVISION"],
            "episodios_revision_q14": estados_ep["REVISION_Q14"],
            "episodios_retirados": estados_ep["RETIRADA"],
            "episodios_pendientes_sin_envios": estados_ep["SIN_ENVIOS"],
            "episodios_pendientes_falta_informe": estados_ep["FALTA_INFORME"],
            "episodios_pendientes_total": estados_ep["SIN_ENVIOS"] + estados_ep["FALTA_INFORME"],
            "invitaciones_total": n_inv_total,
            "invitaciones_validas": n_inv_validas,
            "invitaciones_abiertas_sin_filtro_cuarentena": n_inv_abiertas,
            "invitaciones_revocadas": n_inv_rev,
            "invitaciones_en_cuarentena": len(inv_cuar),
            "envios_vinculados": n_envios,
            "respuestas_recibidas_total": respuestas_recibidas,
            "respuestas_aceptadas": respuestas_aceptadas,
            "respuestas_rechazadas_total": respuestas_rechazadas_total,
            "respuestas_en_cuarentena": respuestas_en_cuarentena,
            "respuestas_pendientes_estimadas": pendientes_respuesta,
            "historial_recepcion_e2": historial_e2,
            "ultima_sincronizacion_google": ultima_sync,
            "incidencias_activas": inc_por_estado.get("ACTIVA", 0),
            "incidencias_en_revision": inc_por_estado.get("EN_REVISION", 0),
            "incidencias_resueltas": inc_por_estado.get("RESUELTA", 0),
            "retiradas_total": n_retiradas,
            "propagaciones_pendientes": n_prop_pend,
            "nota_diferencia_estados": (
                "CANDIDATA_CONDICIONAL significa dos envíos válidos sin bloqueos en custodia. "
                "La elegibilidad final para X/y (concordancia H/M, RAS 7/7, T0 y componentes) "
                "y la vigencia del dataset exportable solo se determinan al procesar/exportar y "
                "comprobar con vigente_test."
            ),
        }


def estado_sincronizacion_google(s: Custodia, *, limite: int = 10) -> dict[str, Any]:
    """Devuelve el historial reciente de sincronizaciones Google Forms TEST sin datos íntimos."""
    with s._transaccion() as db:
        hay_sync = _tiene_tabla(db, "gestor_sync_google")
        hay_ctrl = _tiene_tabla(db, "forms_control")
        formularios_control = (
            db.execute("SELECT count(*), coalesce(sum(revisiones), 0) FROM forms_control").fetchone()
            if hay_ctrl
            else (0, 0)
        )
        if not hay_sync:
            return {
                "sincronizaciones_registradas": 0,
                "exitosas": 0,
                "fallidas": 0,
                "formularios_en_forms_control": formularios_control[0],
                "revisiones_en_forms_control": formularios_control[1],
                "ultima_sincronizacion": None,
                "recientes": [],
            }
        totales = dict(
            db.execute("SELECT estado, count(*) FROM gestor_sync_google GROUP BY estado").fetchall()
        )
        filas = db.execute(
            """SELECT sync_id, fecha_utc, form_id, estado, huella_verificada,
                      paginas, descargadas, aceptadas, repetidas, rechazadas,
                      en_cuarentena, ausentes_inesperadas, ausentes_retiradas,
                      detalle_sanitizado
               FROM gestor_sync_google
               ORDER BY sync_id DESC LIMIT ?""",
            (max(1, int(limite)),),
        ).fetchall()
        recientes = [
            {
                "sync_id": r[0],
                "fecha_utc": _iso_utc(r[1]),
                "form_id": r[2],
                "estado": r[3],
                "huella_verificada": r[4],
                "paginas": r[5],
                "descargadas": r[6],
                "aceptadas": r[7],
                "repetidas": r[8],
                "rechazadas": r[9],
                "en_cuarentena": r[10],
                "ausentes_inesperadas": r[11],
                "ausentes_retiradas": r[12],
                "detalle_sanitizado": r[13],
            }
            for r in filas
        ]
        n_total = sum(totales.values())
        n_ok = totales.get("OK", 0)
        return {
            "sincronizaciones_registradas": n_total,
            "exitosas": n_ok,
            "fallidas": n_total - n_ok,
            "conteo_por_estado": totales,
            "formularios_en_forms_control": formularios_control[0],
            "revisiones_en_forms_control": formularios_control[1],
            "ultima_sincronizacion": recientes[0] if recientes else None,
            "recientes": recientes,
        }


def resultados_agregados_importacion(s: Custodia) -> dict[str, Any]:
    """Resumen agregado P2.06 de importación sin contenido íntimo ni códigos completos."""
    panel = panel_seguimiento(s)
    sync = estado_sincronizacion_google(s, limite=5)
    hist = panel["historial_recepcion_e2"]
    ult = sync["ultima_sincronizacion"]
    return {
        "entorno": "TEST",
        "ultima_sincronizacion": ult,
        "descargadas_ultima_sync": ult["descargadas"] if ult else 0,
        "repetidas_ultima_sync": ult["repetidas"] if ult else 0,
        "ausentes_inesperadas_ultima_sync": ult["ausentes_inesperadas"] if ult else 0,
        "ausentes_retiradas_ultima_sync": ult["ausentes_retiradas"] if ult else 0,
        "respuestas_en_historial_total": panel["respuestas_recibidas_total"],
        "respuestas_aceptadas": panel["respuestas_aceptadas"],
        "respuestas_rechazadas_total": panel["respuestas_rechazadas_total"],
        "respuestas_rechazadas_desglose": {
            "codigos_invalidos": hist.get("CODIGO_INVALIDO", 0),
            "negativas_no_vinculadas": hist.get("NEGATIVA", 0),
            "sin_evidencia": hist.get("SIN_EVIDENCIA", 0),
            "consentimiento_incompatible": hist.get("CONSENTIMIENTO", 0),
            "formato_invalido": hist.get("FORMATO", 0),
            "reenvios_invitacion_usada": hist.get("REENVIO", 0),
            "revision_datos": hist.get("REVISION", 0),
        },
        "respuestas_en_cuarentena_ediciones": panel["respuestas_en_cuarentena"],
        "invitaciones_en_cuarentena": panel["invitaciones_en_cuarentena"],
        "episodios_total": panel["episodios_total"],
        "episodios_con_ambos_informes": panel["episodios_con_ambos_informes"],
        "episodios_candidatos_condicionales": panel["episodios_candidatos_condicionales"],
        "episodios_pendientes_total": panel["episodios_pendientes_total"],
        "episodios_pendientes_sin_envios": panel["episodios_pendientes_sin_envios"],
        "episodios_pendientes_falta_informe": panel["episodios_pendientes_falta_informe"],
        "episodios_en_revision": panel["episodios_en_revision"],
        "episodios_revision_q14": panel["episodios_revision_q14"],
        "episodios_retirados": panel["episodios_retirados"],
        "incidencias_activas": panel["incidencias_activas"],
        "incidencias_en_revision": panel["incidencias_en_revision"],
        "sincronizaciones_exitosas": sync["exitosas"],
        "sincronizaciones_fallidas": sync["fallidas"],
    }
