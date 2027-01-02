"""Contrato cerrado E0 v1. Solo se admiten solicitudes sintéticas."""
import json
import re
import secrets
from typing import Literal, Protocol
from datetime import datetime, timezone
from hashlib import sha256

from tfg.custodia.store import ErrorCustodia, _exigir, _PERSONAL
from tfg.data.forms_hm import INVITATION_CODE_RE

PERFIL = {"version": "E0-1", "entorno": "TEST", "transporte": "SIMULADO",
          "institucional": False, "formulario": "F0-TEST", "aviso": "TEST-E0-1"}
DESTINOS = ("FORMULARIO_0", "REGISTRO", "CORREO", "VERSIONES", "PAPELERA", "TEMPORALES", "COPIAS")
URL = "https://docs.google.com/forms/d/e/TEST-E0-SIMULADO/viewform"


def ahora():
    return datetime.now(timezone.utc).isoformat()


def opaco():
    return secrets.token_hex(24)


def huella(valor):
    return sha256(valor.encode()).hexdigest()


def correo(valor):
    _exigir(isinstance(valor, str) and valor.isascii() and re.fullmatch(
        r"[a-z0-9][a-z0-9_+-]{0,63}@example\.invalid", valor.lower()),
        "Destinatario TEST inválido")
    return valor.lower()


def ficticia(n):
    return dict(version="E0-1", formulario="F0-TEST", respuesta=str(n), aviso="TEST-E0-1",
                recibida="2026-12-31T12:00:00Z", conjunta=True,
                correos=[f"prueba{n}{i}" + "@" + "example.invalid" for i in (1, 2)])


def _unico(pares):
    resultado = dict(pares)
    _exigir(len(resultado) == len(pares))
    return resultado


def leer(texto):
    try:
        _exigir(isinstance(texto, str) and len(texto) <= 4096)
        d = json.loads(texto, object_pairs_hook=_unico)
        _exigir(isinstance(d, dict) and d.get("formulario") == PERFIL["formulario"])
        _exigir(re.fullmatch(r"[1-9][0-9]{0,17}", d["respuesta"]))
        origen = huella(d["formulario"] + "/" + d["respuesta"])
        return origen, huella(json.dumps(d, sort_keys=True)), d
    except Exception:
        raise ErrorCustodia("Origen o JSON no admitido") from None


def validar(d):
    try:
        _exigir(d.keys() == ficticia(1).keys() and d["conjunta"] is True)
        _exigir(all(d[k] == PERFIL[k] for k in ("version", "aviso", "formulario")))
        _exigir(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", d["recibida"]))
        _exigir(datetime.fromisoformat(d["recibida"]) <= datetime.now(timezone.utc))
        _exigir(type(d["correos"]) is list and len(d["correos"]) == 2)
        a, b = map(correo, d["correos"])
        _exigir(a != b)
        return a, b
    except Exception:
        raise ErrorCustodia("Solicitud inadmisible") from None


class Transporte(Protocol):
    """Interfaz para un mensaje individual. No habilita proveedores."""

    def enviar(self, destino: str, tipo: str, cuerpo: str) -> Literal["SIMULADO", "ERROR", "INCIERTO"]:
        ...


class Simulado:
    """Sumidero local. Cada llamada representa un mensaje individual, sin asunto dinámico."""

    def enviar(self, destino, tipo, cuerpo):
        correo(destino)
        _exigir(tipo in ("contacto", "personal", "enlace", "invitacion", "cierre"))
        _exigir(cuerpo and "@" not in cuerpo)
        if tipo == "enlace":
            _exigir(cuerpo.endswith(URL) and "?" not in cuerpo and "#" not in cuerpo)
        else:
            _exigir("://" not in cuerpo)
        if tipo in ("personal", "invitacion"):
            return self._canal_privado(destino, tipo, cuerpo)
        return self._buzon(destino, tipo, cuerpo)

    def _canal_privado(self, destino, tipo, cuerpo):
        patron = _PERSONAL if tipo == "personal" else INVITATION_CODE_RE
        _exigir(patron.fullmatch(cuerpo))
        return "SIMULADO"

    def _buzon(self, destino, tipo, cuerpo):
        _exigir(not INVITATION_CODE_RE.search(cuerpo) and not _PERSONAL.search(cuerpo))
        return "SIMULADO"
