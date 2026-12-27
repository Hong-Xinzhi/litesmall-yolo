import argparse
import csv
from collections import defaultdict
from pathlib import Path


def validate_dataset(root: Path) -> dict:
    manifest = root / "split_manifest.csv"
    if not manifest.exists():
        raise FileNotFoundError(manifest)
    sequences = defaultdict(set)
    counts = {"images": 0, "labels": 0, "boxes": 0}
    with manifest.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        split = row["split"]
        sequences[split].add(row["sequence_id"])
        image = root / "images" / split / row["image"]
        label = root / "labels" / split / f"{image.stem}.txt"
        if not image.exists() or not label.exists():
            raise FileNotFoundError(f"Missing image or label for {row['image']}")
        counts["images"] += 1
        lines = [line for line in label.read_text(encoding="utf-8").splitlines() if line.strip()]
        counts["labels"] += 1
        counts["boxes"] += len(lines)
        for line in lines:
            parts = line.split()
            if len(parts) != 5 or not 0 <= int(parts[0]) < 10:
                raise ValueError(f"Invalid label line in {label}")
            cx, cy, width, height = map(float, parts[1:])
            if width <= 0 or height <= 0 or not (-1e-6 <= cx - width / 2 and cx + width / 2 <= 1 + 1e-6):
                raise ValueError(f"Invalid box in {label}")
            if not (-1e-6 <= cy - height / 2 and cy + height / 2 <= 1 + 1e-6):
                raise ValueError(f"Invalid box in {label}")
    for left, right in [("train", "val"), ("train", "test"), ("val", "test")]:
        shared = sequences[left] & sequences[right]
        if shared:
            raise ValueError(f"Sequence leakage between {left} and {right}: {sorted(shared)}")
    counts["test_sequences"] = sorted(sequences["test"])
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    args = parser.parse_args()
    print(validate_dataset(args.dataset))


if __name__ == "__main__":
    main()
