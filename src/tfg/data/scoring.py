"""Puntuación psicométrica individual (TIPI-SPA v2, Spanish ECR-12 2023 y RAS-7 Moral 2008).

Integrado desde v043 (T12.4.4). Reglas metodológicas vigentes:
- Separación estricta T0 (TIPI, ECR-12) y T1 (RAS-7 global, DEC-066/DEC-067).
- Sin imputación de ítems faltantes: si falta cualquier ítem de una dimensión,
  su media queda en None.
- Sin redondeo previo: se conserva precisión completa en memoria/almacenamiento.
- No calcula Q ni asigna ras_valid.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

TIPI_ITEMS: tuple[str, ...] = tuple(f"tipi_{i:02d}" for i in range(1, 11))
ECR12_ITEMS: tuple[str, ...] = tuple(f"ecr12_{i:02d}" for i in range(1, 13))
RAS7_ITEMS: tuple[str, ...] = tuple(f"ras7_{i:02d}" for i in range(1, 8))

# Índice negativo indica invertir (8 - x) en escala 1..7 antes de promediar.
# Orden ECR-12 correspondiente a Guzmán-González et al. (2023), Tabla 1.
# TIPI big_five_n expresa neuroticismo (= 8 - estabilidad emocional).
T0_SCORING_KEY: tuple[tuple[str, str, str, tuple[int, ...]], ...] = (
    ("big_five_e", "Extraversión", "TIPI", (1, -6)),
    ("big_five_a", "Afabilidad", "TIPI", (-2, 7)),
    ("big_five_c", "Responsabilidad", "TIPI", (3, -8)),
    ("big_five_n", "Neuroticismo", "TIPI", (4, -9)),
    ("big_five_o", "Apertura", "TIPI", (5, -10)),
    ("apego_ansiedad", "Ansiedad de apego", "ECR-12", (2, 3, 7, 8, 10, 12)),
    ("apego_evitacion", "Evitación de apego", "ECR-12", (1, 4, 5, 6, 9, -11)),
)
T0_SCORE_NAMES: tuple[str, ...] = tuple(entry[0] for entry in T0_SCORING_KEY)

RAS7_REVERSE_ITEMS: tuple[int, ...] = (4, 7)
VALID_T1_ROUTES: tuple[str, ...] = ("valora", "sin_recuerdo", "omision")


@dataclass(frozen=True)
class ScaleDimensionDetail:
    field: str
    label: str
    scale: str
    present: int
    required: int
    oriented_sum: int | None
    mean_exact: Fraction | None
    missing_items: tuple[int, ...]

    @property
    def mean(self) -> float | None:
        return None if self.mean_exact is None else float(self.mean_exact)


@dataclass(frozen=True)
class RasScoreResult:
    route: str
    present_count: int
    status: str
    oriented_items: tuple[int, ...] | None
    oriented_sum: int | None
    mean_exact: Fraction | None

    @property
    def mean(self) -> float | None:
        return None if self.mean_exact is None else float(self.mean_exact)


def _validate_likert_item(value: object, high: int, label: str = "Ítem") -> int | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f"{label} booleano no permitido.")
    if isinstance(value, int):
        if 1 <= value <= high:
            return value
        raise ValueError(f"{label} fuera de rango 1..{high}: {value!r}.")
    if isinstance(value, float) and value.is_integer() and 1 <= int(value) <= high:
        return int(value)
    raise ValueError(f"{label} fuera de rango o no entero en 1..{high}: {value!r}.")


def score_t0_scales(
    tipi_values: Sequence[int | None],
    ecr12_values: Sequence[int | None],
) -> tuple[dict[str, float | None], tuple[ScaleDimensionDetail, ...]]:
    """Calcula las 7 medias individuales T0 (5 Big Five + 2 Apego) en escala 1..7."""
    if len(tipi_values) != 10 or len(ecr12_values) != 12:
        raise ValueError("Se requieren exactamente 10 ítems TIPI y 12 ítems ECR-12.")
    tipi = tuple(_validate_likert_item(v, 7, f"tipi_{i:02d}") for i, v in enumerate(tipi_values, 1))
    ecr = tuple(_validate_likert_item(v, 7, f"ecr12_{i:02d}") for i, v in enumerate(ecr12_values, 1))

    scores: dict[str, float | None] = {}
    details: list[ScaleDimensionDetail] = []
    for field, label, scale, item_spec in T0_SCORING_KEY:
        vector = tipi if scale == "TIPI" else ecr
        raw = [vector[abs(idx) - 1] for idx in item_spec]
        missing = tuple(abs(idx) for idx, val in zip(item_spec, raw) if val is None)
        if missing:
            oriented_sum = None
            mean_exact = None
        else:
            oriented = [8 - val if idx < 0 else val for idx, val in zip(item_spec, raw)]  # type: ignore[operator]
            oriented_sum = sum(oriented)
            mean_exact = Fraction(oriented_sum, len(item_spec))
        scores[field] = None if mean_exact is None else float(mean_exact)
        details.append(
            ScaleDimensionDetail(
                field=field,
                label=label,
                scale=scale,
                present=len(item_spec) - len(missing),
                required=len(item_spec),
                oriented_sum=oriented_sum,
                mean_exact=mean_exact,
                missing_items=missing,
            )
        )
    return scores, tuple(details)


def score_t0_profile(
    profile: Mapping[str, object],
) -> tuple[dict[str, float | None], tuple[ScaleDimensionDetail, ...]]:
    """Extrae ítems TIPI/ECR-12 desde un diccionario de perfil T0 y devuelve sus 7 medias."""
    missing_keys = [k for k in (*TIPI_ITEMS, *ECR12_ITEMS) if k not in profile]
    if missing_keys:
        raise ValueError(f"Faltan columnas de escalas T0: {missing_keys}")
    return score_t0_scales(
        [profile[k] for k in TIPI_ITEMS],  # type: ignore[arg-type]
        [profile[k] for k in ECR12_ITEMS],  # type: ignore[arg-type]
    )


def orient_ras7(values: Sequence[int]) -> tuple[int, ...]:
    """Valida 7 ítems RAS completos (1..5) e invierte una sola vez los ítems 4 y 7 (6 - x)."""
    if len(values) != 7:
        raise ValueError("Se requieren exactamente 7 ítems RAS.")
    clean = []
    for idx, raw in enumerate(values, 1):
        val = _validate_likert_item(raw, 5, f"ras7_{idx:02d}")
        if val is None:
            raise ValueError(f"Falta el ítem ras7_{idx:02d}; no se imputan respuestas RAS.")
        clean.append(6 - val if idx in RAS7_REVERSE_ITEMS else val)
    return tuple(clean)


def score_ras7(route: str, values: Sequence[int | None]) -> RasScoreResult:
    """Evalúa la ruta T1 y puntúa RAS-7 (escala 1..5) solo con 7/7 ítems válidos."""
    if len(values) != 7:
        raise ValueError("Número de ítems RAS incorrecto (deben ser 7).")
    clean = tuple(_validate_likert_item(v, 5, f"ras7_{i:02d}") for i, v in enumerate(values, 1))
    present = sum(v is not None for v in clean)

    if route == "valora":
        if present < 7:
            return RasScoreResult(
                route=route,
                present_count=present,
                status="incompleta_sin_imputar",
                oriented_items=None,
                oriented_sum=None,
                mean_exact=None,
            )
        oriented = orient_ras7([v for v in clean if v is not None])
        total = sum(oriented)
        return RasScoreResult(
            route=route,
            present_count=7,
            status="completa_7_de_7",
            oriented_items=oriented,
            oriented_sum=total,
            mean_exact=Fraction(total, 7),
        )

    if route in ("sin_recuerdo", "omision"):
        if present != 0:
            raise ValueError(f"Ruta T1 {route!r} incompatible con {present} ítems RAS presentes.")
        status = "salto_sin_recuerdo" if route == "sin_recuerdo" else "salto_omision"
        return RasScoreResult(
            route=route,
            present_count=0,
            status=status,
            oriented_items=None,
            oriented_sum=None,
            mean_exact=None,
        )

    raise ValueError(f"Ruta T1 no reconocida: {route!r}.")
