from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from src.predict import run_inference


class FakeBoxes:
    def __init__(self, classes):
        self.cls = classes


class FakeResult:
    def __init__(self, classes, shape=(16, 16, 3)):
        self.boxes = FakeBoxes(classes)
        self.shape = shape

    def plot(self):
        return np.zeros(self.shape, dtype=np.uint8)


class FakePredictor:
    def __init__(self, outputs):
        self.outputs = outputs

    def stream(self, path: Path):
        yield from self.outputs


def test_inference_writes_zero_counts_and_summary(tmp_path: Path):
    image = tmp_path / "sample.jpg"
    ok, encoded = cv2.imencode(".jpg", np.zeros((16, 16, 3), dtype=np.uint8))
    assert ok
    image.write_bytes(encoded.tobytes())
    output = tmp_path / "out"
    result = run_inference(image, output, FakePredictor([FakeResult([])]), ["pedestrian", "car"])
    assert (output / "images" / "sample.jpg").exists()
    assert (output / "counts.csv").exists()
    assert result["total_detections"] == 0
    rows = (output / "counts.csv").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 3


def test_inference_rejects_missing_source(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        run_inference(tmp_path / "missing.jpg", tmp_path / "out", FakePredictor([]), ["car"])


def test_video_inference_writes_video_and_frame_counts(tmp_path: Path):
    source = tmp_path / "clip.avi"
    writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*"MJPG"), 5.0, (64, 64))
    assert writer.isOpened()
    for _ in range(2):
        writer.write(np.zeros((64, 64, 3), dtype=np.uint8))
    writer.release()
    output = tmp_path / "video-out"
    fake = FakePredictor([FakeResult([0], shape=(64, 64, 3)), FakeResult([0, 1], shape=(64, 64, 3))])
    result = run_inference(source, output, fake, ["pedestrian", "car"])
    assert result["frames_processed"] == 2
    assert result["total_detections"] == 3
    assert (output / "videos" / "clip.mp4").exists()