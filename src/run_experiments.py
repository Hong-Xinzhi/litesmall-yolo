import argparse
import json
import subprocess
import sys
from pathlib import Path

from src.aggregate_results import aggregate_results
from src.plot_results import plot_results

VARIANTS = ("E0", "E1", "E2", "E3")


def resolve_selection(path: Path) -> tuple[str, int, str]:
    selected = json.loads(Path(path).read_text(encoding="utf-8"))["selected"]
    if selected == "E3_32":
        return selected, 32, "E3"
    if selected == "E3_16":
        return selected, 16, "E3"
    if selected == "E1":
        return selected, 16, "E1"
    if selected == "NONE":
        raise SystemExit("No lightweight candidate passed preflight.")
    raise ValueError(f"Unknown selection: {selected}")


def build_variant_commands(
    variant: str,
    data: Path,
    weights: Path,
    root: Path,
    epochs: int,
    batch: int,
    imgsz: int,
    workers: int,
    p2_channels: int,
    device: str,
    warmup: int,
    iterations: int,
) -> dict[str, list[str]]:
    exp_root = Path(root).resolve() / variant
    best = exp_root / "train" / "weights" / "best.pt"
    train = [
        sys.executable,
        "-m",
        "src.train",
        "--exp",
        variant,
        "--data",
        str(data),
        "--weights",
        str(weights),
        "--p2-channels",
        str(p2_channels),
        "--epochs",
        str(epochs),
        "--batch",
        str(batch),
        "--imgsz",
        str(imgsz),
        "--workers",
        str(workers),
        "--project",
        str(exp_root),
        "--name",
        "train",
    ]
    evaluate = [
        sys.executable,
        "-m",
        "src.evaluate",
        "--weights",
        str(best),
        "--data",
        str(data),
        "--imgsz",
        str(imgsz),
        "--batch",
        str(batch),
        "--workers",
        str(workers),
        "--project",
        str(exp_root),
        "--name",
        "eval",
    ]
    benchmark = [
        sys.executable,
        "-m",
        "src.benchmark",
        "--weights",
        str(best),
        "--variant",
        variant,
        "--p2-channels",
        str(p2_channels),
        "--imgsz",
        str(imgsz),
        "--device",
        str(device),
        "--warmup",
        str(warmup),
        "--iterations",
        str(iterations),
        "--output",
        str(exp_root / "eval" / "benchmark.json"),
    ]
    return {"train": train, "evaluate": evaluate, "benchmark": benchmark}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--root", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--preflight", type=Path, default=Path("runs/preflight/selection.json"))
    parser.add_argument("--device", default="0")
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--figures", type=Path, default=Path("assets/figures"))
    args = parser.parse_args()

    _, e3_channels, final_variant = resolve_selection(args.preflight)
    args.root.mkdir(parents=True, exist_ok=True)
    for variant in VARIANTS:
        p2_channels = e3_channels if variant == "E3" else 32
        commands = build_variant_commands(
            variant=variant,
            data=args.data,
            weights=args.weights,
            root=args.root,
            epochs=args.epochs,
            batch=args.batch,
            imgsz=args.imgsz,
            workers=args.workers,
            p2_channels=p2_channels,
            device=args.device,
            warmup=args.warmup,
            iterations=args.iterations,
        )
        for stage, command in commands.items():
            print(f"[{variant}] {stage}: {' '.join(command)}", flush=True)
            subprocess.run(command, check=True)

    metrics = aggregate_results(args.root, final_variant=final_variant)
    plot_results(metrics, args.root, args.figures)
    print(metrics)


if __name__ == "__main__":
    main()