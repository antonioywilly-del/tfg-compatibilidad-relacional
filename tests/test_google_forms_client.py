"""Suite P2.04 + P2.05: OAuth de escritorio PKCE, diagnóstico, transporte Forms API y sincronización TEST."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import secrets
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse

import pytest

from tfg.custodia import Custodia, ErrorCustodia, config as cfg_mod, servicios, store
from tfg.data import forms_consent, forms_hm, google_forms_client as gfc
from tests.test_forms_manifest import (
    FORM_ID_CANDIDATO,
    FORM_ID_ORIGINAL,
    FORM_ID_TEST_REAL,
    _construir_forms_get_completo,
)


def _escribir_creds(ruta: Path) -> Path:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "installed": {
            "client_id": "1234567890-testclient.apps.googleusercontent.com",
            "project_id": "tfg-forms-test-api",
            "auth_uri": "https://accounts.google.com/o/oauth2/v2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "client_secret": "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R",
            "redirect_uris": ["http://localhost"],
        }
    }
    ruta.write_text(json.dumps(payload), encoding="utf-8")
    return ruta


def _escribir_token(
    ruta: Path,
    *,
    access_token: str = "ya29.ACCESS-SINTETICO-NO-IMPRIMIR",
    refresh_token: str | None = "1//REFRESH-SINTETICO-NO-IMPRIMIR",
    scopes: list[str] | None = None,
    expira_en_seg: int = 3600,
) -> Path:
    creds_hash = gfc.hashlib.sha256(
        b"1234567890-testclient.apps.googleusercontent.com"
    ).hexdigest()[:16]
    ahora = datetime.now(timezone.utc).replace(microsecond=0)
    payload = {
        "token_schema_version": "1.0",
        "entorno": "TEST",
        "token_type": "Bearer",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "scopes": scopes if scopes is not None else list(gfc.SCOPES_FORMS_SOLO_LECTURA),
        "client_id_sha256": creds_hash,
        "issued_at_utc": ahora.isoformat().replace("+00:00", "Z"),
        "expires_at_utc": (ahora + timedelta(seconds=expira_en_seg)).isoformat().replace("+00:00", "Z"),
    }
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(payload), encoding="utf-8")
    return ruta


def test_seguridad_rutas_y_scopes_minimos(tmp_path):
    creds = _escribir_creds(tmp_path / "oauth" / "client_secret.json")
    token = _escribir_token(tmp_path / "oauth" / "token_test.json")

    # Rechazar rutas dentro del repositorio Git
    with pytest.raises(ErrorCustodia):
        gfc.cargar_credenciales_cliente(store._ROOT / "client_secret.json")

    # Rechazar cliente web en lugar de escritorio ('installed')
    web_creds = tmp_path / "oauth" / "web.json"
    web_creds.write_text(json.dumps({"web": {"client_id": "x", "client_secret": "y"}}), encoding="utf-8")
    with pytest.raises(gfc.ErrorAutenticacionGoogle, match="escritorio"):
        gfc.cargar_credenciales_cliente(web_creds)

    # Rechazar permisos excedentes (Drive / Gmail) o incompletos
    tok_drive = _escribir_token(
        tmp_path / "oauth" / "tok_drive.json",
        scopes=[*gfc.SCOPES_FORMS_SOLO_LECTURA, "https://www.googleapis.com/auth/drive.readonly"],
    )
    diag_drive = gfc.diagnostico_credenciales(creds, tok_drive)
    assert diag_drive["token_valido"] is False and diag_drive["requiere_reautorizacion"] is True

    # Diagnóstico válido sin exponer secretos
    diag = gfc.diagnostico_credenciales(creds, token)
    assert diag["credenciales_validas"] is True and diag["token_valido"] is True
    assert diag["scopes_token"] == sorted(gfc.SCOPES_FORMS_SOLO_LECTURA)
    serializado = json.dumps(diag)
    for secreto in ("GOCSPX-SECRETO", "ya29.ACCESS", "1//REFRESH"):
        assert secreto not in serializado


def test_flujo_autorizar_pkce_state_y_caducidad_7_dias(tmp_path):
    creds = _escribir_creds(tmp_path / "oauth" / "client_secret.json")
    token = tmp_path / "oauth" / "token_nuevo.json"
    visto_post: dict = {}

    def http_oauth(method, url, headers, body, timeout):
        assert method == "POST" and url == "https://oauth2.googleapis.com/token"
        visto_post["params"] = {k: v[0] for k, v in parse_qs(body.decode("utf-8")).items()}
        return gfc.RespuestaHTTP(
            200,
            {},
            json.dumps({
                "access_token": "ya29.NUEVO-ACCESS",
                "refresh_token": "1//NUEVO-REFRESH",
                "expires_in": 3600,
                "token_type": "Bearer",
                "scope": " ".join(gfc.SCOPES_FORMS_SOLO_LECTURA),
            }).encode("utf-8"),
        )

    def callback_ok(auth_url, redirect_uri):
        qs = parse_qs(urlparse(auth_url).query)
        assert qs["code_challenge_method"] == ["S256"]
        assert qs["access_type"] == ["offline"]
        assert set(qs["scope"][0].split()) == gfc.SCOPES_SET
        return f"{redirect_uri}?code=AUTHCODE123&state={qs['state'][0]}"

    res = gfc.autorizar_escritorio(creds, token, http_fn=http_oauth, callback_url_fn=callback_ok)
    assert res["autorizado"] is True and res["tiene_refresh_token"] is True
    assert token.is_file()
    assert visto_post["params"]["grant_type"] == "authorization_code"
    assert "code_verifier" in visto_post["params"]
    assert "ya29.NUEVO-ACCESS" not in json.dumps(res)

    # Rechazar callback con state manipulado (anti-CSRF)
    with pytest.raises(gfc.ErrorAutenticacionGoogle, match="state"):
        gfc.autorizar_escritorio(
            creds,
            tmp_path / "oauth" / "otro.json",
            http_fn=http_oauth,
            callback_url_fn=lambda u, r: f"{r}?code=X&state=manipulado",
        )

    # Simular caducidad de 7 días (invalid_grant al renovar) -> mensaje claro de reautorización
    def http_invalid_grant(method, url, headers, body, timeout):
        return gfc.RespuestaHTTP(400, {}, json.dumps({"error": "invalid_grant"}).encode("utf-8"))

    with pytest.raises(gfc.ErrorAutenticacionGoogle) as exc:
        gfc.renovar_token(creds, token, http_fn=http_invalid_grant)
    assert exc.value.requiere_reautorizacion is True
    assert "7 días" in str(exc.value)


def test_bloqueo_formularios_no_autorizados_antes_de_red(tmp_path):
    creds = _escribir_creds(tmp_path / "oauth" / "client_secret.json")
    token = _escribir_token(tmp_path / "oauth" / "token.json")
    llamadas = []

    def http_prohibido(*args):
        llamadas.append(args)
        raise AssertionError("No debería efectuarse ninguna llamada HTTP para un formulario bloqueado")

    cliente = gfc.GoogleFormsClient(creds, token, http_fn=http_prohibido)
    for prohibido in (FORM_ID_CANDIDATO, FORM_ID_ORIGINAL, "1DesconocidoNoRegistrado123"):
        with pytest.raises(gfc.ErrorAutorizacionFormulario):
            cliente.obtener_formulario(prohibido)
        with pytest.raises(gfc.ErrorAutorizacionFormulario):
            cliente.descargar_todas_las_paginas(prohibido)
    assert llamadas == []


def test_reintentos_429_503_401_y_paginacion_completa(tmp_path):
    creds = _escribir_creds(tmp_path / "oauth" / "client_secret.json")
    token = _escribir_token(tmp_path / "oauth" / "token.json", expira_en_seg=3600)
    sleeps: list[float] = []
    secuencia = [
        gfc.RespuestaHTTP(401, {}, b'{"error":{"code":401}}'),
        # Refresco automático de token
        gfc.RespuestaHTTP(
            200,
            {},
            json.dumps({
                "access_token": "ya29.RENOVADO",
                "expires_in": 3600,
                "token_type": "Bearer",
                "scope": " ".join(gfc.SCOPES_FORMS_SOLO_LECTURA),
            }).encode("utf-8"),
        ),
        # Rate limit 429 con Retry-After + fallo 503 + desconexión transitoria
        gfc.RespuestaHTTP(429, {"retry-after": "2"}, b'{"error":{"code":429}}'),
        gfc.RespuestaHTTP(503, {}, b'{"error":{"code":503}}'),
        URLError("desconexion temporal"),
        # Página 1
        gfc.RespuestaHTTP(
            200,
            {},
            json.dumps({
                "responses": [{"responseId": "r1", "createTime": "2026-12-28T10:00:00Z"}],
                "nextPageToken": "p2",
            }).encode("utf-8"),
        ),
        # Página 2 (final)
        gfc.RespuestaHTTP(
            200,
            {},
            json.dumps({
                "responses": [{"responseId": "r2", "createTime": "2026-12-28T10:00:00Z"}],
            }).encode("utf-8"),
        ),
    ]
    it = iter(secuencia)

    def http_sim(method, url, headers, body, timeout):
        paso = next(it)
        if isinstance(paso, Exception):
            raise paso
        return paso

    cliente = gfc.GoogleFormsClient(
        creds,
        token,
        http_fn=http_sim,
        sleep_fn=sleeps.append,
        max_reintentos=4,
    )
    paginas = cliente.descargar_todas_las_paginas(FORM_ID_TEST_REAL)
    assert len(paginas) == 2
    assert [r["responseId"] for p in paginas for r in p["responses"]] == ["r1", "r2"]
    assert sleeps[0] == 2.0 and len(sleeps) == 3


def test_sincronizacion_completa_api_real_shaped_a_custodia_y_bloqueo_por_cambio(tmp_path, monkeypatch, capsys):
    raiz = tmp_path / "custodia_p2"
    creds = _escribir_creds(tmp_path / "oauth" / "client_secret.json")
    token = _escribir_token(tmp_path / "oauth" / "token.json")
    man_path = tmp_path / "manifiestos" / "manifiesto_test_v2.json"

    conf = cfg_mod.construir_config_desde_raiz(
        raiz,
        usar_archivo_clave=True,
        zona_horaria="Europe/Madrid",
        version_aviso_defecto="TEST-FORM-A-V1",
    )
    lote_guardado = conf.dir_lotes / "lote_sync.json"
    servicios.inicializar_custodia(conf, generar_clave=True)

    form = _construir_forms_get_completo(form_id=FORM_ID_TEST_REAL, notice_version="TEST-FORM-A-V1")
    spec = forms_hm.load_forms_spec()
    t = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(days=1)

    estado_servidor = {"form": deepcopy(form), "paginas": [], "llamadas_responses": 0}

    def http_servidor(method, url, headers, body, timeout):
        assert headers.get("Authorization", "").startswith("Bearer ")
        if url.endswith(f"/forms/{FORM_ID_TEST_REAL}"):
            return gfc.RespuestaHTTP(200, {}, json.dumps(estado_servidor["form"]).encode("utf-8"))
        if f"/forms/{FORM_ID_TEST_REAL}/responses" in url:
            estado_servidor["llamadas_responses"] += 1
            qs = parse_qs(urlparse(url).query)
            tok = (qs.get("pageToken") or [None])[0]
            idx = 0 if tok is None else int(tok)
            return gfc.RespuestaHTTP(200, {}, json.dumps(estado_servidor["paginas"][idx]).encode("utf-8"))
        raise AssertionError(f"URL inesperada: {url}")

    # 1) Congelar manifiesto v2.0 consultando forms.get autenticado
    cong = servicios.congelar_manifiesto_desde_google_test(
        creds,
        token,
        FORM_ID_TEST_REAL,
        "TEST-FORM-A-V1",
        man_path,
        http_fn=http_servidor,
    )
    assert cong["estado"] == "CONGELADO_DESDE_GOOGLE_API_TEST"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    qids = man["question_ids"]

    # 2) Diagnóstico con prueba real de lectura
    estado_servidor["paginas"] = [{"responses": []}]
    diag = servicios.diagnosticar_google_forms_test(
        creds,
        token,
        form_id=FORM_ID_TEST_REAL,
        probar_lectura=True,
        http_fn=http_servidor,
    )
    assert diag["prueba_lectura"]["conexion_ok"] is True
    assert diag["prueba_lectura"]["preguntas_detectadas"] == 80

    # 3) Preparar pareja ficticia en custodia y simular dos páginas (misma marca temporal)
    with servicios.abrir_custodia(conf) as sesion:
        p_h = servicios.alta_participante(sesion)["person_id"]
        p_m = servicios.alta_participante(sesion)["person_id"]
        with monkeypatch.context() as mp:
            mp.setattr(store, "_utc", lambda fecha: int(t.timestamp()) - 600)
            ep = servicios.registrar_episodio(sesion, p_h, p_m)
        cs = ep["invitaciones_emitidas"]

        def _resp(rol: str) -> dict:
            fila = {
                "participacion": forms_consent.YES,
                "consentimiento": forms_consent.CONSENT_TEXT,
                "mayor_ahora": "Sí",
                "mayor_inicio": "Sí",
                "desde_espana": "Sí",
                "referencia_confirmada": "Sí, puedo identificarla y es mi primera respuesta",
                "codigo": cs[rol],
                "inicio_declarado": (t.date() - timedelta(days=400)).isoformat(),
                "minimo_3m": "Sí",
                "estado_declarado": "Seguimos juntos",
                "edad": "29",
                "situacion_laboral": "Estudiaba sin trabajar",
                "distancia_declarada": "Desde 20 km hasta menos de 50 km",
                "filtro_intereses": "Ninguno de la lista",
                "valoracion_general": "Sí, puedo valorarla en su conjunto",
                "respuesta_propia": "Sí, he respondido de forma individual",
            }
            for item in spec.ras_spec["items"]:
                fila[item["campo"]] = item["opciones"]["4"]
            answers = {
                qids[k]: {"questionId": qids[k], "textAnswers": {"answers": [{"value": v}]}}
                for k, v in fila.items()
            }
            stamp = t.isoformat().replace("+00:00", "Z")
            return {
                "responseId": f"api-resp-{rol}",
                "createTime": stamp,
                "lastSubmittedTime": stamp,
                "answers": answers,
            }

        estado_servidor["paginas"] = [
            {"responses": [_resp("H")], "nextPageToken": "1"},
            {"responses": [_resp("M")]},
        ]

        # Primera sincronización completa -> 2 altas, 1 par concordante, 0 impresiones
        s1 = servicios.sincronizar_google_forms_test(
            sesion,
            conf,
            creds,
            token,
            man_path,
            guardar_lote=lote_guardado,
            http_fn=http_servidor,
        )
        assert s1["sincronizacion_ok"] is True
        assert s1["num_paginas_descargadas"] == 2
        assert s1["resumen"]["altas"] == 2 and s1["resumen"]["pares_concordantes"] == 1
        assert lote_guardado.is_file()
        assert not any(capsys.readouterr())
        for secreto in (*cs.values(), "ya29.ACCESS", "GOCSPX-SECRETO"):
            assert secreto not in json.dumps(s1)

        # Segunda sincronización (lectura completa repetida) -> idempotente (2 repetidas, 0 altas)
        s2 = servicios.sincronizar_google_forms_test(
            sesion,
            conf,
            creds,
            token,
            man_path,
            http_fn=http_servidor,
        )
        assert s2["resumen"]["repetidas"] == 2 and s2["resumen"]["altas"] == 0

        # Alterar una escala en Google Forms -> bloqueo ANTES de consultar /responses
        llamadas_antes = estado_servidor["llamadas_responses"]
        item_ras = next(
            it for it in estado_servidor["form"]["items"]
            if "questionItem" in it and it["questionItem"]["question"]["questionId"] == "qid_a73"
        )
        item_ras["questionItem"]["question"]["choiceQuestion"]["options"][0]["value"] = "1 · Alterado"
        with pytest.raises(ErrorCustodia, match="bloqueada"):
            servicios.sincronizar_google_forms_test(
                sesion,
                conf,
                creds,
                token,
                man_path,
                http_fn=http_servidor,
            )
        assert estado_servidor["llamadas_responses"] == llamadas_antes

        # P3-C.1: el comando de verificación usa el cliente OAuth real de solo lectura,
        # con paginación simulada HTTP (nunca una consulta a Google de verdad).
        from dataclasses import replace
        from tfg.custodia import ciclo_vida
        estado_servidor["form"] = deepcopy(form)
        conf_google = replace(conf, google_form_id=FORM_ID_TEST_REAL,
                             google_ruta_credenciales=creds, google_ruta_token=token,
                             google_ruta_manifiesto=man_path)
        wid = servicios.registrar_solicitud_retirada_p3c(sesion, p_h,
            episodio=ep["relationship_id"], config=conf_google, confirmada=True)["withdrawal_id"]
        kwargs = dict(responsable="CUSTODIO_TFG", evidencia_manual="Actuacion manual simulada en entorno de ensayo",
                      confirmada=True, http_fn=http_servidor,
                      copias_remotas_verificadas={k: True for k in ciclo_vida.COPIAS_REMOTAS_GOOGLE_CHECKLIST})
        with pytest.raises(ErrorCustodia, match="siguen presentes"):
            servicios.verificar_retirada_google_p3c1(sesion, conf_google, wid, **kwargs)
        estado_servidor["paginas"] = [{"responses": [], "nextPageToken": "1"}, {"responses": []}]
        anterior = estado_servidor["llamadas_responses"]
        ver = servicios.verificar_retirada_google_p3c1(sesion, conf_google, wid, **kwargs)
        assert estado_servidor["llamadas_responses"] == anterior + 2
        assert ver["estado_destino"] == "VERIFICADO" and ver["ausentes_en_forms_verificadas"] == 2
        assert ver["estado_retirada"]["destinos"]["RECEPCION_GOOGLE"]["estado"] == "VERIFICADO"
