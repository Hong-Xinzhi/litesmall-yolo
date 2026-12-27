import argparse
import csv
import json
from pathlib import Path


def aggregate_results(experiment_root: Path, final_variant: str = "NONE") -> Path:
    rows = []
    for variant_dir in sorted(path for path in Path(experiment_root).iterdir() if path.is_dir() and path.name.startswith("E")):
        eval_dir = variant_dir / "eval"
        metrics = json.loads((eval_dir / "metrics.json").read_text(encoding="utf-8"))
        benchmark = json.loads((eval_dir / "benchmark.json").read_text(encoding="utf-8"))
        results = metrics["results"]
        rows.append(
            {
                "variant": variant_dir.name,
                "mAP50": results["metrics/mAP50(B)"],
                "mAP50_95": results["metrics/mAP50-95(B)"],
                "params_m": benchmark["params"] / 1_000_000,
                "gflops": benchmark["gflops"],
                "weight_mb": benchmark["weight_mb"],
                "fps_mean": benchmark["fps_mean"],
                "fps_std": benchmark["fps_std"],
                "is_final": variant_dir.name == final_variant,
            }
        )
    if not rows:
        raise FileNotFoundError(f"No experiment directories under {experiment_root}")
    output = Path(experiment_root) / "metrics.csv"
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment-root", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--final-variant", default="NONE")
    args = parser.parse_args()
    print(aggregate_results(args.experiment_root, args.final_variant))


if __name__ == "__main__":
    main()
