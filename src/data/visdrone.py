from dataclasses import dataclass
from pathlib import Path

CLASS_NAMES = (
    "pedestrian",
    "people",
    "bicycle",
    "car",
    "van",
    "truck",
    "tricycle",
    "awning-tricycle",
    "bus",
    "motor",
)
IGNORE_OVERLAP_RATIO = 0.5


@dataclass(frozen=True)
class YoloBox:
    class_id: int
    cx: float
    cy: float
    w: float
    h: float


@dataclass
class ConversionStats:
    total: int = 0
    kept: int = 0
    skipped_ignored_category: int = 0
    skipped_ignored_region: int = 0
    skipped_invalid: int = 0


def sequence_id(image_path: Path) -> str:
    stem = Path(image_path).stem
    if "_d_" not in stem:
        raise ValueError(f"Cannot parse sequence id from {image_path}")
    return stem.rsplit("_d_", 1)[0]


def _clip_box(left: float, top: float, width: float, height: float, image_w: int, image_h: int):
    x1 = max(0.0, min(left, float(image_w)))
    y1 = max(0.0, min(top, float(image_h)))
    x2 = max(0.0, min(left + width, float(image_w)))
    y2 = max(0.0, min(top + height, float(image_h)))
    return x1, y1, x2, y2


def _overlap_ratio(box, region) -> float:
    x1, y1 = max(box[0], region[0]), max(box[1], region[1])
    x2, y2 = min(box[2], region[2]), min(box[3], region[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area = max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])
    return inter / area if area > 0 else 0.0


def parse_annotation(text: str, width: int, height: int) -> tuple[list[YoloBox], ConversionStats]:
    if width <= 0 or height <= 0:
        raise ValueError("Image width and height must be positive")
    stats = ConversionStats()
    pending = []
    ignored_regions = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        stats.total += 1
        fields = [part.strip() for part in line.split(",")]
        if len(fields) < 6:
            stats.skipped_invalid += 1
            continue
        try:
            left, top, box_w, box_h = map(float, fields[:4])
            category = int(float(fields[5]))
        except ValueError:
            stats.skipped_invalid += 1
            continue
        clipped = _clip_box(left, top, box_w, box_h, width, height)
        if clipped[2] <= clipped[0] or clipped[3] <= clipped[1]:
            stats.skipped_invalid += 1
            continue
        if category == 0:
            ignored_regions.append(clipped)
            stats.skipped_ignored_category += 1
            continue
        if category == 11:
            stats.skipped_ignored_category += 1
            continue
        if category not in range(1, 11):
            stats.skipped_invalid += 1
            continue
        pending.append((category - 1, clipped))

    output = []
    for class_id, clipped in pending:
        if any(_overlap_ratio(clipped, region) >= IGNORE_OVERLAP_RATIO for region in ignored_regions):
            stats.skipped_ignored_region += 1
            continue
        x1, y1, x2, y2 = clipped
        box_w, box_h = x2 - x1, y2 - y1
        output.append(
            YoloBox(
                class_id=class_id,
                cx=(x1 + x2) / (2.0 * width),
                cy=(y1 + y2) / (2.0 * height),
                w=box_w / width,
                h=box_h / height,
            )
        )
        stats.kept += 1
    return output, stats


def format_yolo_box(box: YoloBox) -> str:
    return f"{box.class_id} {box.cx:.6f} {box.cy:.6f} {box.w:.6f} {box.h:.6f}"