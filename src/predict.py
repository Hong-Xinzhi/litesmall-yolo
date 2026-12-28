import argparse
import csv
import json
import time
from pathlib import Path

import cv2

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
VIDEO_SUFFIXES = {".mp4", ".avi", ".mov", ".mkv"}


class YOLOPredictor:
    def __init__(self, weights: Path, conf: float, iou: float):
        from ultralytics import YOLO

        self.model = YOLO(str(weights))
        self.conf = conf
        self.iou = iou

    def stream(self, path: Path):
        return self.model.predict(
            source=str(path),
            conf=self.conf,
            iou=self.iou,
            max_det=500,
            save=False,
            stream=True,
            verbose=False,
        )


def _classes(result) -> list[int]:
    if result.boxes is None:
        return []
    values = result.boxes.cls
    return [int(value) for value in values.cpu().tolist()] if hasattr(values, "cpu") else [int(value) for value in values]


def _count_rows(source: str, frame: int, classes: list[int], class_names: list[str]) -> tuple[list[dict], int]:
    counts = {name: 0 for name in class_names}
    for class_id in classes:
        if 0 <= class_id < len(class_names):
            counts[class_names[class_id]] += 1
    rows = [{"source": source, "frame": frame, "class_name": name, "count": counts[name]} for name in class_names]
    return rows, sum(counts.values())


def _write_image(path: Path, image) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(path.suffix.lower(), image)
    if not ok:
        raise RuntimeError(f"Cannot encode output image: {path}")
    path.write_bytes(encoded.tobytes())


def _write_video(predictor, source: Path, target: Path, class_names: list[str]):
    capture = cv2.VideoCapture(str(source))
    fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    capture.release()
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid video metadata: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(target), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Cannot open output video: {target}")
    rows, detections, frames = [], 0, 0
    try:
        for index, result in enumerate(predictor.stream(source), start=1):
            classes = _classes(result)
            frame_rows, count = _count_rows(source.name, index, classes, class_names)
            rows.extend(frame_rows)
            detections += count
            frames += 1
            image = result.plot()
            if image.shape[1] != width or image.shape[0] != height:
                image = cv2.resize(image, (width, height))
            writer.write(image)
    finally:
        writer.release()
    if frames == 0:
        raise RuntimeError(f"No decodable frames or predictions for {source}")
    return rows, detections, frames


def run_inference(source: Path, output_dir: Path, predictor, class_names: list[str], conf: float = 0.25) -> dict:
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(source)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows, detections, frames, files_processed = [], 0, 0, 0
    source_type = None
    start = time.perf_counter()
    if source.is_dir():
        images = sorted(path for path in source.iterdir() if path.suffix.lower() in IMAGE_SUFFIXES)
        if not images:
            raise ValueError(f"No supported images in {source}")
        source_type = "directory"
        image_target = output_dir / "images"
        for image_path in images:
            results = list(predictor.stream(image_path))
            if len(results) != 1:
                raise RuntimeError(f"Expected one prediction result for {image_path}")
            classes = _classes(results[0])
            frame_rows, count = _count_rows(image_path.name, 0, classes, class_names)
            rows.extend(frame_rows)
            detections += count
            frames += 1
            files_processed += 1
            _write_image(image_target / image_path.name, results[0].plot())
    elif source.suffix.lower() in IMAGE_SUFFIXES:
        source_type = "image"
        results = list(predictor.stream(source))
        if len(results) != 1:
            raise RuntimeError(f"Expected one prediction result for {source}")
        classes = _classes(results[0])
        frame_rows, count = _count_rows(source.name, 0, classes, class_names)
        rows.extend(frame_rows)
        detections += count
        frames = 1
        files_processed = 1
        _write_image(output_dir / "images" / source.name, results[0].plot())
    elif source.suffix.lower() in VIDEO_SUFFIXES:
        source_type = "video"
        target = output_dir / "videos" / f"{source.stem}.mp4"
        rows, detections, frames = _write_video(predictor, source, target, class_names)
        files_processed = 1
    else:
        raise ValueError(f"Unsupported source type: {source}")

    with (output_dir / "counts.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["source", "frame", "class_name", "count"])
        writer.writeheader()
        writer.writerows(rows)
    elapsed = time.perf_counter() - start
    summary = {
        "source": str(source),
        "source_type": source_type,
        "files_processed": files_processed,
        "frames_processed": frames,
        "total_detections": detections,
        "elapsed_seconds": elapsed,
        "fps": frames / elapsed if elapsed > 0 else 0.0,
        "conf": conf,
        "class_names": class_names,
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, default=Path("weights/best.pt"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--iou", type=float, default=0.7)
    args = parser.parse_args()
    predictor = YOLOPredictor(args.weights, args.conf, args.iou)
    names = list(predictor.model.names.values())
    summary = run_inference(args.source, args.output, predictor, names, args.conf)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()