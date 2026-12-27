"""Generador artificial con señal impuesta: solo integración y depuración."""
import numpy as np
from tfg.data.schema import FIELDS, PERSON, validate
from tfg.data.target import quality

def generate(n=300, seed=20260927):
    if n < 10:
        raise ValueError("Generar al menos 10 relaciones")
    rng = np.random.default_rng(seed)
    profiles = {}
    def profile(pid):
        if pid not in profiles:
            p = {}
            for name, s in PERSON.items():
                if s.choices:
                    p[name] = str(rng.choice(s.choices))
                elif s.kind == "integer":
                    p[name] = int(rng.integers(s.low, min(s.high, 75)+1))
                else:
                    p[name] = float(rng.uniform(s.low, min(s.high, 500)))
            p["preferencia_edad_min"], p["preferencia_edad_max"] = sorted((p["preferencia_edad_min"], p["preferencia_edad_max"]))
            profiles[pid] = p
        return profiles[pid]
    rows = []
    for i in range(n):
        # Cadenas de 3 relaciones/4 personas: repetición en A y B, sin gigante.
        component, edge = divmod(i, 3)
        aid, bid = f"SYN-P-{component:04d}-{edge}", f"SYN-P-{component:04d}-{edge+1}"
        a,b = profile(aid), profile(bid)
        row = {name: None for name in FIELDS}
        row.update(relationship_id=f"SYN-R-{i:04d}", person_a_id=aid, person_b_id=bid,
                   fecha_medicion="2026-09-27", schema_version="0.1.1", is_synthetic=True,
                   estado_relacion="actual" if rng.random() < .8 else "finalizada",
                   duracion_relacion_meses=float(rng.integers(1, 361)),
                   distancia_aproximada_km=float(rng.uniform(0,500)), respuesta_valida=True)
        row["referente_satisfaccion"] = "relacion_completa"
        # Relación T0-target diseñada arbitrariamente, jamás evidencia psicológica.
        latent = np.clip(.25 + .25*(a["big_five_a"]+b["big_five_a"])
                         + .2*(1-abs(a["valor_familia"]-b["valor_familia"]))
                         + rng.normal(0,.08), 0,1)
        for side, p in (("a",a),("b",b)):
            row.update({f"{side}_{name}": value for name,value in p.items()})
            for flag in ("consentimiento", "respuesta_propia", "mayor_edad_actual"):
                row[f"{flag}_{side}"] = True
            row[f"satisfaccion_{side}"] = float(np.clip(latent+rng.normal(0,.1),0,1))
            # Ausencias T0 independientes del target; no confundir con ceros.
            for name in PERSON:
                if rng.random() < .025 and PERSON[name].nullable:
                    row[f"{side}_{name}"] = None
        row["calidad_relacion_0_100"] = quality(row["satisfaccion_a"],row["satisfaccion_b"])
        row["datos_completos"] = all(row[k] is not None for k,s in FIELDS.items() if s.role == "T0_RAW")
        rows.append(row)
    validate(rows)
    return rows
