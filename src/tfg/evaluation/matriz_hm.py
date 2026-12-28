"""Vista T0 del ensayo H/M. El ajuste no recibe objetivos ni filas de la reserva."""
from __future__ import annotations

from dataclasses import dataclass
from math import isclose, isfinite
from statistics import fmean, median, pstdev

import pandas as pd
from sklearn.model_selection import GroupKFold

from tfg.data import contract_hm, scoring, target_candidates
from tfg.evaluation.splits import assert_disjoint
from tfg.features import hm_derived as hm

BASE = (
    *(f"dif_abs_{k}" for k in hm.DIF_SOURCE_FIELDS),
    *(f"coincide_{k}" for k in hm.COINCIDE_FIELDS),
    "jaccard_intereses", "ajuste_edad", "ajuste_distancia", "ajuste_ocio_nocturno",
    "ajuste_mascotas", "ajuste_rutina", "ajuste_valor_familia", "semejanza_ritmo_relacion",
    "combinacion_estilos_conflicto", "semejanza_ocio_nocturno", "semejanza_rutina",
)
X_COLUMNAS = (
    *BASE[:16], "acuerdo_confirmado_hijos", "acuerdo_confirmado_matrimonio",
    *BASE[18:26], *BASE[27:], *("bl_" + v for v in hm.CONFLICT_CATALOG),
    "indecision_hijos", "indecision_matrimonio", "ausente_jaccard",
)
CONTINUAS = (*range(15), *range(18, 28))
J = X_COLUMNAS.index("jaccard_intereses")


def exigir(ok):
    if not ok:
        raise ValueError("Incumplimiento del contrato de la matriz de ensayo")


def linaje():
    """Proyección explícita. Ni siquiera una nueva columna de Git se incorpora sola."""
    hm.assert_hm_t0_contract(BASE)
    exigir(len(BASE) == 29 and len(set(X_COLUMNAS)) == len(X_COLUMNAS) == 46)
    fuentes = (*BASE[:26], *BASE[27:], *((BASE[26],) * 15), BASE[16], BASE[17], BASE[J])
    origen = {k: hm.HM_DERIVED_LINEAGE[b] for k, b in zip(X_COLUMNAS, fuentes, strict=True)}
    hm.assert_hm_t0_contract(X_COLUMNAS, origen)
    return origen


def auditar_columnas(columnas):
    exigir(tuple(columnas) == X_COLUMNAS)
    hm.assert_hm_t0_contract(columnas, linaje())


def _validar_fila(fila):
    exigir(len(fila) == 46)
    for i, valor in enumerate(fila):
        if i == J and valor is None:
            continue
        exigir(type(valor) in (int, float) and isfinite(valor))
        if i in CONTINUAS:
            exigir(0 <= valor <= (6 if i < 7 else 4 if i < 15 else 1))
        else:
            exigir(valor in (0, 1))
    exigir(sum(fila[28:43]) == 1 and fila[25] in (0, 0.5, 1))
    exigir((fila[J] is None) == bool(fila[-1]))
    exigir(not (fila[16] and fila[43]) and not (fila[17] and fila[44]))


def codificar_t0(h, m, distancia_h, distancia_m):
    """None señala revisión T0. Los ceros de acuerdo no sustituyen omisiones."""
    for perfil in (h, m):
        exigir(set(perfil) == set(contract_hm.HM_PERSON_FIELDS))
        contract_hm.validate_hm_profile(perfil)
    if distancia_h != distancia_m:
        return None
    valores, origen, _ = hm.compute_hm_pair_features(
        h, m, distance_tramo_h=distancia_h, distance_tramo_m=distancia_m,
        common_distance_tramo=distancia_h)
    hm.assert_hm_t0_contract(BASE, origen)
    bl = valores[BASE[26]]
    if bl is None:
        return None
    exigir(bl in hm.CONFLICT_CATALOG)
    indicadores = []
    for campo in ("deseo_hijos", "actitud_matrimonio"):
        if h[campo] is None or m[campo] is None:
            return None
        indecision = "no_decidido" in (h[campo], m[campo])
        indicadores.append(int(indecision))
        if indecision:
            valores["coincide_" + campo] = 0
    fila = [valores[k] for k in BASE[:26] + BASE[27:]]
    if any(x is None for i, x in enumerate(fila) if i != J):
        return None
    fila.extend(int(bl == categoria) for categoria in hm.CONFLICT_CATALOG)
    fila.extend([*indicadores, int(fila[J] is None)])
    _validar_fila(fila)
    return tuple(fila)


def objetivos(ruta_h, t1_h, ruta_m, t1_m):
    """Devuelve M05_025 exacto (target_candidates) y M01 solo a partir de dos RAS brutas 7/7."""
    orientados = []
    medias = []
    for ruta, datos in ((ruta_h, t1_h), (ruta_m, t1_m)):
        items_brutos = [datos[k] for k in scoring.RAS7_ITEMS]
        exigir(len(items_brutos) == 7)
        resultado = scoring.score_ras7(ruta, items_brutos)
        if resultado.mean_exact is None:
            return None
        exigir(
            resultado.status == "completa_7_de_7"
            and resultado.present_count == 7
            and resultado.oriented_items is not None
            and len(resultado.oriented_items) == 7
        )
        media = float(resultado.mean_exact)
        exigir(isclose(media, datos["satisfaccion_ras"], abs_tol=1e-12, rel_tol=0))
        orientados.append(resultado.oriented_items)
        medias.append(media)
    # score_ras7 ya invirtió una sola vez los ítems 4 y 7; pasar items_already_oriented=True evita doble inversión.
    m05_025 = target_candidates.compute_primary_q_from_items(
        orientados[0], orientados[1], items_already_oriented=True
    )
    m01 = target_candidates.compute_baseline_q_m01(*medias)
    salida = (m05_025, m01)
    exigir(all(isfinite(v) and 0 <= v <= 100 for v in salida))
    return salida


def repartir(pares, grupos):
    """Los grupos ya incluyen los puentes autorizados sin Q. El bloque cero se reserva."""
    exigir(len(pares) == len(grupos) and all(grupos))
    if len(set(grupos)) < 5:
        return None
    frame = pd.DataFrame(pares, columns=["person_a_id", "person_b_id"])
    cv = GroupKFold(n_splits=5, shuffle=False)
    partes = [list(map(int, test)) for _, test in cv.split(frame, groups=grupos)]
    indice = min(range(5), key=lambda j: abs(5 * len(partes[j]) - len(pares)))
    partes.insert(0, partes.pop(indice))
    asignacion = [-1] * len(pares)
    for bloque, filas in enumerate(partes):
        exigir(filas)
        for i in filas:
            exigir(asignacion[i] == -1)
            asignacion[i] = bloque
    exigir(-1 not in asignacion)
    for bloque, filas in enumerate(partes):
        resto = [i for i, b in enumerate(asignacion) if b != bloque]
        exigir({grupos[i] for i in filas}.isdisjoint(grupos[i] for i in resto))
        assert_disjoint(frame.iloc[filas], frame.iloc[resto])
    return tuple(asignacion)


@dataclass(frozen=True)
class Ajuste:
    mediana_jaccard: float
    medias: tuple[float, ...]
    escalas: tuple[float, ...]
    n_ajuste: int


def ajustar(entrenamiento):
    exigir(entrenamiento)
    for fila in entrenamiento:
        _validar_fila(fila)
    presentes = [f[J] for f in entrenamiento if f[J] is not None]
    if not presentes:
        return None
    med = float(median(presentes))
    columnas = [[med if f[j] is None else f[j] for f in entrenamiento] for j in CONTINUAS]
    return Ajuste(med, tuple(map(fmean, columnas)), tuple(pstdev(c) or 1.0 for c in columnas),
                  len(entrenamiento))


def transformar(fila, ajuste):
    _validar_fila(fila)
    x = list(fila)
    if x[J] is None:
        x[J] = ajuste.mediana_jaccard
    for j, media, escala in zip(CONTINUAS, ajuste.medias, ajuste.escalas, strict=True):
        x[j] = (x[j] - media) / escala
    exigir(all(isfinite(v) for v in x))
    return tuple(x)


def preparar_pliegues(x, bloques):
    exigir(len(x) == len(bloques) and set(bloques) == set(range(5)))
    resultado = {}
    for k in range(1, 5):
        train = tuple(i for i, b in enumerate(bloques) if b != 0 and b != k)
        valid = tuple(i for i, b in enumerate(bloques) if b == k)
        ajuste = ajustar([x[i] for i in train])
        if ajuste is None:
            return None
        resultado[k] = (train, valid, ajuste)
    return resultado
