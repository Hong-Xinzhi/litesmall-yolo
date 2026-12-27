# B 的 Task 9 数据准备任务

Task 3 和 Task 8 已合并，A 已完成训练、评估、推理和实验编排代码。B 的下一步是负责 VisDrone 官方数据来源、校验值、`data/README.md` 和真实数据准备验证。

## 一、同步上游并建立分支

```powershell
git fetch upstream
git switch codex/litesmall-yolo
git pull --ff-only upstream codex/litesmall-yolo
git push origin codex/litesmall-yolo
git switch -c task9-data-docs
```

确认当前提交包含 A 的 `15024df` 和 `94a2cde`。

## 二、获取官方数据

使用 VisDrone 官方仓库中的下载说明：

```text
https://github.com/VisDrone/VisDrone-Dataset
```

需要获取：

- `VisDrone2019-DET-train.zip`
- `VisDrone2019-DET-val.zip`
- Ultralytics 官方 `yolov8n.pt`

要求：

- 不使用来源不明的网盘搬运版本；
- 记录实际下载 URL、访问日期和数据集使用条款；
- 原始压缩包和 `yolov8n.pt` 不提交到 Git。

## 三、计算 SHA256

在 PowerShell 中执行：

```powershell
Get-FileHash '<train.zip的实际路径>' -Algorithm SHA256
Get-FileHash '<val.zip的实际路径>' -Algorithm SHA256
Get-FileHash '<yolov8n.pt的实际路径>' -Algorithm SHA256
```

保留三个完整 SHA256 值。

## 四、创建 data/README.md

在仓库根目录创建 `data/README.md`，必须写明：

1. 数据集名称和官方下载地址；
2. 访问日期；
3. 使用条款或许可说明；
4. 两个 VisDrone 压缩包的文件名、大小和 SHA256；
5. `yolov8n.pt` 的官方下载方式和 SHA256；
6. 解压后的目录结构：

```text
raw/
├─ VisDrone2019-DET-train/
│  ├─ images/
│  └─ annotations/
└─ VisDrone2019-DET-val/
   ├─ images/
   └─ annotations/
```

7. 数据准备和校验命令；
8. 说明 VisDrone 数据、权重和训练输出不得提交 Git。

## 五、在真实 VisDrone 数据上验证

在 B 自己的电脑上运行：

```powershell
python -m src.data.prepare_dataset `
  --raw-train '<VisDrone2019-DET-train目录>' `
  --raw-val '<VisDrone2019-DET-val目录>' `
  --output '<新的输出目录>' `
  --seed 42 `
  --target-total 4000 `
  --train-ratio 0.875
```

然后运行：

```powershell
python -m src.data.validate_dataset --dataset '<新的输出目录>'
```

需要记录并反馈：

- train、val、test 实际图片数；
- 实际使用到的序列数量和最大序列长度；
- train、val、test 是否序列互不相交；
- 保留目标框数量；
- 跳过的忽略区域、忽略类别和非法标注数量；
- 是否出现文件名无法解析序列 ID、标注缺失或类别异常。

输出目录不要再次覆盖，也不要提交到 Git。

如果 B 的 Python 不是 3.12，只为本次数据脚本至少安装：

```powershell
pip install pytest Pillow PyYAML
```

## 六、提交和发起 PR

只提交数据说明文件：

```powershell
git add data/README.md
git commit -m "docs: document VisDrone data sources and checksums"
git push -u origin task9-data-docs
```

在 GitHub 发起 PR，目标分支：

```text
Hong-Xinzhi/litesmall-yolo : codex/litesmall-yolo
```

不要把 `.zip`、`images/`、`annotations/`、`weights/` 或 `.pt` 权重加入提交。

## 七、反馈给 A

PR 创建后，把以下内容发给 A：

- PR 链接；
- `data/README.md` 中记录的三个 SHA256；
- train、val、test 实际图片数；
- `prepare_dataset` 和 `validate_dataset` 的完整输出；
- B 实际使用的 Python 版本和依赖版本。

A 会在 RTX 5060 训练机上使用相同官方归档、相同 SHA256、相同脚本和相同种子重建数据，再执行模型预检和训练。

## 八、WorkBuddy 使用记录

如果本次继续使用 WorkBuddy 或其他大模型：

- 记录工具名、模型版本和原始提示词；
- 保存真实界面截图；
- 说明哪些内容由 AI 生成，哪些内容由 B 核查、下载和执行；
- 将记录提供给 A，写入报告第八章。

不得把 AI 生成或执行的内容写成 B 独立完成。
