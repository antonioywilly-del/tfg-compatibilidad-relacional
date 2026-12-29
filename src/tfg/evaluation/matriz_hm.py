"""Vista T0 del ensayo H/M. El ajuste no recibe objetivos ni filas de la reserva.

Nota metodológica: la matriz X.csv contiene 49 características provisionales hasta ratificación
del tutor (46 características base canónicas derivadas de las 29 variables T0 en índices 0..45,
más 3 indicadores explícitos P2.01 DISC-02/DISC-03 en índices 46..48:
`indecision_modelo_relacion`, `indecision_mascotas` y `ausente_apego_bloque`).
"""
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
    "indecision_modelo_relacion", "indecision_mascotas", "ausente_apego_bloque",
)
CONTINUAS = (*range(15), *range(18, 28))
APEGO_ANX = X_COLUMNAS.index("dif_abs_apego_ansiedad")
APEGO_EVI = X_COLUMNAS.index("dif_abs_apego_evitacion")
J = X_COLUMNAS.index("jaccard_intereses")
IND_MODELO = X_COLUMNAS.index("indecision_modelo_relacion")
IND_MASCOTAS = X_COLUMNAS.index("indecision_mascotas")
IND_APEGO = X_COLUMNAS.index("ausente_apego_bloque")


def exigir(ok):
    if not ok:
        raise ValueError("Incumplimiento del contrato de la matriz de ensayo")


def linaje():
    """Proyección explícita. Ni siquiera una nueva columna de Git se incorpora sola."""
    hm.assert_hm_t0_contract(BASE)
    exigir(len(BASE) == 29 and len(set(X_COLUMNAS)) == len(X_COLUMNAS) == 49)
    fuentes = (*BASE[:26], *BASE[27:], *((BASE[26],) * 15), BASE[16], BASE[17], BASE[J], BASE[15], BASE[22])
    origen = {k: hm.HM_DERIVED_LINEAGE[b] for k, b in zip(X_COLUMNAS[:-1], fuentes, strict=True)}
    origen["ausente_apego_bloque"] = (
        *hm.HM_DERIVED_LINEAGE["dif_abs_apego_ansiedad"],
        *hm.HM_DERIVED_LINEAGE["dif_abs_apego_evitacion"],
    )
    hm.assert_hm_t0_contract(X_COLUMNAS, origen)
    return origen


def auditar_columnas(columnas):
    exigir(tuple(columnas) == X_COLUMNAS)
    hm.assert_hm_t0_contract(columnas, linaje())


def _validar_fila(fila):
    exigir(len(fila) == 49)
    for i, valor in enumerate(fila):
        if i in (J, APEGO_ANX, APEGO_EVI) and valor is None:
            continue
        exigir(type(valor) in (int, float) and isfinite(valor))
        if i in CONTINUAS:
            exigir(0 <= valor <= (6 if i < 7 else 4 if i < 15 else 1))
        else:
            exigir(valor in (0, 1))
    exigir(sum(fila[28:43]) == 1 and fila[25] in (0, 0.5, 1))
    exigir((fila[J] is None) == bool(fila[45]))
    exigir((fila[APEGO_ANX] is None) == (fila[APEGO_EVI] is None) == bool(fila[IND_APEGO]))
    exigir(not (fila[15] and fila[IND_MODELO]))
    exigir(not (fila[16] and fila[43]) and not (fila[17] and fila[44]))
    exigir(not (fila[22] and fila[IND_MASCOTAS]))


def _bloque_ecr_vacio(perfil):
    return all(perfil[k] is None for k in scoring.ECR12_ITEMS)


def _bloque_ecr_completo(perfil):
    return all(perfil[k] is not None for k in scoring.ECR12_ITEMS)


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

    # DISC-02: distinguir omisión legítima del bloque completo S08 (primera relación) de parciales ECR-12.
    ecr_vacio_h, ecr_vacio_m = _bloque_ecr_vacio(h), _bloque_ecr_vacio(m)
    ecr_ok_h, ecr_ok_m = _bloque_ecr_completo(h), _bloque_ecr_completo(m)
    if (ecr_vacio_h or ecr_vacio_m) and (ecr_vacio_h or ecr_ok_h) and (ecr_vacio_m or ecr_ok_m):
        ausente_apego = 1
    elif ecr_ok_h and ecr_ok_m:
        ausente_apego = 0
    else:
        return None

    # DISC-03: indecisión explícita en hijos, matrimonio, modelo_relacion y preferencia_mascotas (nunca por None).
    indicadores = []
    for campo in ("deseo_hijos", "actitud_matrimonio"):
        if h[campo] is None or m[campo] is None:
            return None
        indecision = "no_decidido" in (h[campo], m[campo])
        indicadores.append(int(indecision))
        if indecision:
            valores["coincide_" + campo] = 0

    if h["modelo_relacion"] is None or m["modelo_relacion"] is None:
        return None
    ind_modelo = int("no_decidido" in (h["modelo_relacion"], m["modelo_relacion"]))
    if ind_modelo:
        valores["coincide_modelo_relacion"] = 0

    if h["preferencia_mascotas"] is None or m["preferencia_mascotas"] is None:
        return None
    ind_mascotas = int("no_decidido" in (h["preferencia_mascotas"], m["preferencia_mascotas"]))
    if ind_mascotas:
        valores["ajuste_mascotas"] = 0

    fila = [valores[k] for k in BASE[:26] + BASE[27:]]
    permitidos_none = {J} | ({APEGO_ANX, APEGO_EVI} if ausente_apego else set())
    if any(x is None for i, x in enumerate(fila) if i not in permitidos_none):
        return None
    fila.extend(int(bl == categoria) for categoria in hm.CONFLICT_CATALOG)
    fila.extend([*indicadores, int(fila[J] is None), ind_modelo, ind_mascotas, ausente_apego])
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
    mediana_apego_ansiedad: float = 0.0
    mediana_apego_evitacion: float = 0.0


def ajustar(entrenamiento):
    exigir(entrenamiento)
    for fila in entrenamiento:
        _validar_fila(fila)
    presentes_j = [f[J] for f in entrenamiento if f[J] is not None]
    presentes_anx = [f[APEGO_ANX] for f in entrenamiento if f[APEGO_ANX] is not None]
    presentes_evi = [f[APEGO_EVI] for f in entrenamiento if f[APEGO_EVI] is not None]
    if not presentes_j or not presentes_anx or not presentes_evi:
        return None
    med_j = float(median(presentes_j))
    med_anx = float(median(presentes_anx))
    med_evi = float(median(presentes_evi))
    relleno = {J: med_j, APEGO_ANX: med_anx, APEGO_EVI: med_evi}
    columnas = [[relleno[j] if f[j] is None else f[j] for f in entrenamiento] for j in CONTINUAS]
    return Ajuste(
        med_j,
        tuple(map(fmean, columnas)),
        tuple(pstdev(c) or 1.0 for c in columnas),
        len(entrenamiento),
        med_anx,
        med_evi,
    )


def transformar(fila, ajuste):
    _validar_fila(fila)
    x = list(fila)
    if x[J] is None:
        x[J] = ajuste.mediana_jaccard
    if x[APEGO_ANX] is None:
        x[APEGO_ANX] = ajuste.mediana_apego_ansiedad
    if x[APEGO_EVI] is None:
        x[APEGO_EVI] = ajuste.mediana_apego_evitacion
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
