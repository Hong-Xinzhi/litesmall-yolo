import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from src.models.build import model_stats


def load_checkpoint_model(weights: Path) -> torch.nn.Module:
    checkpoint = torch.load(weights, map_location="cpu", weights_only=False)
    model = checkpoint["model"] if isinstance(checkpoint, dict) and "model" in checkpoint else checkpoint
    if not isinstance(model, torch.nn.Module):
        raise TypeError(f"No torch model found in {weights}")
    return model


def _resolve_device(device: str) -> torch.device:
    return torch.device(f"cuda:{device}" if str(device).isdigit() else str(device))


def measure_fps(model, imgsz: int, device: str, warmup: int, iterations: int, allow_cpu: bool) -> dict:
    resolved = _resolve_device(device)
    if resolved.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available")
    if resolved.type == "cpu" and not allow_cpu:
        raise ValueError("CPU benchmarking requires --allow-cpu")
    model = model.float().to(resolved).eval()
    dummy = torch.randn(1, 3, imgsz, imgsz, device=resolved)
    elapsed = []
    with torch.inference_mode():
        for _ in range(warmup):
            model(dummy)
        if resolved.type == "cuda":
            torch.cuda.synchronize(resolved)
        for _ in range(iterations):
            start = time.perf_counter()
            model(dummy)
            if resolved.type == "cuda":
                torch.cuda.synchronize(resolved)
            elapsed.append(time.perf_counter() - start)
    seconds = np.asarray(elapsed, dtype=np.float64)
    fps = 1.0 / seconds
    return {
        "fps_mean": float(fps.mean()),
        "fps_std": float(fps.std(ddof=1)) if len(fps) > 1 else 0.0,
        "latency_ms_mean": float(seconds.mean() * 1000),
        "iterations": iterations,
        "warmup": warmup,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--variant", choices=["E0", "E1", "E2", "E3"], required=True)
    parser.add_argument("--p2-channels", type=int, choices=[16, 32], default=32)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--device", default="0")
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--allow-cpu", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    model = load_checkpoint_model(args.weights)
    payload = {
        "variant": args.variant,
        "weights": str(args.weights),
        "weight_mb": args.weights.stat().st_size / (1024 * 1024),
        "imgsz": args.imgsz,
        **model_stats(model, args.imgsz),
        **measure_fps(model, args.imgsz, args.device, args.warmup, args.iterations, args.allow_cpu),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()