"""Protecciones de la frontera T0/T1 y precisión del score ordinal."""
import numpy as np
import pytest
from scipy.special import ndtr

from tfg.sem.ordinal import FitDiagnostics, OrdinalDyadicSEM, t0_features


def fixed_model(rho=.5):
    model = OrdinalDyadicSEM(3, nodes=31)
    # 6 cargas, 6 primeros cortes libres, 7 incrementos, mu/logv/rho.
    theta = [0.] * 6
    for j in range(7):
        if j:
            theta.append(0.)
        theta.append(np.log(.8))
    theta.extend([.4, np.log(.8), np.arctanh(rho)])
    model.theta = np.array(theta)
    model.has_predictors = False
    model.diagnostics = FitDiagnostics(True, "fixed reference, not fitted", 0, 0., len(theta), 31, 0., False)
    return model


def test_ordinal_EAP_against_independent_monte_carlo():
    model = fixed_model()
    y = np.array([[[0] * 7, [2] * 7], [[1] * 7, [1] * 7]])
    eap, sd = model.score_q(y)
    rng = np.random.default_rng(42)
    q = rng.normal(.4, np.sqrt(.4), 500000)
    s = q[:, None] + rng.normal(0, np.sqrt(.4), (len(q), 2))
    for i, pattern in enumerate(y):
        weights = np.ones(len(q))
        boundaries = [-np.inf, 0, .8, np.inf]
        for side in (0, 1):
            cat = pattern[side, 0]
            weights *= (ndtr(boundaries[cat + 1] - s[:, side]) - ndtr(boundaries[cat] - s[:, side])) ** 7
        weights /= weights.sum()
        reference = weights @ q
        ref_sd = np.sqrt(weights @ (q - reference) ** 2)
        assert abs(eap[i] - reference) < .02
        assert abs(sd[i] - ref_sd) < .02


def test_symmetry_fixed_calibration_and_batch_independence():
    model = fixed_model()
    y = np.random.default_rng(9).integers(0, 3, (8, 2, 7))
    before = model.theta.copy()
    q, sd = model.score_q(y)
    assert np.allclose(q, model.score_q(y[:, ::-1])[0], atol=1e-12)
    assert np.allclose(q[:1], model.score_q(y[:1])[0], atol=1e-12)
    assert np.array_equal(before, model.theta)
    assert np.all(sd > 0)
    assert np.max(np.abs(q - model.score_q(y, nodes=45)[0])) < 1e-3


def test_invalid_or_unshared_target_is_rejected():
    y = np.ones((2, 2, 7))
    for rho in (-.3, 0):
        with pytest.raises(ValueError, match="componente común"):
            fixed_model(rho).score_q(y)
    model = fixed_model()
    y[0, 1, 3] = np.nan
    with pytest.raises(ValueError, match="14 respuestas"):
        model.score_q(y)
    model.has_predictors = True
    with pytest.raises(ValueError, match="construir el target"):
        model.score_q(np.ones((2, 2, 7)))


def test_training_rejects_empty_categories_and_constant_design():
    y = np.ones((30, 2, 7))
    with pytest.raises(ValueError, match="categorías sin soporte"):
        OrdinalDyadicSEM(3).fit(y)
    with pytest.raises(ValueError, match="constantes"):
        OrdinalDyadicSEM(3).fit(y, np.ones((30, 1)))


def test_T0_features_are_symmetric_and_do_not_read_T1():
    from tools.run_sem_synthetic import synthetic
    frame, x, _ = synthetic(30)
    frame["a_ras7_01"] = np.nan
    frame["q_sem"] = 1e9
    assert np.array_equal(x, t0_features(frame))
    swapped = frame.rename(columns={c: ("b_" + c[2:] if c.startswith("a_") else
        "a_" + c[2:] if c.startswith("b_") else c) for c in frame.columns})
    assert np.array_equal(x, t0_features(swapped))
    frame.loc[0, "a_tipi_01"] = np.nan
    with pytest.raises(ValueError, match="incompletos"):
        t0_features(frame)


def test_analytic_gradient_against_independent_finite_differences():
    model = fixed_model()
    y = np.random.default_rng(16).integers(0, 3, (6, 2, 7))
    x = np.random.default_rng(17).normal(size=(6, 2))
    theta = np.r_[model.theta, .2, -.3]
    _, gradient = model._objective(theta, y, x)
    step = 1e-5
    basis = np.eye(len(theta)) * step
    numeric = np.array([(model._objective(theta + delta, y, x)[0] -
                         model._objective(theta - delta, y, x)[0]) / (2 * step)
                        for delta in basis])
    assert np.allclose(gradient, numeric, atol=1e-6, rtol=1e-5)
