import argparse
import json
from pathlib import Path

from ultralytics import YOLO


def build_evaluation_payload(metrics) -> dict:
    names = metrics.names if isinstance(metrics.names, dict) else dict(enumerate(metrics.names))
    per_class = {names[index]: float(value) for index, value in enumerate(metrics.box.maps)}
    return {
        "results": {key: float(value) for key, value in metrics.results_dict.items()},
        "per_class_ap50_95": per_class,
        "speed_ms": {key: float(value) for key, value in metrics.speed.items()},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--project", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    project = Path(args.project).resolve()
    yolo = YOLO(str(args.weights))
    metrics = yolo.val(
        data=str(args.data),
        split="test",
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        project=str(project),
        name=args.name,
        exist_ok=True,
        max_det=500,
        verbose=False,
    )
    save_dir = project / args.name
    save_dir.mkdir(parents=True, exist_ok=True)
    (save_dir / "metrics.json").write_text(
        json.dumps(build_evaluation_payload(metrics), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(save_dir)


if __name__ == "__main__":
    main()