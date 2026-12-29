"""Derivados de pareja estrictamente T0 para el contrato H/M (integrado desde v043 T12.6.7/T12.7.2/T12.7.3).

Reglas de ingeniería científica:
- Todas las entradas proceden exclusivamente de campos T0_RAW / T0_SCORE.
- Nunca lee campos T1, RAS, ruptura, duración ni identificadores.
- Ningún ausente se imputa como cero.
- Jaccard sobre los 13 intereses (incl. mascotas) devuelve None ante unión vacía (0/0).
- `combinacion_estilos_conflicto` es invariante al intercambio H/M (catálogo de 15 categorías).
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations_with_replacement
import json
import math
import sys
from typing import Mapping, Sequence

from tfg.data.contract_hm import (
    ESTILO_CONFLICTO_CHOICES,
    HM_PERSON_FIELDS,
    HORARIO_VITAL_CHOICES,
    INTEREST_FIELDS_HM,
    OCIO_NOCTURNO_CHOICES,
    PREFERENCIA_MASCOTAS_CHOICES,
    RITMO_RELACION_CHOICES,
    VALUE_FIELDS_HM,
)
from tfg.data.scoring import T0_SCORE_NAMES, score_t0_profile

DIF_SOURCE_FIELDS: tuple[str, ...] = (
    "big_five_o",
    "big_five_c",
    "big_five_e",
    "big_five_a",
    "big_five_n",
    "apego_ansiedad",
    "apego_evitacion",
    *VALUE_FIELDS_HM,
)
COINCIDE_FIELDS: tuple[str, ...] = ("modelo_relacion", "deseo_hijos", "actitud_matrimonio")
CONFLICT_CATALOG: tuple[str, ...] = tuple(
    "__".join(pair) for pair in combinations_with_replacement(ESTILO_CONFLICTO_CHOICES, 2)
)

HM_DERIVED_LINEAGE: dict[str, tuple[str, ...]] = {
    **{f"dif_abs_{k}": (f"h_{k}", f"m_{k}") for k in DIF_SOURCE_FIELDS},
    **{f"coincide_{k}": (f"h_{k}", f"m_{k}") for k in COINCIDE_FIELDS},
    "jaccard_intereses": tuple(f"{p}_{k}" for p in ("h", "m") for k in INTEREST_FIELDS_HM),
    "ajuste_edad": (
        "h_edad",
        "h_preferencia_edad_min",
        "h_preferencia_edad_max",
        "m_edad",
        "m_preferencia_edad_min",
        "m_preferencia_edad_max",
    ),
    "desviacion_edad_H": ("m_edad", "h_preferencia_edad_min", "h_preferencia_edad_max"),
    "desviacion_edad_M": ("h_edad", "m_preferencia_edad_min", "m_preferencia_edad_max"),
    "ajuste_distancia": ("distancia_inicial_tramo", "h_distancia_maxima_km", "m_distancia_maxima_km"),
    "exceso_distancia_H": ("distancia_inicial_tramo", "h_distancia_maxima_km"),
    "exceso_distancia_M": ("distancia_inicial_tramo", "m_distancia_maxima_km"),
    "ajuste_ocio_nocturno": (
        "h_frecuencia_ocio_nocturno",
        "h_preferencia_ocio_nocturno_pareja",
        "m_frecuencia_ocio_nocturno",
        "m_preferencia_ocio_nocturno_pareja",
    ),
    "semejanza_ocio_nocturno": ("h_frecuencia_ocio_nocturno", "m_frecuencia_ocio_nocturno"),
    "desviacion_abs_ocio_nocturno_H": ("m_frecuencia_ocio_nocturno", "h_preferencia_ocio_nocturno_pareja"),
    "desviacion_abs_ocio_nocturno_M": ("h_frecuencia_ocio_nocturno", "m_preferencia_ocio_nocturno_pareja"),
    "desviacion_signo_ocio_nocturno_H": ("m_frecuencia_ocio_nocturno", "h_preferencia_ocio_nocturno_pareja"),
    "desviacion_signo_ocio_nocturno_M": ("h_frecuencia_ocio_nocturno", "m_preferencia_ocio_nocturno_pareja"),
    "ajuste_mascotas": ("h_preferencia_mascotas", "m_preferencia_mascotas"),
    "semejanza_interes_mascotas": ("h_interes_mascotas", "m_interes_mascotas"),
    "ajuste_rutina": (
        "h_horario_vital",
        "h_preferencia_rutina_pareja",
        "m_horario_vital",
        "m_preferencia_rutina_pareja",
    ),
    "semejanza_rutina": ("h_horario_vital", "m_horario_vital"),
    "desviacion_abs_rutina_H": ("m_horario_vital", "h_preferencia_rutina_pareja"),
    "desviacion_abs_rutina_M": ("h_horario_vital", "m_preferencia_rutina_pareja"),
    "desviacion_signo_rutina_H": ("m_horario_vital", "h_preferencia_rutina_pareja"),
    "desviacion_signo_rutina_M": ("h_horario_vital", "m_preferencia_rutina_pareja"),
    "ajuste_valor_familia": (
        "h_valor_familia",
        "h_preferencia_valor_familia_pareja",
        "m_valor_familia",
        "m_preferencia_valor_familia_pareja",
    ),
    "cumple_exacto_valor_familia_H": ("m_valor_familia", "h_preferencia_valor_familia_pareja"),
    "cumple_exacto_valor_familia_M": ("h_valor_familia", "m_preferencia_valor_familia_pareja"),
    "desviacion_abs_valor_familia_H": ("m_valor_familia", "h_preferencia_valor_familia_pareja"),
    "desviacion_abs_valor_familia_M": ("h_valor_familia", "m_preferencia_valor_familia_pareja"),
    "desviacion_signo_valor_familia_H": ("m_valor_familia", "h_preferencia_valor_familia_pareja"),
    "desviacion_signo_valor_familia_M": ("h_valor_familia", "m_preferencia_valor_familia_pareja"),
    "semejanza_ritmo_relacion": ("h_ritmo_relacion", "m_ritmo_relacion"),
    "coincide_ritmo_relacion": ("h_ritmo_relacion", "m_ritmo_relacion"),
    "dif_abs_ritmo_relacion": ("h_ritmo_relacion", "m_ritmo_relacion"),
    "combinacion_estilos_conflicto": ("h_estilo_conflicto", "m_estilo_conflicto"),
}


def _check_positive_finite(val: float, name: str) -> None:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val <= 0:
        raise ValueError(f"{name} debe ser un número positivo finito: {val!r}")


def compute_jaccard_13(
    indicators_h: Sequence[int | None],
    indicators_m: Sequence[int | None],
) -> tuple[float | None, int | None, int | None]:
    """Jaccard sobre 13 intereses (T12.7.3). Unión vacía o dato faltante -> None."""
    if len(indicators_h) != 13 or len(indicators_m) != 13:
        raise ValueError("Se requieren exactamente 13 indicadores de intereses por miembro.")
    for seq in (indicators_h, indicators_m):
        for v in seq:
            if v is not None and (isinstance(v, bool) or v not in (0, 1)):
                raise ValueError(f"Indicador de interés inválido: {v!r}")
    if any(v is None for v in indicators_h) or any(v is None for v in indicators_m):
        cnt_h = None if any(v is None for v in indicators_h) else sum(indicators_h)  # type: ignore[arg-type]
        cnt_m = None if any(v is None for v in indicators_m) else sum(indicators_m)  # type: ignore[arg-type]
        return None, cnt_h, cnt_m
    set_h = {i for i, v in enumerate(indicators_h) if v == 1}
    set_m = {i for i, v in enumerate(indicators_m) if v == 1}
    union = set_h | set_m
    if not union:
        return None, 0, 0
    return len(set_h & set_m) / len(union), len(set_h), len(set_m)


def evaluate_age_deviation(
    partner_age: int | None,
    pref_min: int | None,
    pref_max: int | None,
) -> tuple[int | None, str]:
    """Desviación en años respecto al intervalo preferido (T12.6.7 / DISC-01)."""
    for val in (partner_age, pref_min, pref_max):
        if val is not None and (isinstance(val, bool) or not isinstance(val, int) or val < 18):
            raise ValueError(f"Dato de edad fuera de dominio (>=18 entero): {val!r}")
    if pref_min is not None and pref_max is not None and pref_min > pref_max:
        raise ValueError(f"Intervalo de edad invertido: {pref_min} > {pref_max}")
    if partner_age is None:
        return None, "Falta la edad de la otra persona."
    if pref_min is None and pref_max is None:
        return 0, "Sin límite de edad declarado (ambos límites en blanco según instrucción de Forms)."
    if pref_min is None:
        return int(max(0, partner_age - pref_max)), "Solo se aplica el máximo."  # type: ignore[operator]
    if pref_max is None:
        return int(max(0, pref_min - partner_age)), "Solo se aplica el mínimo."
    return int(max(0, pref_min - partner_age, partner_age - pref_max)), "Se aplican ambos límites inclusive."


def evaluate_age_fit(
    age_h: int | None,
    min_h: int | None,
    max_h: int | None,
    age_m: int | None,
    min_m: int | None,
    max_m: int | None,
    *,
    tau: float = 2.0,
) -> tuple[float | None, int | None, int | None]:
    _check_positive_finite(tau, "tau")
    dh, _ = evaluate_age_deviation(age_m, min_h, max_h)
    dm, _ = evaluate_age_deviation(age_h, min_m, max_m)
    if dh is None or dm is None:
        return None, dh, dm
    fit = math.exp(-((dh + dm) / 2.0) / tau)
    if fit < sys.float_info.min:
        raise ValueError("ajuste_edad por debajo del mínimo representable; revisar tau.")
    return fit, dh, dm


def evaluate_distance_fit(
    dist_h: int | None,
    dist_m: int | None,
    common_dist: int | None,
    limit_h: int | None,
    limit_m: int | None,
    *,
    alpha: float = 0.7,
) -> tuple[float | None, int | None, int | None, str]:
    """Evalúa ajuste exponencial sobre tramos 0..4 y límites 0..5 (5 = sin límite)."""
    _check_positive_finite(alpha, "alpha")
    for v in (dist_h, dist_m, common_dist):
        if v is not None and (isinstance(v, bool) or not isinstance(v, int) or v not in range(5)):
            raise ValueError(f"Tramo de distancia fuera de 0..4: {v!r}")
    for lim in (limit_h, limit_m):
        if lim is not None and (isinstance(lim, bool) or not isinstance(lim, int) or lim not in range(6)):
            raise ValueError(f"Límite de distancia fuera de 0..5: {lim!r}")
    if common_dist is not None and not (dist_h == dist_m == common_dist):
        raise ValueError("Tramo común incompatible con las declaraciones individuales.")
    if dist_h is None or dist_m is None:
        return None, None, None, "Falta al menos una declaración de distancia."
    if dist_h != dist_m:
        return None, None, None, "Declaraciones de distancia discordantes; revisar sin promediar."
    if common_dist is None:
        return None, None, None, "Declaraciones coincidentes pero tramo común no consolidado."

    def _excess(limit: int | None) -> int | None:
        if limit is None:
            return None
        return 0 if limit == 5 else max(0, common_dist - limit)

    eh, em = _excess(limit_h), _excess(limit_m)
    if eh is None or em is None:
        return None, eh, em, "Falta al menos un límite individual."
    fit = math.exp(-alpha * ((eh + em) / 2.0))
    return fit, eh, em, f"Índice exponencial con alpha={alpha:g}."


def _evaluate_ordinal_pair(
    own_h: int | None,
    pref_h: int | None,
    own_m: int | None,
    pref_m: int | None,
    scale_span: int = 4,
) -> tuple[float | None, float | None, int | None, int | None, int | None, int | None]:
    def _dir(real: int | None, pref: int | None) -> tuple[int | None, int | None, float | None]:
        if real is None or pref is None:
            return None, None, None
        diff = real - pref
        adiff = abs(diff)
        return diff, adiff, 1.0 - adiff / scale_span

    sem = _dir(own_h, own_m)[2]
    sh, ah, ih = _dir(own_m, pref_h)
    sm, am, im = _dir(own_h, pref_m)
    fit = None if ih is None or im is None else math.sqrt(ih * im)
    return fit, sem, ah, am, sh, sm


def evaluate_family_value_fit(
    val_h: int | None,
    pref_h: int | Sequence[int] | str | None,
    val_m: int | None,
    pref_m: int | Sequence[int] | str | None,
) -> dict[str, float | int | None]:
    """Soporta tanto preferencia escalar 1..5 (V02) como conjunto de niveles 1..5 (Forms A V01)."""

    def _normalize_pref(raw: object) -> tuple[int, ...] | None:
        if raw is None:
            return None
        if isinstance(raw, int) and not isinstance(raw, bool):
            if 1 <= raw <= 5:
                return (raw,)
            raise ValueError(f"Preferencia valor familia fuera de 1..5: {raw!r}")
        if isinstance(raw, str):
            raw = json.loads(raw)
        if isinstance(raw, (list, tuple)):
            out = []
            for x in raw:
                if isinstance(x, bool) or not isinstance(x, int) or not (1 <= x <= 5):
                    raise ValueError(f"Elemento inválido en preferencia_valor_familia_pareja: {x!r}")
                out.append(x)
            if not out:
                return None
            return tuple(sorted(set(out)))
        raise ValueError(f"Tipo inválido en preferencia_valor_familia_pareja: {type(raw).__name__}")

    def _eval_side(partner_val: int | None, accepted: tuple[int, ...] | None) -> tuple[int | None, int | None, int | None, float | None]:
        if partner_val is None or accepted is None:
            return None, None, None, None
        if isinstance(partner_val, bool) or not isinstance(partner_val, int) or not (1 <= partner_val <= 5):
            raise ValueError(f"valor_familia inválido: {partner_val!r}")
        exact = int(partner_val in accepted)
        # Distancia ordinal mínima a cualquier nivel aceptado; para conjunto unitario coincide 100% con V02.
        nearest = min(accepted, key=lambda v: (abs(partner_val - v), v))
        signed = partner_val - nearest
        abs_diff = abs(signed)
        score = 1.0 - abs_diff / 4.0
        return exact, abs_diff, signed, score

    acc_h = _normalize_pref(pref_h)
    acc_m = _normalize_pref(pref_m)
    eh, ah, sh, ih = _eval_side(val_m, acc_h)
    em, am, sm, im = _eval_side(val_h, acc_m)
    fit = None if ih is None or im is None else math.sqrt(ih * im)
    return {
        "ajuste_valor_familia": fit,
        "cumple_exacto_valor_familia_H": eh,
        "cumple_exacto_valor_familia_M": em,
        "desviacion_abs_valor_familia_H": ah,
        "desviacion_abs_valor_familia_M": am,
        "desviacion_signo_valor_familia_H": sh,
        "desviacion_signo_valor_familia_M": sm,
    }


def combine_conflict_styles(style_h: str | None, style_m: str | None) -> str | None:
    """Combinación simétrica (orden alfabético) de estilos de conflicto (T12.7.2)."""
    for v in (style_h, style_m):
        if v is not None and (not isinstance(v, str) or v not in ESTILO_CONFLICTO_CHOICES):
            raise ValueError(f"Estilo de conflicto inválido: {v!r}")
    if style_h is None or style_m is None:
        return None
    return "__".join(sorted((style_h, style_m)))


def _exact_t0_scores(profile: Mapping[str, object]) -> dict[str, Fraction | None]:
    _, details = score_t0_profile(profile)
    return {d.field: d.mean_exact for d in details}


def compute_hm_pair_features(
    profile_h: Mapping[str, object],
    profile_m: Mapping[str, object],
    *,
    distance_tramo_h: int | None = None,
    distance_tramo_m: int | None = None,
    common_distance_tramo: int | None = None,
    tau: float = 2.0,
    alpha: float = 0.7,
    ritmo_control_only: bool = False,
) -> tuple[dict[str, float | int | str | None], dict[str, tuple[str, ...]], dict[str, object]]:
    """Calcula el conjunto completo de derivados de pareja T0 para una díada H/M."""
    scores_h = _exact_t0_scores(profile_h)
    scores_m = _exact_t0_scores(profile_m)

    out: dict[str, float | int | str | None] = {}

    # 1. 15 diferencias absolutas (5 Big Five + 2 Apego + 8 Valores)
    for k in DIF_SOURCE_FIELDS:
        vh = scores_h[k] if k in T0_SCORE_NAMES else profile_h.get(k)
        vm = scores_m[k] if k in T0_SCORE_NAMES else profile_m.get(k)
        if vh is None or vm is None:
            out[f"dif_abs_{k}"] = None
        else:
            diff = abs(vh - vm)  # type: ignore[operator]
            out[f"dif_abs_{k}"] = float(diff) if isinstance(diff, Fraction) else diff

    # 2. 3 coincidencias de proyecto vital (indecisión -> None)
    for k in COINCIDE_FIELDS:
        vh, vm = profile_h.get(k), profile_m.get(k)
        if vh in (None, "no_decidido") or vm in (None, "no_decidido"):
            out[f"coincide_{k}"] = None
        else:
            out[f"coincide_{k}"] = int(vh == vm)

    # 3. Jaccard sobre los 13 intereses (incl. mascotas)
    jacc, cnt_h, cnt_m = compute_jaccard_13(
        [profile_h.get(k) for k in INTEREST_FIELDS_HM],  # type: ignore[arg-type]
        [profile_m.get(k) for k in INTEREST_FIELDS_HM],  # type: ignore[arg-type]
    )
    out["jaccard_intereses"] = jacc

    # 4. Ajuste de edad
    aj_edad, dh, dm = evaluate_age_fit(
        profile_h.get("edad"),  # type: ignore[arg-type]
        profile_h.get("preferencia_edad_min"),  # type: ignore[arg-type]
        profile_h.get("preferencia_edad_max"),  # type: ignore[arg-type]
        profile_m.get("edad"),  # type: ignore[arg-type]
        profile_m.get("preferencia_edad_min"),  # type: ignore[arg-type]
        profile_m.get("preferencia_edad_max"),  # type: ignore[arg-type]
        tau=tau,
    )
    out["ajuste_edad"] = aj_edad
    out["desviacion_edad_H"] = dh
    out["desviacion_edad_M"] = dm

    # 5. Ajuste de distancia
    aj_dist, eh, em, dist_note = evaluate_distance_fit(
        distance_tramo_h,
        distance_tramo_m,
        common_distance_tramo,
        profile_h.get("distancia_maxima_km"),  # type: ignore[arg-type]
        profile_m.get("distancia_maxima_km"),  # type: ignore[arg-type]
        alpha=alpha,
    )
    out["ajuste_distancia"] = aj_dist
    out["exceso_distancia_H"] = eh
    out["exceso_distancia_M"] = em

    # 6. Ocio nocturno
    def _code(val: object, scale: tuple[str, ...], field: str) -> int | None:
        if val is None:
            return None
        if not isinstance(val, str) or val not in scale:
            raise ValueError(f"Categoría inválida en {field}: {val!r}")
        return scale.index(val)

    aj_ocio, sem_ocio, ah_ocio, am_ocio, sh_ocio, sm_ocio = _evaluate_ordinal_pair(
        _code(profile_h.get("frecuencia_ocio_nocturno"), OCIO_NOCTURNO_CHOICES, "frecuencia_ocio_nocturno"),
        _code(profile_h.get("preferencia_ocio_nocturno_pareja"), OCIO_NOCTURNO_CHOICES, "preferencia_ocio_nocturno_pareja"),
        _code(profile_m.get("frecuencia_ocio_nocturno"), OCIO_NOCTURNO_CHOICES, "frecuencia_ocio_nocturno"),
        _code(profile_m.get("preferencia_ocio_nocturno_pareja"), OCIO_NOCTURNO_CHOICES, "preferencia_ocio_nocturno_pareja"),
    )
    out["ajuste_ocio_nocturno"] = aj_ocio
    out["semejanza_ocio_nocturno"] = sem_ocio
    out["desviacion_abs_ocio_nocturno_H"] = ah_ocio
    out["desviacion_abs_ocio_nocturno_M"] = am_ocio
    out["desviacion_signo_ocio_nocturno_H"] = sh_ocio
    out["desviacion_signo_ocio_nocturno_M"] = sm_ocio

    # 7. Mascotas (convivencia BR + semejanza interés BH)
    bh_h, bh_m = profile_h.get("interes_mascotas"), profile_m.get("interes_mascotas")
    br_h, br_m = profile_h.get("preferencia_mascotas"), profile_m.get("preferencia_mascotas")
    for br in (br_h, br_m):
        if br is not None and br not in PREFERENCIA_MASCOTAS_CHOICES:
            raise ValueError(f"Categoría inválida en preferencia_mascotas: {br!r}")
    out["semejanza_interes_mascotas"] = None if None in (bh_h, bh_m) else int(bh_h == bh_m)
    if None in (br_h, br_m) or "no_decidido" in (br_h, br_m):
        out["ajuste_mascotas"] = None
    else:
        out["ajuste_mascotas"] = int(br_h == br_m or "indiferente" in (br_h, br_m))

    # 8. Rutina / horario vital
    aj_rut, sem_rut, ah_rut, am_rut, sh_rut, sm_rut = _evaluate_ordinal_pair(
        _code(profile_h.get("horario_vital"), HORARIO_VITAL_CHOICES, "horario_vital"),
        _code(profile_h.get("preferencia_rutina_pareja"), HORARIO_VITAL_CHOICES, "preferencia_rutina_pareja"),
        _code(profile_m.get("horario_vital"), HORARIO_VITAL_CHOICES, "horario_vital"),
        _code(profile_m.get("preferencia_rutina_pareja"), HORARIO_VITAL_CHOICES, "preferencia_rutina_pareja"),
    )
    out["ajuste_rutina"] = aj_rut
    out["semejanza_rutina"] = sem_rut
    out["desviacion_abs_rutina_H"] = ah_rut
    out["desviacion_abs_rutina_M"] = am_rut
    out["desviacion_signo_rutina_H"] = sh_rut
    out["desviacion_signo_rutina_M"] = sm_rut

    # 9. Valor familia
    fam = evaluate_family_value_fit(
        profile_h.get("valor_familia"),  # type: ignore[arg-type]
        profile_h.get("preferencia_valor_familia_pareja"),  # type: ignore[arg-type]
        profile_m.get("valor_familia"),  # type: ignore[arg-type]
        profile_m.get("preferencia_valor_familia_pareja"),  # type: ignore[arg-type]
    )
    out.update(fam)

    # 10. Ritmo de relación
    rh = _code(profile_h.get("ritmo_relacion"), RITMO_RELACION_CHOICES, "ritmo_relacion")
    rm = _code(profile_m.get("ritmo_relacion"), RITMO_RELACION_CHOICES, "ritmo_relacion")
    if ritmo_control_only or rh is None or rm is None:
        out["semejanza_ritmo_relacion"] = None
        out["coincide_ritmo_relacion"] = None
        out["dif_abs_ritmo_relacion"] = None
    else:
        dr = abs(rh - rm)
        out["semejanza_ritmo_relacion"] = 1.0 - dr / 2.0
        out["coincide_ritmo_relacion"] = int(dr == 0)
        out["dif_abs_ritmo_relacion"] = dr

    # 11. Combinación simétrica de estilos de conflicto
    out["combinacion_estilos_conflicto"] = combine_conflict_styles(
        profile_h.get("estilo_conflicto"),  # type: ignore[arg-type]
        profile_m.get("estilo_conflicto"),  # type: ignore[arg-type]
    )

    assert_hm_t0_contract(out.keys(), HM_DERIVED_LINEAGE)
    diagnostics = {
        "n_interests_h": cnt_h,
        "n_interests_m": cnt_m,
        "distance_note": dist_note,
        "par_estilo_conflicto_control": (
            None
            if profile_h.get("estilo_conflicto") is None or profile_m.get("estilo_conflicto") is None
            else f"{profile_h['estilo_conflicto']}__{profile_m['estilo_conflicto']}"
        ),
    }
    return out, dict(HM_DERIVED_LINEAGE), diagnostics


def assert_hm_t0_contract(
    columns: Sequence[str] | set[str] | object,
    lineage: Mapping[str, tuple[str, ...]] = HM_DERIVED_LINEAGE,
) -> None:
    """Falla si cualquier columna derivada no tiene linaje exclusivamente T0."""
    allowed_sources = {"distancia_inicial_tramo"}
    for prefix in ("h", "m"):
        for name, spec in HM_PERSON_FIELDS.items():
            if spec.role in ("T0_RAW", "T0_SCORE"):
                allowed_sources.add(f"{prefix}_{name}")

    for col in columns:  # type: ignore[union-attr]
        if col not in lineage or not lineage[col]:
            raise ValueError(f"Feature derivada no registrada o sin linaje T0: {col!r}")
        bad = [s for s in lineage[col] if s not in allowed_sources]
        if bad:
            raise ValueError(f"Fuga T1/control detectada en linaje de {col!r}: {bad}")
