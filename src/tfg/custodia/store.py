"""Custodia de ensayo H/M en disco. No acepta cuestionarios ni construye Q."""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import contextmanager, ExitStack
from datetime import datetime
from functools import wraps
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time

from tfg.data.contract_hm import ROLES_HM
from tfg.data.forms_hm import INVITATION_CODE_RE, FORM_VERSION

_ROOT = Path(__file__).resolve().parents[3]
_SCHEMA = _ROOT / "configs" / "custodia_piloto.sql"
_ENV = "TFG_CUSTODIA_HMAC_HEX"
_LETRAS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
_PERSONAL = re.compile(r"P-[A-HJ-NP-Z2-9]{4}(?:-[A-HJ-NP-Z2-9]{4}){3}")
_VERSION = re.compile(r"[A-Za-z0-9._-]{1,48}")
_DIARIO = """
CREATE TABLE diario.control (
    id INTEGER PRIMARY KEY CHECK(id=1), uuid TEXT NOT NULL, generacion TEXT NOT NULL,
    revision INTEGER NOT NULL, secuencia INTEGER NOT NULL, sello BLOB NOT NULL
) STRICT;
CREATE TABLE diario.hechos (
    seq INTEGER PRIMARY KEY, clase TEXT NOT NULL CHECK(clase IN ('RETIRAR','PROPAGAR','REVOCAR')),
    referencia TEXT NOT NULL, persona TEXT, episodio TEXT, destino TEXT,
    fecha INTEGER NOT NULL, firma BLOB NOT NULL CHECK(length(firma)=32)
) STRICT;
CREATE TRIGGER diario.no_editar BEFORE UPDATE ON hechos
BEGIN SELECT RAISE(ABORT,'Diario inmutable'); END;
CREATE TRIGGER diario.no_borrar BEFORE DELETE ON hechos
BEGIN SELECT RAISE(ABORT,'Diario inmutable'); END;
"""
_CAMPOS = "uuid,generacion,revision,secuencia,sello"


class ErrorCustodia(Exception):
    """Mensaje de control sin datos de la operación."""


def _exigir(condicion, mensaje="Operación de custodia no permitida"):
    if not condicion:
        raise ErrorCustodia(mensaje)


def _publica(func):
    """No propagar rutas, SQL, datos del lote ni argumentos en los errores públicos."""
    @wraps(func)
    def limpia(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ErrorCustodia:
            raise
        except (OSError, sqlite3.Error, ValueError, TypeError, OverflowError, RuntimeError):
            pass
        raise ErrorCustodia("No se pudo completar la operación de custodia")
    return limpia


def _ruta(valor, *, existente):
    p = Path(valor)
    _exigir(p.is_absolute() and not p.is_symlink() and not p.is_junction())
    _exigir(not str(p).startswith(("//", "\\\\")))
    # Bloquear enlaces simbólicos o uniones de Windows en cualquier ancestro existente.
    for ancestro in (p, *p.parents):
        if ancestro.exists():
            _exigir(not ancestro.is_symlink() and not ancestro.is_junction())
    # Revisar tanto la ruta escrita como su destino (enlaces y uniones de Windows).
    for q in (p, p.resolve()):
        _exigir(not q.is_relative_to(_ROOT))
        _exigir(not any(s.casefold().startswith("onedrive") for s in q.parts))
        _exigir(not any((d / ".git").exists() for d in (q, *q.parents)))
        for env in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
            base = os.environ.get(env)
            if base:
                _exigir(not q.is_relative_to(Path(base).resolve()))
    p = p.resolve()
    _exigir(p.parent.is_dir())
    if existente:
        _exigir(p.is_file() and p.stat().st_nlink == 1)
    else:
        _exigir(not p.exists())
        for sufijo in ("-journal", "-wal", "-shm"):
            _exigir(not os.path.lexists(str(p) + sufijo), "Destino con restos de SQLite")
    if os.name == "posix":
        for f in (p.parent, p) if existente else (p.parent,):
            _exigir(f.stat().st_uid == os.geteuid() and f.stat().st_mode & 0o077 == 0,
                    "Se requiere un directorio privado y archivos de acceso exclusivo")
    from . import ntfs
    ntfs.exigir(p.parent)
    if existente:
        ntfs.exigir(p)
        if os.name == "nt":
            for sufijo in ("-journal", "-wal", "-shm"):
                lateral = Path(str(p) + sufijo)
                if os.path.lexists(lateral):
                    ntfs.exigir(lateral)
    return p


def _reservar(p, limpieza):
    # No truncar si ya existe un destino, incluso ante dos altas concurrentes.
    os.close(os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    limpieza.callback(p.unlink, missing_ok=True)
    from . import ntfs
    ntfs.exigir(p)


def _clave(fichero, rutas):
    if fichero is None:
        raw = os.environ.get(_ENV, "")
        _exigir(re.fullmatch(r"[a-fA-F0-9]{64}", raw), "Falta una clave HMAC válida")
        return bytes.fromhex(raw)
    p = _ruta(fichero, existente=True)
    _exigir(all(p.parent != f.parent for f in rutas))
    with p.open("rb") as stream:
        key = stream.read(33)
    _exigir(len(key) == 32, "Clave externa de longitud incorrecta")
    return key


def _mac(key, dominio, *datos):
    mensaje = json.dumps([dominio, *datos], separators=(",", ":"), ensure_ascii=True)
    return hmac.digest(key, mensaje.encode("ascii"), "sha256")


def _firma_copia(key, ruta):
    firma = hmac.new(key, b"TFG-COPIA-1\0", "sha256")
    with ruta.open("rb") as stream:
        for bloque in iter(lambda: stream.read(65536), b""):
            firma.update(bloque)
    return firma.digest()


def _uri(p):
    return p.as_uri() + "?mode=rw"


def _id():
    return secrets.token_hex(16)


def _codigo(n):
    return "-".join("".join(secrets.choice(_LETRAS) for _ in range(4)) for _ in range(n))


def _utc(valor):
    if valor is None:
        return int(time.time())
    _exigir(isinstance(valor, datetime) and valor.utcoffset() is not None,
            "Se necesita fecha con zona horaria")
    return int(valor.timestamp())


def _texto(valor):
    _exigir(isinstance(valor, str) and 0 < len(valor) <= 1024 and valor.strip() == valor)
    return valor


class _Registro(Mapping):
    """Interfaz mínima para forms_hm.resolve_invitation, sin materializar códigos."""

    def __init__(self, store, version):
        self._store = store
        self._version = version

    def __repr__(self):
        return "<registro restringido de invitaciones>"

    def __getitem__(self, code):
        fila = self._store._resolver(code, self._version)
        if fila is None:
            raise KeyError("Invitación no disponible")
        return fila

    def __contains__(self, code):
        return self._store._resolver(code, self._version) is not None

    def __iter__(self):
        raise TypeError("Registro no enumerable")

    def __len__(self):
        raise TypeError("Registro no enumerable")

    def __reduce_ex__(self, protocol):
        raise TypeError("Registro no serializable")


class Custodia:
    """Usar crear(), abrir() o restaurar() dentro de un bloque with."""

    def __init__(self):
        raise ErrorCustodia("Usar una apertura explícita de custodia")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.cerrar()

    def __reduce_ex__(self, protocol):
        raise TypeError("Sesión no serializable")

    @_publica
    def cerrar(self):
        self._db.close()
        self._key = None

    @classmethod
    @_publica
    def crear(cls, base, diario, *, archivo_clave=None):
        """Crear ambos ficheros nuevos en directorios privados distintos."""
        return cls._conectar(base, diario, archivo_clave, nueva=True)

    @classmethod
    @_publica
    def abrir(cls, base, diario, *, archivo_clave=None):
        return cls._conectar(base, diario, archivo_clave)

    @classmethod
    @_publica
    def restaurar(
        cls,
        copia,
        destino,
        diario,
        *,
        archivo_clave=None,
        archivo_informes=None,
        vinculo_entorno=None,
    ):
        """Recuperar a una ruta nueva y desactivar la generación anterior al confirmar."""
        _exigir(copia is not None, "Se requiere una copia firmada")
        return cls._conectar(
            destino,
            diario,
            archivo_clave,
            copia=copia,
            archivo_informes=archivo_informes,
            vinculo_entorno=vinculo_entorno,
        )

    @classmethod
    def _conectar(
        cls,
        base,
        diario,
        archivo_clave,
        *,
        nueva=False,
        copia=None,
        archivo_informes=None,
        vinculo_entorno=None,
    ):
        _exigir(sqlite3.sqlite_version_info >= (3, 37, 0), "Se necesita SQLite 3.37 o superior")
        base = _ruta(base, existente=not nueva and copia is None)
        diario = _ruta(diario, existente=not nueva)
        _exigir(base.parent != diario.parent and
                base.parent.stat().st_dev == diario.parent.stat().st_dev,
                "Base y diario requieren carpetas separadas en el mismo volumen local")
        self = object.__new__(cls)
        self._archivos = (base, diario)
        self._key = _clave(archivo_clave, self._archivos)
        self._dir_clave = Path(archivo_clave).resolve().parent if archivo_clave is not None else None
        with ExitStack() as limpiar:
            if nueva or copia is not None:
                _reservar(base, limpiar)
            if nueva:
                _reservar(diario, limpiar)
            if copia is not None:
                origen = _ruta(copia, existente=True)
                firma = _ruta(str(origen) + ".mac", existente=True)
                _exigir(origen.parent not in (diario.parent, self._dir_clave))
                with origen.open("rb") as src, base.open("wb") as dst:
                    for bloque in iter(lambda: src.read(65536), b""):
                        dst.write(bloque)
                _exigir(firma.stat().st_size == 32 and
                        hmac.compare_digest(_firma_copia(self._key, base), firma.read_bytes()),
                        "Firma de copia no válida")
            db = sqlite3.connect(_uri(base), uri=True, isolation_level=None, timeout=5)
            self._db = db
            limpiar.callback(db.close)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA recursive_triggers=ON")
            _exigir(db.execute("PRAGMA foreign_keys").fetchone() == (1,))
            db.execute("ATTACH DATABASE ? AS diario", (_uri(diario),))
            for nombre in ("main", "diario"):
                _exigir(db.execute(f"PRAGMA {nombre}.journal_mode=DELETE").fetchone() == ("delete",))
                db.execute(f"PRAGMA {nombre}.synchronous=FULL")
                _exigir(db.execute(f"PRAGMA {nombre}.synchronous").fetchone() == (2,))
            if nueva:
                db.executescript(_SCHEMA.read_text(encoding="utf-8"))
                db.executescript(_DIARIO)
            recepcion_adjunta = False
            if copia is not None:
                tiene_e2 = (
                    db.execute(
                        "SELECT 1 FROM main.sqlite_master "
                        "WHERE name IN ('forms_control', 'forms_historial', 'forms_cuarentena')"
                    ).fetchone()
                    is not None
                )
                if tiene_e2:
                    _exigir(
                        archivo_informes is not None,
                        "La copia incluye el esquema de recepción E2 y exige archivo_informes compatible",
                    )
                    inf_path = _ruta(archivo_informes, existente=True)
                    _exigir(
                        inf_path.parent not in (base.parent, diario.parent, self._dir_clave)
                        and inf_path.parent.stat().st_dev == base.parent.stat().st_dev,
                        "La base externa de informes requiere carpeta separada en el mismo volumen local",
                    )
                    db.execute("ATTACH DATABASE ? AS recepcion", (_uri(inf_path),))
                    recepcion_adjunta = True

                    def _limpiar_recepcion():
                        if db.in_transaction:
                            db.rollback()
                        try:
                            db.execute("DETACH DATABASE recepcion")
                        except sqlite3.Error:
                            pass

                    limpiar.callback(_limpiar_recepcion)
            db.execute("BEGIN IMMEDIATE")
            try:
                if nueva:
                    inicial = (_id(), _id(), 0, 0)
                    sello = self._sello(*inicial, b"")
                    for tabla in ("main.instancia", "diario.control"):
                        db.execute(f"INSERT INTO {tabla} VALUES (1,?,?,?,?,?)", (*inicial, sello))
                self._identidad = tuple((p.stat().st_dev, p.stat().st_ino) for p in self._archivos)
                if copia is not None:
                    self._verificar_vinculo_entorno_en_tx(vinculo_entorno)
                self._comprobar(restaurando=copia is not None)
                if recepcion_adjunta:
                    self._verificar_informes_en_tx()
                db.commit()
            except BaseException:
                if db.in_transaction:
                    db.rollback()
                raise
            if recepcion_adjunta:
                db.execute("DETACH DATABASE recepcion")
            limpiar.pop_all()
        return self

    def _verificar_vinculo_entorno_en_tx(self, vinculo_entorno):
        """Valida dentro de la transacción de restauración el vínculo HMAC de entorno, instancia y contrato.

        Se ejecuta antes de actualizar diario.control y antes de db.commit() para impedir activar
        una nueva generación ante cualquier discordancia de entorno, instancia o contrato.
        """
        db = self._db
        tiene_tabla = (
            db.execute(
                "SELECT 1 FROM main.sqlite_master "
                "WHERE type='table' AND name='gestor_vinculo_entorno'"
            ).fetchone()
            is not None
        )
        if not tiene_tabla:
            if vinculo_entorno is None:
                return
            ent_esp, inst_esp, contrato_esp = vinculo_entorno
            _exigir(
                ent_esp == "TEST"
                and inst_esp is None
                and contrato_esp == "0.2.0-hm-draft / custodia-v1-TEST",
                "La copia legada sin vínculo de entorno solo es compatible con configuración TEST legada",
            )
            return

        fila = db.execute(
            "SELECT entorno, instancia_id, version_contrato, sello "
            "FROM main.gestor_vinculo_entorno WHERE id=1"
        ).fetchone()
        _exigir(fila is not None, "Vínculo de entorno ausente o incompleto en la copia")
        ent_db, inst_db, contrato_db, sello_db = fila
        uuid = self._estado("main.instancia")[0]
        esperado = _mac(self._key, "vinculo-entorno", uuid, ent_db, inst_db, contrato_db)
        _exigir(
            isinstance(sello_db, bytes)
            and len(sello_db) == 32
            and hmac.compare_digest(esperado, sello_db),
            "Sello HMAC del vínculo de entorno inválido en la copia; restauración bloqueada",
        )
        if vinculo_entorno is not None:
            ent_esp, inst_esp, contrato_esp = vinculo_entorno
            _exigir(
                ent_db == ent_esp,
                "Mezcla de entornos bloqueada en restauración: la copia no pertenece al entorno indicado",
            )
            _exigir(
                contrato_db == contrato_esp,
                "Versión de contrato incompatible en la copia; restauración bloqueada",
            )
            inst_esperado = inst_esp if inst_esp is not None else ("test-local-default" if ent_esp == "TEST" else None)
            _exigir(
                inst_db == inst_esperado,
                "Identificador de instancia incompatible en la copia; restauración bloqueada",
            )

    def _verificar_informes_en_tx(self):
        """Verifica correspondencia exacta de revisiones y firmas HMAC de recepcion.informes."""
        db = self._db
        tablas_e2 = {
            r[0]
            for r in db.execute(
                "SELECT name FROM main.sqlite_master "
                "WHERE name IN ('forms_control', 'forms_historial', 'forms_cuarentena')"
            ).fetchall()
        }
        _exigir(
            tablas_e2 == {"forms_control", "forms_historial", "forms_cuarentena"},
            "Esquema E2 incompleto en la copia de custodia",
        )
        _exigir(
            db.execute("PRAGMA recepcion.integrity_check").fetchall() == [("ok",)],
            "La base externa de informes no supera integrity_check",
        )
        _exigir(
            not db.execute("PRAGMA recepcion.foreign_key_check").fetchall(),
            "La base externa de informes presenta claves externas inválidas",
        )
        uuid = self._estado("main.instancia")[0]
        sello_esperado = _mac(self._key, "recepcion", uuid)
        ident = db.execute("SELECT sello FROM recepcion.identidad").fetchall()
        _exigir(
            len(ident) == 1
            and isinstance(ident[0][0], bytes)
            and len(ident[0][0]) == 32
            and hmac.compare_digest(sello_esperado, ident[0][0]),
            "La identidad de la base externa de informes no coincide con la copia",
        )
        esperadas = {
            r[0]
            for r in db.execute(
                "SELECT revision FROM main.forms_historial WHERE envio_id IS NOT NULL"
            ).fetchall()
        }
        filas = db.execute(
            "SELECT revision, entrada, control, t0, t1, firma FROM recepcion.informes"
        ).fetchall()
        _exigir(
            len(filas) == len(esperadas),
            "El recuento de informes externos no coincide con la copia",
        )
        vistas = set()
        for rev, *datos, firma in filas:
            _exigir(
                rev in esperadas and rev not in vistas,
                "Las revisiones de la base externa de informes no coinciden con la copia",
            )
            _exigir(
                isinstance(firma, bytes)
                and len(firma) == 32
                and hmac.compare_digest(_mac(self._key, "informe", rev.hex(), *datos), firma),
                "Firma HMAC inválida en la base externa de informes; restauración bloqueada",
            )
            vistas.add(rev)
        _exigir(
            vistas == esperadas,
            "Faltan revisiones esperadas en la base externa de informes",
        )

    def _sello(self, uuid, generacion, revision, seq, ultimo):
        return _mac(self._key, "estado", uuid, generacion, revision, seq, ultimo.hex())

    def _estado(self, tabla):
        fila = self._db.execute(f"SELECT {_CAMPOS} FROM {tabla} WHERE id=1").fetchone()
        _exigir(fila is not None)
        uuid, gen, rev, seq, sello = fila
        ultimo = b""
        if seq:
            dato = self._db.execute("SELECT firma FROM diario.hechos WHERE seq=?", (seq,)).fetchone()
            _exigir(dato is not None, "Diario incompleto")
            ultimo = dato[0]
        _exigir(hmac.compare_digest(self._sello(uuid, gen, rev, seq, ultimo), sello),
                "Clave, copia o diario no válidos")
        return uuid, gen, rev, seq, ultimo

    def _guardar(self, uuid, gen, rev, seq, ultimo):
        sello = self._sello(uuid, gen, rev, seq, ultimo)
        for tabla in ("main.instancia", "diario.control"):
            self._db.execute(f"UPDATE {tabla} SET generacion=?, revision=?, secuencia=?, sello=? "
                             "WHERE id=1", (gen, rev, seq, sello))

    def _comprobar(self, *, restaurando):
        db = self._db
        _exigir(db.execute("PRAGMA main.user_version").fetchone() == (1,))
        for nombre in ("main", "diario"):
            _exigir(db.execute(f"PRAGMA {nombre}.integrity_check").fetchall() == [("ok",)])
            _exigir(not db.execute(f"PRAGMA {nombre}.foreign_key_check").fetchall())
        local = self._estado("main.instancia")
        actual = self._estado("diario.control")
        uuid, gen, rev, seq, ultimo = actual
        _exigir(local[0] == uuid and local[2] == rev and local[3] <= seq,
                "Copia incompatible o con cambios sin reconciliar")
        _exigir(restaurando or local == actual, "Instancia desactualizada o desactivada")
        anterior, n = b"", 0
        for fila in db.execute("SELECT * FROM diario.hechos ORDER BY seq"):
            n += 1
            _exigir(fila[0] == n)
            firma = _mac(self._key, "diario", uuid, anterior.hex(), *fila[:-1])
            _exigir(hmac.compare_digest(firma, fila[-1]), "Diario alterado")
            anterior = firma
            if n > local[3]:
                self._aplicar(*fila[1:-1])
            else:
                self._comprobar_hecho(*fila[1:-1])
        _exigir(n == seq and anterior == ultimo, "Secuencia de protección incompleta")
        fisicos = (db.execute("SELECT count(*) FROM retiradas").fetchone()[0],
                   db.execute("SELECT count(*) FROM propagaciones").fetchone()[0],
                   db.execute("SELECT count(*) FROM invitaciones WHERE revocada_utc IS NOT NULL").fetchone()[0])
        conteos = dict(db.execute("SELECT clase,count(*) FROM diario.hechos GROUP BY clase"))
        _exigir(fisicos == tuple(conteos.get(k, 0) for k in ("RETIRAR", "PROPAGAR", "REVOCAR")),
                "Hay bloqueos sin asiento de diario")
        if restaurando:
            self._guardar(uuid, _id(), rev, seq, ultimo)

    @contextmanager
    def _lote_recepcion(self):
        """Los métodos públicos se unen al mismo commit que las páginas y el checkpoint."""
        _exigir(not self._db.in_transaction)
        with self._transaccion(escritura=True) as db:
            self._en_recepcion = True
            try:
                yield db
            finally:
                self._en_recepcion = False

    @contextmanager
    def _transaccion(self, *, escritura=False, eventos=False):
        db = self._db
        if getattr(self, "_en_recepcion", False):
            _exigir(db.in_transaction and not eventos)
            yield db
            return
        if os.name == "nt":
            from . import ntfs
            for archivo in self._archivos:
                ntfs.exigir(archivo.parent)
                ntfs.exigir(archivo)
        db.execute("BEGIN IMMEDIATE" if escritura or eventos else "BEGIN")
        try:
            _exigir(self._identidad == tuple((p.stat().st_dev, p.stat().st_ino)
                                             for p in self._archivos))
            estado = self._estado("main.instancia")
            _exigir(estado == self._estado("diario.control"), "Sesión desactualizada")
            cambios = db.total_changes
            yield db
            if escritura and cambios != db.total_changes:
                uuid, gen, rev, seq, ultimo = estado
                self._guardar(uuid, gen, rev + 1, seq, ultimo)
            db.commit()
        except BaseException:
            db.rollback()
            raise

    def _comprobar_hecho(self, clase, ref, persona, episodio, destino, fecha):
        if clase == "RETIRAR":
            sql = "SELECT 1 FROM retiradas WHERE withdrawal_id=? AND person_id=? AND relationship_id IS ? AND fecha_utc=?"
            args = (ref, persona, episodio, fecha)
        elif clase == "PROPAGAR":
            sql = "SELECT 1 FROM propagaciones WHERE withdrawal_id=? AND destino=? AND fecha_utc=?"
            args = (ref, destino, fecha)
        else:
            sql = "SELECT 1 FROM invitaciones WHERE invitation_id=? AND revocada_utc=?"
            args = (ref, fecha)
        _exigir(self._db.execute(sql, args).fetchone(), "Estado de bloqueo incoherente")

    def _aplicar(self, clase, ref, persona, episodio, destino, fecha):
        if clase == "RETIRAR":
            self._db.execute("INSERT INTO retiradas VALUES (?,?,?,?)", (ref, persona, episodio, fecha))
        elif clase == "PROPAGAR":
            self._db.execute("INSERT INTO propagaciones VALUES (?,?,?)", (ref, destino, fecha))
        else:
            _exigir(clase == "REVOCAR")
            cursor = self._db.execute("UPDATE invitaciones SET revocada_utc=? WHERE invitation_id=?",
                                      (fecha, ref))
            _exigir(cursor.rowcount == 1)

    def _evento(self, clase, ref, *, persona=None, episodio=None, destino=None):
        uuid, gen, rev, seq, ultimo = self._estado("diario.control")
        campos = (clase, ref, persona, episodio, destino, _utc(None))
        firma = _mac(self._key, "diario", uuid, ultimo.hex(), seq + 1, *campos)
        self._aplicar(*campos)
        self._db.execute("INSERT INTO diario.hechos VALUES (?,?,?,?,?,?,?,?)",
                         (seq + 1, *campos, firma))
        self._guardar(uuid, gen, rev, seq + 1, firma)

    @_publica
    def copia(self, destino):
        """Genera una copia de la base principal y su firma. Nunca copia el diario."""
        p = _ruta(destino, existente=False)
        firma = _ruta(str(p) + ".mac", existente=False)
        _exigir(p.parent not in (self._dir_clave, *(f.parent for f in self._archivos)))
        with ExitStack() as limpiar:
            _reservar(p, limpiar)
            _reservar(firma, limpiar)
            with self._transaccion() as db:
                self._comprobar(restaurando=False)
                dst = sqlite3.connect(_uri(p), uri=True, isolation_level=None)
                try:
                    db.backup(dst, name="main")
                    _exigir(dst.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
                    _exigir(not dst.execute("PRAGMA foreign_key_check").fetchall())
                finally:
                    dst.close()
            firma.write_bytes(_firma_copia(self._key, p))
            limpiar.pop_all()

    @_publica
    def instantanea_completa(
        self,
        destino_base,
        destino_diario,
        *,
        archivo_informes=None,
        destino_informes=None,
    ):
        """Instantánea consistente y bloqueada de base, diario y (si existe E2) informes.

        Mantiene un bloqueo SHARED simultáneo sobre todas las bases adjuntas durante SQLite
        Online Backup, impidiendo escrituras concurrentes entre componentes.
        """
        _exigir(not self._db.in_transaction, "No se permite iniciar copia durante otra transacción activa")
        dst_base = _ruta(destino_base, existente=False)
        dst_diario = _ruta(destino_diario, existente=False)
        _exigir(dst_base != dst_diario)
        prohibidos = {self._dir_clave, *(f.parent for f in self._archivos)}
        _exigir(dst_base.parent not in prohibidos and dst_diario.parent not in prohibidos)

        db = self._db
        tiene_e2 = (
            db.execute(
                "SELECT 1 FROM main.sqlite_master "
                "WHERE name IN ('forms_control', 'forms_historial', 'forms_cuarentena')"
            ).fetchone()
            is not None
        )
        dst_inf = None
        recepcion_adjunta = False
        with ExitStack() as limpiar:
            _reservar(dst_base, limpiar)
            _reservar(dst_diario, limpiar)
            if tiene_e2:
                _exigir(
                    archivo_informes is not None and destino_informes is not None,
                    "La instancia incluye recepción E2 y exige archivo_informes y destino_informes",
                )
                inf_origen = _ruta(archivo_informes, existente=True)
                _exigir(
                    inf_origen.parent not in prohibidos
                    and inf_origen.parent.stat().st_dev == self._archivos[0].parent.stat().st_dev,
                    "La base de informes requiere carpeta separada en el mismo volumen local",
                )
                dst_inf = _ruta(destino_informes, existente=False)
                _exigir(
                    dst_inf not in (dst_base, dst_diario)
                    and dst_inf.parent not in (prohibidos | {inf_origen.parent}),
                    "Destino de informes inválido o solapado",
                )
                _reservar(dst_inf, limpiar)
                try:
                    db.execute("ATTACH DATABASE ? AS recepcion", (_uri(inf_origen),))
                except sqlite3.OperationalError:
                    raise ErrorCustodia("E2_ATTACH. Revisar acceso a informes y bloqueo SQLite. "
                                        "Conservar clave y sobre antes de reintentar.") from None
                recepcion_adjunta = True

            try:
                with self._transaccion() as tx_db:
                    self._comprobar(restaurando=False)
                    estado_ini = self._estado("main.instancia")
                    n_informes = 0
                    if recepcion_adjunta:
                        self._verificar_informes_en_tx()
                        n_informes = int(
                            tx_db.execute("SELECT count(*) FROM recepcion.informes").fetchone()[0]
                        )

                    # Capturar estado de sincronización dentro de la misma instantánea consistente.
                    forms_ctrl = []
                    if tiene_e2:
                        forms_ctrl = [
                            {
                                "formulario_hmac_prefix": row[0].hex()[:16],
                                "contrato_hmac_prefix": row[1].hex()[:16],
                                "ultima_ns": int(row[2]),
                                "revisiones": int(row[3]),
                            }
                            for row in tx_db.execute(
                                "SELECT formulario, contrato, ultima_ns, revisiones "
                                "FROM main.forms_control ORDER BY ultima_ns ASC"
                            ).fetchall()
                        ]
                    sync_hist = []
                    if (
                        tx_db.execute(
                            "SELECT 1 FROM main.sqlite_master WHERE type='table' AND name='gestor_sync_google'"
                        ).fetchone()
                        is not None
                    ):
                        sync_hist = [
                            {
                                "sync_id": int(r[0]),
                                "fecha_utc": int(r[1]),
                                "form_id": str(r[2]),
                                "estado": str(r[3]),
                                "huella_verificada": r[4],
                                "paginas": int(r[5]),
                                "descargadas": int(r[6]),
                                "aceptadas": int(r[7]),
                                "repetidas": int(r[8]),
                                "rechazadas": int(r[9]),
                                "en_cuarentena": int(r[10]),
                                "ausentes_inesperadas": int(r[11]),
                                "ausentes_retiradas": int(r[12]),
                            }
                            for r in tx_db.execute(
                                """SELECT sync_id, fecha_utc, form_id, estado, huella_verificada,
                                          paginas, descargadas, aceptadas, repetidas, rechazadas,
                                          en_cuarentena, ausentes_inesperadas, ausentes_retiradas
                                   FROM main.gestor_sync_google ORDER BY sync_id ASC"""
                            ).fetchall()
                        ]

                    # Copiar las bases bajo bloqueo SHARED coordinado (sin escrituras concurrentes).
                    pares_copia = [("main", dst_base), ("diario", dst_diario)]
                    if recepcion_adjunta and dst_inf is not None:
                        pares_copia.append(("recepcion", dst_inf))
                    for nombre_bd, ruta_dst in pares_copia:
                        conn_dst = sqlite3.connect(_uri(ruta_dst), uri=True, isolation_level=None)
                        try:
                            tx_db.backup(conn_dst, name=nombre_bd)
                            _exigir(conn_dst.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
                            _exigir(not conn_dst.execute("PRAGMA foreign_key_check").fetchall())
                        finally:
                            conn_dst.close()

                    # Verificar que no cambió nada durante toda la instantánea.
                    _exigir(
                        self._estado("main.instancia") == self._estado("diario.control") == estado_ini,
                        "Inconsistencia detectada durante la instantánea completa",
                    )
            finally:
                if recepcion_adjunta:
                    if db.in_transaction:
                        db.rollback()
                    try:
                        db.execute("DETACH DATABASE recepcion")
                    except sqlite3.Error:
                        pass

            limpiar.pop_all()
            return {
                "uuid": estado_ini[0],
                "generacion": estado_ini[1],
                "revision": int(estado_ini[2]),
                "secuencia_diario": int(estado_ini[3]),
                "ultimo_hecho_hex": estado_ini[4].hex(),
                "incluye_e2": tiene_e2,
                "informes_aceptados": n_informes,
                "forms_control": forms_ctrl,
                "sync_historial": sync_hist,
            }

    def _huella(self, code, *, personal=False):
        patron = _PERSONAL if personal else INVITATION_CODE_RE
        _exigir(isinstance(code, str) and patron.fullmatch(code), "Código no disponible")
        return _mac(self._key, "persona" if personal else "invitacion", code)

    @_publica
    def alta(self) -> str:
        """Devuelve el código permanente una sola vez al custodio."""
        with self._transaccion(escritura=True) as db:
            for _ in range(8):
                codigo = "P-" + _codigo(4)
                cursor = db.execute("INSERT INTO personas(person_id,huella_personal) VALUES (?,?) "
                                    "ON CONFLICT(huella_personal) DO NOTHING",
                                    (_id(), self._huella(codigo, personal=True)))
                if cursor.rowcount == 1:
                    return codigo
            raise ErrorCustodia("No se pudo reservar el código")

    @_publica
    def reconocer(self, codigo) -> str:
        with self._transaccion() as db:
            fila = db.execute("SELECT person_id FROM personas WHERE huella_personal=?",
                              (self._huella(codigo, personal=True),)).fetchone()
            _exigir(fila, "Código no disponible")
            return fila[0]

    def _emitir(self, episodio, persona):
        for _ in range(8):
            codigo = _codigo(3)
            cursor = self._db.execute(
                "INSERT INTO invitaciones(invitation_id,relationship_id,person_id,"
                "huella_invitacion,emitida_utc) VALUES (?,?,?,?,?) "
                "ON CONFLICT(huella_invitacion) DO NOTHING",
                (_id(), episodio, persona, self._huella(codigo), _utc(None)))
            if cursor.rowcount == 1:
                return codigo
        raise ErrorCustodia("No se pudo reservar la invitación")

    @_publica
    def nuevo_episodio(self, miembros: Mapping[str, str]) -> tuple[str, dict[str, str]]:
        """Entrada {rol: person_id}. Devuelve (relationship_id, {rol: código})."""
        _exigir(isinstance(miembros, Mapping) and set(miembros) == set(ROLES_HM))
        personas = {rol: _texto(miembros[rol]) for rol in ROLES_HM}
        a, b = sorted(personas.values())
        _exigir(a != b, "Se requieren dos personas distintas")
        with self._transaccion(escritura=True) as db:
            db.execute("INSERT INTO pares VALUES (?,?,?) "
                       "ON CONFLICT(person_a_id,person_b_id) DO NOTHING", (_id(), a, b))
            par = db.execute("SELECT pair_id FROM pares WHERE person_a_id=? AND person_b_id=?",
                             (a, b)).fetchone()[0]
            episodio = _id()
            db.execute("INSERT INTO episodios(relationship_id,pair_id) VALUES (?,?)", (episodio, par))
            db.executemany("INSERT INTO miembros VALUES (?,?,?)",
                           [(episodio, pid, rol) for rol, pid in personas.items()])
            return episodio, {rol: self._emitir(episodio, pid) for rol, pid in personas.items()}

    @_publica
    def emitir(self, episodio, persona) -> str:
        """Reemisión explícita, solo si no existe otra invitación abierta."""
        with self._transaccion(escritura=True):
            return self._emitir(episodio, persona)

    def _invitacion(self, codigo):
        fila = self._db.execute("SELECT invitation_id FROM invitaciones_abiertas "
                                "WHERE huella_invitacion=?", (self._huella(codigo),)).fetchone()
        _exigir(fila, "Invitación no disponible")
        return fila[0]

    @_publica
    def revocar(self, codigo):
        with self._transaccion(eventos=True):
            self._evento("REVOCAR", self._invitacion(codigo))

    @_publica
    def revocar_por_id(self, invitation_id: str, *, solo_sin_uso=False):
        """Revoca una invitación abierta por su ID interno sin requerir el código en claro."""
        inv_id = _texto(invitation_id)
        with self._transaccion(eventos=True) as db:
            fila = db.execute(
                "SELECT invitation_id FROM invitaciones_abiertas WHERE invitation_id=?",
                (inv_id,),
            ).fetchone()
            _exigir(fila, "Invitación no disponible para revocación")
            if solo_sin_uso:
                _exigir(not db.execute(
                    "SELECT 1 FROM consentimientos WHERE invitation_id=? UNION ALL "
                    "SELECT 1 FROM envios WHERE invitation_id=?", (inv_id, inv_id)
                ).fetchone(), "Invitación con actividad. Revisar la retirada")
            self._evento("REVOCAR", fila[0])

    @_publica
    def registrar_consentimiento(self, codigo, *, decision: bool, version: str,
                                  ambito="ESTUDIO_A", desde=None, hasta=None) -> str:
        """Solo decisiones verificadas. Fechas conscientes de zona, precisión de segundos."""
        _exigir(type(decision) is bool and ambito == "ESTUDIO_A")
        _exigir(isinstance(version, str) and _VERSION.fullmatch(version))
        _exigir(not _PERSONAL.fullmatch(version) and not INVITATION_CODE_RE.fullmatch(version))
        inicio, fin = _utc(desde), None if hasta is None else _utc(hasta)
        with self._transaccion(escritura=True) as db:
            inv = self._invitacion(codigo)
            ultima = db.execute("SELECT evidence_id,version,desde,hasta,decision FROM consentimientos "
                                "WHERE invitation_id=? ORDER BY orden DESC LIMIT 1", (inv,)).fetchone()
            if ultima and ultima[1:] == (version, inicio, fin, int(decision)):
                return ultima[0]
            evidencia = _id()
            db.execute("INSERT INTO consentimientos(evidence_id,invitation_id,ambito,version,"
                       "desde,hasta,decision) VALUES (?,?,?,?,?,?,?)",
                       (evidencia, inv, ambito, version, inicio, fin, int(decision)))
            return evidencia

    @_publica
    def registrar_envio(self, codigo, *, evidencia, referencia, fecha=None) -> str:
        """Anota solo una referencia opaca ya verificada. Sin recepción de lotes en E1."""
        huella = _mac(self._key, "envio", _texto(referencia))
        with self._transaccion(escritura=True) as db:
            esquema_envios = db.execute("SELECT sql FROM main.sqlite_master WHERE type='table' AND name='envios'").fetchone()
            _exigir(bool(esquema_envios and FORM_VERSION in esquema_envios[0]),
                     "Custodia de una revisión anterior: prepare una instancia TEST nueva para el instrumento vigente")
            inv = self._invitacion(codigo)
            envio = _id()
            db.execute("INSERT INTO envios VALUES (?,?,?,?,?,?)",
                       (envio, inv, evidencia, huella, _utc(fecha), FORM_VERSION))
            return envio

    @_publica
    def incidencia(self, tipo, referencia, *, episodio=None) -> str:
        """Una incidencia por causa, referencia de evento estable y episodio opcional."""
        huella = _mac(self._key, "incidencia", _texto(tipo), _texto(referencia), episodio)
        with self._transaccion(escritura=True) as db:
            db.execute("INSERT INTO incidencias(incident_id,clave_idempotencia,tipo,relationship_id)"
                       " VALUES (?,?,?,?) ON CONFLICT(clave_idempotencia) DO NOTHING",
                       (_id(), huella, tipo, episodio))
            return db.execute("SELECT incident_id FROM incidencias WHERE clave_idempotencia=?",
                              (huella,)).fetchone()[0]

    @_publica
    def actualizar_incidencia(self, incident_id, estado):
        with self._transaccion(escritura=True) as db:
            cursor = db.execute("UPDATE incidencias SET estado=? WHERE incident_id=?",
                                (estado, incident_id))
            _exigir(cursor.rowcount == 1)

    @_publica
    def retirar(self, persona, *, episodio=None) -> str:
        """Solicitud ya verificada. Sin episodio significa alcance global."""
        with self._transaccion(eventos=True) as db:
            previa = db.execute("SELECT withdrawal_id FROM retiradas WHERE person_id=? "
                                "AND relationship_id IS ?", (persona, episodio)).fetchone()
            if previa:
                return previa[0]
            ref = _id()
            self._evento("RETIRAR", ref, persona=persona, episodio=episodio)
            self._evento("PROPAGAR", ref, destino="CUSTODIA")
            return ref

    @_publica
    def confirmar_propagacion(self, retirada, destino):
        """Registrar una comprobación ya hecha en el destino. No ejecuta acciones externas."""
        with self._transaccion(eventos=True) as db:
            if not db.execute("SELECT 1 FROM propagaciones WHERE withdrawal_id=? AND destino=?",
                              (retirada, destino)).fetchone():
                self._evento("PROPAGAR", retirada, destino=destino)

    @_publica
    def propagaciones(self, retirada) -> frozenset[str]:
        with self._transaccion() as db:
            _exigir(db.execute("SELECT 1 FROM retiradas WHERE withdrawal_id=?", (retirada,)).fetchone())
            return frozenset(fila[0] for fila in db.execute(
                "SELECT destino FROM propagaciones WHERE withdrawal_id=?", (retirada,)))

    @_publica
    def estado(self, episodio) -> str:
        with self._transaccion() as db:
            fila = db.execute("SELECT estado FROM control_episodio WHERE relationship_id=?",
                              (episodio,)).fetchone()
            _exigir(fila)
            if fila[0] not in ("RETIRADA", "REVISION_Q14") and self._hay_cuarentena(db):
                if db.execute("SELECT 1 FROM forms_cuarentena WHERE relationship_id=?",
                              (episodio,)).fetchone():
                    return "REVISION"
            return fila[0]

    @staticmethod
    def _hay_cuarentena(db):
        return db.execute("SELECT 1 FROM sqlite_master WHERE type='view' "
                          "AND name='forms_cuarentena'").fetchone() is not None

    def registro(self, *, version=None) -> Mapping[str, tuple[str, str, str]]:
        """Consulta de invitaciones con evidencia vigente. Q14 se revisa aparte."""
        _exigir(version is None or (isinstance(version, str) and _VERSION.fullmatch(version)))
        return _Registro(self, version)

    @_publica
    def _resolver(self, codigo, version):
        if not isinstance(codigo, str) or not INVITATION_CODE_RE.fullmatch(codigo):
            return None
        with self._transaccion() as db:
            if self._hay_cuarentena(db):
                if db.execute("SELECT 1 FROM forms_cuarentena WHERE huella_invitacion=?",
                              (self._huella(codigo),)).fetchone():
                    return None
            return db.execute("SELECT person_id,relationship_id,role_hm FROM autorizadas "
                              "WHERE huella_invitacion=? AND (? IS NULL OR version=?)",
                              (self._huella(codigo), version, version)).fetchone()
