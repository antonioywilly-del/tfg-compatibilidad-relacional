"""Pruebas automatizadas y ensayo completo reproducible de P3-C: retiradas, conservación y ciclo de vida.

Cubre todos los casos obligatorios de P3-C:
- Retirada por episodio concreto y retirada global de participante en varias relaciones.
- Verificación de identidad por código personal y por código de invitación sin solicitar PII.
- Invitación revocada, retirada duplicada (idempotencia), respuesta tardía y reimportación/nueva sincronización.
- Propagación trazable en los 6 destinos y 4 estados (PENDIENTE/BLOQUEADO/EJECUTADO/VERIFICADO),
  rechazo de confirmación sin evidencia o con PII, y solicitud abierta mientras falte cualquier destino.
- Google Forms: correspondencia cifrada restringida en custodia E1 (sin exponer responseId en análisis),
  fallo de red, descarga incompleta, respuesta ausente, copias remotas y verificación posterior.
- Exportación antigua detectada por linaje (elegibilidad.csv + vigente_test), regeneración limpia
  excluyendo retirados, trazabilidad de reemplazos y evaluación de futuros artefactos de modelos.
- Política parametrizable de conservación sin plazos inventados, inventario y limpieza local confirmada.
- Supervivencia tras restauración de copia completa P3-B previa + ensayo E2E (CLI y Menú opción 8).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

from tfg.custodia import (
    DESTINOS_P3C,
    ENTORNO_PREPRODUCCION,
    ESTADOS_PROPAGACION_P3C,
    ConfigCustodia,
    ErrorCustodia,
    ciclo_vida,
    config as cfg_mod,
    consultas,
    demo_test,
    gestor,
    servicios,
)
from tfg.data import google_forms_client as gfc

FORM_ID_P3C = "PREPROD-FORM-A-P3C-01"
URL_FORM_P3C = "https://docs.google.com/forms/d/e/1FAIpQLSfPREPROD_P3C_SIM/viewform"


def _crear_escenario_p3c(tmp_path: Path, *, nombre: str = "inst_p3c") -> dict:
    """Crea una instancia PREPRODUCCION con:
    - h1 en DOS episodios: ep1 (h1, m1) y ep_puente (h1, m2)
    - ep2 (h2, m2) — episodio independiente que debe seguir intacto al retirar h1
    - ep_abierto (h3, m3) — episodio con invitaciones aún abiertas sin responder
    - Respuestas E2 recibidas para ep1, ep_puente y ep2 + lote temporal simulado.
    """
    raiz = tmp_path / nombre
    oauth_dir = tmp_path / f"{nombre}_oauth"
    oauth_dir.mkdir(parents=True, exist_ok=True)
    creds = oauth_dir / "client_secret_p3c.json"
    tok = oauth_dir / "token_p3c.json"
    creds.write_text(
        json.dumps({
            "installed": {
                "client_id": "777-p3c.apps.googleusercontent.com",
                "client_secret": "GOCSPX-ficticio-p3c",
                "project_id": "tfg-p3c-preprod",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": ["http://localhost"],
            }
        }),
        encoding="utf-8",
    )
    tok.write_text(
        json.dumps({
            "token_schema_version": "1.0",
            "entorno": ENTORNO_PREPRODUCCION,
            "access_token": "ya29.token-p3c",
            "refresh_token": "1//refresh-p3c",
            "token_type": "Bearer",
            "scopes": list(gfc.SCOPES_FORMS_SOLO_LECTURA),
            "issued_at_utc": "2026-12-29T00:00:00Z",
            "expires_at_utc": "2027-01-01T00:00:00Z",
        }),
        encoding="utf-8",
    )

    aviso = "PREPROD-P3C-V1"
    form_obj, manifest_obj, spec = demo_test._construir_formulario_y_manifiesto(
        form_id=FORM_ID_P3C,
        notice_version=aviso,
    )
    manifest_obj["entorno"] = ENTORNO_PREPRODUCCION
    man_dir = tmp_path / f"{nombre}_manifiesto"
    man_dir.mkdir(parents=True, exist_ok=True)
    ruta_man = man_dir / "manifiesto_p3c.json"
    ruta_man.write_text(json.dumps(manifest_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    cfg = cfg_mod.construir_config_desde_raiz(
        raiz,
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id=f"preprod-{nombre}",
        usar_archivo_clave=True,
        zona_horaria="Europe/Madrid",
        version_aviso_defecto=aviso,
        google_form_id=FORM_ID_P3C,
        google_form_url=URL_FORM_P3C,
        google_ruta_credenciales=creds,
        google_ruta_token=tok,
        google_ruta_manifiesto=ruta_man,
        google_retencion_lote_horas=0,
        google_project_id="tfg-p3c-preprod",
        google_cuenta_autorizada_esperada="cuenta-institucional-p3c-ucm",
    )
    ruta_cfg = raiz / "config_p3c.json"
    servicios.inicializar_custodia(cfg, generar_clave=True, ruta_config_json=ruta_cfg)

    with servicios.abrir_custodia(cfg) as ses:
        h1 = servicios.alta_participante(ses)
        m1 = servicios.alta_participante(ses)
        h2 = servicios.alta_participante(ses)
        m2 = servicios.alta_participante(ses)
        h3 = servicios.alta_participante(ses)
        m3 = servicios.alta_participante(ses)

        ep1 = servicios.registrar_episodio(ses, h1["person_id"], m1["person_id"])
        ep_puente = servicios.registrar_episodio(ses, h1["person_id"], m2["person_id"])
        ep2 = servicios.registrar_episodio(ses, h2["person_id"], m2["person_id"])
        ep_abierto = servicios.registrar_episodio(ses, h3["person_id"], m3["person_id"])

        t_now = datetime.now(timezone.utc).replace(microsecond=0)
        qids = manifest_obj["question_ids"]
        respuestas = [
            demo_test._respuesta_completa(
                spec, qids, response_id="RESP-P3C-EP1-H",
                codigo_invitacion=ep1["invitaciones_emitidas"]["H"], timestamp_creacion=t_now, variante=0,
            ),
            demo_test._respuesta_completa(
                spec, qids, response_id="RESP-P3C-EP1-M",
                codigo_invitacion=ep1["invitaciones_emitidas"]["M"], timestamp_creacion=t_now, variante=1,
            ),
            demo_test._respuesta_completa(
                spec, qids, response_id="RESP-P3C-PUENTE-H",
                codigo_invitacion=ep_puente["invitaciones_emitidas"]["H"], timestamp_creacion=t_now, variante=2,
            ),
            demo_test._respuesta_completa(
                spec, qids, response_id="RESP-P3C-PUENTE-M",
                codigo_invitacion=ep_puente["invitaciones_emitidas"]["M"], timestamp_creacion=t_now, variante=3,
            ),
            demo_test._respuesta_completa(
                spec, qids, response_id="RESP-P3C-EP2-H",
                codigo_invitacion=ep2["invitaciones_emitidas"]["H"], timestamp_creacion=t_now, variante=4,
            ),
            demo_test._respuesta_completa(
                spec, qids, response_id="RESP-P3C-EP2-M",
                codigo_invitacion=ep2["invitaciones_emitidas"]["M"], timestamp_creacion=t_now, variante=5,
            ),
        ]
        lote_path = cfg.dir_lotes / "lote_p3c_base.json"
        cfg_mod.escribir_archivo_privado(
            lote_path,
            json.dumps({"manifiesto": manifest_obj, "formulario": form_obj, "paginas": [{"responses": respuestas}]}, ensure_ascii=False),
            sobrescribir=True,
        )
        res_rec = servicios.recibir_lote_test(ses, cfg, lote_path)
        assert res_rec["resumen"]["altas"] == 6

    return {
        "raiz": raiz,
        "config": cfg,
        "ruta_config": ruta_cfg,
        "form_obj": form_obj,
        "manifest_obj": manifest_obj,
        "spec": spec,
        "lote_path": lote_path,
        "respuestas": respuestas,
        "h1": h1,
        "m1": m1,
        "h2": h2,
        "m2": m2,
        "h3": h3,
        "m3": m3,
        "ep1": ep1,
        "ep_puente": ep_puente,
        "ep2": ep2,
        "ep_abierto": ep_abierto,
    }


# ---------------------------------------------------------------------------
# 1. Retirada por episodio vs global (múltiples relaciones) y verificación por códigos
# ---------------------------------------------------------------------------


def test_p3c_retirada_episodio_vs_global_varias_relaciones_y_verificacion_por_codigo(tmp_path: Path) -> None:
    """Distingue retirada por episodio y global en participante con 2 relaciones; verifica sin PII."""
    ctx = _crear_escenario_p3c(tmp_path, nombre="ep_vs_global")
    cfg: ConfigCustodia = ctx["config"]

    with servicios.abrir_custodia(cfg) as ses:
        # Verificar identidad por código personal (sin pedir nombre/correo/DNI)
        ver_per = servicios.verificar_identidad_retirada_por_codigo(ses, ctx["h1"]["codigo_personal"])
        assert ver_per["verificado"] is True
        assert ver_per["metodo_verificacion"] == "CODIGO_PERSONAL"
        assert ver_per["person_id"] == ctx["h1"]["person_id"]
        assert ver_per["num_episodios"] == 2

        # Verificar identidad por código de invitación (también funciona sin PII)
        ver_inv = servicios.verificar_identidad_retirada_por_codigo(
            ses, ctx["ep1"]["invitaciones_emitidas"]["H"]
        )
        assert ver_inv["verificado"] is True
        assert ver_inv["metodo_verificacion"] == "CODIGO_INVITACION"
        assert ver_inv["person_id"] == ctx["h1"]["person_id"]
        assert ver_inv["relationship_id_sugerido"] == ctx["ep1"]["relationship_id"]

        # Previsualización de retirada de un episodio concreto (ep1) sin exponer información íntima de terceros
        prev_ep = servicios.previsualizar_retirada_p3c(
            ses, ctx["h1"]["person_id"], episodio=ctx["ep1"]["relationship_id"], config=cfg
        )
        assert prev_ep["alcance"] == "EPISODIO"
        assert prev_ep["episodios_afectados_count"] == 1
        assert prev_ep["sin_exposicion_intima_terceros"] is True

        # Registrar retirada SOLO de ep1 -> ep_puente debe seguir intacto
        reg_ep = servicios.registrar_solicitud_retirada_p3c(
            ses,
            ctx["h1"]["person_id"],
            episodio=ctx["ep1"]["relationship_id"],
            config=cfg,
            responsable="CUSTODIO_ENSAYO",
            confirmada=True,
        )
        assert reg_ep["ya_existia"] is False
        assert reg_ep["estado_solicitud"] == "ABIERTA"
        assert servicios.consultar_episodio(ses, ctx["ep1"]["relationship_id"])["estado"] == "RETIRADA"
        assert servicios.consultar_episodio(ses, ctx["ep_puente"]["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"
        assert servicios.consultar_episodio(ses, ctx["ep2"]["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"

        # Retirada GLOBAL de h1 -> bloquea tanto ep1 como ep_puente, dejando ep2 intacto
        reg_glob = servicios.registrar_solicitud_retirada_p3c(
            ses,
            ctx["h1"]["person_id"],
            episodio=None,
            config=cfg,
            responsable="CUSTODIO_ENSAYO",
            confirmada=True,
        )
        assert reg_glob["alcance"] == "GLOBAL"
        assert set(reg_glob["episodios_bloqueados"]) == {
            ctx["ep1"]["relationship_id"],
            ctx["ep_puente"]["relationship_id"],
        }
        assert servicios.consultar_episodio(ses, ctx["ep_puente"]["relationship_id"])["estado"] == "RETIRADA"
        assert servicios.consultar_episodio(ses, ctx["ep2"]["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"


# ---------------------------------------------------------------------------
# 2. Invitación revocada, retirada duplicada, respuesta tardía y reimportación
# ---------------------------------------------------------------------------


def test_p3c_invitacion_revocada_retirada_duplicada_respuesta_tardia_y_reimportacion(tmp_path: Path) -> None:
    """Retirada invalida invitaciones abiertas, es idempotente y rechaza respuestas tardías y reimportaciones."""
    ctx = _crear_escenario_p3c(tmp_path, nombre="tardia_dup")
    cfg: ConfigCustodia = ctx["config"]

    with servicios.abrir_custodia(cfg) as ses:
        # Retirar h3 (episodio ep_abierto con invitaciones abiertas sin responder todavía)
        res1 = servicios.registrar_solicitud_retirada_p3c(
            ses,
            ctx["h3"]["person_id"],
            episodio=ctx["ep_abierto"]["relationship_id"],
            config=cfg,
            responsable="CUSTODIO_ENSAYO",
            confirmada=True,
        )
        assert res1["invitaciones_revocadas_en_registro"] == 2
        invs_ab = servicios.listar_invitaciones(ses, episodio=ctx["ep_abierto"]["relationship_id"])
        assert all(i["estado_invitacion"] == "REVOCADA" for i in invs_ab)

        # Incluso con invitación ya revocada, el solicitante puede volver a verificar su código
        ver_rev = servicios.verificar_identidad_retirada_por_codigo(
            ses, ctx["ep_abierto"]["invitaciones_emitidas"]["H"]
        )
        assert ver_rev["verificado"] is True
        assert ver_rev["invitacion_ya_revocada"] is True

        # Retirada DUPLICADA -> idempotente, mismo withdrawal_id y no reinicia propagaciones previas
        servicios.registrar_propagacion_p3c(
            ses, res1["withdrawal_id"], "TEMPORALES", "VERIFICADO",
            responsable="CUSTODIO_ENSAYO",
            evidencia="Sin lotes temporales pendientes en dir_lotes",
            verificada_explicitamente=True,
        )
        res_dup = servicios.registrar_solicitud_retirada_p3c(
            ses,
            ctx["h3"]["person_id"],
            episodio=ctx["ep_abierto"]["relationship_id"],
            config=cfg,
            responsable="CUSTODIO_ENSAYO",
            confirmada=True,
        )
        assert res_dup["ya_existia"] is True
        assert res_dup["withdrawal_id"] == res1["withdrawal_id"]
        assert res_dup["destinos"]["TEMPORALES"]["estado"] == "VERIFICADO"

        # Respuesta tardía usando invitación de ep_abierto (ya revocada y bloqueada) + reimportación del lote base
        t_tardia = datetime.now(timezone.utc).replace(microsecond=0)
        resp_tardia = demo_test._respuesta_completa(
            ctx["spec"],
            ctx["manifest_obj"]["question_ids"],
            response_id="RESP-P3C-TARDIA-H3",
            codigo_invitacion=ctx["ep_abierto"]["invitaciones_emitidas"]["H"],
            timestamp_creacion=t_tardia,
            variante=7,
        )
        lote_tardio = cfg.dir_lotes / "lote_tardio.json"
        cfg_mod.escribir_archivo_privado(
            lote_tardio,
            json.dumps({
                "manifiesto": ctx["manifest_obj"],
                "formulario": ctx["form_obj"],
                "paginas": [{"responses": [*ctx["respuestas"], resp_tardia]}],
            }, ensure_ascii=False),
            sobrescribir=True,
        )
        rec_tard = servicios.recibir_lote_test(ses, cfg, lote_tardio)
        assert rec_tard["resumen"]["altas"] == 0
        assert rec_tard["codigos_invalidos_nuevos"] == 1
        assert servicios.consultar_episodio(ses, ctx["ep_abierto"]["relationship_id"])["estado"] == "RETIRADA"


# ---------------------------------------------------------------------------
# 3. Propagación 6 destinos / 4 estados, confirmación sin evidencia y cierre
# ---------------------------------------------------------------------------


def test_p3c_propagacion_sin_evidencia_rechazada_y_cierre_solo_con_seis_destinos_verificados(tmp_path: Path) -> None:
    """Rechaza confirmación sin comprobación/evidencia o con PII; permanece ABIERTA hasta 6/6 VERIFICADO."""
    ctx = _crear_escenario_p3c(tmp_path, nombre="prop_estados")
    cfg: ConfigCustodia = ctx["config"]

    with servicios.abrir_custodia(cfg) as ses:
        reg = servicios.registrar_solicitud_retirada_p3c(
            ses, ctx["h1"]["person_id"], episodio=ctx["ep1"]["relationship_id"],
            config=cfg, responsable="CUSTODIO_TFG", confirmada=True,
        )
        wid = reg["withdrawal_id"]
        assert reg["estado_solicitud"] == "ABIERTA"
        assert reg["destinos"]["CUSTODIA"]["estado"] == "VERIFICADO"
        assert reg["destinos"]["COPIAS"]["estado"] == "BLOQUEADO"
        assert set(reg["destinos_pendientes"]) == {
            "RECEPCION_GOOGLE", "TEMPORALES", "ANALISIS", "EXPORTACIONES", "COPIAS"
        }

        # Confirmación sin verificada_explicitamente=True -> rechazada
        with pytest.raises(ErrorCustodia, match="comprobación expresa"):
            servicios.registrar_propagacion_p3c(
                ses, wid, "TEMPORALES", "VERIFICADO",
                responsable="CUSTODIO_TFG",
                evidencia="Comprobacion realizada sin flag",
                verificada_explicitamente=False,
            )

        # Evidencia vacía o demasiado corta -> rechazada
        with pytest.raises(ErrorCustodia, match="evidencia|Evidencia"):
            servicios.registrar_propagacion_p3c(
                ses, wid, "TEMPORALES", "VERIFICADO",
                responsable="CUSTODIO_TFG",
                evidencia="ok",
                verificada_explicitamente=True,
            )

        # Evidencia con PII (correo) o código personal -> rechazada
        with pytest.raises(ErrorCustodia, match="correos"):
            servicios.registrar_propagacion_p3c(
                ses, wid, "TEMPORALES", "EJECUTADO",
                responsable="CUSTODIO_TFG",
                evidencia="Borrado solicitado por persona@example.com",
            )
        with pytest.raises(ErrorCustodia, match="códigos personales"):
            servicios.registrar_propagacion_p3c(
                ses, wid, "TEMPORALES", "EJECUTADO",
                responsable="CUSTODIO_TFG",
                evidencia=f"Retirada del participante {ctx['h1']['codigo_personal']}",
            )

        # El destino remoto solo se acredita con barrido completo y checklist, nunca por texto.
        with pytest.raises(ErrorCustodia, match="verificación remota completa"):
            servicios.registrar_propagacion_p3c(ses, wid, "RECEPCION_GOOGLE", "VERIFICADO",
                responsable="CUSTODIO_TFG", evidencia="Texto sin comprobacion remota", verificada_explicitamente=True)
        remota = servicios.ejecutar_y_verificar_eliminacion_remota_google(
            ses, cfg, wid, responsable="CUSTODIO_TFG", confirmada=True,
            actuador_remoto_autorizado=lambda _fid, ids: {"ok": True, "eliminadas": len(ids)},
            verificador_lectura_completa=lambda _fid: {"descarga_completa": True, "responses": []},
            copias_remotas_verificadas={k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST})
        assert remota["estado_destino"] == "VERIFICADO"
        for dest, evid in (
            ("TEMPORALES", "Lotes temporales locales purgados y carpeta comprobada"),
            ("ANALISIS", "Verificado que ningun cuaderno ni memoria retiene el episodio"),
            ("EXPORTACIONES", "Exportacion previa invalidada y nueva matriz regenerada"),
        ):
            est = servicios.registrar_propagacion_p3c(
                ses, wid, dest, "VERIFICADO",
                responsable="CUSTODIO_TFG", evidencia=evid, verificada_explicitamente=True,
            )
            assert est["estado_solicitud"] == "ABIERTA"
            assert "COPIAS" in est["destinos_pendientes"]

        # Verificar último destino (COPIAS) -> pasa a COMPLETA y sincroniza con diario E1
        est_final = servicios.registrar_propagacion_p3c(
            ses, wid, "COPIAS", "VERIFICADO",
            responsable="CUSTODIO_TFG",
            evidencia="Diario verificado bloquea reactivacion en copias cifradas hasta expiracion",
            tipo_tratamiento="EXPIRACION_COPIA",
            verificada_explicitamente=True,
        )
        assert est_final["estado_solicitud"] == "COMPLETA"
        assert est_final["completa"] is True
        assert est_final["destinos_pendientes"] == []
        assert set(est_final["propagaciones_e1_confirmadas"]) == {
            "CUSTODIA", "RECEPCION", "ANALISIS", "EXPORTACIONES"
        }


# ---------------------------------------------------------------------------
# 4. Google Forms remoto: correspondencia cifrada, fallo de red, descarga incompleta,
#    respuesta ausente, copias remotas y verificación posterior
# ---------------------------------------------------------------------------


def test_p3c_google_correspondencia_cifrada_fallo_red_descarga_incompleta_y_verificacion(tmp_path: Path) -> None:
    """Localiza responseId desde custodia cifrada (nunca en informes.sqlite), maneja fallos y verifica borrado."""
    ctx = _crear_escenario_p3c(tmp_path, nombre="google_remoto")
    cfg: ConfigCustodia = ctx["config"]

    # Comprobar que responseId NO aparece en claro ni en informes.sqlite ni en base principal
    assert b"RESP-P3C-EP1-H" not in cfg.informes.read_bytes()
    assert b"RESP-P3C-EP1-H" not in cfg.base.read_bytes()

    with servicios.abrir_custodia(cfg) as ses:
        reg = servicios.registrar_solicitud_retirada_p3c(
            ses, ctx["h1"]["person_id"], episodio=ctx["ep1"]["relationship_id"],
            config=cfg, responsable="CUSTODIO_TFG", confirmada=True,
        )
        wid = reg["withdrawal_id"]

        # Localización restringida dentro de custodia descifra los 2 responseId de ep1
        loc = servicios.localizar_respuestas_remotas_retirada(ses, wid, config=cfg)
        assert loc["cliente_ordinario_solo_lectura"] is True
        rids_loc = {r["response_id"] for r in loc["respuestas_localizadas"]}
        assert rids_loc == {"RESP-P3C-EP1-H", "RESP-P3C-EP1-M"}

        # A) Fallo durante actuador remoto -> marca RECEPCION_GOOGLE BLOQUEADO y no asume borrado
        def _actuador_fallo(_fid: str, _ids: list[str]) -> dict:
            raise gfc.ErrorGoogleForms("Error 503 simulado")

        with pytest.raises(ErrorCustodia, match="Fallo durante la actuación remota"):
            servicios.ejecutar_y_verificar_eliminacion_remota_google(
                ses, cfg, wid, responsable="CUSTODIO_TFG", confirmada=True,
                actuador_remoto_autorizado=_actuador_fallo,
            )
        est_err_act = servicios.consultar_estado_retirada_p3c(ses, wid, config=cfg)
        assert est_err_act["destinos"]["RECEPCION_GOOGLE"]["estado"] == "BLOQUEADO"
        assert est_err_act["estado_solicitud"] == "ABIERTA"

        # B) Fallo de red en verificación posterior -> marca BLOQUEADO (nunca interpreta error como borrado)
        def _actuador_ok(_fid: str, ids: list[str]) -> dict:
            return {"ok": True, "mecanismo": "APPS_SCRIPT_CONTROLADO", "eliminadas": len(ids)}

        def _verif_red_caida(_fid: str) -> dict:
            raise OSError("Timeout de red simulado")

        with pytest.raises(ErrorCustodia, match="Error de red"):
            servicios.ejecutar_y_verificar_eliminacion_remota_google(
                ses, cfg, wid, responsable="CUSTODIO_TFG", confirmada=True,
                actuador_remoto_autorizado=_actuador_ok,
                verificador_lectura_completa=_verif_red_caida,
            )
        assert servicios.consultar_estado_retirada_p3c(ses, wid, config=cfg)["destinos"]["RECEPCION_GOOGLE"]["estado"] == "BLOQUEADO"

        # C) Descarga incompleta -> nunca acredita borrado
        with pytest.raises(ErrorCustodia, match="Descarga incompleta"):
            servicios.ejecutar_y_verificar_eliminacion_remota_google(
                ses, cfg, wid, responsable="CUSTODIO_TFG", confirmada=True,
                actuador_remoto_autorizado=_actuador_ok,
                verificador_lectura_completa=lambda _fid: {"descarga_completa": False, "responses": []},
            )
        assert servicios.consultar_estado_retirada_p3c(ses, wid, config=cfg)["destinos"]["RECEPCION_GOOGLE"]["estado"] == "BLOQUEADO"

        # D) Respuesta ausente en barrido completo pero sin revisar copias remotas -> queda BLOQUEADO
        res_sin_copias = servicios.ejecutar_y_verificar_eliminacion_remota_google(
            ses, cfg, wid, responsable="CUSTODIO_TFG", confirmada=True,
            actuador_remoto_autorizado=_actuador_ok,
            verificador_lectura_completa=lambda _fid: {
                "descarga_completa": True,
                "responses": [{"responseId": "RESP-P3C-EP2-H"}],
            },
            copias_remotas_verificadas={"GOOGLE_FORMS_RESPUESTAS": True},
        )
        assert res_sin_copias["estado_destino"] == "BLOQUEADO"
        assert len(res_sin_copias["copias_remotas_pendientes"]) == 3

        # E) Verificación completa + todas las copias remotas revisadas -> VERIFICADO
        todas_remotas = {k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST}
        res_ok = servicios.ejecutar_y_verificar_eliminacion_remota_google(
            ses, cfg, wid, responsable="CUSTODIO_TFG", confirmada=True,
            actuador_remoto_autorizado=_actuador_ok,
            verificador_lectura_completa=lambda _fid: {
                "descarga_completa": True,
                "responses": [{"responseId": "RESP-P3C-EP2-H"}],
            },
            copias_remotas_verificadas=todas_remotas,
        )
        assert res_ok["estado_destino"] == "VERIFICADO"
        assert res_ok["ausentes_en_forms_verificadas"] == 2

        # F) Una respuesta ausente aislada en reconciliación de otro episodio NO retirado (ep2)
        #    genera incidencia de REVISION y JAMÁS autoriza borrado ni crea retirada automática
        rec_aus = servicios._reconciliar_respuestas_ausentes(
            ses, FORM_ID_P3C, [{"responses": [{"responseId": "RESP-P3C-EP2-H"}]}]
        )
        assert rec_aus["ausentes_inesperadas_count"] >= 1
        ep2_est = servicios.consultar_episodio(ses, ctx["ep2"]["relationship_id"])["estado"]
        assert ep2_est == "REVISION"
        assert ep2_est != "RETIRADA"
        assert len(servicios.listar_retiradas(ses)) == 1


# ---------------------------------------------------------------------------
# 5. Exportación antigua, linaje, regeneración limpia, artefactos ML y limpieza local
# ---------------------------------------------------------------------------


def test_p3c_exportacion_antigua_linaje_regeneracion_artefactos_ml_y_limpieza_local(tmp_path: Path) -> None:
    """Detecta exportación afectada por linaje, regenera excluyendo retirados, invalida modelo y limpia locales."""
    ctx = _crear_escenario_p3c(tmp_path, nombre="datasets_ml")
    cfg: ConfigCustodia = ctx["config"]

    # Crear lote temporal simulado Google para verificar inventario y limpieza
    lote_tmp = cfg.dir_lotes / f"{cfg_mod.PREFIJO_LOTE_TMP_GOOGLE}ensayo.json"
    lote_tmp.write_text('{"temporal": true}', encoding="utf-8")

    # Exportar v1 ANTES de la retirada (contiene ep1, ep_puente y ep2)
    with servicios.abrir_custodia(cfg) as ses:
        exp_v1 = servicios.procesar_y_exportar_test(ses, cfg, ctx["lote_path"], nombre_salida="exp_v1_antes")
        assert exp_v1["vigente"] is True
        assert exp_v1["resultado"]["elegibles"] == 3
        sello_v1 = (Path(exp_v1["directorio_salida"]) / "control" / "sello").read_bytes().hex()

        # Simular futuro artefacto de entrenamiento vinculado a exp_v1 (sin entrenar modelos)
        dir_modelos = tmp_path / "futuros_modelos"
        art_dir = dir_modelos / "modelo_exp_01"
        art_dir.mkdir(parents=True, exist_ok=True)
        (art_dir / "manifiesto_entrenamiento.json").write_text(
            json.dumps({"exportacion_nombre": "exp_v1_antes", "exportacion_sello_hex": sello_v1}),
            encoding="utf-8",
        )

        # Retirada GLOBAL de h1 (bloquea ep1 y ep_puente; deja solo ep2)
        reg = servicios.registrar_solicitud_retirada_p3c(
            ses, ctx["h1"]["person_id"], episodio=None,
            config=cfg, responsable="CUSTODIO_TFG", confirmada=True,
        )
        wid = reg["withdrawal_id"]

        # Detección por linaje de exp_v1
        det = servicios.detectar_exportaciones_afectadas(ses, cfg, wid)
        assert det["exportaciones_afectadas_count"] == 1
        af = det["exportaciones_afectadas"][0]
        assert af["nombre"] == "exp_v1_antes"
        assert af["vigente"] is False
        assert af["bloqueada_para_uso"] is True
        assert af["contiene_datos_retirados_en_matriz"] is True
        assert af["episodios_afectados_en_matriz_count"] == 2

        # Evaluar futuro artefacto de modelo -> marcado para reentrenamiento
        eval_ml = servicios.evaluar_artefactos_modelos_afectados(ses, cfg, dir_modelos)
        assert eval_ml["entrenamiento_ejecutado"] is False
        assert eval_ml["invalidados_count"] == 1
        assert eval_ml["artefactos"][0]["estado"] == "INVALIDADO_REENTRENAMIENTO_REQUERIDO"

        # Regenerar dataset limpio -> solo 1 episodio elegible (ep2), sin fuga de h1, y reemplazo trazado
        regen = servicios.regenerar_exportacion_sin_retirados(
            ses, cfg, wid, ctx["lote_path"],
            responsable="CUSTODIO_TFG", nombre_salida="exp_v2_limpia", confirmada=True,
        )
        assert regen["vigente"] is True
        assert regen["elegibles"] == 1
        assert regen["exportaciones_reemplazadas"] == ["exp_v1_antes"]

        # Política de conservación: sin plazos legales inventados y producción bloqueada
        pol = servicios.cargar_politica_conservacion()
        assert pol["operaciones_destructivas_produccion_bloqueadas"] is True
        assert pol["categorias"]["custodia_e1"]["plazo_dias"] is None
        assert pol["categorias"]["custodia_e1"]["estado_aprobacion"] == "PENDIENTE_APROBACION_PROTOCOLO"

        # Inventario + previsualización + ejecución de limpieza local (solo temporales y exp_v1 invalidada)
        inv = servicios.inventario_ciclo_vida(ses, cfg, dir_artefactos_modelos=dir_modelos)
        assert len(inv["lotes_temporales_google"]) == 1
        assert len(inv["exportaciones_e3"]) == 2

        prev_limp = servicios.previsualizar_limpieza_local(ses, cfg)
        assert prev_limp["cambios_aplicados"] is False
        assert prev_limp["candidatos_count"] == 2
        assert lote_tmp.is_file() and Path(exp_v1["directorio_salida"]).is_dir()

        res_limp = servicios.ejecutar_limpieza_local(ses, cfg, confirmada=True)
        assert res_limp["eliminados_count"] == 2
        assert res_limp["acredita_borrado_irreversible_en_soporte"] is False
        assert not lote_tmp.exists()
        assert not Path(exp_v1["directorio_salida"]).exists()
        # exp_v2 vigente, base, diario e informes siguen intactos
        assert Path(regen["directorio_nuevo"]).is_dir()
        assert cfg.base.is_file() and cfg.diario.is_file() and cfg.informes.is_file()


# ---------------------------------------------------------------------------
# 6. Supervivencia tras restauración P3-B previa + ensayo completo CLI y Menú 8
# ---------------------------------------------------------------------------


def test_p3c_supervivencia_tras_restauracion_copia_previa_y_ensayo_completo_cli_menu(tmp_path: Path) -> None:
    """Una retirada sobrevive a una restauración P3-B previa, mantiene destinos pendientes visibles y no reaparece."""
    ctx = _crear_escenario_p3c(tmp_path, nombre="ensayo_e2e")
    cfg: ConfigCustodia = ctx["config"]
    ruta_cfg: Path = ctx["ruta_config"]

    clave_copia = tmp_path / "claves_p3c_e2e" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    # Paso 1: Crear copia completa P3-B ANTES de la retirada + exportación previa
    with servicios.abrir_custodia(cfg) as ses:
        servicios.procesar_y_exportar_test(ses, cfg, ctx["lote_path"], nombre_salida="exp_pre_ret")
        paq_previo = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])

    # Paso 2: Registrar retirada P3-C vía CLI (verificación por código stdin -> registrar-p3c)
    r_vc = subprocess.run(
        [sys.executable, "-m", "tfg.custodia.gestor", "retirada", "verificar-codigo", "--config", str(ruta_cfg), "--codigo-stdin", "--json"],
        input=ctx["h1"]["codigo_personal"] + "\n", capture_output=True, text=True, check=False,
    )
    assert r_vc.returncode == 0, r_vc.stderr
    assert json.loads(r_vc.stdout)["person_id"] == ctx["h1"]["person_id"]

    r_reg = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "retirada", "registrar-p3c",
            "--config", str(ruta_cfg), "--persona", ctx["h1"]["person_id"],
            "--episodio", ctx["ep1"]["relationship_id"], "--responsable", "CUSTODIO_CLI",
            "--confirmar", "--json",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_reg.returncode == 0, r_reg.stderr
    wid = json.loads(r_reg.stdout)["withdrawal_id"]

    # Paso 3: Restaurar desde la copia completa P3-B PREVIA a la retirada
    #         (simulando recuperación sobre un punto anterior a la retirada)
    raiz_rest = tmp_path / "custodia_restaurada_p3c"
    res_rest = servicios.restaurar_copia_completa(cfg, paq_previo, clave_copia, raiz_rest, confirmada=True)
    cfg_rest = cfg_mod.cargar_configuracion(res_rest["config_actualizada"])
    ruta_cfg_rest = Path(res_rest["config_actualizada"])

    # Paso 4: Comprobar en la instancia restaurada que:
    # - La retirada sobrevivió vía diario inmutable (ep1 sigue RETIRADA),
    # - Los destinos no verificados siguen visiblemente pendientes (solicitud ABIERTA),
    # - Reimportar el lote original NO reactiva ep1.
    with servicios.abrir_custodia(cfg_rest) as ses_r:
        assert servicios.consultar_episodio(ses_r, ctx["ep1"]["relationship_id"])["estado"] == "RETIRADA"
        est_r = servicios.consultar_estado_retirada_p3c(ses_r, wid, config=cfg_rest)
        assert est_r["estado_solicitud"] == "ABIERTA"
        assert est_r["destinos"]["CUSTODIA"]["estado"] == "VERIFICADO"
        assert "RECEPCION_GOOGLE" in est_r["destinos_pendientes"]
        assert "EXPORTACIONES" in est_r["destinos_pendientes"]

        # Reimportación posterior del lote completo NO vuelve a admitir ep1
        reimp = servicios.recibir_lote_test(ses_r, cfg_rest, ctx["lote_path"])
        assert reimp["resumen"]["altas"] == 0
        assert servicios.consultar_episodio(ses_r, ctx["ep1"]["relationship_id"])["estado"] == "RETIRADA"

    # Paso 5: Completar flujo por CLI (regenerar exportación + verificar destinos + inventario ciclo-vida)
    r_regen = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "retirada", "regenerar-exportacion",
            "--config", str(ruta_cfg_rest), "--retirada", wid,
            "--lote", str(ctx["lote_path"]), "--nombre", "exp_post_rest_limpia",
            "--responsable", "CUSTODIO_CLI", "--confirmar", "--json",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_regen.returncode == 0, r_regen.stderr
    regen_j = json.loads(r_regen.stdout)
    assert regen_j["vigente"] is True
    assert regen_j["elegibles"] == 2  # ep_puente + ep2 (ep1 excluido)

    r_p = subprocess.run([sys.executable, "-m", "tfg.custodia.gestor", "retirada", "propagar",
        "--config", str(ruta_cfg_rest), "--retirada", wid, "--destino", "RECEPCION_GOOGLE",
        "--estado", "VERIFICADO", "--responsable", "CUSTODIO_CLI", "--evidencia", "Texto sin barrido",
        "--verificada", "--json"], capture_output=True, text=True, check=False)
    assert r_p.returncode != 0
    with servicios.abrir_custodia(cfg_rest) as ses_r:
        assert servicios.consultar_estado_retirada_p3c(ses_r, wid)["estado_solicitud"] == "ABIERTA"
        assert servicios.ejecutar_y_verificar_eliminacion_remota_google(
            ses_r, cfg_rest, wid, responsable="CUSTODIO_CLI", confirmada=True,
            actuador_remoto_autorizado=lambda _fid, ids: {"ok": True, "eliminadas": len(ids)},
            verificador_lectura_completa=lambda _fid: {"descarga_completa": True, "responses": []},
            copias_remotas_verificadas={k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST}
        )["estado_destino"] == "VERIFICADO"
    for dest, evid in (
        ("TEMPORALES", "Sin lotes temporales residuales en instancia restaurada"),
        ("ANALISIS", "Analisis verificado libre del episodio retirado"),
        ("EXPORTACIONES", "Exportacion regenerada verificada vigente sin episodio retirado"),
        ("COPIAS", "Copias previas protegidas por diario y marcadas para expiracion"),
    ):
        r_p = subprocess.run(
            [
                sys.executable, "-m", "tfg.custodia.gestor", "retirada", "propagar",
                "--config", str(ruta_cfg_rest), "--retirada", wid,
                "--destino", dest, "--estado", "VERIFICADO",
                "--responsable", "CUSTODIO_CLI", "--evidencia", evid,
                "--verificada", "--json",
            ],
            capture_output=True, text=True, check=False,
        )
        assert r_p.returncode == 0, r_p.stderr

    r_est_f = subprocess.run(
        [sys.executable, "-m", "tfg.custodia.gestor", "retirada", "estado", "--config", str(ruta_cfg_rest), "--retirada", wid, "--json"],
        capture_output=True, text=True, check=False,
    )
    assert r_est_f.returncode == 0, r_est_f.stderr
    assert json.loads(r_est_f.stdout)["estado_solicitud"] == "COMPLETA"

    # Paso 6: Comprobar Menú interactivo opción 8 (h: panel P3-C, k: inventario ciclo-vida)
    respuestas_menu = iter(["8", "h", "8", "k", "n", "0"])
    salida_menu: list[str] = []
    menu = gestor.MenuCustodia(
        input_fn=lambda _p: next(respuestas_menu),
        secret_input_fn=lambda _p: next(respuestas_menu),
        output_fn=salida_menu.append,
        config_inicial=cfg_rest,
        ruta_config_inicial=ruta_cfg_rest,
    )
    assert menu.ejecutar() == 0
    txt_menu = "\n".join(salida_menu)
    assert "Panel P3-C de retiradas:" in txt_menu
    assert "COMPLETAS=1" in txt_menu
    assert "Inventario de ciclo de vida" in txt_menu


def test_p3c1_confirmacion_manual_y_legado_no_acreditan_google(tmp_path: Path) -> None:
    ctx = _crear_escenario_p3c(tmp_path, nombre="p3c1_manual")
    cfg = ctx["config"]
    with servicios.abrir_custodia(cfg) as ses:
        wid = servicios.registrar_solicitud_retirada_p3c(ses, ctx["h1"]["person_id"],
            episodio=ctx["ep1"]["relationship_id"], config=cfg, confirmada=True)["withdrawal_id"]
        with pytest.raises(ErrorCustodia, match="verificación remota completa"):
            servicios.registrar_propagacion_p3c(ses, wid, "RECEPCION_GOOGLE", "VERIFICADO",
                responsable="CUSTODIO_TFG", evidencia="Texto sin comprobacion real", verificada_explicitamente=True)
        # Simula una confirmación histórica P3-C antes del parche, incluso con reflejo E1.
        with ses._transaccion(eventos=True) as db:
            db.execute("""INSERT INTO gestor_propagacion_p3c
                (withdrawal_id,destino,estado,responsable,evidencia_sanitizada,tipo_tratamiento,fecha_utc)
                VALUES (?,'RECEPCION_GOOGLE','VERIFICADO','CUSTODIO_TFG','Texto antiguo','VERIFICACION_REMOTA',1)""", (wid,))
        ses.confirmar_propagacion(wid, "RECEPCION")
        for dest in ("TEMPORALES", "ANALISIS", "EXPORTACIONES", "COPIAS"):
            servicios.registrar_propagacion_p3c(ses, wid, dest, "VERIFICADO", responsable="CUSTODIO_TFG",
                evidencia="Revisión de ensayo declarada", verificada_explicitamente=True)
        estado = servicios.consultar_estado_retirada_p3c(ses, wid)
        assert estado["estado_solicitud"] == "ABIERTA"
        assert estado["destinos"]["RECEPCION_GOOGLE"]["estado"] == "BLOQUEADO"
        assert {o["estado_remoto"] for o in servicios.localizar_respuestas_remotas_retirada(ses, wid, config=cfg)["respuestas_localizadas"]} == {"ACTIVA"}


def test_p3c1_correspondencia_parcial_bloquea_antes_de_actuar(tmp_path: Path) -> None:
    ctx = _crear_escenario_p3c(tmp_path, nombre="p3c1_parcial")
    cfg = ctx["config"]
    with servicios.abrir_custodia(cfg) as ses:
        wid = servicios.registrar_solicitud_retirada_p3c(ses, ctx["h1"]["person_id"],
            episodio=ctx["ep1"]["relationship_id"], config=cfg, confirmada=True)["withdrawal_id"]
        loc = servicios.localizar_respuestas_remotas_retirada(ses, wid, config=cfg)
        faltante = loc["respuestas_localizadas"][0]
        # Reproduce un envío legado sin fila de correspondencia local.
        with ses._transaccion(eventos=True) as db:
            db.execute("DELETE FROM gestor_correspondencia_remota WHERE envio_id=?", (faltante["envio_id"],))
        assert servicios.localizar_respuestas_remotas_retirada(ses, wid, config=cfg)["sin_correspondencia_local_count"] == 1
        def no_actuar(*args):
            pytest.fail("No se debe llamar al actuador con una correspondencia parcial")
        with pytest.raises(ErrorCustodia, match="Correspondencia remota incompleta"):
            servicios.ejecutar_y_verificar_eliminacion_remota_google(ses, cfg, wid,
                responsable="CUSTODIO_TFG", confirmada=True, actuador_remoto_autorizado=no_actuar,
                verificador_lectura_completa=lambda _fid: {"descarga_completa": True, "responses": [{"responseId": faltante["response_id"]}]},
                copias_remotas_verificadas={k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST})
        est = servicios.consultar_estado_retirada_p3c(ses, wid)
        assert est["estado_solicitud"] == "ABIERTA"
        assert est["destinos"]["RECEPCION_GOOGLE"]["estado"] == "BLOQUEADO"


def test_p3c1_barrido_malformado_o_respuesta_tardia_no_acreditan_google(tmp_path: Path) -> None:
    ctx = _crear_escenario_p3c(tmp_path, nombre="p3c1_barrido")
    cfg = ctx["config"]
    with servicios.abrir_custodia(cfg) as ses:
        wid = servicios.registrar_solicitud_retirada_p3c(ses, ctx["h1"]["person_id"],
            episodio=ctx["ep1"]["relationship_id"], config=cfg, confirmada=True)["withdrawal_id"]
        kwargs = dict(responsable="CUSTODIO_TFG", confirmada=True,
                      actuador_remoto_autorizado=lambda _fid, ids: {"ok": True, "eliminadas": len(ids)},
                      copias_remotas_verificadas={k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST})
        for barrido in ({"descarga_completa": True}, {"descarga_completa": True, "responses": [{}]},
                        {"descarga_completa": True, "form_id": "OTRO", "responses": []}):
            with pytest.raises(ErrorCustodia, match="Descarga incompleta"):
                servicios.ejecutar_y_verificar_eliminacion_remota_google(ses, cfg, wid,
                    verificador_lectura_completa=lambda _fid: barrido, **kwargs)
        tardia = demo_test._respuesta_completa(ctx["spec"],ctx["manifest_obj"]["question_ids"],
            response_id="TARDIA-P3C1", codigo_invitacion=ctx["ep1"]["invitaciones_emitidas"]["H"],
            timestamp_creacion=datetime.now(timezone.utc), variante=0)
        with pytest.raises(ErrorCustodia, match="siguen presentes"):
            servicios.ejecutar_y_verificar_eliminacion_remota_google(ses, cfg, wid,
                verificador_lectura_completa=lambda _fid: {"descarga_completa": True,"responses":[tardia]}, **kwargs)
        assert servicios.consultar_estado_retirada_p3c(ses,wid)["destinos"]["RECEPCION_GOOGLE"]["estado"] == "BLOQUEADO"
