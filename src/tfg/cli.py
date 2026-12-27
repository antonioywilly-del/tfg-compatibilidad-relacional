"""CLI legada v0.1: reproduce generación, EDA, CV y ablaciones sintéticas.

Aislada desde F4.01: por defecto toda salida se escribe dentro de --output y no
modifica rutas fijas del repositorio (data/synthetic, configs/ ni experiments/).
Solo actualiza esas rutas legadas si se pasa --update-legacy-artifacts.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sys
import numpy as np
import pandas as pd
from tfg.data.schema import export_schema
from tfg.data.synthetic import generate
from tfg.features.pairs import build
from tfg.compatibility.models import SymmetricRegressor
from tfg.evaluation.splits import person_disjoint_folds
from tfg.evaluation.metrics import metrics
from tfg.evaluation.eda import eda, error_analysis

LEGACY_DATA_PATH = Path("data/synthetic/relationships.jsonl")
LEGACY_SCHEMA_PATH = Path("configs/relationship.schema.json")
LEGACY_SUMMARY_PATH = Path("experiments/synthetic_summary.md")
FORBIDDEN_REAL_KEYS = ("data_path", "input_csv", "real_data", "forms_csv")


def _validate_legacy_config(config):
    if not isinstance(config, dict):
        raise ValueError("La configuración legada v0.1 debe ser un objeto JSON.")
    if any(config.get(k) for k in FORBIDDEN_REAL_KEYS):
        raise ValueError(
            "La CLI legada v0.1 no admite datos reales ni rutas de entrada externas."
        )
    if (
        config.get("synthetic_only") is not True
        or config.get("target") != "harmonic_satisfaction_only_provisional"
    ):
        raise ValueError("Esta CLI solo ejecuta el contrato sintético v0.1")
    contract = config.get("contract_version", "0.1.1")
    if contract != "0.1.1":
        raise ValueError(
            f"Contrato {contract!r} no compatible con la CLI legada v0.1 (solo 0.1.1)."
        )


def _source_hashes():
    hashes = {}
    for root in ("src", "configs", "tests"):
        root_path = Path(root)
        if not root_path.exists():
            continue
        for p in sorted(root_path.rglob("*")):
            if not p.is_file():
                continue
            parts = set(p.parts)
            if "__pycache__" in parts or any(part.endswith(".egg-info") for part in p.parts):
                continue
            hashes[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return hashes


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/baseline.json")
    parser.add_argument("--output", default="experiments/synthetic_baseline")
    parser.add_argument("--ablations", action="store_true")
    parser.add_argument(
        "--update-legacy-artifacts",
        action="store_true",
        help=(
            "Actualiza además las rutas fijas legadas "
            "(data/synthetic/relationships.jsonl, configs/relationship.schema.json y "
            "experiments/synthetic_summary.md). Por defecto todo se aísla en --output."
        ),
    )
    args = parser.parse_args(argv)
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    _validate_legacy_config(config)

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    rows = generate(config["n_relationships"], config["seed"])
    dataset_text = "".join(
        json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows
    )
    data = out / "relationships.jsonl"
    data.write_text(dataset_text, encoding="utf-8")

    schema_path = out / "relationship.schema.json"
    export_schema(schema_path)

    if args.update_legacy_artifacts:
        LEGACY_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        LEGACY_DATA_PATH.write_text(dataset_text, encoding="utf-8")
        export_schema(LEGACY_SCHEMA_PATH)

    frame = pd.DataFrame(rows)
    summary = eda(frame, out)
    features, lineage = build(frame)
    features.to_csv(out / "features.csv", index=False)
    (out / "feature_lineage.json").write_text(
        json.dumps(
            {
                n: {
                    "role": "T0_RAW" if n in sources and len(sources) == 1 else "T0_DERIVED",
                    "sources": sources,
                }
                for n, sources in lineage.items()
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    folds = list(person_disjoint_folds(frame, config["n_splits"], config["seed"]))
    (out / "splits.json").write_text(
        json.dumps(
            [
                {
                    "train": frame.iloc[tr].relationship_id.tolist(),
                    "test": frame.iloc[te].relationship_id.tolist(),
                }
                for tr, te in folds
            ],
            indent=2,
        ),
        encoding="utf-8",
    )
    variants = [("raw", False, ()), ("raw_pair", True, ())]
    if args.ablations:
        for block in (
            "personalidad",
            "apego",
            "valores",
            "estilo_de_vida",
            "proyecto_vital",
            "expectativas",
            "preferencias",
        ):
            variants.append(("without_" + block, True, (block,)))
    scores, predictions = [], []
    for name, derived, drop in variants:
        for model in config["models"]:
            for fold, (train, test) in enumerate(folds):
                trainframe, testframe = frame.iloc[train], frame.iloc[test]
                estimator = SymmetricRegressor(model, derived, drop, config["seed"])
                estimator.fit(trainframe, trainframe.calidad_relacion_0_100)
                pred = estimator.predict(testframe)
                scores.append(
                    {
                        "variant": name,
                        "model": model,
                        "fold": fold,
                        "n_train": len(train),
                        "n_test": len(test),
                        **metrics(testframe.calidad_relacion_0_100, pred),
                    }
                )
                predictions.extend(
                    {
                        "variant": name,
                        "model": model,
                        "fold": fold,
                        "relationship_id": rid,
                        "target": float(y),
                        "prediction": float(p),
                    }
                    for rid, y, p in zip(
                        testframe.relationship_id,
                        testframe.calidad_relacion_0_100,
                        pred,
                    )
                )
            print(f"Completado {name} / {model}", flush=True)
    scoredf, predf = pd.DataFrame(scores), pd.DataFrame(predictions)
    scoredf.to_csv(out / "fold_metrics.csv", index=False)
    predf.to_csv(out / "oof_predictions.csv", index=False)
    aggregate = [
        {"variant": v, "model": m, **metrics(g.target, g.prediction)}
        for (v, m), g in predf.groupby(["variant", "model"])
    ]
    (out / "metrics.json").write_text(
        json.dumps(aggregate, indent=2, allow_nan=False), encoding="utf-8"
    )
    error_analysis(frame, predf, out)
    packages = {
        p: importlib.metadata.version(p)
        for p in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "pytest")
    }
    sources = _source_hashes()
    summary_path = out / "synthetic_summary.md"
    manifest = {
        "warning": "SYNTHETIC_ONLY_NO_SCIENTIFIC_CLAIMS",
        "legacy_contract_version": "0.1.1",
        "isolated": not args.update_legacy_artifacts,
        "dataset_path": str(data),
        "schema_path": str(schema_path),
        "summary_path": str(summary_path),
        "config": config,
        "ablations": args.ablations,
        "python": sys.version,
        "platform": platform.platform(),
        "packages": packages,
        "dataset_sha256": hashlib.sha256(data.read_bytes()).hexdigest(),
        "source_sha256": sources,
        "eda": summary,
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    lines = [
        "# Verificación sintética de la primera iteración",
        "",
        "Estos resultados verifican la implementación; no estiman rendimiento en personas reales.",
        "",
        (
            f"Semilla {config['seed']}; {len(frame)} relaciones; "
            f"{summary['n_people']} identidades; {summary['n_components']} componentes; "
            f"{len(folds)} folds disjuntos."
        ),
        "",
        "| Variante | Modelo | MAE | RMSE | R² | Pearson | Spearman |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    fmt = lambda x: "N/D" if x is None else f"{x:.3f}"
    for row in aggregate:
        lines.append(
            "| "
            + " | ".join(
                [row["variant"], row["model"]]
                + [fmt(row[k]) for k in ("mae", "rmse", "r2", "pearson", "spearman")]
            )
            + " |"
        )
    lines += [
        "",
        "Métricas agrupadas sobre predicciones out-of-fold; no son métricas de un test final reservado. Correlaciones de predicción constante por fold: N/D. La media del Dummy cambia entre folds: su correlación OOF puede no ser nula.",
        "",
        "No se ha seleccionado un modelo ni ajustado hiperparámetros usando estos resultados. Artefactos locales en experiments/synthetic_baseline; no versionar predicciones reales.",
    ]
    summary_text = "\n".join(lines) + "\n"
    summary_path.write_text(summary_text, encoding="utf-8")
    if args.update_legacy_artifacts:
        LEGACY_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
        LEGACY_SUMMARY_PATH.write_text(summary_text, encoding="utf-8")
    print(f"Resultado: {out.resolve()}")
    return out


def main():
    run()


if __name__ == "__main__":
    main()
