"""Pruebas integrales P2.06 y P2.07: integración en gestor, reconciliación y 8 casos especiales."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import secrets
import time

import pytest

from tfg.custodia import config as cfg_mod
from tfg.custodia import consultas, demo_test, flujo_test, gestor, servicios, store
from tfg.data import forms_consent, forms_hm, forms_manifest, google_forms_client as gfc

FORM_ID_TEST_REAL = "1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI"
FORM_ID_CANDIDATO = "1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q"
URL_FORM_TEST_LIMPIA = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSfKGAkOnVXsyvoUdFND6XfhOAPLDDZKYcs0ZtsdvgMKiFP3AA/viewform"
)


def _crear_creds_y_token(oauth_dir: Path) -> tuple[Path, Path]:
    oauth_dir.mkdir(parents=True, exist_ok=True)
    creds = oauth_dir / "client_secret_test.json"
    tok = oauth_dir / "token_forms_test.json"
    creds.write_text(
        json.dumps(
            {
                "installed": {
                    "client_id": "123456-test.apps.googleusercontent.com",
                    "client_secret": "GOCSPX-test-secret",
                    "project_id": "tfg-forms-test",
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": ["http://localhost"],
                }
            }
        ),
        encoding="utf-8",
    )
    exp_utc = (datetime.now(timezone.utc) + timedelta(hours=1)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    tok.write_text(
        json.dumps(
            {
                "entorno": "TEST",
                "access_token": "ya29.test-token-ok",
                "refresh_token": "1//test-refresh-ok",
                "token_type": "Bearer",
                "scopes": list(gfc.SCOPES_FORMS_SOLO_LECTURA),
                "expires_at_utc": exp_utc,
                "issued_at_utc": "2026-12-29T00:00:00Z",
            }
        ),
        encoding="utf-8",
    )
    return creds, tok


def _construir_formulario_real_shaped(form_id: str = FORM_ID_TEST_REAL) -> tuple[dict, dict]:
    spec_v1 = forms_manifest.cargar_especificacion_v1()
    items: list[dict] = []
    sec_actual = None
    for idx, p in enumerate(spec_v1["preguntas"], start=1):
        sec = p["seccion"]
        if sec != sec_actual:
            if sec_actual is not None:
                items.append({"itemId": f"sec_{sec.lower()}", "title": sec, "pageBreakItem": {}})
            sec_actual = sec
        qid = f"qid_{p['codigo'].lower()}"
        required = not p["obligatoria_forms"].startswith("No")
        tipo = p["tipo_forms"]
        if tipo in ("RADIO", "CHECKBOX"):
            q_body = {
                "questionId": qid,
                "required": required,
                "choiceQuestion": {
                    "type": tipo,
                    "options": [{"value": opt} for opt in p["opciones"].keys()],
                },
            }
        else:
            q_body = {"questionId": qid, "required": required, "textQuestion": {"paragraph": False}}
        item = {"itemId": f"item_{idx:02d}", "title": p["enunciado_forms"], "questionItem": {"question": q_body}}
        if p["clave_piloto"] == "consentimiento":
            item["description"] = "Versión de la información: TEST-FORM-A-V1"
        items.append(item)
    form = {
        "formId": form_id,
        "info": {"title": "Estudio sobre relaciones de pareja", "documentTitle": "Formulario A · TEST API"},
        "items": items,
    }
    man = forms_manifest.construir_manifiesto_desde_forms_get(
        form,
        notice_version="TEST-FORM-A-V1",
        timezone_str="Europe/Madrid",
    )
    return form, man


def _respuesta_completa(
    spec: forms_hm.FormsSpec,
    qids: dict[str, str],
    *,
    response_id: str,
    codigo: str,
    fecha: datetime,
    variante: int = 0,
    editada: bool = False,
    negativa: bool = False,
    sin_evidencia: bool = False,
) -> dict:
    if negativa:
        answers = {
            qids["participacion"]: {
                "questionId": qids["participacion"],
                "textAnswers": {"answers": [{"value": forms_consent.NO}]},
            }
        }
        stamp = fecha.isoformat().replace("+00:00", "Z")
        return {
            "formId": FORM_ID_TEST_REAL,
            "responseId": response_id,
            "createTime": stamp,
            "lastSubmittedTime": stamp,
            "answers": answers,
        }

    resp = demo_test._respuesta_completa(
        spec,
        qids,
        response_id=response_id,
        codigo_invitacion=codigo,
        timestamp_creacion=fecha,
        timestamp_envio=(fecha + timedelta(minutes=15)) if editada else fecha,
        variante=variante,
        sobreescrituras={"edad": "35"} if editada else None,
    )
    resp["formId"] = FORM_ID_TEST_REAL
    if sin_evidencia:
        resp["answers"].pop(qids["consentimiento"], None)
    return resp


def _http_mock(form: dict, paginas_fn):
    def _call(method: str, url: str, headers: dict, body: bytes | None, timeout: float):
        if "/responses" in url:
            paginas = paginas_fn()
            if isinstance(paginas, Exception):
                raise paginas
            idx = 0
            if "pageToken=p2" in url:
                idx = 1
            return gfc.RespuestaHTTP(200, {}, json.dumps(paginas[idx]).encode("utf-8"))
        return gfc.RespuestaHTTP(200, {}, json.dumps(form).encode("utf-8"))

    return _call


def _iniciar_sesion_con_google(tmp_path: Path):
    creds, tok = _crear_creds_y_token(tmp_path / "oauth_privado")
    form, man = _construir_formulario_real_shaped()
    man_path = tmp_path / "manifiesto_real_test_v2.json"
    man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    raiz = tmp_path / "sesion_p2"
    raiz.mkdir()
    conf = cfg_mod.construir_config_desde_raiz(
        raiz,
        usar_archivo_clave=True,
        zona_horaria="Europe/Madrid",
        version_aviso_defecto="TEST-FORM-A-V1",
    )
    ruta_cfg = raiz / "config_custodia_test.json"
    servicios.inicializar_custodia(conf, generar_clave=True, ruta_config_json=ruta_cfg)
    conf, _ = servicios.configurar_google_forms_test(
        conf,
        google_form_id=FORM_ID_TEST_REAL,
        google_form_url=URL_FORM_TEST_LIMPIA,
        google_ruta_credenciales=creds,
        google_ruta_token=tok,
        google_ruta_manifiesto=man_path,
        google_retencion_lote_horas=24,
        ruta_config_json=ruta_cfg,
    )
    return conf, ruta_cfg, form, man


def test_p2_06_config_referencias_externas_sin_tokens_y_purga_lotes(tmp_path: Path):
    conf, ruta_cfg, _, _ = _iniciar_sesion_con_google(tmp_path)

    # 1) Recarga limpia desde disco y verificación de ausencia de tokens/secretos
    recargada = cfg_mod.cargar_configuracion(ruta_cfg)
    assert recargada.google_form_id == FORM_ID_TEST_REAL
    assert recargada.google_form_url == URL_FORM_TEST_LIMPIA
    assert recargada.google_retencion_lote_horas == 24
    raw_txt = ruta_cfg.read_text(encoding="utf-8")
    assert "ya29." not in raw_txt and "GOCSPX-" not in raw_txt

    # 2) Rechaza token incrustado en google_ruta_token o claves prohibidas
    datos_bad = recargada.to_dict()
    datos_bad["google_ruta_token"] = "ya29.token-incrustado"
    with pytest.raises(store.ErrorCustodia):
        cfg_mod.ConfigCustodia.from_dict(datos_bad)

    datos_bad2 = recargada.to_dict()
    datos_bad2["refresh_token"] = "1//prohibido"
    with pytest.raises(store.ErrorCustodia):
        cfg_mod.ConfigCustodia.from_dict(datos_bad2)

    # 3) Rechaza form_id de candidato definitivo en configuración
    datos_bad3 = recargada.to_dict()
    datos_bad3["google_form_id"] = FORM_ID_CANDIDATO
    with pytest.raises(store.ErrorCustodia):
        cfg_mod.ConfigCustodia.from_dict(datos_bad3)

    # 4) Rechaza URL con parámetro prefill entry.* o código incrustado
    with pytest.raises(store.ErrorCustodia):
        cfg_mod.validar_url_google_forms_sin_codigo(URL_FORM_TEST_LIMPIA + "?entry.12345=ABCD-EFGH-JKLM")
    with pytest.raises(store.ErrorCustodia):
        cfg_mod.validar_url_google_forms_sin_codigo(URL_FORM_TEST_LIMPIA + "#ABCD-EFGH-JKLM")

    # 5) Regla de purga de lotes temporales (conserva recientes y borra vencidos sin tocar otros lotes)
    viejo = recargada.dir_lotes / f"{cfg_mod.PREFIJO_LOTE_TMP_GOOGLE}viejo.json"
    reciente = recargada.dir_lotes / f"{cfg_mod.PREFIJO_LOTE_TMP_GOOGLE}reciente.json"
    manual = recargada.dir_lotes / "lote_manual_usuario.json"
    for p in (viejo, reciente, manual):
        p.write_text("{}", encoding="utf-8")
    ahora = time.time()
    # Marcar 'viejo' con 48h de antigüedad
    import os
    os.utime(viejo, (ahora - 48 * 3600, ahora - 48 * 3600))
    os.utime(reciente, (ahora - 3600, ahora - 3600))

    purga = cfg_mod.purgar_lotes_temporales_google(recargada, ahora_epoch=ahora)
    assert purga["eliminados"] == [viejo.name]
    assert purga["conservados"] == [reciente.name]
    assert not viejo.exists() and reciente.exists() and manual.exists()


def test_p2_07_circuito_completo_y_los_ocho_casos_especiales(tmp_path: Path, monkeypatch):
    conf, ruta_cfg, form, man = _iniciar_sesion_con_google(tmp_path)
    spec = forms_hm.load_forms_spec()
    qids = man["question_ids"]
    t_emision = (datetime.now(timezone.utc) - timedelta(days=3)).replace(hour=10, minute=0, second=0, microsecond=0)
    t_resp = t_emision + timedelta(hours=2)

    paginas_actuales: list[dict] = []
    fallo_red: Exception | None = None

    def _get_paginas():
        if fallo_red is not None:
            return fallo_red
        return paginas_actuales

    http = _http_mock(form, _get_paginas)

    with servicios.abrir_custodia(conf) as s:
        # Alta y reconocimiento de participantes (Caso 1: persona h1 en varios episodios)
        cod_h1 = servicios.alta_participante(s)["codigo_personal"]
        pid_h1 = servicios.reconocer_participante(s, cod_h1)["person_id"]
        pid_m1 = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
        pid_m2 = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
        pid_h2 = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
        pid_m3 = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
        pid_h3 = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
        pid_m4 = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]

        with monkeypatch.context() as mp:
            mp.setattr(store, "_utc", lambda fecha: int(t_emision.timestamp()))
            # Ep 1: circuito nominal + Caso 2 (M tarda en responder)
            ep1 = servicios.registrar_episodio(s, pid_h1, pid_m1)
            # Ep 2: Caso 1 (misma persona h1 en segundo episodio) + Caso 7 (retirada posterior)
            ep2 = servicios.registrar_episodio(s, pid_h1, pid_m2)
            # Ep 3 y Ep 4: Caso 4 (pareja repetida Q14)
            ep3 = servicios.registrar_episodio(s, pid_h2, pid_m3)
            ep4 = servicios.registrar_episodio(s, pid_h2, pid_m3)
            # Ep 5: Caso 6 (edición posterior -> cuarentena) + Caso 3 (revocación y sustitución)
            ep5 = servicios.registrar_episodio(s, pid_h3, pid_m4)

        assert ep4["en_q14"] is True and ep4["estado"] == "REVISION_Q14"

        # Entrega separada de enlace limpio y código individual (P2.07)
        entrega = servicios.preparar_entrega_invitacion_test(
            conf,
            relationship_id=ep1["relationship_id"],
            role_hm="H",
            codigo_invitacion=ep1["invitaciones_emitidas"]["H"],
        )
        assert entrega["enlace_formulario_limpio"] == URL_FORM_TEST_LIMPIA
        assert entrega["codigo_en_url"] is False
        assert entrega["usa_correo_como_identificador"] is False

        # Caso 3: revocar invitación original de M en ep5 y reemitirla (código viejo quedará inválido)
        cod_ep5_m_viejo = ep5["invitaciones_emitidas"]["M"]
        servicios.revocar_invitacion(s, codigo=cod_ep5_m_viejo, confirmada=True)
        with monkeypatch.context() as mp:
            mp.setattr(store, "_utc", lambda fecha: int(t_emision.timestamp()) + 60)
            cod_ep5_m_nuevo = servicios.reemitir_invitacion(
                s, ep5["relationship_id"], pid_m4, confirmada=True
            )["codigo_invitacion"]

        # --- SYNC 1: H de ep1 (M tarda), ep2 completo, ep5 completo, negativa, sin evidencia, códigos malos ---
        r_ep1_h = _respuesta_completa(spec, qids, response_id="R-EP1-H", codigo=ep1["invitaciones_emitidas"]["H"], fecha=t_resp, variante=0)
        r_ep2_h = _respuesta_completa(spec, qids, response_id="R-EP2-H", codigo=ep2["invitaciones_emitidas"]["H"], fecha=t_resp, variante=1)
        r_ep2_m = _respuesta_completa(spec, qids, response_id="R-EP2-M", codigo=ep2["invitaciones_emitidas"]["M"], fecha=t_resp, variante=1)
        r_ep5_h = _respuesta_completa(spec, qids, response_id="R-EP5-H", codigo=ep5["invitaciones_emitidas"]["H"], fecha=t_resp, variante=2)
        r_ep5_m_ok = _respuesta_completa(spec, qids, response_id="R-EP5-M-OK", codigo=cod_ep5_m_nuevo, fecha=t_resp, variante=2)
        # Caso 3: código revocado + código inexistente + reenvío con invitación ya usada
        r_revocado = _respuesta_completa(spec, qids, response_id="R-REVOCADO", codigo=cod_ep5_m_viejo, fecha=t_resp)
        r_erroneo = _respuesta_completa(spec, qids, response_id="R-ERRONEO", codigo="ZZZZ-ZZZZ-ZZZZ", fecha=t_resp)
        # Caso 5: negativa + sin evidencia
        r_negativa = _respuesta_completa(spec, qids, response_id="R-NEG", codigo="", fecha=t_resp, negativa=True)
        r_sin_ev = _respuesta_completa(spec, qids, response_id="R-SINEV", codigo=ep3["invitaciones_emitidas"]["H"], fecha=t_resp, sin_evidencia=True)

        # Paginado en 2 páginas para comprobar descarga paginada completa
        paginas_actuales = [
            {"formId": FORM_ID_TEST_REAL, "responses": [r_ep1_h, r_ep2_h, r_ep2_m, r_ep5_h, r_ep5_m_ok], "nextPageToken": "p2"},
            {"formId": FORM_ID_TEST_REAL, "responses": [r_revocado, r_erroneo, r_negativa, r_sin_ev]},
        ]
        sync1 = servicios.sincronizar_google_forms_test(s, conf, conservar_lote_temporal=True, http_fn=http)
        assert sync1["sincronizacion_ok"] is True
        assert sync1["num_paginas_descargadas"] == 2
        assert sync1["resumen"]["altas"] == 5
        assert sync1["resumen"]["negativas"] == 1
        assert sync1["resumen"]["sin_evidencia"] == 1
        assert sync1["codigos_invalidos_nuevos"] == 2  # revocado + erróneo
        assert sync1["lote_guardado"] is not None
        assert Path(sync1["lote_guardado"]).is_file()
        assert consultas.detalle_episodio(s, ep1["relationship_id"])["estado"] == "FALTA_INFORME"
        assert consultas.detalle_episodio(s, ep2["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"

        # --- SYNC 2: llega M de ep1 (Caso 2), llega reenvío de ep5_M (Caso 3), y se edita ep5_H (Caso 6) ---
        r_ep1_m = _respuesta_completa(spec, qids, response_id="R-EP1-M", codigo=ep1["invitaciones_emitidas"]["M"], fecha=t_resp + timedelta(hours=2), variante=0)
        r_reenvio = _respuesta_completa(spec, qids, response_id="R-EP5-M-REENVIO", codigo=cod_ep5_m_nuevo, fecha=t_resp + timedelta(hours=3), variante=2)
        r_ep5_h_editada = _respuesta_completa(spec, qids, response_id="R-EP5-H", codigo=ep5["invitaciones_emitidas"]["H"], fecha=t_resp, variante=2, editada=True)

        paginas_actuales = [
            {
                "formId": FORM_ID_TEST_REAL,
                "responses": [
                    r_ep1_h, r_ep1_m, r_reenvio,
                    r_ep2_h, r_ep2_m,
                    r_ep5_h_editada, r_ep5_m_ok,
                    r_revocado, r_erroneo, r_negativa, r_sin_ev,
                ],
            }
        ]
        sync2 = servicios.sincronizar_google_forms_test(s, conf, conservar_lote_temporal=True, http_fn=http)
        assert sync2["resumen"]["altas"] == 1  # r_ep1_m
        assert sync2["resumen"]["reenvios"] == 1  # r_reenvio
        assert sync2["resumen"]["ediciones"] == 1  # r_ep5_h_editada -> cuarentena
        assert sync2["resumen"]["pares_concordantes"] == 1  # ep1 ahora completo y concordante!
        assert consultas.detalle_episodio(s, ep1["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"
        ep5_det = consultas.detalle_episodio(s, ep5["relationship_id"])
        assert ep5_det["en_cuarentena"] is True and ep5_det["estado"] == "REVISION"

        # Verificar que ep3 y ep4 están en REVISION_Q14 y ni EDICION ni Q14 pueden cerrarse sin regla aprobada
        assert consultas.detalle_episodio(s, ep3["relationship_id"])["estado"] == "REVISION_Q14"
        assert consultas.detalle_episodio(s, ep4["relationship_id"])["estado"] == "REVISION_Q14"
        inc_q14_reg = servicios.registrar_incidencia_administrativa(
            s,
            tipo="Q14",
            referencia_evento="par-repetido-ep3-ep4",
            episodio=ep4["relationship_id"],
            codigo_motivo="ESCALADO_PENDIENTE_REGLA",
            nota_sanitizada="Par repetido pendiente de regla metodologica Q14",
            confirmada=True,
        )
        incs = consultas.listar_incidencias(s)
        inc_ed = next(i for i in incs if i["tipo"] == "EDICION")
        inc_q14 = next(i for i in incs if i["incident_id"] == inc_q14_reg["incident_id"])
        with pytest.raises(store.ErrorCustodia):
            servicios.actualizar_incidencia_administrativa(
                s, inc_ed["incident_id"], "RESUELTA", codigo_motivo="VERIFICACION_ADMINISTRATIVA", confirmada=True
            )
        with pytest.raises(store.ErrorCustodia):
            servicios.actualizar_incidencia_administrativa(
                s, inc_q14["incident_id"], "RESUELTA", codigo_motivo="VERIFICACION_ADMINISTRATIVA", confirmada=True
            )

        # Exportar E3 desde el lote temporal descargado de Google -> ep1 y ep2 elegibles, ep5 cuarentena excluido
        exp1 = servicios.procesar_y_exportar_test(s, conf, sync2["lote_guardado"], nombre_salida="exp_google_1")
        assert exp1["vigente"] is True
        assert exp1["resultado"]["elegibles"] == 2  # ep1 y ep2

        # --- Caso 8a: fallo de red NO demuestra borrado ---
        fallo_red = gfc.ErrorRedGoogle("Timeout simulado durante paginación")
        with pytest.raises(store.ErrorCustodia):
            servicios.sincronizar_google_forms_test(s, conf, http_fn=http)
        fallo_red = None
        est_sync = servicios.estado_sincronizacion_google_test(s, conf)
        assert est_sync["ultima_sincronizacion"]["estado"] == "ERROR_RED"
        assert est_sync["ultima_sincronizacion"]["ausentes_inesperadas"] == 0
        assert not any(
            i["tipo"] == "VINCULACION" and i["relationship_id"] == ep1["relationship_id"]
            for i in consultas.listar_incidencias(s)
        )

        # --- Caso 7: retirada de ep2 + plan de propagación Google + desaparición coherente ---
        ret = servicios.registrar_retirada(
            s, pid_m2, episodio=ep2["relationship_id"], confirmada=True, config=conf
        )
        assert exp1["directorio_salida"] in ret["exportaciones_no_vigentes_detectadas"]
        assert flujo_test.vigente_test(s, Path(exp1["directorio_salida"])) is False

        plan = servicios.plan_propagacion_retirada_google_test(s, conf, ret["withdrawal_id"])
        assert "solo lectura" in plan["limitacion_api_rest"].casefold()
        assert any("deleteResponse" in p["accion"] for p in plan["procedimiento_ensayo_p2"])
        assert any("hoja vinculada" in p["accion"].casefold() for p in plan["procedimiento_ensayo_p2"])

        # Simular borrado de r_ep2_m en Google (retirado -> esperado) Y desaparición inesperada de r_ep1_m (sin retirada!)
        paginas_actuales = [
            {
                "formId": FORM_ID_TEST_REAL,
                "responses": [
                    r_ep1_h, r_reenvio,
                    r_ep2_h,
                    r_ep5_h_editada, r_ep5_m_ok,
                    r_revocado, r_erroneo, r_negativa, r_sin_ev,
                ],
            }
        ]
        sync3 = servicios.sincronizar_google_forms_test(s, conf, conservar_lote_temporal=True, http_fn=http)
        rec = sync3["reconciliacion_ausencias"]
        assert rec["verificada_descarga_completa"] is True
        assert rec["ausentes_retiradas_count"] == 1  # r_ep2_m (retirado -> coherente)
        assert rec["ausentes_inesperadas_count"] == 1  # r_ep1_m (desaparición inesperada -> incidencia VINCULACION)
        assert rec["episodios_ausentes_inesperados"][0]["relationship_id"] == ep1["relationship_id"]
        assert len(rec["incidencias_creadas"]) == 1

        # Re-exportar tras retirada y ausencia inesperada -> ambos excluidos (ep2 RETIRADA, ep1 AUSENTE_EN_BARRIDO)
        exp2 = servicios.procesar_y_exportar_test(s, conf, sync3["lote_guardado"], nombre_salida="exp_google_2")
        assert exp2["vigente"] is True
        assert exp2["resultado"]["elegibles"] == 0

        # Panel agregado P2.06 sin contenido íntimo ni códigos completos
        agg = servicios.resultados_agregados_google_test(s, conf)
        assert agg["respuestas_aceptadas"] == 6
        assert agg["respuestas_en_cuarentena_ediciones"] == 1
        assert agg["episodios_con_ambos_informes"] == 3  # ep1, ep2, ep5 tuvieron 2 envíos
        assert agg["ausentes_inesperadas_ultima_sync"] == 1
        assert agg["ausentes_retiradas_ultima_sync"] == 1
        txt_agg = json.dumps(agg, ensure_ascii=False)
        assert ep1["invitaciones_emitidas"]["H"] not in txt_agg
        assert cod_h1 not in txt_agg


def test_p2_06_menu_google_forms_test_y_cli(tmp_path: Path, capsys):
    conf, ruta_cfg, _, _ = _iniciar_sesion_con_google(tmp_path)

    # 1) Menú interactivo: opción 13 (c estado, e reconciliar sin sync, f resultados, h purgar), opción 6 panel, 0 salir
    salidas: list[str] = []
    entradas = iter([
        "13", "c",
        "13", "e", "n",
        "13", "f",
        "13", "h", "s",
        "6", "n",
        "0",
    ])
    menu = gestor.MenuCustodia(
        input_fn=lambda _: next(entradas),
        output_fn=salidas.append,
        config_inicial=conf,
        ruta_config_inicial=ruta_cfg,
    )
    assert menu.ejecutar() == 0
    completo = "\n".join(salidas)
    assert "13. Google Forms · TEST" in completo
    assert "a. Comprobar conexión y estado de autorización" in completo
    assert "b. Verificar el formulario y su manifiesto" in completo
    assert "c. Consultar el estado de sincronización" in completo
    assert "d. Recibir nuevas respuestas" in completo
    assert "e. Revisar incidencias y reconciliar respuestas" in completo
    assert "f. Consultar los resultados agregados de la importación" in completo
    assert "Resultados agregados de importación" in completo
    assert "ya29." not in completo and "GOCSPX-" not in completo

    # 2) Subcomandos CLI equivalentes (estado, resultados, reconciliar, purgar-lotes)
    for accion in ("estado", "resultados", "reconciliar", "purgar-lotes"):
        rc = gestor.main(["google", accion, "--config", str(ruta_cfg), "--json"])
        assert rc == 0
        payload = json.loads(capsys.readouterr().out)
        assert isinstance(payload, dict)


def test_p2_08_exportar_desde_google_un_solo_paso(tmp_path: Path, monkeypatch):
    """Verifica el flujo completo Google -> E1+E2 -> E3 sin intervención manual (7 componentes)."""
    conf, _, form, man = _iniciar_sesion_con_google(tmp_path)
    spec = forms_hm.load_forms_spec()
    qids = man["question_ids"]
    t_emision = (datetime.now(timezone.utc) - timedelta(days=3)).replace(hour=10, minute=0, second=0, microsecond=0)
    t_resp = t_emision + timedelta(hours=2)

    resps: list[dict] = []
    with servicios.abrir_custodia(conf) as s:
        with monkeypatch.context() as mp:
            mp.setattr(store, "_utc", lambda fecha: int(t_emision.timestamp()))
            for i in range(6):
                ph = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
                pm = servicios.reconocer_participante(s, servicios.alta_participante(s)["codigo_personal"])["person_id"]
                ep = servicios.registrar_episodio(s, ph, pm)
                for rol in ("H", "M"):
                    resps.append(
                        _respuesta_completa(
                            spec,
                            qids,
                            response_id=f"R-E3-{i}-{rol}",
                            codigo=ep["invitaciones_emitidas"][rol],
                            fecha=t_resp,
                            variante=i,
                        )
                    )
        http = _http_mock(form, lambda: [{"formId": FORM_ID_TEST_REAL, "responses": resps}])
        out = servicios.exportar_desde_google_forms_test(
            s, conf, nombre_salida="exp_un_paso", http_fn=http
        )
        assert out["sin_intervencion_manual_en_datos"] is True
        assert out["vigente"] is True
        assert out["estado_publicacion"] == "PREPARADA_TEST"
        assert out["elegibles"] == 6
        assert out["componentes"] == 6
        assert out["reserva"] >= 1
        assert (Path(out["directorio_salida"]) / "desarrollo" / "pliegue_4" / "X_validacion.csv").is_file()


def test_p2_1_restaurar_y_recuperar_conservan_campos_google_y_protegen_oauth(tmp_path: Path):
    """Regresión P2.1: restaurar y recuperar preservan todos los campos Google y bloquean invadir OAuth."""
    conf, ruta_cfg, _, _ = _iniciar_sesion_con_google(tmp_path)
    conf, _ = servicios.configurar_google_forms_test(
        conf,
        google_retencion_lote_horas=12,
        ruta_config_json=ruta_cfg,
    )
    orig_dict = conf.to_dict()

    with servicios.abrir_custodia(conf) as s:
        p = servicios.alta_participante(s)
        copia_info = servicios.crear_copia_base(s, conf, nombre="copia_p2_1.sqlite")
    copia_path = Path(copia_info["archivo_copia"])

    # 1) Bloquear restauración cuya nueva base invada el directorio o archivos OAuth (sin alterar generación)
    assert conf.google_ruta_credenciales is not None
    assert conf.google_ruta_token is not None
    oauth_dir = conf.google_ruta_credenciales.parent
    for destino_invalido in (
        oauth_dir / "base_en_oauth.sqlite",
        oauth_dir / "sub_oauth" / "base_anidada.sqlite",
        conf.google_ruta_credenciales,
        conf.google_ruta_token,
    ):
        with pytest.raises(store.ErrorCustodia):
            servicios.restaurar_copia_base(
                conf,
                copia_path,
                destino_invalido,
                confirmada=True,
                ruta_config_actualizar=ruta_cfg,
            )
    assert not (oauth_dir / "base_en_oauth.sqlite").exists()
    assert not (oauth_dir / "sub_oauth" / "base_anidada.sqlite").exists()

    # Bloquear actualizar config JSON dentro del directorio OAuth o sobre archivos OAuth
    dest_ok_1 = tmp_path / "base_restaurada_1" / "custodia_rest_1.sqlite"
    for cfg_bad in (
        oauth_dir / "config_en_oauth.json",
        conf.google_ruta_credenciales,
        conf.google_ruta_token,
    ):
        with pytest.raises(store.ErrorCustodia):
            servicios.restaurar_copia_base(
                conf,
                copia_path,
                dest_ok_1,
                confirmada=True,
                ruta_config_actualizar=cfg_bad,
            )
    assert not dest_ok_1.exists()

    # 2) Restauración válida: conserva íntegramente todos los campos Google y solo cambia `base`
    res_rest = servicios.restaurar_copia_base(
        conf,
        copia_path,
        dest_ok_1,
        confirmada=True,
        ruta_config_actualizar=ruta_cfg,
    )
    assert res_rest["estado_restauracion"] == "RESTAURADA_COMPLETA"
    recargada = cfg_mod.cargar_configuracion(ruta_cfg)
    assert recargada.base == dest_ok_1.resolve()
    for campo, valor in orig_dict.items():
        if campo == "base":
            continue
        assert recargada.to_dict()[campo] == valor, f"Campo perdido tras restaurar: {campo}"

    # Verificar reapertura real de la custodia restaurada y continuidad de datos
    with servicios.abrir_custodia(recargada) as s_reabierta:
        est = consultas.estado_sesion(s_reabierta)
        assert est["integridad_ok"] is True
        assert servicios.reconocer_participante(s_reabierta, p["codigo_personal"])["person_id"] == p["person_id"]
        copia_info_2 = servicios.crear_copia_base(s_reabierta, recargada, nombre="copia_p2_1_b.sqlite")

    # 3) Recuperación del JSON de configuración tras restauración sin actualizar config
    dest_ok_2 = tmp_path / "base_restaurada_2" / "custodia_rest_2.sqlite"
    servicios.restaurar_copia_base(
        recargada,
        Path(copia_info_2["archivo_copia"]),
        dest_ok_2,
        confirmada=True,
        ruta_config_actualizar=None,
    )
    ruta_cfg_rec = tmp_path / "config_recuperada_p2_1.json"
    res_rec = servicios.recuperar_configuracion_restaurada(
        recargada,
        dest_ok_2,
        ruta_cfg_rec,
        confirmada=True,
        sobrescribir=False,
    )
    assert res_rec["recuperada"] is True and res_rec["integridad_verificada"] is True
    rec2 = cfg_mod.cargar_configuracion(ruta_cfg_rec)
    assert rec2.base == dest_ok_2.resolve()
    for campo, valor in orig_dict.items():
        if campo == "base":
            continue
        assert rec2.to_dict()[campo] == valor, f"Campo perdido tras recuperar config: {campo}"
    with servicios.abrir_custodia(rec2) as s_reabierta_2:
        assert consultas.estado_sesion(s_reabierta_2)["integridad_ok"] is True
        assert servicios.reconocer_participante(s_reabierta_2, p["codigo_personal"])["person_id"] == p["person_id"]


def test_p2_1_guardar_lote_restringido_a_dir_lotes_nuevo_pre_descarga_y_reapertura(tmp_path: Path):
    """Regresión P2.1: guardar_lote exige .json nuevo en dir_lotes validado antes de descargar."""
    conf, ruta_cfg, form, _ = _iniciar_sesion_con_google(tmp_path)
    llamadas_http = {"count": 0}
    base_http = _http_mock(form, lambda: [{"formId": FORM_ID_TEST_REAL, "responses": []}])

    def http_contado(method, url, headers, body, timeout):
        llamadas_http["count"] += 1
        return base_http(method, url, headers, body, timeout)

    existente_en_lotes = conf.dir_lotes / "existente_protegido.json"
    existente_en_lotes.write_text('{"intacto": true}', encoding="utf-8")
    fuera_de_lotes = tmp_path / "fuera_lotes" / "nuevo.json"
    en_copias = conf.dir_copias / "lote_en_copias.json"
    en_exportaciones = conf.dir_exportaciones / "lote_en_exp.json"
    ext_invalida = conf.dir_lotes / "lote_no_json.txt"

    assert conf.archivo_clave is not None
    assert conf.google_ruta_credenciales is not None
    assert conf.google_ruta_token is not None
    assert conf.google_ruta_manifiesto is not None

    destinos_prohibidos = [
        existente_en_lotes,              # sobrescritura prohibida
        fuera_de_lotes,                  # fuera de dir_lotes
        ext_invalida,                    # extensión no .json
        conf.base,                       # base principal
        conf.diario,                     # diario
        conf.informes,                   # informes
        conf.archivo_clave,              # clave HMAC
        conf.google_ruta_credenciales,   # credenciales OAuth
        conf.google_ruta_token,          # token OAuth
        conf.google_ruta_manifiesto,     # manifiesto congelado
        en_copias,                       # dentro de dir_copias
        en_exportaciones,                # dentro de dir_exportaciones
    ]

    with servicios.abrir_custodia(conf) as s:
        # 1) Todos los destinos prohibidos deben rechazarse ANTES de hacer ninguna petición HTTP
        for dest in destinos_prohibidos:
            with pytest.raises(store.ErrorCustodia):
                servicios.sincronizar_google_forms_test(
                    s,
                    conf,
                    guardar_lote=dest,
                    http_fn=http_contado,
                )
        assert llamadas_http["count"] == 0, "No debía descargarse nada con guardar_lote inválido"
        assert existente_en_lotes.read_text(encoding="utf-8") == '{"intacto": true}'
        assert not fuera_de_lotes.exists() and not en_copias.exists() and not en_exportaciones.exists()

        # 2) exportar_desde_google_forms_test también valida destino de exportación ANTES de descargar
        exp_existente = conf.dir_exportaciones / "exp_ya_existe"
        exp_existente.mkdir(parents=True)
        for dest_exp_bad in (
            exp_existente,
            conf.google_ruta_credenciales.parent / "exp_en_oauth",
            conf.dir_copias / "exp_en_copias",
            conf.dir_lotes / "exp_en_lotes",
        ):
            with pytest.raises(store.ErrorCustodia):
                servicios.exportar_desde_google_forms_test(
                    s,
                    conf,
                    destino=dest_exp_bad,
                    http_fn=http_contado,
                )
        assert llamadas_http["count"] == 0, "No debía descargarse nada con destino de exportación inválido"

        # 3) Destino .json NUEVO dentro de dir_lotes -> descarga y escritura OK
        destino_valido = conf.dir_lotes / "lote_valido_nuevo.json"
        res_ok = servicios.sincronizar_google_forms_test(
            s,
            conf,
            guardar_lote=destino_valido,
            http_fn=http_contado,
        )
        assert res_ok["sincronizacion_ok"] is True
        assert destino_valido.is_file()
        n_calls_tras_ok = llamadas_http["count"]
        assert n_calls_tras_ok >= 2

        # Reintentar con el mismo destino -> rechazado ANTES de descargar (sin sobrescribir)
        with pytest.raises(store.ErrorCustodia):
            servicios.sincronizar_google_forms_test(
                s,
                conf,
                guardar_lote=destino_valido,
                http_fn=http_contado,
            )
        assert llamadas_http["count"] == n_calls_tras_ok

        # Purga forzada borra solo lotes temporales con prefijo y conserva archivos no temporales y protegidos
        purga = cfg_mod.purgar_lotes_temporales_google(conf, forzar_todos=True)
        assert purga["eliminados_count"] == 0
        assert destino_valido.is_file() and existente_en_lotes.is_file()
        assert conf.google_ruta_credenciales.is_file() and conf.google_ruta_token.is_file()

    # 4) Reapertura limpia de la custodia tras todas las validaciones y sincronización
    recargada = cfg_mod.cargar_configuracion(ruta_cfg)
    with servicios.abrir_custodia(recargada) as s_reabierta:
        est = consultas.estado_sesion(s_reabierta)
        assert est["integridad_ok"] is True
        assert servicios.estado_sincronizacion_google_test(s_reabierta, recargada)["exitosas"] == 1


