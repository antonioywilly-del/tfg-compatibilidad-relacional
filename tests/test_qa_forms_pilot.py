"""Pruebas sin Drive, sin archivo privado y sin datos personales."""
import csv
import io
import json

import pytest

from tools import qa_forms_pilot as qa


@pytest.fixture
def pair():
    base = dict.fromkeys(qa.TITLES, "")
    base.update(
        fecha_respuesta="2026/12/19 11:12:33 p. m. CET",
        participacion=qa.YES, consentimiento=qa.CONSENT_TEXT,
        referencia_confirmada="Sí, puedo identificarla y es mi primera respuesta",
        respuesta_propia="Sí, he respondido de forma individual",
        mayor_ahora="Sí", mayor_inicio="Sí", desde_espana="Sí", minimo_3m="Sí",
        estado_declarado="La relación ha terminado", inicio_declarado="2024-06",
        fin_declarado="2026-09-10", maximo_12m="Sí",
        situacion_laboral="Estudiaba sin trabajar", filtro_intereses="Ninguno de la lista",
        distancia_declarada="Desde 20 km hasta menos de 50 km",
        valoracion_general=qa.RAS["requiere_s15"])
    return [dict(base, codigo="TEST-2345-ABCD"),
            dict(base, codigo="TEST-6789-EFGH", inicio_declarado="2024-06-07")]


def test_round_trip(pair):
    pair[0].update(filtro_intereses="Sí, quiero indicar cuáles", intereses="Música;Mascotas",
                   preferencia_hijos="Quería tener hijos;Aún no lo había decidido",
                   distancia_maxima_km="No tenía un límite de distancia")
    out = qa.simulate(pair)
    assert out == qa.simulate(pair[::-1])
    a, b = out["t0_persona"]
    assert a["interes_musica"] == a["interes_mascotas"] == 1
    assert b["interes_musica"] == a["interes_cine"] == 0
    assert b["ecr12_01"] is b["sector_profesional"] is None
    assert len(a) == 71 and a["distancia_maxima_km"] == 5
    assert json.loads(a["preferencia_hijos"]) == ["si", "no_decidido"]
    assert len(out["relaciones"]) == 1 and "TEST-" not in str(out)
    assert not any(k.startswith(("ras", "fecha", "estado")) for k in a)
    assert out["Entrada"][0]["inicio_declarado"] == "2024-06"
    assert out["control_respuesta"][0]["fecha_respuesta"] == "2026-12-19T23:12:33+01:00"


@pytest.mark.parametrize("changes", [
    {"codigo": "TEST-6789-EFGH"}, {"codigo": "TEST-2222-2222"},
    {"consentimiento": ""}, {"participacion": "No, prefiero salir"},
    {"respuesta_propia": "No, no he respondido de forma individual"},
    {"respuesta_propia": ""}, {"mayor_inicio": "No"}, {"desde_espana": "No"},
    {"inicio_declarado": "2024-02-31"}, {"inicio_declarado": "2024-07"},
    {"fin_declarado": "2026-09-09"}, {"estado_declarado": "Seguimos juntos"},
    {"preferencia_edad_min": "36", "preferencia_edad_max": "21"}, {"edad": "17"},
    {"sector_profesional": "Industria"}, {"intereses": "Mascotas"},
    {"filtro_intereses": "Sí, quiero indicar cuáles"}, {"tipi_01": "4"},
    {"distancia_declarada": "150 km o más"}, {"preferencia_hijos": "Quería tener hijos;Quería tener hijos"},
    {"valoracion_general": "Prefiero no valorar la relación", "ras7_01": "2"},
])
def test_review(pair, changes):
    pair[0].update(changes)
    with pytest.raises(ValueError):
        qa.simulate(pair)


def test_current_and_omissions(pair):
    for r in pair:
        r.update(estado_declarado="Seguimos juntos", fin_declarado="", maximo_12m="",
                 filtro_intereses="No lo recuerdo", valoracion_general="Prefiero no valorar la relación")
    data = qa.simulate(pair)
    assert data["relaciones"][0]["ruptura_observada"] == 0
    assert data["t0_persona"][0]["interes_musica"] is None
    assert data["diagnostico"][0]["ras_suma_ensayo"] is None


def test_reverse_only_copy(pair):
    for item in qa.RAS["items"]:
        pair[0][item["campo"]] = item["opciones"]["1"]
    raw, total = qa.satisfaction(pair[0])
    assert total == 15 and raw["ras7_04"] == raw["ras7_07"] == 1
    pair[0]["ras7_03"] = ""
    assert qa.satisfaction(pair[0])[1] is None


def test_order_and_duplicate_headers(pair):
    cols = list(reversed(qa.TITLES))
    def encode(header):
        buf = io.StringIO()
        csv.writer(buf).writerows([header, [pair[0][key] for key in cols]])
        return buf.getvalue().encode("utf-8-sig")
    headers = [qa.TITLES[c] for c in cols]
    assert qa.parse_csv(encode(headers)) == pair[:1]
    headers[0] = headers[1]
    with pytest.raises(ValueError):
        qa.parse_csv(encode(headers))


def test_unrecognized_batch(tmp_path):
    path = tmp_path / "unrelated.csv"
    path.write_bytes(b"other")
    with pytest.raises(ValueError):
        qa.export(path, tmp_path / "out")
    assert not (tmp_path / "out").exists()
