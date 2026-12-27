"""Revisión local de la entrada S00–S04 ya seudonimizada. Sin E/S ni decisiones de inclusión."""
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
import re
import secrets

from tools.verify_f1_20_temporal_rules import (
    FAIL, PASS, REVIEW, individual, overlap, span,
)


ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CODE = re.compile(r"[A-HJ-NP-Z2-9]{4}(?:-[A-HJ-NP-Z2-9]{4}){2}")


def issue_code(allocated):
    """Generar en custodia, comprobando la unicidad antes de asignar."""
    while True:
        code = "-".join("".join(secrets.choice(ALPHABET) for _ in range(4)) for _ in range(3))
        if code not in allocated:
            return code


def resolve(row, registry):
    """registry asocia cada código individual con (persona estable, relación)."""
    out = {k: v for k, v in row.items() if k not in ("codigo", "person_id", "relationship_id")}
    code = row.get("codigo")
    if (out.get("consentimiento") is True and isinstance(code, str)
            and CODE.fullmatch(code) and code in registry):
        out["person_id"], out["relationship_id"] = registry[code]
    return out


def review_entries(rows):
    """Una disposición por envío candidato. El registro privado resuelve las claves antes.

    dia_local es la fecha civil verificada del envío según la zona del protocolo.
    El estado solo describe la entrada. Nunca equivale a estado_valido, reseña
    de la persona ni a una aceptación del par en el estudio.
    """
    rows = list(rows)
    ids = Counter(r.get("response_id") for r in rows)
    by_relation = defaultdict(list)
    people = defaultdict(set)
    status = ["revisar"] * len(rows)
    for i, row in enumerate(rows):
        if row.get("consentimiento") is not True:
            status[i] = "sin_consentimiento"
            continue
        rel, person = row.get("relationship_id"), row.get("person_id")
        if not all(isinstance(k, str) and k.strip() for k in (rel, person)):
            status[i] = "sin_vinculo"
            continue
        by_relation[rel].append(i)
        people[rel].add(person)

    seen = Counter(frozenset(p) for p in people.values() if len(p) == 2)
    for rel, indexes in by_relation.items():
        group = [rows[i] for i in indexes]
        if len(group) > 2 or len(group) != len(people[rel]) or seen[frozenset(people[rel])] > 1:
            for i in indexes:
                status[i] = "revisar_duplicado"
            continue
        for i in indexes:
            r = rows[i]
            key = r.get("response_id")
            if not isinstance(key, str) or not key.strip() or ids[key] != 1:
                status[i] = "revisar_envio"
                continue
            if r.get("vigente_consentimiento") is not True:
                status[i] = "comprobar_vigencia"
                continue
            state = {"vigente": "current", "finalizada": "ended"}.get(r.get("estado_declarado"))
            checks = [r.get(f) for f in ("mayor_ahora", "mayor_inicio", "desde_espana", "minimo_3m")]
            if state == "ended":
                checks.append(r.get("maximo_12m"))
            if any(val is False for val in checks):
                status[i] = "salida"
                continue
            if (not all(val is True for val in checks) or not state
                    or r.get("referencia_confirmada") is not True
                    or not r.get("version_formulario")
                    or not r.get("version_consentimiento")):
                continue
            if state == "current" and (r.get("fin_declarado") or r.get("maximo_12m") is not None):
                continue
            try:
                date.fromisoformat(r["dia_local"])
                # Filtro preliminar a la fecha individual. No crea una referencia T1.
                result = individual(dict(state=state, start=r["inicio_declarado"],
                                         response=r["dia_local"],
                                         end=r.get("fin_declarado")))
            except (TypeError, ValueError, KeyError, OverflowError):
                continue
            status[i] = {PASS: "falta_otra_respuesta", FAIL: "revisar_limites",
                         REVIEW: "revisar_fechas"}[result["status"]]
        for a, b in combinations(indexes, 2):
            if not all(status[j] == "falta_otra_respuesta" for j in (a, b)):
                for j in (a, b):
                    if status[j] == "falta_otra_respuesta":
                        status[j] = "revisar_par"
                continue
            x, y = rows[a], rows[b]
            shared = ("estado_declarado", "version_formulario", "version_consentimiento")
            ok = all(x[k] == y[k] for k in shared)
            ok &= overlap(span(x["inicio_declarado"]), span(y["inicio_declarado"]))
            if ok and x["estado_declarado"] == "finalizada":
                ok = overlap(span(x["fin_declarado"]), span(y["fin_declarado"]))
            status[a] = status[b] = "entrada_concordante" if ok else "revisar_par"
    return status

