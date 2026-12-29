"""Ensayo cerrado del ZIP sintético de Forms del 19/12. Nunca importar participantes aquí."""

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path

from tfg.data.forms_consent import CONSENT_TEXT, YES
from tools.check_pilot_entry import resolve, review_entries

DOCS = Path(__file__).resolve().parents[1] / "docs" / "04_formulario_y_custodia" / "esquemas_piloto"


def load(name):
    return json.loads((DOCS / f"PILOT_{name}.json").read_text(encoding="utf-8"))


META = load("CSV_20261219")
TITLES = META["columnas"]
TABLES = META["tablas"]
CUSTOM = load("S09_S11_20261216") + load("S12_S14_20261217")
RAS = load("S16_20261218")
INTERESTS = next(q["opciones"] for q in CUSTOM if q.get("tipo") == "casillas_condicionales")
AGREEMENT = {f"{i} · {name}": i for i, name in enumerate([
    "Totalmente en desacuerdo", "En desacuerdo", "Algo en desacuerdo",
    "Ni de acuerdo ni en desacuerdo", "Algo de acuerdo", "De acuerdo",
    "Totalmente de acuerdo"], 1)}
DISTANCE = {name: i for i, name in enumerate([
    "Menos de 5 km (incluye vivir en la misma vivienda)", "Desde 5 km hasta menos de 20 km",
    "Desde 20 km hasta menos de 50 km", "Desde 50 km hasta menos de 150 km", "150 km o más"])}
# Solo claves ficticias, sin inferir roles, identidad o vínculo a partir del orden.
DEMO = {"TEST-2345-ABCD": ("SIM-A", "SIM-R"), "TEST-6789-EFGH": ("SIM-B", "SIM-R")}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def parse_csv(data):
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    titles = next(reader, [])
    by_title = {title: key for key, title in TITLES.items()}
    check(len(titles) == len(by_title) == 81 and set(titles) == set(by_title),
          "Cabecera repetida, ausente, añadida o modificada")
    fields = [by_title[t] for t in titles]
    return [dict(zip(fields, row, strict=True)) for row in reader]


def option(value, mapping):
    if not value:
        return None
    check(value in mapping, "Etiqueta desconocida")
    return mapping[value]


def multiple(value, mapping):
    if not value:
        return []
    parts = value.split(";")
    check(all(parts) and len(parts) == len(set(parts)), "Selección múltiple mal formada")
    return [option(part, mapping) for part in parts]


def entry(row):
    check(row["participacion"] == YES and row["consentimiento"] == CONSENT_TEXT,
          "Falta doble evidencia")
    check(row["respuesta_propia"] == "Sí, he respondido de forma individual", "Revisar S17")
    check(row["referencia_confirmada"] == "Sí, puedo identificarla y es mi primera respuesta",
          "Revisar S03")
    # Formato exacto del lote de diciembre. No deducir la zona de futuros lotes.
    stamp = " ".join(row["fecha_respuesta"].split())
    stamp = stamp.replace("p. m. CET", "PM +0100").replace("a. m. CET", "AM +0100")
    dt = datetime.strptime(stamp, "%Y/%m/%d %I:%M:%S %p %z")
    state = option(row["estado_declarado"], {"Seguimos juntos": "vigente",
                                            "La relación ha terminado": "finalizada"})
    controls = {k: option(row[k], {"Sí": True, "No": False}) for k in
                ("mayor_ahora", "mayor_inicio", "desde_espana", "minimo_3m", "maximo_12m")}
    data = resolve(dict(controls, codigo=row["codigo"], consentimiento=True,
                        respuesta_propia=True, referencia_confirmada=True,
                        version_formulario="SIM-2026-12-19", version_consentimiento="TAB-2026-12-13-DRAFT",
                        vigente_consentimiento=True, fecha_respuesta=dt.isoformat(),
                        dia_local=dt.date().isoformat(), estado_declarado=state,
                        inicio_declarado=row["inicio_declarado"], fin_declarado=row["fin_declarado"],
                        distancia_declarada=option(row["distancia_declarada"],
                                                   {**DISTANCE, "No lo recuerdo": None})), DEMO)
    check("person_id" in data, "Sin vínculo ficticio")
    data["response_id"] = "ENV-" + data["person_id"]  # Sustituto solo para la simulación.
    return data


def age(value):
    cleaned = value.strip()
    if not cleaned:
        return None
    check(re.fullmatch(r"[1-9][0-9]{1,2}", cleaned) and 18 <= int(cleaned) <= 120, "Edad inválida")
    return int(cleaned)


def profile(row):
    out = {"edad": None if row["edad"] == "NR" else age(row["edad"])}
    check(row["situacion_laboral"], "Falta filtro laboral")
    for field, mapping in META["dominios"].items():
        choices = {**mapping, "No lo recuerdo": None}
        if field == "situacion_laboral":
            choices["Prefiero no responder"] = None
        out[field] = option(row[field], choices)
    works = out["situacion_laboral"] in ("empleo_cuenta_ajena", "empleo_cuenta_propia",
                                        "estudiante_con_empleo")
    check(works or not row["sector_profesional"], "Sector residual")
    for key in TITLES:
        if key.startswith(("tipi_", "ecr12_")):
            out[key] = option(row[key], AGREEMENT)
    for q in CUSTOM:
        field = q.get("campo")
        if not field:
            continue
        check(q["pregunta"] == TITLES[field], "Versión del banco propio")
        value = row[field]
        if q.get("tipo") == "entero":
            out[field] = age(value)
        elif q.get("tipo") == "casillas":
            choices = multiple(value, q["opciones"])
            out[field] = json.dumps(choices, ensure_ascii=False) if choices else None
        else:
            out[field] = option(value, q["opciones"])
    low, high = out["preferencia_edad_min"], out["preferencia_edad_max"]
    check(low is None or high is None or low <= high, "Edades invertidas")
    gate = option(row["filtro_intereses"], next(q["opciones"] for q in CUSTOM
                                                if q.get("tipo") == "filtro"))
    selected = multiple(row["intereses"], INTERESTS)
    check(gate and bool(selected) == (gate == "seleccion"), "Intereses incompatibles")
    for item in INTERESTS.values():
        out[item["campo"]] = int(item in selected) if gate in ("seleccion", "ceros") else None
    check(set(out) == set(TABLES["t0_persona"][2:-7]), "Cobertura T0")
    return out


def satisfaction(row):
    gate = row["valoracion_general"]
    check(gate in (RAS["requiere_s15"], "No la recuerdo lo suficiente para valorarla",
                   "Prefiero no valorar la relación"), "Revisar S15")
    raw, oriented = {}, []
    for item in RAS["items"]:
        key = item["campo"]
        check(gate == RAS["requiere_s15"] or not row[key], "RAS residual")
        score = option(row[key], {v: int(k) for k, v in item["opciones"].items()})
        raw[key] = score
        if score is not None:
            oriented.append(6 - score if item["invertir_en_analisis"] else score)
    # Diagnóstico técnico separado. Ni ras_valid ni Q se deducen de la completitud.
    return raw, sum(oriented) if len(oriented) == 7 else None


def simulate(rows):
    check(len(rows) == 2, "Se esperan dos envíos de prueba")
    submitted = sorted(((entry(r), r) for r in rows), key=lambda x: x[0]["person_id"])
    statuses = review_entries([c for c, _ in submitted])
    check(statuses == ["entrada_concordante"] * 2, "Revisar vínculo o fechas")
    a, b = [c for c, _ in submitted]
    check(a["distancia_declarada"] == b["distancia_declarada"], "Distancias discordantes")
    result = {name: [] for name in TABLES if name != "derivados_par"}
    result["diagnostico"] = []
    for c, row in submitted:
        c["revision_entrada"] = "entrada_concordante"
        for name in ("Entrada", "control_respuesta"):
            result[name].append({k: c.get(k) for k in TABLES[name]})
        keys = {k: c[k] for k in ("relationship_id", "person_id")}
        result["t0_persona"].append({**keys, **profile(row)})
        scores, total = satisfaction(row)
        result["t1_persona"].append({**keys, **scores})
        result["diagnostico"].append(dict(
            response_id=c["response_id"], filtro_s12=row["filtro_intereses"],
            ruta_s15=row["valoracion_general"], ras_suma_ensayo=total,
            ras_media_ensayo=round(total / 7, 4) if total is not None else None))
    result["relaciones"].append(dict(relationship_id=a["relationship_id"],
                                    person_a_id=a["person_id"], person_b_id=b["person_id"],
                                    distancia_aproximada_km=a["distancia_declarada"],
                                    ruptura_observada=int(a["estado_declarado"] == "finalizada")))
    return result


def export(source, folder):
    if zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as z:
            check(len(z.infolist()) == 1 and z.infolist()[0].file_size < 100000, "ZIP inesperado")
            data = z.read(z.infolist()[0])
    else:
        data = source.read_bytes()
    check(hashlib.sha256(data).hexdigest() == META["sha256_csv"], "Solo se admite el ensayo original")
    result = simulate(parse_csv(data))
    folder.mkdir(parents=True, exist_ok=False)
    for name, records in result.items():
        fields = TABLES.get(name, list(records[0]))
        with (folder / f"{name}.csv").open("x", encoding="utf-8-sig", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=fields)
            writer.writeheader()
            for row in records:
                writer.writerow({k: int(v) if isinstance(v, bool) else v for k, v in row.items()})
    return {name: len(records) for name, records in result.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(export(args.source, args.folder))
