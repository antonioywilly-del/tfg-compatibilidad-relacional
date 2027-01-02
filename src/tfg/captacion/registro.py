"""Registro privado E0. Nunca se adjunta a la conexión de custodia."""
from contextlib import contextmanager, closing
import hmac
import json
import os
import sqlite3
import stat

from tfg.custodia import config, ntfs, operacion_test as e1, servicios as sv
from tfg.custodia.store import ErrorCustodia, _exigir, _mac, _publica, _uri
from .contrato import DESTINOS, PERFIL, URL, ahora, opaco, Simulado, Transporte, _unico


def _privado(p):
    _exigir(not p.is_symlink() and not p.is_junction())
    ntfs.exigir(p)
    if os.name == "posix":
        st = p.stat()
        _exigir(st.st_uid == os.getuid() and not st.st_mode & 0o077)
        _exigir(p.is_dir() or (stat.S_ISREG(st.st_mode) and st.st_nlink == 1))


def _identidad(rutas):
    resultado = []
    for p in rutas:
        _privado(p.parent)
        _privado(p)
        st = p.stat()
        _exigir(stat.S_ISREG(st.st_mode) and st.st_nlink == 1)
        resultado.append((st.st_dev, st.st_ino))
    _exigir(resultado[0][0] == resultado[1][0] and resultado[0] != resultado[1])
    return tuple(resultado)


def _sello(db, clave):
    """Autenticar el contenido lógico y el esquema antes de interpretar el JSON."""
    firma = hmac.new(clave, digestmod="sha256")
    for consulta in (
        "SELECT * FROM main.sqlite_schema ORDER BY rowid",
        "SELECT * FROM control.sqlite_schema ORDER BY rowid",
        "SELECT * FROM registro ORDER BY rowid",
        "SELECT rowid,* FROM casos ORDER BY rowid",
        "SELECT rowid,* FROM historial ORDER BY rowid",
    ):
        firma.update(consulta.encode())
        for fila in db.execute(consulta):
            firma.update(json.dumps(fila, ensure_ascii=True).encode("ascii"))
    return firma.digest()


def _config(raiz):
    return config.construir_config_desde_raiz(
        raiz / "custodia", instancia_id="test-e0-local", google_form_url=URL,
        version_aviso_defecto="TEST-P1")


def _verificar_perfil(ruta, esperado):
    config.validar_ruta_externa_segura(ruta)
    _privado(ruta)
    try:
        datos = json.loads(ruta.read_text("utf8"), object_pairs_hook=_unico)
    except (ValueError, OSError):
        raise ErrorCustodia("Perfil TEST ilegible") from None
    _exigir(json.dumps(datos, sort_keys=True) == json.dumps(esperado, sort_keys=True),
            "Perfil distinto de la instancia TEST aislada")


@contextmanager
def abrir(raiz, *, nueva=False):
    from .servicio import Captacion

    raiz = config.validar_ruta_externa_segura(raiz, es_directorio=True)
    carpeta = raiz / "administracion"
    archivo = carpeta / "registro.sqlite"
    testigo = raiz / "control_e0" / "testigo.sqlite"
    perfil = carpeta / "perfil.json"
    if nueva:
        _exigir(not raiz.exists(), "Use una raíz nueva")
        config.crear_directorio_privado(carpeta)
        config.escribir_archivo_privado(perfil, json.dumps(PERFIL))
        config.escribir_archivo_privado(archivo, b"")
        config.escribir_archivo_privado(testigo, b"")
    for p in (raiz, carpeta, archivo):
        config.validar_ruta_externa_segura(p, es_directorio=p.is_dir())
        _privado(p)
    _exigir(testigo.is_file(), "Falta el testigo de integridad. No reutilice ensayos anteriores")
    config.validar_ruta_externa_segura(testigo)
    rutas = (archivo, testigo)
    identidad = _identidad(rutas)
    _verificar_perfil(perfil, PERFIL)
    c = _config(raiz)
    perfil_e1 = raiz / "custodia/config.json"
    if nueva:
        sv.inicializar_custodia(c, generar_clave=True, ruta_config_json=perfil_e1)
    _verificar_perfil(perfil_e1, c.to_dict())
    with sv.abrir_custodia(c) as s, closing(sqlite3.connect(_uri(archivo), uri=True, isolation_level=None)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("ATTACH DATABASE ? AS control", (_uri(testigo),))
        for esquema in ("main", "control"):
            _exigir(db.execute(f"PRAGMA {esquema}.journal_mode=DELETE").fetchone() == ("delete",))
            db.execute(f"PRAGMA {esquema}.synchronous=FULL")
            _exigir(db.execute(f"PRAGMA {esquema}.synchronous").fetchone() == (2,))
        _exigir(_identidad(rutas) == identidad)
        if nueva:
            db.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE control.testigo(id INTEGER PRIMARY KEY CHECK(id=1), sello BLOB NOT NULL) STRICT;
                CREATE TABLE registro(id TEXT PRIMARY KEY) STRICT;
                CREATE TABLE casos(origen TEXT PRIMARY KEY, ref TEXT NOT NULL UNIQUE, datos TEXT NOT NULL) STRICT;
                CREATE TABLE historial(ref TEXT, posicion INTEGER, tipo TEXT, fecha TEXT, resultado TEXT,
                                       intento TEXT) STRICT;
            """)
            db.execute("INSERT INTO registro VALUES (?)", (opaco(),))
        filas = db.execute("SELECT id FROM registro").fetchall()
        _exigir(len(filas) == 1)
        registro = filas[0][0]
        clave = _mac(s._key, "e0-integridad-v2", registro)
        if nueva:
            db.execute("INSERT INTO control.testigo VALUES (1,?)", (_sello(db, clave),))
            db.commit()
        e1.vincular(s, c, registro, crear=nueva)
        gestor = Captacion(db, s, c, rutas, identidad, clave)
        try:
            with gestor._tx():
                pass
            yield gestor
        finally:
            gestor._secretos.clear()


def tareas(d, motivo):
    d["estado"] = motivo
    d["tareas"] = dict.fromkeys(DESTINOS, "PENDIENTE")


class Registro:
    def __init__(self, db, s, c, rutas, identidad, clave):
        self.db, self.s, self.c, self.archivo = db, s, c, rutas[0]
        self._rutas, self._identidad, self._clave = rutas, identidad, clave
        self.transporte: Transporte = Simulado()
        self._secretos = {}

    def _evento(self, d, i, tipo, resultado):
        mensaje = tipo.removeprefix("conciliar_")
        intento = d["personas"][i-1].get("intento_" + mensaje) if i else None
        self.db.execute("INSERT INTO historial VALUES (?,?,?,?,?,?)",
                        (d["ref"], i, tipo, ahora(), resultado, intento))

    def _guardar(self, d):
        datos = json.dumps(d)
        self.db.execute("UPDATE casos SET datos=? WHERE ref=? AND datos<>?", (datos, d["ref"], datos))

    def _sincronizar(self, d):
        """Reconstruye solo referencias. Una interrupción nunca recupera secretos."""
        with self.s._lote_recepcion() as db:
            rid = e1.comprobante(self.s, db, d["ref"], d.get("revision"))
            if not rid:
                _exigir(not d["episodio"])
                return
            if not d["episodio"]:
                _exigir(d["estado"] == "REVISADA", "Revisar el registro administrativo desactualizado")
                d.update(episodio=rid, estado="EMITIDA")
                self._evento(d, 0, "episodio", "REGISTRADO")
            _exigir(d["episodio"] == rid)
            estado = self.s.estado(rid)
            d["control"] = estado
            if estado == "RETIRADA" and d["estado"] != "RETIRADA":
                tareas(d, "RETIRADA")
                self._evento(d, 0, "propagacion", "PENDIENTE")
            for i, p in enumerate(d["personas"], 1):
                fila = db.execute("SELECT invitation_id FROM invitaciones_abiertas WHERE "
                                  "relationship_id=? AND role_hm=?", (rid, p["rol"])).fetchone()
                actual = fila[0] if fila else None
                if not p.get("iid"):
                    original = db.execute("SELECT i.invitation_id FROM invitaciones i JOIN miembros m "
                                          "USING(relationship_id,person_id) WHERE relationship_id=? "
                                          "AND role_hm=? ORDER BY i.rowid LIMIT 1", (rid, p["rol"])).fetchone()
                    _exigir(original)
                    p.update(iid=original[0], perdida=None)
                if actual and p["iid"] != actual:
                    if p["perdida"] == p["iid"] and e1.cambio_acreditado(self.s, db, p["iid"], actual):
                        p.update(iid=actual, invitacion="PENDIENTE", perdida=None)
                        self._evento(d, i, "invitacion", "REEMISION_RECUPERADA")
                    elif d["estado"] == "EMITIDA":
                        d["estado"] = "REVISION"
                        self._evento(d, i, "invitacion", "CAMBIO_EXTERNO")
                p["vigente"] = actual == p["iid"]

    @contextmanager
    def _tx(self, ref=None):
        _exigir(self.c.entorno == "TEST" and self.c.google_form_url == URL)
        _exigir(_identidad(self._rutas) == self._identidad)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            testigo = self.db.execute("SELECT sello FROM control.testigo WHERE id=1").fetchone()
            _exigir(testigo and hmac.compare_digest(testigo[0], _sello(self.db, self._clave)),
                    "Registro administrativo alterado o desactualizado")
            cambios = self.db.total_changes
            d = None
            if ref is not None:
                fila = self.db.execute("SELECT datos FROM casos WHERE ref=?", (ref,)).fetchone()
                _exigir(fila, "Solicitud desconocida")
                d = json.loads(fila[0])
                self._sincronizar(d)
            yield d
            if d:
                self._guardar(d)
            if self.db.total_changes != cambios:
                self.db.execute("UPDATE control.testigo SET sello=? WHERE id=1", (_sello(self.db, self._clave),))
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    @_publica
    def panel(self):
        salida = []
        with self._tx():
            for datos, in self.db.execute("SELECT datos FROM casos ORDER BY rowid").fetchall():
                d = json.loads(datos)
                self._sincronizar(d)
                self._guardar(d)
                campos = ("contacto", "confirmacion", "fecha", "rol", "modo", "personal", "enlace",
                          "invitacion", "vigente", "cierre", "intento_contacto", "intento_personal",
                          "intento_enlace", "intento_invitacion", "intento_cierre")
                salida.append({k: d.get(k) for k in ("ref", "estado", "episodio", "control", "tareas")})
                salida[-1]["personas"] = [{k: p.get(k) for k in campos} for p in d["personas"]]
        return salida

    @_publica
    def historial(self, ref):
        with self._tx(ref):
            return self.db.execute("SELECT posicion,tipo,fecha,resultado,intento FROM historial "
                                   "WHERE ref=? ORDER BY rowid", (ref,)).fetchall()
