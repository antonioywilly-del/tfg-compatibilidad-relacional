"""Contrato formal v0.2-hm para recogida real y validación fail-closed (DEC-049..067).

Desacoplado del contrato sintético legado v0.1.1 (tfg.data.schema).
Conserva separación estricta T0/T1, roles H/M (sin inferir por orden de envío),
13 intereses (incl. mascotas), 8 valores, escalas brutas TIPI-SPA v2 / Spanish ECR-12
/ RAS-7 Moral (2008), referente global del episodio (DEC-067) y ausencia de Q
definitiva hasta ratificación con el tutor.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
import json
import math
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from tfg.data.scoring import (
    ECR12_ITEMS,
    RAS7_ITEMS,
    T0_SCORE_NAMES,
    TIPI_ITEMS,
    VALID_T1_ROUTES,
    score_ras7,
    score_t0_profile,
)

CONTRACT_VERSION = "0.2.0-hm-draft"
ROLES = {
    "CONTROL",
    "T0_RAW",
    "T0_SCORE",
    "T0_DERIVED",
    "T1_RAW",
    "T1_SCORE",
    "T1_VALIDATION",
    "T1_CANDIDATE_Q",
}
FORBIDDEN_PII_KEYS = frozenset(
    {
        "email",
        "correo",
        "nombre",
        "apellidos",
        "telefono",
        "dni",
        "nie",
        "codigo",
        "codigo_personal",
        "codigo_invitacion",
        "direccion",
        "foto",
        "fotografia",
    }
)

INTERESTS_HM: tuple[str, ...] = (
    "actividades_sociales",
    "cine",
    "cultura",
    "deporte",
    "gastronomia",
    "lectura",
    "musica",
    "naturaleza",
    "ocio_nocturno",
    "tecnologia",
    "viajes",
    "videojuegos",
    "mascotas",
)
INTEREST_FIELDS_HM: tuple[str, ...] = tuple(f"interes_{k}" for k in INTERESTS_HM)

VALUES_HM: tuple[str, ...] = (
    "familia",
    "independencia",
    "aventura",
    "crecimiento_personal",
    "estabilidad",
    "salud",
    "situacion_economica",
    "vida_social",
)
VALUE_FIELDS_HM: tuple[str, ...] = tuple(f"valor_{k}" for k in VALUES_HM)

ZONA_CHOICES = ("rural", "urbana", "periurbana")
ESTUDIOS_CHOICES = (
    "sin_estudios",
    "primaria",
    "secundaria_obligatoria",
    "superior_no_universitaria",
    "grado_universitario",
    "posgrado",
)
SITUACION_LABORAL_CHOICES = (
    "empleo_cuenta_ajena",
    "empleo_cuenta_propia",
    "estudiante_sin_empleo",
    "estudiante_con_empleo",
    "desempleo_busqueda",
    "sin_empleo_sin_busqueda",
    "jubilacion",
    "otra",
)
WORKING_SITUATIONS = frozenset(
    {"empleo_cuenta_ajena", "empleo_cuenta_propia", "estudiante_con_empleo"}
)
SECTOR_CHOICES = (
    "primario",
    "industria",
    "construccion",
    "comercio_hosteleria_turismo",
    "transporte_logistica",
    "tecnologia_telecomunicaciones",
    "finanzas_servicios_profesionales",
    "educacion_investigacion",
    "sanidad_servicios_sociales",
    "administracion_publica",
    "arte_cultura_ocio",
    "otros_servicios",
    "otro",
)
MODELO_RELACION_CHOICES = (
    "monogamia",
    "relacion_abierta",
    "poliamor",
    "otro_modelo",
    "no_decidido",
)
DESEO_HIJOS_CHOICES = ("si", "no", "no_decidido")
ACTITUD_MATRIMONIO_CHOICES = (
    "desea_casarse",
    "no_desea_casarse",
    "indiferente",
    "no_decidido",
)
RITMO_RELACION_CHOICES = ("lento", "moderado", "rapido")
CONTACTO_CHOICES = (
    "menos_semanal",
    "semanal",
    "varias_semana",
    "diario",
    "varias_dia",
)
HORARIO_VITAL_CHOICES = (
    "matutino_extremo",
    "matutino_moderado",
    "intermedio",
    "vespertino_moderado",
    "vespertino_extremo",
)
OCIO_NOCTURNO_CHOICES = (
    "nunca",
    "menos_una_vez_mes",
    "una_tres_veces_mes",
    "una_vez_semana",
    "dos_o_mas_veces_semana",
)
ESTILO_CONFLICTO_CHOICES = (
    "colaborador",
    "competitivo",
    "complaciente",
    "comprometido",
    "evitativo",
)
PREFERENCIA_MASCOTAS_CHOICES = (
    "desea_convivir",
    "no_desea_convivir",
    "indiferente",
    "no_decidido",
)
RUTA_INTERESES_CHOICES = ("seleccion", "ceros", "ninguna", "sin_recuerdo", "omision")
ESTADO_DECLARADO_CHOICES = ("vigente", "finalizada")
ROLES_HM = ("H", "M")

TABLE_COLUMNS: dict[str, tuple[str, ...]] = {
    "Entrada": (
        "response_id",
        "version_formulario",
        "version_consentimiento",
        "vigente_consentimiento",
        "mayor_ahora",
        "mayor_inicio",
        "desde_espana",
        "referencia_confirmada",
        "inicio_declarado",
        "fin_declarado",
        "minimo_3m",
        "maximo_12m",
        "dia_local",
        "revision_entrada",
        "distancia_declarada",
        "ruta_intereses",
        "ruta_t1",
    ),
    "control_respuesta": (
        "relationship_id",
        "person_id",
        "role_hm",
        "response_id",
        "consentimiento",
        "respuesta_propia",
        "fecha_respuesta",
        "estado_declarado",
        "estado_valido",
    ),
    "t0_persona": (
        "relationship_id",
        "person_id",
        "edad",
        "zona",
        "estudios",
        "situacion_laboral",
        "sector_profesional",
        *TIPI_ITEMS,
        *ECR12_ITEMS,
        "modelo_relacion",
        "deseo_hijos",
        "actitud_matrimonio",
        "ritmo_relacion",
        "contacto_deseado",
        "encuentros_deseados",
        "independencia_deseada",
        "contacto_habitual",
        "encuentros_disponibles",
        *VALUE_FIELDS_HM,
        *INTEREST_FIELDS_HM,
        "horario_vital",
        "frecuencia_ocio_nocturno",
        "necesidad_autonomia",
        "estilo_conflicto",
        "preferencia_edad_min",
        "preferencia_edad_max",
        "distancia_maxima_km",
        "preferencia_hijos",
        "preferencia_ocio_nocturno_pareja",
        "preferencia_mascotas",
        "preferencia_rutina_pareja",
        "preferencia_valor_familia_pareja",
        *T0_SCORE_NAMES,
    ),
    "t1_persona": (
        "relationship_id",
        "person_id",
        *RAS7_ITEMS,
        "satisfaccion_ras",
        "ras_valid",
    ),
    "relaciones": (
        "relationship_id",
        "person_h_id",
        "person_m_id",
        "inicio_precision",
        "fin_precision",
        "distancia_inicial_tramo",
        "duracion_observada_dias",
        "ruptura_observada",
        "referente_satisfaccion",
        "q_sem",
    ),
}


@dataclass(frozen=True)
class FieldSpec:
    role: str
    block: str
    kind: str
    low: float | None = None
    high: float | None = None
    choices: tuple = ()
    nullable: bool = True
    description: str = ""


def _build_person_specs() -> dict[str, FieldSpec]:
    specs: dict[str, FieldSpec] = {
        "edad": FieldSpec("T0_RAW", "contexto", "integer", 18, 120, nullable=True, description="Edad cumplida al inicio (>=18; null = NR)"),
        "zona": FieldSpec("T0_RAW", "contexto", "string", choices=ZONA_CHOICES),
        "estudios": FieldSpec("T0_RAW", "contexto", "string", choices=ESTUDIOS_CHOICES),
        "situacion_laboral": FieldSpec("T0_RAW", "contexto", "string", choices=SITUACION_LABORAL_CHOICES),
        "sector_profesional": FieldSpec("T0_RAW", "contexto", "string", choices=SECTOR_CHOICES),
    }
    for item in TIPI_ITEMS:
        specs[item] = FieldSpec("T0_RAW", "personalidad", "integer", 1, 7, description="TIPI-SPA v2 bruto 1..7")
    for item in ECR12_ITEMS:
        specs[item] = FieldSpec("T0_RAW", "apego", "integer", 1, 7, description="Spanish ECR-12 (orden 2023) bruto 1..7")
    specs.update(
        {
            "modelo_relacion": FieldSpec("T0_RAW", "proyecto_vital", "string", choices=MODELO_RELACION_CHOICES),
            "deseo_hijos": FieldSpec("T0_RAW", "proyecto_vital", "string", choices=DESEO_HIJOS_CHOICES),
            "actitud_matrimonio": FieldSpec("T0_RAW", "proyecto_vital", "string", choices=ACTITUD_MATRIMONIO_CHOICES),
            "ritmo_relacion": FieldSpec("T0_RAW", "expectativas", "string", choices=RITMO_RELACION_CHOICES),
            "contacto_deseado": FieldSpec("T0_RAW", "expectativas", "string", choices=CONTACTO_CHOICES),
            "encuentros_deseados": FieldSpec("T0_RAW", "expectativas", "integer", 0, 7),
            "independencia_deseada": FieldSpec("T0_RAW", "expectativas", "integer", 1, 5),
            "contacto_habitual": FieldSpec("T0_RAW", "estilo_de_vida", "string", choices=CONTACTO_CHOICES),
            "encuentros_disponibles": FieldSpec("T0_RAW", "estilo_de_vida", "integer", 0, 7),
        }
    )
    for field in VALUE_FIELDS_HM:
        specs[field] = FieldSpec("T0_RAW", "valores", "integer", 1, 5)
    for field in INTEREST_FIELDS_HM:
        specs[field] = FieldSpec("T0_RAW", "intereses", "integer", 0, 1)
    specs.update(
        {
            "horario_vital": FieldSpec("T0_RAW", "estilo_de_vida", "string", choices=HORARIO_VITAL_CHOICES),
            "frecuencia_ocio_nocturno": FieldSpec("T0_RAW", "estilo_de_vida", "string", choices=OCIO_NOCTURNO_CHOICES),
            "necesidad_autonomia": FieldSpec("T0_RAW", "autonomia", "integer", 1, 5),
            "estilo_conflicto": FieldSpec("T0_RAW", "conflicto", "string", choices=ESTILO_CONFLICTO_CHOICES),
            "preferencia_edad_min": FieldSpec("T0_RAW", "preferencias", "integer", 18, 120),
            "preferencia_edad_max": FieldSpec("T0_RAW", "preferencias", "integer", 18, 120),
            "distancia_maxima_km": FieldSpec("T0_RAW", "preferencias", "integer", 0, 5, description="Tramos 0..4; 5 = sin límite (DEC-064)"),
            "preferencia_hijos": FieldSpec("T0_RAW", "preferencias", "array", choices=DESEO_HIJOS_CHOICES),
            "preferencia_ocio_nocturno_pareja": FieldSpec("T0_RAW", "preferencias", "string", choices=OCIO_NOCTURNO_CHOICES),
            "preferencia_mascotas": FieldSpec("T0_RAW", "preferencias", "string", choices=PREFERENCIA_MASCOTAS_CHOICES),
            "preferencia_rutina_pareja": FieldSpec("T0_RAW", "preferencias", "string", choices=HORARIO_VITAL_CHOICES),
            "preferencia_valor_familia_pareja": FieldSpec(
                "T0_RAW",
                "preferencias",
                "array_or_integer",
                1,
                5,
                description="Lista de niveles 1..5 aceptados (Forms V01) o entero 1..5 (V02)",
            ),
        }
    )
    for score_name in T0_SCORE_NAMES:
        specs[score_name] = FieldSpec("T0_SCORE", "escalas_t0", "number", 1, 7, description="Media T0 calculada sin imputación")
    return specs


HM_PERSON_FIELDS: dict[str, FieldSpec] = _build_person_specs()


def _build_relationship_specs() -> dict[str, FieldSpec]:
    fields: dict[str, FieldSpec] = {
        "relationship_id": FieldSpec("CONTROL", "identidad", "string", nullable=False),
        "person_h_id": FieldSpec("CONTROL", "identidad", "string", nullable=False),
        "person_m_id": FieldSpec("CONTROL", "identidad", "string", nullable=False),
        "contract_version": FieldSpec("CONTROL", "protocolo", "string", choices=(CONTRACT_VERSION,), nullable=False),
        "is_synthetic": FieldSpec("CONTROL", "protocolo", "boolean", nullable=False),
        "estado_declarado": FieldSpec("T1_VALIDATION", "resultado", "string", choices=ESTADO_DECLARADO_CHOICES, nullable=False),
        "ruptura_observada": FieldSpec("T1_VALIDATION", "resultado", "integer", 0, 1, nullable=False),
        "referente_satisfaccion": FieldSpec("T1_VALIDATION", "resultado", "string", choices=("relacion_completa",), nullable=False),
        "distancia_inicial_tramo": FieldSpec("T0_RAW", "contexto", "integer", 0, 4, nullable=True),
        "q_sem": FieldSpec(
            "T1_CANDIDATE_Q",
            "resultado",
            "number",
            nullable=True,
            description="Q principal: M05_025 (DEC-073); M01 baseline y PLS-SEM exploratorio. Ratificación tutor pendiente",
        ),
    }
    for prefix in ("h", "m"):
        for name, spec in HM_PERSON_FIELDS.items():
            fields[f"{prefix}_{name}"] = spec
        for item in RAS7_ITEMS:
            fields[f"{prefix}_{item}"] = FieldSpec("T1_RAW", "satisfaccion", "integer", 1, 5, nullable=True)
        fields[f"{prefix}_satisfaccion_ras"] = FieldSpec("T1_SCORE", "satisfaccion", "number", 1, 5, nullable=True)
        fields[f"{prefix}_ras_valid"] = FieldSpec("T1_VALIDATION", "satisfaccion", "boolean", nullable=True)
    return fields


HM_RELATIONSHIP_FIELDS: dict[str, FieldSpec] = _build_relationship_specs()


def _check_no_pii(keys: Iterable[str], context: str) -> None:
    found = sorted(set(keys) & FORBIDDEN_PII_KEYS)
    if found:
        raise ValueError(f"Claves PII/identificables prohibidas en {context}: {found}")


def _check_int(value: object, low: int, high: int, name: str, *, nullable: bool = True) -> None:
    if value is None:
        if not nullable:
            raise ValueError(f"Campo obligatorio ausente: {name}")
        return
    if isinstance(value, bool) or not isinstance(value, int) or not (low <= value <= high):
        raise ValueError(f"Entero inválido en {name}: {value!r} (esperado {low}..{high})")


def _check_number(value: object, low: float | None, high: float | None, name: str) -> None:
    if value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"Número no finito en {name}: {value!r}")
    if low is not None and value < low - 1e-12:
        raise ValueError(f"Número por debajo de {low} en {name}: {value!r}")
    if high is not None and value > high + 1e-12:
        raise ValueError(f"Número por encima de {high} en {name}: {value!r}")


def _parse_set_field(value: object, name: str) -> list | None:
    if value is None:
        return None
    if isinstance(value, str):
        parsed = json.loads(value)
        if not isinstance(parsed, list):
            raise ValueError(f"{name} JSON debe ser una lista.")
        return parsed
    if isinstance(value, (list, tuple)):
        return list(value)
    raise ValueError(f"Tipo inválido para conjunto en {name}: {type(value).__name__}")


def validate_hm_profile(
    profile: Mapping[str, object],
    *,
    ruta_intereses: str | None = None,
    require_empty_scores: bool = False,
) -> None:
    """Valida una fila de t0_persona bajo el contrato v0.2-hm (fail-closed)."""
    _check_no_pii(profile.keys(), "t0_persona")
    expected = set(HM_PERSON_FIELDS)
    present_fields = {k for k in profile if k not in ("relationship_id", "person_id")}
    if present_fields != expected:
        raise ValueError(f"Campos T0 ausentes/desconocidos: {sorted(present_fields ^ expected)}")

    for name, spec in HM_PERSON_FIELDS.items():
        val = profile[name]
        if spec.kind == "integer":
            _check_int(val, int(spec.low), int(spec.high), name, nullable=spec.nullable)  # type: ignore[arg-type]
        elif spec.kind == "number":
            _check_number(val, spec.low, spec.high, name)
        elif spec.kind == "string":
            if val is not None and (not isinstance(val, str) or val not in spec.choices):
                raise ValueError(f"Categoría inválida en {name}: {val!r}")
        elif spec.kind == "array":
            items = _parse_set_field(val, name)
            if items is not None:
                if not items or len(items) != len(set(items)) or not all(x in spec.choices for x in items):
                    raise ValueError(f"Conjunto inválido en {name}: {items!r}")
        elif spec.kind == "array_or_integer":
            if val is None:
                continue
            if isinstance(val, int) and not isinstance(val, bool):
                _check_int(val, 1, 5, name)
            else:
                items = _parse_set_field(val, name)
                if not items or len(items) != len(set(items)):
                    raise ValueError(f"Conjunto inválido en {name}: {items!r}")
                for elem in items:
                    _check_int(elem, 1, 5, name, nullable=False)

    # Coherencia laboral (sector solo si trabaja)
    if profile["sector_profesional"] is not None and profile["situacion_laboral"] not in WORKING_SITUATIONS:
        raise ValueError("sector_profesional residual cuando situacion_laboral no implica empleo.")

    # Coherencia de intervalo de edad preferida
    lo, hi = profile["preferencia_edad_min"], profile["preferencia_edad_max"]
    if lo is not None and hi is not None and lo > hi:  # type: ignore[operator]
        raise ValueError(f"Rango de edad preferida invertido: {lo} > {hi}.")

    # Coherencia de ruta de intereses
    if ruta_intereses is not None:
        if ruta_intereses not in RUTA_INTERESES_CHOICES:
            raise ValueError(f"ruta_intereses inválida: {ruta_intereses!r}")
        indicators = [profile[k] for k in INTEREST_FIELDS_HM]
        if ruta_intereses in ("sin_recuerdo", "omision"):
            if any(v is not None for v in indicators):
                raise ValueError(f"Ruta {ruta_intereses!r} incompatible con indicadores presentes.")
        elif ruta_intereses in ("ceros", "ninguna"):
            if any(v != 0 for v in indicators):
                raise ValueError(f"Ruta {ruta_intereses!r} exige todos los intereses a 0.")
        elif ruta_intereses == "seleccion":
            if any(v is None for v in indicators) or sum(indicators) == 0:  # type: ignore[arg-type]
                raise ValueError("Ruta 'seleccion' exige los 13 indicadores binarios con al menos un 1.")

    # Coherencia de puntuaciones T0 calculadas
    if require_empty_scores:
        if any(profile[s] is not None for s in T0_SCORE_NAMES):
            raise ValueError("Se esperaban puntuaciones T0 vacías antes de calcular escalas.")
    else:
        computed, _ = score_t0_profile(profile)
        for s in T0_SCORE_NAMES:
            stored = profile[s]
            if stored is None:
                continue
            expected_val = computed[s]
            if expected_val is None or not math.isclose(float(stored), expected_val, abs_tol=1e-9):  # type: ignore[arg-type]
                raise ValueError(f"Puntuación T0 incoherente en {s}: {stored!r} != {expected_val!r}")


def compute_hm_components(
    relationships: Sequence[Mapping[str, object]],
) -> dict[str, str]:
    """Agrupa episodios en componentes conexas por persona (splits person-disjoint)."""
    by_person: dict[str, set[str]] = defaultdict(set)
    members: dict[str, tuple[str, str]] = {}
    for rel in relationships:
        rid = str(rel["relationship_id"])
        ph = str(rel["person_h_id"])
        pm = str(rel["person_m_id"])
        if ph == pm:
            raise ValueError(f"Relación {rid} enlaza a la misma persona consigo misma ({ph}).")
        members[rid] = (ph, pm)
        by_person[ph].add(rid)
        by_person[pm].add(rid)

    groups: dict[str, str] = {}
    comp_idx = 0
    for rid in sorted(members):
        if rid in groups:
            continue
        comp_idx += 1
        label = f"C{comp_idx:03d}"
        stack = [rid]
        while stack:
            node = stack.pop()
            if node in groups:
                continue
            groups[node] = label
            for person in members[node]:
                stack.extend(by_person[person] - groups.keys())
    return groups


def validate_hm_tables(
    tables: Mapping[str, Sequence[Mapping[str, object]]],
    *,
    allow_populated_q: bool = False,
) -> None:
    """Valida integridad referencial, privacidad y reglas v0.2-hm sobre las tablas."""
    required = ("Entrada", "control_respuesta", "t0_persona", "t1_persona", "relaciones")
    missing_tables = [t for t in required if t not in tables]
    if missing_tables:
        raise ValueError(f"Faltan tablas obligatorias del contrato v0.2-hm: {missing_tables}")

    for name in required:
        for row in tables[name]:
            _check_no_pii(row.keys(), name)

    entrada_by_resp: dict[str, Mapping[str, object]] = {}
    for row in tables["Entrada"]:
        rid = row.get("response_id")
        if not isinstance(rid, str) or not rid.strip() or rid in entrada_by_resp:
            raise ValueError(f"response_id ausente o duplicado en Entrada: {rid!r}")
        if row.get("dia_local") is not None:
            date.fromisoformat(str(row["dia_local"]))
        dist = row.get("distancia_declarada")
        _check_int(dist, 0, 4, "Entrada.distancia_declarada", nullable=True)
        entrada_by_resp[rid] = row

    ctrl_by_key: dict[tuple[str, str], Mapping[str, object]] = {}
    seen_resp: set[str] = set()
    for row in tables["control_respuesta"]:
        rel_id = row.get("relationship_id")
        pid = row.get("person_id")
        resp_id = row.get("response_id")
        role_hm = row.get("role_hm")
        if not all(isinstance(v, str) and v.strip() for v in (rel_id, pid, resp_id)):
            raise ValueError("Claves vacías en control_respuesta.")
        if role_hm not in ROLES_HM:
            raise ValueError(f"role_hm inválido en control_respuesta: {role_hm!r}")
        if resp_id not in entrada_by_resp or resp_id in seen_resp:
            raise ValueError(f"response_id sin correspondencia unívoca: {resp_id!r}")
        if row.get("consentimiento") is not True or row.get("respuesta_propia") is not True:
            raise ValueError(f"Consentimiento o autorrespuesta incumplidos en {resp_id}.")
        if row.get("estado_declarado") not in ESTADO_DECLARADO_CHOICES:
            raise ValueError(f"estado_declarado inválido en {resp_id}: {row.get('estado_declarado')!r}")
        datetime.fromisoformat(str(row["fecha_respuesta"]))
        key = (str(rel_id), str(pid))
        if key in ctrl_by_key:
            raise ValueError(f"Clave duplicada (relationship_id, person_id) en control_respuesta: {key}")
        ctrl_by_key[key] = row
        seen_resp.add(str(resp_id))

    if seen_resp != set(entrada_by_resp):
        raise ValueError("Entrada y control_respuesta no tienen correspondencia 1 a 1.")

    t0_by_key: dict[tuple[str, str], Mapping[str, object]] = {}
    for row in tables["t0_persona"]:
        key = (str(row.get("relationship_id", "")), str(row.get("person_id", "")))
        if key in t0_by_key or key not in ctrl_by_key:
            raise ValueError(f"Clave T0 duplicada o ausente de control_respuesta: {key}")
        ent = entrada_by_resp[str(ctrl_by_key[key]["response_id"])]
        validate_hm_profile(row, ruta_intereses=ent.get("ruta_intereses"))  # type: ignore[arg-type]
        t0_by_key[key] = row

    t1_by_key: dict[tuple[str, str], Mapping[str, object]] = {}
    for row in tables["t1_persona"]:
        key = (str(row.get("relationship_id", "")), str(row.get("person_id", "")))
        if key in t1_by_key or key not in ctrl_by_key:
            raise ValueError(f"Clave T1 duplicada o ausente de control_respuesta: {key}")
        ent = entrada_by_resp[str(ctrl_by_key[key]["response_id"])]
        ruta_t1 = str(ent.get("ruta_t1", ""))
        if ruta_t1 not in VALID_T1_ROUTES:
            raise ValueError(f"ruta_t1 inválida en Entrada: {ruta_t1!r}")
        ras_res = score_ras7(ruta_t1, [row.get(k) for k in RAS7_ITEMS])  # type: ignore[arg-type]
        stored_mean = row.get("satisfaccion_ras")
        if stored_mean is not None:
            if ras_res.mean is None or not math.isclose(float(stored_mean), ras_res.mean, abs_tol=1e-9):  # type: ignore[arg-type]
                raise ValueError(f"satisfaccion_ras incoherente para {key}: {stored_mean!r} != {ras_res.mean!r}")
        t1_by_key[key] = row

    if set(t0_by_key) != set(ctrl_by_key) or set(t1_by_key) != set(ctrl_by_key):
        raise ValueError("t0_persona, t1_persona y control_respuesta deben cubrir exactamente las mismas claves.")

    rel_ids: set[str] = set()
    unordered_pairs: Counter[frozenset[str]] = Counter()
    for rel in tables["relaciones"]:
        rid = str(rel.get("relationship_id", ""))
        ph = str(rel.get("person_h_id", ""))
        pm = str(rel.get("person_m_id", ""))
        if not all(v.strip() for v in (rid, ph, pm)):
            raise ValueError("Claves vacías en relaciones.")
        if rid in rel_ids:
            raise ValueError(f"relationship_id duplicado en relaciones: {rid}")
        if ph == pm:
            raise ValueError(f"Misma persona en H y M para {rid}")
        if (rid, ph) not in ctrl_by_key or (rid, pm) not in ctrl_by_key:
            raise ValueError(f"Miembros H/M de {rid} no existen en control_respuesta.")
        if ctrl_by_key[(rid, ph)]["role_hm"] != "H" or ctrl_by_key[(rid, pm)]["role_hm"] != "M":
            raise ValueError(f"Etiquetas de rol H/M inconsistentes en {rid}.")
        if rel.get("referente_satisfaccion") != "relacion_completa":
            raise ValueError(f"DEC-067 exige referente_satisfaccion='relacion_completa' en {rid}.")
        _check_int(rel.get("ruptura_observada"), 0, 1, "relaciones.ruptura_observada", nullable=False)
        _check_int(rel.get("distancia_inicial_tramo"), 0, 4, "relaciones.distancia_inicial_tramo", nullable=True)

        ent_h = entrada_by_resp[str(ctrl_by_key[(rid, ph)]["response_id"])]
        ent_m = entrada_by_resp[str(ctrl_by_key[(rid, pm)]["response_id"])]
        d_common = rel.get("distancia_inicial_tramo")
        if d_common is not None and not (ent_h.get("distancia_declarada") == ent_m.get("distancia_declarada") == d_common):
            raise ValueError(f"distancia_inicial_tramo contradice las declaraciones H/M en {rid}.")
        if not allow_populated_q and rel.get("q_sem") is not None:
            raise ValueError(
                f"q_sem debe quedar None en ingesta hasta habilitar cálculo M05_025 (DEC-073) / cierre con el tutor ({rid})."
            )

        pair_key = frozenset((ph, pm))
        unordered_pairs[pair_key] += 1
        if unordered_pairs[pair_key] > 1:
            raise ValueError(f"Par no ordenado repetido en relaciones (Q14/DEC-033): {sorted(pair_key)}")
        rel_ids.add(rid)


def export_hm_schema(path: str | Path) -> Path:
    """Exporta el JSON Schema Draft 2020-12 del contrato v0.2-hm (no toca el legado v0.1)."""
    properties: dict[str, dict] = {}
    required: list[str] = []
    for name, spec in HM_RELATIONSHIP_FIELDS.items():
        if not spec.nullable:
            required.append(name)
        prop: dict[str, object] = {
            "x-role": spec.role,
            "x-block": spec.block,
            "description": spec.description,
        }
        if spec.kind == "array":
            prop["type"] = ["array", "null"] if spec.nullable else "array"
            prop["items"] = {"type": "string", "enum": list(spec.choices)}
            prop["uniqueItems"] = True
        elif spec.kind == "array_or_integer":
            prop["oneOf"] = [
                {"type": "null"},
                {"type": "integer", "minimum": spec.low, "maximum": spec.high},
                {
                    "type": "array",
                    "items": {"type": "integer", "minimum": spec.low, "maximum": spec.high},
                    "uniqueItems": True,
                    "minItems": 1,
                },
            ]
        else:
            prop["type"] = [spec.kind, "null"] if spec.nullable else spec.kind
            if spec.low is not None:
                prop["minimum"] = spec.low
            if spec.high is not None:
                prop["maximum"] = spec.high
            if spec.choices:
                prop["enum"] = list(spec.choices) + ([None] if spec.nullable else [])
        properties[name] = prop

    document = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"Contrato relacional H/M {CONTRACT_VERSION}",
        "description": (
            "Contrato de recogida y preparación H/M (parejas heterosexuales con roles binarios H=hombre y M=mujer, "
            "DEC-049/DEC-072), redacción principal de Forms A (DEC-071) y jerarquía de Q (M05_025 principal, "
            "M01 baseline, PLS-SEM exploratorio; DEC-073). Separa estrictamente T0 y T1; q_sem permanece None "
            "por defecto en ingesta hasta cierre con el tutor."
        ),
        "type": "object",
        "additionalProperties": False,
        "required": required,
        "properties": properties,
    }
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target
