"""Panel P3-D. Solo proyecta estados, acciones de catálogo y recuentos.

Los verificadores de E1, E2, E3, P3-A/B/C continúan siendo la autoridad.
No se reflejan errores internos, rutas, nombres de artefactos ni valores del operador.
"""
from __future__ import annotations

from . import ntfs

from contextlib import nullcontext
import csv
import json
import os
from collections import Counter
from pathlib import Path

from tfg.data import forms_manifest as fm, google_forms_client as google
from tfg.evaluation import matriz_hm as mx
from . import config as cfg, consultas, copias_completas as copias, seguridad, servicios
from .store import _exigir

A, B, P, N = "APTO", "BLOQUEADO", "PENDIENTE", "NO VERIFICABLE"
CONTADORES = (
    "participantes", "participantes_retirados_globales", "pares", "pares_repetidos_q14",
    "episodios_total", "episodios_con_ambos_informes", "episodios_pendientes_sin_envios",
    "episodios_pendientes_falta_informe", "episodios_candidatos_condicionales",
    "episodios_en_revision", "episodios_revision_q14", "episodios_retirados",
    "invitaciones_total", "invitaciones_validas", "invitaciones_revocadas",
    "invitaciones_en_cuarentena", "respuestas_recibidas_total", "respuestas_aceptadas",
    "respuestas_rechazadas_total", "respuestas_en_cuarentena", "incidencias_activas",
    "incidencias_en_revision", "incidencias_resueltas", "retiradas_total",
    "propagaciones_pendientes",
)


def _fila(estado, accion, **medidas):
    _exigir(estado in (A, B, P, N) and all(type(v) is int and v >= 0 for v in medidas.values()))
    return {"estado": estado, "accion": accion, **medidas}


def _evaluar(fn, accion, *args):
    # Una sonda fallida no debe exponer la excepción ni dar por buenas las demás.
    try:
        return fn(*args)
    except Exception:
        return _fila(B, accion)


def _informes(s, c, inicializada):
    if not inicializada and not c.informes.exists():
        return _fila(P, "Recibir el primer lote ficticio con el gestor.")
    _exigir(inicializada and c.informes.is_file() and not c.informes.is_symlink()
            and c.informes.stat().st_nlink == 1)
    s._db.execute("ATTACH DATABASE ? AS recepcion", (c.informes.as_uri() + "?mode=ro",))
    try:
        with s._transaccion() as db:
            s._verificar_informes_en_tx()
            cantidad = db.execute("SELECT COUNT(*) FROM recepcion.informes").fetchone()[0]
    finally:
        s._db.execute("DETACH DATABASE recepcion")
    return _fila(A, "Repetir tras cada recepción.", informes=cantidad)


def _registro(c):
    if not c.google_form_id:
        return _fila(P, "Configurar un formulario ficticio del entorno.")
    fm.validar_form_id_entorno(c.google_form_id, entorno=c.entorno,
                               notice_version=c.version_aviso_defecto, timezone_str=c.zona_horaria)
    return _fila(A, "Revisar el registro si cambia el formulario.")


def _manifest(c):
    if not c.google_ruta_manifiesto:
        return _fila(P, "Congelar el manifiesto del entorno.")
    m = json.loads(c.google_ruta_manifiesto.read_text(encoding="utf-8-sig"))
    _exigir(m["entorno"] == c.entorno and m["form_id"] == c.google_form_id
            and m["notice_version"] == c.version_aviso_defecto and m["timezone"] == c.zona_horaria
            and m["perfil"] == "GIT")
    ids = m["question_ids"]
    spec = fm.cargar_especificacion_v1()
    esperados = {q["clave_piloto"]: q["codigo"] for q in spec["preguntas"]}
    _exigir(ids.keys() == esperados.keys() and len(set(ids.values())) == len(ids)
            and all(isinstance(v, str) and v.strip() for v in ids.values())
            and m["decision_question_id"] == ids["participacion"]
            and m["consent_question_id"] == ids["consentimiento"])
    if not fm.es_manifiesto_v2(m):
        return _fila(P, "Migrar el manifiesto de ensayo a la versión congelada V2.")
    _exigir(m["manifest_version"] == fm.MANIFEST_VERSION
            and m["spec_version"] == fm.SPEC_VERSION
            and m["contract_version"] == fm.contract_hm.CONTRACT_VERSION
            and m["revision"]["estado"] == "CONGELADO_" + c.entorno
            and m["question_id_to_variable"] == {v: k for k, v in ids.items()}
            and set(m["questions"]) == set(ids.values()))
    qm, inverso, congeladas = fm._validar_estructura_contra_especificacion_a(m, spec)
    _exigir(qm == ids and inverso == m["question_id_to_variable"]
            and congeladas == m["questions"] and len(m["sections"]) == len(spec["pantallas"]))
    for k, v in ids.items():
        _exigir(m["questions"][v]["variable"] == k and m["questions"][v]["codigo"] == esperados[k])
    keys = ("form_id", "contract_version", "spec_version", "notice_version", "decision_question_id",
            "consent_question_id", "questions", "sections", "conditional_jumps")
    payload = fm._payload_huella(**{k: m[k] for k in keys})
    _exigir(fm._sha256_canonico(payload) == m["normalized_spec_sha256"])
    return _fila(A, "Contrastar la estructura remota solo con autorización.", preguntas=len(ids))


def _oauth(c):
    if not (c.google_ruta_credenciales and c.google_ruta_token):
        return _fila(P, "Configurar OAuth de escritorio y token exclusivos de este entorno.")
    cliente = google.cargar_credenciales_cliente(c.google_ruta_credenciales)
    _exigir(not c.google_project_id or c.google_project_id == cliente.project_id)
    token = google._cargar_token_crudo(c.google_ruta_token, entorno_esperado=c.entorno)
    _exigir(token.get("client_id_sha256"))
    d = google.diagnostico_credenciales(c.google_ruta_credenciales, c.google_ruta_token, entorno=c.entorno)
    _exigir(d["token_valido"] and not d["requiere_reautorizacion"])
    if d["access_token_expirado"]:
        return _fila(P, "Renovar el acceso mediante el procedimiento OAuth autorizado.")
    return _fila(A, "Confirmar manualmente la cuenta y su titularidad. Solo se validó el formato local.")


def _lectura(c, http_fn):
    # Solo forms.get. Una credencial simulada jamás se envía a la red.
    reg = fm.validar_form_id_entorno(c.google_form_id, entorno=c.entorno,
        notice_version=c.version_aviso_defecto, timezone_str=c.zona_horaria)
    if http_fn is None:
        _exigir(reg["modo"] in ("INSTANCIA_REAL_TEST_AUTORIZADA", "INSTANCIA_REAL_PREPROD_AUTORIZADA"))
        _exigir(c.google_project_id and c.google_cuenta_autorizada_esperada)
    else:
        _exigir(reg["modo"].startswith("SIMULADO_"))
    m = json.loads(c.google_ruta_manifiesto.read_text(encoding="utf-8-sig"))
    cliente = google.GoogleFormsClient(c.google_ruta_credenciales, c.google_ruta_token,
        entorno=c.entorno, **({"http_fn": http_fn} if http_fn is not None else {}))
    form = cliente.obtener_formulario(c.google_form_id)
    _exigir(fm.verificar_formulario_contra_manifiesto(form, m, entorno_esperado=c.entorno).valido)
    return _fila(A, "Lectura simulada. No acredita conexión real." if http_fn else
                 "Lectura de estructura puntual. Revisar ante cualquier cambio.")


def _copias(c):
    inv = servicios.consultar_inventario_copias(c)
    total = inv["copias_completas_count"]
    err = inv["errores_recuperacion_pendientes_count"]
    malas = sum(not v.get("cabecera_valida") or v.get("entorno") != c.entorno
                or v.get("instancia_id") != c.instancia_id for v in inv["copias_completas"])
    _exigir(c.dir_copias.is_dir())
    estado = B if malas or err else A if total else P
    return _fila(estado, "Revisar errores y cabeceras." if estado == B else
                 "Verificar la copia cifrada con P3-B." if total else "Crear copia completa P3-B.",
                 completas=total, solo_e1=inv["copias_e1_limitadas_count"],
                 errores=err, cabeceras_invalidas=malas)


def _registro_copia(c, estado):
    # Un registro local de verificación no equivale a repetir el descifrado.
    ultima = servicios.consultar_inventario_copias(c)["ultima_copia_verificada"]
    if not ultima:
        return _fila(P, "Verificar una copia completa con la clave externa.")
    _exigir(ultima["compatible_restauracion"] is True and ultima["entorno"] == c.entorno
            and ultima["instancia_id"] == c.instancia_id)
    nombre = ultima["nombre"]
    _exigir(Path(nombre).name == nombre and nombre.endswith(".tfgbkp"))
    p = c.dir_copias / nombre
    _exigir(p.is_file() and not p.is_symlink() and not p.is_junction()
            and copias._sha256_archivo(p)[1] == ultima["sha256_paquete"])
    if (ultima["revision"], ultima["secuencia_diario"]) != estado[2:4]:
        return _fila(P, "Actualizar copia y verificación tras los cambios.")
    return _fila(A, "Registro y huella coinciden. Repetir verificación P3-B antes de restaurar.")


def _testigo(s, c, estado, prot, testigo):
    if not prot and not testigo:
        return _fila(P, "Indicar estado cifrado y testigo del canal separado.")
    _exigir(prot and testigo)
    prot, testigo = (cfg.validar_ruta_externa_segura(x) for x in (prot, testigo))
    _exigir(not prot.parent.is_relative_to(testigo.parent)
            and not testigo.parent.is_relative_to(prot.parent) and prot.suffix.lower() == ".tfgprot")
    t = copias._cargar_y_validar_testigo_proteccion(testigo, s._key)
    _exigir(t["entorno"] == c.entorno and t["instancia_id"] == c.instancia_id
            and t["version_contrato"] == c.version_contrato
            and t["sha256_paquete_proteccion"] == copias._sha256_archivo(prot)[1]
            and (t["uuid"], t["generacion"], t["revision"], t["secuencia_diario"],
                 t["ultimo_hecho_hex"]) == (*estado[:4], estado[4].hex()))
    return _fila(A, "Firma y estado coinciden con el diario local. Mantener canales independientes.")

def _retiradas(s, c):
    panel = servicios.panel_retiradas_p3c(s, config=c, form_id=c.google_form_id)
    estados = Counter(v["estado"] for sol in panel["solicitudes"] for v in sol["destinos"].values())
    google_pend = sum(sol["destinos"]["RECEPCION_GOOGLE"]["estado"] != "VERIFICADO"
                      for sol in panel["solicitudes"])
    return _fila(B if estados["BLOQUEADO"] else P if panel["abiertas_count"] else A,
                 "Resolver destinos en opción 8. Google requiere barrido completo." if panel["abiertas_count"]
                 else "Revisar tras cada nuevo lote.", abiertas=panel["abiertas_count"],
                 completas=panel["completas_count"], google_sin_comprobante=google_pend,
                 pendientes=estados["PENDIENTE"], bloqueados=estados["BLOQUEADO"],
                 ejecutados=estados["EJECUTADO"], verificados=estados["VERIFICADO"])


def _inventario(s, c, politica):
    pol = servicios.cargar_politica_conservacion(politica)
    inv = servicios.inventario_ciclo_vida(s, c, ruta_politica=politica)
    tmp = inv["lotes_temporales_google"]
    vencidos = sum(t["antiguedad_horas"] >= c.google_retencion_lote_horas for t in tmp)
    pendientes = sum(x.get("plazo_dias") is None and x.get("plazo_horas") is None
                     for x in pol["categorias"].values())
    return _fila(P if vencidos or pendientes else A, "Revisar plazos y previsualizar limpieza. Sin borrado.",
                 lotes=len(inv["lotes_locales"]), temporales=len(tmp), temporales_vencidos=vencidos,
                 exportaciones=len(inv["exportaciones_e3"]), copias_y_estados=len(inv["copias"]),
                 categorias_sin_plazo=pendientes)


def _csv(p, columnas):
    with p.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        _exigir(next(rows) == list(columnas))
        datos = list(rows)
    _exigir(all(len(r) == len(columnas) for r in datos))
    return datos


def _paquete(s, c, p):
    from .flujo_test import _comprobar_paquete
    # Mantener la instantánea E1 durante la verificación. No confiar en un resumen suelto.
    with s._transaccion():
        _exigir(_comprobar_paquete(s, p, entorno_esperado=c.entorno))
        control = p / "control"
        m = json.loads((control / "resumen.json").read_text(encoding="utf-8"))
        _exigir(m["objetivo"] == "M05_025" and m["referencia"] == "M01" and m["q_sem"] is None
                and m["ratified"] is False and m["entrenamiento_modelos"] is False)
        mx.auditar_columnas(mx.X_COLUMNAS)
        _exigir(len(mx.X_COLUMNAS) == 49)
        n = m["n"]
        for archivo, columnas in (("X", mx.X_COLUMNAS), ("y", ["M05_025"]), ("M01", ["M01"])):
            _exigir(len(_csv(p / "matriz" / (archivo + ".csv"), columnas)) == n)
        elig = _csv(control / "elegibilidad.csv", ["referencia_privada", "motivo", "posicion"])
        _exigir(sorted(int(r[2]) for r in elig if r[2]) == list(range(n)))
        parti = _csv(control / "particiones.csv", ["posicion", "componente", "bloque"])
        _exigir([r[0] for r in parti] == list(map(str, range(n))))
        grupos = {}
        for _, comp, bloque in parti:
            _exigir(comp and grupos.setdefault(comp, bloque) == bloque)
        _exigir(len(grupos) == m["componentes"])
        listo = m["estado"] == "PREPARADA_TEST"
        if listo:
            _exigir(set(grupos.values()) == set("01234") and (p / "desarrollo").is_dir())
        else:
            _exigir(m["estado"] in {"COMPONENTES_INSUFICIENTES", "JACCARD_SIN_AJUSTE"})
        _exigir(_comprobar_paquete(s, p, entorno_esperado=c.entorno))
        return n, len(elig) - n, len(grupos), listo


def _salidas(s, c):
    buenas, invalidas = [], 0
    for p in c.dir_exportaciones.iterdir():
        if p.is_symlink() or p.is_junction():
            invalidas += 1
        elif p.is_dir():
            try:
                buenas.append(_paquete(s, c, p))
            except Exception:
                invalidas += 1
    listas = sum(x[3] for x in buenas)
    # Nunca sumar personas o filas entre distintas instantáneas.
    detalle = {}
    if len(buenas) == 1:
        n, excluidas, grupos, _ = buenas[0]
        detalle = dict(elegibles=n, excluidas=excluidas, componentes=grupos)
    estado = B if invalidas and not buenas else P if invalidas or len(buenas) != 1 or not listas else A
    accion = ("Aislar paquetes no vigentes. Regenerar y verificar con opción 11." if invalidas
              else "Exportar tras revisar elegibilidad." if not buenas
              else "Seleccionar y verificar una única versión vigente." if len(buenas) > 1
              else "Revisar componentes y ajuste de pliegues." if not listas
              else "Comprobar vigencia de nuevo antes de cada uso.")
    return _fila(estado, accion, vigentes=len(buenas), no_vigentes=invalidas,
                 con_particiones_preparadas=listas, **detalle)


def _aislamiento(c, otras):
    if not otras:
        return _fila(P, "Comparar con la configuración del otro entorno ficticio.")
    for otra in otras:
        _exigir(otra.entorno in cfg.ENTORNOS_OPERATIVOS and otra.entorno != c.entorno
                and cfg.validar_aislamiento_entre_configs(c, otra)["aisladas"])
    return _fila(A, "Repetir al cambiar rutas o claves.", comparadas=len(otras))


def _seguridad(c, otras, datos):
    claves = {"permisos_ntfs": "veredicto_carpetas_ntfs", "cifrado_volumen": "veredicto_volumenes_y_cifrado",
              "proteccion_secretos": "veredicto_secretos"}
    acciones = ("Revisar propietario y ACL locales en Windows.", "Verificar NTFS y BitLocker protegido en Windows.",
                "Comprobar separación y protección de HMAC y OAuth.")
    try:
        diag = servicios.diagnosticar_entorno_y_seguridad(c, otras_configs=otras)
    except Exception:
        diag = {}
    for (nombre, campo), accion in zip(claves.items(), acciones):
        val = diag.get(campo)
        if nombre != "proteccion_secretos" and os.name != "nt":
            val = N
        datos[nombre] = _fila(val if val in (A, B) else N, accion)


def _requisitos(ruta):
    resultado = seguridad.evaluar_requisitos_institucionales(ruta)
    _exigir(not resultado["aviso_archivo"])
    referencias = sum(i["estado"].startswith("EVIDENCIA_DOCUMENTADA") for i in resultado["requisitos"])
    return _fila(P, "Someter referencias a revisión. Ninguna declaración habilita producción.",
                 referencias_declaradas=referencias)


def _base(entorno):
    return {
        "entorno": entorno if entorno in cfg.ENTORNOS_OPERATIVOS else "NO OPERATIVO",
        "produccion_habilitada": False, "produccion": B, "estado_ensayo": B,
        "lectura": "SIN RED", "evidencia": {},
        "manual": {
            "cuenta": _fila(P, "Verificar cuenta, responsables y privilegios mínimos."),
            "almacenamiento": _fila(P, "Confirmar cifrado efectivo de todos los soportes y separación de claves."),
            "recuperacion": _fila(P, "Probar restauración y custodia independiente del testigo."),
            "propagacion": _fila(P, "Documentar intervención en Forms, Sheets, Drive, papelera y versiones."),
        },
        "institucional": {
            "autorizaciones": _fila(P, "Documentar decisiones UMA, CEUMA, DPD y tutor, avisos y conservación."),
            "desastre_total": _fila(B, "Falta autoridad antirretroceso independiente. Sin diario, solo inspección."),
        },
        "metodologia": {
            "pendientes": ["PEND-%02d" % i for i in range(1, 8)],
            "estado": P, "accion": "Revisar PEND-01 a PEND-07. Q M05_025 provisional, M01 de referencia.",
            "ratified": False, "q_sem": None, "entrenamiento": False,
        },
    }


def bloqueado():
    r = _base(None)
    r["evidencia"]["configuracion"] = _fila(B, "Revisar configuración externa y entorno ficticio.")
    return r


def diagnosticar(c, *, otras=(), politica=None, proteccion=None, testigo=None, requisitos=None,
                 probar_lectura_autorizada=False, http_fn=None, sesion=None):
    """Lectura local por defecto. El estado de ensayo nunca habilita producción."""
    if c.entorno not in cfg.ENTORNOS_OPERATIVOS:
        return bloqueado()
    try:
        ntfs.comprobar_perfil(c)
    except ntfs.BloqueoNTFS:
        r = bloqueado()
        r["evidencia"]["permisos_ntfs"] = _fila(B, "RSK-01. Revisar cuenta, propietario y ACL de derivados.")
        return r
    r = _base(c.entorno)
    if requisitos is not None:
        r["institucional"]["declaraciones"] = _evaluar(
            _requisitos, "Revisar registro documental. No habilita producción.", requisitos)
    e = r["evidencia"]
    e["aislamiento"] = _evaluar(_aislamiento, "Separar configuraciones, claves y formularios.", c, otras)
    _seguridad(c, otras, e)
    e["registro"] = _evaluar(_registro, "Revisar autorización del registro y entorno.", c)
    e["manifiesto"] = _evaluar(_manifest, "Revisar contrato, mapa, zona, aviso y huella V2.", c)
    e["oauth"] = _evaluar(_oauth, "Verificar proyecto, entorno, permisos y vigencia del token.", c)
    e["conexion"] = _fila(N, "Sin consulta remota. Solo probar lectura si está expresamente autorizada.")
    e["copias"] = _evaluar(_copias, "Revisar inventario y registro P3-B.", c)
    try:
        with (nullcontext(sesion) if sesion is not None else servicios.abrir_custodia(c)) as s:
            servicios.validar_correspondencia_sesion_config(s, c)
            with s._transaccion() as db:
                vinculo = consultas._tiene_tabla(db, "gestor_vinculo_entorno")
                s._comprobar(restaurando=False)
                inicial = s._estado("diario.control")
            v = consultas.estado_sesion(s)
            _exigir(v["integridad_ok"])
            e["vinculo"] = (_fila(A, "Entorno, contrato e instancia comprobados.")
                            if vinculo else _fila(N, "TEST legado sin vínculo. Usar una instancia sellada."))
            e["custodia"] = _fila(A, "Mantener E1 y diario juntos en la misma generación.",
                                 hechos=v["hechos_diario"], revision=v["revision"])
            e["informes_e2"] = _evaluar(_informes, "Detener recepción. Verificar archivo y firmas E2.",
                                         s, c, v["recepcion_e2_inicializada"])
            e["testigo"] = _evaluar(_testigo, "Revisar vigencia de estado y testigo. Conservar el diario.",
                                     s, c, inicial, proteccion, testigo)
            e["verificacion_registrada"] = _evaluar(_registro_copia, "Reverificar el paquete con P3-B.", c, inicial)
            e["retiradas"] = _evaluar(_retiradas, "Revisar solicitudes P3-C y comprobantes.", s, c)
            e["conservacion"] = _evaluar(_inventario, "Revisar política y directorios.", s, c, politica)
            if e["informes_e2"]["estado"] == A:
                e["exportaciones"] = _evaluar(_salidas, "Verificar directorio E3.", s, c)
            else:
                e["exportaciones"] = _fila(e["informes_e2"]["estado"], "Resolver E2 antes de evaluar E3.")
            p = consultas.panel_seguimiento(s)
            r.update({k: p[k] for k in CONTADORES if type(p.get(k)) is int})
            revisar = p["incidencias_activas"] + p["incidencias_en_revision"] + p["episodios_revision_q14"]
            e["revision"] = _fila(P if revisar or p["invitaciones_en_cuarentena"] else A,
                                  "Revisar opción 7. No fusionar episodios repetidos.")
            sync = p["ultima_sincronizacion_google"]
            e["ultima_sincronizacion"] = _fila(
                P if not sync else B if sync["estado"] != "OK" or sync["form_id"] != c.google_form_id
                else P if sync["ausentes_inesperadas"] or sync["en_cuarentena"] else A,
                "Revisar sincronización y reconciliar antes de exportar.",
                **({k: sync[k] for k in ("descargadas", "aceptadas", "repetidas", "rechazadas", "ausentes_inesperadas")
                    if type(sync.get(k)) is int} if sync else {}))
            with s._transaccion():
                _exigir(inicial == s._estado("diario.control"))
    except Exception:
        for k in ("vinculo", "custodia", "informes_e2", "testigo", "verificacion_registrada", "retiradas",
                  "conservacion", "exportaciones", "ultima_sincronizacion"):
            e[k] = _fila(B, "Detener operaciones. Revisar vínculo, E1 y diario vigente. Repetir sin concurrencia.")
        e.pop("revision", None)
        for k in CONTADORES:
            r.pop(k, None)
    if probar_lectura_autorizada:
        protegida = http_fn is not None or all(e[k]["estado"] == A for k in
            ("permisos_ntfs", "cifrado_volumen", "proteccion_secretos", "aislamiento"))
        if protegida and all(e[k]["estado"] == A for k in ("vinculo", "custodia", "registro", "manifiesto", "oauth")) and not any(
                e[k]["estado"] == B for k in ("aislamiento", "informes_e2")):
            r["lectura"] = "SIMULADA" if http_fn is not None else "SOLICITADA"
            e["conexion"] = _evaluar(_lectura, "Revisar autorización y estructura. No sincronizar.", c, http_fn)
        else:
            e["conexion"] = _fila(B, "Resolver bloqueos locales antes de probar la conexión.")
    estados = {v["estado"] for v in e.values()}
    r["estado_ensayo"] = next(x for x in (B, N, P, A) if x in estados)
    return r


def lineas(r):
    yield f"Panel de seguimiento P3-D | {r['entorno']} | {r['estado_ensayo']} | {r['lectura']}"
    yield "PRODUCCION BLOQUEADA · Solo datos ficticios · Sin entrenamiento"
    if "participantes" in r:
        yield (f"Participantes: {r['participantes']} | Pares: {r['pares']} | "
               f"Repetidos Q14: {r['pares_repetidos_q14']}")
        yield (f"Episodios totales: {r['episodios_total']} | Ambos informes: {r['episodios_con_ambos_informes']} | "
               f"Sin envíos: {r['episodios_pendientes_sin_envios']} | Falta informe: {r['episodios_pendientes_falta_informe']}")
        yield (f"Candidatos condicionales: {r['episodios_candidatos_condicionales']} | "
               f"Revisión: {r['episodios_en_revision']} | Q14: {r['episodios_revision_q14']} | "
               f"Retirados: {r['episodios_retirados']}")
        yield "Solo una exportación vigente acredita filas elegibles. Dos informes por sí solos no bastan."
        yield (f"Invitaciones: total={r['invitaciones_total']} | válidas={r['invitaciones_validas']} | "
               f"revocadas={r['invitaciones_revocadas']} | cuarentena={r['invitaciones_en_cuarentena']}")
        yield (f"Respuestas: {r['respuestas_recibidas_total']} | Aceptadas: {r['respuestas_aceptadas']} | "
               f"Rechazadas: {r['respuestas_rechazadas_total']} | Cuarentena: {r['respuestas_en_cuarentena']}")
        yield (f"Incidencias: activas={r['incidencias_activas']} | en revisión={r['incidencias_en_revision']} | "
               f"resueltas={r['incidencias_resueltas']} | Retiradas: {r['retiradas_total']}")
    for grupo in ("evidencia", "manual", "institucional", "metodologia"):
        yield grupo.upper()
        filas = r[grupo] if grupo != "metodologia" else {"Q": r[grupo]}
        for nombre, fila in filas.items():
            medidas = " ".join(f"{k}={v}" for k, v in fila.items() if type(v) is int)
            yield f"  {nombre} [{fila['estado']}] {medidas}  {fila['accion']}"
