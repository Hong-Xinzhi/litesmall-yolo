# E1 Independent Reproduction Record

- Reproducer: B（GitHub `skyfire06`）
- Repository commit: `8115340e2567224dadf0a29d8271816ed78bee24`（`Hong-Xinzhi/litesmall-yolo:codex/litesmall-yolo`；复现时根目录 `README.md` 尚未推送到上游，由 A 通过微信直接提供；后续提交 `faef546` 已将 `README.md` 正式加入上游）
- Date: 2026-12-28 23:15 – 2026-12-29 00:00 (GMT+8)
- Operating system: Windows 11 (`Windows-11-10.0.26300-SP0`)
- CPU / GPU: `AMD64 Family 26 Model 96 Stepping 0, AuthenticAMD` / `NVIDIA GeForce RTX 5060 Laptop GPU`（8150 MiB，26 SMs，Compute Capability 12.0，驱动 591.86，CUDA 13.1）
- Python / PyTorch / Ultralytics / ultralytics-thop versions: Python `3.12.10`；`torch 2.11.0+cu128`（CUDA `12.8`）；`torchvision 0.26.0+cu128`；`ultralytics 8.4.253`；`ultralytics-thop 2.2.6`；`pytest 9.2.0`；无旧包 `thop`
- VisDrone train SHA256: `86A77EBA93137BFC16E4993860DE9245B0675C0DBA0D3AB98FB458699E256F84`（1,549,875,511 bytes）
- VisDrone val SHA256: `ABEEA063037E5D20398837DEB11084E652402A34DDF4F207BDF541A6F2A35EF9`（81,638,851 bytes）
- yolov8n.pt SHA256: `F59B3D833E2FF32E194B5BB8E08D211DC7C5BDF144B90D2C8412C47CCFC83B36`（6,549,796 bytes）
- split_manifest.csv SHA256: `1B9BA5915EFF4A663E2913D458C0B6C8934E2EB06D16726F0898C0161144D04F`

## Exact commands

环境（干净的 Python 3.12.10 解释器，独立于系统 Python 3.14 与 WorkBuddy 内置 Python 3.13）：

```bash
python312/python.exe -m pip install "torch==2.11.0+cu128" "torchvision==0.26.0+cu128" --index-url https://download.pytorch.org/whl/cu128
python312/python.exe -m pip install -r requirements.txt
python312/python.exe -c "import torch; assert torch.cuda.is_available(); x=torch.ones(2,2,device='cuda'); print(torch.__version__, torch.version.cuda, (x@x).sum().item(), torch.cuda.get_device_name(0))"
python312/python.exe -c "import inspect, thop; print(inspect.signature(thop.profile))"
python312/python.exe -m pytest -q
```

CUDA 验证输出：`2.11.0+cu128 12.8 8.0 NVIDIA GeForce RTX 5060 Laptop GPU`；`thop.profile` 签名含 `stride`、`min_cells`；`pytest -q` → `20 passed`。

数据准备与校验（在 Python 3.12.10 下独立重跑至 `seed42_4000_312`，并与 `seed42_4000` 核对同一划分；后续训练和评估使用同一数据目录 `seed42_4000`）：

```bash
python312/python.exe -m src.data.prepare_dataset --raw-train 'data\visdrone_raw\VisDrone2019-DET-train' --raw-val 'data\visdrone_raw\VisDrone2019-DET-val' --output 'data\visdrone_yolo\seed42_4000_312' --seed 42 --target-total 4000 --train-ratio 0.875
python312/python.exe -m src.data.validate_dataset --dataset 'data\visdrone_yolo\seed42_4000_312'
```

`validate_dataset` 输出：`{'images': 4599, 'labels': 4599, 'boxes': 253716, 'test_sequences': [548 个序列 ID]}`；train 3681 张 / 1176 序列 / 196069 框，val 370 张 / 160 序列 / 19044 框，test 548 张 / 548 序列 / 38603 框，三集合序列互不相交。在 Python 3.12.10 下独立重跑得到的 `split_manifest.csv` SHA256 与 A 的参考值完全一致。

训练、评估与基准测试：

```bash
python312/python.exe -m src.train --exp E1 --data 'data\visdrone_yolo\seed42_4000\dataset.yaml' --weights 'weights\yolov8n.pt' --epochs 50 --imgsz 640 --batch 8 --workers 2 --project 'runs\repro_E1' --name train
python312/python.exe -m src.evaluate --weights 'runs\repro_E1\train\weights\best.pt' --data 'data\visdrone_yolo\seed42_4000\dataset.yaml' --imgsz 640 --batch 8 --workers 2 --project 'runs\repro_E1' --name eval
python312/python.exe -m src.benchmark --weights 'runs\repro_E1\train\weights\best.pt' --variant E1 --imgsz 640 --device 0 --warmup 20 --iterations 100 --output 'runs\repro_E1\eval\benchmark.json'
```

训练完整运行 50 epoch（0.425 小时），`runs/repro_E1/train/training_summary.json` 显示 `matched=199, skipped=276`；GPU 显存峰值 2.93 GB，无 OOM，Windows 下 `--workers 2` 未报错。

## Reported vs reproduced E1

| 指标 | A 报告值 | B 复现值 | 差异 |
|---|---:|---:|---:|
| params | 2,186,846 | 2,186,846 | 0（完全一致） |
| GFLOPs | 6.1840896 | 6.1840896 | 0（完全一致） |
| weight MB | 4.447449684143066 | 4.423540115356445 | -0.02391 MB（-0.54%） |
| mAP50 | 0.1585415454681264 | 0.15372111332980246 | -0.004820（-0.482 个百分点，在 ±0.5 个百分点内） |
| mAP50-95 | 0.08073875833519904 | 0.077235646594699 | -0.003503（-0.350 个百分点，在 ±0.5 个百分点内） |
| FPS（RTX 5060 Laptop GPU） | 145.7660 ± 20.2331 | 第 1 次：106.1753 ± 21.3212；第 2 次：155.8431 ± 11.7591；第 3 次：132.3497 ± 24.3267 | 三次均值 131.456 ± 24.802；与 A 同型号 GPU，波动较大，A 值落在复测波动范围内 |

参数量、GFLOPs、权重大小、FPS 来自 `runs/repro_E1/eval/benchmark.json` 与第 2/3 次复测 `benchmark_run2.json`、`benchmark_run3.json`；mAP50 / mAP50-95 来自 `runs/repro_E1/eval/metrics.json`（官方 val 548 张测试集，`max_det=500`）。

## Differences

- 精度：mAP50 与 mAP50-95 分别低于 A 报告值 0.482 与 0.350 个百分点，均在 ±0.5 个百分点容差内；方向一致（E1 相对基线精度下降）。可能原因是 GPU 内核非确定性 / 驱动与时钟状态差异（训练已设 `deterministic=True`、`seed=42`）。
- 权重文件大小：相差 0.0239 MB（约 24 KB），属于同版本 PyTorch 序列化产生的微小差异，参数量与 GFLOPs 均逐位一致。
- FPS：同为 RTX 5060 Laptop GPU，但三次 100 次迭代基准结果在 106–156 FPS 间波动（标准差 11.8–24.3），与 A 的 145.77 ± 20.23 处于同一量级且 A 值位于复测区间内；按任务规则，FPS 起伏不作为复现失败判据，此处如实记录全部三次结果，不挑选单次数值冒充稳定值。

## Problems encountered and fixes

1. 官方 `python-3.12.10-amd64.exe` 静默安装停在 `Detect complete`，进程无窗口且无 MSI 活动；终止后改用 python.org 官方 `python-3.12.10-embed-amd64.zip` + `get-pip.py`，在 `python312._pth` 取消注释 `import site`，并加入 `sitecustomize.py` 使当前工作目录可导入。免安装版不含 `venv` 模块，因此依赖直接安装在该独立 Python 3.12.10 解释器的 `Lib/site-packages`，与系统 Python 3.14 / WorkBuddy 内置 3.13 完全隔离。
2. PyPI 官方源下载速度很慢，改为清华镜像安装小型依赖；2.75 GB 的 `torch-2.11.0+cu128` 与 `torchvision-0.26.0+cu128` 轮子从 `download.pytorch.org` 使用 `curl -C -` 断点续传下载后本地安装。
3. 首次下载期间因关机中断，恢复后按断点续传补齐，未影响环境完整性。
4. 复现时上游 `codex/litesmall-yolo` 根目录尚无 `README.md`，由 A 通过微信提供并放入本地仓库根目录；后续提交 `faef546` 已将 `README.md` 正式补入上游。
5. Windows 下 `--workers 2` 正常，显存峰值 2.93 GB，无需改为 `--workers 0` 或降低 batch。

## AI 使用说明

本次复现使用 WorkBuddy（Tencent Hunyuan Hy，快速模式）。原始提示词为 B 的 Task 10 复现任务说明（该交接文档已从最终仓库清理）与 A 提供的 `README.md`。环境安装、校验命令、训练/评估/基准命令及其执行、结果对照与本记录文档均由 AI 按 Task 10 规格生成并执行；用户提供了 Python 3.12 安装决策、关机中断与恢复指令，并负责向 A 转交 PR 与结果。未使用 AI 伪造或复制 A 的复现数据，所有数值均来自 B 本机实际运行输出。

## Result: PASS

参数量与 GFLOPs 完全一致，mAP50 与 mAP50-95 均在报告值 ±0.5 个百分点内，数据/权重/划分清单四个 SHA256 全部吻合，50 epoch 训练完整执行；FPS 按同型号 GPU 如实记录三次实测波动，不作为通过与否判据。
