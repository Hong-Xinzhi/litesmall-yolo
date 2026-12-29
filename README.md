# LiteSmall-YOLO：无人机交通小目标轻量化检测

公开代码仓库：<https://github.com/Hong-Xinzhi/litesmall-yolo>

## 1. 项目简介与功能说明

本项目面向 VisDrone 无人机视角交通小目标检测场景，以 YOLOv8n 为基线，设计并评估了两种结构改动：

- **LiteC2f**：把 C2f Bottleneck 内部的两个标准 3×3 卷积替换为“3×3 深度卷积 + 1×1 逐点卷积”。
- **轻量 P2 分支**：增加 stride 4 的高分辨率检测分支，用于保留小目标特征，并控制输出通道数为 32 或 16。

项目提供以下能力：

- VisDrone 标注解析、忽略区域过滤、框裁剪和 YOLO 格式转换；
- 按视频序列划分 train/val/test，避免同一序列跨集合；
- E0–E3 四组模型构建、部分预训练权重加载和参数量/GFLOPs 预检；
- 训练、测试集评估、FPS 基准测试和结果图表生成；
- 图片、图片目录和视频推理，输出检测可视化、逐类别计数 `counts.csv` 和运行摘要 `summary.json`。

主要结论：**E1（YOLOv8n + LiteC2f）是唯一同时降低参数量和 GFLOPs 的结构，但 `mAP50-95` 相对 E0 下降 1.30 个百分点，超过预设的 1.0 个百分点阈值。严格按预设标准，没有改进模型完全达标，本项目如实报告为部分达标/负结果。** E2 的精度最高，但计算量更大；E3 同时存在精度和速度退化。

## 2. 环境依赖与安装步骤

### 2.1 已验证环境

- 操作系统：Windows 11
- Python：3.12.10
- GPU：NVIDIA GeForce RTX 5060 Laptop GPU，8 GB 显存
- 关键依赖：`torch 2.11.0+cu128`、`torchvision 0.26.0+cu128`、`ultralytics 8.4.253`、`ultralytics-thop 2.2.6`、`pytest 9.2.0`

完整固定版本见 [requirements.txt](requirements.txt)。

> 注意：必须使用 `ultralytics-thop`，不能再安装旧包 `thop`，否则 `get_flops()` 会因 `profile() got an unexpected keyword argument 'stride'` 失败。

### 2.2 安装步骤

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install torch==2.11.0+cu128 torchvision==0.26.0+cu128 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
```

验证 CUDA：

```powershell
python -c "import torch; assert torch.cuda.is_available(); x=torch.ones(2,2,device='cuda'); print(torch.__version__, torch.version.cuda, (x@x).sum().item(), torch.cuda.get_device_name(0))"
```

预期包含 `2.11.0+cu128 12.8 8.0 NVIDIA GeForce RTX 5060 Laptop GPU`。

运行测试：

```powershell
python -m pytest -q
```

预期 `20 passed`。

## 3. 运行教程与使用说明

所有命令均在仓库根目录执行。

### 3.1 获取数据集和预训练权重

VisDrone 官方入口、Ultralytics 同源归档地址、使用条款、文件大小和 SHA256 均记录在 [data/README.md](data/README.md)。

下载后放置为：

```text
data/visdrone_raw/
├─ VisDrone2019-DET-train.zip
├─ VisDrone2019-DET-val.zip
├─ VisDrone2019-DET-train/
│  ├─ images/
│  └─ annotations/
└─ VisDrone2019-DET-val/
   ├─ images/
   └─ annotations/

weights/
└─ yolov8n.pt
```

压缩包 SHA256：

- `VisDrone2019-DET-train.zip`：`86a77eba93137bfc16e4993860de9245b0675c0dba0d3ab98fb458699e256f84`
- `VisDrone2019-DET-val.zip`：`abeea063037e5d20398837deb11084e652402a34ddf4f207bdf541a6f2a35ef9`
- `yolov8n.pt`：`f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36`

### 3.2 准备和校验数据

```powershell
python -m src.data.prepare_dataset `
  --raw-train 'data\visdrone_raw\VisDrone2019-DET-train' `
  --raw-val 'data\visdrone_raw\VisDrone2019-DET-val' `
  --output 'data\visdrone_yolo\seed42_4000' `
  --seed 42 `
  --target-total 4000 `
  --train-ratio 0.875

python -m src.data.validate_dataset --dataset 'data\visdrone_yolo\seed42_4000'
```

实际划分：train 3681 张/1176 个序列，val 370 张/160 个序列，test 548 张/548 个序列；总计 4599 张、253716 个目标框，三个集合序列互不相交。

### 3.3 模型静态预检

```powershell
python -m src.models.preflight --imgsz 640 --output runs\preflight
```

预检选择 `selected=E1`：E3_32 和 E3_16 的 GFLOPs 均高于 E0，因此按预设预案，E3 仅作为探索实验，E1 作为轻量化候选。

### 3.4 训练、评估与基准测试

一键运行四组 50 epoch 实验：

```powershell
python -m src.run_experiments `
  --data 'data\visdrone_yolo\seed42_4000\dataset.yaml' `
  --weights 'weights\yolov8n.pt' `
  --epochs 50 --batch 8 --imgsz 640 --workers 2 `
  --root 'runs\experiments' `
  --preflight 'runs\preflight\selection.json' `
  --device 0 --warmup 20 --iterations 100 `
  --figures 'assets\figures'
```

单组训练示例：

```powershell
python -m src.train `
  --exp E1 `
  --data 'data\visdrone_yolo\seed42_4000\dataset.yaml' `
  --weights 'weights\yolov8n.pt' `
  --epochs 50 --batch 8 --imgsz 640 --workers 2 `
  --project 'runs\experiments' --name E1
```

评估与稳态 FPS 基准：

```powershell
python -m src.evaluate `
  --weights 'runs\experiments\E1\train\weights\best.pt' `
  --data 'data\visdrone_yolo\seed42_4000\dataset.yaml' `
  --imgsz 640 --batch 8 --workers 2 `
  --project 'runs\experiments' --name E1

python -m src.benchmark `
  --weights 'runs\experiments\E1\train\weights\best.pt' `
  --variant E1 --imgsz 640 --device 0 `
  --warmup 20 --iterations 100 `
  --output 'runs\experiments\E1\eval\benchmark.json'
```

### 3.5 推理与逐类别计数

```powershell
python -m src.predict `
  --weights 'weights\litesmall_best.pt' `
  --source 'data\visdrone_yolo\seed42_4000\images\test\0000023_00868_d_0000010.jpg' `
  --output 'runs\app_demo'
```

`--source` 也支持图片目录和视频文件。输出目录包含：

```text
runs/app_demo/
├─ images/          # 带检测框的图片
├─ videos/          # 视频输入时的标注视频
├─ counts.csv       # source, frame, class_name, count
└─ summary.json     # 文件数、帧数、目标总数、耗时等
```

## 4. 项目目录结构说明

```text
.
├─ configs/
│  ├─ models/
│  │  ├─ yolov8n_baseline.yaml     # E0/E1 三尺度基线
│  │  └─ yolov8n_p2.yaml           # E2/E3 四尺度 P2 模型
│  └─ train.yaml                   # 统一训练参数与 max_det=500
├─ data/
│  └─ README.md                    # 数据与权重来源、SHA256、放置方式
├─ src/
│  ├─ data/                        # VisDrone 解析、准备、校验
│  ├─ models/                      # LiteBottleneck、E0–E3、预检
│  ├─ train.py                     # 单组训练入口
│  ├─ evaluate.py                  # 测试集评估
│  ├─ benchmark.py                 # 参数、GFLOPs、大小、FPS
│  ├─ run_experiments.py           # 四组实验编排
│  ├─ aggregate_results.py         # 汇总 metrics.csv
│  ├─ plot_results.py              # 生成结果图
│  └─ predict.py                   # 图片/视频推理与计数
├─ tests/                          # pytest 单元与集成测试
├─ assets/
│  ├─ figures/                     # 实验对比图
│  ├─ results/                     # 汇总指标 JSON/CSV
│  └─ samples/                     # 清晰与高密度检测样例
├─ docs/
│  ├─ ai-usage-log.md              # AI 使用记录（报告第八章来源）
│  └─ reproducibility.md           # B 的 E1 独立复现记录
├─ weights/
│  └─ litesmall_best.pt            # 预检选定 E1 权重
├─ requirements.txt
└─ README.md
```

`data/visdrone_raw/`、`data/visdrone_yolo/`、`weights/yolov8n.pt`、`runs/` 不进入 Git。

## 5. 实验结果样例展示

### 5.1 实验环境与口径

- 数据：VisDrone2019-DET，train 3681 / val 370 / test 548 张；
- 输入尺寸：640；batch 8；最大 50 epoch；
- 测试集：官方 val 548 张，`max_det=500`，避免默认 300 截断高密度目标；
- 精度：`mAP50`、`mAP50-95`；
- 轻量化：参数量、GFLOPs、权重文件大小；
- 速度：RTX 5060 Laptop GPU，batch 1，640 输入，warmup 20、iterations 100。

### 5.2 四组实验对比

| 模型 | 结构 | mAP50 | mAP50-95 | 参数量 | GFLOPs | 权重 MB | FPS |
|---|---|---:|---:|---:|---:|---:|---:|
| E0 | YOLOv8n | 0.1814 | 0.0938 | 3.012798M | 8.201370 | 5.969 | 180.51 ± 21.98 |
| E1 | E0 + LiteC2f | 0.1585 | 0.0807 | 2.186846M | 6.184090 | 4.447 | 145.77 ± 20.23 |
| E2 | E0 + P2（32 通道） | 0.1942 | 0.1029 | 3.145448M | 12.419994 | 6.391 | 136.32 ± 12.39 |
| E3 | LiteC2f + P2（16 通道） | 0.1496 | 0.0779 | 2.197752M | 8.585190 | 4.635 | 80.47 ± 9.38 |

相对 E0：

- **E1**：参数 -27.41%，GFLOPs -24.60%，权重 -25.5%；`mAP50-95` -1.30 个百分点；FPS -19.25%。
- **E2**：`mAP50-95` +0.91 个百分点；参数 +4.40%，GFLOPs +51.44%，FPS -24.48%。
- **E3**：参数 -27.05%，但 GFLOPs +4.68%，`mAP50-95` -1.59 个百分点，FPS -55.42%。

严格结果：没有模型同时满足“参数量和 GFLOPs 均低于 E0”与“`mAP50-95` 下降不超过 1.0 个百分点”。E1 是预检选定的轻量化候选和 Demo 权重，但只能记为部分达标，不能宣称完全成功。

![四组精度对比](assets/figures/metrics_comparison.png)

![四组轻量化指标对比](assets/figures/lightweight_comparison.png)

![四组 FPS 对比](assets/figures/fps_comparison.png)

![逐类别 AP50-95 对比](assets/figures/per_class_ap.png)

### 5.3 检测样例

清晰样例（中等密度）：原图与 E1 检测结果。

| 原图 | E1 检测结果 |
|---|---|
| ![清晰原图](assets/samples/clean_original.jpg) | ![清晰检测结果](assets/samples/clean_detection.jpg) |

该图在 `conf=0.25` 下输出 11 个 `pedestrian` 检测，完整计数见 [clean_counts.csv](assets/samples/clean_counts.csv)。

高密度压力样例输出 89 个检测：`pedestrian 36`、`people 1`、`car 49`、`van 1`、`truck 1`、`motor 1`，结果见 [dense_detection.jpg](assets/samples/dense_detection.jpg) 和 [dense_counts.csv](assets/samples/dense_counts.csv)。单张图片的 `summary.json` 包含首次模型加载和预处理，其 `0.12 FPS` 不等同于稳态吞吐，速度结论以上表 benchmark 为准。

### 5.4 结果解释与局限

- P2 分支提升了基线的 `mAP50-95`（+0.91 个百分点），说明高分辨率浅层特征对小目标检测有效，但计算量增加明显。
- LiteC2f 降低了参数量、GFLOPs 和模型体积，但在 RTX 5060 上没有带来更高 FPS，说明“FLOPs 更低”不等于“GPU 延迟更低”；深度卷积在 GPU 上的硬件利用率可能较差。
- E1 的 `mAP50-95` 下降 1.30 个百分点，比预设允许的 1.0 个百分点多 0.30 个百分点，因此应作为负结果或部分达标分析，而不是隐藏或修改阈值。
- 数据集子集和 50 epoch 训练预算有限；后续可尝试更长训练、蒸馏或 TensorRT/INT8 部署，但这些不在本项目范围内。

B 在独立 Python 3.12.10 环境中完成了 E1 的 50 epoch 复现：参数量 2,186,846 与 GFLOPs 6.1840896 逐位一致，mAP50 和 mAP50-95 相对 A 的结果分别下降 0.482 和 0.350 个百分点，均在 ±0.5 个百分点容差内；FPS 三次实测存在明显波动。完整记录见 [docs/reproducibility.md](docs/reproducibility.md)。

数据使用和第三方许可说明见 [data/README.md](data/README.md)。Ultralytics 依赖受 AGPL-3.0 约束；VisDrone 数据按 CC BY-NC-SA 3.0 仅用于非商业研究。AI 使用记录见 [docs/ai-usage-log.md](docs/ai-usage-log.md)。
