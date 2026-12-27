"""Audita artefactos guardados de la CLI sintética v0.1 sin volver a entrenar."""
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd
from tfg.data.schema import validate, FIELDS
from tfg.data.synthetic import generate
from tfg.evaluation.splits import assert_disjoint


def verify(out_dir=Path("experiments/synthetic_baseline"), check_sources=True):
    out = Path(out_dir)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    data = out / "relationships.jsonl"
    if not data.exists():
        data = Path("data/synthetic/relationships.jsonl")
    schema_path = out / "relationship.schema.json"
    if not schema_path.exists():
        schema_path = Path("configs/relationship.schema.json")

    rows = [json.loads(line) for line in data.read_text(encoding="utf-8").splitlines()]
    validate(rows)
    assert rows == generate(manifest["config"]["n_relationships"], manifest["config"]["seed"])
    assert hashlib.sha256(data.read_bytes()).hexdigest() == manifest["dataset_sha256"]
    if check_sources:
        for path, digest in manifest["source_sha256"].items():
            assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest, path

    frame = pd.DataFrame(rows).set_index("relationship_id", drop=False)
    folds = json.loads((out / "splits.json").read_text(encoding="utf-8"))
    tested = []
    for fold in folds:
        assert set(fold["train"]).isdisjoint(fold["test"])
        assert set(fold["train"]) | set(fold["test"]) == set(frame.index)
        assert_disjoint(frame.loc[fold["train"]], frame.loc[fold["test"]])
        tested += fold["test"]
    assert sorted(tested) == sorted(frame.index)

    pred = pd.read_csv(out / "oof_predictions.csv")
    for _, group in pred.groupby(["variant", "model"]):
        assert sorted(group.relationship_id) == sorted(frame.index)
        for fold, g in group.groupby("fold"):
            assert set(g.relationship_id) == set(folds[fold]["test"])
    assert pred.prediction.between(0, 100).all()

    metrics_df = pd.read_csv(out / "fold_metrics.csv")
    expected_variants = 9 if manifest.get("ablations") else 2
    expected_fits = expected_variants * len(manifest["config"]["models"]) * len(folds)
    assert len(metrics_df) == expected_fits

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    assert set(schema["properties"]) == set(FIELDS)

    registry = json.loads(Path("configs/feature_registry.json").read_text(encoding="utf-8"))
    lineage = json.loads((out / "feature_lineage.json").read_text(encoding="utf-8"))
    assert set(registry) == set(lineage)
    for name, spec in registry.items():
        assert spec["sources"] == lineage[name]["sources"]
        assert all(FIELDS[s].role == "T0_RAW" for s in spec["sources"])

    print(
        f"Auditoría correcta ({out}): {len(rows)} relaciones regeneradas idénticas, "
        f"{len(metrics_df)} ajustes, {len(pred)} predicciones OOF, particiones y hashes consistentes."
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="experiments/synthetic_baseline")
    parser.add_argument("--skip-source-hashes", action="store_true")
    args = parser.parse_args(argv)
    verify(Path(args.output), check_sources=not args.skip_source_hashes)


if __name__ == "__main__":
    main()
