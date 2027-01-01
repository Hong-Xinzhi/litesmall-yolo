# VisDrone 数据与预训练权重来源说明

## 1. 数据集名称与官方下载地址

- 数据集：**VisDrone2019-DET**（天津大学机器学习与数据挖掘实验室 AISKYEYE 团队发布，Task 1 Object Detection in Images）
- 官方仓库：<https://github.com/VisDrone/VisDrone-Dataset>
- 官方项目页：<https://aiskyeye.com/iccv2019>
- 官方仓库给出的训练集/验证集下载入口：
  - `VisDrone2019-DET-train.zip`（1.44 GB）：[BaiduYun](https://pan.baidu.com/s/1K-JtLnlHw98UuBDrYJvw3A) | [GoogleDrive](https://drive.google.com/file/d/1a2oHjcEcwXP8oUF95qiwrqzACb2YlUhn/view?usp=sharing)
  - `VisDrone2019-DET-val.zip`（0.07 GB）：[BaiduYun](https://pan.baidu.com/s/1jdK_dAxRJeF2Xi50IoML1g) | [GoogleDrive](https://drive.google.com/file/d/1bxK5zgLn0_L8x276eKkuYA_FzwCIjb59/view?usp=sharing)

本次实际下载使用 **Ultralytics 官方 GitHub Release** 托管的同名原始 VisDrone 压缩包（来源明确、非来源不明的网盘搬运版本；其 `VisDrone.yaml` 明确注明数据来源为 `https://github.com/VisDrone/VisDrone-Dataset`）：

- <https://github.com/ultralytics/yolov5/releases/download/v1.0/VisDrone2019-DET-train.zip>
- <https://github.com/ultralytics/yolov5/releases/download/v1.0/VisDrone2019-DET-val.zip>

说明：访问当天 Google Drive 直链在当前网络下返回 502，百度网盘匿名接口要求登录验证，因此采用 Ultralytics 官方 Release 归档。val 归档在官方百度网盘页面显示大小为 81,625,797 字节，Ultralytics Release 归档为 81,638,851 字节（打包差异），二者均为 VisDrone2019-DET-val 原始数据（548 张图片、548 个标注文件）。为保证可复现性，请以本文件记录的 SHA256 为准，并在训练机使用相同归档。

## 2. 访问日期

**2026-12-27**

## 3. 使用条款与许可说明

- VisDrone2019 由天津大学 AISKYEYE 团队采集与标注；官方仓库未单独附 LICENSE 文件。
- 公开数据平台（OpenDataLab `OpenDataLab/Visdrone_DET`、Ultralytics Platform `VisDroneDET`）标注其许可为 **CC BY-NC-SA 3.0**（署名—非商业性使用—相同方式共享 3.0），仅限非商业学术研究使用，不得用于商业用途。
- 使用本数据请引用：Zhu et al., *Vision Meets Drones: A Survey*, IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI), 2021, DOI: `10.1109/TPAMI.2021.3119563`。
- 不得二次分发或批量搬运原始数据。

## 4. VisDrone 压缩包文件名、大小与 SHA256

| 文件名 | 大小（字节） | SHA256 |
|---|---:|---|
| `VisDrone2019-DET-train.zip` | 1,549,875,511 | `86a77eba93137bfc16e4993860de9245b0675c0dba0d3ab98fb458699e256f84` |
| `VisDrone2019-DET-val.zip` | 81,638,851 | `abeea063037e5d20398837deb11084e652402a34ddf4f207bdf541a6f2a35ef9` |

校验命令（PowerShell）：

```powershell
Get-FileHash '<train.zip的实际路径>' -Algorithm SHA256
Get-FileHash '<val.zip的实际路径>' -Algorithm SHA256
```

## 5. `yolov8n.pt` 官方下载方式与 SHA256

Ultralytics 官方发布页（v8.3.0 与 v8.4.0 资产具有相同 SHA256）：

- <https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt>
- <https://github.com/ultralytics/assets/releases/download/v8.4.0/yolov8n.pt>

| 文件名 | 大小（字节） | SHA256 |
|---|---:|---|
| `yolov8n.pt` | 6,549,796 | `f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36` |

校验命令（PowerShell）：

```powershell
Get-FileHash '<yolov8n.pt的实际路径>' -Algorithm SHA256
```

## 6. 解压后的目录结构

将两个官方压缩包和权重放在 `data/visdrone_raw/`，`weights/yolov8n.pt` 放在 `weights/`。压缩包自带顶层目录时直接解压，使结构如下：

```text
data/
├─ README.md
├─ visdrone_raw/                       # 已忽略，不提交 Git
│  ├─ VisDrone2019-DET-train/
│  │  ├─ images/
│  │  └─ annotations/
│  ├─ VisDrone2019-DET-val/
│  │  ├─ images/
│  │  └─ annotations/
│  ├─ VisDrone2019-DET-train.zip
│  └─ VisDrone2019-DET-val.zip
└─ visdrone_yolo/                      # 已忽略，不提交 Git
   └─ seed42_4000/
      ├─ images/
      ├─ labels/
      ├─ dataset.yaml
      └─ split_manifest.csv

weights/
├─ yolov8n.pt                         # 官方预训练权重，已忽略，不提交 Git
└─ litesmall_best.pt                  # E1 演示权重，随仓库提供（约 4.66 MB）
```

原始数量核对：`VisDrone2019-DET-train` 6,471 张图片 / 6,471 个标注；`VisDrone2019-DET-val` 548 张图片 / 548 个标注。

## 7. 数据准备与校验命令

在仓库根目录执行（Python 依赖：`pytest`、`Pillow`、`PyYAML`）：

```powershell
python -m src.data.prepare_dataset `
  --raw-train 'data/visdrone_raw/VisDrone2019-DET-train' `
  --raw-val 'data/visdrone_raw/VisDrone2019-DET-val' `
  --output 'data/visdrone_yolo/seed42_4000' `
  --seed 42 `
  --target-total 4000 `
  --train-ratio 0.875

python -m src.data.validate_dataset --dataset 'data/visdrone_yolo/seed42_4000'
```

脚本按文件名 `_d_` 前缀提取序列 ID，保证同一序列不跨 train/val/test；默认从官方 train 按序列抽取约 4000 张并按约 7:1 分 train/val，官方 val 作为 test；输出 `dataset.yaml`、`split_manifest.csv` 与 `images/`、`labels/` 目录。

## 8. 不得提交 Git 的内容与演示权重说明

VisDrone 原始压缩包与解压图片/标注、`yolov8n.pt` 等官方预训练权重、转换后的 YOLO 数据集、训练输出均**不得提交到 Git**。仓库 `.gitignore` 已忽略 `data/visdrone_raw/`、`data/visdrone_yolo/`、`*.zip`、`runs/` 与 `weights/*.pt`。

为便于直接运行仓库中的推理样例，最终选定的 E1 演示权重 `weights/litesmall_best.pt` 通过 `.gitignore` 的 `!weights/litesmall_best.pt` 规则随仓库提供，文件大小 4,663,489 字节（约 4.66 MB），SHA256 为 `897896c5e9830692f9b2ca284c3c4fbca1754ab2062c4aa3c75177d3d1e80244`。该文件用于直接运行推理样例；不同机器复现训练时，应使用上述相同官方归档、相同 SHA256、相同脚本和同一种子 `42` 重建数据，并由训练流程生成新的权重文件。
