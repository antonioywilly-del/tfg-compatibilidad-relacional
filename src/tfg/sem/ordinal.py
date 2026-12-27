"""SEM probit intercambiable por máxima verosimilitud marginal aproximada.

Backend de investigación: no implementa WLSMV, errores robustos, CFI ni RMSEA.
Los arrays y ya deben estar orientados y codificados 0..K-1 según una copia
explícita. No contiene una clave RAS ni importa el contrato legado.
"""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_ndtr, logsumexp, roots_hermitenorm


FEATURE_NAMES = ("media_ansiedad", "media_evitacion", "media_estabilidad_emocional",
                 "diferencia_estabilidad_emocional", "jaccard_intereses")
INTERESTS = ("deporte", "viajes", "naturaleza", "videojuegos", "cine", "musica",
             "lectura", "tecnologia", "cultura", "gastronomia", "ocio_nocturno",
             "actividades_sociales")


def t0_features(frame):
    """Cinco candidatos simétricos del MVP; exige respuestas completas válidas.

    No usa T1, no imputa, no selecciona ítems. La clave ECR corresponde SOLO al
    orden abreviado español 2023 documentado en DATASET_MVP_DESIGN, no a otra
    copia. TIPI ES=(8-item4+item9)/2. Otras dimensiones quedan para sensibilidades.
    """
    values = {}
    for side in ("a", "b"):
        def block(prefix, size):
            a = frame[[f"{side}_{prefix}_{j:02d}" for j in range(1, size + 1)]].to_numpy(float)
            if not np.isfinite(a).all() or not ((a >= 1) & (a <= 7) & (a == np.floor(a))).all():
                raise ValueError(f"Ítems {side}/{prefix} incompletos o fuera de 1..7")
            return a
        tipi, ecr = block("tipi", 10), block("ecr12", 12)
        anxiety = ecr[:, np.array([2, 3, 7, 8, 10, 12]) - 1].mean(axis=1)
        avoid = ecr[:, np.array([1, 4, 5, 6, 9, 11]) - 1].copy()
        avoid[:, -1] = 8 - avoid[:, -1]
        values[side] = (anxiety, avoid.mean(axis=1), (8 - tipi[:, 3] + tipi[:, 8]) / 2)
    interests = [frame[[f"{s}_interes_{j}" for j in INTERESTS]].to_numpy(float)
                 for s in ("a", "b")]
    if any(not np.isin(a, [0, 1]).all() for a in interests):
        raise ValueError("Intereses incompletos o distintos de 0/1")
    union = np.logical_or(*interests).sum(axis=1)
    if np.any(union == 0):
        raise ValueError("Jaccard indefinido con unión vacía; no sustituir por 1")
    a, b = values["a"], values["b"]
    return np.column_stack([(a[i] + b[i]) / 2 for i in range(3)] + [
        np.abs(a[2] - b[2]), np.logical_and(*interests).sum(axis=1) / union])


def _log_interval(lo, hi):
    # Reflejar intervalos positivos evita restar dos CDF próximas a uno.
    reflect = lo > 0
    left = np.where(reflect, -hi, lo)
    right = np.where(reflect, -lo, hi)
    log_hi, log_lo = log_ndtr(right), log_ndtr(left)
    delta = np.minimum(log_lo - log_hi, -np.finfo(float).eps)
    return log_hi + np.log(-np.expm1(delta))


@dataclass
class FitDiagnostics:
    converged: bool
    message: str
    iterations: int
    nll: float
    parameters: int
    nodes_per_axis: int
    max_abs_gradient: float
    at_bound: bool


class OrdinalDyadicSEM:
    """S_A/S_B normales con igual media/varianza y covarianza libre.

    y*_sj=lambda_j S_s+epsilon_sj, epsilon~N(0,1), umbrales iguales A/B.
    lambda_1=1, tau_1,1=0; se estima mu, v y rho (también negativo).
    Con X: mu_i=alpha+X_i beta. Es SEM estructural asociativo; NO es el
    calibrador del target. Sin X: puntuación EAP de Q si c=rho*v>0.
    """

    def __init__(self, categories, nodes=41):
        if not isinstance(categories, int) or categories < 2:
            raise ValueError("Declarar K>=2 según la copia; no inferirlo del máximo observado")
        if not isinstance(nodes, int) or nodes < 5:
            raise ValueError("Usar al menos cinco nodos por eje")
        self.categories, self.nodes = categories, nodes
        z, w = roots_hermitenorm(nodes)
        zp, zm = np.meshgrid(z, z, indexing="ij")
        self.zp, self.zm = zp.ravel(), zm.ravel()
        self.logw = np.log(np.outer(w, w).ravel() / (2 * np.pi))

    def _y(self, y):
        y = np.asarray(y, dtype=float)
        if y.ndim != 3 or y.shape[1:] != (2, 7) or len(y) == 0:
            raise ValueError("Se esperan N díadas x 2 miembros x 7 indicadores")
        if not np.isfinite(y).all() or not ((y >= 0) & (y < self.categories) & (y == np.floor(y))).all():
            raise ValueError("Se requieren 14 respuestas válidas 0..K-1, sin imputar T1")
        return y.astype(int)

    def _unpack(self, theta):
        k = self.categories
        loads = np.r_[1., np.exp(theta[:6])]
        cuts = np.empty((7, k - 1))
        pos = 6
        for j in range(7):
            cuts[j, 0] = 0 if j == 0 else theta[pos]
            pos += j != 0
            if k > 2:
                cuts[j, 1:] = cuts[j, 0] + np.cumsum(np.exp(theta[pos:pos + k - 2]))
                pos += k - 2
        alpha, v, rho = theta[pos], np.exp(theta[pos + 1]), np.tanh(theta[pos + 2])
        return loads, cuts, alpha, v, rho * v, theta[pos + 3:]

    def _posterior(self, theta, y, x):
        loads, cuts, alpha, v, c, beta = self._unpack(theta)
        mu = alpha + x @ beta
        plus = np.sqrt((v + c) / 2) * self.zp
        minus = np.sqrt((v - c) / 2) * self.zm
        # La cuadratura suma/diferencia es simétrica bajo el intercambio A/B.
        joint = np.broadcast_to(self.logw, (len(y), len(self.logw))).copy()
        for side, sign in ((0, 1), (1, -1)):
            s = mu[:, None] + plus + sign * minus
            for j in range(7):
                boundaries = np.r_[-np.inf, cuts[j], np.inf]
                low = boundaries[y[:, side, j]][:, None] - loads[j] * s
                high = boundaries[y[:, side, j] + 1][:, None] - loads[j] * s
                joint += _log_interval(low, high)
        evidence = logsumexp(joint, axis=1)
        return evidence, joint - evidence[:, None], mu, plus, minus

    def _objective(self, theta, y, x):
        """Verosimilitud y gradiente analítico de la misma cuadratura."""
        evidence, posterior, mu, plus, minus = self._posterior(theta, y, x)
        weights = np.exp(posterior)
        loads, cuts, _, v, c, _ = self._unpack(theta)
        rho = c / v
        dl = np.zeros(7)
        dt = np.zeros_like(cuts)
        dmu = np.zeros(len(y))
        dv = dr = 0.
        for side, sign in ((0, 1), (1, -1)):
            deviation = plus + sign * minus
            s = mu[:, None] + deviation
            dr_s = .5 * ((1 - rho) * plus - sign * (1 + rho) * minus)
            for j in range(7):
                cat = y[:, side, j]
                boundaries = np.r_[-np.inf, cuts[j], np.inf]
                low = boundaries[cat][:, None] - loads[j] * s
                high = boundaries[cat + 1][:, None] - loads[j] * s
                logp = _log_interval(low, high)
                low_ratio = np.exp(-.5 * low ** 2 - .5 * np.log(2 * np.pi) - logp)
                high_ratio = np.exp(-.5 * high ** 2 - .5 * np.log(2 * np.pi) - logp)
                deta = weights * (low_ratio - high_ratio)
                dl[j] += np.sum(deta * s) * loads[j]
                ds = deta * loads[j]
                dmu += ds.sum(axis=1)
                dv += np.sum(ds * deviation) / 2
                dr += np.sum(ds * dr_s)
                for cut in range(self.categories - 1):
                    dt[j, cut] += np.sum(weights[cat == cut] * high_ratio[cat == cut])
                    dt[j, cut] -= np.sum(weights[cat == cut + 1] * low_ratio[cat == cut + 1])
        gradient = dl[1:].tolist()
        for j in range(7):
            if j:
                gradient.append(dt[j].sum())
            for cut in range(1, self.categories - 1):
                gradient.append((cuts[j, cut] - cuts[j, cut - 1]) * dt[j, cut:].sum())
        gradient.extend([dmu.sum(), dv, dr])
        gradient.extend(dmu @ x)
        return -evidence.sum(), -np.asarray(gradient)

    def fit(self, y, x=None, maxiter=300, initial_theta=None):
        y = self._y(y)
        self.has_predictors = x is not None
        x = np.empty((len(y), 0)) if x is None else np.asarray(x, dtype=float)
        if x.ndim != 2 or len(x) != len(y) or not np.isfinite(x).all():
            raise ValueError("X debe ser matriz T0 completa, N filas")
        self.x_mean = x.mean(axis=0)
        self.x_scale = x.std(axis=0)
        if np.any(self.x_scale < 1e-8):
            raise ValueError("Eliminar/revisar predictores constantes dentro de train")
        x = (x - self.x_mean) / self.x_scale
        if np.linalg.matrix_rank(np.column_stack([np.ones(len(x)), x])) != x.shape[1] + 1:
            raise ValueError("Diseño T0 sin rango completo")
        # Falta de categorías se detecta en el pool A/B de cada ítem de train.
        for j in range(7):
            if len(np.unique(y[:, :, j])) != self.categories:
                raise ValueError(f"Ítem {j+1}: categorías sin soporte en train")
        # Inicio común, solo para optimización; no se fijan umbrales estimados.
        theta, bounds = [0.] * 6, [(-2., 2.)] * 6
        for j in range(7):
            if j:
                theta.append(0.)
                bounds.append((-5., 5.))
            theta.extend([np.log(.8)] * (self.categories - 2))
            bounds.extend([(-3., 1.5)] * (self.categories - 2))
        theta.extend([1., 0., np.arctanh(.4)] + [0.] * x.shape[1])
        bounds.extend([(-5., 5.), (-4., 3.), (-2.5, 2.5)] + [(-4., 4.)] * x.shape[1])
        if initial_theta is not None:
            initial_theta = np.asarray(initial_theta, float)
            if initial_theta.shape != (len(theta),) or not np.isfinite(initial_theta).all():
                raise ValueError("Inicio incompatible con dimensiones del modelo")
            theta = initial_theta.copy()
        result = minimize(lambda t: self._objective(t, y, x), theta,
                          jac=True, method="L-BFGS-B", bounds=bounds,
                          options={"maxiter": maxiter, "ftol": 1e-11, "gtol": 1e-5, "maxfun": 100000})
        self.theta = result.x
        at_bound = any(min(abs(t - lo), abs(t - hi)) < 1e-5
                       for t, (lo, hi) in zip(result.x, bounds))
        self.diagnostics = FitDiagnostics(bool(result.success), str(result.message),
            int(result.nit), float(result.fun), len(result.x), self.nodes,
            float(np.max(np.abs(result.jac))), at_bound)
        return self

    def score_q(self, y, nodes=None):
        """EAP y SD posterior condicionadas a parámetros fijos; nunca recibe X.

        SD excluye incertidumbre de parámetros/modelo. No habilita uso real sin
        cierre de copia, ventanas y validación. Rechaza calibrador condicionado a X.
        """
        if self.has_predictors:
            raise ValueError("Un SEM condicionado a T0 no puede construir el target Q")
        if not self.diagnostics.converged or self.diagnostics.at_bound:
            raise ValueError("Calibración no convergida o en límite numérico")
        y = self._y(y)
        _, _, _, v, c, _ = self._unpack(self.theta)
        if not 0 < c < v:
            raise ValueError("No hay componente común positivo no degenerado; no forzar Q")
        engine = self if nodes is None else OrdinalDyadicSEM(self.categories, nodes)
        _, posterior, mu, plus, _ = engine._posterior(self.theta, y, np.empty((len(y), 0)))
        p = np.exp(posterior)
        # E[Q|S_A,S_B], Var[Q|S_A,S_B] en la descomposición restringida.
        conditional = mu[:, None] + 2 * c / (v + c) * plus
        eap = np.sum(p * conditional, axis=1)
        variance = c * (v - c) / (v + c) + np.sum(p * (conditional - eap[:, None]) ** 2, axis=1)
        return eap, np.sqrt(np.maximum(variance, 0))

    def predict_t0(self, x):
        """Media latente condicional del SEM estructural; no puntúa el target."""
        if not self.has_predictors or not self.diagnostics.converged or self.diagnostics.at_bound:
            raise ValueError("Se requiere SEM estructural convergido sin límites activos")
        x = np.asarray(x, float)
        if x.ndim != 2 or x.shape[1] != len(self.x_mean) or not np.isfinite(x).all():
            raise ValueError("X nueva inválida")
        _, _, alpha, _, _, beta = self._unpack(self.theta)
        return alpha + ((x - self.x_mean) / self.x_scale) @ beta
