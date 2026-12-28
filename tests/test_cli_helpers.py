from pathlib import Path
from types import SimpleNamespace

import torch
from torch import nn

from src.benchmark import _resolve_device, measure_fps
from src.evaluate import build_evaluation_payload
from src.train import write_training_summary


def test_write_training_summary_serializes_metrics(tmp_path: Path):
    save_dir = tmp_path / "run"
    save_dir.mkdir()
    metrics = SimpleNamespace(results_dict={"metrics/mAP50(B)": torch.tensor(0.5)})
    path = write_training_summary(save_dir, metrics, {"variant": "E1"})
    assert path.exists()
    assert "E1" in path.read_text(encoding="utf-8")


def test_evaluation_payload_keeps_per_class_maps():
    metrics = SimpleNamespace(
        results_dict={"metrics/mAP50(B)": 0.5, "metrics/mAP50-95(B)": 0.3},
        names={0: "pedestrian", 1: "car"},
        box=SimpleNamespace(maps=[0.2, 0.4]),
        speed={"inference": 5.0},
    )
    payload = build_evaluation_payload(metrics)
    assert payload["per_class_ap50_95"]["car"] == 0.4
    assert payload["results"]["metrics/mAP50(B)"] == 0.5


def test_measure_fps_runs_on_cpu_with_dummy_model():
    model = nn.Conv2d(3, 4, kernel_size=3, padding=1)
    result = measure_fps(model, imgsz=32, device="cpu", warmup=1, iterations=2, allow_cpu=True)
    assert result["fps_mean"] > 0


def test_resolve_device_accepts_gpu_index():
    assert _resolve_device("0") == torch.device("cuda:0")
    assert _resolve_device("cpu") == torch.device("cpu")

def test_measure_fps_converts_half_model_to_float():
    model = nn.Conv2d(3, 4, kernel_size=3, padding=1).half()
    result = measure_fps(model, imgsz=32, device="cpu", warmup=1, iterations=1, allow_cpu=True)
    assert result["fps_mean"] > 0
