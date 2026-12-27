"""Pruebas de aislamiento de la CLI sintética legada v0.1 (F4.01)."""
import hashlib
import json
from pathlib import Path
import pytest

from tfg import cli
from scripts.verify_run import verify


def _snapshot(paths):
    snap = {}
    for p in paths:
        path = Path(p)
        snap[str(p)] = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    return snap


def test_cli_isolated_does_not_overwrite_legacy_paths(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)

    protected = [
        cli.LEGACY_DATA_PATH,
        cli.LEGACY_SCHEMA_PATH,
        cli.LEGACY_SUMMARY_PATH,
    ]
    before = _snapshot(protected)

    cfg = {
        "seed": 12345,
        "n_relationships": 30,
        "n_splits": 3,
        "target": "harmonic_satisfaction_only_provisional",
        "synthetic_only": True,
        "models": ["dummy", "ridge"],
    }
    cfg_path = tmp_path / "mini_baseline.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    out_dir = tmp_path / "isolated_run"

    cli.run(["--config", str(cfg_path), "--output", str(out_dir)])

    assert _snapshot(protected) == before
    for expected in (
        "relationships.jsonl",
        "relationship.schema.json",
        "synthetic_summary.md",
        "manifest.json",
        "metrics.json",
        "fold_metrics.csv",
        "oof_predictions.csv",
        "splits.json",
        "feature_lineage.json",
    ):
        assert (out_dir / expected).is_file(), expected

    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["isolated"] is True
    assert manifest["legacy_contract_version"] == "0.1.1"
    assert not any(".egg-info" in k for k in manifest["source_sha256"])

    # verify_run debe auditar la corrida aislada sin tocar rutas legadas.
    verify(out_dir, check_sources=True)


@pytest.mark.parametrize(
    "bad_cfg",
    [
        {"synthetic_only": False, "target": "harmonic_satisfaction_only_provisional"},
        {"synthetic_only": True, "target": "q_sem_real"},
        {"synthetic_only": True, "target": "harmonic_satisfaction_only_provisional", "data_path": "real.csv"},
        {"synthetic_only": True, "target": "harmonic_satisfaction_only_provisional", "contract_version": "0.2.0-hm-draft"},
    ],
)
def test_cli_rejects_non_legacy_or_real_configs(bad_cfg):
    with pytest.raises(ValueError):
        cli._validate_legacy_config(bad_cfg)
