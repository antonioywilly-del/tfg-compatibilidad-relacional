"""Entrada única de TEST. Páginas externas de Forms A → custodia → X, y y particiones."""
from __future__ import annotations

from . import ntfs

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import asdict, dataclass
import hashlib
import hmac
import json
from pathlib import Path
import os
import secrets
import shutil
from contextlib import contextmanager
import time

from tfg.data.contract_hm import compute_hm_components
from tfg.data.temporal import parse_span, spans_overlap
from tfg.evaluation import matriz_hm as mx
from .recepcion import Resumen, recibir_test, _almacen, _json
from .store import Custodia, ErrorCustodia, _exigir, _mac, _ruta


@dataclass(frozen=True)
class Resultado:
    recepcion: Resumen
    elegibles: int
    componentes: int
    reserva: int
    estado: str


def _unico(pares):
    salida = dict(pares)
    _exigir(len(salida) == len(pares))
    return salida


def _leer(ruta):
    fixture = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "forms_a_e3_test.json"
    if ruta != fixture:
        ruta = _ruta(ruta, existente=True)
    else:
        _exigir(not ruta.is_symlink() and ruta.resolve() == fixture)
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"), object_pairs_hook=_unico)
    return _paginas(datos)


def _paginas(datos):
    _exigir(set(datos) == {"formulario", "manifiesto", "paginas"})
    paginas = datos["paginas"]
    _exigir(isinstance(paginas, list) and paginas)
    por_token = {}
    token = None
    for pagina in paginas:
        _exigir(token not in por_token)
        por_token[token] = pagina
        token = pagina.get("nextPageToken") or None
    _exigir(token is None)

    def listar(**params):
        _exigir(params["formId"] == datos["manifiesto"]["form_id"])
        return por_token[params.get("pageToken")]

    ids = {r["responseId"] for p in paginas for r in p.get("responses", [])}
    return datos["formulario"], datos["manifiesto"], listar, ids


def _coherentes(h, m):
    # Mismas anclas que en forms_hm. No rellenar fechas ni inferir eventos adicionales.
    eh, ch, _, _ = h
    em, cm, _, _ = m
    if ch["estado_declarado"] != cm["estado_declarado"]:
        return False
    campos = ["inicio_declarado"]
    if ch["estado_declarado"] == "finalizada":
        campos.append("fin_declarado")
    return (eh["distancia_declarada"] == em["distancia_declarada"]
            and all(spans_overlap(parse_span(eh[k]), parse_span(em[k])) for k in campos))


def _evaluar(h, m):
    if not _coherentes(h, m):
        return "REVISION_CONCORDANCIA", None
    eh, _, xh, yh = h
    em, _, xm, ym = m
    rutas = (eh["ruta_t1"], em["ruta_t1"])
    y = mx.objetivos(rutas[0], yh, rutas[1], ym)
    if y is None:
        if "sin_recuerdo" in rutas:
            return "SIN_RECUERDO", None
        if "omision" in rutas:
            return "OMISION_T1", None
        return "RAS_INCOMPLETA", None
    x = mx.codificar_t0(xh, xm, eh["distancia_declarada"], em["distancia_declarada"])
    if x is None:
        return "REVISION_T0", None
    return "ELEGIBLE_TEST", (x, *y)


def _seleccionar(s, db, manifest, presentes):
    form = _mac(s._key, "formulario", manifest["form_id"])
    esperado = _mac(s._key, "contrato", _json(manifest))
    _exigir(db.execute("SELECT contrato FROM forms_control WHERE formulario=?", (form,)).fetchone()
            == (esperado,))
    # Incluir en el registro incluso los episodios retirados. No enlazar negativas por código.
    filas = db.execute("""
        SELECT i.relationship_id, m.role_hm, i.person_id, h.revision, h.nativa, a.hasta,
               a.invitation_id IS NOT NULL AND q.huella_invitacion IS NULL
        FROM forms_historial h JOIN envios e USING(envio_id)
        JOIN invitaciones i USING(invitation_id)
        JOIN miembros m USING(relationship_id,person_id)
        LEFT JOIN autorizadas a ON a.invitation_id=i.invitation_id
             AND a.evidence_id=e.evidence_id AND a.version=?
        LEFT JOIN forms_cuarentena q ON q.huella_invitacion=i.huella_invitacion
        WHERE h.formulario=? AND h.estado='ACEPTADA'
        ORDER BY i.relationship_id, m.role_hm
    """, (manifest["notice_version"], form))
    registros = defaultdict(list)
    limites = []
    ausentes = set()
    for rid, rol, pid, revision, nativa, hasta, ok in filas:
        if nativa not in presentes:
            ausentes.add(rid)
        registros[rid].append((rol, pid, revision, ok))
        if ok and hasta is not None:
            limites.append(hasta)

    # Conservar puentes sin Q. No usar episodios retirados para reconstruir el grafo.
    relaciones = {}
    for rid, rows in registros.items():
        if len(rows) == 2 and all(f[3] for f in rows):
            _exigir([f[0] for f in rows] == ["H", "M"])
            relaciones[rid] = dict(relationship_id=rid, person_h_id=rows[0][1],
                                   person_m_id=rows[1][1])
    componentes = compute_hm_components(list(relaciones.values()))
    casos, auditoria = [], []
    for rid, rows in registros.items():
        estado = s.estado(rid)
        datos = None
        if estado == "CANDIDATA_CONDICIONAL":
            if rid in ausentes:
                estado = "AUSENTE_EN_BARRIDO"
            elif rid not in relaciones:
                estado = "SIN_DOS_INFORMES_AUTORIZADOS"
            else:
                informes = []
                for _, _, rev, _ in rows:
                    bruto = db.execute("SELECT entrada,control,t0,t1 FROM recepcion.informes "
                                       "WHERE revision=?", (rev,)).fetchone()
                    _exigir(bruto is not None)
                    informes.append(tuple(json.loads(v) for v in bruto))
                estado, datos = _evaluar(*informes)
        posicion = None
        if datos is not None:
            posicion = len(casos)
            casos.append((datos, (rows[0][1], rows[1][1]), componentes[rid]))
        ref = _mac(s._key, "traza-e3", manifest["form_id"], rid).hex()
        auditoria.append((ref, estado, posicion))
    historial = dict(db.execute("SELECT estado,count(*) FROM forms_historial WHERE formulario=? "
                                "GROUP BY estado", (form,)))
    return casos, auditoria, historial, min(limites, default=None)


def _csv(ruta, columnas, filas):
    with ruta.open("x", encoding="utf-8", newline="") as f:
        ntfs.exigir(ruta)
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columnas)
        for fila in filas:
            _exigir(len(fila) == len(columnas))
            writer.writerow(fila)
    ruta.chmod(0o600)


def _guardar_json(ruta, datos):
    with ruta.open("x", encoding="utf-8") as f:
        ntfs.exigir(ruta)
        f.write(_json(datos) + "\n")
    ruta.chmod(0o600)


def _firmar(s, raiz):
    # La firma depende también de la generación y de los eventos del diario de E1.
    estado = s._estado("main.instancia")
    ntfs.exigir(raiz, arbol=True)
    archivos = {}
    for p in sorted(raiz.rglob("*")):
        _exigir(not p.is_symlink() and not p.is_junction())
        if p.is_file() and p != raiz / "control" / "sello":
            archivos[p.relative_to(raiz).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return _mac(s._key, "paquete-e3", *estado[:4], estado[4].hex(), archivos)


def _comprobar_paquete(s, directorio, *, entorno_esperado: str | None = None):
    calculada = _firmar(s, directorio)
    firma = (directorio / "control" / "sello").read_bytes()
    if not hmac.compare_digest(firma, calculada):
        return False
    m = json.loads((directorio / "control" / "resumen.json").read_text(encoding="utf-8"))
    ent_paquete = m.get("entorno")
    if ent_paquete not in ("TEST", "PREPRODUCCION"):
        return False
    if entorno_esperado is not None and ent_paquete != entorno_esperado:
        return False
    # Si la sesión tiene vínculo de entorno sellado, exigir coincidencia exacta.
    tiene_vinc = s._db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='gestor_vinculo_entorno'"
    ).fetchone()
    if tiene_vinc is not None:
        fila_v = s._db.execute(
            "SELECT entorno, instancia_id, version_contrato, sello FROM gestor_vinculo_entorno WHERE id=1"
        ).fetchone()
        if fila_v is None:
            return False
        uuid = s._estado("main.instancia")[0]
        esperado = _mac(s._key, "vinculo-entorno", uuid, fila_v[0], fila_v[1], fila_v[2])
        if not (isinstance(fila_v[3], bytes) and len(fila_v[3]) == 32 and hmac.compare_digest(esperado, fila_v[3])):
            return False
        if fila_v[0] != ent_paquete:
            return False
    elif ent_paquete != "TEST":
        return False
    return m["limite_utc"] is None or int(time.time()) < m["limite_utc"]


def vigente_test(s: Custodia, directorio: Path, *, entorno_esperado: str | None = None) -> bool:
    """Verificar antes de usar un paquete. Una retirada posterior o cambio de entorno invalida el anterior."""
    try:
        with s._transaccion():
            return _comprobar_paquete(s, directorio, entorno_esperado=entorno_esperado)
    except Exception:
        return False


def _crear_subdirectorio(p):
    if os.name == "nt":
        ntfs.crear_carpeta(p)
    else:
        p.mkdir(mode=0o700)


@contextmanager
def _temporal_e3(padre):
    p = padre / (".E3-" + secrets.token_hex(12))
    _crear_subdirectorio(p)
    try:
        yield p
    finally:
        if p.exists():
            shutil.rmtree(p)


def _publicar(s, raiz, seleccion, resumen, *, entorno: str = "TEST"):
    casos, auditoria, historial, limite = seleccion
    matriz, control = raiz / "matriz", raiz / "control"
    for carpeta in (matriz, control):
        _crear_subdirectorio(carpeta)
    x = [dato[0] for dato, _, _ in casos]
    pares = [par for _, par, _ in casos]
    grupos = [grupo for _, _, grupo in casos]
    mx.auditar_columnas(mx.X_COLUMNAS)
    bloques = mx.repartir(pares, grupos)
    pliegues = mx.preparar_pliegues(x, bloques) if bloques else None
    estado = ("COMPONENTES_INSUFICIENTES" if not bloques else
              "JACCARD_SIN_AJUSTE" if not pliegues else "PREPARADA_TEST")
    _csv(matriz / "X.csv", mx.X_COLUMNAS, x)
    _csv(matriz / "y.csv", ("M05_025",), [(datos[1],) for datos, _, _ in casos])
    _csv(matriz / "M01.csv", ("M01",), [(datos[2],) for datos, _, _ in casos])
    _csv(control / "elegibilidad.csv", ("referencia_privada", "motivo", "posicion"), auditoria)
    _csv(control / "particiones.csv", ("posicion", "componente", "bloque"),
         [(i, g, bloques[i] if bloques else None) for i, g in enumerate(grupos)])
    _guardar_json(control / "linaje.json", mx.linaje())

    if pliegues:
        _crear_subdirectorio(raiz / "desarrollo")
    for k, (train, valid, ajuste) in (pliegues or {}).items():
        carpeta = raiz / "desarrollo" / f"pliegue_{k}"
        _crear_subdirectorio(carpeta)
        for nombre, indices in (("ajuste", train), ("validacion", valid)):
            _csv(carpeta / f"X_{nombre}.csv", mx.X_COLUMNAS,
                 (mx.transformar(x[i], ajuste) for i in indices))
            _csv(carpeta / f"y_{nombre}.csv", ("M05_025",), [(casos[i][0][1],) for i in indices])
        _guardar_json(control / f"ajuste_{k}.json", {
            **asdict(ajuste), "columnas_continuas": [mx.X_COLUMNAS[j] for j in mx.CONTINUAS],
            "posiciones_ajuste": train, "posiciones_validacion": valid})
    resultado = Resultado(resumen, len(x), len(set(grupos)), (bloques or ()).count(0), estado)
    _guardar_json(control / "resumen.json", {
        "estado": estado, "n": len(x), "componentes": resultado.componentes,
        "bloques": dict(Counter(bloques or ())), "limite_utc": limite, "recepcion_acumulada": historial,
        "elegibilidad": dict(Counter(fila[1] for fila in auditoria)),
        "perfil": "GIT", "entorno": entorno, "objetivo": "M05_025", "referencia": "M01",
        "q_sem": None, "ratified": False, "entrenamiento_modelos": False})
    firma = _firmar(s, raiz)
    with (control / "sello").open("xb") as salida:
        ntfs.exigir(control / "sello")
        salida.write(firma)
    (control / "sello").chmod(0o600)
    return resultado


def ejecutar_test(
    s: Custodia,
    informes: Path,
    lote: Path | dict,
    destino: Path,
    *,
    entorno_esperado: str | None = None,
) -> Resultado:
    """Recibir un lote externo completo y materializar una instantánea de ese formulario."""
    try:
        destino = _ruta(destino, existente=False)
        _exigir(destino.parent not in (s._dir_clave, Path(informes).resolve().parent,
                                       *(p.parent for p in s._archivos)))
        if isinstance(lote, dict):
            # Simulador local E0. Evitar materializar códigos en ficheros de entrada.
            _exigir(entorno_esperado == "TEST")
            formulario, manifest, listar, ids = _paginas(lote)
        else:
            formulario, manifest, listar, ids = _leer(Path(lote))
        entorno_man = str(manifest.get("entorno") or "")
        if entorno_esperado is not None:
            _exigir(entorno_man == entorno_esperado)
        recibida = recibir_test(
            s,
            informes,
            formulario,
            manifest,
            listar,
            entorno_esperado=entorno_esperado,
        )
        # La recepción ya es durable. Ante fallo de exportación se puede repetir el lote.
        with _temporal_e3(destino.parent) as raiz:
            with _almacen(s, informes) as db:
                presentes = {_mac(s._key, "nativa", manifest["form_id"], rid) for rid in ids}
                datos = _seleccionar(s, db, manifest, presentes)
                resultado = _publicar(s, raiz, datos, recibida, entorno=entorno_man)
            with s._transaccion(escritura=True):
                _exigir(_comprobar_paquete(s, raiz, entorno_esperado=entorno_man))
                _exigir(not destino.exists())
                raiz.rename(destino)
                ntfs.exigir(destino, arbol=True)
        return resultado
    except ntfs.BloqueoNTFS:
        raise
    except Exception:
        pass
    raise ErrorCustodia("Flujo TEST interrumpido. Revisar entrada, almacenes y destino nuevo")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Argumentos de TEST incorrectos. Consulte --help.\n")


def main():
    parser = _Parser(description=__doc__)
    for campo in ("base", "diario", "informes", "lote", "destino"):
        parser.add_argument("--" + campo, type=Path, required=True)
    parser.add_argument("--archivo-clave", type=Path)
    args = parser.parse_args()
    try:
        with Custodia.abrir(args.base, args.diario, archivo_clave=args.archivo_clave) as s:
            resultado = ejecutar_test(s, args.informes, args.lote, args.destino)
    except ErrorCustodia:
        parser.exit(1, "No se completó el flujo privado de TEST.\n")
    print(_json(asdict(resultado)))


if __name__ == "__main__":
    main()
