# LiteSmall-YOLO Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在两周内完成 YOLOv8n 的 LiteC2f + 轻量 P2 小目标轻量化改进、VisDrone 四组实验、图片/视频检测计数应用，以及可公开复现的课程仓库和报告材料。

**Architecture:** 复用 Ultralytics 的训练与评估主干，在独立模块中用深度可分离卷积替换 C2f Bottleneck 的两个 3×3 卷积，并以独立 P2 YAML 增加四尺度检测；数据、模型、训练、评测、推理和结果汇总分别由单一职责脚本完成。

**Tech Stack:** Windows 11、Python 3.12、PyTorch CUDA、Ultralytics YOLOv8、NumPy、Pandas、Matplotlib、PyYAML、Pillow、OpenCV、pytest。

**Spec:** `docs/superpowers/specs/2026-12-15-litesmall-yolo-design.md`

## Global Constraints

- 本机硬件：RTX 5060 Laptop GPU，约 8 GB 显存；D 盘可用空间约 65 GB；驱动报告 CUDA UMD 13.4。
- 当前系统未检测到 Python，且 `winget` 不可用；环境安装必须使用官方 Python 安装包并验证 CUDA 张量运算，不能只检查 `torch.cuda.is_available()`。
- 项目环境固定为 Python 3.12；本机虚拟环境放在 `D:\AI\venvs\litesmall-yolo`，数据放在 `D:\AI\datasets\visdrone`；仓库里的 README 必须允许其他用户使用任意路径。
- 所有 Python 命令优先使用当前虚拟环境的绝对可执行文件；运行前激活环境时使用 `D:\AI\venvs\litesmall-yolo\Scripts\Activate.ps1`。
- 四组实验：`E0=YOLOv8n`、`E1=E0+LiteC2f`、`E2=E0+轻量P2`、`E3=E1+轻量P2`。
- C2f Bottleneck 的两个 3×3 卷积都必须替换为“3×3 深度卷积 + 1×1 逐点卷积”；E1 替换基线的 8 个 C2f，E2 只替换 P2 分支新增的层 18、21，E3 替换 10 个 C2f。
- P2 分支在 YOLOv8n 规模下默认输出 32 通道；静态预检失败时改为 16 通道；仍不满足“参数量和 GFLOPs 都低于 E0”时，E3 只作探索实验，最终轻量化模型改用 E1。
- 训练默认值：`imgsz=640`、`epochs=50`、`patience=15`、`seed=42`、`batch=8`（OOM 时全部降为 4）、`workers=2`（Windows 冲突时全部改为 0）、`optimizer=auto`、`amp=True`、`deterministic=True`。
- 数据划分：VisDrone 文件名按 `rsplit("_d_", 1)[0]` 取序列 ID；同一序列不能跨集合；官方 train 按序列抽取约 4000 张，按约 7:1 分到 train/val；官方 val 548 张只作 test。
- 不提交 VisDrone 图片、数据集压缩包、个人路径、账号、API 密钥或课程私有文件。
- 代码修改采用测试先行；每个任务完成后运行对应测试并单独提交。
- 每个步骤后的“实现人”表示实际执行该步骤并留下 Git/文档记录的人；步骤数量不直接等同于贡献百分比，最终按设计文档的 A 60%、B 40% 和工作证据统计，B 的文献调研与报告校对在后续文档任务中记录。
- A、B 使用不同电脑。A 只在本机执行 A 负责的步骤；B 克隆 GitHub 仓库后在本机执行 B 负责的步骤，使用 B 自己的 Git 身份在独立分支提交并推送，再发起 PR 由 A 审查合并。
- 所有大模型工具和交互继续写入 `docs/ai-usage-log.md`；真实截图只能使用实际界面截图，不生成伪造截图。
- 课程要求：README 必须含五个指定章节；报告正文必须含公开仓库 URL；压缩包为 `组长姓名--报告名.zip` 并同时包含 Word、PDF；报告使用 `docs/report/人工智能课程报告模板.docx`。

---

### Task 1: 环境、仓库骨架和可运行测试基线

**Files:**
- Create: `.gitignore`
- Create: `pyproject.toml`
- Create: `src/__init__.py`
- Create: `tests/test_environment.py`
- Create: `requirements.txt`

**Interfaces:**
- Consumes: 无
- Produces: `src` 可导入包；pytest 可从仓库根目录发现测试；虚拟环境可运行 CUDA 版 PyTorch 与 Ultralytics。

- [ ] **Step 1: 安装 Python 3.12 和虚拟环境**
  - **实现人：A**

下载官方 Python 3.12.10 Windows 安装包，校验数字签名后静默安装；该步骤需要联网并修改本机软件，执行前请求用户批准：

```powershell
$Installer = Join-Path $env:TEMP 'python-3.12.10-amd64.exe'
Invoke-WebRequest 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $Installer
Get-AuthenticodeSignature $Installer | Select-Object Status, SignerCertificate
& $Installer /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_launcher=1
```

重新启动终端后创建虚拟环境：

```powershell
New-Item -ItemType Directory -Force 'D:\AI\venvs' | Out-Null
py -3.12 -m venv 'D:\AI\venvs\litesmall-yolo'
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pip install --upgrade pip setuptools wheel
```

- [ ] **Step 2: 安装支持 RTX 5060 的 CUDA 版 PyTorch 和项目依赖**
  - **实现人：A**

优先使用 PyTorch 官方 CUDA 12.8 轮子；如果官方当前索引已迁移，按 PyTorch 官网 Windows CUDA 安装页给出的最新命令执行，并记录实际 CUDA 标签：

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
& $Py -m pip install ultralytics pytest PyYAML pandas matplotlib Pillow ultralytics-thop
& $Py -c "import torch; assert torch.cuda.is_available(); x=torch.ones(2,2,device='cuda'); print(torch.__version__, torch.version.cuda, (x @ x).sum().item(), torch.cuda.get_device_name(0))"
```

Expected: 输出 PyTorch 版本、CUDA 版本、张量结果 `8.0` 和 `NVIDIA GeForce RTX 5060 Laptop GPU`。

- [ ] **Step 3: 写失败测试**
  - **实现人：A**

创建 `tests/test_environment.py`：

```python
def test_project_package_imports():
    import src

    assert src.__file__ is not None
```

- [ ] **Step 4: 运行测试确认失败**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_environment.py -q
```

Expected: FAIL，提示无法导入 `src`。

- [ ] **Step 5: 创建最小项目骨架**
  - **实现人：A**

创建 `src/__init__.py`，内容为：

```python
"""LiteSmall-YOLO project package."""
```

创建 `pyproject.toml`：

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
addopts = "-q"
```

创建 `.gitignore`：

```gitignore
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.coverage
runs/
weights/*.pt
!weights/litesmall_best.pt
data/visdrone_raw/
data/visdrone_yolo/
*.zip
```

- [ ] **Step 6: 运行测试确认通过**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest -q
```

Expected: `1 passed`。

- [ ] **Step 7: 固定依赖版本**
  - **实现人：A**

运行以下命令打印精确版本：

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -c "import importlib.metadata as m; names=['torch','torchvision','ultralytics','pytest','PyYAML','pandas','matplotlib','ultralytics-thop','Pillow','numpy']; print('\n'.join(f'{n}=={m.version(n)}' for n in names))"
```

将输出结果原样写入 `requirements.txt`，不要保留范围版本。

- [ ] **Step 8: Commit**
  - **实现人：A**

```powershell
git add .gitignore pyproject.toml requirements.txt src/__init__.py tests/test_environment.py
git commit -m "chore: bootstrap Python environment and tests"
```

---

### Task 2: VisDrone 标注解析与坐标转换

**Files:**
- Create: `src/data/__init__.py`
- Create: `src/data/visdrone.py`
- Test: `tests/test_visdrone.py`

**Interfaces:**
- Consumes: 无
- Produces:
  - `CLASS_NAMES: tuple[str, ...]`
  - `sequence_id(image_path: Path) -> str`
  - `parse_annotation(text: str, width: int, height: int) -> tuple[list[YoloBox], ConversionStats]`
  - `format_yolo_box(box: YoloBox) -> str`

- [ ] **Step 1: 写失败测试**
  - **实现人：A**

创建 `tests/test_visdrone.py`：

```python
from pathlib import Path

import pytest

from src.data.visdrone import ConversionStats, parse_annotation, sequence_id


def test_sequence_id_uses_detection_suffix():
    assert sequence_id(Path("0000001_02999_d_0000005.jpg")) == "0000001_02999"
    with pytest.raises(ValueError):
        sequence_id(Path("bad_name.jpg"))


def test_parse_annotation_filters_ignored_and_clips_bbox():
    text = "\n".join(
        [
            "0,0,20,20,1,0,0,0",
            "2,2,10,10,1,1,0,0",
            "90,90,20,20,1,4,0,0",
            "10,10,0,0,1,2,0,0",
            "10,10,5,5,1,11,0,0",
            "30,30,10,10,1,2,0,0",
        ]
    )
    boxes, stats = parse_annotation(text, 100, 100)
    assert isinstance(stats, ConversionStats)
    assert stats.kept == 2
    assert stats.skipped_ignored_category == 2
    assert stats.skipped_ignored_region == 1
    assert stats.skipped_invalid == 1
    assert boxes[0].class_id == 3
    assert boxes[0].cx == pytest.approx(0.95)
    assert boxes[0].cy == pytest.approx(0.95)
    assert boxes[0].w == pytest.approx(0.10)
    assert boxes[0].h == pytest.approx(0.10)
    assert boxes[1].class_id == 1
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_visdrone.py -q
```

Expected: FAIL，提示无法导入 `src.data.visdrone`。

- [ ] **Step 3: 实现解析模块**
  - **实现人：A**

创建 `src/data/__init__.py`：

```python
"""Data preparation and validation utilities."""
```

创建 `src/data/visdrone.py`：

```python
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
```

- [ ] **Step 4: 运行测试确认通过**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_visdrone.py -q
```

Expected: `2 passed`。

- [ ] **Step 5: Commit**
  - **实现人：A**

```powershell
git add src/data/__init__.py src/data/visdrone.py tests/test_visdrone.py
git commit -m "feat: parse and convert VisDrone annotations"
```

---

### Task 3: 按序列划分、准备 YOLO 数据集并校验

**Files:**
- Create: `src/data/prepare_dataset.py`
- Create: `src/data/validate_dataset.py`
- Test: `tests/test_dataset_preparation.py`

**Interfaces:**
- Consumes: `sequence_id`, `parse_annotation`, `format_yolo_box`, `CLASS_NAMES`
- Produces:
  - `group_by_sequence(paths: list[Path]) -> dict[str, list[Path]]`
  - `split_sequences(groups, seed: int, target_total: int, train_ratio: float) -> dict[str, list[Path]]`
  - `prepare_dataset(raw_train: Path, raw_val: Path, output: Path, seed: int = 42, target_total: int = 4000, train_ratio: float = 0.875) -> Path`
  - `validate_dataset(root: Path) -> dict[str, int]`

- [ ] **Step 1: 写失败测试**
  - **实现人：B**

创建 `tests/test_dataset_preparation.py`：

```python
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
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：B**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_dataset_preparation.py -q
```

Expected: FAIL，提示模块不存在。

- [ ] **Step 3: 实现数据准备**
  - **实现人：B**

创建 `src/data/prepare_dataset.py`，核心实现如下：

```python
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
```

创建 `src/data/validate_dataset.py`：

```python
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
```

- [ ] **Step 4: 运行测试确认通过**
  - **实现人：B**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_dataset_preparation.py -q
```

Expected: `2 passed`。

- [ ] **Step 5: Commit**
  - **实现人：B**

```powershell
git add src/data/prepare_dataset.py src/data/validate_dataset.py tests/test_dataset_preparation.py
git commit -m "feat: prepare sequence-grouped VisDrone dataset"
```

---

### Task 4: LiteBottleneck 轻量化模块与 C2f 原位替换

**Files:**
- Create: `src/models/__init__.py`
- Create: `src/models/lite.py`
- Test: `tests/test_lite_modules.py`

**Interfaces:**
- Consumes: Ultralytics `Conv`、`C2f`
- Produces:
  - `DSConv(c1, c2, k=3, s=1, g=1, act=True)`
  - `LiteBottleneck(c1, c2, shortcut=True, g=1, k=(3, 3), e=0.5)`
  - `convert_c2f_to_lite(model, layer_indices: list[int] | None = None) -> list[int]`

- [ ] **Step 1: 写失败测试**
  - **实现人：A**

创建 `tests/test_lite_modules.py`：

```python
import torch
from torch import nn
from ultralytics.nn.modules import C2f

from src.models.lite import LiteBottleneck, convert_c2f_to_lite


class ToyModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.ModuleList([C2f(16, 32, n=2, shortcut=False), C2f(32, 32, n=2, shortcut=True)])


def _param_count(module):
    return sum(p.numel() for p in module.parameters())


def test_convert_c2f_reduces_parameters_and_preserves_shape():
    model = ToyModel().eval()
    x = torch.randn(1, 16, 16, 16)
    expected = model.model[0](x)
    before = _param_count(model.model[0])
    converted = convert_c2f_to_lite(model, [0])
    assert converted == [0]
    assert all(isinstance(block, LiteBottleneck) for block in model.model[0].m)
    assert model.model[0](x).shape == expected.shape
    assert _param_count(model.model[0]) < before
    assert all(not isinstance(block, LiteBottleneck) for block in model.model[1].m)
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_lite_modules.py -q
```

Expected: FAIL，提示模块不存在。

- [ ] **Step 3: 实现轻量模块**
  - **实现人：A**

创建 `src/models/__init__.py`：

```python
"""Custom lightweight YOLO modules."""
```

创建 `src/models/lite.py`：

```python
import torch
from torch import nn
from ultralytics.nn.modules import C2f, Conv


class DSConv(nn.Module):
    """Depthwise 3x3 convolution followed by pointwise projection."""

    def __init__(self, c1: int, c2: int, k: int = 3, s: int = 1, g: int = 1, act: bool = True):
        super().__init__()
        self.dw = Conv(c1, c1, k, s, g=c1, act=act)
        self.pw = Conv(c1, c2, 1, 1, g=g, act=act)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.pw(self.dw(x))


class LiteBottleneck(nn.Module):
    """Drop-in replacement for both 3x3 convolutions in YOLOv8 Bottleneck."""

    def __init__(self, c1: int, c2: int, shortcut: bool = True, g: int = 1, k=(3, 3), e: float = 0.5):
        super().__init__()
        hidden = int(c2 * e)
        self.cv1 = DSConv(c1, hidden, k[0], 1, g=1)
        self.cv2 = DSConv(hidden, c2, k[1], 1, g=g)
        self.add = shortcut and c1 == c2

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.cv2(self.cv1(x))
        return x + y if self.add else y


def _replace_bottleneck(block: nn.Module) -> LiteBottleneck:
    if not hasattr(block, "cv1") or not hasattr(block, "cv2") or not hasattr(block, "add"):
        raise TypeError(f"Unsupported Bottleneck type: {type(block).__name__}")
    return LiteBottleneck(
        c1=block.cv1.conv.in_channels,
        c2=block.cv2.conv.out_channels,
        shortcut=block.add,
        g=block.cv2.conv.groups,
        k=(3, 3),
        e=1.0,
    )


def convert_c2f_to_lite(model: nn.Module, layer_indices: list[int] | None = None) -> list[int]:
    layers = model.model
    targets = range(len(layers)) if layer_indices is None else layer_indices
    converted = []
    for index in targets:
        layer = layers[index]
        if not isinstance(layer, C2f):
            raise TypeError(f"Layer {index} is {type(layer).__name__}, expected C2f")
        layer.m = nn.ModuleList(_replace_bottleneck(block) for block in layer.m)
        converted.append(index)
    return converted
```

- [ ] **Step 4: 运行测试确认通过**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_lite_modules.py -q
```

Expected: `1 passed`。

- [ ] **Step 5: Commit**
  - **实现人：A**

```powershell
git add src/models/__init__.py src/models/lite.py tests/test_lite_modules.py
git commit -m "feat: add LiteBottleneck and C2f conversion"
```

---

### Task 5: E0–E3 模型配置、权重迁移与轻量化预检

**Files:**
- Create: `configs/models/yolov8n_baseline.yaml`
- Create: `configs/models/yolov8n_p2.yaml`
- Create: `src/models/build.py`
- Create: `src/models/preflight.py`
- Test: `tests/test_model_builder.py`

**Interfaces:**
- Consumes: `convert_c2f_to_lite`
- Produces:
  - `build_model(variant: str, p2_channels: int = 32, nc: int = 10)`
  - `load_matching_weights(model, weights_path: Path) -> tuple[int, int]`
  - `model_stats(model, imgsz: int = 640) -> dict[str, float]`
  - `select_final_variant(rows: dict[str, dict[str, float]]) -> str`

- [ ] **Step 1: 写失败测试**
  - **实现人：A**

创建 `tests/test_model_builder.py`：

```python
import pytest
import torch
from ultralytics.nn.modules import C2f

from src.models.build import build_model, select_final_variant
from src.models.lite import LiteBottleneck


def _lite_layer_ids(model):
    return [
        index
        for index, layer in enumerate(model.model)
        if isinstance(layer, C2f) and any(isinstance(block, LiteBottleneck) for block in layer.m)
    ]


def test_model_variants_convert_expected_c2f_layers():
    assert _lite_layer_ids(build_model("E0")) == []
    assert _lite_layer_ids(build_model("E1")) == [2, 4, 6, 8, 12, 15, 18, 21]
    assert _lite_layer_ids(build_model("E2")) == [18, 21]
    assert _lite_layer_ids(build_model("E3")) == [2, 4, 6, 8, 12, 15, 18, 21, 24, 27]
    assert _lite_layer_ids(build_model("E3", p2_channels=16)) == [2, 4, 6, 8, 12, 15, 18, 21, 24, 27]
    assert build_model("E3", p2_channels=16).model[18].cv2.conv.out_channels == 16


def test_e1_has_fewer_parameters_and_forward_succeeds():
    e0 = build_model("E0").eval()
    e1 = build_model("E1").eval()
    p0 = sum(p.numel() for p in e0.parameters())
    p1 = sum(p.numel() for p in e1.parameters())
    assert p1 < p0
    with torch.no_grad():
        output = e1(torch.zeros(1, 3, 320, 320))
    assert output is not None


def test_final_variant_prefers_lightweight_candidate():
    rows = {
        "E0": {"params": 3_000_000, "gflops": 8.7},
        "E1": {"params": 2_000_000, "gflops": 5.5},
        "E3_32": {"params": 2_200_000, "gflops": 9.0},
        "E3_16": {"params": 2_100_000, "gflops": 7.5},
    }
    assert select_final_variant(rows) == "E3_16"
    assert select_final_variant({**rows, "E3_16": {"params": 2_100_000, "gflops": 8.8}}) == "E1"
    with pytest.raises(ValueError):
        select_final_variant({**rows, "E3_16": {"params": 2_100_000, "gflops": 0.0}})
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_model_builder.py -q
```

Expected: FAIL，提示模块或配置不存在。

- [ ] **Step 3: 创建基线 YAML**
  - **实现人：A**

创建 `configs/models/yolov8n_baseline.yaml`：

```yaml
nc: 10
scales:
  n: [0.33, 0.25, 1024]

backbone:
  - [-1, 1, Conv, [64, 3, 2]]
  - [-1, 1, Conv, [128, 3, 2]]
  - [-1, 3, C2f, [128, True]]
  - [-1, 1, Conv, [256, 3, 2]]
  - [-1, 6, C2f, [256, True]]
  - [-1, 1, Conv, [512, 3, 2]]
  - [-1, 6, C2f, [512, True]]
  - [-1, 1, Conv, [1024, 3, 2]]
  - [-1, 3, C2f, [1024, True]]
  - [-1, 1, SPPF, [1024, 5]]

head:
  - [-1, 1, nn.Upsample, [None, 2, "nearest"]]
  - [[-1, 6], 1, Concat, [1]]
  - [-1, 3, C2f, [512]]
  - [-1, 1, nn.Upsample, [None, 2, "nearest"]]
  - [[-1, 4], 1, Concat, [1]]
  - [-1, 3, C2f, [256]]
  - [-1, 1, Conv, [256, 3, 2]]
  - [[-1, 12], 1, Concat, [1]]
  - [-1, 3, C2f, [512]]
  - [-1, 1, Conv, [512, 3, 2]]
  - [[-1, 9], 1, Concat, [1]]
  - [-1, 3, C2f, [1024]]
  - [[15, 18, 21], 1, Detect, [nc]]
```

- [ ] **Step 4: 创建轻量 P2 YAML**
  - **实现人：A**

创建 `configs/models/yolov8n_p2.yaml`：

```yaml
nc: 10
scales:
  n: [0.33, 0.25, 1024]

backbone:
  - [-1, 1, Conv, [64, 3, 2]]
  - [-1, 1, Conv, [128, 3, 2]]
  - [-1, 3, C2f, [128, True]]
  - [-1, 1, Conv, [256, 3, 2]]
  - [-1, 6, C2f, [256, True]]
  - [-1, 1, Conv, [512, 3, 2]]
  - [-1, 6, C2f, [512, True]]
  - [-1, 1, Conv, [1024, 3, 2]]
  - [-1, 3, C2f, [1024, True]]
  - [-1, 1, SPPF, [1024, 5]]

head:
  - [-1, 1, nn.Upsample, [None, 2, "nearest"]]
  - [[-1, 6], 1, Concat, [1]]
  - [-1, 3, C2f, [512]]
  - [-1, 1, nn.Upsample, [None, 2, "nearest"]]
  - [[-1, 4], 1, Concat, [1]]
  - [-1, 3, C2f, [256]]
  - [-1, 1, nn.Upsample, [None, 2, "nearest"]]
  - [[-1, 2], 1, Concat, [1]]
  - [-1, 3, C2f, [128]]
  - [-1, 1, Conv, [256, 3, 2]]
  - [[-1, 15], 1, Concat, [1]]
  - [-1, 3, C2f, [256]]
  - [-1, 1, Conv, [512, 3, 2]]
  - [[-1, 12], 1, Concat, [1]]
  - [-1, 3, C2f, [512]]
  - [-1, 1, Conv, [1024, 3, 2]]
  - [[-1, 9], 1, Concat, [1]]
  - [-1, 3, C2f, [1024]]
  - [[18, 21, 24, 27], 1, Detect, [nc]]
```

- [ ] **Step 5: 实现模型构建与预检**
  - **实现人：A**

创建 `src/models/build.py`：

```python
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
```

创建 `src/models/preflight.py`：

```python
import argparse
import csv
import json
from pathlib import Path

from src.models.build import build_model, model_stats, select_final_variant


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--output", type=Path, default=Path("runs/preflight"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = {}
    for key, variant, channels in [
        ("E0", "E0", 32),
        ("E1", "E1", 32),
        ("E2", "E2", 32),
        ("E3_32", "E3", 32),
        ("E3_16", "E3", 16),
    ]:
        rows[key] = model_stats(build_model(variant, p2_channels=channels), args.imgsz)
    selected = select_final_variant(rows)
    with (args.output / "model_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["variant", "params", "gflops"])
        writer.writeheader()
        writer.writerows({"variant": key, **value} for key, value in rows.items())
    (args.output / "selection.json").write_text(json.dumps({"selected": selected, "rows": rows}, indent=2), encoding="utf-8")
    print(json.dumps({"selected": selected, "rows": rows}, indent=2))
    if selected == "NONE":
        raise SystemExit("No candidate is lighter than baseline; do not claim a lightweight model.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: 运行测试确认通过**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_model_builder.py -q
```

Expected: `3 passed`。

- [ ] **Step 7: Commit**
  - **实现人：A**

```powershell
git add configs/models/yolov8n_baseline.yaml configs/models/yolov8n_p2.yaml src/models/build.py src/models/preflight.py tests/test_model_builder.py
git commit -m "feat: add E0-E3 models and lightweight preflight"
```

---

### Task 6: 训练、评估与基准测试命令

**Files:**
- Create: `configs/train.yaml`
- Create: `src/train.py`
- Create: `src/evaluate.py`
- Create: `src/benchmark.py`
- Test: `tests/test_cli_helpers.py`

**Interfaces:**
- Consumes: `build_model`, `load_matching_weights`, `model_stats`
- Produces:
  - `LiteDetectionTrainer(custom_model, overrides=None)`
  - `train_variant(variant: str, weights: Path, cfg: dict, p2_channels: int = 32) -> Path`
  - `write_training_summary(save_dir: Path, metrics, metadata: dict) -> Path`
  - `build_evaluation_payload(metrics) -> dict`
  - `_resolve_device(device: str) -> torch.device`
  - `measure_fps(model, imgsz: int, device: str, warmup: int, iterations: int, allow_cpu: bool) -> dict`

- [ ] **Step 1: 写失败测试**
  - **实现人：A**

创建 `tests/test_cli_helpers.py`：

```python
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
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_cli_helpers.py -q
```

Expected: FAIL，提示模块不存在。

- [ ] **Step 3: 创建训练配置和训练入口**
  - **实现人：A**

创建 `configs/train.yaml`：

```yaml
imgsz: 640
epochs: 50
patience: 15
seed: 42
batch: 8
workers: 2
device: 0
amp: true
deterministic: true
optimizer: auto
project: runs/experiments
```

创建 `src/train.py`：

```python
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
        "metrics": {key: float(value.detach().cpu() if hasattr(value, "detach") else value) for key, value in metrics.results_dict.items()},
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
    project = Path(cfg.pop("project"))
    name = args.name or args.exp
    cfg.update({"data": str(args.data), "name": name, "project": str(project)})
    save_dir = train_variant(args.exp, args.weights, cfg, p2_channels=args.p2_channels)
    print(save_dir)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: 创建评估入口**
  - **实现人：A**

创建 `src/evaluate.py`：

```python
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
    yolo = YOLO(str(args.weights))
    metrics = yolo.val(
        data=str(args.data),
        split="test",
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        project=str(args.project),
        name=args.name,
        exist_ok=True,
        verbose=False,
    )
    save_dir = Path(args.project) / args.name
    save_dir.mkdir(parents=True, exist_ok=True)
    (save_dir / "metrics.json").write_text(
        json.dumps(build_evaluation_payload(metrics), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(save_dir)


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: 创建基准测试入口**
  - **实现人：A**

创建 `src/benchmark.py`：

```python
import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from src.models.build import build_model, model_stats


def load_checkpoint_model(weights: Path) -> torch.nn.Module:
    checkpoint = torch.load(weights, map_location="cpu", weights_only=False)
    model = checkpoint["model"] if isinstance(checkpoint, dict) and "model" in checkpoint else checkpoint
    if not isinstance(model, torch.nn.Module):
        raise TypeError(f"No torch model found in {weights}")
    return model


def _resolve_device(device: str) -> torch.device:
    return torch.device(f"cuda:{device}" if str(device).isdigit() else str(device))


def measure_fps(model, imgsz: int, device: str, warmup: int, iterations: int, allow_cpu: bool) -> dict:
    resolved = _resolve_device(device)
    if resolved.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available")
    if resolved.type == "cpu" and not allow_cpu:
        raise ValueError("CPU benchmarking requires --allow-cpu")
    model = model.to(resolved).eval()
    dummy = torch.randn(1, 3, imgsz, imgsz, device=resolved)
    elapsed = []
    with torch.inference_mode():
        for _ in range(warmup):
            model(dummy)
        if resolved.type == "cuda":
            torch.cuda.synchronize(resolved)
        for _ in range(iterations):
            start = time.perf_counter()
            model(dummy)
            if resolved.type == "cuda":
                torch.cuda.synchronize(resolved)
            elapsed.append(time.perf_counter() - start)
    seconds = np.asarray(elapsed, dtype=np.float64)
    fps = 1.0 / seconds
    return {
        "fps_mean": float(fps.mean()),
        "fps_std": float(fps.std(ddof=1)) if len(fps) > 1 else 0.0,
        "latency_ms_mean": float(seconds.mean() * 1000),
        "iterations": iterations,
        "warmup": warmup,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--variant", choices=["E0", "E1", "E2", "E3"], required=True)
    parser.add_argument("--p2-channels", type=int, choices=[16, 32], default=32)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--device", default="0")
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--allow-cpu", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    model = load_checkpoint_model(args.weights)
    payload = {
        "variant": args.variant,
        "weights": str(args.weights),
        "weight_mb": args.weights.stat().st_size / (1024 * 1024),
        "imgsz": args.imgsz,
        **model_stats(model, args.imgsz),
        **measure_fps(model, args.imgsz, args.device, args.warmup, args.iterations, args.allow_cpu),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: 运行测试确认通过**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_cli_helpers.py -q
```

Expected: `3 passed`。

- [ ] **Step 7: Commit**
  - **实现人：A**

```powershell
git add configs/train.yaml src/train.py src/evaluate.py src/benchmark.py tests/test_cli_helpers.py
git commit -m "feat: add training evaluation and benchmark CLIs"
```

---

### Task 7: 图片/视频推理与逐类别计数应用

**Files:**
- Create: `src/predict.py`
- Test: `tests/test_predict.py`

**Interfaces:**
- Consumes: 已训练权重
- Produces:
  - `YOLOPredictor.stream(path: Path)`
  - `run_inference(source: Path, output_dir: Path, predictor, class_names: list[str], conf: float = 0.25) -> dict`
  - 输出：带框图片/视频、`counts.csv`、`summary.json`

- [ ] **Step 1: 写失败测试**
  - **实现人：A**

创建 `tests/test_predict.py`：

```python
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
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_predict.py -q
```

Expected: FAIL，提示模块不存在。

- [ ] **Step 3: 实现推理应用**
  - **实现人：A**

创建 `src/predict.py`：

```python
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
```

- [ ] **Step 4: 运行测试确认通过**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_predict.py -q
```

Expected: `2 passed`。

- [ ] **Step 5: 增加视频冒烟测试**
  - **实现人：A**

在 `tests/test_predict.py` 增加：

```python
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
```

重新运行 `pytest tests/test_predict.py -q`，Expected: `3 passed`。

- [ ] **Step 6: Commit**
  - **实现人：A**

```powershell
git add src/predict.py tests/test_predict.py
git commit -m "feat: add image and video inference with class counts"
```

---

### Task 8: 实验编排、结果汇总和图表生成

**Files:**
- Create: `src/aggregate_results.py`
- Create: `src/plot_results.py`
- Create: `src/run_experiments.py`
- Test: `tests/test_results_pipeline.py`

**Interfaces:**
- Consumes: 训练生成的 `training_summary.json`、评估生成的 `metrics.json`、基准测试 JSON、`runs/preflight/selection.json`
- Produces:
  - `runs/experiments/metrics.csv`
  - `assets/figures/metrics_comparison.png`
  - `assets/figures/lightweight_comparison.png`
  - `assets/figures/fps_comparison.png`
  - `assets/figures/per_class_ap.png`

- [ ] **Step 1: 写失败测试**
  - **实现人：B**

创建 `tests/test_results_pipeline.py`：

```python
import csv
import json
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")

from src.aggregate_results import aggregate_results
from src.plot_results import plot_results


def _write_fixture(root: Path, variant: str, mAP50: float, mAP95: float, params: float):
    base = root / variant
    (base / "train").mkdir(parents=True)
    (base / "eval").mkdir()
    (base / "train" / "training_summary.json").write_text(json.dumps({"variant": variant, "metrics": {}}), encoding="utf-8")
    (base / "eval" / "metrics.json").write_text(
        json.dumps({"results": {"metrics/mAP50(B)": mAP50, "metrics/mAP50-95(B)": mAP95}, "per_class_ap50_95": {"car": mAP95}}),
        encoding="utf-8",
    )
    (base / "eval" / "benchmark.json").write_text(
        json.dumps({"params": params, "gflops": params / 400000, "weight_mb": 5.0, "fps_mean": 100.0, "fps_std": 2.0}),
        encoding="utf-8",
    )


def test_aggregate_and_plot_results(tmp_path: Path):
    root = tmp_path / "experiments"
    for name, mAP50, mAP95, params in [("E0", 0.40, 0.23, 3_000_000), ("E1", 0.39, 0.22, 2_000_000)]:
        _write_fixture(root, name, mAP50, mAP95, params)
    csv_path = aggregate_results(root, final_variant="E1")
    table = pd.read_csv(csv_path)
    assert list(table["variant"]) == ["E0", "E1"]
    output = tmp_path / "figures"
    files = plot_results(csv_path, root, output)
    assert len(files) >= 3
    assert all(path.exists() and path.stat().st_size > 0 for path in files)
```

- [ ] **Step 2: 运行测试确认失败**
  - **实现人：B**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_results_pipeline.py -q
```

Expected: FAIL，提示模块不存在。

- [ ] **Step 3: 实现结果汇总**
  - **实现人：B**

创建 `src/aggregate_results.py`：

```python
import argparse
import csv
import json
from pathlib import Path


def aggregate_results(experiment_root: Path, final_variant: str = "NONE") -> Path:
    rows = []
    for variant_dir in sorted(path for path in Path(experiment_root).iterdir() if path.is_dir() and path.name.startswith("E")):
        eval_dir = variant_dir / "eval"
        metrics = json.loads((eval_dir / "metrics.json").read_text(encoding="utf-8"))
        benchmark = json.loads((eval_dir / "benchmark.json").read_text(encoding="utf-8"))
        results = metrics["results"]
        rows.append(
            {
                "variant": variant_dir.name,
                "mAP50": results["metrics/mAP50(B)"],
                "mAP50_95": results["metrics/mAP50-95(B)"],
                "params_m": benchmark["params"] / 1_000_000,
                "gflops": benchmark["gflops"],
                "weight_mb": benchmark["weight_mb"],
                "fps_mean": benchmark["fps_mean"],
                "fps_std": benchmark["fps_std"],
                "is_final": variant_dir.name == final_variant,
            }
        )
    if not rows:
        raise FileNotFoundError(f"No experiment directories under {experiment_root}")
    output = Path(experiment_root) / "metrics.csv"
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment-root", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--final-variant", default="NONE")
    args = parser.parse_args()
    print(aggregate_results(args.experiment_root, args.final_variant))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: 实现图表生成**
  - **实现人：B**

创建 `src/plot_results.py`：

```python
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def _save_bar(data, x, y, title, ylabel, path):
    ax = data.plot.bar(x=x, y=y, legend=False, figsize=(7, 4))
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=180)
    plt.close(ax.figure)


def plot_results(metrics_csv: Path, experiment_root: Path, output: Path) -> list[Path]:
    output.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(metrics_csv)
    files = []
    for filename, column, title, ylabel in [
        ("metrics_comparison.png", "mAP50_95", "mAP50-95 by model", "mAP50-95"),
        ("lightweight_comparison.png", "gflops", "GFLOPs by model", "GFLOPs"),
        ("fps_comparison.png", "fps_mean", "FPS by model", "FPS"),
    ]:
        path = output / filename
        _save_bar(data, "variant", column, title, ylabel, path)
        files.append(path)
    per_class = {}
    for variant_dir in sorted(path for path in Path(experiment_root).iterdir() if path.is_dir() and path.name.startswith("E")):
        metrics = json.loads((variant_dir / "eval" / "metrics.json").read_text(encoding="utf-8"))
        per_class[variant_dir.name] = metrics["per_class_ap50_95"]
    frame = pd.DataFrame(per_class).T
    ax = frame.plot.bar(figsize=(11, 5))
    ax.set_title("Per-class AP50-95")
    ax.set_ylabel("AP50-95")
    ax.figure.tight_layout()
    path = output / "per_class_ap.png"
    ax.figure.savefig(path, dpi=180)
    plt.close(ax.figure)
    files.append(path)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics", type=Path, default=Path("runs/experiments/metrics.csv"))
    parser.add_argument("--experiment-root", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--output", type=Path, default=Path("assets/figures"))
    args = parser.parse_args()
    print("\n".join(str(path) for path in plot_results(args.metrics, args.experiment_root, args.output)))


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: 实现四组实验编排**
  - **实现人：A**

创建 `src/run_experiments.py`：

```python
import argparse
import json
import subprocess
import sys
from pathlib import Path

from src.aggregate_results import aggregate_results
from src.plot_results import plot_results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--root", type=Path, default=Path("runs/experiments"))
    parser.add_argument("--preflight", type=Path, default=Path("runs/preflight/selection.json"))
    args = parser.parse_args()
    selection = json.loads(args.preflight.read_text(encoding="utf-8"))
    selected = selection["selected"]
    e3_channels = 32 if selected == "E3_32" else 16
    final_variant = {"E3_32": "E3", "E3_16": "E3", "E1": "E1"}.get(selected, "NONE")
    args.root.mkdir(parents=True, exist_ok=True)
    for variant in ("E0", "E1", "E2", "E3"):
        exp_root = args.root / variant
        p2_channels = e3_channels if variant == "E3" else 32
        train_cmd = [
            sys.executable, "src/train.py", "--exp", variant, "--data", str(args.data), "--weights", str(args.weights),
            "--p2-channels", str(p2_channels), "--epochs", str(args.epochs), "--batch", str(args.batch),
            "--imgsz", str(args.imgsz), "--workers", str(args.workers), "--project", str(exp_root), "--name", "train",
        ]
        subprocess.run(train_cmd, check=True)
        best = exp_root / "train" / "weights" / "best.pt"
        eval_cmd = [
            sys.executable, "src/evaluate.py", "--weights", str(best), "--data", str(args.data),
            "--imgsz", str(args.imgsz), "--batch", str(args.batch), "--workers", str(args.workers),
            "--project", str(exp_root), "--name", "eval",
        ]
        subprocess.run(eval_cmd, check=True)
        benchmark_path = exp_root / "eval" / "benchmark.json"
        benchmark_cmd = [
            sys.executable, "src/benchmark.py", "--weights", str(best), "--variant", variant,
            "--p2-channels", str(p2_channels), "--imgsz", str(args.imgsz), "--output", str(benchmark_path),
        ]
        subprocess.run(benchmark_cmd, check=True)
    metrics_path = aggregate_results(args.root, final_variant=final_variant)
    plot_results(metrics_path, args.root, Path("assets/figures"))
    print(metrics_path)


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: 运行测试确认通过**
  - **实现人：B**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest tests/test_results_pipeline.py -q
```

Expected: `1 passed`。

- [ ] **Step 7: 运行所有单元测试**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest -q
```

Expected: 所有已有测试均为 `passed`。

- [ ] **Step 8: Commit**
  - **实现人：A**

```powershell
git add src/aggregate_results.py src/plot_results.py src/run_experiments.py tests/test_results_pipeline.py
git commit -m "feat: orchestrate experiments and plot results"
```

---

### Task 9: 获取真实数据并完成四组实验

**Files:**
- Create: `data/README.md`
- Create: `weights/yolov8n.pt`（已被 `.gitignore` 忽略）
- Create: `D:\AI\datasets\visdrone\raw\...`
- Create: `D:\AI\datasets\visdrone\visdrone_yolo\...`
- Create: `runs/preflight/model_metrics.csv`
- Create: `runs/experiments/E0..E3/...`
- Create: `runs/experiments/metrics.csv`
- Create: `assets/figures/*.png`

**Interfaces:**
- Consumes: Task 1–8 的全部脚本，官方 VisDrone 数据集与 COCO 预训练的 `yolov8n.pt`
- Produces: 四组可复核指标、权重、日志和图表

- [ ] **Step 1: 官方获取 VisDrone 与 `yolov8n.pt`**
  - **实现人：B**

从 VisDrone 官方仓库或官方授权入口下载 `VisDrone2019-DET-train.zip`、`VisDrone2019-DET-val.zip`，解压到：

```text
D:\AI\datasets\visdrone\raw\VisDrone2019-DET-train\
  images\
  annotations\
D:\AI\datasets\visdrone\raw\VisDrone2019-DET-val\
  images\
  annotations\
```

从 Ultralytics 官方发布源下载 YOLOv8n 预训练权重并放到 `weights/yolov8n.pt`。计算并记录三个文件的 SHA256：

```powershell
Get-FileHash 'D:\AI\datasets\visdrone\raw\VisDrone2019-DET-train.zip' -Algorithm SHA256
Get-FileHash 'D:\AI\datasets\visdrone\raw\VisDrone2019-DET-val.zip' -Algorithm SHA256
Get-FileHash 'weights\yolov8n.pt' -Algorithm SHA256
```

将官方 URL、访问日期、使用条款、压缩包名称、SHA256、预期路径和下载注意事项写入 `data/README.md`。

- [ ] **Step 2: 准备并校验按序列划分的数据集**
  - **实现人：B**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m src.data.prepare_dataset --raw-train 'D:\AI\datasets\visdrone\raw\VisDrone2019-DET-train' --raw-val 'D:\AI\datasets\visdrone\raw\VisDrone2019-DET-val' --output 'D:\AI\datasets\visdrone\visdrone_yolo' --seed 42 --target-total 4000 --train-ratio 0.875
& $Py -m src.data.validate_dataset --dataset 'D:\AI\datasets\visdrone\visdrone_yolo'
```

Expected: 命令成功；`split_manifest.csv` 显示 train、val、test 序列互不相交；实际图片数写入报告。

- [ ] **Step 3: 运行模型静态预检**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m src.models.preflight --imgsz 640 --output runs/preflight
```

Expected: 生成 `runs/preflight/model_metrics.csv` 和 `selection.json`。若输出 `selected=E3_16`，后续 E3 使用 16 通道；若输出 `selected=E1`，最终轻量化模型使用 E1，E3 仅作探索对照；若输出 `selected=NONE`，停止并报告负结果。

- [ ] **Step 4: 做 2 epoch 显存冒烟**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m src.train --exp E1 --data 'D:\AI\datasets\visdrone\visdrone_yolo\dataset.yaml' --weights weights/yolov8n.pt --epochs 2 --imgsz 640 --batch 8 --project runs/smoke --name E1
```

Expected: 2 个 epoch 正常结束且不 OOM。若 OOM，将后续四组的 `batch` 统一改为 4，重新运行冒烟；四组实验不得使用不同 batch size。

- [ ] **Step 5: 运行完整四组实验**
  - **实现人：A**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m src.run_experiments --data 'D:\AI\datasets\visdrone\visdrone_yolo\dataset.yaml' --weights weights/yolov8n.pt --epochs 50 --batch 8 --imgsz 640 --workers 2 --root runs/experiments --preflight runs/preflight/selection.json
```

如果 Step 4 已将 batch 降为 4，则本命令使用 `--batch 4`，并把该值写入所有实验记录。若 `workers=2` 在 Windows 出错，四组统一改为 `--workers 0`。

Expected:

- 每组均有 `train/weights/best.pt`、`train/training_summary.json`、`eval/metrics.json`、`eval/benchmark.json`；
- `runs/experiments/metrics.csv` 恰好包含 E0、E1、E2、E3；
- `assets/figures/` 生成四张图；
- 若最终模型是 E1 或 E3，必须同时满足参数量和 GFLOPs 低于 E0，且 `mAP50-95` 不低于 E0 减 1 个百分点；否则报告仍如实写出，但不得称为成功轻量化。

- [ ] **Step 6: 保存关键结果并提交**
  - **实现人：A**

复制最终使用的权重到 `weights/litesmall_best.pt`，仅提交结果表、图表、训练配置、摘要和小型对比图片，不提交训练数据：

```powershell
$Selected = (Get-Content 'runs/preflight/selection.json' -Raw | ConvertFrom-Json).selected
$FinalDir = if ($Selected -like 'E3*') { 'E3' } elseif ($Selected -eq 'E1') { 'E1' } else { throw "No successful lightweight candidate: $Selected" }
Copy-Item "runs/experiments/$FinalDir/train/weights/best.pt" 'weights/litesmall_best.pt'
git add data/README.md runs/experiments/metrics.csv runs/preflight/model_metrics.csv assets/figures weights/litesmall_best.pt
git commit -m "docs: record VisDrone experiment results"
```

---

### Task 10: README、公开仓库、课程报告材料与 B 的完整复现

**Files:**
- Create: `README.md`
- Create: `LICENSE`
- Create: `docs/reproducibility.md`
- Create: `docs/report/人工智能课程报告模板.docx`（使用课程原文件）
- Create: `docs/report/` 中按真实报告名保存的最终 Word 与 PDF
- Modify: `docs/ai-usage-log.md`

**Interfaces:**
- Consumes: 全部软件、真实实验结果和图表
- Produces: 满足课程提交要求的公开仓库、复现记录、Word/PDF 报告和最终压缩包

- [ ] **Step 1: 按五个指定章节编写 README**
  - **实现人：A**

创建 `README.md`，必须使用以下五个主章节；内容只写已存在且已经验证的命令：

```markdown
# LiteSmall-YOLO：无人机交通小目标轻量化检测

## 1. 项目简介与功能说明

说明 YOLOv8n 基线、LiteC2f、轻量 P2、四组实验、图片/视频推理与 `counts.csv` 计数应用，并链接报告公开仓库 URL。

## 2. 环境依赖与安装步骤

列出 Windows、Python 3.12、CUDA 兼容性说明，给出 `requirements.txt` 安装命令和 CUDA 验证命令。

## 3. 运行教程与使用说明

依次给出 `data/README.md` 数据获取、数据准备、数据校验、预检、冒烟、四组实验、单组评估、基准测试和 `src/predict.py` 推理命令。

## 4. 项目目录结构说明

列出 `configs/`、`data/`、`src/`、`tests/`、`docs/`、`assets/`、`weights/` 的职责。

## 5. 实验结果样例展示

嵌入四组对比表、三张以上结果图、至少一张检测前后对比图和一段真实运行输出。
```

README 末尾补充“复现实验”“数据许可”“AI 使用说明”“第三方许可”。第三方 Ultralytics 依赖涉及 AGPL-3.0，公开仓库须保留对应许可说明；若未取得商业授权，仓库采用 AGPL-3.0 兼容方式发布。创建 `LICENSE` 时使用 AGPL-3.0 完整文本并保留 Ultralytics 归属说明。

- [ ] **Step 2: 创建 B 的完整复现记录**
  - **实现人：B**

创建 `docs/reproducibility.md`：

```markdown
# Independent Reproduction Record

- Reproducer: B
- Repository commit:
- Date:
- Operating system:
- Python / PyTorch / Ultralytics versions:
- GPU model:
- Dataset archives and SHA256:
- Reproduced experiment: E0 / E1 / E2 / E3（至少填写一组）
- Exact commands:
- Reported mAP50 / mAP50-95 / params / GFLOPs / model size:
- Reproduced mAP50 / mAP50-95 / params / GFLOPs / model size:
- Absolute and relative differences:
- FPS baseline environment (only compare on identical GPU):
- Problems encountered and fixes:
- Result: PASS / FAIL
```

B 在干净虚拟环境中按 README 执行，至少完整复现最终模型或 E0 一组；复现必须包含数据准备或校验、训练、测试集评估和结果对比。参数、GFLOPs、模型大小必须一致，`mAP50`、`mAP50-95` 必须在报告值 `±0.5` 个百分点内。B 将真实运行结果写入该文件，不复制 A 的结果冒充复现。

- [ ] **Step 3: 入库课程模板并完成报告**
  - **实现人：A**

从课程渠道取得原始 `人工智能课程报告模板.docx`，校验扩展名和文件可打开后原样复制到 `docs/report/人工智能课程报告模板.docx`。报告在模板副本上填写，包含：

- 项目背景、相关工作、数据集与序列划分；
- YOLOv8n、LiteC2f、轻量 P2 的结构说明和与基线的差异；
- 训练配置、四组实验、精度、参数量、GFLOPs、模型大小、FPS 和每类 AP；
- 图片/视频推理和计数应用流程及样例；
- 负结果、失败原因和局限，不夸大结论；
- 报告正文中可点击的公开仓库 URL；
- 第八章按 `docs/ai-usage-log.md` 的映射填写工具、环节、提示词、真实截图、辅助占比、作用和问题；
- 参考文献、图表编号、目录、页码和不少于 3000 字的正文。

完成 Word 后导出 PDF，分别保存到 `docs/report/`，核对 Word 与 PDF 图表、数值一致。

- [ ] **Step 4: 更新 AI 使用记录**
  - **实现人：A**

在 `docs/ai-usage-log.md` 追加以下实际操作，不补造未发生的交互：

- 本实施计划生成与用户批准；
- 环境安装、代码生成、调试和测试过程中使用过的全部工具及模型；
- 训练结果分析、图表和 README/报告文字辅助的实际范围；
- Codex、WorkBuddy 和其他工具的占比估算依据；
- 遇到的错误、人工修正和未采纳建议；
- 真实截图文件与交互轮次的对应关系。

真实界面截图放入 `docs/ai-usage/screenshots/`，文件名采用 `round-01-codex.png`、`round-02-workbuddy.png`。如果无法截图，第八章只能如实写文字提示词并说明无截图，不能伪造图片。

- [ ] **Step 5: 运行仓库和隐私检查**
  - **实现人：B**

Run:

```powershell
$Py = 'D:\AI\venvs\litesmall-yolo\Scripts\python.exe'
& $Py -m pytest -q
git status --short
rg -n "C:\\\\Users|D:\\\\AI|api[_-]?key|token|password|secret" --glob "!docs/ai-usage-log.md" .
```

Expected:

- 所有测试通过；
- 无数据集、权重训练日志、临时文件进入待提交列表；
- README、代码和报告中无个人绝对路径、凭据或 API 密钥；
- `docs/ai-usage-log.md` 可按隐私说明保留必要的本机软件版本，但不含账号和密钥。

- [ ] **Step 6: 发布公开仓库并验证 public**
  - **实现人：A（发布）、B（未登录访问检查）**

创建 GitHub/Gitee/GitLab 公开仓库并推送当前分支；不要把 VisDrone 数据提交到远端。将最终公开 URL 写入根目录 README 和报告正文。

使用未登录或无权限的浏览器打开仓库 URL，确认页面可见、README 正常显示、结果图可查看、仓库不是私有状态。将 URL 和检查日期写入 `docs/reproducibility.md`。

- [ ] **Step 7: 生成并核对提交压缩包**
  - **实现人：A**

按课程原始截图使用双横线命名：

```powershell
$LeaderName = Read-Host '请输入组长真实姓名'
$ReportName = Read-Host '请输入报告名'
$BaseName = "$LeaderName--$ReportName"
$PackageRoot = Join-Path (Get-Location) "submission\$BaseName"
New-Item -ItemType Directory -Force $PackageRoot | Out-Null
Copy-Item "docs/report\$ReportName.docx" $PackageRoot
Copy-Item "docs\report\$ReportName.pdf" $PackageRoot
Compress-Archive -Path "$PackageRoot\*" -DestinationPath "submission\$BaseName.zip" -Force
Get-ChildItem "submission\$BaseName.zip"
```

`LeaderName` 和 `ReportName` 必须输入真实姓名和与报告文件一致的真实名称。如果教师发布书面通知将单/双横线更正，则以最新正式通知为准并同步修改报告、README 和 AI 记录。

Expected: 压缩包名称符合当前课程原始要求，且压缩包内同时包含 `.docx` 和 `.pdf`。

- [ ] **Step 8: 最终 Commit 与验收**
  - **实现人：A（提交）、B（复现验收）**

```powershell
git add README.md LICENSE docs/report docs/reproducibility.md docs/ai-usage-log.md docs/ai-usage/screenshots
git commit -m "docs: finalize reproducible submission"
git status --short
```

Expected: 工作区干净；公开仓库可访问；B 复现结果为 PASS 或如实记录 FAIL 及原因；报告、README、结果 CSV、图表和 AI 记录相互一致。

---

## 自检结果

- **Spec coverage:** 环境、数据解析与序列划分、数据校验、LiteC2f、P2 通道与回退、四组实验、指标与速度、推理计数、图表、README 五节、报告仓库链接、模板入库、B 完整复现、公开仓库检查、AI 第八章映射和提交压缩包均有对应任务。
- **Placeholder scan:** 计划中的实际代码、测试、命令和预期输出均已给出；只保留必须在执行时替换的真实姓名、报告文件名、实际依赖版本和实际实验结果，这些值不能预造。
- **Type consistency:** `build_model`、`load_matching_weights`、`model_stats`、`select_final_variant`、`run_inference`、`aggregate_results` 和 `plot_results` 的调用签名在任务间一致。
