"""Fase F4 sobre contrato v0.2-hm (49 variables T0, M05_025 / M01 y splits por componentes).

Reglas metodológicas y de ingeniería aplicadas de forma estricta:
- Separación T0/T1 auditada mediante `matriz_hm.auditar_columnas` y `matriz_hm.linaje`.
- Particiones `person-disjoint` por componentes conexas; el bloque 0 (reserva final ~20 %)
  queda excluido de toda comparación de desarrollo, tuning, ablación e importancia.
- Imputación (mediana de Jaccard y bloque de apego) y estandarización (`CONTINUAS`)
  ajustadas exclusivamente dentro de cada entrenamiento, con paridad exacta respecto a
  `matriz_hm.ajustar` / `matriz_hm.transformar`.
- Modelos de `EXP-001` (`dummy`, `ridge`, `random_forest`, `gradient_boosting`, `xgboost`)
  más alternativa exploratoria `pls` (`DEC-055`/`DEC-073`) sin modificar nunca la etiqueta `y`.
- Incertidumbre mediante bootstrap pareado por componentes completas (`F1.12`).
- Ablaciones por bloques temáticos retirando toda columna cuyo linaje dependa del bloque.
- Importancia por permutación evaluada exclusivamente fuera de entrenamiento (validación).
"""
from __future__ import annotations

from collections import defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from math import isfinite
from pathlib import Path
from statistics import fmean, median, pstdev
from typing import Any, Sequence

import numpy as np
from sklearn.cross_decomposition import PLSRegression
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from xgboost import XGBRegressor

from tfg.data import contract_hm as chm
from tfg.data.synthetic_hm import ConjuntoSinteticoHM
from tfg.evaluation import matriz_hm as mx
from tfg.evaluation.metrics import metrics as compute_metrics
from tfg.evaluation.splits import assert_disjoint

MODELOS_PRINCIPALES: tuple[str, ...] = (
    "dummy",
    "ridge",
    "random_forest",
    "gradient_boosting",
    "xgboost",
)
MODELOS_TODOS: tuple[str, ...] = (*MODELOS_PRINCIPALES, "pls")
ROLES_MODELO: dict[str, str] = {
    "dummy": "baseline_nulo",
    "ridge": "principal",
    "random_forest": "principal",
    "gradient_boosting": "principal",
    "xgboost": "principal",
    "pls": "exploratorio",
}
OBJETIVOS_VALIDOS: tuple[str, ...] = ("M05_025", "M01")
COLUMNAS_CONTINUAS_SET: frozenset[str] = frozenset(mx.X_COLUMNAS[i] for i in mx.CONTINUAS)
COLUMNAS_IMPUTABLES: tuple[str, ...] = (
    "jaccard_intereses",
    "dif_abs_apego_ansiedad",
    "dif_abs_apego_evitacion",
)
ESTADOS_PAQUETE_PERMITIDOS: frozenset[str] = frozenset(
    {"PREPARADA_TEST", "PREPARADA_PREPRODUCCION", "PREPARADA_SINTETICA_F4"}
)


def _bloque_de_fuente_t0(fuente: str) -> str:
    """Devuelve el bloque temático de una variable fuente T0 según contract_hm."""
    base = fuente[2:] if fuente.startswith(("h_", "m_")) else fuente
    if base.startswith("big_five_"):
        return "personalidad"
    if base.startswith("apego_"):
        return "apego"
    if base == "distancia_inicial_tramo":
        return "contexto"
    if base in chm.HM_PERSON_FIELDS:
        return chm.HM_PERSON_FIELDS[base].block
    raise ValueError(f"Fuente T0 sin bloque temático conocido: {fuente!r}")


def mapa_bloques_columnas() -> dict[str, tuple[str, ...]]:
    """Mapa determinista bloque -> tupla de columnas de X_COLUMNAS que dependen de él."""
    lin = mx.linaje()
    por_bloque: dict[str, list[str]] = defaultdict(list)
    for col in mx.X_COLUMNAS:
        bloques_col = {_bloque_de_fuente_t0(f) for f in lin[col]}
        for b in sorted(bloques_col):
            por_bloque[b].append(col)
    return {b: tuple(cols) for b, cols in sorted(por_bloque.items())}


BLOQUES_ABLACION_HM: tuple[str, ...] = tuple(mapa_bloques_columnas().keys())


def columnas_tras_ablacion(bloques_excluidos: Sequence[str] = ()) -> tuple[str, ...]:
    """Retira toda columna de X_COLUMNAS cuyo linaje T0 dependa de cualquier bloque excluido."""
    desconocidos = set(bloques_excluidos) - set(BLOQUES_ABLACION_HM)
    if desconocidos:
        raise ValueError(f"Bloques de ablación desconocidos: {sorted(desconocidos)}")
    excluidos = set(bloques_excluidos)
    if not excluidos:
        return mx.X_COLUMNAS
    lin = mx.linaje()
    activas = tuple(
        col
        for col in mx.X_COLUMNAS
        if excluidos.isdisjoint(_bloque_de_fuente_t0(f) for f in lin[col])
    )
    if not activas:
        raise ValueError("La ablación solicitó excluir todas las columnas de X.")
    return activas


@dataclass(frozen=True)
class DatasetHM:
    """Dataset tabular v0.2-hm auditado y listo para evaluación F4 sin fugas."""

    filas_x: tuple[tuple[float | int | None, ...], ...]
    objetivos: dict[str, tuple[float, ...]]
    componentes: tuple[str, ...]
    bloques: tuple[int, ...]
    entorno: str
    es_sintetico: bool
    ratified: bool
    participantes_reales: int
    fuente: str
    pares: tuple[tuple[str, str], ...] | None = None
    sello_verificado: bool = False

    def validar(self) -> None:
        n = len(self.filas_x)
        if n < 5:
            raise ValueError(f"Dataset insuficiente para F4: n={n} (< 5).")
        mx.auditar_columnas(mx.X_COLUMNAS)
        for fila in self.filas_x:
            mx._validar_fila(fila)
        if len(self.componentes) != n or len(self.bloques) != n:
            raise ValueError("Longitudes inconsistentes entre X, componentes y bloques.")
        if not self.objetivos or not set(self.objetivos).issubset(OBJETIVOS_VALIDOS):
            raise ValueError(f"Objetivos inválidos: {sorted(self.objetivos)}")
        for nombre_y, vals in self.objetivos.items():
            if len(vals) != n:
                raise ValueError(f"Longitud inconsistente en objetivo {nombre_y}.")
            for v in vals:
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v) or not (0.0 <= v <= 100.0):
                    raise ValueError(f"Valor inválido en {nombre_y}: {v!r}")
        if set(self.bloques) != {0, 1, 2, 3, 4}:
            raise ValueError(f"Se exigen los 5 bloques 0..4; encontrados: {sorted(set(self.bloques))}")
        # Comprobar que ninguna componente aparece en más de un bloque.
        comp_por_bloque: dict[int, set[str]] = defaultdict(set)
        for comp, bloque in zip(self.componentes, self.bloques, strict=True):
            comp_por_bloque[bloque].add(comp)
        vistos: set[str] = set()
        for bloque in range(5):
            solape = vistos & comp_por_bloque[bloque]
            if solape:
                raise ValueError(f"Fuga de componentes entre bloques en bloque {bloque}: {sorted(solape)[:3]}")
            vistos |= comp_por_bloque[bloque]
        if self.pares is not None:
            import pandas as pd

            frame = pd.DataFrame(self.pares, columns=["person_a_id", "person_b_id"])
            for bloque in range(5):
                idx_b = [i for i, b in enumerate(self.bloques) if b == bloque]
                idx_r = [i for i, b in enumerate(self.bloques) if b != bloque]
                assert_disjoint(frame.iloc[idx_b], frame.iloc[idx_r])


def desde_sintetico(conjunto: ConjuntoSinteticoHM) -> DatasetHM:
    """Convierte un ConjuntoSinteticoHM verificado en DatasetHM listo para F4."""
    ds = DatasetHM(
        filas_x=conjunto.filas_x,
        objetivos={"M05_025": conjunto.y_m05_025, "M01": conjunto.y_m01},
        componentes=conjunto.componentes,
        bloques=conjunto.bloques,
        entorno=conjunto.entorno,
        es_sintetico=True,
        ratified=False,
        participantes_reales=0,
        fuente=f"sintetico_hm(n={len(conjunto.filas_x)},seed={conjunto.semilla})",
        pares=conjunto.pares,
    )
    ds.validar()
    return ds


def _parse_celda_x(col_idx: int, raw: str) -> float | int | None:
    if raw == "":
        return None
    if col_idx in mx.CONTINUAS:
        val = float(raw)
        return int(val) if val.is_integer() and col_idx == 22 else val
    ival = int(raw)
    return ival


def _es_paquete_custodia(raiz: Path, entorno: str, estado: str) -> bool:
    """Determina si el paquete exige acreditación criptográfica `control/sello` (`vigente_test`)."""
    sello = raiz / "control" / "sello"
    if sello.is_symlink() or sello.exists():
        return True
    if entorno in ("TEST", "PREPRODUCCION"):
        return True
    if estado in ("PREPARADA_TEST", "PREPARADA_PREPRODUCCION"):
        return True
    return not (entorno == "SINTETICO_F4" and estado == "PREPARADA_SINTETICA_F4")


def _verificar_sello_custodia(
    raiz: Path,
    *,
    entorno: str,
    sesion_custodia: Any | None = None,
    config_custodia: Path | str | Any | None = None,
) -> None:
    """Verifica fail-closed `control/sello` contra el diario HMAC mediante `vigente_test`."""
    if sesion_custodia is not None and config_custodia is not None:
        raise ValueError("Indique sesion_custodia o config_custodia, no ambos.")
    if sesion_custodia is None and config_custodia is None:
        raise ValueError(
            "Los paquetes de custodia requieren verificar control/sello mediante "
            "sesion_custodia o config_custodia (vigente_test)."
        )
    sello_path = raiz / "control" / "sello"
    if sello_path.is_symlink() or not sello_path.is_file():
        raise ValueError(
            "Falta control/sello obligatorio para verificar la vigencia del paquete de custodia."
        )
    if entorno not in ("TEST", "PREPRODUCCION"):
        raise ValueError(
            f"Entorno de paquete no admisible para verificación vigente_test: {entorno!r}"
        )

    from tfg.custodia import config as cfg_custodia
    from tfg.custodia import flujo_test, servicios
    from tfg.custodia.store import Custodia, ErrorCustodia

    if sesion_custodia is not None:
        if not isinstance(sesion_custodia, Custodia):
            raise ValueError(
                "sesion_custodia debe ser una instancia abierta de tfg.custodia.Custodia."
            )
        vigente = flujo_test.vigente_test(sesion_custodia, raiz, entorno_esperado=entorno)
        if not vigente:
            raise ValueError(
                "Paquete de custodia no vigente, alterado, caducado o con entorno/ACL no conforme (vigente_test=False)."
            )
        return

    try:
        if isinstance(config_custodia, cfg_custodia.ConfigCustodia):
            conf = config_custodia
        elif isinstance(config_custodia, (str, Path)):
            conf = cfg_custodia.cargar_configuracion(Path(config_custodia))
        else:
            raise ValueError(
                "config_custodia debe ser una ruta JSON o una instancia de ConfigCustodia."
            )
    except ErrorCustodia as exc:
        raise ValueError(
            f"Configuración de custodia no válida para verificar control/sello: {exc}"
        ) from None

    if conf.entorno != entorno:
        raise ValueError(
            f"Entorno incompatible entre el paquete ({entorno!r}) y la configuración de custodia ({conf.entorno!r})."
        )
    try:
        with servicios.abrir_custodia(conf) as sesion:
            vigente = flujo_test.vigente_test(sesion, raiz, entorno_esperado=conf.entorno)
    except ErrorCustodia as exc:
        raise ValueError(
            f"No se pudo abrir la custodia para verificar control/sello: {exc}"
        ) from None

    if not vigente:
        raise ValueError(
            "Paquete de custodia no vigente, alterado, caducado o con entorno/ACL no conforme (vigente_test=False)."
        )


def cargar_paquete_hm(
    directorio: Path,
    *,
    permitir_produccion: bool = False,
    sesion_custodia: Any | None = None,
    config_custodia: Path | str | Any | None = None,
) -> DatasetHM:
    """Carga y audita fail-closed un paquete exportado (`matriz/` + `control/`).

    Los paquetes de custodia (`TEST`/`PREPRODUCCION` o con `control/sello`) exigen acreditar
    su firma criptográfica y vigencia contra el diario HMAC mediante `vigente_test`, pasando
    `sesion_custodia` o `config_custodia`. Solo los paquetes sintéticos puros (`SINTETICO_F4` /
    `PREPARADA_SINTETICA_F4` sin `control/sello`) pueden cargarse sin sesión de custodia.
    """
    raiz = Path(directorio).resolve()
    resumen_path = raiz / "control" / "resumen.json"
    linaje_path = raiz / "control" / "linaje.json"
    particiones_path = raiz / "control" / "particiones.csv"
    x_path = raiz / "matriz" / "X.csv"
    y_path = raiz / "matriz" / "y.csv"
    m01_path = raiz / "matriz" / "M01.csv"

    for p in (resumen_path, linaje_path, particiones_path, x_path, y_path):
        if not p.is_file():
            raise ValueError(f"Falta archivo obligatorio del paquete HM: {p}")

    resumen = json.loads(resumen_path.read_text(encoding="utf-8"))
    if not isinstance(resumen, dict):
        raise ValueError("control/resumen.json debe ser un objeto JSON.")
    entorno = str(resumen.get("entorno") or "")
    if entorno == "PRODUCCION" and not permitir_produccion:
        raise ValueError("PRODUCCION bloqueada: no se permite ingesta de producción sin habilitación explícita.")
    estado = str(resumen.get("estado") or "")
    if estado not in ESTADOS_PAQUETE_PERMITIDOS:
        raise ValueError(f"Estado de paquete no apto para modelado F4: {estado!r}")

    if sesion_custodia is not None and config_custodia is not None:
        raise ValueError("Indique sesion_custodia o config_custodia, no ambos.")

    requiere_sello = (
        _es_paquete_custodia(raiz, entorno, estado)
        or sesion_custodia is not None
        or config_custodia is not None
    )
    if requiere_sello:
        _verificar_sello_custodia(
            raiz,
            entorno=entorno,
            sesion_custodia=sesion_custodia,
            config_custodia=config_custodia,
        )
    sello_verificado = requiere_sello

    linaje_leido = json.loads(linaje_path.read_text(encoding="utf-8"))
    linaje_esperado = {k: list(v) for k, v in mx.linaje().items()}
    if linaje_leido != linaje_esperado:
        raise ValueError("Discrepancia en control/linaje.json frente al contrato T0 de matriz_hm.")

    with x_path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        cabecera = tuple(next(reader))
        mx.auditar_columnas(cabecera)
        filas_x = tuple(
            tuple(_parse_celda_x(j, celda) for j, celda in enumerate(fila))
            for fila in reader
        )

    def _leer_columna_y(ruta: Path, nombre_esperado: str) -> tuple[float, ...]:
        with ruta.open(encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            cab = next(reader)
            if cab != [nombre_esperado]:
                raise ValueError(f"Cabecera inesperada en {ruta.name}: {cab!r}")
            return tuple(float(row[0]) for row in reader)

    objetivos: dict[str, tuple[float, ...]] = {"M05_025": _leer_columna_y(y_path, "M05_025")}
    if m01_path.is_file():
        objetivos["M01"] = _leer_columna_y(m01_path, "M01")

    componentes: list[str] = []
    bloques: list[int] = []
    with particiones_path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for pos_esperada, row in enumerate(reader):
            if int(row["posicion"]) != pos_esperada:
                raise ValueError("Orden de posiciones alterado en control/particiones.csv.")
            if row["bloque"] in ("", None):
                raise ValueError("Bloque ausente en control/particiones.csv.")
            componentes.append(str(row["componente"]))
            bloques.append(int(row["bloque"]))

    ds = DatasetHM(
        filas_x=filas_x,
        objetivos=objetivos,
        componentes=tuple(componentes),
        bloques=tuple(bloques),
        entorno=entorno,
        es_sintetico=(entorno != "PRODUCCION"),
        ratified=bool(resumen.get("ratified", False)),
        participantes_reales=0 if entorno != "PRODUCCION" else int(resumen.get("n", 0)),
        fuente=str(raiz),
        sello_verificado=sello_verificado,
    )
    ds.validar()
    return ds


@dataclass(frozen=True)
class AjustePreprocesadorHM:
    columnas: tuple[str, ...]
    indices_origen: tuple[int, ...]
    medianas: dict[str, float]
    medias: dict[str, float]
    escalas: dict[str, float]
    n_ajuste: int


class PreprocesadorHM:
    """Imputación de Jaccard/apego y estandarización de CONTINUAS estrictamente sobre train.

    Con las 49 columnas completas produce resultados numéricamente idénticos a
    `matriz_hm.ajustar` y `matriz_hm.transformar`.
    """

    def __init__(self, columnas: Sequence[str] = mx.X_COLUMNAS) -> None:
        self.columnas: tuple[str, ...] = tuple(columnas)
        desconocidas = [c for c in self.columnas if c not in mx.X_COLUMNAS]
        if desconocidas or len(set(self.columnas)) != len(self.columnas) or not self.columnas:
            raise ValueError(f"Subconjunto de columnas inválido: {desconocidas}")
        self._indices_origen: tuple[int, ...] = tuple(mx.X_COLUMNAS.index(c) for c in self.columnas)
        self.ajuste_: AjustePreprocesadorHM | None = None

    def fit(self, filas_train: Sequence[Sequence[float | int | None]]) -> PreprocesadorHM:
        if not filas_train:
            raise ValueError("No se puede ajustar PreprocesadorHM con train vacío.")
        for fila in filas_train:
            mx._validar_fila(fila)

        medianas: dict[str, float] = {}
        for col in self.columnas:
            if col in COLUMNAS_IMPUTABLES:
                idx = mx.X_COLUMNAS.index(col)
                presentes = [float(f[idx]) for f in filas_train if f[idx] is not None]
                if not presentes:
                    raise ValueError(f"Columna imputable {col!r} sin valores presentes en train.")
                medianas[col] = float(median(presentes))

        medias: dict[str, float] = {}
        escalas: dict[str, float] = {}
        for col, idx in zip(self.columnas, self._indices_origen, strict=True):
            if col in COLUMNAS_CONTINUAS_SET:
                valores = [
                    medianas[col] if f[idx] is None else float(f[idx])  # type: ignore[arg-type]
                    for f in filas_train
                ]
                medias[col] = float(fmean(valores))
                escalas[col] = float(pstdev(valores) or 1.0)

        self.ajuste_ = AjustePreprocesadorHM(
            columnas=self.columnas,
            indices_origen=self._indices_origen,
            medianas=medianas,
            medias=medias,
            escalas=escalas,
            n_ajuste=len(filas_train),
        )
        return self

    def transform(self, filas: Sequence[Sequence[float | int | None]]) -> np.ndarray:
        if self.ajuste_ is None:
            raise RuntimeError("PreprocesadorHM debe ajustarse con fit() antes de transform().")
        aj = self.ajuste_
        matriz = np.empty((len(filas), len(aj.columnas)), dtype=np.float64)
        for i, fila in enumerate(filas):
            mx._validar_fila(fila)
            for j, (col, idx) in enumerate(zip(aj.columnas, aj.indices_origen, strict=True)):
                val = aj.medianas[col] if fila[idx] is None else float(fila[idx])  # type: ignore[arg-type]
                if col in aj.medias:
                    val = (val - aj.medias[col]) / aj.escalas[col]
                if not isfinite(val):
                    raise ValueError(f"Valor no finito tras transformar columna {col!r}.")
                matriz[i, j] = val
        return matriz

    def fit_transform(self, filas_train: Sequence[Sequence[float | int | None]]) -> np.ndarray:
        return self.fit(filas_train).transform(filas_train)


def _construir_estimador(
    nombre: str,
    *,
    seed: int,
    n_train: int,
    n_features: int,
    params_override: dict[str, Any] | None = None,
) -> Any:
    override = dict(params_override or {})
    if nombre == "dummy":
        return DummyRegressor(strategy="mean")
    if nombre == "ridge":
        return Ridge(alpha=float(override.get("alpha", 10.0)))
    if nombre == "random_forest":
        return RandomForestRegressor(
            n_estimators=int(override.get("n_estimators", 200)),
            max_depth=override.get("max_depth", 6),
            min_samples_leaf=int(override.get("min_samples_leaf", 5)),
            max_features=override.get("max_features", "sqrt"),
            random_state=seed,
            n_jobs=1,
        )
    if nombre == "gradient_boosting":
        return GradientBoostingRegressor(
            n_estimators=int(override.get("n_estimators", 100)),
            max_depth=int(override.get("max_depth", 2)),
            min_samples_leaf=int(override.get("min_samples_leaf", 5)),
            learning_rate=float(override.get("learning_rate", 0.05)),
            subsample=float(override.get("subsample", 0.85)),
            random_state=seed,
        )
    if nombre == "xgboost":
        return XGBRegressor(
            n_estimators=int(override.get("n_estimators", 100)),
            max_depth=int(override.get("max_depth", 3)),
            min_child_weight=float(override.get("min_child_weight", 5.0)),
            learning_rate=float(override.get("learning_rate", 0.05)),
            subsample=float(override.get("subsample", 0.8)),
            colsample_bytree=float(override.get("colsample_bytree", 0.8)),
            reg_lambda=float(override.get("reg_lambda", 5.0)),
            objective="reg:squarederror",
            random_state=seed,
            n_jobs=1,
            verbosity=0,
        )
    if nombre == "pls":
        max_comp = max(1, min(int(override.get("n_components", 2)), n_train - 1, n_features))
        return PLSRegression(n_components=max_comp, scale=False)
    raise ValueError(f"Modelo F4 desconocido: {nombre!r}")


def _rejilla_tuning(nombre: str) -> tuple[dict[str, Any], ...]:
    """Rejillas compactas para datos pequeños (F1.12 §4: presupuesto declarado y moderado)."""
    if nombre == "dummy":
        return ({},)
    if nombre == "ridge":
        return ({"alpha": 1.0}, {"alpha": 10.0}, {"alpha": 50.0}, {"alpha": 150.0})
    if nombre == "random_forest":
        return (
            {"max_depth": 4, "min_samples_leaf": 5},
            {"max_depth": 6, "min_samples_leaf": 5},
            {"max_depth": 8, "min_samples_leaf": 8},
        )
    if nombre == "gradient_boosting":
        return (
            {"n_estimators": 80, "max_depth": 2, "learning_rate": 0.05},
            {"n_estimators": 140, "max_depth": 2, "learning_rate": 0.04},
            {"n_estimators": 80, "max_depth": 3, "learning_rate": 0.04},
        )
    if nombre == "xgboost":
        return (
            {"n_estimators": 80, "max_depth": 2, "learning_rate": 0.05, "reg_lambda": 5.0},
            {"n_estimators": 120, "max_depth": 3, "learning_rate": 0.04, "reg_lambda": 5.0},
            {"n_estimators": 100, "max_depth": 3, "learning_rate": 0.05, "reg_lambda": 15.0},
        )
    if nombre == "pls":
        return ({"n_components": 1}, {"n_components": 2}, {"n_components": 3}, {"n_components": 5})
    raise ValueError(f"Modelo sin rejilla de tuning: {nombre!r}")


def _predecir_acotado(modelo: Any, x_mat: np.ndarray) -> np.ndarray:
    pred = np.asarray(modelo.predict(x_mat), dtype=np.float64).ravel()
    return np.clip(pred, 0.0, 100.0)


def _seleccionar_hiperparametros_internos(
    nombre: str,
    filas_train: Sequence[Sequence[float | int | None]],
    y_train: np.ndarray,
    comp_train: Sequence[str],
    columnas: tuple[str, ...],
    *,
    seed: int,
) -> dict[str, Any]:
    """Selección interna estrictamente person-disjoint dentro de outer train."""
    candidatos = _rejilla_tuning(nombre)
    if len(candidatos) <= 1:
        return dict(candidatos[0])
    n_comp = len(set(comp_train))
    n_splits = min(3, n_comp)
    if n_splits < 2:
        return dict(candidatos[0])

    cv = GroupKFold(n_splits=n_splits, shuffle=False)
    indices = np.arange(len(filas_train))
    mejor_params = candidatos[0]
    mejor_mae = float("inf")

    for cand in candidatos:
        errores: list[float] = []
        valido = True
        for tr_i, va_i in cv.split(indices, groups=list(comp_train)):
            try:
                prep = PreprocesadorHM(columnas)
                x_tr = prep.fit_transform([filas_train[i] for i in tr_i])
                x_va = prep.transform([filas_train[i] for i in va_i])
            except ValueError:
                valido = False
                break
            est = _construir_estimador(
                nombre,
                seed=seed,
                n_train=len(tr_i),
                n_features=len(columnas),
                params_override=cand,
            )
            est.fit(x_tr, y_train[tr_i])
            pred = _predecir_acotado(est, x_va)
            errores.append(float(np.mean(np.abs(y_train[va_i] - pred))))
        if valido and errores:
            mae_media = float(np.mean(errores))
            if mae_media < mejor_mae:
                mejor_mae = mae_media
                mejor_params = cand
    return dict(mejor_params)


def mae_por_componente(
    y_real: Sequence[float],
    y_pred: Sequence[float],
    componentes: Sequence[str],
) -> float:
    """MAE ponderado por componente conexa (cada componente pesa igual; F1.12 §3)."""
    agrupado: dict[str, list[float]] = defaultdict(list)
    for yr, yp, comp in zip(y_real, y_pred, componentes, strict=True):
        agrupado[comp].append(abs(float(yr) - float(yp)))
    return float(fmean(fmean(errs) for errs in agrupado.values()))


def bootstrap_pareado_componentes(
    y_real: Sequence[float],
    pred_modelo: Sequence[float],
    pred_referencia: Sequence[float],
    componentes: Sequence[str],
    *,
    replicas: int = 1000,
    seed: int = 20261230,
) -> dict[str, Any]:
    """Bootstrap pareado remuestreando componentes conexas completas (F1.12 §5).

    Devuelve `delta_mae = MAE(modelo) - MAE(referencia)` (negativo = mejora del modelo).
    """
    if replicas < 100:
        raise ValueError("Se recomiendan al menos 100 réplicas de bootstrap.")
    por_comp: dict[str, list[int]] = defaultdict(list)
    for idx, comp in enumerate(componentes):
        por_comp[comp].append(idx)

    y_arr = np.asarray(y_real, dtype=np.float64)
    err_m = np.abs(y_arr - np.asarray(pred_modelo, dtype=np.float64))
    err_r = np.abs(y_arr - np.asarray(pred_referencia, dtype=np.float64))

    claves = sorted(por_comp.keys())
    n_comp = len(claves)
    if n_comp < 2:
        raise ValueError("Se requieren al menos 2 componentes para bootstrap pareado.")

    # Precalcular sumas de error y tamaños por componente para remuestreo exacto y rápido.
    sum_m = np.array([float(err_m[por_comp[c]].sum()) for c in claves], dtype=np.float64)
    sum_r = np.array([float(err_r[por_comp[c]].sum()) for c in claves], dtype=np.float64)
    tams = np.array([len(por_comp[c]) for c in claves], dtype=np.float64)

    delta_observado = float(err_m.mean() - err_r.mean())
    rng = np.random.default_rng(seed)
    muestras = rng.integers(0, n_comp, size=(replicas, n_comp))
    tot_n = tams[muestras].sum(axis=1)
    mae_m_boot = sum_m[muestras].sum(axis=1) / tot_n
    mae_r_boot = sum_r[muestras].sum(axis=1) / tot_n
    deltas = mae_m_boot - mae_r_boot

    ic_inf, ic_sup = np.percentile(deltas, [2.5, 97.5])
    return {
        "delta_mae_observado": delta_observado,
        "ic_95_inf": float(ic_inf),
        "ic_95_sup": float(ic_sup),
        "prob_mejora": float(np.mean(deltas < 0.0)),
        "n_componentes": n_comp,
        "replicas": replicas,
        "advertencia_muestra_pequena": n_comp < 20,
    }


def _ejecutar_cv_desarrollo_una_variante(
    dataset: DatasetHM,
    objetivo: str,
    modelo: str,
    columnas: tuple[str, ...],
    *,
    seed: int,
    ajustar_hiperparametros: bool,
    calcular_importancia: bool = False,
    permutaciones: int = 10,
) -> dict[str, Any]:
    """Ejecuta los 4 pliegues de desarrollo (bloques 1..4), excluyendo estrictamente bloque 0."""
    y_todos = dataset.objetivos[objetivo]
    idx_dev = [i for i, b in enumerate(dataset.bloques) if b != 0]
    if not idx_dev:
        raise ValueError("Sin filas de desarrollo (bloques 1..4).")

    oof_pred: dict[int, float] = {}
    metricas_pliegues: list[dict[str, Any]] = []
    params_por_pliegue: dict[int, dict[str, Any]] = {}
    imp_por_col: dict[str, list[float]] = defaultdict(list)

    for k in (1, 2, 3, 4):
        idx_train = [i for i, b in enumerate(dataset.bloques) if b != 0 and b != k]
        idx_valid = [i for i, b in enumerate(dataset.bloques) if b == k]
        if not idx_train or not idx_valid:
            raise ValueError(f"Pliegue de desarrollo {k} vacío.")

        # Doble guarda anti-fugas: ni reserva (0) ni solape de componentes.
        if any(dataset.bloques[i] == 0 for i in idx_train + idx_valid):
            raise RuntimeError("Fuga crítica detectada: el bloque 0 de reserva entró en desarrollo.")
        comp_tr = [dataset.componentes[i] for i in idx_train]
        comp_va = [dataset.componentes[i] for i in idx_valid]
        if not set(comp_tr).isdisjoint(comp_va):
            raise RuntimeError(f"Fuga crítica de componentes en pliegue {k}.")

        filas_tr = [dataset.filas_x[i] for i in idx_train]
        filas_va = [dataset.filas_x[i] for i in idx_valid]
        y_tr = np.array([y_todos[i] for i in idx_train], dtype=np.float64)
        y_va = np.array([y_todos[i] for i in idx_valid], dtype=np.float64)

        params_elegidos: dict[str, Any] = {}
        if ajustar_hiperparametros:
            params_elegidos = _seleccionar_hiperparametros_internos(
                modelo, filas_tr, y_tr, comp_tr, columnas, seed=seed + k
            )
        params_por_pliegue[k] = params_elegidos

        prep = PreprocesadorHM(columnas)
        x_tr = prep.fit_transform(filas_tr)
        x_va = prep.transform(filas_va)

        est = _construir_estimador(
            modelo,
            seed=seed,
            n_train=len(idx_train),
            n_features=len(columnas),
            params_override=params_elegidos,
        )
        est.fit(x_tr, y_tr)
        pred_va = _predecir_acotado(est, x_va)

        for pos, p_val in zip(idx_valid, pred_va, strict=True):
            oof_pred[pos] = float(p_val)

        m_fold = compute_metrics(y_va, pred_va)
        metricas_pliegues.append(
            {
                "objetivo": objetivo,
                "modelo": modelo,
                "rol_modelo": ROLES_MODELO[modelo],
                "pliegue": k,
                "n_train": len(idx_train),
                "n_valid": len(idx_valid),
                "n_componentes_valid": len(set(comp_va)),
                "mae_por_componente": mae_por_componente(y_va, pred_va, comp_va),
                **m_fold,
            }
        )

        if calcular_importancia and modelo != "dummy":
            mae_base = m_fold["mae"]
            rng_perm = np.random.default_rng(seed + 1000 * k)
            for j, col in enumerate(columnas):
                deltas_col: list[float] = []
                for _ in range(permutaciones):
                    x_perm = x_va.copy()
                    x_perm[:, j] = rng_perm.permutation(x_perm[:, j])
                    pred_perm = _predecir_acotado(est, x_perm)
                    deltas_col.append(float(np.mean(np.abs(y_va - pred_perm)) - mae_base))
                imp_por_col[col].append(float(np.mean(deltas_col)))

    # Verificar cobertura exacta 1 vez por fila de desarrollo y 0 filas de reserva.
    if sorted(oof_pred.keys()) != sorted(idx_dev):
        raise RuntimeError("Cobertura OOF inconsistente en desarrollo.")

    y_dev = [y_todos[i] for i in idx_dev]
    p_dev = [oof_pred[i] for i in idx_dev]
    comp_dev = [dataset.componentes[i] for i in idx_dev]
    m_oof = compute_metrics(y_dev, p_dev)
    fold_maes = [f["mae"] for f in metricas_pliegues]

    importancias = []
    if calcular_importancia and imp_por_col:
        for col, vals in imp_por_col.items():
            importancias.append(
                {
                    "objetivo": objetivo,
                    "modelo": modelo,
                    "columna": col,
                    "delta_mae_medio": float(fmean(vals)),
                    "delta_mae_std_pliegues": float(pstdev(vals)),
                }
            )
        importancias.sort(key=lambda r: r["delta_mae_medio"], reverse=True)

    return {
        "objetivo": objetivo,
        "modelo": modelo,
        "rol_modelo": ROLES_MODELO[modelo],
        "n_desarrollo": len(idx_dev),
        "n_componentes_desarrollo": len(set(comp_dev)),
        "n_reserva_excluida": sum(1 for b in dataset.bloques if b == 0),
        "n_columnas": len(columnas),
        "oof": {
            **m_oof,
            "mae_por_componente": mae_por_componente(y_dev, p_dev, comp_dev),
            "fold_mae_mean": float(fmean(fold_maes)),
            "fold_mae_std": float(pstdev(fold_maes)),
        },
        "pliegues": metricas_pliegues,
        "oof_registros": [
            {
                "posicion": i,
                "componente": dataset.componentes[i],
                "bloque": dataset.bloques[i],
                "objetivo": objetivo,
                "modelo": modelo,
                "y_real": float(y_todos[i]),
                "y_pred": float(oof_pred[i]),
                "error_abs": abs(float(y_todos[i]) - float(oof_pred[i])),
            }
            for i in idx_dev
        ],
        "params_por_pliegue": params_por_pliegue,
        "importancias": importancias,
    }


def ejecutar_experimento_f4(
    dataset: DatasetHM,
    *,
    modelos: Sequence[str] = MODELOS_TODOS,
    objetivos: Sequence[str] | None = None,
    seed: int = 20261230,
    ajustar_hiperparametros: bool = False,
    ejecutar_ablaciones: bool = False,
    modelos_ablacion: Sequence[str] | None = None,
    calcular_importancia: bool = False,
    replicas_bootstrap: int = 1000,
    permutaciones_importancia: int = 10,
) -> dict[str, Any]:
    """Ejecuta el experimento completo F4 de desarrollo (sin tocar nunca el bloque 0)."""
    dataset.validar()
    modelos_t = tuple(modelos)
    desconocidos = [m for m in modelos_t if m not in MODELOS_TODOS]
    if desconocidos:
        raise ValueError(f"Modelos F4 desconocidos: {desconocidos}")

    objetivos_t = tuple(objetivos) if objetivos is not None else tuple(dataset.objetivos.keys())
    for obj in objetivos_t:
        if obj not in dataset.objetivos:
            raise ValueError(f"Objetivo {obj!r} no disponible en el dataset.")

    resumen_modelos: list[dict[str, Any]] = []
    metricas_pliegues: list[dict[str, Any]] = []
    predicciones_oof: list[dict[str, Any]] = []
    bootstrap_pareado: list[dict[str, Any]] = []
    importancias_todas: list[dict[str, Any]] = []
    ablaciones: list[dict[str, Any]] = []

    resultados_por_clave: dict[tuple[str, str], dict[str, Any]] = {}

    for obj in objetivos_t:
        for mod in modelos_t:
            res = _ejecutar_cv_desarrollo_una_variante(
                dataset,
                obj,
                mod,
                mx.X_COLUMNAS,
                seed=seed,
                ajustar_hiperparametros=ajustar_hiperparametros,
                calcular_importancia=calcular_importancia,
                permutaciones=permutaciones_importancia,
            )
            resultados_por_clave[(obj, mod)] = res
            resumen_modelos.append(
                {
                    "objetivo": obj,
                    "modelo": mod,
                    "rol_modelo": res["rol_modelo"],
                    "variante": "COMPLETO_49",
                    "n_columnas": res["n_columnas"],
                    "n_desarrollo": res["n_desarrollo"],
                    "n_componentes_desarrollo": res["n_componentes_desarrollo"],
                    "n_reserva_excluida": res["n_reserva_excluida"],
                    "tuning_interno": ajustar_hiperparametros,
                    **res["oof"],
                }
            )
            metricas_pliegues.extend(res["pliegues"])
            predicciones_oof.extend(res["oof_registros"])
            importancias_todas.extend(res["importancias"])

        # Bootstrap pareado por componentes contra dummy y contra ridge (si están presentes).
        referencias = [ref for ref in ("dummy", "ridge") if (obj, ref) in resultados_por_clave]
        for ref in referencias:
            ref_regs = resultados_por_clave[(obj, ref)]["oof_registros"]
            y_ref = [r["y_real"] for r in ref_regs]
            p_ref = [r["y_pred"] for r in ref_regs]
            comp_ref = [r["componente"] for r in ref_regs]
            for mod in modelos_t:
                if mod == ref:
                    continue
                mod_regs = resultados_por_clave[(obj, mod)]["oof_registros"]
                p_mod = [r["y_pred"] for r in mod_regs]
                boot = bootstrap_pareado_componentes(
                    y_ref,
                    p_mod,
                    p_ref,
                    comp_ref,
                    replicas=replicas_bootstrap,
                    seed=seed,
                )
                bootstrap_pareado.append(
                    {
                        "objetivo": obj,
                        "modelo": mod,
                        "referencia": ref,
                        **boot,
                    }
                )

    if ejecutar_ablaciones:
        mods_abl = tuple(modelos_ablacion) if modelos_ablacion is not None else tuple(
            m for m in modelos_t if m != "dummy"
        )
        obj_principal = "M05_025" if "M05_025" in objetivos_t else objetivos_t[0]
        for bloque in BLOQUES_ABLACION_HM:
            cols_sin = columnas_tras_ablacion((bloque,))
            eliminadas = tuple(c for c in mx.X_COLUMNAS if c not in cols_sin)
            for mod in mods_abl:
                res_abl = _ejecutar_cv_desarrollo_una_variante(
                    dataset,
                    obj_principal,
                    mod,
                    cols_sin,
                    seed=seed,
                    ajustar_hiperparametros=ajustar_hiperparametros,
                    calcular_importancia=False,
                )
                mae_base = resultados_por_clave[(obj_principal, mod)]["oof"]["mae"]
                ablaciones.append(
                    {
                        "objetivo": obj_principal,
                        "modelo": mod,
                        "bloque_excluido": bloque,
                        "n_columnas_eliminadas": len(eliminadas),
                        "columnas_eliminadas": ";".join(eliminadas),
                        "n_columnas_restantes": len(cols_sin),
                        "mae_completo": mae_base,
                        "mae_sin_bloque": res_abl["oof"]["mae"],
                        "delta_mae_ablacion": float(res_abl["oof"]["mae"] - mae_base),
                        "rmse_sin_bloque": res_abl["oof"]["rmse"],
                        "r2_sin_bloque": res_abl["oof"]["r2"],
                    }
                )

    sha_columnas = hashlib.sha256(",".join(mx.X_COLUMNAS).encode("utf-8")).hexdigest()
    return {
        "manifiesto": {
            "contrato": chm.CONTRACT_VERSION,
            "entorno": dataset.entorno,
            "es_sintetico": dataset.es_sintetico,
            "ratified": dataset.ratified,
            "participantes_reales": dataset.participantes_reales,
            "fuente": dataset.fuente,
            "sello_custodia_verificado": dataset.sello_verificado,
            "semilla": seed,
            "modelos": list(modelos_t),
            "objetivos": list(objetivos_t),
            "tuning_interno": ajustar_hiperparametros,
            "ablaciones_ejecutadas": ejecutar_ablaciones,
            "importancia_calculada": calcular_importancia,
            "bloque_reserva_usado": False,
            "n_total": len(dataset.filas_x),
            "n_desarrollo": sum(1 for b in dataset.bloques if b != 0),
            "n_reserva_excluida": sum(1 for b in dataset.bloques if b == 0),
            "n_componentes_total": len(set(dataset.componentes)),
            "n_columnas_x": len(mx.X_COLUMNAS),
            "sha256_columnas_x": sha_columnas,
            "aviso_metodologico": (
                "SOLO INGENIERIA SINTETICA (0 participantes reales). "
                "No constituye validacion cientifica ni ratificacion de Q."
                if dataset.es_sintetico
                else "Evaluacion de desarrollo sobre bloques 1..4; reserva bloque 0 intacta."
            ),
        },
        "resumen_modelos": resumen_modelos,
        "metricas_pliegues": metricas_pliegues,
        "predicciones_oof": predicciones_oof,
        "bootstrap_pareado": bootstrap_pareado,
        "ablaciones": ablaciones,
        "importancias": importancias_todas,
    }


def evaluar_reserva_congelada(
    dataset: DatasetHM,
    *,
    modelo: str,
    objetivo: str = "M05_025",
    seed: int = 20261230,
    confirmar_evaluacion_reserva: bool = False,
    params_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluación única y explícita sobre el bloque 0 de reserva (requiere confirmación explícita).

    Entrena el preprocesador y el modelo únicamente en bloques 1..4 y predice sobre bloque 0.
    Nunca debe usarse para elegir modelos, hiperparámetros ni variables.
    """
    if not confirmar_evaluacion_reserva:
        raise ValueError(
            "El bloque 0 de reserva está protegido. Pase confirmar_evaluacion_reserva=True "
            "únicamente tras congelar el modelo definitivo."
        )
    dataset.validar()
    if modelo not in MODELOS_TODOS:
        raise ValueError(f"Modelo desconocido: {modelo!r}")
    if objetivo not in dataset.objetivos:
        raise ValueError(f"Objetivo no disponible: {objetivo!r}")

    idx_dev = [i for i, b in enumerate(dataset.bloques) if b != 0]
    idx_res = [i for i, b in enumerate(dataset.bloques) if b == 0]
    comp_dev = [dataset.componentes[i] for i in idx_dev]
    comp_res = [dataset.componentes[i] for i in idx_res]
    if not set(comp_dev).isdisjoint(comp_res):
        raise RuntimeError("Fuga de componentes entre desarrollo y reserva.")

    y_todos = dataset.objetivos[objetivo]
    prep = PreprocesadorHM(mx.X_COLUMNAS)
    x_dev = prep.fit_transform([dataset.filas_x[i] for i in idx_dev])
    x_res = prep.transform([dataset.filas_x[i] for i in idx_res])
    y_dev = np.array([y_todos[i] for i in idx_dev], dtype=np.float64)
    y_res = np.array([y_todos[i] for i in idx_res], dtype=np.float64)

    est = _construir_estimador(
        modelo,
        seed=seed,
        n_train=len(idx_dev),
        n_features=len(mx.X_COLUMNAS),
        params_override=params_override,
    )
    est.fit(x_dev, y_dev)
    pred_res = _predecir_acotado(est, x_res)

    return {
        "uso_reserva": True,
        "entorno": dataset.entorno,
        "es_sintetico": dataset.es_sintetico,
        "objetivo": objetivo,
        "modelo": modelo,
        "n_desarrollo": len(idx_dev),
        "n_reserva": len(idx_res),
        "n_componentes_reserva": len(set(comp_res)),
        "metricas": {
            **compute_metrics(y_res, pred_res),
            "mae_por_componente": mae_por_componente(y_res, pred_res, comp_res),
        },
    }
