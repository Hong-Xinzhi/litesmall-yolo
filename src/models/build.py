import copy
from pathlib import Path

import torch
import yaml
from ultralytics.nn.tasks import DetectionModel
from ultralytics.utils.torch_utils import get_flops

from src.models.lite import convert_c2f_to_lite

ROOT = Path(__file__).resolve().parents[2]

VARIANTS = {
    "E0": ("yolov8n_baseline.yaml", []),
    "E1": ("yolov8n_baseline.yaml", [2, 4, 6, 8, 12, 15, 18, 21]),
    "E2": ("yolov8n_p2.yaml", [18, 21]),
    "E3": ("yolov8n_p2.yaml", [2, 4, 6, 8, 12, 15, 18, 21, 24, 27]),
}


def _load_config(variant: str, p2_channels: int) -> dict:
    if variant not in VARIANTS:
        raise ValueError(f"Unknown variant: {variant}")
    filename, _ = VARIANTS[variant]
    cfg = yaml.safe_load((ROOT / "configs" / "models" / filename).read_text(encoding="utf-8"))
    cfg["scale"] = "n"
    if filename == "yolov8n_p2.yaml":
        if p2_channels not in {16, 32}:
            raise ValueError("p2_channels must be 16 or 32")
        if cfg["head"][8][2] != "C2f":
            raise RuntimeError("P2 layer layout changed")
        cfg["head"][8][3][0] = 64 if p2_channels == 16 else 128
    return cfg


def build_model(variant: str, p2_channels: int = 32, nc: int = 10) -> DetectionModel:
    cfg = _load_config(variant, p2_channels)
    model = DetectionModel(cfg, ch=3, nc=nc, verbose=False)
    indices = VARIANTS[variant][1]
    if indices:
        convert_c2f_to_lite(model, indices)
    return model


def load_matching_weights(model: torch.nn.Module, weights_path: Path) -> tuple[int, int]:
    checkpoint = torch.load(weights_path, map_location="cpu", weights_only=False)
    source_model = checkpoint["model"] if isinstance(checkpoint, dict) and "model" in checkpoint else checkpoint
    source = source_model.state_dict() if hasattr(source_model, "state_dict") else source_model
    target = model.state_dict()
    matched = {key: value for key, value in target.items() if key in source and source[key].shape == value.shape}
    model.load_state_dict(matched, strict=False)
    return len(matched), len(target) - len(matched)


def model_stats(model: torch.nn.Module, imgsz: int = 640) -> dict[str, float]:
    params = sum(parameter.numel() for parameter in model.parameters())
    cpu_model = copy.deepcopy(model).float().eval()
    gflops = float(get_flops(cpu_model, imgsz=imgsz))
    if params <= 0 or gflops <= 0:
        raise RuntimeError("Model profiling failed: params and gflops must be positive")
    return {"params": float(params), "gflops": gflops}


def select_final_variant(rows: dict[str, dict[str, float]]) -> str:
    for key in ("E0", "E1", "E3_32", "E3_16"):
        if rows[key]["params"] <= 0 or rows[key]["gflops"] <= 0:
            raise ValueError(f"Invalid profiling metrics for {key}")
    baseline = rows["E0"]
    for candidate in ("E3_32", "E3_16", "E1"):
        if rows[candidate]["params"] < baseline["params"] and rows[candidate]["gflops"] < baseline["gflops"]:
            return candidate
    return "NONE"