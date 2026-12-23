import argparse
import csv
import json
from pathlib import Path

from src.models.build import build_model, model_stats, select_final_variant


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--output", type=Path, default=Path("runs/preflight"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = {}
    for key, variant, channels in [
        ("E0", "E0", 32),
        ("E1", "E1", 32),
        ("E2", "E2", 32),
        ("E3_32", "E3", 32),
        ("E3_16", "E3", 16),
    ]:
        rows[key] = model_stats(build_model(variant, p2_channels=channels), args.imgsz)
    selected = select_final_variant(rows)
    with (args.output / "model_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["variant", "params", "gflops"])
        writer.writeheader()
        writer.writerows({"variant": key, **value} for key, value in rows.items())
    (args.output / "selection.json").write_text(json.dumps({"selected": selected, "rows": rows}, indent=2), encoding="utf-8")
    print(json.dumps({"selected": selected, "rows": rows}, indent=2))
    if selected == "NONE":
        raise SystemExit("No candidate is lighter than baseline; do not claim a lightweight model.")


if __name__ == "__main__":
    main()