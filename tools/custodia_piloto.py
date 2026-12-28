"""Ensayo en memoria con identidades ficticias y clave efímera. Sin conexión con Forms."""
from datetime import datetime
import hmac
from pathlib import Path
import re
import secrets
import sqlite3

from tools.check_pilot_entry import ALPHABET, CODE, issue_code

SCHEMA = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "custodia_piloto_legacy.sql"
PERSONAL = re.compile(r"P-[A-HJ-NP-Z2-9]{4}(?:-[A-HJ-NP-Z2-9]{4}){3}")


def personal_code():
    return "P-" + "-".join("".join(secrets.choice(ALPHABET) for _ in range(4))
                            for _ in range(4))


class CustodiaPiloto:
    """Solo ensayos. La base y la clave desaparecen al finalizar la sesión."""

    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(SCHEMA.read_text(encoding="utf-8"))
        self._key = secrets.token_bytes(32)

    def _fingerprint(self, code, personal=False):
        pattern = PERSONAL if personal else CODE
        if not isinstance(code, str) or not pattern.fullmatch(code):
            raise ValueError("Formato de código incorrecto")
        domain = "persona" if personal else "invitacion"
        return hmac.digest(self._key, f"{domain}:{code}".encode("ascii"), "sha256").hex()

    def alta(self):
        """Devuelve el código permanente una vez, después de reservar su huella."""
        with self.db:
            for _ in range(8):
                code = personal_code()
                inserted = self.db.execute(
                    "INSERT INTO personas(person_id, huella_personal) VALUES (?, ?) "
                    "ON CONFLICT(huella_personal) DO NOTHING",
                    (secrets.token_hex(16), self._fingerprint(code, personal=True)))
                if inserted.rowcount == 1:
                    return code
            raise RuntimeError("No se pudo reservar un código personal único")

    def reconocer(self, code):
        row = self.db.execute(
            "SELECT person_id FROM personas WHERE huella_personal = ?",
            (self._fingerprint(code, personal=True),)).fetchone()
        if row is None:
            raise ValueError("Código sin correspondencia. Revisión privada")
        return row[0]

    def _emitir(self, person_id, relationship_id):
        for _ in range(8):
            code = issue_code(())
            inserted = self.db.execute(
                "INSERT INTO invitaciones(invitation_id, relationship_id, person_id, "
                "huella_invitacion) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(huella_invitacion) DO NOTHING",
                (secrets.token_hex(16), relationship_id, person_id, self._fingerprint(code)))
            if inserted.rowcount == 1:
                return code
        raise RuntimeError("No se pudo reservar una invitación única")

    def nueva_relacion(self, first_id, second_id):
        """Recibe dos IDs ya resueltos por separado. Resultado exclusivo del custodio."""
        a, b = sorted((first_id, second_id))
        rel = secrets.token_hex(16)
        with self.db:
            self.db.execute(
                "INSERT INTO relaciones(relationship_id, person_a_id, person_b_id) VALUES (?,?,?)",
                (rel, a, b))
            invitations = {person: self._emitir(person, rel) for person in (a, b)}
        return rel, invitations

    def registrar_envio(self, code, evidence, version_formulario):
        """Solo tras verificar la evidencia mediante forms_consent. Sin respuestas de estudio."""
        if evidence.get("consentimiento") is not True:
            raise ValueError("Falta acreditar el consentimiento")
        stamp = evidence["fecha_respuesta"]
        if not isinstance(stamp, str) or datetime.fromisoformat(stamp).utcoffset() is None:
            raise ValueError("La fecha requiere zona horaria")
        with self.db:
            self.db.execute(
                "INSERT INTO envios(response_id, invitation_id, fecha_respuesta, "
                "version_formulario, version_consentimiento) "
                "VALUES (?, (SELECT invitation_id FROM invitaciones WHERE huella_invitacion=?), "
                "?, ?, ?)", (evidence["response_id"], self._fingerprint(code), stamp,
                             version_formulario, evidence["version_consentimiento"]))

    def registrar_retirada_verificada(self, person_id, relationship_id=None):
        """Bloquea el enlace local. La propagación fuera de esta base es otro paso."""
        with self.db:
            self.db.execute(
                "INSERT INTO retiradas(retirada_id, person_id, relationship_id) VALUES (?,?,?)",
                (secrets.token_hex(16), person_id, relationship_id))

