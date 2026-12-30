"""Cliente autenticado de solo lectura para Google Forms API v1 en entorno TEST (P2.04 + P2.05).

Arquitectura y salvaguardas:
- OAuth 2.0 nativo para aplicación de escritorio (RFC 8252 loopback `http://127.0.0.1:<puerto>`
  + PKCE S256 + `state` anti-CSRF), usando exclusivamente la biblioteca estándar de Python.
- Permisos mínimos estrictos de solo lectura:
    * https://www.googleapis.com/auth/forms.body.readonly
    * https://www.googleapis.com/auth/forms.responses.readonly
  (Prohibidos permisos de Google Drive, Gmail o escritura en Forms.)
- Credenciales OAuth (`client_secret*.json`) y token (`token_*.json`) obligatoriamente fuera
  del repositorio Git y fuera de OneDrive (`validar_ruta_externa_segura`, permisos `0o600`).
- Doble barrera de autorización de formularios: antes de emitir CUALQUIER petición HTTP a Google,
  valida el `form_id` contra `configs/forms_test_registry.json` (bloquea candidato definitivo,
  original pausado y cualquier formulario no autorizado en TEST).
- Manejo explícito de caducidad de 7 días en apps OAuth en estado Testing (`invalid_grant` ->
  `ErrorAutenticacionGoogle(requiere_reautorizacion=True)` sin alterar custodia ni informes).
- Reintentos con espera exponencial ante HTTP 429 / 5xx y desconexiones transitorias.
- Adaptador directo hacia `recepcion.recibir_test()` sin reescribir `forms_api.py` ni imprimir
  respuestas, códigos ni tokens en consola.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import random
import secrets
import ssl
import time
from typing import Any, Callable, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlencode, urlparse
from urllib.request import Request, urlopen
import webbrowser

from tfg.custodia.config import (
    escribir_archivo_privado,
    validar_ruta_externa_segura,
)
from . import forms_manifest

SCOPES_FORMS_SOLO_LECTURA: tuple[str, ...] = (
    "https://www.googleapis.com/auth/forms.body.readonly",
    "https://www.googleapis.com/auth/forms.responses.readonly",
)
SCOPES_SET = frozenset(SCOPES_FORMS_SOLO_LECTURA)
FORMS_API_BASE = "https://forms.googleapis.com/v1"
DEFAULT_AUTH_URI = "https://accounts.google.com/o/oauth2/v2/auth"
DEFAULT_TOKEN_URI = "https://oauth2.googleapis.com/token"
HTTP_REINTENTABLES = frozenset({429, 500, 502, 503, 504})
MAX_PAGINAS_RESPUESTAS = 10_000


class ErrorGoogleForms(Exception):
    """Error sanitizado del cliente de Google Forms (sin exponer tokens ni respuestas)."""


class ErrorAutenticacionGoogle(ErrorGoogleForms):
    """Error de credenciales/OAuth. `requiere_reautorizacion=True` señala caducidad/revocación."""

    def __init__(self, mensaje: str, *, requiere_reautorizacion: bool = False) -> None:
        super().__init__(mensaje)
        self.requiere_reautorizacion = requiere_reautorizacion


class ErrorAutorizacionFormulario(ErrorGoogleForms):
    """El formId solicitado está bloqueado o no autorizado en el registro TEST."""


class ErrorRedGoogle(ErrorGoogleForms):
    """Error transitorio de red, timeout o límite de peticiones (descarga incompleta)."""


@dataclass(frozen=True, repr=False)
class CredencialesClienteOAuth:
    client_id: str
    client_secret: str
    auth_uri: str
    token_uri: str
    project_id: str | None = None


@dataclass(frozen=True)
class RespuestaHTTP:
    status: int
    headers: dict[str, str]
    body: bytes


HttpTransport = Callable[[str, str, dict[str, str], bytes | None, float], RespuestaHTTP]


def _default_http_transport(
    method: str,
    url: str,
    headers: dict[str, str],
    body: bytes | None,
    timeout: float,
) -> RespuestaHTTP:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ErrorGoogleForms("Solo se permiten conexiones HTTPS hacia los servicios oficiales de Google.")
    req = Request(url, data=body, headers=headers, method=method)
    ctx = ssl.create_default_context()
    try:
        with urlopen(req, timeout=timeout, context=ctx) as resp:
            return RespuestaHTTP(
                status=int(resp.status),
                headers={k.lower(): v for k, v in resp.headers.items()},
                body=resp.read(),
            )
    except HTTPError as err:
        raw = err.read() if err.fp is not None else b""
        return RespuestaHTTP(
            status=int(err.code),
            headers={k.lower(): v for k, v in err.headers.items()} if err.headers else {},
            body=raw,
        )


def _ahora_utc() -> datetime:
    return datetime.now(timezone.utc)


def _b64url(datos: bytes) -> str:
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode("ascii")


def _validar_url_google_https(url: str, campo: str) -> str:
    parsed = urlparse(url)
    hosts_validos = ("accounts.google.com", "oauth2.googleapis.com", "www.googleapis.com")
    if parsed.scheme != "https" or parsed.hostname not in hosts_validos:
        raise ErrorAutenticacionGoogle(f"Endpoint OAuth no reconocido en {campo}.")
    return url


def cargar_credenciales_cliente(ruta_credenciales: str | Path) -> CredencialesClienteOAuth:
    """Lee y valida un JSON OAuth de aplicación de escritorio (`installed`) fuera de Git/OneDrive."""
    ruta = validar_ruta_externa_segura(ruta_credenciales, es_directorio=False)
    if not ruta.is_file():
        raise ErrorAutenticacionGoogle("No existe el archivo de credenciales OAuth de escritorio indicado.")
    try:
        from tfg.custodia import ntfs
        ntfs.exigir(ruta.parent, escritura=False)
        ntfs.exigir(ruta, escritura=False)
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorAutenticacionGoogle("El archivo de credenciales OAuth no contiene JSON válido.") from None
    if not isinstance(datos, dict) or "installed" not in datos or not isinstance(datos["installed"], dict):
        raise ErrorAutenticacionGoogle(
            "El archivo de credenciales debe corresponder a un cliente OAuth de aplicación de escritorio ('installed')."
        )
    inst = datos["installed"]
    client_id = inst.get("client_id")
    client_secret = inst.get("client_secret")
    if not isinstance(client_id, str) or not client_id.strip():
        raise ErrorAutenticacionGoogle("Falta client_id en las credenciales OAuth.")
    if not isinstance(client_secret, str) or not client_secret.strip():
        raise ErrorAutenticacionGoogle("Falta client_secret en las credenciales OAuth.")
    auth_uri = _validar_url_google_https(str(inst.get("auth_uri") or DEFAULT_AUTH_URI), "auth_uri")
    token_uri = _validar_url_google_https(str(inst.get("token_uri") or DEFAULT_TOKEN_URI), "token_uri")
    project_id = inst.get("project_id")
    return CredencialesClienteOAuth(
        client_id=client_id.strip(),
        client_secret=client_secret.strip(),
        auth_uri=auth_uri,
        token_uri=token_uri,
        project_id=str(project_id).strip() if isinstance(project_id, str) and project_id.strip() else None,
    )


def _validar_scopes_token(scopes_raw: Any) -> list[str]:
    if isinstance(scopes_raw, str):
        scopes = [s for s in scopes_raw.split() if s]
    elif isinstance(scopes_raw, list) and all(isinstance(s, str) for s in scopes_raw):
        scopes = [s.strip() for s in scopes_raw if s.strip()]
    else:
        raise ErrorAutenticacionGoogle("Formato de scopes inválido en el token OAuth.", requiere_reautorizacion=True)
    conjunto = set(scopes)
    faltantes = SCOPES_SET - conjunto
    excedentes = conjunto - SCOPES_SET
    if faltantes:
        raise ErrorAutenticacionGoogle(
            "El token no tiene concedidos los dos permisos mínimos de solo lectura de Google Forms.",
            requiere_reautorizacion=True,
        )
    if excedentes:
        raise ErrorAutenticacionGoogle(
            "El token contiene permisos excedentes no autorizados (solo se permiten forms.body.readonly "
            "y forms.responses.readonly).",
            requiere_reautorizacion=True,
        )
    return sorted(conjunto)


def _validar_entorno_oauth_operativo(entorno: str) -> str:
    ent = str(entorno or "").strip().upper()
    if ent not in ("TEST", "PREPRODUCCION"):
        raise ErrorAutenticacionGoogle(
            "Acceso OAuth a Google Forms bloqueado para este entorno: solo se admite TEST o PREPRODUCCION "
            "(PRODUCCION permanece deshabilitado).",
            requiere_reautorizacion=False,
        )
    return ent


def _cargar_token_crudo(ruta_token: str | Path, *, entorno_esperado: str | None = None) -> dict[str, Any]:
    ruta = validar_ruta_externa_segura(ruta_token, es_directorio=False)
    if not ruta.is_file():
        raise ErrorAutenticacionGoogle(
            "No existe un token OAuth guardado. Ejecute primero la autorización con Google.",
            requiere_reautorizacion=True,
        )
    try:
        from tfg.custodia import ntfs
        ntfs.exigir(ruta.parent, escritura=False)
        ntfs.exigir(ruta, escritura=False)
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorAutenticacionGoogle(
            "El archivo de token OAuth está dañado o ilegible; vuelva a autorizar.",
            requiere_reautorizacion=True,
        ) from None
    if not isinstance(datos, dict) or not isinstance(datos.get("access_token"), str) or not datos["access_token"].strip():
        raise ErrorAutenticacionGoogle(
            "El archivo de token OAuth carece de access_token válido; vuelva a autorizar.",
            requiere_reautorizacion=True,
        )
    _validar_scopes_token(datos.get("scopes"))
    if entorno_esperado is not None:
        ent_esp = str(entorno_esperado).strip().upper()
        ent_tok = str(datos.get("entorno") or "").strip().upper()
        if ent_tok != ent_esp:
            raise ErrorAutenticacionGoogle(
                f"Aislamiento de entornos: el token OAuth pertenece a '{ent_tok or 'DESCONOCIDO'}' "
                f"y no puede reutilizarse en '{ent_esp}'.",
                requiere_reautorizacion=True,
            )
    return datos


def _guardar_token_seguro(ruta_token: str | Path, payload: Mapping[str, Any]) -> Path:
    contenido = json.dumps(dict(payload), ensure_ascii=False, indent=2) + "\n"
    return escribir_archivo_privado(ruta_token, contenido, sobrescribir=True)


def _parsear_error_oauth(body: bytes) -> tuple[str | None, str | None]:
    try:
        data = json.loads(body.decode("utf-8", errors="replace"))
        if isinstance(data, dict):
            err = data.get("error")
            desc = data.get("error_description")
            if isinstance(err, dict):
                return str(err.get("status") or err.get("code") or ""), str(err.get("message") or "")
            return (str(err) if err is not None else None), (str(desc) if desc is not None else None)
    except json.JSONDecodeError:
        pass
    return None, None


def _intercambiar_token_oauth(
    creds: CredencialesClienteOAuth,
    params: dict[str, str],
    *,
    http_fn: HttpTransport = _default_http_transport,
    timeout: float = 20.0,
) -> dict[str, Any]:
    body = urlencode(params).encode("utf-8")
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
    }
    try:
        resp = http_fn("POST", creds.token_uri, headers, body, timeout)
    except (URLError, TimeoutError, OSError):
        raise ErrorGoogleForms("No se pudo conectar con el servidor OAuth de Google.") from None

    if resp.status != 200:
        err_code, _ = _parsear_error_oauth(resp.body)
        if err_code in ("invalid_grant", "unauthorized_client", "invalid_token"):
            raise ErrorAutenticacionGoogle(
                "El token OAuth ha caducado o fue revocado (en apps en estado Testing caduca a los 7 días). "
                "Vuelva a autorizar sin pérdida de datos con 'gestor google autorizar'.",
                requiere_reautorizacion=True,
            )
        raise ErrorAutenticacionGoogle(
            f"Google OAuth rechazó la solicitud de token (HTTP {resp.status}, código={err_code or 'desconocido'}).",
            requiere_reautorizacion=(resp.status in (400, 401)),
        )

    try:
        data = json.loads(resp.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ErrorAutenticacionGoogle("Respuesta mal formada del servidor OAuth de Google.") from None
    if not isinstance(data, dict) or not isinstance(data.get("access_token"), str):
        raise ErrorAutenticacionGoogle("Google OAuth no devolvió un access_token válido.")
    return data


def _construir_registro_token(
    creds: CredencialesClienteOAuth,
    oauth_resp: Mapping[str, Any],
    *,
    entorno: str = "TEST",
    refresh_token_previo: str | None = None,
    ahora: datetime | None = None,
) -> dict[str, Any]:
    ent = _validar_entorno_oauth_operativo(entorno)
    instante = ahora or _ahora_utc()
    scopes = _validar_scopes_token(oauth_resp.get("scope") or list(SCOPES_FORMS_SOLO_LECTURA))
    expires_in = int(oauth_resp.get("expires_in", 3600))
    expira = instante + timedelta(seconds=max(60, expires_in))
    refresh = oauth_resp.get("refresh_token") or refresh_token_previo
    return {
        "token_schema_version": "1.0",
        "entorno": ent,
        "token_type": str(oauth_resp.get("token_type") or "Bearer"),
        "access_token": str(oauth_resp["access_token"]),
        "refresh_token": str(refresh) if isinstance(refresh, str) and refresh.strip() else None,
        "scopes": scopes,
        "client_id_sha256": hashlib.sha256(creds.client_id.encode("utf-8")).hexdigest()[:16],
        "issued_at_utc": instante.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "expires_at_utc": expira.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }


def autorizar_escritorio(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    *,
    entorno: str = "TEST",
    abrir_navegador: bool = True,
    timeout_segundos: float = 180.0,
    http_fn: HttpTransport = _default_http_transport,
    callback_url_fn: Callable[[str, str], str] | None = None,
) -> dict[str, Any]:
    """Ejecuta OAuth 2.0 nativo de escritorio (loopback + PKCE S256) con scopes mínimos de Forms."""
    ent = _validar_entorno_oauth_operativo(entorno)
    creds = cargar_credenciales_cliente(ruta_credenciales)
    ruta_tok = validar_ruta_externa_segura(ruta_token, es_directorio=False)

    code_verifier = _b64url(secrets.token_bytes(48))
    code_challenge = _b64url(hashlib.sha256(code_verifier.encode("ascii")).digest())
    state = _b64url(secrets.token_bytes(24))

    capturado: dict[str, str | None] = {"code": None, "state": None, "error": None}

    if callback_url_fn is not None:
        redirect_uri = "http://127.0.0.1:0"
        auth_url = creds.auth_uri + "?" + urlencode({
            "client_id": creds.client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(SCOPES_FORMS_SOLO_LECTURA),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        })
        returned_url = callback_url_fn(auth_url, redirect_uri)
        qs = parse_qs(urlparse(returned_url).query)
        capturado["code"] = (qs.get("code") or [None])[0]
        capturado["state"] = (qs.get("state") or [None])[0]
        capturado["error"] = (qs.get("error") or [None])[0]
    else:
        class _Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                qs = parse_qs(urlparse(self.path).query)
                capturado["code"] = (qs.get("code") or [None])[0]
                capturado["state"] = (qs.get("state") or [None])[0]
                capturado["error"] = (qs.get("error") or [None])[0]
                ok = bool(capturado["code"]) and not capturado["error"]
                html = (
                    "<html><body style='font-family:sans-serif;padding:24px'>"
                    "<h2>Autorizacion completada</h2>"
                    "<p>Puedes cerrar esta pestana y volver a la consola del gestor TFG TEST.</p>"
                    "</body></html>"
                    if ok else
                    "<html><body style='font-family:sans-serif;padding:24px'>"
                    "<h2>Autorizacion no completada</h2>"
                    "<p>Puedes cerrar esta pestana y revisar el mensaje en la consola.</p>"
                    "</body></html>"
                )
                self.send_response(200 if ok else 400)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))

            def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                # Nunca imprimir parámetros OAuth ni códigos en stderr.
                return

        servidor = HTTPServer(("127.0.0.1", 0), _Handler)
        servidor.timeout = timeout_segundos
        try:
            puerto = servidor.server_address[1]
            redirect_uri = f"http://127.0.0.1:{puerto}"
            auth_url = creds.auth_uri + "?" + urlencode({
                "client_id": creds.client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": " ".join(SCOPES_FORMS_SOLO_LECTURA),
                "access_type": "offline",
                "prompt": "consent",
                "state": state,
                "code_challenge": code_challenge,
                "code_challenge_method": "S256",
            })
            if abrir_navegador:
                webbrowser.open(auth_url, new=1, autoraise=True)
            else:
                print(f"Abra esta URL en su navegador para autorizar acceso de solo lectura:\n{auth_url}")
            servidor.handle_request()
        finally:
            servidor.server_close()

    if capturado["error"]:
        raise ErrorAutenticacionGoogle(
            f"Autorización denegada o cancelada por Google ({capturado['error']}).",
            requiere_reautorizacion=True,
        )
    if not capturado["code"] or not secrets.compare_digest(str(capturado["state"] or ""), state):
        raise ErrorAutenticacionGoogle(
            "No se recibió un código OAuth válido o falló la comprobación anti-CSRF (state).",
            requiere_reautorizacion=True,
        )

    oauth_resp = _intercambiar_token_oauth(
        creds,
        {
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "code": str(capturado["code"]),
            "code_verifier": code_verifier,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
        },
        http_fn=http_fn,
    )
    registro = _construir_registro_token(creds, oauth_resp, entorno=ent)
    guardado = _guardar_token_seguro(ruta_tok, registro)
    return {
        "autorizado": True,
        "entorno": ent,
        "token_path": str(guardado),
        "scopes": registro["scopes"],
        "tiene_refresh_token": bool(registro["refresh_token"]),
        "expires_at_utc": registro["expires_at_utc"],
        "aviso_testing_7d": (
            "Si la pantalla OAuth de Google Cloud está en estado 'Testing', el refresh_token "
            "caduca normalmente a los 7 días; reautorice con 'gestor google autorizar' sin perder estado."
        ),
    }


def renovar_token(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    *,
    entorno: str = "TEST",
    http_fn: HttpTransport = _default_http_transport,
    ahora: datetime | None = None,
) -> dict[str, Any]:
    """Renueva el access_token usando el refresh_token guardado y actualiza el archivo privado."""
    ent = _validar_entorno_oauth_operativo(entorno)
    creds = cargar_credenciales_cliente(ruta_credenciales)
    actual = _cargar_token_crudo(ruta_token, entorno_esperado=ent)
    refresh = actual.get("refresh_token")
    if not isinstance(refresh, str) or not refresh.strip():
        raise ErrorAutenticacionGoogle(
            "El token guardado no dispone de refresh_token. Ejecute 'gestor google autorizar'.",
            requiere_reautorizacion=True,
        )
    oauth_resp = _intercambiar_token_oauth(
        creds,
        {
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "refresh_token": refresh.strip(),
            "grant_type": "refresh_token",
        },
        http_fn=http_fn,
    )
    nuevo = _construir_registro_token(
        creds,
        oauth_resp,
        entorno=ent,
        refresh_token_previo=refresh.strip(),
        ahora=ahora,
    )
    _guardar_token_seguro(ruta_token, nuevo)
    return nuevo


def diagnostico_credenciales(
    ruta_credenciales: str | Path,
    ruta_token: str | Path,
    *,
    entorno: str = "TEST",
    ahora: datetime | None = None,
) -> dict[str, Any]:
    """Inspecciona credenciales y token OAuth sin imprimir secretos ni realizar llamadas de red."""
    ent = str(entorno or "TEST").strip().upper()
    instante = ahora or _ahora_utc()
    resultado: dict[str, Any] = {
        "entorno": ent,
        "scopes_requeridos": list(SCOPES_FORMS_SOLO_LECTURA),
        "credenciales_validas": False,
        "token_presente": False,
        "token_valido": False,
        "requiere_reautorizacion": False,
        "necesita_renovacion": False,
        "advertencias": [],
    }
    try:
        ruta_c = validar_ruta_externa_segura(ruta_credenciales, es_directorio=False)
        creds = cargar_credenciales_cliente(ruta_c)
        resultado["credenciales_validas"] = True
        resultado["ruta_credenciales"] = str(ruta_c)
        resultado["project_id"] = creds.project_id
        resultado["client_id_sha256"] = hashlib.sha256(creds.client_id.encode("utf-8")).hexdigest()[:16]
    except Exception as err:
        resultado["requiere_reautorizacion"] = True
        resultado["advertencias"].append(str(err))
        return resultado

    try:
        ruta_t = validar_ruta_externa_segura(ruta_token, es_directorio=False)
        resultado["ruta_token"] = str(ruta_t)
        resultado["token_presente"] = ruta_t.is_file()
        tok = _cargar_token_crudo(ruta_t, entorno_esperado=ent)
        resultado["scopes_token"] = tok["scopes"]
        resultado["tiene_refresh_token"] = bool(tok.get("refresh_token"))
        resultado["issued_at_utc"] = tok.get("issued_at_utc")
        resultado["expires_at_utc"] = tok.get("expires_at_utc")
        if tok.get("client_id_sha256") and tok["client_id_sha256"] != resultado["client_id_sha256"]:
            resultado["requiere_reautorizacion"] = True
            resultado["advertencias"].append("El token pertenece a un client_id distinto al archivo de credenciales.")
            return resultado
        exp_raw = tok.get("expires_at_utc")
        expirado = True
        if isinstance(exp_raw, str):
            exp_dt = datetime.fromisoformat(exp_raw.replace("Z", "+00:00"))
            expirado = exp_dt <= (instante + timedelta(seconds=60))
        resultado["access_token_expirado"] = expirado
        resultado["necesita_renovacion"] = expirado and bool(tok.get("refresh_token"))
        if expirado and not tok.get("refresh_token"):
            resultado["requiere_reautorizacion"] = True
            resultado["advertencias"].append("Access token expirado y sin refresh_token.")
        else:
            resultado["token_valido"] = True
    except ErrorAutenticacionGoogle as err:
        resultado["requiere_reautorizacion"] = err.requiere_reautorizacion
        resultado["advertencias"].append(str(err))
    except Exception as err:
        resultado["requiere_reautorizacion"] = True
        resultado["advertencias"].append(str(err))
    return resultado


class GoogleFormsClient:
    """Transporte autenticado de solo lectura para Google Forms API v1 en modo TEST (P2.05)."""

    def __init__(
        self,
        ruta_credenciales: str | Path,
        ruta_token: str | Path,
        *,
        entorno: str = "TEST",
        registry: Mapping[str, Any] | None = None,
        registry_path: str | Path | None = None,
        http_fn: HttpTransport = _default_http_transport,
        sleep_fn: Callable[[float], None] = time.sleep,
        timeout: float = 25.0,
        max_reintentos: int = 4,
        espera_base: float = 1.0,
    ) -> None:
        self._entorno = _validar_entorno_oauth_operativo(entorno)
        self._ruta_credenciales = validar_ruta_externa_segura(ruta_credenciales, es_directorio=False)
        self._ruta_token = validar_ruta_externa_segura(ruta_token, es_directorio=False)
        self._creds = cargar_credenciales_cliente(self._ruta_credenciales)
        self._registry = dict(registry) if registry is not None else None
        self._registry_path = registry_path
        self._http = http_fn
        self._sleep = sleep_fn
        self._timeout = float(timeout)
        self._max_reintentos = int(max_reintentos)
        self._espera_base = float(espera_base)

    def _autorizar_form_id(
        self,
        form_id: str,
        *,
        notice_version: str | None = None,
        timezone_str: str | None = None,
    ) -> dict[str, Any]:
        try:
            return forms_manifest.validar_form_id_entorno(
                form_id,
                entorno=self._entorno,
                notice_version=notice_version,
                timezone_str=timezone_str,
                registry=self._registry,
                registry_path=self._registry_path,
            )
        except ValueError as err:
            raise ErrorAutorizacionFormulario(str(err)) from None

    def _access_token_vigente(self, *, forzar_renovacion: bool = False) -> str:
        tok = _cargar_token_crudo(self._ruta_token, entorno_esperado=self._entorno)
        exp_raw = tok.get("expires_at_utc")
        expirado = True
        if isinstance(exp_raw, str):
            try:
                exp_dt = datetime.fromisoformat(exp_raw.replace("Z", "+00:00"))
                expirado = exp_dt <= (_ahora_utc() + timedelta(seconds=60))
            except ValueError:
                expirado = True
        if forzar_renovacion or expirado:
            tok = renovar_token(
                self._ruta_credenciales,
                self._ruta_token,
                entorno=self._entorno,
                http_fn=self._http,
            )
        return str(tok["access_token"])

    def _espera_reintento(self, intento: int, headers: Mapping[str, str]) -> float:
        retry_after = headers.get("retry-after")
        if retry_after is not None:
            try:
                seg = float(retry_after)
                if 0.0 <= seg <= 60.0:
                    return seg
            except ValueError:
                pass
        base = self._espera_base * (2 ** intento)
        jitter = random.uniform(0.0, 0.25 * base)
        return min(30.0, base + jitter)

    def _get_json(self, path: str, query: Mapping[str, Any] | None = None) -> dict[str, Any]:
        url = f"{FORMS_API_BASE}{path}"
        if query:
            url += "?" + urlencode({k: v for k, v in query.items() if v is not None and v != ""})

        renovado_en_401 = False
        for intento in range(self._max_reintentos + 1):
            token = self._access_token_vigente(forzar_renovacion=False)
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            }
            try:
                resp = self._http("GET", url, headers, None, self._timeout)
            except (URLError, TimeoutError, OSError):
                if intento < self._max_reintentos:
                    self._sleep(self._espera_reintento(intento, {}))
                    continue
                raise ErrorRedGoogle(
                    "Desconexión o tiempo de espera agotado al consultar Google Forms API."
                ) from None

            if resp.status == 200:
                try:
                    data = json.loads(resp.body.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    raise ErrorGoogleForms("Google Forms API devolvió un cuerpo JSON inválido.") from None
                if not isinstance(data, dict):
                    raise ErrorGoogleForms("Respuesta inesperada (no objeto JSON) de Google Forms API.")
                return data

            if resp.status == 401 and not renovado_en_401:
                renovado_en_401 = True
                self._access_token_vigente(forzar_renovacion=True)
                continue

            if resp.status in HTTP_REINTENTABLES and intento < self._max_reintentos:
                self._sleep(self._espera_reintento(intento, resp.headers))
                continue

            if resp.status == 401:
                raise ErrorAutenticacionGoogle(
                    "Autenticación rechazada por Google Forms API (HTTP 401). Reautorice el token.",
                    requiere_reautorizacion=True,
                )
            if resp.status == 403:
                raise ErrorGoogleForms(
                    "Acceso denegado por Google Forms API (HTTP 403). Verifique que la API esté "
                    "habilitada y que la cuenta autenticada tenga acceso de lectura al formulario TEST."
                )
            if resp.status == 404:
                raise ErrorGoogleForms(
                    "Formulario no encontrado en Google Forms API (HTTP 404). Verifique el formId."
                )
            if resp.status in HTTP_REINTENTABLES:
                raise ErrorRedGoogle(
                    f"Error temporal de Google Forms API (HTTP {resp.status}) tras {intento + 1} intento(s)."
                )
            raise ErrorGoogleForms(
                f"Error al consultar Google Forms API (HTTP {resp.status}) tras {intento + 1} intento(s)."
            )

        raise ErrorGoogleForms("No se pudo completar la petición a Google Forms API.")

    def obtener_formulario(self, form_id: str) -> dict[str, Any]:
        """Descarga `forms.get(formId)` verificando primero que el formId esté autorizado en TEST."""
        self._autorizar_form_id(form_id)
        data = self._get_json(f"/forms/{quote(form_id, safe='')}")
        if data.get("formId") != form_id:
            raise ErrorGoogleForms("Google Forms API devolvió un formId distinto al solicitado.")
        return data

    def listar_respuestas_pagina(
        self,
        *,
        formId: str,  # noqa: N803 — firma compatible 1:1 con forms_api._paginas / recibir_test
        pageSize: int = 100,  # noqa: N803
        pageToken: str | None = None,  # noqa: N803
    ) -> dict[str, Any]:
        """Descarga una página de `forms.responses.list` conservando responseId, tiempos y answers."""
        self._autorizar_form_id(formId)
        if not isinstance(pageSize, int) or not (1 <= pageSize <= 5000):
            raise ErrorGoogleForms("pageSize fuera de rango válido.")
        query: dict[str, Any] = {"pageSize": pageSize}
        if pageToken:
            query["pageToken"] = pageToken
        pagina = self._get_json(f"/forms/{quote(formId, safe='')}/responses", query)
        # Limitar estrictamente a claves reconocidas por forms_api._paginas
        salida: dict[str, Any] = {
            "formId": formId,
            "responses": pagina.get("responses", []),
        }
        if pagina.get("nextPageToken"):
            salida["nextPageToken"] = str(pagina["nextPageToken"])
        return salida

    def descargar_todas_las_paginas(
        self,
        form_id: str,
        *,
        page_size: int = 100,
    ) -> list[dict[str, Any]]:
        """Recorre todas las páginas de `forms.responses.list` (lectura completa auditable)."""
        self._autorizar_form_id(form_id)
        paginas: list[dict[str, Any]] = []
        token: str | None = None
        vistos: set[str] = set()
        for _ in range(MAX_PAGINAS_RESPUESTAS):
            pagina = self.listar_respuestas_pagina(
                formId=form_id,
                pageSize=page_size,
                pageToken=token,
            )
            paginas.append(pagina)
            siguiente = pagina.get("nextPageToken")
            if not siguiente:
                return paginas
            if siguiente in vistos:
                raise ErrorGoogleForms("Ciclo de tokens de paginación detectado en Google Forms API.")
            vistos.add(siguiente)
            token = siguiente
        raise ErrorGoogleForms("Se superó el límite máximo de páginas en Google Forms API.")

    def descargar_lote_validable_e2(
        self,
        manifest: Mapping[str, Any],
        *,
        page_size: int = 100,
    ) -> tuple[dict[str, Any], list[dict[str, Any]], forms_manifest.ResultadoVerificacion]:
        """Obtiene `forms.get`, verifica el manifiesto congelado v2.0 y descarga todas las páginas.

        Si el formulario fue modificado sin autorización, bloquea antes de descargar respuestas.
        """
        form_id = str(manifest.get("form_id") or "")
        self._autorizar_form_id(
            form_id,
            notice_version=manifest.get("notice_version"),  # type: ignore[arg-type]
            timezone_str=manifest.get("timezone"),  # type: ignore[arg-type]
        )
        formulario = self.obtener_formulario(form_id)
        verificacion = forms_manifest.verificar_formulario_contra_manifiesto(
            formulario,
            manifest,
            entorno_esperado=self._entorno,
            registry=self._registry,
            registry_path=self._registry_path,
        )
        if not verificacion.valido:
            raise ErrorGoogleForms(
                f"Recepción bloqueada: el formulario {form_id} no coincide con el manifiesto congelado "
                f"({len(verificacion.diferencias)} diferencias estructurales)."
            )
        paginas = self.descargar_todas_las_paginas(form_id, page_size=page_size)
        return formulario, paginas, verificacion

    def probar_lectura(self, form_id: str) -> dict[str, Any]:
        """Comprueba conexión autenticada de lectura (`forms.get` + primera página) sin exponer datos."""
        reg = self._autorizar_form_id(form_id)
        form = self.obtener_formulario(form_id)
        estructura = forms_manifest.normalizar_estructura_formulario(form)
        pagina = self.listar_respuestas_pagina(formId=form_id, pageSize=10)
        return {
            "conexion_ok": True,
            "entorno": self._entorno,
            "form_id": form_id,
            "alias_instancia": reg["alias"],
            "titulo_formulario": (form.get("info") or {}).get("title"),
            "preguntas_detectadas": len(estructura["questions"]),
            "secciones_detectadas": len(estructura["sections"]),
            "respuestas_en_muestra": len(pagina.get("responses", [])),
            "hay_mas_paginas": bool(pagina.get("nextPageToken")),
        }


def crear_listador_desde_paginas(form_id: str, paginas: list[dict[str, Any]]) -> Callable[..., dict[str, Any]]:
    """Convierte páginas ya descargadas en una función `listar(**params)` compatible con `recibir_test`."""
    por_token: dict[str | None, dict[str, Any]] = {}
    token: str | None = None
    for pagina in paginas:
        por_token[token] = pagina
        token = pagina.get("nextPageToken") or None

    def _listar(**params: Any) -> dict[str, Any]:
        if params.get("formId") != form_id:
            raise ErrorGoogleForms("formId inesperado durante la lectura del lote descargado.")
        return por_token[params.get("pageToken")]

    return _listar
