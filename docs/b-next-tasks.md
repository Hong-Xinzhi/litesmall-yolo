# B 接下来的任务说明

Task 3 已经合并到主开发分支 `codex/litesmall-yolo`，原始提交 `a062727` 已保留。

项目仓库：`https://github.com/Hong-Xinzhi/litesmall-yolo`

## 一、先同步上游代码并建立 Task 8 分支

你使用的是 Fork，先把 A 的仓库添加为 `upstream`；如果已经存在，跳过第一行：

```powershell
git remote add upstream https://github.com/Hong-Xinzhi/litesmall-yolo.git
git fetch upstream
git switch codex/litesmall-yolo
git pull --ff-only upstream codex/litesmall-yolo
git push origin codex/litesmall-yolo
git switch -c task8-results-pipeline
```

确认自己的 Git 身份仍是 B：

```powershell
git config --local --get user.name
git config --local --get user.email
```

## 二、Task 8：结果汇总与图表生成

安装测试依赖：

```powershell
pip install pytest pandas matplotlib
```

阅读仓库中的实施计划：

```text
docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md
```

只执行 **Task 8: 实验编排、结果汇总和图表生成** 中属于 B 的部分：

- 创建 `tests/test_results_pipeline.py`
- 创建 `src/aggregate_results.py`
- 创建 `src/plot_results.py`

不要创建或修改 `src/run_experiments.py`，它由 A 负责；也不要修改 A 已完成的模型、训练、评估和推理代码。

运行测试：

```powershell
python -m pytest tests/test_results_pipeline.py -q
```

预期：`1 passed`。

提交、推送并发起 PR：

```powershell
git add src/aggregate_results.py src/plot_results.py tests/test_results_pipeline.py
git commit -m "feat: aggregate and plot experiment results"
git push -u origin task8-results-pipeline
```

PR 目标分支选择：

```text
Hong-Xinzhi/litesmall-yolo : codex/litesmall-yolo
```

## 三、后续数据下载与校验

等 A 分配或确认数据任务后：

- 从 VisDrone 官方渠道获取 `VisDrone2019-DET-train.zip` 和 `VisDrone2019-DET-val.zip`。
- 从 Ultralytics 官方渠道获取 `yolov8n.pt`。
- 将下载地址、访问日期、使用条款、压缩包名和 SHA256 写入 `data/README.md`。
- 使用 Task 3 脚本验证数据转换、序列划分和统计。
- 不把 VisDrone 图片提交到 Git。
- 向 A 提供 SHA256、划分参数和校验结果，A 在训练机用同一官方归档、同一脚本和同一种子重建数据。

## 四、最终完整复现

等 A 完成训练、实验结果和 README 后：

1. 同步 `upstream/codex/litesmall-yolo`，建立独立复现分支。
2. 在干净虚拟环境中按 README 安装依赖。
3. 至少完整复现最终模型或 E0 一组实验：
   - 数据准备或校验；
   - 训练；
   - 测试集评估；
   - 指标与报告对照。
4. 将真实过程写入 `docs/reproducibility.md`：
   - 参数量、GFLOPs、模型大小应一致；
   - `mAP50`、`mAP50-95` 应在报告值 ±0.5 个百分点内；
   - FPS 只与同一 GPU 和相同测试条件的数值比较。
5. 完成隐私检查与未登录状态下的公开仓库访问检查。

不能用样例推理代替完整复现，也不能复制 A 的结果冒充 B 的复现。

## 五、文献与报告校对

- 负责相关工作与文献综述材料。
- 等 A 完成报告初稿后，检查逻辑、参考文献、格式和图表编号。
- 不代替 A 写最终报告主体。

## 六、AI 使用说明补充

你在 Task 3 使用了 WorkBuddy，需要如实提供给 A：

- WorkBuddy 的具体模型或版本；
- 使用的原始提示词；
- WorkBuddy 的回复摘要或真实界面截图；
- 哪些代码、测试和 PR 内容由 AI 生成；
- 你独立检查、运行测试和修改了哪些内容；
- 使用中遇到的问题和修正。

后续如果继续使用 WorkBuddy、ChatGPT、Codex 或其他大模型，也要按相同要求记录。AI 使用情况必须写入报告第八章，不能只记录 A 使用的 Codex。

## 七、协作要求

- 只在自己的分支提交，通过 PR 交付。
- 提交前运行对应 pytest。
- 只修改当前任务约定的文件，避免改到 A 正在维护的代码。
- 提交使用 B 自己的 Git 用户名和邮箱。
- 每次 PR 完成后，把 PR 链接发给 A 审查。
