import csv
import json
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")

from src.aggregate_results import aggregate_results
from src.plot_results import plot_results


def _write_fixture(root: Path, variant: str, mAP50: float, mAP95: float, params: float):
    base = root / variant
    (base / "train").mkdir(parents=True)
    (base / "eval").mkdir()
    (base / "train" / "training_summary.json").write_text(json.dumps({"variant": variant, "metrics": {}}), encoding="utf-8")
    (base / "eval" / "metrics.json").write_text(
        json.dumps({"results": {"metrics/mAP50(B)": mAP50, "metrics/mAP50-95(B)": mAP95}, "per_class_ap50_95": {"car": mAP95}}),
        encoding="utf-8",
    )
    (base / "eval" / "benchmark.json").write_text(
        json.dumps({"params": params, "gflops": params / 400000, "weight_mb": 5.0, "fps_mean": 100.0, "fps_std": 2.0}),
        encoding="utf-8",
    )


def test_aggregate_and_plot_results(tmp_path: Path):
    root = tmp_path / "experiments"
    for name, mAP50, mAP95, params in [("E0", 0.40, 0.23, 3_000_000), ("E1", 0.39, 0.22, 2_000_000)]:
        _write_fixture(root, name, mAP50, mAP95, params)
    csv_path = aggregate_results(root, final_variant="E1")
    table = pd.read_csv(csv_path)
    assert list(table["variant"]) == ["E0", "E1"]
    output = tmp_path / "figures"
    files = plot_results(csv_path, root, output)
    assert len(files) >= 3
    assert all(path.exists() and path.stat().st_size > 0 for path in files)
