import argparse
import csv
import random
import shutil
from collections import defaultdict
from pathlib import Path

import yaml
from PIL import Image

from src.data.visdrone import CLASS_NAMES, format_yolo_box, parse_annotation, sequence_id


def group_by_sequence(paths: list[Path]) -> dict[str, list[Path]]:
    groups: dict[str, list[Path]] = defaultdict(list)
    for path in paths:
        groups[sequence_id(path)].append(path)
    return {key: sorted(value) for key, value in sorted(groups.items())}


def split_sequences(groups: dict[str, list[Path]], seed: int, target_total: int, train_ratio: float):
    sequences = list(groups)
    random.Random(seed).shuffle(sequences)
    selected, selected_count = [], 0
    for seq in sequences:
        selected.append(seq)
        selected_count += len(groups[seq])
        if selected_count >= target_total:
            break
    random.Random(seed + 1).shuffle(selected)
    train_target = round(selected_count * train_ratio)
    train, val = [], []
    for seq in selected:
        target = train if len(train) < train_target else val
        target.extend(groups[seq])
    if not val and len(selected) > 1:
        last = selected[-1]
        train = [p for p in train if sequence_id(p) != last]
        val = list(groups[last])
    return {"train": sorted(train), "val": sorted(val)}


def _discover(raw_root: Path):
    images = sorted((raw_root / "images").glob("*.jpg"))
    annotations = raw_root / "annotations"
    if not images or not annotations.is_dir():
        raise FileNotFoundError(f"{raw_root} must contain images/*.jpg and annotations/*.txt")
    return images


def _copy_and_convert(images, split: str, output: Path):
    image_dir = output / "images" / split
    label_dir = output / "labels" / split
    image_dir.mkdir(parents=True, exist_ok=True)
    label_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for image in images:
        raw_root = image.parent.parent
        annotation = raw_root / "annotations" / f"{image.stem}.txt"
        if not annotation.exists():
            raise FileNotFoundError(f"Missing annotation: {annotation}")
        with Image.open(image) as pil:
            width, height = pil.size
        boxes, stats = parse_annotation(annotation.read_text(encoding="utf-8"), width, height)
        shutil.copy2(image, image_dir / image.name)
        (label_dir / f"{image.stem}.txt").write_text(
            "\n".join(format_yolo_box(box) for box in boxes) + ("\n" if boxes else ""),
            encoding="utf-8",
        )
        rows.append(
            {
                "split": split,
                "sequence_id": sequence_id(image),
                "image": image.name,
                "objects": stats.kept,
                "skipped_ignored_category": stats.skipped_ignored_category,
                "skipped_ignored_region": stats.skipped_ignored_region,
                "skipped_invalid": stats.skipped_invalid,
            }
        )
    return rows


def prepare_dataset(raw_train: Path, raw_val: Path, output: Path, seed=42, target_total=4000, train_ratio=0.875):
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output}")
    output.mkdir(parents=True, exist_ok=True)
    train_groups = group_by_sequence(_discover(raw_train))
    selected = split_sequences(train_groups, seed, target_total, train_ratio)
    test_images = _discover(raw_val)
    rows = []
    rows.extend(_copy_and_convert(selected["train"], "train", output))
    rows.extend(_copy_and_convert(selected["val"], "val", output))
    rows.extend(_copy_and_convert(test_images, "test", output))

    split_sequences_by_name = {
        split: {sequence_id(path) for path in paths}
        for split, paths in {**selected, "test": test_images}.items()
    }
    overlaps = (
        split_sequences_by_name["train"] & split_sequences_by_name["val"]
        | split_sequences_by_name["train"] & split_sequences_by_name["test"]
        | split_sequences_by_name["val"] & split_sequences_by_name["test"]
    )
    if overlaps:
        raise ValueError(f"Sequence leakage detected: {sorted(overlaps)}")

    with (output / "split_manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    data_yaml = {
        "path": output.resolve().as_posix(),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "nc": len(CLASS_NAMES),
        "names": {index: name for index, name in enumerate(CLASS_NAMES)},
    }
    (output / "dataset.yaml").write_text(yaml.safe_dump(data_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-train", type=Path, required=True)
    parser.add_argument("--raw-val", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--target-total", type=int, default=4000)
    parser.add_argument("--train-ratio", type=float, default=0.875)
    args = parser.parse_args()
    result = prepare_dataset(args.raw_train, args.raw_val, args.output, args.seed, args.target_total, args.train_ratio)
    print(result)


if __name__ == "__main__":
    main()
