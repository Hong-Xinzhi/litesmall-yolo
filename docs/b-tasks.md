# B 的任务说明

项目仓库：`https://github.com/Hong-Xinzhi/litesmall-yolo`

当前开发分支：`codex/litesmall-yolo`

你使用自己的电脑和自己的 Git 身份工作，不修改 A 已完成的模型、训练、评估和推理代码。所有任务通过独立分支和 Pull Request 交付。

## 一、立即任务：Task 3 数据准备与校验

### 1. 克隆仓库并建立分支

```powershell
git clone --branch codex/litesmall-yolo https://github.com/Hong-Xinzhi/litesmall-yolo.git
Set-Location litesmall-yolo
git switch -c task3-visdrone-dataset
git config user.name "B的Git用户名"
git config user.email "B的Git邮箱"
```

如果 A 已推送新提交，先同步：

```powershell
git fetch origin
git rebase origin/codex/litesmall-yolo
```

### 2. 准备 Python 环境

要求 Python 3.12。Task 3 暂时只需要：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pytest Pillow PyYAML
```

完整环境在最终复现时再按仓库根目录 `requirements.txt` 安装。

### 3. 按实施计划执行 Task 3

阅读仓库中的：

```text
docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md
```

只执行 **Task 3: 按序列划分、准备 YOLO 数据集并校验** 的 Step 1–5：

1. 先创建 `tests/test_dataset_preparation.py`，运行到失败。
2. 实现 `src/data/prepare_dataset.py`：
   - 从文件名 `_d_` 前缀提取 VisDrone 序列 ID；
   - 同一序列不能跨 train/val/test；
   - 默认种子 42，从官方 train 抽约 4000 张，按约 7:1 分 train/val；
   - 官方 val 作为 test；
   - 输出 `dataset.yaml`、`split_manifest.csv`、YOLO 图片和标签目录。
3. 实现 `src/data/validate_dataset.py`：
   - 检查图片、标签、类别 ID 和坐标范围；
   - 检查 train/val/test 序列互不相交。
4. 运行测试：

```powershell
python -m pytest tests/test_dataset_preparation.py -q
```

预期：`2 passed`。

5. 提交并推送：

```powershell
git add src/data/prepare_dataset.py src/data/validate_dataset.py tests/test_dataset_preparation.py
git commit -m "feat: prepare sequence-grouped VisDrone dataset"
git push -u origin task3-visdrone-dataset
```

6. 在 GitHub 发起 Pull Request：
   - 源分支：`task3-visdrone-dataset`
   - 目标分支：`codex/litesmall-yolo`

Task 2 已提供 `sequence_id`、`parse_annotation`、`format_yolo_box`、`CLASS_NAMES`，直接复用，不要修改它们。

## 二、Task 3 合并后：Task 8 结果汇总与绘图部分

如果你使用的是自己的 Fork，先把上游 A 的仓库添加为 `upstream`（只需执行一次）：

```powershell
git remote add upstream https://github.com/Hong-Xinzhi/litesmall-yolo.git
```

同步主开发分支并新建自己的分支：

```powershell
git fetch upstream
git switch codex/litesmall-yolo
git pull --ff-only upstream codex/litesmall-yolo
git push origin codex/litesmall-yolo
git switch -c task8-results-pipeline
```

安装测试需要的额外依赖：

```powershell
pip install pandas matplotlib
```

阅读实施计划中的 **Task 8: 实验编排、结果汇总和图表生成**，只负责：

- `tests/test_results_pipeline.py`
- `src/aggregate_results.py`
- `src/plot_results.py`

不要实现 `src/run_experiments.py`，它由 A 负责。运行：

```powershell
python -m pytest tests/test_results_pipeline.py -q
```

预期：`1 passed`。提交、推送并发起第二个 Pull Request。

## 三、数据下载与校验

负责部分：

- 从 VisDrone 官方渠道获取 `VisDrone2019-DET-train.zip` 和 `VisDrone2019-DET-val.zip`。
- 从 Ultralytics 官方渠道获取 `yolov8n.pt`。
- 将下载地址、访问日期、使用条款、压缩包名称和 SHA256 写入 `data/README.md`。
- 在自己的电脑上使用 Task 3 脚本验证数据转换、序列划分和统计。
- 数据集不提交 Git；向 A 提供 `data/README.md`、SHA256、划分参数和划分校验结果。A 使用同一官方归档、同一脚本和同一种子重建数据。

## 四、最终复现与验收

等 A 完成训练并更新 README 后，在干净虚拟环境中按 README 完整复现至少一组实验，优先选择最终模型 E1 或 E3：

- 覆盖数据准备或校验、训练、测试集评估和结果对照，不能只做样例推理。
- 参数量、GFLOPs、模型大小应与报告一致。
- `mAP50`、`mAP50-95` 应在报告值 ±0.5 个百分点内。
- 将真实过程写入 `docs/reproducibility.md`，不要复制 A 的结果冒充复现。
- 完成隐私检查和未登录状态的公开仓库访问检查。

## 五、文献与报告校对

- 负责相关工作与文献综述材料。
- 等 A 完成报告初稿后，校对逻辑、参考文献、格式和图表编号。
- 不代替 A 写最终报告主体。

## 六、职责占比

| 工作 | 占比 |
|---|---:|
| 文献与相关工作 | 7% |
| 数据下载、标注检查与校验 | 7% |
| 统计与整理脚本 | 8% |
| 图表与检测对比图 | 7% |
| 干净环境完整复现 | 8% |
| 报告校对与参考文献检查 | 3% |
| **合计** | **40%** |

## 七、提交要求

- 只提交 B 自己的分支，不直接推送或改写 `codex/litesmall-yolo`。
- 每个任务使用 B 自己的 Git 用户名和邮箱提交。
- 提交前运行对应 pytest，确认通过。
- 修改范围只覆盖本任务文件，避免改到 A 正在维护的模型、训练、评估和推理代码。
