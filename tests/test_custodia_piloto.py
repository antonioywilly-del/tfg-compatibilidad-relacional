"""Ensayos con una base efímera independiente por caso."""
from sqlite3 import IntegrityError
from unittest import TestCase
from unittest.mock import patch

from tools.custodia_piloto import CustodiaPiloto, CODE, PERSONAL, issue_code, personal_code


class TestCustodia(TestCase):
    def setUp(self):
        self.c = CustodiaPiloto()
        self.db = self.c.db
        self.addCleanup(self.db.close)
        self.pa = self.c.alta()
        self.a, self.b, self.d = map(self.c.reconocer, (self.pa, self.c.alta(), self.c.alta()))
        self.r, self.inv = self.c.nueva_relacion(self.a, self.b)

    def send(self, code, number, consent=True):
        self.c.registrar_envio(code, dict(
            consentimiento=consent, response_id=f"ficticio-{number}",
            fecha_respuesta="2026-12-14T09:00:00Z", version_consentimiento="ensayo"), "test")

    def status(self, rel):
        return self.db.execute("SELECT estado FROM control_par WHERE relationship_id=?", (rel,)).fetchone()[0]

    def test_format_and_storage(self):
        self.assertTrue(PERSONAL.fullmatch(self.pa))
        self.assertFalse(CODE.fullmatch(self.pa))
        for code in self.inv.values():
            self.assertTrue(CODE.fullmatch(code))
            self.assertFalse(PERSONAL.fullmatch(code))
        self.send(self.inv[self.a], 1)
        dump = " ".join(self.db.iterdump())
        for code in (self.pa, *self.inv.values()):
            self.assertNotIn(code, dump)
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_multiple_pairs(self):
        person = self.c.reconocer(self.pa)
        self.assertEqual(person, self.a)
        r2, other = self.c.nueva_relacion(person, self.d)
        self.assertNotEqual(self.r, r2)
        self.assertNotEqual(other[person], self.inv[person])
        self.assertEqual(self.status(self.r), "sin_envios")
        self.send(self.inv[self.a], 1)
        self.assertEqual(self.status(self.r), "falta_un_envio")
        self.send(self.inv[self.b], 2)
        self.assertEqual(self.status(self.r), "dos_envios")
        self.assertEqual(set(self.db.execute("SELECT * FROM enlace_revision")),
                         {("ficticio-1", self.a, self.r), ("ficticio-2", self.b, self.r)})

    def test_duplicate_pair_or_third_member(self):
        for other in (self.a, self.b):
            with self.assertRaises(IntegrityError):
                self.c.nueva_relacion(other, self.a)
        with self.assertRaises(IntegrityError), self.db:
            self.c._emitir(self.d, self.r)
        with self.assertRaises(IntegrityError), self.db:
            self.c._emitir(self.a, self.r)
        self.assertEqual(self.db.execute("SELECT count(*) FROM invitaciones").fetchone()[0], 2)

    def test_collisions_and_atomicity(self):
        new = personal_code()
        with patch("tools.custodia_piloto.personal_code", side_effect=[self.pa, new]):
            self.assertEqual(self.c.alta(), new)
        # La primera invitación queda reservada y la segunda agota los reintentos.
        with patch("tools.custodia_piloto.issue_code",
                   side_effect=[issue_code(())] + [self.inv[self.a]] * 8):
            with self.assertRaises(RuntimeError):
                self.c.nueva_relacion(self.a, self.d)
        self.assertEqual(self.db.execute("SELECT count(*) FROM relaciones").fetchone()[0], 1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM invitaciones").fetchone()[0], 2)
        with patch("tools.custodia_piloto.issue_code",
                   side_effect=[self.inv[self.a], issue_code(()), issue_code(())]):
            self.c.nueva_relacion(self.a, self.d)

    def test_resubmission(self):
        self.send(self.inv[self.a], 1)
        self.send(self.inv[self.b], 2)
        with self.assertRaises(IntegrityError):
            self.send(self.inv[self.b], 2)
        self.send(self.inv[self.a], 3)
        self.assertEqual(self.status(self.r), "revisar")
        self.assertEqual(list(self.db.execute("SELECT * FROM enlace_revision")), [])

    def test_invalid_or_revoked(self):
        with self.assertRaises(ValueError):
            self.send(self.inv[self.a], 1, False)
        with self.assertRaises(ValueError):
            self.send(self.pa, 2)
        with self.assertRaises(ValueError):
            self.c.reconocer(personal_code())
        with self.assertRaises(IntegrityError):
            self.send(issue_code(()), 3)
        with self.db:
            self.db.execute("UPDATE invitaciones SET revocada_utc=CURRENT_TIMESTAMP")
        with self.assertRaises(IntegrityError):
            self.send(self.inv[self.a], 4)
        self.assertEqual(self.status(self.r), "sin_envios")

    def test_withdrawal(self):
        r2, _ = self.c.nueva_relacion(self.a, self.d)
        self.send(self.inv[self.b], 1)
        self.send(self.inv[self.a], 2)
        with self.assertRaises(IntegrityError):
            self.c.registrar_retirada_verificada(self.d, self.r)
        self.c.registrar_retirada_verificada(self.a, self.r)
        self.assertEqual(self.status(self.r), "retirada")
        self.assertEqual(self.status(r2), "sin_envios")
        self.assertEqual(list(self.db.execute("SELECT * FROM enlace_revision")), [])
        with self.assertRaises(IntegrityError):
            self.send(self.inv[self.b], 3)
        self.c.registrar_retirada_verificada(self.a)
        self.assertEqual(self.status(r2), "retirada")
        with self.assertRaises(IntegrityError):
            self.c.nueva_relacion(self.a, self.c.reconocer(self.c.alta()))

