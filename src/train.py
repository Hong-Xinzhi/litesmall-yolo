import argparse
import json
from pathlib import Path

import yaml
from ultralytics import YOLO
from ultralytics.models.yolo.detect import DetectionTrainer

from src.models.build import build_model, load_matching_weights


class LiteDetectionTrainer(DetectionTrainer):
    def __init__(self, custom_model, overrides=None):
        self._custom_model = custom_model
        super().__init__(overrides=overrides)
        self.model = self._custom_model


def write_training_summary(save_dir: Path, metrics, metadata: dict) -> Path:
    payload = {
        **metadata,
        "metrics": {
            key: float(value.detach().cpu() if hasattr(value, "detach") else value)
            for key, value in metrics.results_dict.items()
        },
    }
    path = Path(save_dir) / "training_summary.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def train_variant(variant: str, weights: Path, cfg: dict, p2_channels: int = 32) -> Path:
    if not weights.exists():
        raise FileNotFoundError(f"Pretrained weights not found: {weights}")
    overrides = {**cfg, "model": str(weights), "mode": "train", "exist_ok": True}
    if variant == "E0":
        yolo = YOLO(str(weights))
        metrics = yolo.train(**overrides)
        trainer = yolo.trainer
        load_info = {"matched": -1, "skipped": 0}
    else:
        model = build_model(variant, p2_channels=p2_channels)
        matched, skipped = load_matching_weights(model, weights)
        trainer = LiteDetectionTrainer(model, overrides=overrides)
        trainer.train()
        metrics = trainer.validator.metrics
        load_info = {"matched": matched, "skipped": skipped}
    save_dir = Path(trainer.save_dir)
    write_training_summary(
        save_dir,
        metrics,
        {"variant": variant, "p2_channels": p2_channels if variant in {"E2", "E3"} else None, **load_info},
    )
    return save_dir


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp", choices=["E0", "E1", "E2", "E3"], required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--weights", type=Path, default=Path("weights/yolov8n.pt"))
    parser.add_argument("--p2-channels", type=int, choices=[16, 32], default=32)
    parser.add_argument("--config", type=Path, default=Path("configs/train.yaml"))
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--batch", type=int)
    parser.add_argument("--imgsz", type=int)
    parser.add_argument("--workers", type=int)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--name")
    args = parser.parse_args()
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    for key in ("epochs", "batch", "imgsz", "workers", "project"):
        value = getattr(args, key)
        if value is not None:
            cfg[key] = value
    project = Path(cfg.pop("project")).resolve()
    name = args.name or args.exp
    cfg.update({"data": str(args.data), "name": name, "project": str(project)})
    save_dir = train_variant(args.exp, args.weights, cfg, p2_channels=args.p2_channels)
    print(save_dir)


if __name__ == "__main__":
    main()