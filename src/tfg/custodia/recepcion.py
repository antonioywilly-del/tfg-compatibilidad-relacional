"""Recepción TEST de Forms A, con deduplicación nativa y confirmación atómica."""
from __future__ import annotations

from . import ntfs

from collections import Counter, defaultdict
from contextlib import contextmanager, ExitStack
from dataclasses import dataclass
import hmac
import json
from pathlib import Path

from tfg.data import forms_hm
from tfg.data.forms_api import _leer_test
from .store import Custodia, ErrorCustodia, _exigir, _mac, _reservar, _ruta, _uri


@dataclass
class Resumen:
    """Contadores de este recorrido. No contiene respuestas ni claves de enlace."""

    leidas: int = 0
    altas: int = 0
    repetidas: int = 0
    ediciones: int = 0
    reenvios: int = 0
    negativas: int = 0
    sin_evidencia: int = 0
    revision: int = 0
    sin_recuerdo: int = 0
    omisiones: int = 0
    pares_concordantes: int = 0


# No usar executescript en una transacción iniciada por el almacén.
_TABLAS = (
    """CREATE TABLE IF NOT EXISTS forms_control (
        formulario BLOB PRIMARY KEY CHECK(length(formulario)=32),
        contrato BLOB NOT NULL CHECK(length(contrato)=32),
        ultima_ns INTEGER NOT NULL,
        revisiones INTEGER NOT NULL
    ) STRICT""",
    """CREATE TABLE IF NOT EXISTS forms_historial (
        formulario BLOB NOT NULL, nativa BLOB NOT NULL, revision BLOB NOT NULL UNIQUE,
        creada_ns INTEGER NOT NULL, enviada_ns INTEGER NOT NULL,
        estado TEXT NOT NULL CHECK(estado IN ('ACEPTADA','EDICION','REENVIO','NEGATIVA',
                    'SIN_EVIDENCIA','CODIGO_INVALIDO','FORMATO','CONSENTIMIENTO','REVISION')),
        envio_id TEXT UNIQUE REFERENCES envios,
        PRIMARY KEY (formulario,nativa,revision),
        CHECK((estado='ACEPTADA') = (envio_id IS NOT NULL)),
        CHECK(enviada_ns >= creada_ns)
    ) STRICT""",
    """CREATE UNIQUE INDEX IF NOT EXISTS forms_un_original ON forms_historial(formulario,nativa)
        WHERE envio_id IS NOT NULL""",
    """CREATE TRIGGER forms_no_cambiar BEFORE UPDATE ON forms_historial
       BEGIN SELECT RAISE(ABORT,'Conservar revisión original'); END""",
    """CREATE TRIGGER forms_no_borrar BEFORE DELETE ON forms_historial
       BEGIN SELECT RAISE(ABORT,'Conservar revisión original'); END""",
    """CREATE VIEW forms_cuarentena AS
        SELECT i.huella_invitacion,i.relationship_id FROM forms_historial h
        JOIN envios e USING(envio_id) JOIN invitaciones i USING(invitation_id)
        WHERE EXISTS (SELECT 1 FROM forms_historial x WHERE x.formulario=h.formulario
                      AND x.nativa=h.nativa AND x.estado='EDICION')""",
    """CREATE TABLE IF NOT EXISTS recepcion.identidad (
        id INTEGER PRIMARY KEY CHECK(id=1), sello BLOB NOT NULL
    ) STRICT""",
    """CREATE TABLE IF NOT EXISTS recepcion.informes (
        revision BLOB PRIMARY KEY, entrada TEXT NOT NULL, control TEXT NOT NULL,
        t0 TEXT NOT NULL, t1 TEXT NOT NULL, firma BLOB NOT NULL
    ) STRICT""",
)


def _json(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _integridad(s, db):
    # Un respaldo de custodia no sustituye al fichero privado de respuestas.
    esperadas = {
        r[0]
        for r in db.execute(
            "SELECT revision FROM forms_historial WHERE envio_id IS NOT NULL"
        ).fetchall()
    }
    filas = db.execute(
        "SELECT revision, entrada, control, t0, t1, firma FROM recepcion.informes"
    ).fetchall()
    _exigir(len(filas) == len(esperadas))
    vistas = set()
    for rev, *datos, firma in filas:
        _exigir(rev in esperadas and rev not in vistas)
        _exigir(
            isinstance(firma, bytes)
            and len(firma) == 32
            and hmac.compare_digest(_mac(s._key, "informe", rev.hex(), *datos), firma)
        )
        vistas.add(rev)
    _exigir(vistas == esperadas)


@contextmanager
def _almacen(s, archivo):
    db = s._db
    nueva = not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' "
                           "AND name='forms_control'").fetchone()
    ruta = _ruta(archivo, existente=not nueva)
    _exigir(ruta.parent not in (s._dir_clave, *(p.parent for p in s._archivos)))
    _exigir(ruta.parent.stat().st_dev == s._archivos[0].stat().st_dev)
    with ExitStack() as limpiar:
        if nueva:
            _reservar(ruta, limpiar)
        db.execute("ATTACH DATABASE ? AS recepcion", (_uri(ruta),))
        try:
            _exigir(db.execute("PRAGMA recepcion.journal_mode=DELETE").fetchone() == ("delete",))
            db.execute("PRAGMA recepcion.synchronous=FULL")
            _exigir(db.execute("PRAGMA recepcion.synchronous").fetchone() == (2,))
            with s._lote_recepcion():
                sello = _mac(s._key, "recepcion", s._estado("main.instancia")[0])
                if nueva:
                    for ddl in _TABLAS:
                        db.execute(ddl)
                    db.execute("INSERT INTO recepcion.identidad VALUES (1,?)", (sello,))
                _exigir(db.execute("SELECT sello FROM recepcion.identidad").fetchall() == [(sello,)])
                _integridad(s, db)
                yield db
                _integridad(s, db)
            limpiar.pop_all()
        finally:
            if db.in_transaction:
                db.rollback()
            db.execute("DETACH DATABASE recepcion")


def _guardar_informe(s, rev, bundle):
    # Los identificadores y el response_id sintético del adaptador quedan fuera del fichero.
    omitir = {"relationship_id", "person_id", "response_id", "role_hm"}
    tablas = ("Entrada", "control_respuesta", "t0_persona", "t1_persona")
    datos = [_json({k: v for k, v in bundle.tables[t][0].items() if k not in omitir}) for t in tablas]
    firma = _mac(s._key, "informe", rev.hex(), *datos)
    s._db.execute("INSERT INTO recepcion.informes VALUES (?,?,?,?,?,?)", (rev, *datos, firma))


def _adaptar(s, filas, version):
    try:
        return forms_hm.ingest_forms_rows(
            filas, s.registro(version=version), form_version=forms_hm.FORM_VERSION,
            consent_version=version, compute_derived=False)
    except (ValueError, KeyError):
        # Algunos errores originales contienen valores del cuestionario.
        return None


def _admitir(s, r, rev, version, repetida, resumen):
    codigo = r.fila["codigo"]
    if not forms_hm.INVITATION_CODE_RE.fullmatch(codigo):
        return "CODIGO_INVALIDO", None
    db = s._db
    info = db.execute(
        "SELECT invitation_id,relationship_id,emitida_utc FROM invitaciones_abiertas "
        "WHERE huella_invitacion=?", (s._huella(codigo),)).fetchone()
    if not info:
        return "CODIGO_INVALIDO", None
    inv, episodio, emision = info
    if emision > r.creada // 1_000_000_000:
        return "CODIGO_INVALIDO", None
    if repetida or db.execute("SELECT 1 FROM envios WHERE invitation_id=?", (inv,)).fetchone():
        s.incidencia("REENVIO", rev.hex(), episodio=episodio)
        return "REENVIO", None

    # No renovar por importación una evidencia denegada, caducada o con otra versión.
    if db.execute("SELECT 1 FROM consentimientos WHERE invitation_id=?", (inv,)).fetchone():
        actual = db.execute("SELECT evidence_id FROM autorizadas WHERE invitation_id=? "
                            "AND version=? AND desde<=?", (inv, version, int(r.fecha.timestamp()))).fetchone()
        if not actual:
            s.incidencia("CONSENTIMIENTO", rev.hex(), episodio=episodio)
            return "CONSENTIMIENTO", None
        evidencia = actual[0]
    else:
        evidencia = s.registrar_consentimiento(codigo, decision=True, version=version, desde=r.fecha)
    bundle = _adaptar(s, [r.fila], version)
    if bundle is None:
        s.incidencia("REVISION", rev.hex(), episodio=episodio)
        return "REVISION", None
    envio = s.registrar_envio(codigo, evidencia=evidencia, referencia=rev.hex(), fecha=r.fecha)
    _guardar_informe(s, rev, bundle)
    ruta = bundle.tables["Entrada"][0]["ruta_t1"]
    resumen.sin_recuerdo += int(ruta == "sin_recuerdo")
    resumen.omisiones += int(ruta == "omision")
    return "ACEPTADA", envio


def _episodio(s, envio):
    return s._db.execute("SELECT relationship_id FROM envios JOIN invitaciones USING(invitation_id) "
                         "WHERE envio_id=?", (envio,)).fetchone()[0]


def _pares(s, episodios, vistas, version, resumen):
    for episodio in episodios:
        # Filtrar Q14 y bloqueos antes de agrupar para no perder otros pares del lote.
        if s.estado(episodio) != "CANDIDATA_CONDICIONAL":
            continue
        refs = s._db.execute("""SELECT h.revision FROM forms_historial h JOIN envios USING(envio_id)
                                JOIN invitaciones USING(invitation_id) WHERE relationship_id=?""",
                             (episodio,)).fetchall()
        filas = [vistas[rev] for (rev,) in refs if rev in vistas]
        if len(filas) != 2:
            s.incidencia("VINCULACION", "barrido-incompleto", episodio=episodio)
            continue
        bundle = _adaptar(s, filas, version)
        if bundle is None:
            s.incidencia("TEMPORAL", "contraste-hm", episodio=episodio)
        elif bundle.warnings:
            s.incidencia("REVISION", "advertencia-hm", episodio=episodio)
        else:
            resumen.pares_concordantes += 1


def _confirmar(db, form, contrato):
    ultima, n = db.execute("SELECT coalesce(max(enviada_ns),0),count(*) FROM forms_historial "
                           "WHERE formulario=?", (form,)).fetchone()
    db.execute("""INSERT INTO forms_control VALUES(?,?,?,?)
                  ON CONFLICT(formulario) DO UPDATE SET ultima_ns=excluded.ultima_ns,
                  revisiones=excluded.revisiones WHERE revisiones<>excluded.revisiones""",
               (form, contrato, ultima, n))


def _procesar(s, db, manifest, vistos):
    # The questionnaire version is a genuine instrument boundary. Never update historical tables
    # in place or accept the new version into a pre-revision database.
    esquema_envios = db.execute("SELECT sql FROM main.sqlite_master WHERE type='table' AND name='envios'").fetchone()
    _exigir(bool(esquema_envios and forms_hm.FORM_VERSION in esquema_envios[0]),
             "Custodia de una revisión anterior: conserve su historial y prepare una instancia TEST nueva para el instrumento vigente")
    resumen = Resumen(leidas=len(vistos))
    form = _mac(s._key, "formulario", manifest["form_id"])
    contrato = _mac(s._key, "contrato", _json(manifest))
    previo = db.execute("SELECT contrato FROM forms_control WHERE formulario=?", (form,)).fetchone()
    _exigir(not previo or previo == (contrato,), "Revisar versión del contrato de recepción")
    grupos = defaultdict(dict)
    codigos = defaultdict(set)
    vistas = {}
    for r in vistos:
        ref = _mac(s._key, "nativa", manifest["form_id"], r.nativa)
        rev = _mac(s._key, "revision", ref.hex(), r.creada, r.enviada, r.control, _json(r.fila))
        if rev in grupos[ref]:
            resumen.repetidas += 1
            continue
        grupos[ref][rev] = r
        if r.fila:
            codigos[r.fila["codigo"]].add(ref)
            vistas[rev] = r.fila

    episodios = set()
    for ref, revisiones in grupos.items():
        historial = dict(db.execute(
            "SELECT revision,envio_id FROM forms_historial WHERE formulario=? AND nativa=?", (form, ref)))
        original = next((e for e in historial.values() if e), None)
        anterior = _episodio(s, original) if original else None
        for rev, r in revisiones.items():
            if rev in historial:
                resumen.repetidas += 1
                continue
            envio = None
            if historial or len(revisiones) > 1 or r.control == "EDICION":
                estado = "EDICION"
                s.incidencia("EDICION", rev.hex(), episodio=anterior)
                resumen.ediciones += 1
            elif r.control == "NEGATIVA":
                estado = r.control
                resumen.negativas += 1
            elif r.control == "SIN_EVIDENCIA":
                estado = r.control
                resumen.sin_evidencia += 1
                s.incidencia("CONSENTIMIENTO", rev.hex())
            elif r.control == "FORMATO":
                estado = r.control
                s.incidencia("REVISION", rev.hex())
                resumen.revision += 1
            else:
                repetida = len(codigos[r.fila["codigo"]]) > 1
                estado, envio = _admitir(s, r, rev, manifest["notice_version"], repetida, resumen)
                if envio:
                    episodios.add(_episodio(s, envio))
                    resumen.altas += 1
                elif estado == "REENVIO":
                    resumen.reenvios += 1
                else:
                    resumen.revision += 1
                    if estado == "CODIGO_INVALIDO":
                        s.incidencia("CODIGO_INVALIDO", rev.hex())
            db.execute("INSERT INTO forms_historial VALUES (?,?,?,?,?,?,?)",
                       (form, ref, rev, r.creada, r.enviada, estado, envio))
    _pares(s, episodios, vistas, manifest["notice_version"], resumen)
    _confirmar(db, form, contrato)
    return resumen


def _verificar_vinculo_entorno_db(s: Custodia, db, entorno_manifiesto: str) -> None:
    """Si la custodia tiene sello de entorno en gestor_vinculo_entorno, exige coincidencia exacta."""
    tiene = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='gestor_vinculo_entorno'"
    ).fetchone()
    if not tiene:
        # Base legada TEST previa a P3-A: solo compatible con manifiestos TEST.
        _exigir(entorno_manifiesto == "TEST", "Base sin vínculo de entorno solo admitida en TEST")
        return
    fila = db.execute(
        "SELECT entorno, instancia_id, version_contrato, sello FROM gestor_vinculo_entorno WHERE id=1"
    ).fetchone()
    _exigir(fila is not None, "Vínculo de entorno ausente o inválido")
    ent_db, inst_id, ver_contrato, sello = fila
    uuid = s._estado("main.instancia")[0]
    esperado = _mac(s._key, "vinculo-entorno", uuid, ent_db, inst_id, ver_contrato)
    _exigir(
        isinstance(sello, bytes) and len(sello) == 32 and hmac.compare_digest(esperado, sello),
        "Sello de vínculo de entorno inválido",
    )
    _exigir(ent_db == entorno_manifiesto, "Entorno del manifiesto incompatible con la instancia de custodia")


def recibir_test(
    s: Custodia,
    archivo: Path,
    formulario: dict,
    manifiesto: dict,
    listar,
    *,
    entorno_esperado: str | None = None,
) -> Resumen:
    """Recorrer todas las páginas de la fuente ficticia (TEST o PREPRODUCCION). Solo las novedades se dan de alta.

    listar(**parametros) devuelve un diccionario de responses.list. No se usan
    credenciales, no hay cliente de red y los tokens no se guardan.
    """
    try:
        # Evitar callbacks de E/S dentro de la transacción y no avanzar tras una página parcial.
        registros = list(_leer_test(formulario, manifiesto, listar, entorno_esperado=entorno_esperado))
        with _almacen(s, archivo) as db:
            _verificar_vinculo_entorno_db(s, db, str(manifiesto.get("entorno") or ""))
            return _procesar(s, db, manifiesto, registros)
    except ntfs.BloqueoNTFS:
        raise
    except Exception:
        # No exponer la excepción de la fuente, ni respuestas, rutas, tokens o identificadores.
        pass
    raise ErrorCustodia("Recepción TEST interrumpida. Revisar lote, contrato y almacenes privados")
