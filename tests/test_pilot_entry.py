"""Ficticios sin respuestas psicológicas ni identificadores reales."""
from unittest import TestCase
from tools.check_pilot_entry import review_entries, issue_code, resolve


class TestEntry(TestCase):
    def setUp(self):
        self.a = dict(response_id="test1", person_id="a", relationship_id="p",
                      consentimiento=True, vigente_consentimiento=True, mayor_ahora=True,
                      mayor_inicio=True, desde_espana=True, minimo_3m=True,
                      referencia_confirmada=True, estado_declarado="vigente",
                      inicio_declarado="2025-08-31", dia_local="2025-12-01",
                      version_formulario="prueba", version_consentimiento="v")
        self.b = dict(self.a, response_id="test2", person_id="b")

    def test_partial(self):
        self.assertEqual(review_entries([self.a]), ["falta_otra_respuesta"])
        self.assertEqual(review_entries([self.a, self.b]), ["entrada_concordante"] * 2)

    def test_no_pair(self):
        for key, value in (("person_id", "a"), ("response_id", "test1"), ("consentimiento", False),
                           ("vigente_consentimiento", False), ("mayor_ahora", False),
                           ("mayor_inicio", False), ("desde_espana", False), ("dia_local", "2025-11-29"),
                           ("estado_declarado", "finalizada"), ("inicio_declarado", "2025-08-32"),
                           ("referencia_confirmada", None), ("inicio_declarado", "2025-07"),
                           ("version_formulario", None), ("dia_local", None), ("person_id", None)):
            with self.subTest(key=key):
                self.assertNotIn("entrada_concordante", review_entries([self.a, dict(self.b, **{key:value})]))

    def test_pair_and_person_duplicates(self):
        other = [dict(x, relationship_id="otro", response_id=x["response_id"]+"x")
                 for x in (self.b, self.a)]
        self.assertEqual(review_entries([self.a, self.b]+other), ["revisar_duplicado"]*4)
        other[0]["person_id"] = "c"
        self.assertEqual(review_entries([self.a, self.b]+other), ["entrada_concordante"]*4)
        self.assertEqual(review_entries([self.a, self.b, self.a]), ["revisar_duplicado"]*3)

    def test_breakup(self):
        a,b = [dict(x, estado_declarado="finalizada", inicio_declarado="2024-08",
                    fin_declarado="2024-12-01", maximo_12m=True)
               for x in (self.a,self.b)]
        self.assertEqual(review_entries([a,b]), ["entrada_concordante"]*2)
        for changes in (dict(dia_local="2025-12-02"), dict(fin_declarado="2025-01"),
                        dict(maximo_12m=False), dict(inicio_declarado="2024")):
            self.assertNotIn("entrada_concordante", review_entries([a,dict(b,**changes)]))

    def test_code(self):
        first = issue_code({})
        second = issue_code({first})
        registry = {first: ("p1","rel"), second: ("p2","rel")}
        a = resolve(dict(self.a, codigo=first), registry)
        b = resolve(dict(self.b, codigo=second), registry)
        self.assertNotIn("codigo", a)
        self.assertEqual(a["person_id"], "p1")
        self.assertEqual(review_entries([a,b]), ["entrada_concordante"]*2)
        for code in (None, "nombre", issue_code(registry)):
            self.assertNotIn("person_id", resolve(dict(self.a, codigo=code),registry))
        self.assertNotIn("person_id", resolve(dict(self.a,codigo=first,consentimiento=False),registry))

