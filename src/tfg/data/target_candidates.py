"""Especificaciones y evaluadores de reglas candidatas de T1/Q (M00–M10 de v043).

Integrado desde MANUAL/SCRIPTS/custodia/V04/v043/tfg_procesamiento/{modelos,descriptivas,sensibilidad}.py.
Ninguna regla figura como Q definitiva ratificada: este módulo expone el catálogo de
especificaciones, los agregadores descriptivos/compuestos y las métricas de concordancia
de orden para análisis de sensibilidad y futuras evaluaciones una vez ratificado el estimando.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import comb, isfinite, sqrt
from statistics import correlation, fmean
from typing import Sequence

from tfg.data.scoring import orient_ras7


@dataclass(frozen=True)
class CandidateTargetSpec:
    code: str
    family: str
    name: str
    input_matrix: str
    rule: str
    caution: str
    ratified: bool = False


CANDIDATE_MODELS: tuple[CandidateTargetSpec, ...] = (
    CandidateTargetSpec(
        "M00",
        "Referencia",
        "Dos resultados individuales",
        "MEDIAS",
        "Conservar las dos medias individuales. Comparar un modelo con dos salidas, sin imponer Q.",
        "Dos perspectivas. No existe una etiqueta única en esta referencia.",
    ),
    CandidateTargetSpec(
        "M01",
        "Descriptivo",
        "Media aritmética",
        "MEDIAS",
        "Dar el mismo peso a las dos satisfacciones orientadas y llevar la media a la escala 0–100.",
        "Una valoración alta compensa una baja. Mantener el desacuerdo por separado.",
    ),
    CandidateTargetSpec(
        "M02",
        "Descriptivo",
        "Mínimo",
        "MEDIAS",
        "Tomar la menor de las dos satisfacciones (escala 0–100).",
        "Representa al miembro menos satisfecho. Sensible a un informe extremo.",
    ),
    CandidateTargetSpec(
        "M03",
        "Sensibilidad",
        "Media geométrica",
        "MEDIAS",
        "Transformar cada media individual con los límites teóricos y tomar la raíz del producto.",
        "Un cero domina. El origen de la escala (A: 0–100 vs B: 1–5) cambia el orden.",
    ),
    CandidateTargetSpec(
        "M04",
        "Sensibilidad",
        "Media armónica",
        "MEDIAS",
        "Usar el doble del producto dividido por la suma (continuidad 0/0 -> 0).",
        "Da más peso al extremo bajo. El legado v0.1 no determina el objetivo actual.",
    ),
    CandidateTargetSpec(
        "M05",
        "Sensibilidad",
        "Media con peso al mínimo",
        "MEDIAS",
        "Combinar media y mínimo con un peso fijado antes del análisis: (1 - w)*media + w*min.",
        "Familia entre M01 y M02. Nunca escoger el peso según el rendimiento predictivo de X.",
    ),
    CandidateTargetSpec(
        "M06",
        "SEM",
        "AFC ordinal diádico",
        "ITEMS",
        "Estimar dos factores correlacionados con 7 ítems por miembro; contrastar cargas y umbrales.",
        "Mantiene ambas perspectivas; la agregación requiere una decisión adicional al ajuste.",
    ),
    CandidateTargetSpec(
        "M07",
        "SEM",
        "Factor común de la pareja",
        "ITEMS",
        "Contrastar un factor bilateral medido por los 14 ítems si identificación e interpretación se sostienen.",
        "Contrastar la pérdida de diferencias individuales frente a M06.",
    ),
    CandidateTargetSpec(
        "M08",
        "SEM exploratorio",
        "Bifactor diádico",
        "ITEMS",
        "Explorar un componente general y componentes específicos por miembro.",
        "Con dos bloques puede faltar identificación; exigir demostración y simulación o descartarlo.",
    ),
    CandidateTargetSpec(
        "M09",
        "TRI",
        "Respuesta graduada ordinal",
        "ITEMS",
        "Calibrar categorías ordenadas y estimar dos posiciones latentes en métrica común antes de agregar.",
        "Modelar dependencia diádica; requiere soporte por categoría y miembro.",
    ),
    CandidateTargetSpec(
        "M10",
        "Compuesto exploratorio",
        "Compuesto con pesos prefijados",
        "ITEMS",
        "Aplicar un mismo vector de pesos prefijados (no aprendidos de T0) a los 7 ítems orientados.",
        "Sin fundamento para pesos distintos, mantener pesos iguales (equivale a M01/M05).",
    ),
)

CANDIDATE_MODELS_BY_CODE: dict[str, CandidateTargetSpec] = {m.code: m for m in CANDIDATE_MODELS}
DEFAULT_M05_WEIGHTS: tuple[float, ...] = (0.25, 0.50, 0.75)
RANK_PRECISION = 9


def _check_range(val: object, low: float, high: float, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not isfinite(val) or not (low <= val <= high):
        raise ValueError(f"{name} fuera de rango [{low}, {high}]: {val!r}")
    return float(val)


def penalized_mean(x: float, y: float, min_weight: float) -> float:
    """Combina media aritmética y mínimo en escala 0..100: (1 - w)*media + w*min."""
    x_v = _check_range(x, 0.0, 100.0, "x")
    y_v = _check_range(y, 0.0, 100.0, "y")
    w_v = _check_range(min_weight, 0.0, 1.0, "min_weight")
    return (1.0 - w_v) * ((x_v + y_v) / 2.0) + w_v * min(x_v, y_v)


def evaluate_descriptive_candidates(
    mean_ras_h: float,
    mean_ras_m: float,
    *,
    m05_weights: Sequence[float] = DEFAULT_M05_WEIGHTS,
) -> dict[str, float]:
    """Evalúa M01–M05 (variantes A y B) sobre dos medias individuales RAS en escala 1..5."""
    h = _check_range(mean_ras_h, 1.0, 5.0, "mean_ras_h")
    m = _check_range(mean_ras_m, 1.0, 5.0, "mean_ras_m")
    x, y = 25.0 * (h - 1.0), 25.0 * (m - 1.0)
    geo_a = sqrt(x * y)
    arm_a = (2.0 * x * y / (x + y)) if (x + y) > 0.0 else 0.0
    out: dict[str, float] = {
        "H": h,
        "M": m,
        "distancia": abs(h - m),
        "M01": (x + y) / 2.0,
        "M02": min(x, y),
        "M03_A": geo_a,
        "M04_A": arm_a,
    }
    for w in m05_weights:
        key = f"M05_{int(round(w * 100)):03d}"
        out[key] = penalized_mean(x, y, w)
    out["M03_B"] = 25.0 * (sqrt(h * m) - 1.0)
    out["M04_B"] = 25.0 * (2.0 * h * m / (h + m) - 1.0)
    return out


def evaluate_weighted_composite(
    ras_items_h: Sequence[int],
    ras_items_m: Sequence[int],
    weights: Sequence[float],
    *,
    items_already_oriented: bool = False,
    min_penalty: float = 0.0,
) -> dict[str, float]:
    """Evalúa la familia M10 con vector de pesos prefijados (no negativos, suma = 1)."""
    if len(weights) != 7:
        raise ValueError("M10 requiere exactamente 7 pesos prefijados.")
    w_clean = [_check_range(w, 0.0, 1.0, f"weights[{i}]") for i, w in enumerate(weights)]
    if abs(sum(w_clean) - 1.0) > 1e-9:
        raise ValueError(f"Los pesos prefijados deben sumar 1.0 (actual: {sum(w_clean)}).")
    _check_range(min_penalty, 0.0, 1.0, "min_penalty")

    if items_already_oriented:
        if len(ras_items_h) != 7 or len(ras_items_m) != 7:
            raise ValueError("Se requieren 7 ítems RAS orientados por miembro.")
        oh = tuple(int(_check_range(v, 1, 5, "item_h")) for v in ras_items_h)
        om = tuple(int(_check_range(v, 1, 5, "item_m")) for v in ras_items_m)
    else:
        oh = orient_ras7(ras_items_h)
        om = orient_ras7(ras_items_m)

    score_h = 25.0 * (sum(v * w for v, w in zip(oh, w_clean)) - 1.0)
    score_m = 25.0 * (sum(v * w for v, w in zip(om, w_clean)) - 1.0)
    return {
        "score_h_0_100": score_h,
        "score_m_0_100": score_m,
        "mean_0_100": (score_h + score_m) / 2.0,
        "penalized_0_100": penalized_mean(score_h, score_m, min_penalty),
    }


def percentile_ranks(values: Sequence[float], *, precision: int = RANK_PRECISION) -> list[float]:
    """Rangos percentil 0..100 con rangos medios ante empates (sensibilidad.py)."""
    if len(values) < 2 or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and isfinite(v) for v in values):
        raise ValueError("Se requieren al menos 2 valores numéricos finitos.")
    rounded = [round(float(v), precision) for v in values]
    n = len(rounded)
    counts = Counter(rounded)
    table: dict[float, float] = {}
    prev = 0
    for val, cnt in sorted(counts.items()):
        table[val] = 100.0 * (prev + (cnt - 1) / 2.0) / (n - 1)
        prev += cnt
    return [table[v] for v in rounded]


def rank_agreement(
    x: Sequence[float],
    y: Sequence[float],
    *,
    precision: int = RANK_PRECISION,
) -> dict[str, float | int | None]:
    """Spearman, Kendall tau-b O(n log n), cambio percentil medio e inversiones."""
    if len(x) != len(y):
        raise ValueError("Las series deben tener el mismo tamaño.")
    rx = percentile_ranks(x, precision=precision)
    ry = percentile_ranks(y, precision=precision)
    a = [round(float(v), precision) for v in x]
    b = [round(float(v), precision) for v in y]
    n = len(a)
    rho = None if len(set(rx)) < 2 or len(set(ry)) < 2 else correlation(rx, ry)

    def _ties(seq) -> int:
        return sum(comb(c, 2) for c in Counter(seq).values())

    total = comb(n, 2)
    ta, tb, both = _ties(a), _ties(b), _ties(zip(a, b))
    idx = {v: i for i, v in enumerate(sorted(set(b)), 1)}
    fenwick = [0] * (len(idx) + 1)
    inversions = 0
    for seen, (_, bv) in enumerate(sorted(zip(a, b))):
        j = idx[bv]
        inversions += seen
        while j:
            inversions -= fenwick[j]
            j -= j & -j
        j = idx[bv]
        while j < len(fenwick):
            fenwick[j] += 1
            j += j & -j

    strict_pairs = total - ta - tb + both
    concordant = strict_pairs - inversions
    denom = sqrt((total - ta) * (total - tb))
    tau_b = (concordant - inversions) / denom if denom else None
    return {
        "spearman": rho,
        "kendall_tau_b": tau_b,
        "mean_abs_percentile_shift": fmean(abs(u - v) for u, v in zip(rx, ry)),
        "total_pairs": total,
        "concordant": concordant,
        "inversions": inversions,
        "inversion_rate": (inversions / strict_pairs) if strict_pairs else None,
    }
