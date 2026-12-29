"""Demostración ficticia reproducible y autosuficiente del gestor operativo TEST.

No utiliza identificadores ni claves deterministas, no precarga tablas de Control ni
Vinculación, no accede a Google y opera íntegramente en un directorio externo a Git.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any

from tfg.data import forms_consent, forms_hm
from . import config as cfg_mod
from . import servicios
from .store import ErrorCustodia, _ROOT, _exigir


def _construir_formulario_y_manifiesto(
    *,
    form_id: str = "TEST-DEMO-P1",
    notice_version: str = "TEST-P1",
) -> tuple[dict[str, Any], dict[str, Any], forms_hm.FormsSpec]:
    spec = forms_hm.load_forms_spec()
    qids = {
        campo: f"campo{i:02d}"
        for i, campo in enumerate(
            (k for k in spec.titles if k != "fecha_respuesta"),
            start=1,
        )
    }
    manifest = {
        "entorno": "TEST",
        "perfil": "GIT",
        "form_id": form_id,
        "timezone": "UTC",
        "notice_version": notice_version,
        "question_ids": qids,
        "decision_question_id": qids["participacion"],
        "consent_question_id": qids["consentimiento"],
    }
    obligatorias_forms = frozenset({
        "participacion", "consentimiento", "mayor_ahora", "mayor_inicio", "desde_espana",
        "referencia_confirmada", "codigo", "inicio_declarado", "minimo_3m", "estado_declarado",
        "fin_declarado", "maximo_12m", "situacion_laboral", "filtro_intereses", "intereses",
        "valoracion_general", "respuesta_propia",
    })
    items = []
    for campo, qid in qids.items():
        titulo = spec.titles[campo]
        item: dict[str, Any] = {
            "title": titulo,
            "questionItem": {
                "question": {
                    "questionId": qid,
                    "required": campo in obligatorias_forms,
                }
            },
        }
        if campo == "participacion":
            item["questionItem"]["question"]["choiceQuestion"] = {
                "type": "RADIO",
                "options": [
                    {"value": forms_consent.YES},
                    {"value": forms_consent.NO},
                ],
            }
        elif campo == "consentimiento":
            item["description"] = f"Versión de la información: {notice_version}"
            item["questionItem"]["question"]["choiceQuestion"] = {
                "type": "CHECKBOX",
                "options": [{"value": forms_consent.CONSENT_TEXT}],
            }
        items.append(item)
    form = {"formId": form_id, "items": items}
    return form, manifest, spec


def _respuesta_completa(
    spec: forms_hm.FormsSpec,
    qids: dict[str, str],
    *,
    response_id: str,
    codigo_invitacion: str,
    timestamp_creacion: datetime,
    timestamp_envio: datetime | None = None,
    variante: int = 0,
    finalizada: bool = False,
    sin_recuerdo: bool = False,
    sin_intereses: bool = False,
    indecision_hijos: bool = False,
    indecision_matrimonio: bool = False,
    ras_nivel: int = 4,
    sobreescrituras: dict[str, Any] | None = None,
) -> dict[str, Any]:
    estilos = (
        "Hablar para encontrar una solución que cubriera las necesidades de ambas personas",
        "Buscar un punto medio en el que cada persona cediera en algo",
        "Ceder para mantener la armonía, aunque mis preferencias quedaran en segundo plano",
        "Defender mi postura hasta que se aceptara, sin ceder",
        "Aplazar la conversación, cambiar de tema o retirarme para evitar el desacuerdo",
    )
    horarios = (
        "Muy matutino · Despertar de 05:00 a 06:30 y acostarse de 21:00 a 22:30",
        "Intermedio · Despertar de 07:30 a 08:30 y acostarse de 23:00 a 00:30",
        "Moderadamente vespertino · Despertar de 08:30 a 10:00 y acostarse de 00:30 a 02:00",
    )
    acuerdos = (
        "1 · Totalmente en desacuerdo",
        "2 · En desacuerdo",
        "3 · Algo en desacuerdo",
        "4 · Ni de acuerdo ni en desacuerdo",
        "5 · Algo de acuerdo",
        "6 · De acuerdo",
        "7 · Totalmente de acuerdo",
    )
    importancias = (
        "1 · Ninguna",
        "2 · Poca",
        "3 · Moderada",
        "4 · Bastante",
        "5 · Mucha",
    )
    ritmos = ("Despacio", "A un ritmo moderado", "Rápido")
    ocio = ("Nunca", "Menos de una vez al mes", "De una a tres veces al mes")

    fecha_ref = timestamp_creacion.date()
    fila: dict[str, Any] = {
        "participacion": forms_consent.YES,
        "consentimiento": forms_consent.CONSENT_TEXT,
        "mayor_ahora": "Sí",
        "mayor_inicio": "Sí",
        "desde_espana": "Sí",
        "referencia_confirmada": "Sí, puedo identificarla y es mi primera respuesta",
        "codigo": codigo_invitacion,
        "inicio_declarado": (fecha_ref - timedelta(days=480)).isoformat(),
        "minimo_3m": "Sí",
        "estado_declarado": "La relación ha terminado" if finalizada else "Seguimos juntos",
        "edad": str(24 + (variante % 10)),
        "zona": "Urbana (ciudad)",
        "estudios": "Grado universitario, diplomatura, licenciatura o equivalente",
        "distancia_declarada": "Desde 20 km hasta menos de 50 km",
        "situacion_laboral": "Estudiaba sin trabajar",
        "modelo_relacion": "Monogamia (exclusividad afectiva y sexual en la pareja)",
        "deseo_hijos": "Aún no lo había decidido" if indecision_hijos else "Sí",
        "actitud_matrimonio": "Aún no lo había decidido" if indecision_matrimonio else "Quería casarme",
        "ritmo_relacion": ritmos[variante % len(ritmos)],
        "contacto_deseado": "Una vez al día",
        "encuentros_deseados": "3 días",
        "independencia_deseada": "3 · Intermedia",
        "contacto_habitual": "Varias veces por semana, sin llegar a diario",
        "encuentros_disponibles": "3 días",
        "valor_familia": importancias[variante % len(importancias)],
        "valor_independencia": importancias[(variante + 1) % len(importancias)],
        "valor_aventura": importancias[(variante + 2) % len(importancias)],
        "valor_crecimiento_personal": importancias[(variante + 3) % len(importancias)],
        "valor_estabilidad": importancias[(variante + 4) % len(importancias)],
        "valor_salud": importancias[variante % len(importancias)],
        "valor_situacion_economica": importancias[(variante + 1) % len(importancias)],
        "valor_vida_social": importancias[(variante + 2) % len(importancias)],
        "filtro_intereses": (
            "Ninguno de la lista" if sin_intereses else "Sí, quiero indicar cuáles"
        ),
        "horario_vital": horarios[variante % len(horarios)],
        "frecuencia_ocio_nocturno": ocio[variante % len(ocio)],
        "necesidad_autonomia": "3 · Moderada",
        "estilo_conflicto": estilos[variante % len(estilos)],
        "preferencia_edad_min": "21",
        "preferencia_edad_max": "36",
        "distancia_maxima_km": "No tenía un límite de distancia",
        "preferencia_hijos": ["Quería tener hijos"],
        "preferencia_ocio_nocturno_pareja": ocio[variante % len(ocio)],
        "preferencia_mascotas": "Quería convivir con mascotas",
        "preferencia_rutina_pareja": horarios[variante % len(horarios)],
        "preferencia_valor_familia_pareja": [importancias[variante % len(importancias)]],
        "valoracion_general": (
            "No la recuerdo lo suficiente para valorarla"
            if sin_recuerdo
            else "Sí, puedo valorarla en su conjunto"
        ),
        "respuesta_propia": "Sí, he respondido de forma individual",
    }
    if not sin_intereses:
        fila["intereses"] = ["Música", "Mascotas", "Cine"] if variante % 2 == 0 else ["Música", "Deporte"]
    if finalizada:
        fila["fin_declarado"] = (fecha_ref - timedelta(days=45)).isoformat()
        fila["maximo_12m"] = "Sí"

    for idx in range(1, 11):
        fila[f"tipi_{idx:02d}"] = acuerdos[(variante + idx) % len(acuerdos)]
    for idx in range(1, 13):
        fila[f"ecr12_{idx:02d}"] = acuerdos[(variante + idx + 2) % len(acuerdos)]

    if not sin_recuerdo:
        nivel_str = str(max(1, min(5, ras_nivel)))
        inv_str = str(6 - int(nivel_str))
        for item in spec.ras_spec["items"]:
            campo = item["campo"]
            clave = inv_str if campo in ("ras7_04", "ras7_07") else nivel_str
            fila[campo] = item["opciones"][clave]

    if sobreescrituras:
        for k, v in sobreescrituras.items():
            if v is None:
                fila.pop(k, None)
            else:
                fila[k] = v

    answers = {}
    for campo, valor in fila.items():
        if valor is None or campo not in qids:
            continue
        qid = qids[campo]
        valores = valor if isinstance(valor, list) else [valor]
        answers[qid] = {
            "questionId": qid,
            "textAnswers": {"answers": [{"value": str(x)} for x in valores]},
        }

    envio = timestamp_envio or timestamp_creacion
    return {
        "responseId": response_id,
        "createTime": timestamp_creacion.isoformat().replace("+00:00", "Z"),
        "lastSubmittedTime": envio.isoformat().replace("+00:00", "Z"),
        "answers": answers,
    }


def ejecutar_demostracion_completa(raiz_externa: str | Path) -> dict[str, Any]:
    """Ejecuta una demostración integral en un directorio externo nuevo sin datos deterministas."""
    raiz = cfg_mod.validar_ruta_externa_segura(raiz_externa, es_directorio=True)
    cfg_mod.crear_directorio_privado(raiz)
    config = cfg_mod.construir_config_desde_raiz(
        raiz,
        usar_archivo_clave=True,
        zona_horaria="UTC",
        version_aviso_defecto="TEST-P1",
        descripcion="Demostración integral reproducible TEST (Bloque P1)",
    )
    ruta_config = raiz / "config_demo_test.json"

    # 1. Inicializar custodia nueva con clave aleatoria de 32 bytes (sin sobrescribir).
    init_res = servicios.inicializar_custodia(
        config,
        generar_clave=True,
        ruta_config_json=ruta_config,
    )

    secretos_emitidos: list[str] = []
    codigos_personales_h: list[str] = []
    codigos_personales_m: list[str] = []
    ids_h: list[str] = []
    ids_m: list[str] = []

    # 2. Alta de participantes, reconocimiento sin duplicados y creación de episodios.
    with servicios.abrir_custodia(config) as sesion:
        for _ in range(10):
            r_h = servicios.alta_participante(sesion)
            r_m = servicios.alta_participante(sesion)
            ids_h.append(r_h["person_id"])
            ids_m.append(r_m["person_id"])
            codigos_personales_h.append(r_h["codigo_personal"])
            codigos_personales_m.append(r_m["codigo_personal"])
            secretos_emitidos.extend([r_h["codigo_personal"], r_m["codigo_personal"]])

        reconocido = servicios.reconocer_participante(sesion, codigos_personales_h[0])
        _exigir(
            reconocido["person_id"] == ids_h[0],
            "Error al reconocer un participante ya registrado",
        )
        _exigir(
            len(servicios.listar_participantes(sesion)) == 20,
            "Se duplicó una identidad al reconocer un participante existente",
        )

    # 3. Reapertura real tras cerrar sesión (persistencia verificada) y registro de episodios.
    episodios: dict[str, dict[str, Any]] = {}
    with servicios.abrir_custodia(cfg_mod.cargar_configuracion(ruta_config)) as sesion:
        # 7 episodios elegibles + 1 puente sin recuerdo (6 componentes conexas elegibles)
        pares_normales = [
            ("ep_0", 0, 0),
            ("ep_1", 1, 1),
            ("ep_puente", 0, 1),
            ("ep_2", 2, 2),
            ("ep_3", 3, 3),
            ("ep_4", 4, 4),
            ("ep_5_reemision", 5, 5),
            ("ep_6_q14_a", 6, 6),
            ("ep_6_q14_b", 6, 6),  # Par repetido -> Q14
            ("ep_7_clean", 7, 7),
            ("ep_8_edicion", 8, 8),
            ("ep_9_negativa", 9, 9),
        ]
        for clave_ep, ih, im in pares_normales:
            ep = servicios.registrar_episodio(sesion, ids_h[ih], ids_m[im])
            episodios[clave_ep] = ep
            secretos_emitidos.extend(ep["invitaciones_emitidas"].values())

        # Verificar Q14 aplicado sobre ambos episodios del par (6, 6).
        _exigir(
            servicios.consultar_episodio(sesion, episodios["ep_6_q14_a"]["relationship_id"])["estado"]
            == "REVISION_Q14",
            "Q14 no bloqueó el primer episodio del par repetido",
        )
        _exigir(
            servicios.consultar_episodio(sesion, episodios["ep_6_q14_b"]["relationship_id"])["estado"]
            == "REVISION_Q14",
            "Q14 no bloqueó el segundo episodio del par repetido",
        )

        # Revocar invitación original de H en ep_5_reemision y reemitir una nueva.
        codigo_revocado = episodios["ep_5_reemision"]["invitaciones_emitidas"]["H"]
        invs_ep5 = servicios.listar_invitaciones(
            sesion,
            episodio=episodios["ep_5_reemision"]["relationship_id"],
            solo_vigentes=True,
        )
        inv_h_ep5 = next(i for i in invs_ep5 if i["role_hm"] == "H")
        servicios.revocar_invitacion(sesion, invitation_id=inv_h_ep5["invitation_id"], confirmada=True)
        reemitida = servicios.reemitir_invitacion(
            sesion,
            episodios["ep_5_reemision"]["relationship_id"],
            ids_h[5],
            confirmada=True,
        )
        codigo_reemitido = reemitida["codigo_invitacion"]
        secretos_emitidos.append(codigo_reemitido)
        _exigir(codigo_reemitido != codigo_revocado, "La reemisión devolvió el mismo código")

        # 4. Construir lote JSON ficticio con fecha igual o posterior a la emisión (sin precargar envíos).
        form, manifest, spec = _construir_formulario_y_manifiesto()
        qids = manifest["question_ids"]
        # Usamos marca temporal actual (UTC segundos) para cumplir emitida_utc <= creada <= now.
        t_resp = datetime.now(timezone.utc).replace(microsecond=0)
        t_edit = t_resp
        # Si queremos simular una edición posterior sin exceder time.time_ns(), creamos createTime 1s antes
        # solo si el episodio ya existía; como el episodio se acaba de emitir en el mismo segundo,
        # basta con esperar a lo sumo 1s o usar nanosegundos dentro del mismo segundo actual.
        # createTime = T.000000001Z y lastSubmittedTime = T.000000002Z -> misma marca en segundos >= emitida_utc,
        # estrictamente <= now (tras 1ms) y creacion != envio => EDICION real en forms_api!
        t_base_str = t_resp.isoformat().replace("+00:00", "")
        t_c0 = t_base_str + ".000000001Z"
        t_e1 = t_base_str + ".000000002Z"

        def _fijar_ns(resp: dict[str, Any], *, editada: bool = False) -> dict[str, Any]:
            resp["createTime"] = t_c0
            resp["lastSubmittedTime"] = t_e1 if editada else t_c0
            return resp

        respuestas_p1: list[dict[str, Any]] = []
        respuestas_p2: list[dict[str, Any]] = []

        elegibles_claves = [
            ("ep_0", False, False, False, False, 5, 2),
            ("ep_1", True, False, False, False, 4, 4),
            ("ep_puente", False, True, False, False, 4, 4),
            ("ep_2", False, False, True, False, 4, 3),
            ("ep_3", True, False, False, True, 3, 4),
            ("ep_4", False, False, False, False, 5, 4),
            ("ep_5_reemision", False, False, False, False, 4, 5),
            ("ep_7_clean", True, False, False, False, 3, 3),
        ]

        idx_r = 0
        for var, (clave, fin, sin_rec, sin_int, ind_h, ras_h, ras_m) in enumerate(elegibles_claves):
            for rol, ras in (("H", ras_h), ("M", ras_m)):
                cod = (
                    codigo_reemitido
                    if (clave == "ep_5_reemision" and rol == "H")
                    else episodios[clave]["invitaciones_emitidas"][rol]
                )
                r = _fijar_ns(
                    _respuesta_completa(
                        spec,
                        qids,
                        response_id=f"DEMO-RESP-{idx_r:03d}",
                        codigo_invitacion=cod,
                        timestamp_creacion=t_resp,
                        variante=var + (0 if rol == "H" else 1),
                        finalizada=fin,
                        sin_recuerdo=sin_rec and rol == "M",
                        sin_intereses=sin_int,
                        indecision_hijos=ind_h and rol == "H",
                        indecision_matrimonio=(clave == "ep_4" and rol == "M"),
                        ras_nivel=ras,
                    )
                )
                (respuestas_p1 if idx_r % 2 == 0 else respuestas_p2).append(r)
                idx_r += 1

        # Par repetido Q14 (ambos responden normalmente -> debe quedar en REVISION_Q14)
        for clave_q14 in ("ep_6_q14_a", "ep_6_q14_b"):
            for rol in ("H", "M"):
                r = _fijar_ns(
                    _respuesta_completa(
                        spec,
                        qids,
                        response_id=f"DEMO-Q14-{idx_r:03d}",
                        codigo_invitacion=episodios[clave_q14]["invitaciones_emitidas"][rol],
                        timestamp_creacion=t_resp,
                        variante=idx_r,
                    )
                )
                respuestas_p2.append(r)
                idx_r += 1

        # Intento con código revocado -> CODIGO_INVALIDO
        respuestas_p1.append(
            _fijar_ns(
                _respuesta_completa(
                    spec,
                    qids,
                    response_id="DEMO-REVOCADO-01",
                    codigo_invitacion=codigo_revocado,
                    timestamp_creacion=t_resp,
                    variante=99,
                )
            )
        )

        # Episodio 8: H editado (cuarentena EDICION), M con reenvío (2 responseIds con mismo código)
        respuestas_p1.append(
            _fijar_ns(
                _respuesta_completa(
                    spec,
                    qids,
                    response_id="DEMO-EDICION-H",
                    codigo_invitacion=episodios["ep_8_edicion"]["invitaciones_emitidas"]["H"],
                    timestamp_creacion=t_resp,
                    variante=15,
                ),
                editada=True,
            )
        )
        for suf in ("A", "B"):
            respuestas_p2.append(
                _fijar_ns(
                    _respuesta_completa(
                        spec,
                        qids,
                        response_id=f"DEMO-REENVIO-M-{suf}",
                        codigo_invitacion=episodios["ep_8_edicion"]["invitaciones_emitidas"]["M"],
                        timestamp_creacion=t_resp,
                        variante=16,
                    )
                )
            )

        # Episodio 9: H negativa de participación, M sin casilla de consentimiento (insuficiente)
        respuestas_p1.append(
            _fijar_ns(
                _respuesta_completa(
                    spec,
                    qids,
                    response_id="DEMO-NEGATIVA-H",
                    codigo_invitacion=episodios["ep_9_negativa"]["invitaciones_emitidas"]["H"],
                    timestamp_creacion=t_resp,
                    sobreescrituras={"participacion": forms_consent.NO, "consentimiento": None},
                )
            )
        )
        respuestas_p2.append(
            _fijar_ns(
                _respuesta_completa(
                    spec,
                    qids,
                    response_id="DEMO-INSUFICIENTE-M",
                    codigo_invitacion=episodios["ep_9_negativa"]["invitaciones_emitidas"]["M"],
                    timestamp_creacion=t_resp,
                    sobreescrituras={"consentimiento": None},
                )
            )
        )

        lote_path = config.dir_lotes / "lote_demo_p1_TEST.json"
        lote_json = {
            "manifiesto": manifest,
            "formulario": form,
            "paginas": [
                {"nextPageToken": "pagina-2", "responses": respuestas_p1},
                {"responses": respuestas_p2},
            ],
        }
        cfg_mod.escribir_archivo_privado(
            lote_path,
            json.dumps(lote_json, ensure_ascii=False),
            sobrescribir=True,
        )

        # 5. Inspeccionar y recibir el lote dos veces (segunda vez -> 0 altas nuevas).
        inspeccion = servicios.inspeccionar_lote_test(lote_path)
        rec_1 = servicios.recibir_lote_test(sesion, config, lote_path)
        rec_2 = servicios.recibir_lote_test(sesion, config, lote_path)
        _exigir(rec_2["resumen"]["altas"] == 0, "La reimportación produjo altas duplicadas")
        _exigir(
            rec_2["resumen"]["repetidas"] == inspeccion["num_respuestas"],
            "La reimportación no contabilizó todas las respuestas como repetidas",
        )

        # 6. Procesar y exportar datasets X/y + verificar vigencia.
        export_res = servicios.procesar_y_exportar_test(
            sesion,
            config,
            lote_path,
            nombre_salida="demo_export_1",
        )
        _exigir(export_res["vigente"], "La exportación recién creada debería estar vigente")
        _exigir(
            export_res["resultado"]["estado"] == "PREPARADA_TEST",
            f"Estado inesperado en exportación demo: {export_res['resultado']['estado']}",
        )
        dir_export_1 = Path(export_res["directorio_salida"])

        # 7. Copia de seguridad firmada antes de retirar.
        copia_res = servicios.crear_copia_base(sesion, config, nombre="copia_antes_retirada.sqlite")
        verif_copia = servicios.verificar_copia_base(config, copia_res["archivo_copia"])
        _exigir(verif_copia["compatible_restauracion"], "La copia firmada debería ser compatible")

        # 8. Retirada de un episodio elegible -> invalida exportación anterior.
        ep_retirar = episodios["ep_2"]["relationship_id"]
        ret_res = servicios.registrar_retirada(
            sesion,
            ids_h[2],
            episodio=ep_retirar,
            confirmada=True,
            config=config,
        )
        vig_post_ret = servicios.consultar_vigencia_exportacion(sesion, dir_export_1)
        _exigir(
            not vig_post_ret["vigente"],
            "La retirada debería haber invalidado la exportación anterior",
        )

        panel_final = servicios.panel_seguimiento(sesion, config)
        diag_final = servicios.diagnostico_sesion(sesion, config)

    # 9. Restaurar copia anterior hacia destino nuevo -> la retirada sigue aplicada.
    destino_restaurado = raiz / "base_restaurada" / "custodia_restaurada.sqlite"
    rest_res = servicios.restaurar_copia_base(
        config,
        copia_res["archivo_copia"],
        destino_restaurado,
        confirmada=True,
        ruta_config_actualizar=ruta_config,
    )
    with servicios.abrir_custodia(cfg_mod.cargar_configuracion(ruta_config)) as sesion_rest:
        estado_ep_ret = servicios.consultar_episodio(sesion_rest, ep_retirar)["estado"]
        _exigir(
            estado_ep_ret == "RETIRADA",
            "La restauración reactivó una participación retirada",
        )
        # Comprobar que la invitación revocada sigue sin estar vigente.
        invs_ep5_rest = servicios.listar_invitaciones(
            sesion_rest,
            episodio=episodios["ep_5_reemision"]["relationship_id"],
        )
        _exigir(
            any(i["estado_invitacion"] == "REVOCADA" for i in invs_ep5_rest),
            "La restauración no conservó la revocación de invitación",
        )

    # 10. Verificar rechazos de seguridad (Git y PRODUCCION).
    rechazo_git = False
    try:
        cfg_mod.construir_config_desde_raiz(_ROOT / "tmp_prohibido")
    except ErrorCustodia:
        rechazo_git = True
    _exigir(rechazo_git, "No se rechazó una ruta dentro del repositorio Git")

    rechazo_prod = False
    try:
        cfg_mod.validar_entorno_test("PRODUCCION")
    except ErrorCustodia:
        rechazo_prod = True
    _exigir(rechazo_prod, "No se rechazó el entorno PRODUCCION")

    # 11. Verificar ausencia de secretos en config, exportación y diagnóstico.
    clave_bytes = config.archivo_clave.read_bytes()
    clave_hex = clave_bytes.hex()
    textos_comprobar = [
        ruta_config.read_text(encoding="utf-8"),
        json.dumps(diag_final, ensure_ascii=False),
        json.dumps(panel_final, ensure_ascii=False),
    ]
    for fichero in dir_export_1.rglob("*"):
        if fichero.is_file() and fichero.name != "sello":
            textos_comprobar.append(fichero.read_text(encoding="utf-8"))
    for texto in textos_comprobar:
        _exigir(clave_hex not in texto, "Clave HMAC filtrada en salida")
        for secreto in secretos_emitidos:
            _exigir(secreto not in texto, "Código secreto filtrado en salida")

    return {
        "demo_ok": True,
        "raiz_externa": str(raiz),
        "config_json": str(ruta_config),
        "lote_ficticio": str(lote_path),
        "exportacion": str(dir_export_1),
        "copia_base": copia_res["archivo_copia"],
        "base_restaurada": str(destino_restaurado),
        "inicializacion": init_res["entorno"],
        "recepcion_primera": rec_1["resumen"],
        "recepcion_segunda": rec_2["resumen"],
        "exportacion_resultado": export_res["resultado"],
        "vigente_antes_retirada": export_res["vigente"],
        "vigente_despues_retirada": vig_post_ret["vigente"],
        "retirada_id": ret_res["withdrawal_id"],
        "restauracion_conserva_retirada": estado_ep_ret == "RETIRADA",
        "rechazo_ruta_git": rechazo_git,
        "rechazo_entorno_produccion": rechazo_prod,
        "cero_secretos_en_salidas": True,
        "panel_resumen": {
            "participantes": panel_final["participantes"],
            "pares": panel_final["pares"],
            "episodios_total": panel_final["episodios_total"],
            "episodios_por_estado": panel_final["episodios_por_estado"],
            "invitaciones_revocadas": panel_final["invitaciones_revocadas"],
            "retiradas_total": panel_final["retiradas_total"],
        },
    }
