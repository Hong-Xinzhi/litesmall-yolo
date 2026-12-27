from pathlib import Path

from PIL import Image

from src.data.prepare_dataset import group_by_sequence, prepare_dataset, split_sequences
from src.data.validate_dataset import validate_dataset


def _write_raw_split(root: Path, sequence_sizes: dict[str, int]) -> Path:
    images = root / "images"
    annotations = root / "annotations"
    images.mkdir(parents=True)
    annotations.mkdir()
    for seq, count in sequence_sizes.items():
        for frame in range(count):
            stem = f"{seq}_d_{frame:07d}"
            Image.new("RGB", (100, 100), color=(20, 30, 40)).save(images / f"{stem}.jpg")
            (annotations / f"{stem}.txt").write_text("10,10,20,20,1,4,0,0\n", encoding="utf-8")
    return root


def test_sequence_split_has_no_sequence_overlap_and_is_deterministic(tmp_path: Path):
    groups = group_by_sequence([Path(f"{seq}_d_{i:07d}.jpg") for seq, n in [("a", 3), ("b", 2), ("c", 4), ("d", 2)] for i in range(n)])
    first = split_sequences(groups, seed=42, target_total=7, train_ratio=0.8)
    second = split_sequences(groups, seed=42, target_total=7, train_ratio=0.8)
    first_ids = {key: {p.name.rsplit("_d_", 1)[0] for p in values} for key, values in first.items()}
    second_ids = {key: {p.name.rsplit("_d_", 1)[0] for p in values} for key, values in second.items()}
    assert first_ids == second_ids
    assert first_ids["train"].isdisjoint(first_ids["val"])


def test_prepare_dataset_writes_yolo_layout_and_validation_passes(tmp_path: Path):
    raw_train = _write_raw_split(tmp_path / "raw-train", {"s1": 3, "s2": 3, "s3": 2})
    raw_val = _write_raw_split(tmp_path / "raw-val", {"v1": 2})
    output = tmp_path / "yolo"
    prepare_dataset(raw_train, raw_val, output, seed=42, target_total=6, train_ratio=0.833333)
    report = validate_dataset(output)
    assert report["images"] >= 8
    assert (output / "dataset.yaml").exists()
    assert (output / "split_manifest.csv").exists()
    manifest_rows = __import__("csv").DictReader((output / "split_manifest.csv").open(encoding="utf-8"))
    seqs = {}
    for row in manifest_rows:
        seqs.setdefault(row["split"], set()).add(row["sequence_id"])
    assert seqs["train"].isdisjoint(seqs["val"])
    assert seqs["test"] == {"v1"}
