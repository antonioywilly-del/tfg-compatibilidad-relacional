"""Registro cerrado de variables y validación de observaciones normalizadas."""
from dataclasses import dataclass, replace
from datetime import date
import json
import math
from pathlib import Path

ROLES = {"CONTROL", "T0_RAW", "T0_DERIVED", "T1_TARGET", "T1_VALIDATION", "EXPERIMENTAL_VISUAL"}
INTERESTS = "deporte viajes naturaleza videojuegos cine musica lectura tecnologia cultura gastronomia ocio_nocturno actividades_sociales".split()
VALUES = "familia carrera estabilidad aventura independencia crecimiento_personal situacion_economica vida_social salud".split()

@dataclass(frozen=True)
class Field:
    role: str
    block: str
    kind: str
    low: float | None = None
    high: float | None = None
    choices: tuple = ()
    nullable: bool = False
    description: str = ""

PERSON = {}
def numeric(names, block, low=0, high=1, kind="number"):
    for name in names.split():
        PERSON[name] = Field("T0_RAW", block, kind, low, high, nullable=True,
                             description="Autoinforme retrospectivo T0; null = no recuerda/no responde")

def category(name, block, choices):
    PERSON[name] = Field("T0_RAW", block, "string", choices=tuple(choices.split()), nullable=True)

numeric("edad", "contexto", 18, 100, "integer")
PERSON["edad"] = replace(PERSON["edad"], nullable=False,
                         description="Edad al inicio requerida para verificar elegibilidad adulta provisional")
for n, choices in {
    "zona": "misma_provincia otra_provincia extranjero",
    "estudios": "basicos secundaria fp universidad posgrado otros",
    "sector_profesional": "servicios industria educacion salud tecnologia administracion otros no_aplica",
    "situacion_laboral": "estudia trabaja desempleo jubilacion cuidados otra",
}.items():
    category(n, "contexto", choices)
numeric("big_five_o big_five_c big_five_e big_five_a big_five_n", "personalidad")
numeric("apego_ansiedad apego_evitacion", "apego")
numeric("necesidad_autonomia", "autonomia")
numeric("flexibilidad", "flexibilidad")
category("estilo_conflicto", "conflicto", "resolver_inmediatamente tomar_distancia negociar evitar mixto")
for n in INTERESTS:
    numeric("interes_" + n, "intereses", 0, 1, "integer")
for n in VALUES:
    numeric("valor_" + n, "valores")
category("modelo_relacion", "proyecto_vital", "monogamia abierta otra_no_monogamia_consensuada otro sin_definir")
category("objetivo_relacional", "proyecto_vital", "estable largo_plazo sin_definir otro")
category("deseo_hijos", "proyecto_vital", "si no indeciso")
category("actitud_matrimonio", "proyecto_vital", "a_favor indiferente en_contra indeciso")
numeric("ritmo_relacion contacto_deseado encuentros_deseados independencia_deseada", "expectativas")
numeric("limites_amistades limites_tiempo_individual privacidad_deseada espacio_personal", "limites")
numeric("integracion_familiar movilidad_geografica preferencia_rutina centralidad_trabajo frecuencia_ocio_nocturno", "estilo_de_vida")
category("horario_vital", "estilo_de_vida", "matutino intermedio nocturno variable")
category("preferencia_mascotas", "estilo_de_vida", "si no indiferente")
numeric("preferencia_edad_min preferencia_edad_max", "preferencias", 18, 100, "integer")
numeric("distancia_maxima_km", "preferencias", 0, 20000)
category("preferencia_hijos", "preferencias", "si no indeciso indiferente")
category("preferencia_objetivo_relacional", "preferencias", "estable largo_plazo sin_definir otro indiferente")
numeric("preferencia_rutina_pareja preferencia_ocio_nocturno_pareja preferencia_valor_familia_pareja", "preferencias")

FIELDS = {
    "relationship_id": Field("CONTROL", "identidad", "string"),
    "person_a_id": Field("CONTROL", "identidad", "string"),
    "person_b_id": Field("CONTROL", "identidad", "string"),
    "fecha_medicion": Field("CONTROL", "protocolo", "string", description="ISO 8601 YYYY-MM-DD"),
    "schema_version": Field("CONTROL", "protocolo", "string", choices=("0.1.1",)),
    "is_synthetic": Field("CONTROL", "protocolo", "boolean"),
    "estado_relacion": Field("T1_VALIDATION", "resultado", "string", choices=("actual", "finalizada")),
    "duracion_relacion_meses": Field("T1_VALIDATION", "resultado", "number", 1, 1200),
    "referente_satisfaccion": Field("T1_VALIDATION", "resultado", "string", choices=("relacion_completa",), description="Desde el inicio hasta la respuesta o la ruptura. DEC-067."),
    "distancia_aproximada_km": Field("T0_RAW", "contexto", "number", 0, 20000, nullable=True, description="Distancia declarada al inicio; no inferir de zona"),
    "calidad_relacion_0_100": Field("T1_TARGET", "resultado", "number", 0, 100),
}
for side in "ab":
    for n in ("consentimiento", "respuesta_propia", "mayor_edad_actual"):
        FIELDS[f"{n}_{side}"] = Field("CONTROL", "protocolo", "boolean")
    for n in ("satisfaccion", "compromiso", "confianza"):
        FIELDS[f"{n}_{side}"] = Field("T1_TARGET", "resultado", "number", 0, 1, nullable=n != "satisfaccion")
    FIELDS[f"atraccion_{side}_{'b' if side == 'a' else 'a'}"] = Field("EXPERIMENTAL_VISUAL", "visual", "integer", 1, 5, nullable=True)
    for n, spec in PERSON.items():
        FIELDS[f"{side}_{n}"] = spec
for n in ("datos_completos", "respuesta_valida"):
    FIELDS[n] = Field("CONTROL", "protocolo", "boolean")

def validate(records):
    """Fail closed. Importadores deben excluir/revisar antes de esta etapa ML."""
    if not records:
        raise ValueError("Dataset vacío")
    ids, pairs = set(), set()
    for row in records:
        if set(row) != set(FIELDS):
            raise ValueError(f"Campos ausentes/desconocidos: {set(row) ^ set(FIELDS)}")
        for name, spec in FIELDS.items():
            value = row[name]
            if value is None and spec.nullable:
                continue
            ok = ((spec.kind == "boolean" and type(value) is bool)
                  or (spec.kind == "string" and isinstance(value, str) and bool(value.strip()))
                  or (spec.kind == "integer" and type(value) is int)
                  or (spec.kind == "number" and type(value) in (int, float) and math.isfinite(value)))
            if not ok:
                raise ValueError(f"Tipo inválido: {name}")
            if spec.choices and value not in spec.choices:
                raise ValueError(f"Categoría inválida: {name}")
            if spec.low is not None and not spec.low <= value <= spec.high:
                raise ValueError(f"Fuera de rango: {name}")
        date.fromisoformat(row["fecha_medicion"])
        if row["person_a_id"] == row["person_b_id"]:
            raise ValueError("Una relación necesita dos personas distintas")
        pair = tuple(sorted((row["person_a_id"], row["person_b_id"])))
        if row["relationship_id"] in ids or pair in pairs:
            raise ValueError("Relación duplicada; resolver episodios antes del análisis")
        ids.add(row["relationship_id"])
        pairs.add(pair)
        for side in "ab":
            for flag in ("consentimiento", "respuesta_propia", "mayor_edad_actual"):
                if not row[f"{flag}_{side}"]:
                    raise ValueError(f"Inclusión incumplida: {flag}_{side}")
            lo, hi = row[f"{side}_preferencia_edad_min"], row[f"{side}_preferencia_edad_max"]
            if lo is not None and hi is not None and lo > hi:
                raise ValueError("Rango de edad preferido invertido")
        if not row["respuesta_valida"]:
            raise ValueError("Respuesta no válida")
        complete = all(row[n] is not None for n,s in FIELDS.items() if s.role == "T0_RAW")
        if row["datos_completos"] != complete:
            raise ValueError("datos_completos incoherente con T0")
        from tfg.data.target import quality
        if not math.isclose(row["calidad_relacion_0_100"], quality(row["satisfaccion_a"], row["satisfaccion_b"]), abs_tol=1e-8):
            raise ValueError("Target incoherente con satisfacción; contrato v0.1.1")

def export_schema(path):
    props = {}
    for n, s in FIELDS.items():
        p = {"type": [s.kind, "null"] if s.nullable else s.kind, "x-role": s.role, "x-block": s.block, "description": s.description}
        if s.low is not None:
            p.update(minimum=s.low, maximum=s.high)
        if s.choices:
            p["enum"] = list(s.choices) + ([None] if s.nullable else [])
        props[n] = p
    Path(path).write_text(json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "title": "Relación histórica ML normalizada v0.1.1", "type": "object", "additionalProperties": False, "required": list(FIELDS), "properties": props}, ensure_ascii=False, indent=2), encoding="utf-8")
