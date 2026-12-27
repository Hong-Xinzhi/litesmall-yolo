import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def _save_bar(data, x, y, title, ylabel, path):
    ax = data.plot.bar(x=x, y=y, legend=False, figsize=(7, 4))
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=180)
    plt.close(ax.figure)


def plot_results(metrics_csv: Path, experiment_root: Path, output: Path) -> list[Path]:
    output.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(metrics_csv)
    files = []
    for filename, column, title, ylabel in [
        ("metrics_comparison.png", "mAP50_95", "mAP50-95 by model", "mAP50-95"),
        ("lightweight_comparison.png", "gflops", "GFLOPs by model", "GFLOPs"),
        ("fps_comparison.png", "fps_mean", "FPS by model", "FPS"),
    ]:
        path = output / filename
        _save_bar(data, "variant", column, title, ylabel, path)
        files.append(path)
    per_class = {}
    for variant_dir in sorted(path for path in Path(experiment_root).iterdir() if path.is_dir() and path.name.startswith("E")):
        metrics = json.loads((variant_dir / "eval" / "metrics.json").read_text(encoding="utf-8"))
        per_class[variant_dir.name] = metrics["per_class_ap50_95"]
    frame = pd.DataFrame(per_class).T
    ax = frame.plot.bar(figsize=(11, 5))
    ax.set_title("Per-class AP50-95")
    ax.set_ylabel("AP50-95")
    ax.figure.tight_layout()
    path = output / "per_class_ap.png"
    ax.figure.savefig(path, dpi=180)
    plt.close(ax.figure)
    files.append(path)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics", type=Path, default=Path("runs/experiments/metrics.csv"))
    parser.add_argument("--experiment-root", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--output", type=Path, default=Path("assets/figures"))
    args = parser.parse_args()
    print("\n".join(str(path) for path in plot_results(args.metrics, args.experiment_root, args.output)))


if __name__ == "__main__":
    main()
