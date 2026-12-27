"""Ejercicio reproducible exclusivamente sintético; no lee datos de participantes.

Desde la raíz: .venv/Scripts/python.exe tools/run_sem_synthetic.py
"""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tfg.evaluation.splits import person_disjoint_folds, assert_disjoint
from tfg.sem.ordinal import FEATURE_NAMES, INTERESTS, OrdinalDyadicSEM, t0_features


def synthetic(n=300, seed=20261203):
    rng = np.random.default_rng(seed)
    columns = {}
    for side in ("a", "b"):
        for prefix, count in (("tipi", 10), ("ecr12", 12)):
            for j in range(1, count + 1):
                columns[f"{side}_{prefix}_{j:02d}"] = rng.integers(1, 8, n)
        for name in INTERESTS:
            columns[f"{side}_interes_{name}"] = rng.binomial(1, .5, n)
    frame = pd.DataFrame(columns)
    # Garantiza unión no vacía, sin convertir un bloque omitido en ceros.
    frame["a_interes_musica"] = 1
    frame["person_a_id"] = [f"SYNTH_A_{i}" for i in range(n)]
    frame["person_b_id"] = [f"SYNTH_B_{i}" for i in range(n)]
    x = t0_features(frame)
    # Media poblacional ficticia: no es normalización aprendida de un test real.
    center = np.array([4., 4., 4., 1.6, .35])
    scale = np.array([.6, .6, 1., 1.2, .15])
    beta = np.array([-.25, -.2, .3, -.12, .15])
    q = .8 + ((x - center) / scale) @ beta + rng.normal(0, np.sqrt(.4), n)
    s = q[:, None] + rng.normal(0, np.sqrt(.35), (n, 2))
    loads = np.array([1., .85, 1.1, .9, 1.2, .95, 1.05])
    cuts = np.tile([0., .7, 1.4, 2.1], (7, 1))
    latent = s[:, :, None] * loads + rng.normal(size=(n, 2, 7))
    y = (latent[:, :, :, None] > cuts).sum(axis=-1)
    return frame, x, y


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=300)
    parser.add_argument("--nodes", type=int, default=41)
    parser.add_argument("--maxiter", type=int, default=250)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/06_modelos_y_variable_objetivo/estudio_sem_q/SYNTHETIC_CHECK.json")
    args = parser.parse_args()
    frame, x, y = synthetic(args.n)
    tr, te = next(person_disjoint_folds(frame, n_splits=3, seed=20261203))
    assert_disjoint(frame.iloc[tr], frame.iloc[te])
    print(f"Sintéticos: {len(tr)} train / {len(te)} test, nodos={args.nodes}", flush=True)
    measure = OrdinalDyadicSEM(5, args.nodes).fit(y[tr], maxiter=args.maxiter)
    print("Medición:", asdict(measure.diagnostics), flush=True)
    result = {"date": "2026-12-03", "synthetic_only": True, "seed": 20261203,
              "real_data_used": False, "scientific_validation": False,
              "collection_ready": False, "estimator": "experimental ordinal probit marginal ML",
              "n_train_dyads": len(tr), "n_test_dyads": len(te),
              "independent_synthetic_person_components": args.n,
              "synthetic_categories": 5, "RAS_copy_selected": False,
              "measurement": asdict(measure.diagnostics), "features": list(FEATURE_NAMES),
              "data_sha256": hashlib.sha256(y.tobytes() + x.tobytes()).hexdigest()}
    if measure.diagnostics.converged and not measure.diagnostics.at_bound:
        q, sd = measure.score_q(y[te])
        qswap, _ = measure.score_q(y[te, ::-1])
        qfine, sdfine = measure.score_q(y[te], nodes=2 * args.nodes + 1)
        fine_engine = OrdinalDyadicSEM(5, 2 * args.nodes + 1)
        fine_nll, fine_grad = fine_engine._objective(measure.theta, y[tr], np.empty((len(tr), 0)))
        result["scoring_checks"] = {
            "max_AB_difference": float(np.max(np.abs(q - qswap))),
            "max_EAP_change_finer_quadrature": float(np.max(np.abs(q - qfine))),
            "max_SD_change_finer_quadrature": float(np.max(np.abs(sd - sdfine))),
            "posterior_SD_min": float(sd.min()),
            "train_NLL_per_dyad_change_finer_quadrature": float((fine_nll - measure.diagnostics.nll) / len(tr)),
            "max_abs_train_gradient_finer_quadrature": float(np.max(np.abs(fine_grad))),
            "parameters_reestimated_on_test": False,
            "numerical_precision_accepted_for_real_use": False}
        before = measure.theta.copy()
        measure.score_q(np.concatenate([y[te], y[te][:1]]))
        result["scoring_checks"]["parameters_unchanged_after_scoring"] = bool(np.array_equal(before, measure.theta))
    structural = OrdinalDyadicSEM(5, args.nodes).fit(y[tr], x[tr], maxiter=args.maxiter)
    print("Estructural:", asdict(structural.diagnostics), flush=True)
    loads, cuts, alpha, v, c, beta = structural._unpack(structural.theta)
    result["structural"] = {**asdict(structural.diagnostics),
        "standardized_X_coefficients": dict(zip(FEATURE_NAMES, beta.tolist())),
        "latent_intercept": float(alpha), "residual_common_covariance": float(c),
        "residual_individual_variance": float(v), "loadings": loads.tolist(),
        "thresholds": cuts.tolist(), "causal_interpretation": False,
        "coefficients_are_scientific_findings": False,
        "iid_standard_errors_reported": False}
    if structural.diagnostics.converged and not structural.diagnostics.at_bound:
        prediction = structural.predict_t0(x[te])
        result["structural"]["finite_T0_predictions"] = bool(np.isfinite(prediction).all())
        try:
            structural.score_q(y[te])
        except ValueError:
            result["structural"]["T0_conditioned_target_rejected"] = True
    result["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (ROOT / "src/tfg/sem/ordinal.py", Path(__file__))}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Evidencia: {args.output}", flush=True)
    if not (measure.diagnostics.converged and structural.diagnostics.converged):
        raise SystemExit("No convergió al menos un modelo: revisar diagnóstico; no usar scores")


if __name__ == "__main__":
    main()
