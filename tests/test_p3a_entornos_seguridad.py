"""Pruebas positivas y negativas del bloque P3-A: entornos, seguridad Windows, secretos y preproducción.

Cubre:
- Separación estricta TEST / PREPRODUCCION / PRODUCCION (perfil bloqueado).
- Rechazo de mezclas entre entornos (bases, manifiestos, formularios, tokens OAuth, claves y datasets).
- Centralización de rutas permitidas (lotes, copias, exportaciones, temporales, restauración y OAuth).
- Diagnóstico de seguridad Windows (APTO / BLOQUEADO / NO_VERIFICABLE, solo lectura, sin PII ni secretos).
- Gestión de secretos (exclusividad HMAC, asociación criptográfica, scopes mínimos OAuth, sin rotación automática).
- Instancia de preproducción vacía y aislada ejecutando el circuito TEST completo + CLI/menú opción 14.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

import pytest

from tfg.custodia import (
    CONTRATO_PREPRODUCCION,
    CONTRATO_PRODUCCION,
    CONTRATO_VERSION,
    ENTORNO_PREPRODUCCION,
    ENTORNO_PRODUCCION,
    ENTORNO_TEST,
    ESTADO_APTO,
    ESTADO_BLOQUEADO,
    ESTADO_NO_VERIFICABLE,
    ConfigCustodia,
    ErrorCustodia,
    config as cfg_mod,
    consultas,
    demo_test,
    flujo_test,
    gestor,
    recepcion,
    seguridad,
    servicios,
    store,
)
from tfg.data import forms_hm, forms_manifest, google_forms_client as gfc

FORM_ID_TEST_REAL = "1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI"
FORM_ID_CANDIDATO_PROD = "1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q"
FORM_ID_ORIGINAL_PAUSADO = "1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0"
FORM_ID_PREPROD_SIM = "PREPROD-FORM-A-SIM-01"
URL_FORM_PREPROD_LIMPIA = "https://docs.google.com/forms/d/e/1FAIpQLSfPREPROD_SIMULADO_LIMPIO/viewform"


def _sonda_acl_apto(ruta: Path, *, requiere_escritura: bool = True) -> dict:
    return {
        "existe": ruta.exists(),
        "verificable": True,
        "veredicto": ESTADO_APTO if ruta.exists() else ESTADO_NO_VERIFICABLE,
        "propietario_estado": "PROPIETARIO_ACTUAL",
        "permisos_usuario_actual": "LECTURA_ESCRITURA",
        "dacl_nula": False,
        "herencia_bloqueada": True,
        "acceso_no_autorizado": False,
        "principales_no_autorizados": [],
        "principales_autorizados": ["ADMINISTRATORS", "SYSTEM", "USUARIO_ACTUAL"],
        "motivos": [] if ruta.exists() else ["Ruta inexistente"],
    }


def _sonda_volumen_apto(vol: str) -> dict:
    return {
        "volumen": vol,
        "tipo_unidad": "DISCO_LOCAL_FIJO",
        "sistema_archivos": "NTFS",
        "veredicto": ESTADO_APTO,
        "motivos": [],
    }


def _sonda_cifrado_apto(vol: str) -> dict:
    return {
        "volumen": vol,
        "estado_cifrado": "CIFRADO_PROTEGIDO",
        "fuente": "System.Volume.BitLockerProtection",
        "veredicto": ESTADO_APTO,
        "motivos": [],
    }


def _crear_oauth_entorno(
    oauth_dir: Path,
    *,
    entorno: str,
    client_id: str = "123456-preprod.apps.googleusercontent.com",
    client_secret: str = "GOCSPX-secret-ficticio-no-exponer",
    project_id: str = "tfg-forms-preprod",
    scopes: list[str] | None = None,
) -> tuple[Path, Path]:
    oauth_dir.mkdir(parents=True, exist_ok=True)
    creds = oauth_dir / f"client_secret_{entorno.lower()}.json"
    tok = oauth_dir / f"token_{entorno.lower()}.json"
    creds.write_text(
        json.dumps(
            {
                "installed": {
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "project_id": project_id,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": ["http://localhost"],
                }
            }
        ),
        encoding="utf-8",
    )
    import hashlib

    exp_utc = (
        (datetime.now(timezone.utc) + timedelta(hours=2))
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    tok.write_text(
        json.dumps(
            {
                "token_schema_version": "1.0",
                "entorno": entorno,
                "access_token": f"ya29.token-ficticio-{entorno.lower()}",
                "refresh_token": f"1//refresh-ficticio-{entorno.lower()}",
                "token_type": "Bearer",
                "scopes": list(gfc.SCOPES_FORMS_SOLO_LECTURA) if scopes is None else scopes,
                "client_id_sha256": hashlib.sha256(client_id.encode("utf-8")).hexdigest()[:16],
                "issued_at_utc": "2026-12-29T00:00:00Z",
                "expires_at_utc": exp_utc,
            }
        ),
        encoding="utf-8",
    )
    return creds, tok


def _construir_formulario_y_manifiesto_entorno(
    *,
    form_id: str,
    entorno: str,
    notice_version: str,
) -> tuple[dict, dict]:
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
            item["description"] = f"Versión de la información: {notice_version}"
        items.append(item)
    form = {
        "formId": form_id,
        "info": {"title": "Estudio sobre relaciones de pareja", "documentTitle": f"Formulario A · {entorno}"},
        "items": items,
    }
    man = forms_manifest.construir_manifiesto_desde_forms_get(
        form,
        notice_version=notice_version,
        entorno=entorno,
        timezone_str="Europe/Madrid",
    )
    return form, man


def _run_cli(*argv: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "tfg.custodia.gestor", *argv],
        cwd=str(store._ROOT),
        capture_output=True,
        text=True,
        timeout=60,
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(store._ROOT / "src")},
    )


# ---------------------------------------------------------------------------
# 1. Plantillas y registro maestro sin secretos ni autorizaciones inventadas
# ---------------------------------------------------------------------------


def test_p3a_plantillas_y_registro_entornos_sin_secretos():
    p_pre = json.loads(
        (store._ROOT / "configs" / "custodia_gestor_preproduccion.template.json").read_text(encoding="utf-8")
    )
    p_prod = json.loads(
        (store._ROOT / "configs" / "custodia_gestor_produccion.template.json").read_text(encoding="utf-8")
    )
    p_req = json.loads(
        (store._ROOT / "configs" / "requisitos_institucionales_p3a.template.json").read_text(encoding="utf-8")
    )
    assert p_pre == cfg_mod.plantilla_configuracion_preproduccion()
    assert p_prod == cfg_mod.plantilla_configuracion_produccion()
    assert p_pre["entorno"] == ENTORNO_PREPRODUCCION
    assert p_prod["entorno"] == ENTORNO_PRODUCCION
    assert p_prod["version_contrato"] == CONTRATO_PRODUCCION
    assert p_req["produccion_habilitada"] is False
    assert all(v["estado"] == "PENDIENTE" for v in p_req["requisitos"].values())

    for texto in (json.dumps(p_pre), json.dumps(p_prod), json.dumps(p_req)):
        assert "ya29." not in texto and "GOCSPX-" not in texto and "@" not in texto

    reg = forms_manifest.cargar_registro_entornos()
    assert reg["entornos"]["TEST"]["operativo"] is True
    assert reg["entornos"]["PREPRODUCCION"]["operativo"] is True
    assert reg["entornos"]["PRODUCCION"]["operativo"] is False
    assert reg["entornos"]["PRODUCCION"]["permite_datos_reales"] is False


# ---------------------------------------------------------------------------
# 2. Separación estricta de entornos y bloqueo absoluto de PRODUCCION
# ---------------------------------------------------------------------------


def test_p3a_bloqueo_produccion_y_rechazo_mezcla_formularios_y_contratos(tmp_path: Path):
    # Perfil PRODUCCION puede construirse y diagnosticarse en solo lectura, pero NUNCA operarse
    raiz_prod = tmp_path / "prod_bloqueada"
    raiz_prod.mkdir()
    conf_prod = cfg_mod.construir_config_desde_raiz(
        raiz_prod,
        entorno=ENTORNO_PRODUCCION,
        instancia_id="prod-estudio-a-01",
        google_form_id=FORM_ID_CANDIDATO_PROD,
    )
    assert conf_prod.entorno == ENTORNO_PRODUCCION
    assert conf_prod.es_operativo() is False

    # Todas las acciones operativas sobre PRODUCCION fallan en seco
    with pytest.raises(ErrorCustodia):
        servicios.inicializar_custodia(conf_prod, generar_clave=True)
    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(conf_prod)
    with pytest.raises(ErrorCustodia):
        conf_prod.preparar_directorios()
    with pytest.raises(gfc.ErrorAutenticacionGoogle):
        creds_p, tok_p = _crear_oauth_entorno(tmp_path / "oauth_prod", entorno="PRODUCCION")
        gfc.GoogleFormsClient(creds_p, tok_p, entorno="PRODUCCION")
    with pytest.raises(ValueError):
        forms_manifest.validar_form_id_entorno(FORM_ID_CANDIDATO_PROD, entorno="PRODUCCION")
    with pytest.raises(ValueError):
        forms_manifest.construir_manifiesto_desde_forms_get(
            {"formId": FORM_ID_CANDIDATO_PROD, "items": []},
            notice_version="PROD-FORM-A-V1",
            entorno="PRODUCCION",
        )

    # Mezclar formularios, avisos o contratos entre entornos se rechaza siempre
    for bad_kwargs in (
        {"entorno": ENTORNO_PREPRODUCCION, "google_form_id": FORM_ID_TEST_REAL},
        {"entorno": ENTORNO_PREPRODUCCION, "google_form_id": "TEST-SIM-1"},
        {"entorno": ENTORNO_PREPRODUCCION, "google_form_id": FORM_ID_CANDIDATO_PROD},
        {"entorno": ENTORNO_PREPRODUCCION, "google_form_id": FORM_ID_ORIGINAL_PAUSADO},
        {"entorno": ENTORNO_PREPRODUCCION, "version_aviso_defecto": "TEST-FORM-A-V1"},
        {"entorno": ENTORNO_PRODUCCION, "google_form_id": FORM_ID_TEST_REAL},
        {"entorno": ENTORNO_PRODUCCION, "google_form_id": FORM_ID_PREPROD_SIM},
        {"entorno": ENTORNO_PRODUCCION, "version_aviso_defecto": "TEST-1"},
        {"entorno": ENTORNO_PRODUCCION, "instancia_id": "prod-test-prohibido"},
        {"entorno": ENTORNO_TEST, "google_form_id": FORM_ID_PREPROD_SIM},
        {"entorno": ENTORNO_TEST, "google_form_id": FORM_ID_CANDIDATO_PROD},
    ):
        raiz_x = tmp_path / f"bad_{secrets.token_hex(4)}"
        raiz_x.mkdir()
        with pytest.raises(ErrorCustodia):
            cfg_mod.construir_config_desde_raiz(raiz_x, **bad_kwargs)

    # PREPRODUCCION exige archivo_clave y dir_temporales obligatorios
    raiz_incomp = tmp_path / "preprod_incompleta"
    raiz_incomp.mkdir()
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(
            entorno=ENTORNO_PREPRODUCCION,
            instancia_id="preprod-01",
            base=raiz_incomp / "base" / "b.sqlite",
            diario=raiz_incomp / "diario" / "d.sqlite",
            informes=raiz_incomp / "inf" / "i.sqlite",
            archivo_clave=None,
            dir_copias=raiz_incomp / "copias",
            dir_lotes=raiz_incomp / "lotes",
            dir_exportaciones=raiz_incomp / "exp",
            dir_temporales=raiz_incomp / "tmp",
        )
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(
            entorno=ENTORNO_PREPRODUCCION,
            instancia_id="preprod-01",
            base=raiz_incomp / "base" / "b.sqlite",
            diario=raiz_incomp / "diario" / "d.sqlite",
            informes=raiz_incomp / "inf" / "i.sqlite",
            archivo_clave=raiz_incomp / "clave" / "k.key",
            dir_copias=raiz_incomp / "copias",
            dir_lotes=raiz_incomp / "lotes",
            dir_exportaciones=raiz_incomp / "exp",
            dir_temporales=None,
        )


# ---------------------------------------------------------------------------
# 3. Rechazo de reutilización cruzada: bases, claves, manifiestos, OAuth y datasets
# ---------------------------------------------------------------------------


def test_p3a_rechaza_reutilizar_bases_claves_manifiestos_oauth_y_datasets_entre_entornos(tmp_path: Path):
    # Crear instancia TEST con un participante ficticio
    raiz_test = tmp_path / "inst_test"
    raiz_test.mkdir()
    conf_test = cfg_mod.construir_config_desde_raiz(raiz_test, entorno=ENTORNO_TEST, usar_archivo_clave=True)
    cfg_test_path = raiz_test / "config_test.json"
    servicios.inicializar_custodia(conf_test, generar_clave=True, ruta_config_json=cfg_test_path)
    with servicios.abrir_custodia(conf_test) as s_test:
        servicios.alta_participante(s_test)

    # Preparar PREPRODUCCION aislada y vacía verificando aislamiento frente a TEST
    raiz_pre = tmp_path / "inst_preprod"
    raiz_pre.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz_pre,
        instancia_id="preprod-aislada-01",
        google_form_id=FORM_ID_PREPROD_SIM,
        configs_referencia_aislamiento=[conf_test],
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    assert prep["preparada_vacia"] is True
    assert prep["datos_migrados_desde_test"] is False
    assert prep["produccion_habilitada"] is False
    assert all(v == 0 for v in prep["conteos_iniciales"].values())
    conf_pre = cfg_mod.cargar_configuracion(prep["config_guardada_en"])

    # 1) Intentar abrir la base TEST con una configuración PREPRODUCCION -> RECHAZADO
    conf_cruce = ConfigCustodia(
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id="preprod-cruce-01",
        base=conf_test.base,
        diario=conf_test.diario,
        informes=tmp_path / "cruce_inf" / "inf.sqlite",
        archivo_clave=conf_test.archivo_clave,
        dir_copias=tmp_path / "cruce_copias",
        dir_lotes=tmp_path / "cruce_lotes",
        dir_exportaciones=tmp_path / "cruce_exp",
        dir_temporales=tmp_path / "cruce_tmp",
    )
    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(conf_cruce)

    # 2) Intentar abrir la base PREPRODUCCION con una configuración TEST -> RECHAZADO
    conf_cruce_inv = ConfigCustodia(
        entorno=ENTORNO_TEST,
        base=conf_pre.base,
        diario=conf_pre.diario,
        informes=tmp_path / "inv_inf" / "inf.sqlite",
        archivo_clave=conf_pre.archivo_clave,
        dir_copias=tmp_path / "inv_copias",
        dir_lotes=tmp_path / "inv_lotes",
        dir_exportaciones=tmp_path / "inv_exp",
    )
    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(conf_cruce_inv)

    # 3) Clave HMAC duplicada (mismos bytes copiados en otra carpeta) detectada y bloqueada
    raiz_dup = tmp_path / "preprod_clave_dup"
    raiz_dup.mkdir()
    conf_dup = cfg_mod.construir_config_desde_raiz(raiz_dup, entorno=ENTORNO_PREPRODUCCION, instancia_id="preprod-dup-01")
    conf_dup.archivo_clave.parent.mkdir(parents=True, exist_ok=True)
    conf_dup.archivo_clave.write_bytes(conf_test.archivo_clave.read_bytes())
    res_ais = cfg_mod.validar_aislamiento_entre_configs(conf_dup, conf_test)
    assert res_ais["aisladas"] is False
    assert any("Reutilización de clave HMAC" in c for c in res_ais["conflictos"])

    # 4) Manifiesto/lote TEST rechazado en PREPRODUCCION (tanto en servicios como en recepcion.recibir_test)
    fixture_test = Path(__file__).resolve().parent / "fixtures" / "forms_a_e3_test.json"
    lote_test_copia = conf_pre.dir_lotes / "lote_entorno_test.json"
    lote_test_copia.write_text(fixture_test.read_text(encoding="utf-8"), encoding="utf-8")
    with servicios.abrir_custodia(conf_pre) as s_pre:
        with pytest.raises(ErrorCustodia):
            servicios.inspeccionar_lote_test(lote_test_copia, entorno_esperado=ENTORNO_PREPRODUCCION)
        with pytest.raises(ErrorCustodia):
            servicios.recibir_lote_test(s_pre, conf_pre, lote_test_copia)
        with pytest.raises(ErrorCustodia):
            servicios.procesar_y_exportar_test(s_pre, conf_pre, lote_test_copia)
        datos_lt = json.loads(lote_test_copia.read_text(encoding="utf-8"))
        with pytest.raises(ErrorCustodia):
            recepcion.recibir_test(
                s_pre,
                conf_pre.informes,
                datos_lt["formulario"],
                datos_lt["manifiesto"],
                lambda **kw: datos_lt["paginas"][0],
            )

    # 5) Token OAuth TEST rechazado en PREPRODUCCION
    creds_t, tok_t = _crear_oauth_entorno(tmp_path / "oauth_solo_test", entorno=ENTORNO_TEST)
    diag_bad = gfc.diagnostico_credenciales(creds_t, tok_t, entorno=ENTORNO_PREPRODUCCION)
    assert diag_bad["token_valido"] is False
    assert any("Aislamiento de entornos" in a for a in diag_bad["advertencias"])
    cliente_pre = gfc.GoogleFormsClient(creds_t, tok_t, entorno=ENTORNO_PREPRODUCCION)
    with pytest.raises(gfc.ErrorAutenticacionGoogle):
        cliente_pre._access_token_vigente()


# ---------------------------------------------------------------------------
# 4. Centralización de rutas permitidas (copias, exportaciones, lotes, OAuth)
# ---------------------------------------------------------------------------


def test_p3a_centralizacion_rutas_permitidas_y_conservacion_google_en_restauracion(tmp_path: Path):
    creds_pre, tok_pre = _crear_oauth_entorno(tmp_path / "oauth_preprod", entorno=ENTORNO_PREPRODUCCION)
    _, man_pre = _construir_formulario_y_manifiesto_entorno(
        form_id=FORM_ID_PREPROD_SIM,
        entorno=ENTORNO_PREPRODUCCION,
        notice_version="PREPROD-FORM-A-V1",
    )
    man_path = tmp_path / "manifiestos_preprod" / "manifiesto_preprod.json"
    man_path.parent.mkdir(parents=True)
    man_path.write_text(json.dumps(man_pre, ensure_ascii=False, indent=2), encoding="utf-8")

    raiz_pre = tmp_path / "preprod_rutas"
    raiz_pre.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz_pre,
        instancia_id="preprod-rutas-01",
        google_form_id=FORM_ID_PREPROD_SIM,
        google_form_url=URL_FORM_PREPROD_LIMPIA,
        google_ruta_credenciales=creds_pre,
        google_ruta_token=tok_pre,
        google_ruta_manifiesto=man_path,
        google_project_id="tfg-forms-preprod",
        google_cuenta_autorizada_esperada="CUENTA_ENSAYO_SEPARADA_PREPROD",
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    cfg_path = Path(prep["config_guardada_en"])
    conf_pre = cfg_mod.cargar_configuracion(cfg_path)
    orig_dict = conf_pre.to_dict()

    with servicios.abrir_custodia(conf_pre) as s:
        p = servicios.alta_participante(s)

        # Destino de copia arbitrario fuera de dir_copias o invadiendo OAuth -> RECHAZADO
        for dest_copia_bad in (
            tmp_path / "fuera_copias" / "copia.sqlite",
            creds_pre.parent / "copia_en_oauth.sqlite",
            conf_pre.dir_lotes / "copia_en_lotes.sqlite",
            conf_pre.dir_temporales / "copia_en_tmp.sqlite",
            conf_pre.dir_copias / "no_sqlite.txt",
        ):
            with pytest.raises(ErrorCustodia):
                servicios.crear_copia_base(s, conf_pre, destino=dest_copia_bad)

        # Destino de exportación arbitrario fuera de dir_exportaciones o en OAuth -> RECHAZADO
        for dest_exp_bad in (
            tmp_path / "exp_fuera_autorizado",
            creds_pre.parent / "exp_en_oauth",
            conf_pre.dir_copias / "exp_en_copias",
            conf_pre.dir_temporales / "exp_en_tmp",
        ):
            with pytest.raises(ErrorCustodia):
                cfg_mod.validar_destino_exportacion_nuevo(conf_pre, destino=dest_exp_bad)

        # Destino temporal fuera de dir_temporales -> RECHAZADO
        with pytest.raises(ErrorCustodia):
            cfg_mod.validar_destino_temporal_nuevo(conf_pre, tmp_path / "tmp_no_autorizado.json")
        tmp_ok = cfg_mod.validar_destino_temporal_nuevo(conf_pre, conf_pre.dir_temporales / "tmp_ok.json")
        assert tmp_ok.is_relative_to(conf_pre.dir_temporales)

        # Copia válida dentro de dir_copias -> OK
        copia_ok = servicios.crear_copia_base(s, conf_pre, nombre="copia_preprod_01.sqlite")
        copia_path = Path(copia_ok["archivo_copia"])
        assert copia_path.is_file() and copia_path.is_relative_to(conf_pre.dir_copias)

    # Restauración a destino que invade OAuth o dir_temporales -> RECHAZADA
    for rest_bad in (
        creds_pre.parent / "rest_oauth.sqlite",
        conf_pre.dir_temporales / "rest_tmp.sqlite",
        tmp_path / "rest_mal_ext.db",
    ):
        with pytest.raises(ErrorCustodia):
            servicios.restaurar_copia_base(
                conf_pre,
                copia_path,
                rest_bad,
                confirmada=True,
                ruta_config_actualizar=cfg_path,
            )

    # Restauración válida conserva TODA la configuración Google y campos P3-A
    dest_rest = tmp_path / "base_preprod_restaurada" / "custodia_preprod_v2.sqlite"
    res_rest = servicios.restaurar_copia_base(
        conf_pre,
        copia_path,
        dest_rest,
        confirmada=True,
        ruta_config_actualizar=cfg_path,
    )
    assert res_rest["estado_restauracion"] == "RESTAURADA_COMPLETA"
    recargada = cfg_mod.cargar_configuracion(cfg_path)
    assert recargada.base == dest_rest.resolve()
    for campo, valor in orig_dict.items():
        if campo == "base":
            continue
        assert recargada.to_dict()[campo] == valor, f"Campo perdido al restaurar: {campo}"
    with servicios.abrir_custodia(recargada) as s2:
        assert servicios.reconocer_participante(s2, p["codigo_personal"])["person_id"] == p["person_id"]


# ---------------------------------------------------------------------------
# 5. Diagnóstico de seguridad Windows: APTO, BLOQUEADO y NO_VERIFICABLE + cero PII/secretos
# ---------------------------------------------------------------------------


def test_p3a_diagnostico_windows_apto_bloqueado_no_verificable_y_sin_secretos(tmp_path: Path):
    creds, tok = _crear_oauth_entorno(
        tmp_path / "oauth_diag",
        entorno=ENTORNO_PREPRODUCCION,
        client_secret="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O-999",
    )
    raiz = tmp_path / "preprod_diag"
    raiz.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz,
        instancia_id="preprod-diag-01",
        google_form_id=FORM_ID_PREPROD_SIM,
        google_ruta_credenciales=creds,
        google_ruta_token=tok,
        google_project_id="tfg-forms-preprod",
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    conf = cfg_mod.cargar_configuracion(prep["config_guardada_en"])
    clave_hex_real = conf.archivo_clave.read_bytes().hex()

    # A) Todo técnicamente APTO -> pero PRODUCCION sigue BLOQUEADA por P3-B/P3-C/P3-D e institucional
    diag_apto = servicios.diagnosticar_entorno_y_seguridad(
        conf,
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    assert diag_apto["veredicto_seguridad_windows"] == ESTADO_APTO
    assert diag_apto["veredicto_secretos"] == ESTADO_APTO
    assert diag_apto["veredicto_tecnico_global"] == ESTADO_APTO
    assert diag_apto["produccion_habilitada"] is False
    assert diag_apto["veredicto_produccion"] == ESTADO_BLOQUEADO
    assert diag_apto["solo_lectura_sin_cambios_sistema"] is True
    assert diag_apto["secretos"]["rotacion_automatica_claves_habilitada"] is False

    # Verificar que no se filtra ningún secreto ni PII en la serialización JSON
    texto_diag = json.dumps(diag_apto, ensure_ascii=False)
    assert clave_hex_real not in texto_diag
    assert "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O-999" not in texto_diag
    assert "ya29.token-ficticio" not in texto_diag
    assert "1//refresh-ficticio" not in texto_diag
    usuario_actual = os.environ.get("USERNAME", "")
    if len(usuario_actual) >= 4:
        assert f"\\Users\\{usuario_actual}" not in texto_diag

    # B) Acceso de terceros en carpeta copias o temporales -> BLOQUEADO
    def _sonda_copias_abiertas(ruta: Path, *, requiere_escritura: bool = True) -> dict:
        if ruta == conf.dir_copias or ruta == conf.dir_temporales:
            return {
                "existe": True,
                "verificable": True,
                "veredicto": ESTADO_BLOQUEADO,
                "propietario_estado": "PROPIETARIO_ACTUAL",
                "permisos_usuario_actual": "LECTURA_ESCRITURA",
                "dacl_nula": False,
                "herencia_bloqueada": False,
                "acceso_no_autorizado": True,
                "principales_no_autorizados": ["BUILTIN_USERS"],
                "principales_autorizados": ["USUARIO_ACTUAL"],
                "motivos": ["Permisos NTFS concedidos a BUILTIN_USERS."],
            }
        return _sonda_acl_apto(ruta, requiere_escritura=requiere_escritura)

    diag_bloq = servicios.diagnosticar_entorno_y_seguridad(
        conf,
        sonda_acl=_sonda_copias_abiertas,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    assert diag_bloq["veredicto_carpetas_ntfs"] == ESTADO_BLOQUEADO
    assert diag_bloq["veredicto_seguridad_windows"] == ESTADO_BLOQUEADO
    assert diag_bloq["produccion_habilitada"] is False

    # C) Estado de cifrado BitLocker NO_VERIFICABLE -> nunca es APTO y nunca habilita producción
    def _sonda_bitlocker_desconocido(vol: str) -> dict:
        return {
            "volumen": vol,
            "estado_cifrado": "NO_VERIFICABLE",
            "fuente": "ninguna_disponible",
            "veredicto": ESTADO_NO_VERIFICABLE,
            "motivos": ["Sin privilegios para consultar BitLocker."],
        }

    diag_nv = servicios.diagnosticar_entorno_y_seguridad(
        conf,
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_bitlocker_desconocido,
    )
    assert diag_nv["veredicto_volumenes_y_cifrado"] == ESTADO_NO_VERIFICABLE
    assert diag_nv["veredicto_seguridad_windows"] == ESTADO_NO_VERIFICABLE
    assert diag_nv["veredicto_tecnico_global"] == ESTADO_NO_VERIFICABLE
    assert diag_nv["produccion_habilitada"] is False
    assert any("NO_VERIFICABLE" in m for m in diag_nv["motivos_bloqueo_produccion"])

    # D) Unidad de red mapeada o FAT32 -> BLOQUEADO
    diag_red = servicios.diagnosticar_entorno_y_seguridad(
        conf,
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=lambda v: {
            "volumen": v,
            "tipo_unidad": "UNIDAD_RED_MAPEADA",
            "sistema_archivos": "NTFS",
            "veredicto": ESTADO_BLOQUEADO,
            "motivos": ["Unidad de red prohibida"],
        },
        sonda_cifrado=_sonda_cifrado_apto,
    )
    assert diag_red["veredicto_volumenes_y_cifrado"] == ESTADO_BLOQUEADO

    # E) Token OAuth con permisos excedentes (Google Drive) -> secretos BLOQUEADO
    creds_ex, tok_ex = _crear_oauth_entorno(
        tmp_path / "oauth_exceso",
        entorno=ENTORNO_PREPRODUCCION,
        scopes=[*gfc.SCOPES_FORMS_SOLO_LECTURA, "https://www.googleapis.com/auth/drive"],
    )
    conf_ex, _ = servicios.configurar_google_forms_test(
        conf,
        google_ruta_credenciales=creds_ex,
        google_ruta_token=tok_ex,
    )
    diag_ex = servicios.diagnosticar_entorno_y_seguridad(
        conf_ex,
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    assert diag_ex["veredicto_secretos"] == ESTADO_BLOQUEADO

    # F) Sonda real del sistema en modo solo lectura (sin alterar ACL ni BitLocker)
    diag_real = servicios.diagnosticar_entorno_y_seguridad(conf)
    assert diag_real["veredicto_seguridad_windows"] in (ESTADO_APTO, ESTADO_BLOQUEADO, ESTADO_NO_VERIFICABLE)
    assert diag_real["produccion_habilitada"] is False


# ---------------------------------------------------------------------------
# 6. Circuito TEST completo ejecutado sobre PREPRODUCCION vacía y aislada + CLI y menú 14
# ---------------------------------------------------------------------------


def test_p3a_circuito_completo_en_preproduccion_y_cli_menu(tmp_path: Path, monkeypatch):
    # Preparar PREPRODUCCION vacía mediante CLI
    raiz_pre = tmp_path / "cli_preprod"
    raiz_pre.mkdir()
    p_prep = _run_cli(
        "entorno",
        "preparar-preproduccion",
        "--raiz",
        str(raiz_pre),
        "--instancia-id",
        "preprod-circuito-01",
        "--google-form-id",
        FORM_ID_PREPROD_SIM,
        "--json",
    )
    assert p_prep.returncode == 0, p_prep.stderr
    datos_prep = json.loads(p_prep.stdout)
    assert datos_prep["entorno"] == ENTORNO_PREPRODUCCION
    assert datos_prep["preparada_vacia"] is True
    assert datos_prep["produccion_habilitada"] is False
    cfg_pre_path = Path(datos_prep["config_guardada_en"])
    conf_pre = cfg_mod.cargar_configuracion(cfg_pre_path)

    # Construir lote ficticio PREPRODUCCION (6 parejas independientes = 6 componentes conexas)
    form_pre, man_pre = _construir_formulario_y_manifiesto_entorno(
        form_id=FORM_ID_PREPROD_SIM,
        entorno=ENTORNO_PREPRODUCCION,
        notice_version="PREPROD-FORM-A-V1",
    )
    spec = forms_hm.load_forms_spec()
    qids = man_pre["question_ids"]
    t_emision = (datetime.now(timezone.utc) - timedelta(hours=3)).replace(microsecond=0)
    t_resp = t_emision + timedelta(hours=1)
    respuestas: list[dict] = []

    with servicios.abrir_custodia(conf_pre) as s:
        ep_retirar = None
        persona_retirar = None
        orig_utc = store._utc
        monkeypatch.setattr(store, "_utc", lambda v: int(t_emision.timestamp()) if v is None else orig_utc(v))
        for idx in range(6):
            h = servicios.alta_participante(s)
            m = servicios.alta_participante(s)
            ep = servicios.registrar_episodio(s, h["person_id"], m["person_id"])
            if idx == 5:
                ep_retirar = ep["relationship_id"]
                persona_retirar = m["person_id"]
            for j, rol in enumerate(("H", "M")):
                r = demo_test._respuesta_completa(
                    spec,
                    qids,
                    response_id=f"preprod-resp-{idx}-{rol}",
                    codigo_invitacion=ep["invitaciones_emitidas"][rol],
                    timestamp_creacion=t_resp + timedelta(seconds=idx * 10 + j),
                    timestamp_envio=t_resp + timedelta(seconds=idx * 10 + j),
                    variante=idx,
                )
                r["formId"] = FORM_ID_PREPROD_SIM
                respuestas.append(r)
        monkeypatch.setattr(store, "_utc", orig_utc)

        lote_pre = conf_pre.dir_lotes / "lote_preprod_circuito.json"
        lote_pre.write_text(
            json.dumps(
                {
                    "manifiesto": man_pre,
                    "formulario": form_pre,
                    "paginas": [{"formId": FORM_ID_PREPROD_SIM, "responses": respuestas}],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        # Ejecutar flujo E2 + E3 completo sobre PREPRODUCCION
        exp = servicios.procesar_y_exportar_test(s, conf_pre, lote_pre, nombre_salida="exp_preprod_01")
        assert exp["vigente"] is True
        assert exp["resultado"]["estado"] == "PREPARADA_TEST"
        assert exp["resultado"]["elegibles"] == 6
        assert exp["resultado"]["componentes"] == 6
        assert exp["resumen_control"]["entorno"] == ENTORNO_PREPRODUCCION
        assert exp["resumen_control"]["objetivo"] == "M05_025"
        assert exp["resumen_control"]["ratified"] is False

        # Comprobar vigencia en PREPRODUCCION y retirada invalidando el paquete
        vig1 = servicios.consultar_vigencia_exportacion(
            s,
            exp["directorio_salida"],
            entorno_esperado=ENTORNO_PREPRODUCCION,
        )
        assert vig1["vigente"] is True
        # No puede validarse como exportación TEST
        vig_bad_env = servicios.consultar_vigencia_exportacion(
            s,
            exp["directorio_salida"],
            entorno_esperado=ENTORNO_TEST,
        )
        assert vig_bad_env["vigente"] is False

        servicios.registrar_retirada(
            s,
            persona_retirar,
            episodio=ep_retirar,
            confirmada=True,
            config=conf_pre,
        )
        vig2 = servicios.consultar_vigencia_exportacion(
            s,
            exp["directorio_salida"],
            entorno_esperado=ENTORNO_PREPRODUCCION,
        )
        assert vig2["vigente"] is False

    # CLI: diagnosticar perfil PRODUCCION bloqueado + comprobar aislamiento + política claves + plantillas
    raiz_prod = tmp_path / "cli_prod_perfil"
    raiz_prod.mkdir()
    conf_prod = cfg_mod.construir_config_desde_raiz(
        raiz_prod,
        entorno=ENTORNO_PRODUCCION,
        instancia_id="prod-perfil-01",
        google_form_id=FORM_ID_CANDIDATO_PROD,
    )
    cfg_prod_path = raiz_prod / "config_produccion_bloqueada.json"
    cfg_mod.guardar_configuracion(conf_prod, cfg_prod_path)

    # Operación normal sobre perfil PRODUCCION bloqueada en CLI (exit != 0)
    p_panel_prod = _run_cli("panel", "--config", str(cfg_prod_path))
    assert p_panel_prod.returncode != 0

    # Diagnóstico de solo lectura sobre perfil PRODUCCION -> exit 0 informando BLOQUEADO
    p_diag_prod = _run_cli(
        "entorno",
        "diagnosticar",
        "--config",
        str(cfg_prod_path),
        "--comparar-con",
        str(cfg_pre_path),
        "--json",
    )
    assert p_diag_prod.returncode == 0, p_diag_prod.stderr
    d_prod = json.loads(p_diag_prod.stdout)
    assert d_prod["entorno"] == ENTORNO_PRODUCCION
    assert d_prod["produccion_habilitada"] is False
    assert d_prod["veredicto_produccion"] == ESTADO_BLOQUEADO
    assert d_prod["secretos"]["aislamiento_frente_a_otras_instancias"][0]["aisladas"] is True

    # CLI comprobar-aislamiento (aisladas -> 0; misma config -> 1)
    p_ais_ok = _run_cli(
        "entorno",
        "comprobar-aislamiento",
        "--config-a",
        str(cfg_pre_path),
        "--config-b",
        str(cfg_prod_path),
        "--json",
    )
    assert p_ais_ok.returncode == 0
    assert json.loads(p_ais_ok.stdout)["aisladas"] is True

    p_ais_bad = _run_cli(
        "entorno",
        "comprobar-aislamiento",
        "--config-a",
        str(cfg_pre_path),
        "--config-b",
        str(cfg_pre_path),
        "--json",
    )
    assert p_ais_bad.returncode == 1
    assert json.loads(p_ais_bad.stdout)["aisladas"] is False

    # CLI plantilla PREPRODUCCION y PRODUCCION + politica-claves
    assert json.loads(_run_cli("plantilla", "--entorno", "PREPRODUCCION", "--json").stdout)["entorno"] == ENTORNO_PREPRODUCCION
    assert json.loads(_run_cli("plantilla", "--entorno", "PRODUCCION", "--json").stdout)["entorno"] == ENTORNO_PRODUCCION
    pol = json.loads(_run_cli("entorno", "politica-claves", "--json").stdout)
    assert pol["rotacion_automatica_habilitada"] is False

    # Menú interactivo opción 14 (a: diagnóstico, d: plantilla PRODUCCION, e: política claves, 0: salir)
    entradas = iter(["14", "a", "", "", "14", "d", "PRODUCCION", "14", "e", "0"])
    salidas: list[str] = []
    menu = gestor.MenuCustodia(
        input_fn=lambda _p: next(entradas),
        output_fn=salidas.append,
        config_inicial=conf_pre,
        ruta_config_inicial=cfg_pre_path,
    )
    assert menu.ejecutar() == 0
    texto_menu = "\n".join(salidas)
    assert "14. Entornos, preproducción y seguridad (P3-A)" in texto_menu
    assert "Motivos por los que PRODUCCION permanece bloqueada:" in texto_menu
    assert "rotacion_automatica_habilitada" in texto_menu


# ---------------------------------------------------------------------------
# 7. Google Forms mock en PREPRODUCCION y rechazo de mezclas TEST / secretos inválidos
# ---------------------------------------------------------------------------


def test_p3a_google_forms_sync_en_preproduccion_y_rechazo_mezcla_test(tmp_path: Path, monkeypatch):
    creds_pre, tok_pre = _crear_oauth_entorno(tmp_path / "oauth_pre", entorno=ENTORNO_PREPRODUCCION)
    creds_test, tok_test = _crear_oauth_entorno(
        tmp_path / "oauth_test",
        entorno=ENTORNO_TEST,
        client_id="999999-test.apps.googleusercontent.com",
        project_id="tfg-forms-test",
    )
    form_pre, man_pre = _construir_formulario_y_manifiesto_entorno(
        form_id=FORM_ID_PREPROD_SIM,
        entorno=ENTORNO_PREPRODUCCION,
        notice_version="PREPROD-FORM-A-V1",
    )
    form_test, man_test = _construir_formulario_y_manifiesto_entorno(
        form_id=FORM_ID_TEST_REAL,
        entorno=ENTORNO_TEST,
        notice_version="TEST-FORM-A-V1",
    )
    man_pre_path = tmp_path / "manifiestos" / "man_pre.json"
    man_test_path = tmp_path / "manifiestos" / "man_test.json"
    man_pre_path.parent.mkdir(parents=True)
    man_pre_path.write_text(json.dumps(man_pre, ensure_ascii=False), encoding="utf-8")
    man_test_path.write_text(json.dumps(man_test, ensure_ascii=False), encoding="utf-8")

    raiz = tmp_path / "preprod_google"
    raiz.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz,
        instancia_id="preprod-google-01",
        google_form_id=FORM_ID_PREPROD_SIM,
        google_form_url=URL_FORM_PREPROD_LIMPIA,
        google_ruta_credenciales=creds_pre,
        google_ruta_token=tok_pre,
        google_ruta_manifiesto=man_pre_path,
        google_project_id="tfg-forms-preprod",
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    conf_pre = cfg_mod.cargar_configuracion(prep["config_guardada_en"])
    spec = forms_hm.load_forms_spec()
    qids = man_pre["question_ids"]
    t_emision = (datetime.now(timezone.utc) - timedelta(hours=2)).replace(microsecond=0)
    t_resp = t_emision + timedelta(minutes=30)

    with servicios.abrir_custodia(conf_pre) as s:
        orig_utc = store._utc
        monkeypatch.setattr(store, "_utc", lambda v: int(t_emision.timestamp()) if v is None else orig_utc(v))
        h = servicios.alta_participante(s)
        m = servicios.alta_participante(s)
        ep = servicios.registrar_episodio(s, h["person_id"], m["person_id"])
        monkeypatch.setattr(store, "_utc", orig_utc)

        resps = []
        for idx, rol in enumerate(("H", "M")):
            r = demo_test._respuesta_completa(
                spec,
                qids,
                response_id=f"preprod-sync-{rol}",
                codigo_invitacion=ep["invitaciones_emitidas"][rol],
                timestamp_creacion=t_resp + timedelta(seconds=idx),
                timestamp_envio=t_resp + timedelta(seconds=idx),
                variante=idx,
            )
            r["formId"] = FORM_ID_PREPROD_SIM
            resps.append(r)

        def _http_ok(method, url, headers, body, timeout):
            if "/responses" in url:
                return gfc.RespuestaHTTP(
                    200,
                    {},
                    json.dumps({"formId": FORM_ID_PREPROD_SIM, "responses": resps}).encode("utf-8"),
                )
            return gfc.RespuestaHTTP(200, {}, json.dumps(form_pre).encode("utf-8"))

        # 1) Sincronización en PREPRODUCCION con manifiesto TEST -> RECHAZADA antes de red
        with pytest.raises(ErrorCustodia):
            servicios.sincronizar_google_forms_test(
                s,
                conf_pre,
                ruta_manifiesto=man_test_path,
                http_fn=_http_ok,
            )

        # 2) Sincronización en PREPRODUCCION con token TEST -> RECHAZADA
        with pytest.raises(ErrorCustodia):
            servicios.sincronizar_google_forms_test(
                s,
                conf_pre,
                ruta_credenciales=creds_test,
                ruta_token=tok_test,
                http_fn=_http_ok,
            )

        # 3) Sincronización válida en PREPRODUCCION con sus propios secretos y manifiesto -> OK
        res_sync = servicios.sincronizar_google_forms_test(s, conf_pre, http_fn=_http_ok)
        assert res_sync["sincronizacion_ok"] is True
        assert res_sync["entorno"] == ENTORNO_PREPRODUCCION
        assert res_sync["resumen"]["altas"] == 2
        assert res_sync["resumen"]["pares_concordantes"] == 1


def test_p3a_secretos_clave_erronea_entropia_base_legada_y_requisitos_institucionales(tmp_path: Path):
    # 1) Base legada (creada con Custodia.crear sin vínculo de entorno) -> aceptada en TEST, rechazada en PREPRODUCCION
    raiz_leg = tmp_path / "legada"
    raiz_leg.mkdir()
    conf_leg_test = cfg_mod.construir_config_desde_raiz(raiz_leg, entorno=ENTORNO_TEST, usar_archivo_clave=True)
    conf_leg_test.preparar_directorios()
    cfg_mod.generar_clave_archivo(conf_leg_test.archivo_clave)
    with store.Custodia.crear(conf_leg_test.base, conf_leg_test.diario, archivo_clave=conf_leg_test.archivo_clave):
        pass
    # Abre en TEST sin problemas
    with servicios.abrir_custodia(conf_leg_test) as s_leg:
        assert consultas.estado_sesion(s_leg)["integridad_ok"] is True
    # Rechazada en PREPRODUCCION
    conf_leg_pre = ConfigCustodia(
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id="preprod-legada-01",
        base=conf_leg_test.base,
        diario=conf_leg_test.diario,
        informes=tmp_path / "leg_pre_inf" / "inf.sqlite",
        archivo_clave=conf_leg_test.archivo_clave,
        dir_copias=tmp_path / "leg_pre_copias",
        dir_lotes=tmp_path / "leg_pre_lotes",
        dir_exportaciones=tmp_path / "leg_pre_exp",
        dir_temporales=tmp_path / "leg_pre_tmp",
    )
    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(conf_leg_pre)

    # 2) Clave HMAC no coincidente o degenerada (32 bytes cero) -> BLOQUEADO sin rotar clave
    raiz_sec = tmp_path / "sec_test"
    raiz_sec.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz_sec,
        instancia_id="preprod-sec-01",
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    conf_sec = cfg_mod.cargar_configuracion(prep["config_guardada_en"])
    clave_orig = conf_sec.archivo_clave.read_bytes()

    # Clave incorrecta en otra carpeta
    otra_clave = tmp_path / "otra_clave_dir" / "otra.key"
    otra_clave.parent.mkdir()
    otra_clave.write_bytes(secrets.token_bytes(32))
    conf_mal_k = ConfigCustodia(**{**conf_sec.to_dict(), "archivo_clave": otra_clave})
    val_mal = seguridad.validar_secretos_instancia(conf_mal_k, sonda_acl=_sonda_acl_apto)
    assert val_mal["clave_hmac"]["veredicto"] == ESTADO_BLOQUEADO
    assert val_mal["rotacion_automatica_claves_habilitada"] is False
    # La clave original no fue modificada ni rotada
    assert conf_sec.archivo_clave.read_bytes() == clave_orig

    # Clave degenerada (todos ceros)
    clave_ceros = tmp_path / "clave_ceros_dir" / "zeros.key"
    clave_ceros.parent.mkdir()
    clave_ceros.write_bytes(b"\x00" * 32)
    conf_ceros = ConfigCustodia(**{**conf_sec.to_dict(), "archivo_clave": clave_ceros})
    val_ceros = seguridad.validar_secretos_instancia(conf_ceros, sonda_acl=_sonda_acl_apto)
    assert val_ceros["clave_hmac"]["entropia_minima_ok"] is False
    assert val_ceros["clave_hmac"]["veredicto"] == ESTADO_BLOQUEADO

    # 3) Archivo de requisitos institucionales con campos declarados ACREDITADO sigue sin habilitar producción
    req_json = tmp_path / "req_institucionales.json"
    req_json.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "requisitos": {
                    "CEUMA_RESOLUCION_FAVORABLE": {
                        "estado": "ACREDITADO",
                        "referencia_evidencia": "EXP-FICTICIO-001",
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    inst_eval = seguridad.evaluar_requisitos_institucionales(req_json)
    assert inst_eval["autorizacion_institucional_concedida"] is False
    assert inst_eval["produccion_habilitada"] is False
    assert inst_eval["veredicto"] == ESTADO_BLOQUEADO
    ceuma_item = next(r for r in inst_eval["requisitos"] if r["codigo"] == "CEUMA_RESOLUCION_FAVORABLE")
    assert ceuma_item["estado"] == "EVIDENCIA_DOCUMENTADA_PENDIENTE_VALIDACION_P3D"
    assert ceuma_item["bloquea_produccion"] is True


# ---------------------------------------------------------------------------
# 8. Regresiones P3-A.1: aislamiento de copias, restauración transaccional y sesión-config
# ---------------------------------------------------------------------------


def _leer_generacion_diario(diario_path: Path) -> str:
    from contextlib import closing
    import sqlite3

    with closing(sqlite3.connect(diario_path.as_uri() + "?mode=ro", uri=True)) as db:
        return str(db.execute("SELECT generacion FROM control WHERE id=1").fetchone()[0])


def test_p3a1_rechaza_restauracion_test_con_config_preproduccion_y_preserva_base_original(tmp_path: Path):
    """P3-A.1: restaurar una copia TEST bajo config PREPRODUCCION se rechaza sin efectos secundarios."""
    raiz_test = tmp_path / "p3a1_test_orig"
    raiz_test.mkdir()
    conf_test = cfg_mod.construir_config_desde_raiz(raiz_test, entorno=ENTORNO_TEST, usar_archivo_clave=True)
    servicios.inicializar_custodia(conf_test, generar_clave=True)

    with servicios.abrir_custodia(conf_test) as s_test:
        p = servicios.alta_participante(s_test)
        copia_info = servicios.crear_copia_base(s_test, conf_test, nombre="copia_test_p3a1.sqlite")
    copia_test = Path(copia_info["archivo_copia"])
    gen_antes = _leer_generacion_diario(conf_test.diario)

    # Configuración PREPRODUCCION que intenta reusar el diario y la clave de TEST (peor caso)
    conf_pre_cruce = ConfigCustodia(
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id="preprod-cruce-rest",
        base=tmp_path / "pre_cruce_base" / "custodia_preprod.sqlite",
        diario=conf_test.diario,
        informes=tmp_path / "pre_cruce_inf" / "informes_preprod.sqlite",
        archivo_clave=conf_test.archivo_clave,
        dir_copias=tmp_path / "pre_cruce_copias",
        dir_lotes=tmp_path / "pre_cruce_lotes",
        dir_exportaciones=tmp_path / "pre_cruce_exp",
        dir_temporales=tmp_path / "pre_cruce_tmp",
    )

    # 1) verificar_copia_base detecta el cruce de entorno y bloquea
    ver = servicios.verificar_copia_base(conf_pre_cruce, copia_test)
    assert ver["vinculo_entorno_presente"] is True
    assert ver["vinculo_entorno_compatible"] is False
    assert ver["entorno_copia"] == ENTORNO_TEST
    assert ver["compatible_restauracion"] is False
    assert any("Mezcla de entornos bloqueada" in m for m in ver["motivos_bloqueo"])

    # 2) restaurar_copia_base rechaza sin crear destino, sin cambiar generación ni desactivar base original
    dest_srv = tmp_path / "dest_rechazado_srv" / "restaurada.sqlite"
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_base(conf_pre_cruce, copia_test, dest_srv, confirmada=True)
    assert not dest_srv.exists() and not dest_srv.parent.exists()
    assert _leer_generacion_diario(conf_test.diario) == gen_antes

    # 3) Defensa transaccional directa en Custodia.restaurar (omitiendo verificar_copia_base)
    dest_tx_dir = tmp_path / "dest_rechazado_tx"
    dest_tx_dir.mkdir()
    dest_tx = dest_tx_dir / "restaurada_tx.sqlite"
    with pytest.raises(ErrorCustodia):
        store.Custodia.restaurar(
            copia_test,
            dest_tx,
            conf_test.diario,
            archivo_clave=conf_test.archivo_clave,
            vinculo_entorno=(
                conf_pre_cruce.entorno,
                conf_pre_cruce.instancia_id,
                conf_pre_cruce.version_contrato,
            ),
        )
    assert list(dest_tx_dir.iterdir()) == []
    assert _leer_generacion_diario(conf_test.diario) == gen_antes

    # 4) La base TEST original sigue activa y plenamente operativa
    with servicios.abrir_custodia(conf_test) as s_reabierta:
        assert consultas.estado_sesion(s_reabierta)["integridad_ok"] is True
        assert servicios.reconocer_participante(s_reabierta, p["codigo_personal"])["person_id"] == p["person_id"]


def test_p3a1_rechaza_restauracion_mismo_entorno_distinto_instancia_id_y_conserva_compatibilidad_legada(
    tmp_path: Path,
):
    """P3-A.1: instancias distintas del mismo entorno no pueden restaurar copias cruzadas; legado TEST sigue OK."""
    # Caso A: PREPRODUCCION instancia A vs instancia B (mismo entorno, distinto instancia_id)
    raiz_pre = tmp_path / "p3a1_pre_a"
    raiz_pre.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz_pre,
        instancia_id="preprod-inst-A",
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    conf_pre_a = cfg_mod.cargar_configuracion(prep["config_guardada_en"])
    with servicios.abrir_custodia(conf_pre_a) as s_a:
        p_a = servicios.alta_participante(s_a)
        copia_a = Path(servicios.crear_copia_base(s_a, conf_pre_a, nombre="copia_pre_a.sqlite")["archivo_copia"])
    gen_pre_antes = _leer_generacion_diario(conf_pre_a.diario)

    conf_pre_b = ConfigCustodia(
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id="preprod-inst-B",
        base=tmp_path / "pre_b_base" / "custodia_preprod.sqlite",
        diario=conf_pre_a.diario,
        informes=tmp_path / "pre_b_inf" / "informes_preprod.sqlite",
        archivo_clave=conf_pre_a.archivo_clave,
        dir_copias=tmp_path / "pre_b_copias",
        dir_lotes=tmp_path / "pre_b_lotes",
        dir_exportaciones=tmp_path / "pre_b_exp",
        dir_temporales=tmp_path / "pre_b_tmp",
    )

    ver_b = servicios.verificar_copia_base(conf_pre_b, copia_a)
    assert ver_b["vinculo_entorno_compatible"] is False
    assert ver_b["instancia_id_copia"] == "preprod-inst-A"
    assert ver_b["compatible_restauracion"] is False

    dest_b = tmp_path / "dest_pre_b" / "rest_b.sqlite"
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_base(conf_pre_b, copia_a, dest_b, confirmada=True)
    assert not dest_b.exists() and not dest_b.parent.exists()
    assert _leer_generacion_diario(conf_pre_a.diario) == gen_pre_antes

    dest_b_tx_dir = tmp_path / "dest_pre_b_tx"
    dest_b_tx_dir.mkdir()
    with pytest.raises(ErrorCustodia):
        store.Custodia.restaurar(
            copia_a,
            dest_b_tx_dir / "rest_tx.sqlite",
            conf_pre_a.diario,
            archivo_clave=conf_pre_a.archivo_clave,
            vinculo_entorno=(conf_pre_b.entorno, conf_pre_b.instancia_id, conf_pre_b.version_contrato),
        )
    assert list(dest_b_tx_dir.iterdir()) == []
    assert _leer_generacion_diario(conf_pre_a.diario) == gen_pre_antes

    # La instancia original preprod-inst-A sigue activa
    with servicios.abrir_custodia(conf_pre_a) as s_a_ok:
        assert servicios.reconocer_participante(s_a_ok, p_a["codigo_personal"])["person_id"] == p_a["person_id"]

    # Caso B: TEST con instancia_id explícito A vs B -> también rechazado
    raiz_t = tmp_path / "p3a1_test_id_a"
    raiz_t.mkdir()
    conf_t_a = cfg_mod.construir_config_desde_raiz(
        raiz_t,
        entorno=ENTORNO_TEST,
        instancia_id="test-inst-A",
        usar_archivo_clave=True,
    )
    servicios.inicializar_custodia(conf_t_a, generar_clave=True)
    with servicios.abrir_custodia(conf_t_a) as s_ta:
        copia_ta = Path(servicios.crear_copia_base(s_ta, conf_t_a, nombre="copia_ta.sqlite")["archivo_copia"])
    gen_ta_antes = _leer_generacion_diario(conf_t_a.diario)

    conf_t_b = ConfigCustodia(
        entorno=ENTORNO_TEST,
        instancia_id="test-inst-B",
        base=tmp_path / "tb_base" / "custodia_test.sqlite",
        diario=conf_t_a.diario,
        informes=tmp_path / "tb_inf" / "informes_test.sqlite",
        archivo_clave=conf_t_a.archivo_clave,
        dir_copias=tmp_path / "tb_copias",
        dir_lotes=tmp_path / "tb_lotes",
        dir_exportaciones=tmp_path / "tb_exp",
    )
    assert servicios.verificar_copia_base(conf_t_b, copia_ta)["compatible_restauracion"] is False
    dest_tb = tmp_path / "dest_tb" / "rest_tb.sqlite"
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_base(conf_t_b, copia_ta, dest_tb, confirmada=True)
    assert not dest_tb.exists() and not dest_tb.parent.exists()
    assert _leer_generacion_diario(conf_t_a.diario) == gen_ta_antes

    # Caso C: Compatibilidad con copias TEST legadas (sin tabla gestor_vinculo_entorno)
    raiz_leg = tmp_path / "p3a1_legada_test"
    raiz_leg.mkdir()
    conf_leg = cfg_mod.construir_config_desde_raiz(raiz_leg, entorno=ENTORNO_TEST, usar_archivo_clave=True)
    conf_leg.preparar_directorios()
    cfg_mod.generar_clave_archivo(conf_leg.archivo_clave)
    with store.Custodia.crear(conf_leg.base, conf_leg.diario, archivo_clave=conf_leg.archivo_clave) as s_leg:
        p_leg = servicios.alta_participante(s_leg)
        copia_leg = Path(servicios.crear_copia_base(s_leg, conf_leg, nombre="copia_legada.sqlite")["archivo_copia"])

    # Copia legada rechazada en PREPRODUCCION, aceptada y restaurable en TEST legado
    conf_pre_sobre_leg = ConfigCustodia(
        entorno=ENTORNO_PREPRODUCCION,
        instancia_id="preprod-sobre-leg",
        base=tmp_path / "leg_pre_b" / "custodia_preprod.sqlite",
        diario=conf_leg.diario,
        informes=tmp_path / "leg_pre_i" / "informes_preprod.sqlite",
        archivo_clave=conf_leg.archivo_clave,
        dir_copias=tmp_path / "leg_pre_c",
        dir_lotes=tmp_path / "leg_pre_l",
        dir_exportaciones=tmp_path / "leg_pre_e",
        dir_temporales=tmp_path / "leg_pre_t",
    )
    assert servicios.verificar_copia_base(conf_pre_sobre_leg, copia_leg)["compatible_restauracion"] is False
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_base(
            conf_pre_sobre_leg,
            copia_leg,
            tmp_path / "leg_pre_dest" / "no.sqlite",
            confirmada=True,
        )

    ver_leg_ok = servicios.verificar_copia_base(conf_leg, copia_leg)
    assert ver_leg_ok["vinculo_entorno_presente"] is False
    assert ver_leg_ok["vinculo_entorno_compatible"] is True
    assert ver_leg_ok["compatible_restauracion"] is True
    dest_leg_ok = tmp_path / "leg_restaurada_ok" / "custodia_test_rest.sqlite"
    res_leg = servicios.restaurar_copia_base(conf_leg, copia_leg, dest_leg_ok, confirmada=True)
    assert res_leg["restaurada"] is True
    with servicios.abrir_custodia(conf_leg.con_base(dest_leg_ok)) as s_leg_r:
        assert servicios.reconocer_participante(s_leg_r, p_leg["codigo_personal"])["person_id"] == p_leg["person_id"]


def test_p3a1_rechaza_copia_y_operaciones_de_sesion_test_hacia_config_preproduccion(tmp_path: Path):
    """P3-A.1: una sesión abierta TEST no puede operar sobre los destinos de PREPRODUCCION ni de otra instancia."""
    raiz_test = tmp_path / "p3a1_ses_test"
    raiz_test.mkdir()
    conf_test = cfg_mod.construir_config_desde_raiz(raiz_test, entorno=ENTORNO_TEST, usar_archivo_clave=True)
    servicios.inicializar_custodia(conf_test, generar_clave=True)

    raiz_pre = tmp_path / "p3a1_ses_pre"
    raiz_pre.mkdir()
    prep = servicios.preparar_preproduccion(
        raiz_pre,
        instancia_id="preprod-destino-ajeno",
        sonda_acl=_sonda_acl_apto,
        sonda_volumen=_sonda_volumen_apto,
        sonda_cifrado=_sonda_cifrado_apto,
    )
    conf_pre = cfg_mod.cargar_configuracion(prep["config_guardada_en"])

    # Segunda instancia TEST independiente para probar también mismo entorno / distinta instancia
    raiz_test_2 = tmp_path / "p3a1_ses_test_2"
    raiz_test_2.mkdir()
    conf_test_2 = cfg_mod.construir_config_desde_raiz(
        raiz_test_2,
        entorno=ENTORNO_TEST,
        instancia_id="test-otra-instancia",
        usar_archivo_clave=True,
    )
    servicios.inicializar_custodia(conf_test_2, generar_clave=True)

    gen_test_antes = _leer_generacion_diario(conf_test.diario)
    gen_pre_antes = _leer_generacion_diario(conf_pre.diario)
    fixture_e3 = Path(__file__).resolve().parent / "fixtures" / "forms_a_e3_test.json"

    with servicios.abrir_custodia(conf_test) as s_test:
        p = servicios.alta_participante(s_test)

        # 1) crear_copia_base con sesión TEST y config PREPRODUCCION (o config TEST ajena) -> RECHAZADA sin crear archivos
        with pytest.raises(ErrorCustodia):
            servicios.crear_copia_base(s_test, conf_pre, nombre="copia_cruzada.sqlite")
        with pytest.raises(ErrorCustodia):
            servicios.crear_copia_base(s_test, conf_test_2, nombre="copia_ajena.sqlite")
        assert list(conf_pre.dir_copias.iterdir()) == []
        assert list(conf_test_2.dir_copias.iterdir()) == []

        # 2) Recepción, sincronización, exportación, retiradas, panel y diagnóstico cruzados -> TODOS RECHAZADOS
        with pytest.raises(ErrorCustodia):
            servicios.recibir_lote_test(s_test, conf_pre, fixture_e3)
        with pytest.raises(ErrorCustodia):
            servicios.procesar_y_exportar_test(s_test, conf_pre, fixture_e3, nombre_salida="exp_cruzada")
        with pytest.raises(ErrorCustodia):
            servicios.sincronizar_google_forms_test(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.exportar_desde_google_forms_test(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.reconciliar_google_forms_test(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.registrar_retirada(s_test, p["person_id"], confirmada=True, config=conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.panel_seguimiento(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.estado_sincronizacion_google_test(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.resultados_agregados_google_test(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.diagnostico_sesion(s_test, conf_pre)
        with pytest.raises(ErrorCustodia):
            servicios.diagnosticar_entorno_y_seguridad(conf_pre, sesion=s_test)
        with pytest.raises(ErrorCustodia):
            servicios.consultar_vigencia_exportacion(s_test, conf_pre.dir_exportaciones, config=conf_pre)

        # Ninguna retirada se registró, ni se escribió nada en PREPRODUCCION
        assert servicios.listar_retiradas(s_test) == []
        assert not conf_pre.informes.exists()
        assert list(conf_pre.dir_lotes.iterdir()) == []
        assert list(conf_pre.dir_exportaciones.iterdir()) == []

    # Generaciones y bases originales intactas y activas en ambos entornos
    assert _leer_generacion_diario(conf_test.diario) == gen_test_antes
    assert _leer_generacion_diario(conf_pre.diario) == gen_pre_antes
    with servicios.abrir_custodia(conf_test) as s_test_ok:
        assert servicios.reconocer_participante(s_test_ok, p["codigo_personal"])["person_id"] == p["person_id"]
    with servicios.abrir_custodia(conf_pre) as s_pre_ok:
        assert servicios.listar_participantes(s_pre_ok) == []


