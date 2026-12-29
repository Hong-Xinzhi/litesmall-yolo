# 大模型使用过程记录

## 使用说明

- 项目：基于改进 YOLOv8n 的无人机交通小目标轻量化检测
- 使用者：A（项目负责人）
- 开始日期：2026-12-15（Asia/Shanghai）
- 记录范围：本项目实际使用的全部大模型工具；新增工具必须在首次使用当轮登记。
- 交互记录范围：A 与各实际使用工具在本项目中的需求讨论、方案设计、代码、文档、评审和实验过程。
- 记录原则：本文件只记录实际发生的交互和决策，不把大模型生成内容写成组员独立完成；报告第八章的最终占比和表述须由组员根据实际工作核实。
- 隐私说明：提交到公开仓库前，应删除姓名、本机路径、账号、密钥和其他个人信息。
- 最终仓库清理说明：为精简公开仓库，B 的任务交接文档（`b-tasks.md`、`b-next-tasks.md`、`b-task9-data.md`、`b-task10-repro.md`）、`docs/superpowers/` 和 `docs/report/` 已从当前工作树删除；课程报告 Word/PDF 已移至仓库外“人工智能小组作业_提交材料”目录单独提交。下文保留这些文件名作为历史过程记录。

## 大模型工具清单

| 工具名称 | 首次登记 | 已知用途 | 模型或版本 | 待补充材料 |
|---|---|---|---|---|
| Codex 桌面助手 | 2026-12-15 | 需求澄清、方案设计、设计评审整理，以及后续代码/调试/文档辅助 | 会话声明基于 GPT-5 | 如条件允许，保存真实交互截图到 `docs/ai-usage/screenshots/`；不伪造截图 |
| WorkBuddy | 2026-12-15 | A 粘贴的设计评审建议；B 用于 Task 3、Task 8 的代码/测试生成、测试执行和 commit/PR 操作 | Tencent Hunyuan Hy，快速模式 | 不再要求 B 提供界面截图；保留原始提示词与文字交接记录（Task 3/Task 8 交接文档已从最终仓库清理）；不要记录 PAT 明文 |

如果后续实际使用 ChatGPT、豆包、文心一言、Claude 或其他大模型，也必须在此表登记，不得只记录 Codex 或 WorkBuddy。

## B 使用 WorkBuddy 的事实（供报告第八章）

以下事实由 B 提供，按报告第八章四项归类：

### ① 工具与模型

- 工具：WorkBuddy
- 模型：Tencent Hunyuan Hy
- 模式：快速模式

### ② 环节、用途与原始提示词

- B 将 `b-tasks(1).md` 和「请继续执行任务」交给 WorkBuddy，完成 Task 3 的代码、测试、commit 和 PR 操作。
- B 将后续任务交接文档交给 WorkBuddy，完成 Task 8 的代码、测试、commit 和 PR 操作（该交接文档最终已从仓库清理）。
- Task 3 与 Task 8 共 6 个代码/测试文件由 WorkBuddy 按仓库实施计划生成：
  - Task 3：`tests/test_dataset_preparation.py`、`src/data/prepare_dataset.py`、`src/data/validate_dataset.py`
  - Task 8：`tests/test_results_pipeline.py`、`src/aggregate_results.py`、`src/plot_results.py`
- 测试执行、commit 内容与 PR 内容由 WorkBuddy 生成并执行。
- B 负责提供 GitHub 身份、访问 Token 和协作决策。
- 具体 PAT 明文不写入日志、报告或仓库；建议任务完成后撤销或轮换。

### ③ 辅助占比与作用

- 在 Task 3 和 Task 8 的代码实现、测试文件、提交和 PR 操作环节，主要工作由 WorkBuddy 生成并执行。
- B 提供 GitHub 身份、Token 和协作决策，负责推动 AI 完成分支、提交与 PR 流程。
- 最终报告中的“大模型辅助占比”必须结合 A、B 的全部任务和项目整体工作量估算，不能把 Task 3/8 写成 B 独立手写，也不能在未统计前编造固定百分比。

### ④ 优势与遇到的问题

WorkBuddy 的优势：

- 能依据仓库计划和交接 Markdown 连续生成代码、测试；
- 能运行测试并生成规范 commit 与 PR；
- 能根据错误反馈调整实现。

遇到的问题与修正：

1. B 本机代理拦截 `github.com` 的 Git smart HTTP，返回 502；改用 codeload 归档下载和 GitHub API 完成同步与 PR 操作。
2. B 的 GitHub 账号对 `Hong-Xinzhi/litesmall-yolo` 没有协作者写权限；改为先 Fork，再从 Fork 发起 PR。
3. B 初次误把账号密码当作 Token；随后被引导获取 GitHub Personal Access Token 完成认证。
4. B 本机为 Python 3.13.12，与项目计划固定的 Python 3.12 不同；复现阶段必须按 README 和 `requirements.txt` 建立一致的 Python 3.12 环境。

B 的 WorkBuddy 界面截图不再作为交付要求；Task 3、Task 8 的使用事实以 B 的文字交接、原始提示词、commit 和 PR 记录留痕。

## 交互记录

| 序号 | 日期 | 阶段 | 用户请求或约束 | 大模型的工作与输出 | 用户确认或形成的决定 | 涉及文件 |
|---:|---|---|---|---|---|---|
| 1 | 2026-12-15 | 需求澄清 | 希望完成“轻量化目标检测模型的设计与应用”。 | 检查工作区，确认当时没有项目文件；建议先收敛应用场景、模型路线和交付范围。 | 进入需求讨论。 | 无 |
| 2 | 2026-12-15 | 需求澄清 | 明确要“YOLO 系列轻量化改进 + 某个具体场景应用”。 | 建议按数据可得性、场景痛点和两周/硬件条件选择场景，并列出安全帽、交通、工业缺陷等方向。 | 方向确定为 YOLO 轻量化改进加具体应用。 | 无 |
| 3 | 2026-12-15 | 数据调研 | 询问 A（安全帽）和 B（交通）场景的数据来源。 | 给出 Hard Hat Workers、SHWD、VisDrone、BDD100K、UA-DETRAC、COCO 等来源及注意事项，推荐小目标/交通方向优先考虑 VisDrone。 | 后续选择交通小目标方向。 | 无 |
| 4 | 2026-12-15 | 场景选择 | 选择“B”，结合上下文确定为 VisDrone 小目标研究路线。 | 将项目方向暂定为“交通场景 + VisDrone 小目标检测 + YOLO 轻量化改进”。 | 场景和数据方向确定为 VisDrone 交通小目标检测。 | 无 |
| 5 | 2026-12-15 | 硬件检查 | 说明只能使用自己的联想 R9000P。 | 只读检查本机硬件：RTX 5060 Laptop GPU、约 8 GB 显存；D 盘可用约 65 GB；PATH 中暂未检测到 Python。建议环境和数据放在 D 盘，并提醒选择支持新显卡的 PyTorch/CUDA 版本。 | 接受在本机训练，优先使用 `n/s` 规模模型，控制输入尺寸与实验规模。 | 无 |
| 6 | 2026-12-15 | 时间约束 | 预期完成周期为两周。 | 将范围收敛为一个基线、一个轻量化改进、一个应用 Demo 和小规模对比实验；避免同时做剪枝、蒸馏、量化和复杂前端。 | 以两周为项目周期。 | 无 |
| 7 | 2026-12-15 | 作业要求 | 上传两张课程提交要求截图。 | 从截图中提取交付要求：Word/PDF 报告不少于 3000 字；公开代码仓库；完整 README、依赖、运行说明、目录结构、结果样例；可复现；不得直接搬运；第八章如实记录大模型使用情况。 | 确定最终交付包括课程报告、公开代码仓库和可复现实验；暂不做复杂 Web 前端。 | 截图暂存于系统临时目录，尚未归档到项目 |
| 8 | 2026-12-15 | 分工 | 小组两人，A 为本人，最初要求 A 贡献不低于 65%。 | 调整工作范围并建议由 A 负责核心模型、数据和实验，B 负责文献、可视化和复现支撑。 | 贡献目标最初设为 A ≥ 65%。 | 无 |
| 9 | 2026-12-15 | 分工调整 | 将 A 的占比调整为 60%，并明确最终报告和 README 都由 A 完成。 | 重新分配为 A 60%、B 40%，把数据检查、辅助脚本、可视化和独立复现检查交给 B，避免比例与报告作者不一致。 | 采用 A 60%、B 40%；A 负责最终报告和 README。 | 无 |
| 10 | 2026-12-15 | 成员能力确认 | 说明 B 有 Python 基础，能独立运行脚本、整理数据和画图。 | 确认 B 可以承担约 40% 的数据、脚本、图表与复现验证工作。 | 按 A 60%、B 40% 分工继续推进。 | 无 |
| 11 | 2026-12-15 | 总体设计 | 确认总体技术方案。 | 提出 YOLOv8n 基线、LiteC2f、轻量 P2 小目标分支、四组消融、VisDrone 官方 train/val、命令行图片/视频推理与逐类别计数 CSV；明确暂不做的功能和风险。 | 用户确认总体设计。 | 无 |
| 12 | 2026-12-15 | 实验设计 | 确认数据划分、训练设置和实验判定规则。 | 给出 4000 张训练子集的固定划分、官方验证集作为测试集、四个实验、统一训练参数、精度/轻量化/速度指标和避免 OOM 的预检查要求。 | 用户确认数据与实验设计。 | 无 |
| 13 | 2026-12-15 | 过程留存 | 要求记录 A 使用大模型的全部过程，为报告第八章的 AI 使用说明做准备。 | 创建本记录文件，按时间沉淀需求、建议、批准决定、文件变更和未验证事项；后续继续追加。 | 启用持续记录。 | `docs/ai-usage-log.md` |
| 14 | 2026-12-15 | 工程设计 | 确认工程结构、应用输出与验证方式。 | 提出最小仓库结构、命令行图片/视频推理与计数输出、错误处理边界、基础测试、公开仓库和独立复现要求。 | 用户确认工程设计。 | 无 |
| 15 | 2026-12-15 | 设计定稿 | 三部分设计均已确认，要求形成可供后续实现和验收使用的正式文档。 | 汇总范围、成功标准、模型、数据、训练、评价、应用、工程、测试、分工、两周排期和课程提交要求，形成设计文档；不编写模型代码、不下载数据、不启动训练。 | 设计文档作为后续计划与实现依据，实施前仍需单独确认。 | `docs/superpowers/specs/2026-12-15-litesmall-yolo-design.md` |
| 16 | 2026-12-15 | 设计评审与修订 | A 粘贴 WorkBuddy 的 11 条评审建议，要求核对并修正课程合规性、可复现性和技术可行性问题。 | 放大检查课程原始截图，确认命名格式在原图中为 `组长姓名--报告名`（双横线），没有接受 WorkBuddy 的单横线判断；接受其余有效建议并修订设计文档，包括 AI 工具全量登记及第八章四要素映射、实际截图保存位置、报告仓库链接与 public 检查、README 五节、B 完整复现一组、数据校验和放置说明、课程模板入库、P2 通道约束与 E1 回退、VisDrone 按序列分组、LiteC2f 替换全部 8 个 C2f 中 Bottleneck 的两个 3×3 卷积、增加 D9 缓冲日。 | 保留双横线压缩包命名，等待教师最新书面通知再调整；设计文档按有效评审项更新；WorkBuddy 纳入大模型工具清单。 | `docs/superpowers/specs/2026-12-15-litesmall-yolo-design.md`, `docs/ai-usage-log.md` |
| 17 | 2026-12-15 | 实施规划 | 确认修订后的设计文档。 | 读取 writing-plans 方法；复核本机显卡驱动、CUDA UMD 13.4、无 Python 且无 winget；编写 10 个测试先行的实施任务，覆盖环境、数据转换与按序列划分、LiteC2f、P2 回退、训练评测、推理计数、实验汇总、真实训练、B 完整复现和课程提交检查。未安装软件、未下载数据、未编写项目代码。 | 实施计划待确认后选择执行方式；用户尚未授权安装 Python 或下载外部数据。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 18 | 2026-12-15 | 实施计划修订 | 要求在每个步骤后标明由谁实现。 | 检查计划中的 65 个步骤，为每一步增加“实现人”字段：49 步为 A、14 步为 B、2 步由 A/B 联合执行；并在计划中说明步骤数量不等于贡献比例，最终仍按 A 60%、B 40% 与工作证据统计。 | 步骤级分工作为后续执行与留痕依据。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 19 | 2026-12-15 | 执行方式调整 | 先选择内联执行，随后改为由 A 手动执行。 | 已读取 executing-plans 与 using-git-worktrees 方法并检查当前仍位于 `master`；在请求创建隔离 worktree 父目录时被用户中止，未创建目录、分支或 worktree，也未运行安装、代码或测试命令。随后按用户要求改为只提供逐步指导，由 A 在本机手动执行并反馈结果。 | 采用手动执行模式；Codex 不代为创建 worktree、安装环境或执行训练。 | `docs/ai-usage-log.md` |
| 20 | 2026-12-15 | 手动执行排错 | A 在 PowerShell 中执行 `git switch -c codex/litesmall-yolo`，终端报错 `not a git repository`。 | 根据截图判断当前目录是 `C:\Users\洪新志`，不是项目仓库目录；指导 A 先用 `Set-Location -LiteralPath` 进入项目根目录，再查看分支状态并创建 `codex/litesmall-yolo` 分支。 | 待 A 切换正确目录后重新执行；未修改代码或环境。 | `docs/ai-usage-log.md` |
| 21 | 2026-12-15 | 手动执行指导 | A 请求继续下一步。 | 指导 A 执行 Task 1 Step 1：下载并校验官方 Python 3.12.10 Windows 安装包，静默安装 Python，重新打开 PowerShell 后创建 `D:\AI\venvs\litesmall-yolo` 虚拟环境，并升级 pip/setuptools/wheel。未代为下载或安装。 | 待 A 手动执行并反馈版本输出；若下载、签名校验或安装失败则暂停后续步骤。 | `docs/ai-usage-log.md` |
| 22 | 2026-12-15 | 环境安装确认 | A 贴出 Python 安装器截图并询问如何选择。 | 从窗口标题识别为 Python 3.15.0，而非计划固定的 3.12.10；建议取消该安装器，使用明确的 3.12.10 安装包，并在 GUI 安装时勾选 `Add python.exe to PATH`。未代操作或安装。 | 保持 Python 3.12 版本约束；待确认正确版本后再继续创建虚拟环境。 | `docs/ai-usage-log.md` |
| 23 | 2026-12-15 | 安装拦截排查 | A 反馈联想应用商店持续弹窗并导致 Python 安装无法完成，附 PowerShell 截图。 | 识别弹窗为联想应用商店的安装推荐拦截；截图中 `Start-Process` 被重复执行，可能触发多个安装进程或提示。建议不要点击“去安装”，先点“忽略”，检查 Python 3.12 是否已安装；若未安装，退出/关闭联想应用商店提示后只运行一次 `/passive` 安装器，或改用图形界面安装并勾选 Add to PATH。未代操作。 | 待 A 反馈 `py -3.12 --version` 与安装路径检查结果；不采用联想应用商店版本以免偏离 3.12.10 固定版本。 | `docs/ai-usage-log.md` |
| 24 | 2026-12-15 | 环境安装完成 | A 反馈 Python 已安装完成。 | 进入 Task 1 Step 1 剩余部分：指导 A 创建 `D:\AI\venvs\litesmall-yolo` 虚拟环境，用虚拟环境内 Python 验证版本，并升级 pip、setuptools、wheel。未代执行安装。 | 待 A 反馈虚拟环境 Python 与 pip 版本；确认后再进入 Task 1 Step 2 的 CUDA 版 PyTorch 安装。 | `docs/ai-usage-log.md` |
| 25 | 2026-12-15 | 虚拟环境验证 | A 贴出 PowerShell 截图，显示虚拟环境创建和 pip 升级完成。 | 从截图确认 Python 3.12.10、虚拟环境路径 `D:\AI\venvs\litesmall-yolo`、pip 26.3.1 正常；下一步指导安装 CUDA 版 PyTorch 与项目依赖，并验证 GPU 张量计算和导入。未代执行安装。 | 进入 Task 1 Step 2；若 CUDA 版 PyTorch 安装失败不得回退到 CPU 版。 | `docs/ai-usage-log.md` |
| 26 | 2026-12-15 | 下载等待期说明 | A 在 PyTorch 下载阶段询问接下来要做什么。 | 梳理安装验证后的立即步骤与 Task 1–3 后续顺序：先跑 GPU/依赖验证，再建立测试骨架和依赖锁定；之后由 A 实现标注解析，由 B 实现按序列划分、数据准备和校验；提醒下载期间不要并行改项目文件。未执行任何安装或代码操作。 | 等 Task 1 Step 2 安装验证输出后再继续 Step 3。 | `docs/ai-usage-log.md` |
| 27 | 2026-12-15 | CUDA 与依赖验证完成 | A 贴出安装与验证结果截图。 | 确认 torch 2.11.0+cu128、CUDA 12.8、RTX 5060 GPU 张量运算成功，安装包中包含 ultralytics 8.4.253、pytest 9.2.0、PyYAML、pandas、matplotlib、thop 等；下一步进入 Task 1 Step 3–4，先创建 `tests/test_environment.py` 并运行到预期失败。未代创建文件或执行测试。 | Task 1 Step 2 通过；等待 A 返回失败测试输出后再创建项目骨架。 | `docs/ai-usage-log.md` |
| 28 | 2026-12-15 | 手动执行排错 | A 在 PowerShell 输入 `tests\test_environment.py`，终端报“无法加载模块 tests”。 | 判断 PowerShell 将 Python 文件路径当成命令执行，而不是调用 Python/pytest；指导 A 先确认文件存在，再用虚拟环境中的 `$Py -m pytest tests/test_environment.py -q` 运行，预期出现 `ModuleNotFoundError: No module named 'src'`。未代执行。 | 待 A 返回正确 pytest 失败输出后再进入 Task 1 Step 5。 | `docs/ai-usage-log.md` |
| 29 | 2026-12-15 | 测试文件缺失排查 | A 贴出 `Test-Path` 返回 `False` 的截图。 | 确认 `tests\test_environment.py` 尚未创建，因此先指导 A 创建 `tests` 目录和测试文件，再用 pytest 运行以验证预期的 `No module named 'src'` 失败。未代创建文件。 | 待 A 实际创建测试文件并返回 pytest 失败输出后再进入 Step 5。 | `docs/ai-usage-log.md` |
| 30 | 2026-12-15 | 文件创建指导 | A 再次贴出文件不存在的截图，终端中没有创建文件命令的执行记录。 | 判断多行创建命令没有实际执行；改为给出两条单行 PowerShell 命令，使用 `New-Item` 创建目录、`Set-Content` 写入并转义换行，再用 `Get-Content` 和 pytest 验证。未代创建文件。 | 待 A 实际执行创建命令并返回 pytest 的预期失败输出。 | `docs/ai-usage-log.md` |
| 31 | 2026-12-15 | 测试文件创建完成 | A 贴出执行创建命令后的截图。 | 确认 `tests/test_environment.py` 已写入、`Test-Path` 为 True，内容与 Step 3 一致；下一步运行 `pytest tests/test_environment.py -q` 验证预期失败。未代运行测试。 | 等待 pytest 预期失败输出；通过后进入 Step 5 创建项目骨架。 | `docs/ai-usage-log.md` |
| 32 | 2026-12-15 | 测试先行失败确认 | A 贴出 pytest 输出截图。 | 确认测试按预期失败：`ModuleNotFoundError: No module named 'src'`，1 failed；下一步指导 A 创建 `src/__init__.py`、`pyproject.toml`、`.gitignore`，再运行 pytest 验证通过。未代创建文件。 | Step 3–4 通过；进入 Task 1 Step 5–6。 | `docs/ai-usage-log.md` |
| 33 | 2026-12-15 | TOML 解析排错 | A 贴出 `pyproject.toml: Invalid statement (at line 1, column 1)` 的 pytest 报错。 | 只读检查 `Format-Hex` 确认文件开头为 `EF BB BF`，根因是 Windows PowerShell 5.1 的 `Set-Content -Encoding UTF8` 写入 UTF-8 BOM；指导 A 用 `-Encoding ASCII` 无 BOM 重写三个纯 ASCII 文件，再运行 pytest 验证。未代修改文件。 | 待 A 重写后反馈 pytest 输出；不通过修改测试或跳过 TOML 规避根因。 | `docs/ai-usage-log.md` |
| 34 | 2026-12-15 | 项目骨架验证完成 | A 贴出无 BOM 校验与 pytest 通过截图。 | 确认 `pyproject.toml` 起始字节为 `5B 74...`，pytest 显示测试通过；下一步指导 A 读取虚拟环境中 10 个顶层依赖的精确版本并写入 `requirements.txt`。未代创建依赖文件或提交 Git。 | Task 1 Step 5–6 通过；进入 Step 7。 | `docs/ai-usage-log.md` |
| 35 | 2026-12-15 | 依赖版本锁定 | A 贴出 `requirements.txt` 与 Git 状态截图。 | 确认 10 个依赖已锁定为精确版本，包括 torch 2.11.0+cu128、torchvision 0.26.0+cu128、ultralytics 8.4.253、pytest 9.2.0 等；下一步指导 A 配置自己的本地 Git 用户名/邮箱，提交 Task 1 文件，并单独提交 AI 使用记录。未代配置或提交。 | 进入 Task 1 Step 8；等待 A 完成提交并反馈 Git 日志。 | `docs/ai-usage-log.md` |
| 36 | 2026-12-15 | Git 身份说明 | A 询问如何查看 Git 用户名和邮箱。 | 说明已有全局/本地配置可用 `git config --get` 查看，无输出表示未配置；提交身份应使用 A 自己 GitHub/Gitee 账号对应的名称和邮箱，优先用平台 noreply 邮箱保护隐私，不应借用他人的身份。未代查询账号或配置。 | 待 A 提供/设置自己的本地 Git 身份后继续 Step 8 提交。 | `docs/ai-usage-log.md` |
| 37 | 2026-12-15 | Git 配置检查 | A 贴出 `git config --list --show-origin` 截图。 | 确认当前只有系统 Git/LFS 和本地仓库默认配置，没有 `user.name` 或 `user.email`；指导 A 用 `git config user.name/user.email` 设置自己的真实/平台身份，并复查后再提交。未代设置。 | 待 A 设置本地身份并反馈复查结果后继续 Task 1 Step 8 提交。 | `docs/ai-usage-log.md` |
| 38 | 2026-12-15 | Git 身份设置完成 | A 贴出设置和复查本地 `user.name`、`user.email` 成功的截图。 | 确认本地 Git 身份已配置；提醒公开仓库会显示提交邮箱，若不愿公开当前学校邮箱，应在首次提交前改用 GitHub/Gitee 隐私邮箱或 noreply 邮箱。未代提交或修改邮箱。 | 等待 A 确认是否保留当前邮箱后执行 Task 1 Step 8 的两个提交。 | `docs/ai-usage-log.md` |
| 39 | 2026-12-15 | 隐私邮箱查询说明 | A 询问如何查看 GitHub/Gitee 的隐私邮箱。 | 指导 A 在 GitHub 的 Settings → Emails 启用并复制 `noreply` 地址；Gitee 在设置中的邮箱管理页面查看是否提供隐私/匿名邮箱，若未提供则使用专用低敏感邮箱。提醒不要猜测平台邮箱格式，查到后再用 `git config user.email` 覆盖。未代登录或查询账号。 | 待 A 获取平台隐私邮箱后更新本地配置，再继续 Task 1 Step 8 提交。 | `docs/ai-usage-log.md` |
| 40 | 2026-12-15 | Git 隐私邮箱完成 | A 贴出将本地 `user.email` 改为 GitHub `noreply` 地址并复查成功的截图。 | 确认本地提交邮箱已从学校邮箱换成 GitHub 隐私邮箱，格式符合 `数字ID+用户名@users.noreply.github.com`；下一步指导 A 提交 Task 1 代码文件并单独提交 AI 使用记录。未代提交。 | 进入 Task 1 Step 8 提交；等待 A 反馈 Git 日志。 | `docs/ai-usage-log.md` |
| 41 | 2026-12-15 | Task 1 完成 | A 贴出提交与工作区状态截图。 | 确认 Task 1 生成两个提交 `28d6ba4`（环境和测试骨架）和 `6bbdd34`（AI 使用记录），分支为 `codex/litesmall-yolo` 且工作区干净；下一步进入 Task 2 Step 1，先创建 `tests/test_visdrone.py` 并运行到预期失败。未代创建测试或执行命令。 | Task 1 完成；开始 Task 2 Step 1。 | `docs/ai-usage-log.md` |
| 42 | 2026-12-15 | 实施计划自检修正 | 在提供 Task 2 失败测试前重新核对样例与实现计数规则。 | 发现样例同时含类别 0 和类别 11，二者都会增加 `skipped_ignored_category`，原测试断言为 1 与实现不一致；将计划测试断言修正为 2。未执行代码或测试。 | Task 2 测试按修正后的计数 2 执行。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 43 | 2026-12-15 | 测试文件保存排查 | A 贴出 pytest 无输出截图。 | 只读检查发现 `tests/test_visdrone.py` 大小为 0 字节，记事本内容未保存；生成修正后测试文件的 Base64 单行写入命令，避免多行粘贴和编码问题，并要求写入后检查文件再运行 pytest。未代写入测试文件。 | 待 A 执行 Base64 写入命令并返回预期失败输出。 | `docs/ai-usage-log.md` |
| 44 | 2026-12-15 | 测试断言顺序修正 | 在 Task 2 实现前复核保留框的输出顺序。 | 确认解析结果按输入顺序保留：第一个保留框为类别 4 映射到 class_id 3、中心 0.95，第二个为类别 2 映射到 class_id 1；原测试把两个框的类别与坐标对应关系写错。修正计划和待写入测试，再实现解析模块。未代修改用户文件。 | 使用修正后的断言完成 Task 2 测试与实现。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 45 | 2026-12-15 | 标注解析实现指导 | A 贴出 pytest 按预期报 `No module named 'src.data'` 的截图。 | 确认 Task 2 Step 1–2 的失败测试通过；指导 A 写入 `src/data/__init__.py`、`src/data/visdrone.py`，并覆盖为已修正断言顺序的测试文件，随后运行 pytest 验证 2 个测试通过。未代写入文件。 | 待 A 返回实现后的 pytest 输出；通过后进入 Task 2 Step 5 提交。 | `docs/ai-usage-log.md` |
| 46 | 2026-12-15 | 标注解析文件损坏修复 | A 贴出 pytest 的 `SyntaxError: (unicode error)` 截图。 | 只读检查确认 `src/data/visdrone.py` 有 3 处粘贴损坏：`clipped` 变成 `pinged`、第 99 行缺右括号且混入非法字节、格式字符串 `cx` 后多出 `>`；生成压缩后的短 Base64 覆盖命令，并要求先 `py_compile` 再运行 pytest。未代写文件。 | 待 A 用正确完整文件覆盖后返回编译和 pytest 结果。 | `docs/ai-usage-log.md` |
| 47 | 2026-12-15 | 测试样例区域重叠修正 | A 贴出编译通过但 `kept=1` 的 pytest 失败截图。 | 分析样例发现最后一个类别 2 框 `(10,10,10,10)` 完全位于类别 0 忽略区域 `(0,0,20,20)` 内，被实现正确过滤；将测试框移到 `(30,30,10,10)` 后再验证保留 2 个框。实现未修改。 | 待 A 修改测试数据并重跑 pytest；预期 `2 passed`。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 48 | 2026-12-15 | 相对路径排错 | A 执行测试替换命令后报 `DirectoryNotFoundException`，路径指向 `C:\Users\洪新志\tests\...`。 | 确认 `[IO.File]` 静态方法使用进程目录而非 PowerShell 当前位置；指导 A 用 `(Resolve-Path 'tests\test_visdrone.py').Path` 取得绝对路径后执行替换，再运行 pytest。未代修改文件。 | 待 A 用绝对路径完成测试夹具替换并反馈 `2 passed`。 | `docs/ai-usage-log.md` |
| 49 | 2026-12-15 | Task 2 测试通过 | A 贴出替换成功和 pytest `2 passed` 的截图。 | 确认 VisDrone 标注解析的序列 ID、忽略区域过滤、越界裁剪和统计测试全部通过；下一步指导 A 运行全量 pytest，再提交 Task 2 文件并单独提交计划和 AI 使用记录修订。未代提交。 | 进入 Task 2 Step 5；等待 A 返回全量测试与 Git 日志。 | `docs/ai-usage-log.md` |
| 50 | 2026-12-15 | Task 2 完成 | A 贴出全量 `3 passed`、两个提交和工作区干净的截图。 | 确认 Task 2 生成 `2111458`（标注解析）与 `f605012`（测试修订与 AI 记录）两个提交，工作区干净；下一步进入负责人为 B 的 Task 3，先创建 `tests/test_dataset_preparation.py` 并运行到失败。提醒 B 提交前使用 B 自己的 Git 身份。未代创建测试。 | Task 2 完成；Task 3 Step 1 等待 B 执行。 | `docs/ai-usage-log.md` |
| 51 | 2026-12-15 | 协作方式修正 | A 说明 B 与自己不共用一台电脑。 | 取消由 A 在本机执行 B 任务的安排，改为 GitHub 远端协作：A 创建公开仓库并推送当前分支；B 在另一台电脑克隆仓库、配置自己的 Git 身份、在独立分支完成 Task 3、推送并发起 PR；A 审查后合并。同步修改设计文档、实施计划和 AI 记录。未代创建远端仓库或推送。 | 远端协作流程生效；先推送当前分支，再由 B 在独立环境执行 Task 3。 | `docs/superpowers/specs/2026-12-15-litesmall-yolo-design.md`, `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 52 | 2026-12-15 | 协作步骤归属确认 | A 结合截图询问创建 GitHub 仓库和推送是否由自己完成。 | 确认该步骤由 A 负责：提交协作文档、创建空仓库、把 A 的 `codex/litesmall-yolo` 分支推送到远端并邀请 B；B 从克隆远端分支开始执行 Task 3。该步骤属于协作准备，不计入 B 的 Task 3 任务。未代操作 GitHub。 | A 负责建库和首次推送，B 负责克隆后的 Task 3 分支与 PR。 | `docs/ai-usage-log.md` |
| 53 | 2026-12-15 | GitHub 建库配置核对 | A 贴出 GitHub 新建仓库页面并询问是否可以创建。 | 确认公开、关闭 README、无 .gitignore、无许可证、SHA-1 默认设置均正确；仓库名当前含中文，页面提示会变成 `-yolo`，建议改为纯 ASCII 的 `litesmall-yolo` 后再创建。未代操作 GitHub。 | 仓库名改用 `litesmall-yolo`，其余配置保持不变。 | `docs/ai-usage-log.md` |
| 54 | 2026-12-15 | 新终端目录排错 | A 在新开的 PowerShell 中执行 `git status`，再次报 `not a git repository`。 | 只读检查确认项目当前仍在 `codex/litesmall-yolo` 分支、最近提交为 `f605012`，有三份协作文档修改未提交，且尚未配置远端；指导 A 先 `Set-Location` 到项目目录，提交三份文档，再按 GitHub 实际仓库 URL 添加 remote 并推送。未代提交或推送。 | 待 A 在正确目录提交协作文档、添加远端并推送 `codex/litesmall-yolo`。 | `docs/ai-usage-log.md` |
| 55 | 2026-12-15 | GitHub 推送认证排错 | A 贴出 `git push` 报 `Invalid username or token. Password authentication is not supported` 的截图。 | 确认分支和远端 URL 正确，失败原因是 GitHub 已禁用账号密码认证；只读检查发现本机装有 Git Credential Manager 2.9.1，指导 A 运行 `git credential-manager github login` 完成浏览器认证后重试推送，并给出 PAT 作为备选；提醒不得把密码或 token 发到对话或提交到仓库。未代认证。 | 待 A 完成 GCM 登录并重试 `git push -u origin codex/litesmall-yolo`。 | `docs/ai-usage-log.md` |
| 56 | 2026-12-15 | 远端推送完成 | A 贴出 Git Credential Manager 登录成功、`codex/litesmall-yolo` 推送并建立远端跟踪的截图。 | 只读确认 `origin` 指向 `https://github.com/Hong-Xinzhi/litesmall-yolo.git`，远端分支已建立；本地仅有 `docs/ai-usage-log.md` 的后续记录未提交。下一步指导 A 提交并推送该记录、邀请 B 为协作者，再让 B 在自己的电脑克隆并新建 `task3-visdrone-dataset` 分支。未代提交、邀请或克隆。 | 先同步 AI 记录，再进入 B 的独立电脑协作流程。 | `docs/ai-usage-log.md` |
| 57 | 2026-12-15 | 并行任务选择 | A 询问是否可以在等待 B 期间继续做不依赖 B 前置工作。 | 梳理依赖：Task 3 及实际数据准备由 B 负责；Task 4（LiteBottleneck）、Task 5（E0–E3 配置与预检）、Task 6（训练/评估/基准测试 CLI）和 Task 7（推理计数应用）均由 A 负责且不依赖 B 的脚本，可先行推进。Task 8 部分由 B 负责，Task 9 真实训练需等 Task 3 数据准备完成。未代执行代码。 | A 先在 `codex/litesmall-yolo` 上继续 Task 4，随后可继续 Task 5–7；B 在独立分支完成 Task 3，PR 前同步主干。 | `docs/ai-usage-log.md` |
| 58 | 2026-12-15 | Task 4 测试先导 | A 选择继续执行不依赖 B 的 A 任务。 | 进入 Task 4 Step 1：准备 `tests/test_lite_modules.py` 的失败测试，覆盖 LiteBottleneck 替换、输出形状保持、参数量下降和只转换指定层；下一步由 A 运行 pytest 确认因 `src.models.lite` 尚未实现而失败。未代创建测试或执行代码。 | 等待 A 返回 Task 4 的预期失败测试输出。 | `docs/ai-usage-log.md` |
| 59 | 2026-12-15 | 轻量模块实现指导 | A 贴出 pytest 按预期报 `No module named 'src.models'` 的截图。 | 确认 Task 4 Step 1–2 失败测试通过；只读检查 Ultralytics 8.4.253 的模块导出和 C2f/Bottleneck/Conv 属性与计划兼容；指导 A 写入 `src/models/__init__.py` 和 `src/models/lite.py`，再运行单测验证替换后形状保持、参数量下降且仅转换指定层。未代写入文件。 | 待 A 返回 Task 4 实现后的 pytest 输出；预期 `1 passed`。 | `docs/ai-usage-log.md` |
| 60 | 2026-12-15 | Task 4 单测通过 | A 贴出 `py_compile` 成功和 `tests/test_lite_modules.py` 显示 `1 passed` 的截图。 | 确认 LiteBottleneck 原位替换、输出形状保持、参数量减少及仅转换指定层均通过；只读检查工作区仅有 AI 记录修改与 Task 4 新文件。下一步指导 A 运行全量测试、提交 Task 4 文件、单独提交 AI 记录并推送。未代执行或提交。 | 进入 Task 4 Step 5；等待 A 返回全量测试与推送结果。 | `docs/ai-usage-log.md` |
| 61 | 2026-12-15 | Task 4 完成 | A 贴出 `bfa217a` 和 `ce53aa6` 两个提交、远端推送成功及工作区干净的截图。 | 确认 Task 4 已推送到 `origin/codex/litesmall-yolo`；只读核对 Ultralytics 8.4.253 的官方 YOLOv8 配置与计划中的基线层索引一致；下一步进入 Task 5 Step 1，准备 `tests/test_model_builder.py` 并运行到失败。未代创建测试或执行代码。 | Task 4 完成；开始 Task 5 Step 1。 | `docs/ai-usage-log.md` |
| 62 | 2026-12-15 | 预检边界修正 | 在 Task 5 实现前核对 `get_flops()` 失败行为。 | 只读检查 Ultralytics 8.4.253 源码，确认 `get_flops()` 在分析失败时会静默返回 `0.0`；为避免把 0 误判为更低计算量，补充 `model_stats` 正数校验、`select_final_variant` 指标校验及对应失败测试。未代修改用户文件。 | 预检结果必须为正数，否则抛出明确异常，不进行候选模型选择。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 63 | 2026-12-15 | 模型测试失败确认与实现指导 | A 贴出 `tests/test_model_builder.py` 按预期报 `No module named 'src.models.build'` 的截图。 | 确认 Task 5 Step 1–2 通过；指导 A 创建两个 YAML 配置、`src/models/build.py` 和 `src/models/preflight.py`，并更新测试加入零 GFLOPs 校验，随后运行 `py_compile` 和 pytest 验证 3 个测试通过。未代写文件。 | 待 A 返回 Task 5 实现后的 pytest 输出；通过后提交。 | `docs/ai-usage-log.md` |
| 64 | 2026-12-15 | 基线 YAML 漏层修复 | A 贴出模型构建时报 `IndexError: list index out of range` 的 pytest 截图。 | 只读检查实际 YAML 并与官方 YOLOv8 配置对照，确认基线 head 在层 19 的 Conv 与层 21 的 C2f 之间漏写了层 20 `[[-1, 9], 1, Concat, [1]]`，导致 Detect 引用 `ch[21]` 越界；这是 AI 生成写入内容时的漏行，不是 Ultralytics 或测试错误。生成正确基线 YAML 供 A 覆盖，P2 YAML 和 Python 代码不变。未代写文件。 | 覆盖 `configs/models/yolov8n_baseline.yaml` 后重跑模型测试；预期 `3 passed`。 | `docs/ai-usage-log.md` |
| 65 | 2026-12-15 | Task 5 测试通过 | A 贴出补齐 Concat、编译成功、模型测试 `3 passed` 的截图。 | 确认 E0–E3 层转换、E1 参数下降与 320 输入前向、候选选择及零 GFLOPs 保护均通过；只读检查工作区有两份文档修改和 Task 5 新文件。下一步指导 A 运行全量测试、提交 Task 5、单独提交文档修订并推送。未代执行或提交。 | 进入 Task 5 Step 7；等待 A 返回全量测试和推送结果。 | `docs/ai-usage-log.md` |
| 66 | 2026-12-15 | Task 5 完成 | A 贴出 `5210069` 和 `8eb3890` 两个提交、远端推送成功及工作区干净的截图。 | 确认 Task 5 已推送到 `origin/codex/litesmall-yolo`；下一步进入负责人为 A 的 Task 6，先创建 `tests/test_cli_helpers.py` 并运行到因训练/评估/基准模块尚未实现而失败。未代创建测试或执行代码。 | Task 5 完成；开始 Task 6 Step 1。 | `docs/ai-usage-log.md` |
| 67 | 2026-12-15 | Task 6 接口修正与实现指导 | A 贴出 `tests/test_cli_helpers.py` 按预期报 `No module named 'src.benchmark'` 的截图。 | 只读检查 Ultralytics 8.4.253 源码，确认 `YOLO(model=DetectionModel)` 不受支持、`YOLO.val` 不保存 `yolo.validator`、`torch.device("0")` 非法；将训练改为 `DetectionTrainer` 子类注入自定义模型，评估按 `project/name` 计算输出目录，基准测试将纯数字设备规范化为 `cuda:N`，并补充 `_resolve_device` 测试。指导 A 写入配置与训练、评估、基准脚本并验证 4 个测试通过。未代写文件。 | 待 A 返回 Task 6 实现后的编译与 pytest 输出；预期 `4 passed`。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 68 | 2026-12-15 | Task 6 测试通过 | A 贴出三份脚本编译成功和 `tests/test_cli_helpers.py` 显示 `4 passed` 的截图。 | 确认训练摘要序列化、逐类 AP 载荷、CPU 基准 FPS 和 GPU 设备编号解析均通过；只读检查工作区有两份文档修改和 Task 6 新文件。下一步指导 A 运行全量测试、提交 Task 6、单独提交文档修订并推送。未代执行或提交。 | 进入 Task 6 Step 7；等待 A 返回全量测试和推送结果。 | `docs/ai-usage-log.md` |
| 69 | 2026-12-15 | Task 6 完成 | A 贴出全量 `11 passed`、`f310720` 和 `501f1f7` 两个提交、远端推送成功及工作区干净的截图。 | 确认 Task 6 已推送到 `origin/codex/litesmall-yolo`；下一步进入负责人为 A 的 Task 7，先创建 `tests/test_predict.py` 并运行到因 `src.predict` 尚未实现而失败。未代创建测试或执行代码。 | Task 6 完成；开始 Task 7 Step 1。 | `docs/ai-usage-log.md` |
| 70 | 2026-12-15 | 推理应用实现指导 | A 贴出 `tests/test_predict.py` 按预期报 `No module named 'src.predict'` 的截图。 | 确认 Task 7 Step 1–2 通过；指导 A 写入 `src/predict.py`，在计划基础上增加图片保存失败检查，并让 `total_detections` 按合法类别计数求和，避免摘要和 CSV 不一致。未代写文件。 | 待 A 返回前 2 个推理测试的 pytest 输出；通过后再增加视频冒烟测试。 | `docs/ai-usage-log.md` |
| 71 | 2026-12-15 | Windows 中文路径写入排错 | A 贴出推理测试在 `run_inference` 报 `FileNotFoundError` 的截图。 | 分析确认临时路径包含中文用户名 `洪新志`，OpenCV `cv2.imwrite` 在 Windows 上不能可靠写入非 ASCII 路径，导致测试夹具未创建源图；这是环境边界问题，不是假预测器逻辑问题。将测试夹具和实现中的图片输出都改为 `cv2.imencode` 后在 Python 内写字节，并同步计划。未代写文件。 | 覆盖测试和 `src/predict.py` 后重跑，预期 `2 passed`；后续视频测试也需验证中文路径兼容性。 | `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 72 | 2026-12-15 | 推理前两项测试通过 | A 反馈测试通过。 | 确认图片零检测计数、缺失输入异常两个测试通过；进入 Task 7 Step 5，为测试增加 64×64 视频冒烟，验证两帧计数总和为 3 并生成输出视频。未代写测试。 | 待 A 返回视频测试后的 pytest 输出；预期 `3 passed`。 | `docs/ai-usage-log.md` |
| 73 | 2026-12-15 | Task 7 测试通过 | A 反馈视频冒烟测试通过。 | 确认图片零检测计数、缺失输入异常和两帧视频计数/输出文件共 3 个测试通过；只读检查工作区有两份文档修改和 Task 7 新文件。下一步指导 A 运行全量测试、提交 Task 7、单独提交计划与 AI 记录并推送。未代执行或提交。 | 进入 Task 7 Step 6；等待 A 返回全量测试和推送结果。 | `docs/ai-usage-log.md` |
| 74 | 2026-12-15 | B 任务交接说明 | A 要求整理 B 的任务以便转交。 | 汇总 B 的 40% 职责和独立电脑协作流程：立即执行 Task 3（按序列划分、数据准备与校验），随后完成 Task 8 中结果汇总和绘图部分；后续负责数据下载/校验、Task 10 干净环境完整复现、公开仓库检查、文献与报告校对。明确 B 使用自己的分支、Git 身份和 PR，不从 A 本机代做。未代 B 执行任务。 | B 按说明克隆仓库并从 Task 3 开始；A 后续审查 PR。 | `docs/ai-usage-log.md` |
| 75 | 2026-12-15 | 生成 B 独立任务文档 | A 询问是否可以只把 Markdown 发给 B。 | 创建 `docs/b-tasks.md`，仅包含 B 的仓库地址、分支与 Git 身份、Task 3、Task 8 B 部分、数据校验、最终复现、文献校对和 40% 职责表；详细实现代码继续引用仓库实施计划，避免在交接信息中重复粘贴大段代码。未代 B 执行任务。 | 可直接把 `docs/b-tasks.md` 文件发给 B，B 克隆仓库后按文件与实施计划执行。 | `docs/b-tasks.md`, `docs/ai-usage-log.md` |
| 76 | 2026-12-24 | B 的 Task 3 交付 | B 通过 WorkBuddy 完成 Task 3 并反馈 PR 已发起。 | 从 B 的截图和提交记录确认：GitHub 身份 `skyfire06`，Fork 分支 `task3-visdrone-dataset`，基线 `ee3e5b0`，提交 `a062727`，变更仅含 `src/data/prepare_dataset.py`、`src/data/validate_dataset.py`、`tests/test_dataset_preparation.py`。B 使用了 WorkBuddy 辅助交付，具体提示词和模型版本在后续记录中补充；界面截图不纳入最终交付要求。 | PR 等待 A 审查；WorkBuddy 已登记为项目实际使用工具。 | `docs/ai-usage-log.md` |
| 77 | 2026-12-24 | Task 3 PR 审查 | A 反馈 B 的 Task 3 已完成，需要审查。 | 拉取 B 的 Fork 分支到本地只读审查引用 `b/task3`；检查提交作者、基线、3 个变更文件、完整源码、测试文件和 whitespace；把 B 的提交导出到临时目录，在隔离目录运行 Task 3 测试和全量测试，结果 `16 passed`，`git diff --check` 通过。未发现阻塞合并的问题，建议保留 B 的提交作者并合并 PR。 | PR 可合并；合并后 A 同步本地分支，再让 B 继续 Task 8；B 使用 WorkBuddy 的细节需按课程第八章如实补充。 | `docs/ai-usage-log.md` |
| 78 | 2026-12-24 | 提交邮箱公开确认 | A 确认接受公开 B 当前提交使用的学校邮箱。 | 记录 A 的决定：无需让 B 修改提交邮箱、重写提交或强制推送任务分支，可按当前 `a062727` 保留作者信息合并 PR。未代合并。 | 在 GitHub 使用 Create a merge commit 合并 Task 3 PR，保留 B 的原始提交。 | `docs/ai-usage-log.md` |
| 79 | 2026-12-24 | Task 3 PR 已合并 | A 在 GitHub 使用 Create a merge commit 合并 PR #1。 | 记录 B 的 Task 3 已进入 `codex/litesmall-yolo` 主开发分支；下一步 A 提交并推送本地 AI 记录与 B 任务文档，再同步远端合并提交；B 同步上游最新代码后开始 Task 8。未代执行本地同步或通知 B。 | A 本地同步并推送文档；B 开始 Task 8。 | `docs/ai-usage-log.md`, `docs/b-tasks.md` |
| 80 | 2026-12-24 | 生成 B 后续操作文档 | A 要求把 B 接下来的操作改成一个 Markdown 文件。 | 创建 `docs/b-next-tasks.md`，聚焦 Task 3 合并后的下一步：Fork 同步与 Task 8 分支、Task 8 B 部分实现和 PR、数据下载校验、最终完整复现、文献校对、WorkBuddy 使用记录补充和协作要求。未代 B 执行任务。 | 可直接把 `docs/b-next-tasks.md` 发给 B。 | `docs/b-next-tasks.md`, `docs/ai-usage-log.md` |
| 81 | 2026-12-24 | 已完成任务代码讲解 | A 要求以代码加文字讲解目前完成的任务。 | 只读检查当前仓库文件、函数位置、配置和 Git 历史；梳理 Task 1–7 的目的、关键代码、输入输出、测试和模块关系，说明 Task 3 已合并、全量测试 16 passed，以及尚未进行真实数据训练和实验。未修改代码。 | 讲解作为 A 理解和后续报告、答辩的材料。 | `docs/ai-usage-log.md` |
| 82 | 2026-12-24 | B 的 WorkBuddy 使用补充 | B 提供 WorkBuddy 使用事实，要求整理进报告第八章材料。 | 登记 B 使用 WorkBuddy（Tencent Hunyuan Hy，快速模式）及原始提示词；记录 Task 3 与 Task 8 共 6 个代码/测试文件、测试、commit 和 PR 内容由 AI 生成并执行，B 提供 GitHub 身份、Token 与协作决策；记录代理 502、非协作者 Fork、密码误作 Token、Python 3.13.12 与 3.12 不一致四个问题及修正。未把 AI 生成内容写成独立完成。 | B 的 WorkBuddy 使用事实进入报告第八章台账；最终辅助占比由 A、B 核定；按后续决定不再要求 B 提供界面截图。 | `docs/ai-usage-log.md` |
| 83 | 2026-12-27 | B 的 Task 8 交付 | B 反馈 Task 8 已完成并通过 WorkBuddy 发起 PR。 | 从 B 的 Fork 分支确认提交 `69e1549`，基线 `90e10f5`，作者 `skyfire06`，只新增 `src/aggregate_results.py`、`src/plot_results.py`、`tests/test_results_pipeline.py`；Task 8 的代码、测试、commit 与 PR 内容由 WorkBuddy 按交接文档和执行计划生成，B 提供身份、Token 与协作决策。 | Task 8 PR 等待 A 审查；B 部分不等于整个 Task 8 已完成，`src/run_experiments.py` 仍由 A 负责。 | `docs/ai-usage-log.md` |
| 84 | 2026-12-27 | Task 8 PR 审查 | A 反馈 B 的 Task 8 已完成。 | 拉取 B 的 Fork 分支到本地只读审查引用 `b/task8`；检查提交作者、基线、3 个变更文件、完整源码、测试及 whitespace，确认未修改 A 负责的 `src/run_experiments.py`；在隔离目录运行 Task 8 测试得到 `1 passed`，全量测试得到 `17 passed`，`git diff --check` 通过。未发现阻塞合并的问题。 | PR 可合并；合并后 A 仍需实现 `src/run_experiments.py` 并完成 Task 8 编排部分，再进入真实数据和训练。 | `docs/ai-usage-log.md` |
| 85 | 2026-12-27 | Task 8 PR 已合并并同步 | A 完成 Task 8 PR 合并并同步本地仓库。 | 只读确认本地 `codex/litesmall-yolo` 已包含合并提交 `29a5458`、B 的原始提交 `69e1549`、Task 8 文档提交 `1f4fee2`，工作区干净且与 `origin/codex/litesmall-yolo` 同步；`src/run_experiments.py` 尚未创建，作为下一步 A 任务。未代创建代码。 | 开始实现 `src/run_experiments.py`，测试先行，串联 E0–E3 训练、评估、基准测试和汇总。 | `docs/ai-usage-log.md` |
| 86 | 2026-12-27 | 实验编排测试先导 | A 确认 Task 8 合并同步完成。 | 进入 `src/run_experiments.py` 的测试先行步骤：准备 `tests/test_run_experiments.py`，覆盖预检结果到最终模型映射，以及训练/评估/基准命令使用 `python -m` 模块入口和正确 P2 通道。未代创建测试或执行代码。 | 待 A 创建并运行失败测试；通过后实现编排脚本。 | `docs/ai-usage-log.md` |
| 87 | 2026-12-27 | 实验编排实现指导 | A 贴出 `tests/test_run_experiments.py` 按预期报 `No module named 'src.run_experiments'` 的截图。 | 确认测试先行失败节点通过；指导 A 创建 `src/run_experiments.py`，实现预检结果选择、E0–E3 命令构建、子进程顺序执行、汇总 CSV 和图表生成。命令使用 `python -m src.*`，避免直接运行 `src/*.py` 导致包导入失败。未代写文件。 | 待 A 返回实现后的编译和 pytest 输出；预期 `2 passed`。 | `docs/ai-usage-log.md` |
| 88 | 2026-12-27 | 实验编排单测通过 | A 反馈 `tests/test_run_experiments.py` 测试通过。 | 确认预检候选映射、最终模型选择、模块入口命令、P2 通道参数及评估/基准输出路径测试通过；只读检查工作区仅有 AI 记录修改和编排脚本/测试两个新文件。下一步指导 A 运行全量测试、提交 Task 8 A 部分并推送。未代执行或提交。 | 待 A 返回全量测试与推送结果；预期全量 `19 passed`。 | `docs/ai-usage-log.md` |
| 89 | 2026-12-27 | Task 8 全部完成 | A 反馈全量测试通过并完成提交推送。 | 只读确认本地与远端包含 `15024df feat: orchestrate E0-E3 experiments` 和 `94a2cde docs: record experiment orchestration`，工作区干净；Task 1–8 全部完成。检查本机尚无 `weights/yolov8n.pt`、VisDrone 原始数据或 `data/README.md`。下一步进入 Task 9：A 准备训练机数据副本，B 负责官方来源、校验值和 `data/README.md`，随后预检、冒烟和四组训练。未代下载数据。 | 进入 Task 9 数据与权重准备阶段。 | `docs/ai-usage-log.md` |
| 90 | 2026-12-27 | 生成 B 的 Task 9 文档 | A 要求把 B 的当前工作整理成一个 Markdown 文件。 | 创建 `docs/b-task9-data.md`，包含 Fork 同步、VisDrone 官方获取、train/val/权重 SHA256、`data/README.md` 内容要求、真实数据准备与校验命令、PR 流程、向 A 汇报字段和 WorkBuddy 使用记录要求。未代 B 下载或执行。 | 可直接把 `docs/b-task9-data.md` 发给 B 执行 Task 9 数据工作。 | `docs/b-task9-data.md`, `docs/ai-usage-log.md` |
| 91 | 2026-12-27 | YOLOv8n 权重下载排错 | A 在 `weights` 目录运行 `YOLO('yolov8n.pt')` 失败并贴出截图。 | 从堆栈确认 Ultralytics 自动下载官方 `v8.4.0/yolov8n.pt` 时发生 `SSL: CERTIFICATE_VERIFY_FAILED`，导致 `weights/yolov8n.pt` 未生成，后续 `Get-Item`/`Get-FileHash` 报文件不存在。指导 A 使用 PowerShell `Invoke-WebRequest`、`curl.exe` 或浏览器从同一官方 GitHub Release URL 下载后校验并加载；不采用关闭 SSL 验证或非官方镜像。未代下载。 | 待 A 从官方 URL 成功生成 `weights/yolov8n.pt` 并反馈 SHA256 与加载结果。 | `docs/ai-usage-log.md` |
| 92 | 2026-12-27 | YOLOv8n 权重准备完成 | A 贴出 `Invoke-WebRequest` 下载、文件大小、SHA256 和 `YOLO` 加载结果。 | 确认 `weights/yolov8n.pt` 文件大小为 6,549,796 字节，SHA256 为 `F59B3D833E2FF32E194B5BB8E08D211DC7C5BDF144B90D2C8412C47CCFC83B36`，Ultralytics 加载任务为 `detect`；后续 `curl` 吊销检查失败未影响已完整下载的文件。将大小和 SHA256 提供给 B 写入 `data/README.md`；下一步等待 B 的 VisDrone 官方获取与校验说明，再在 A 训练机准备同一版本数据。 | `yolov8n.pt` 权重准备完成，继续 Task 9 数据准备。 | `docs/ai-usage-log.md` |
| 93 | 2026-12-27 | 数据文档分工调整 | A 决定由自己补充 YOLOv8n 权重信息，等待 B 返回 Task 9 数据结果。 | 调整为：A 先创建并提交包含权重来源、大小和 SHA256 的 `data/README.md`；B 同步上游后补充 VisDrone 官方获取、train/val SHA256、真实数据准备与校验结果；B 的 PR 或后续提交不得覆盖 A 已写入的权重信息。未代创建或提交文件。 | A 维护权重章节并等待 B 的 Task 9 结果；B 同步最新上游后再修改 `data/README.md`。 | `docs/ai-usage-log.md` |
| 94 | 2026-12-27 | 权重说明文档入库 | A 创建并完成 `data/README.md` 权重章节的提交推送。 | 只读确认提交 `dbf3e1d docs: document YOLOv8n weights` 已推送至 `origin/codex/litesmall-yolo`，文件包含文件名、大小、SHA256、官方来源、下载地址、放置路径和不入 Git 说明；当前仍等待 B 的 VisDrone 数据结果。 | A 侧权重准备完成，等待 B 返回 Task 9；本地 AI 记录与 `docs/b-task9-data.md` 待提交。 | `data/README.md`, `docs/ai-usage-log.md` |
| 95 | 2026-12-27 | Task 9 PR #3 审查 | B 提交 Task 9 数据文档 PR #3，提供 VisDrone 哈希、真实划分和校验结果。 | 拉取 B 的 Fork 分支 `b/task9`：commit `4f100e7e` 基于 A 的 `1a7745a`，只修改 `data/README.md`；文档记录 Ultralytics Release 同源归档、官方百度/Google 链接、CC BY-NC-SA 3.0、打包大小差异、两压缩包和权重 SHA256、Python 3.13.14 验证结果与实际划分统计；权重 SHA256 与 A 文件一致。审查发现 README 使用 `data/raw/` 但 `.gitignore` 未忽略该目录（仅忽略 `data/visdrone_raw/`），存在误提交原始数据风险，要求 B 在合并前修正路径或补充 ignore。 | PR #3 暂缓合并，等待 B 修正 `data/raw/` 忽略风险；之后 A 审查同步并在训练机复建同一数据集。 | `data/README.md`, `docs/ai-usage-log.md` |
| 96 | 2026-12-27 | 数据文档修订分工 | A 决定由自己修正 PR #3 审查发现的问题。 | 调整为：保留 B 的 PR #3 合并提交，A 在合并后追加修订，将 README 中的 `data/raw/` 统一替换为已忽略的 `data/visdrone_raw/`，并在报告中核对 A 的 Python 3.12 划分与 B 的 Python 3.13.14 划分结果。未代修改或合并。 | PR #3 合并后由 A 提交路径修订；不新增未被忽略的 `data/raw/`。 | `data/README.md`, `docs/ai-usage-log.md` |
| 97 | 2026-12-27 | Task 9 数据文档修订完成 | A 贴出 `Select-String`、修复提交和推送成功截图。 | 确认 `data/README.md` 中原始数据目录已统一为 `data/visdrone_raw/`，命令与 `.gitignore` 一致；提交 `d74bf2b docs: align VisDrone data paths with gitignore` 已推送，工作区干净。下一步 A 在训练机按 README 下载 VisDrone 同源归档、核对 SHA256、解压并运行 Python 3.12 数据准备与校验。 | A 开始下载真实 VisDrone 数据并复现 B 的划分统计。 | `data/README.md`, `docs/ai-usage-log.md` |
| 98 | 2026-12-27 | VisDrone 下载速度排查 | A 贴出 `curl.exe` 下载 train 压缩包进度，平均约 49 KB/s、预计 8 小时 33 分。 | 判断为单连接下载过慢，建议停止当前 curl 并保留部分文件；优先让 B 通过安全的文件传输方式发送其已校验的两个原始压缩包，A 收到后核对 SHA256；备选使用浏览器或 Windows BITS 从同一官方 Ultralytics Release URL 下载，不用来源不明的镜像。未代下载。 | 等待 A 选择传输方式；无论哪种方式都必须最终匹配 B 记录的 train/val SHA256。 | `docs/ai-usage-log.md` |
| 99 | 2026-12-27 | VisDrone 归档校验通过 | A 提供已下载的 `VisDrone2019-DET-train.zip` 和 `VisDrone2019-DET-val.zip`。 | 只读核对 Downloads 中两个归档：train 为 1,549,875,511 字节、SHA256 `86A77EBA93137BFC16E4993860DE9245B0675C0DBA0D3AB98FB458699E256F84`；val 为 81,638,851 字节、SHA256 `ABEEA063037E5D20398837DEB11084E652402A34DDF4F207BDF541A6F2A35EF9`，均与 B 完全一致；检查 ZIP 顶层目录分别为 `VisDrone2019-DET-train/` 和 `VisDrone2019-DET-val/`。发现 `data/visdrone_raw` 中残留 45,232,855 字节的部分 train 文件，需用完整归档覆盖。 | 下一步复制完整归档到 `data/visdrone_raw`、覆盖部分文件、重新校验并解压。 | `docs/ai-usage-log.md` |
| 100 | 2026-12-27 | VisDrone 解压数量核对完成 | A 反馈解压后的图片和标注数量与预期一致。 | 记录 train 6,471 张图片 / 6,471 个标注，val 548 张图片 / 548 个标注；只读检查 `data/visdrone_yolo/seed42_4000` 尚不存在，不会覆盖旧输出。下一步用项目 Python 3.12 运行 `prepare_dataset` 和 `validate_dataset`，与 B 的 4599 图片、253716 目标框和序列统计对照。 | 进入训练机数据准备与校验。 | `docs/ai-usage-log.md` |
| 101 | 2026-12-27 | 训练机数据划分验证完成 | A 贴出 Python 3.12 生成的划分统计表。 | 确认 A 与 B 的结果完全一致：train 3681 张/1176 序列/最大 334/196069 框，val 370 张/160 序列/最大 118/19044 框，test 548 张/548 序列/最大 1/38603 框，总计 4599 张、253716 框；只读运行 `validate_dataset` 通过，序列互不相交。A 的 `split_manifest.csv` SHA256 为 `1B9BA5915EFF4A663E2913D458C0B6C8934E2EB06D16726F0898C0161144D04F`，`dataset.yaml` SHA256 为 `FDEE73C557F97F4D6023D4001BDD19BA39308FBE9A2759B30D0DB1D91578B2DB`。 | 进入 Task 9 Step 3：运行 E0–E3 模型静态预检，确定最终 E3 通道数与最终候选。 | `data/visdrone_yolo/seed42_4000/split_manifest.csv`, `data/visdrone_yolo/seed42_4000/dataset.yaml`, `docs/ai-usage-log.md` |
| 102 | 2026-12-27 | 模型预检 GFLOPs 失败排错 | A 运行预检报 `Model profiling failed: params and gflops must be positive`。 | 只读复现调用 `_profile_flops`，发现底层异常为 `TypeError: profile() got an unexpected keyword argument 'stride'`。根因是环境同时安装了旧 `thop 0.1.1-2209072238` 和 `ultralytics-thop 2.2.6`，旧 `thop` 覆盖了新实现；`requirements.txt` 和原计划误写了 `thop`。指导 A 卸载旧 `thop`、保留并固定 `ultralytics-thop==2.2.6`，同步修订计划。未代修改虚拟环境或 requirements。 | 待 A 修复依赖后重新运行预检；确认 `thop.profile` 支持 `stride` 和 `min_cells`。 | `requirements.txt`, `docs/superpowers/plans/2026-12-15-litesmall-yolo-implementation.md`, `docs/ai-usage-log.md` |
| 103 | 2026-12-27 | 模型静态预检通过 | A 贴出修复 `ultralytics-thop` 后的预检 JSON。 | 预检结果：E0 3,012,798 参数/8.2013696 GFLOPs；E1 2,186,846/6.1840896；E2 3,145,448/12.4199936；E3_32 2,319,496/10.4027136；E3_16 2,197,752/8.5851904。最终选择 `selected=E1`：只有 E1 参数量和 GFLOPs 都低于 E0；E3_32、E3_16 参数更低但 GFLOPs 高于 E0，保留为探索对照，不作为最终轻量化模型。 | 提交 `ultralytics-thop` 依赖修复与文档；最终模型保存口径为 E1，E3 仍作为探索实验训练。 | `runs/preflight/model_metrics.csv`, `runs/preflight/selection.json`, `requirements.txt`, `docs/ai-usage-log.md` |
| 104 | 2026-12-27 | E1 2 epoch 冒烟与保存路径排查 | A 贴出 E1 两轮训练和验证截图。 | 确认 E1 真实训练链路正常：RTX 5060、batch 8、640 输入、GPU 显存约 2.23 GB，无 OOM，训练和 370 张 val 验证完成，best/last 权重与 training_summary 已保存。发现输出路径为 `C:\Users\洪新志\Documents\ChatGPT\666\ultralytics\runs\detect\runs\smoke\E1` 而非项目根目录下的 `runs/smoke/E1`。只读检查 Ultralytics `get_save_dir` 确认：相对 `project` 会拼接本机全局 `runs_dir` 和 task；训练、评估和编排代码需统一将 project/root 转为绝对路径后再传给 Ultralytics。未代修改代码。 | 修复 `src/train.py`、`src/evaluate.py`、`src/run_experiments.py` 的绝对路径处理，重跑 2 epoch 冒烟验证结果落在项目 `runs/`。 | `src/train.py`, `src/evaluate.py`, `src/run_experiments.py`, `docs/ai-usage-log.md` |
| 105 | 2026-12-27 | 冒烟路径修复验证完成 | A 贴出项目内 `runs\smoke_verify\E1` 文件列表。 | 确认三个脚本已增加 `.resolve()`；`Test-Path 'runs\smoke_verify\E1\weights\best.pt'` 返回 True，目录中包含 `weights/`、`args.yaml`、`results.csv`、`training_summary.json` 与训练验证图。依赖修复提交 `dbb847d` 已存在。 | 下一步提交三份路径修复脚本与 AI 记录，再启动 E0–E3 四组完整训练。 | `src/train.py`, `src/evaluate.py`, `src/run_experiments.py`, `docs/ai-usage-log.md` |
| 106 | 2026-12-27 | 基准测试输出缺失排错 | A 贴出 `metrics.json` 已生成但 `benchmark.json` 缺失的截图。 | 确认评估和自定义权重加载正常；只读复现 `measure_fps` 发现 `best.pt` 内 checkpoint 模型为 Half，而测速 dummy 张量为 Float32，前向抛出 `RuntimeError: expected scalar type Float but found Half`。修复方案是在测速前把模型转为 float32，并补充 half 模型回归测试。未代修改代码。 | 待 A 新增 half 测速测试、修复 `measure_fps` 后重跑 benchmark 并确认生成 `benchmark.json`。 | `src/benchmark.py`, `tests/test_cli_helpers.py`, `docs/ai-usage-log.md` |
| 107 | 2026-12-27 | 基准测试修复完成 | A 贴出 half 回归测试失败→修复→测试通过和 benchmark JSON 截图。 | 确认新增 half 测试先失败，`measure_fps` 改为先 `.float()` 后全量测试通过；基准结果生成：E1 权重 4.441590309143066 MB、参数量 2,186,846、GFLOPs 6.1840896、FPS 均值 139.2117、标准差 41.1002、平均延迟 8.0635 ms（warmup 10、iterations 30）。 | 下一步提交 benchmark 修复，运行 1 epoch 的四组编排集成测试，再启动 50 epoch 正式训练。 | `src/benchmark.py`, `tests/test_cli_helpers.py`, `runs/smoke_verify_eval/eval/benchmark.json`, `docs/ai-usage-log.md` |
| 108 | 2026-12-27 | 四组集成测试与 max_det 修正 | A 贴出 1 epoch 四组集成测试结果、metrics.csv 和 4 张图。 | 确认 run_experiments 全链路可运行，E0–E3 均生成 train/eval/benchmark 结果，metrics.csv 正常，assets/figures 4 张图正常；1 epoch 的 mAP 仅用于连通性验证，不作为正式结果。日志警告默认 max_det=300 而测试集单图最多 317 个目标；只读统计划分清单得 train 最大 900、val 351、test 317。修复方案：训练配置、评估和推理统一设为 max_det=500，避免 val/test 召回截断，同时不把上限设得过高。 | 待 A 修改 `configs/train.yaml`、`src/evaluate.py`、`src/predict.py` 后，用新输出目录重跑 1 epoch 集成测试，确认 max_det 警告消失。 | `configs/train.yaml`, `src/evaluate.py`, `src/predict.py`, `docs/ai-usage-log.md` |
| 109 | 2026-12-27 | max_det 修复提交与命令排错 | A 贴出 `8d13b43` 提交推送和集成测试参数报错截图。 | 确认 `configs/train.yaml`、`src/evaluate.py`、`src/predict.py` 的 `max_det=500` 修复已提交推送；集成测试未启动，原因是命令末尾多传入 `\`，argparse 报 `unrecognized arguments: \`。未生成 `runs/integration_maxdet` 或 figures。 | 待 A 用无多余反斜杠的单行命令重跑 1 epoch 集成测试。 | `docs/ai-usage-log.md` |
| 110 | 2026-12-27 | max_det 集成通过与基线一致性排查 | A 贴出 `integration_maxdet` 四组集成结果。 | 确认 max_det 截断警告消失、metrics.csv 四行与 4 张图正常；进一步检查 E0 的 `best.pt` 发现 3,140,190 参数而预检/自建 YAML 为 3,012,798，差异在 Detect cv3 隐藏宽度 80 vs 64。只读检查 Ultralytics `BaseModel.load` 确认其会在加载 80 类预训练权重时扩展 10 类检测头的 cv3 隐藏层，导致 E0 与 E1–E3 架构/权重迁移口径不一致。修复：E0 也统一使用 `build_model + load_matching_weights + LiteDetectionTrainer`。 | 待 A 覆盖 `src/train.py` 后重跑 1 epoch 集成测试，确认 E0 参数/GFLOPs 回到 3,012,798 和 8.2013696。 | `src/train.py`, `docs/ai-usage-log.md` |
| 111 | 2026-12-27 | 统一基线集成验证通过 | A 贴出 `runs/integration_unified/metrics.csv` 和 4 张图。 | 确认 E0/E1/E2/E3 参数量与 GFLOPs 完全匹配预检（E0 3.012798M/8.2013696，E1 2.186846M/6.1840896，E2 3.145448M/12.4199936，E3 2.197752M/8.5851904）；E1 标记为 `is_final=True`；四组均生成训练、评估、基准结果，metrics.csv 与 4 张图正常；1 epoch mAP 仅用于集成验证。 | 提交 `src/train.py` 与 AI 记录后启动四组 50 epoch 正式训练。 | `runs/integration_unified/metrics.csv`, `runs/integration_unified/figures`, `src/train.py`, `docs/ai-usage-log.md` |
| 112 | 2026-12-28 | 四组 50 epoch 正式训练完成 | A 贴出完整实验 metrics.csv 和 4 张图。 | 四组均完成 50 epoch。测试集指标与相对 E0 变化：E0 mAP50 0.181371 / mAP50-95 0.093778 / 3.012798M / 8.201370G / 180.51 FPS；E1 0.158542 / 0.080739 / 2.186846M / 6.184090G / 145.77 FPS（参数 -27.41%、GFLOPs -24.60%、mAP50 -2.28pct、mAP50-95 -1.30pct、FPS -19.25%）；E2 0.194202 / 0.102898 / 3.145448M / 12.419994G / 136.32 FPS（精度 +1.28pct/+0.91pct，但参数 +4.40%、GFLOPs +51.44%、FPS -24.48%）；E3 0.149610 / 0.077866 / 2.197752M / 8.585190G / 80.47 FPS（mAP50-95 -1.59pct，GFLOPs +4.68%、FPS -55.42%）。严格按预注册标准，没有任何改进模型同时满足更轻且 mAP50-95 下降≤1.0pct；E1 是预检指定的最轻候选，但属于部分达标/负结果，不能写成完全成功。 | 按如实报告原则：E1 保留为轻量化候选用于 Demo，报告明确其精度未达阈值；E2 作为 P2 提升精度但增加计算量的对照；下一步保存结果文件、最终权重并运行推理 Demo。 | `runs/experiments/metrics.csv`, `assets/figures`, `runs/experiments/E0..E3/eval/metrics.json`, `docs/ai-usage-log.md` |
| 113 | 2026-12-28 | 推理 Demo 完成 | A 贴出高密度测试图的 summary.json、counts.csv 和输出图片。 | 使用 E1 `weights/litesmall_best.pt` 对测试集最高密度图片 `0000295_02400_d_0000033.jpg`（317 个真值目标）执行推理：conf=0.25、输出 89 个检测，pedestrian 36、people 1、car 49、van 1、truck 1、motor 1，检测图成功生成。summary 中 0.121 FPS 是单图含模型首次加载的全流程耗时，不能当作稳态模型吞吐；稳态 FPS 仍以 benchmark 为准。确认 `assets/results`、`assets/figures` 和 `weights/litesmall_best.pt` 已保存。 | 为弱化高密度图标签重叠，下一步用 20 个目标的中等密度测试图生成清晰主样例，再保存样例并提交资产。 | `runs/app_demo`, `assets/results`, `assets/figures`, `weights/litesmall_best.pt`, `docs/ai-usage-log.md` |
| 114 | 2026-12-28 | README 草稿生成 | A 要求开始收尾与交付。 | 读取已提交的 `assets/results`、`assets/samples`、`assets/figures` 和实际指标，起草根目录 `README.md`：包含课程要求五节、Windows/Python 3.12 安装步骤、数据与权重校验值、数据准备、预检、四组训练、评估、测速、推理命令、目录结构、实际指标表、4 张图和清/高密度样例，并如实写明没有模型完全满足预设轻量化+精度标准，E1 为部分达标候选。未代决定最终报告结论，README 待 A 审核。 | README 草稿待 A 审核、提交和推送；之后补课程模板与报告，通知 B 做完整复现。 | `README.md`, `docs/ai-usage-log.md` |
| 115 | 2026-12-28 | B 复现模型选择 | A 询问让 B 复现 E1 还是 E0。 | 建议选择 E1：E1 是预检选定的轻量化候选，也是 `weights/litesmall_best.pt` 对应的最终交付权重；完整复现 E1 才能验证 LiteC2f 自定义模块、部分预训练权重加载、自定义训练器、评估/基准与应用权重。E0 仅能验证基线。要求 B 使用 Python 3.12 干净环境；FPS 仅在 B 与 A 使用同一 GPU 时直接比较，否则只对比精度、参数量和 GFLOPs。 | B 完整复现 E1，不在 B 机上覆盖 A 的无 GPU/版本差异结果。 | `README.md`, `docs/ai-usage-log.md` |
| 116 | 2026-12-28 | 生成 B 的 E1 复现文档 | A 要求制作发给 B 的 Task 10 Markdown。 | 创建 `docs/b-task10-repro.md`，包含 GPU/Python 3.12 前置条件、上游同步、干净环境安装、`ultralytics-thop` 检查、数据和权重哈希、训练机划分清单哈希、E1 50 epoch 训练、测试集评估、warmup 20/100 次 FPS、A 的参考值、±0.5pct 精度对照、`docs/reproducibility.md` 模板、PR 与 AI 使用记录要求。未代 B 执行。 | 可直接把 `docs/b-task10-repro.md` 发给 B 执行 E1 完整复现。 | `docs/b-task10-repro.md`, `docs/ai-usage-log.md` |
| 117 | 2026-12-15 | 课程报告模板文档生成 | A 提供《人工智能课程报告模板.docx》，要求“根据里面的说明创造文档”。 | 读取模板的 4 个分节、A4 页面设置、页眉页脚、样式、红色填写说明、目录和示例图；基于真实 README、实验结果、数据划分统计、AI 使用记录和代码生成 18 页报告，保留模板版式，清除所有示例文字、示例代码和示例截图，加入架构图、2 张表、实验结果图、检测样例、参考文献和代码附录；使用 Microsoft Word 导出 PDF 并逐页检查版式。 | 报告初稿已生成；封面中的班级、指导教师、两名成员学号等个人信息仍待 A 填写。 | `docs/report/基于改进YOLOv8n的无人机交通小目标轻量化检测.docx`, `docs/report/基于改进YOLOv8n的无人机交通小目标轻量化检测.pdf`, `docs/ai-usage-log.md` |
| 118 | 2026-12-15 | 交付文档收尾 | A 要求不再收集 B 的 WorkBuddy 截图，并检查仓库缺漏与 Markdown 状态。 | 更新 `.gitignore` 忽略 `.idea/` 和 `docs/report/_work/`；README 增加 B 独立复现记录链接；`docs/reproducibility.md` 修正 README 已补入上游及独立划分校验目录；`docs/ai-usage-log.md` 清理截图待补和过期状态；同步更新报告第八章与第 9 章。 | 仓库只保留最终交付文件；B 的 WorkBuddy 事实以文字、提交、PR 和复现记录留痕，不要求补截图。 | `.gitignore`, `README.md`, `docs/ai-usage-log.md`, `docs/reproducibility.md`, `docs/report/基于改进YOLOv8n的无人机交通小目标轻量化检测.docx`, `docs/report/基于改进YOLOv8n的无人机交通小目标轻量化检测.pdf` |
| 119 | 2026-12-15 | 最终仓库清理 | A 确认课程报告单独提交，要求删除 B 的交接文档和内部过程文档并同步修改说明。 | 将最终 Word/PDF 复制到仓库外 `人工智能小组作业_提交材料`；删除 `docs/b-tasks.md`、`docs/b-next-tasks.md`、`docs/b-task9-data.md`、`docs/b-task10-repro.md`、`docs/superpowers/` 和 `docs/report/`；保留 `docs/ai-usage-log.md` 与 `docs/reproducibility.md`；更新 README 目录与历史文件说明。 | 公开仓库保留运行、实验、复现和 AI 合规所需文档；课程报告在仓库外单独提交。 | `.gitignore`, `README.md`, `docs/ai-usage-log.md`, `docs/reproducibility.md` |

## 关键决策摘要

1. 应用场景：无人机视角 VisDrone 交通小目标检测。
2. 基线模型：YOLOv8n。
3. 核心改进：LiteC2f 轻量化模块，以及轻量 P2 小目标检测分支。
4. 实验：基线、加 LiteC2f、加 P2、完整 LiteSmall-YOLO 四组对照。
5. 应用形态：命令行图片/视频推理、检测可视化、逐类别目标计数 CSV。
6. 周期与硬件：两周；RTX 5060 Laptop GPU，约 8 GB 显存；项目环境与数据建议放在 D 盘。
7. 团队分工：A 60%、B 40%；A 负责核心模型、实验、应用、最终报告和 README，B 负责文献、数据检查、辅助脚本、图表和独立复现检查。
8. 课程合规：压缩包按原图使用 `组长姓名--报告名.zip`，同时包含 Word 和 PDF；如教师发布更正则以最新正式通知为准。
9. 报告与仓库：报告正文给出公开仓库 URL，提交前在未登录环境验证 public；README 按课程要求的五节组织；课程模板放到 `docs/report/人工智能课程报告模板.docx` 后套用。
10. 完整复现：B 在干净环境通过 README 至少完整复现一组实验，包含数据准备、训练、评估和指标对照，不只做样例推理。
11. 数据划分：VisDrone 直接按文件名中的序列标识分组，禁止同一序列跨训练、验证或测试集合。
12. 模型约束：LiteC2f 替换 YOLOv8n 全部 8 个 C2f 中 Bottleneck 的两个 3×3 卷积；P2 分支在 n 规模下输出通道不超过 32，预检不通过时先降到 16，仍不满足则最终模型采用 E1。
13. AI 使用合规：登记实际使用的全部大模型工具，按报告第八章四项建立映射；A 的 Codex 交互尽量保存真实截图，按 A 的决定不再要求 B 提供 WorkBuddy 截图；所有文字、提交和 PR 记录均不伪造，不把辅助生成内容写成独立完成。

## 需要继续记录的材料

- 后续每一轮与 Codex 的提示词、答复和是否采纳。
- 大模型参与代码实现、调试、文档撰写和结果分析的具体文件与提交记录。
- 如继续使用 Codex，保留真实交互记录或截图；WorkBuddy 使用事实以 B 的文字交接、原始提示词、commit、PR 和复现记录留痕，不再要求 B 补截图。
- 按报告第八章四项汇总：①工具名、②环节/提示词/交互记录、③辅助占比与作用、④优势与问题。
- 大模型辅助工作的实际占比，以及组员独立完成的核心设计和实验分析；占比在项目完成后按提交和任务证据估算。
- 记录使用大模型过程中出现的错误、局限和人工修正过程，包括 WorkBuddy 的“单横线”建议经原图核验后未采纳。

## 当前状态

- Task 1–10 的代码、数据准备、四组 50 epoch 训练、测试集评估、稳态 FPS、图表、推理 Demo、结果资产和独立复现均已完成；最新已提交文档为 `c3e6c87 docs: finalize report and reproduction records`。
- B 的 Task 3、Task 8、Task 9 和 Task 10 均已通过 PR 合并；B 使用 WorkBuddy 的事实已记录，按 A 的决定不再要求 B 提供界面截图。
- VisDrone 归档、`yolov8n.pt`、固定序列划分、预检结果和四组模型指标均已核对；A 的划分结果与 B 一致。
- 严格按预设标准没有改进模型完全达标：E1 是最轻候选（参数 -27.41%、GFLOPs -24.60%），但 `mAP50-95` 下降 1.30 个百分点，超过 1.0 个百分点阈值；E2 精度最高但更重更慢；E3 两项均不占优。
- `README.md`、`docs/ai-usage-log.md` 和 `docs/reproducibility.md` 保留在公开仓库；最终课程报告 Word/PDF 已移至仓库外“人工智能小组作业_提交材料”目录单独提交，报告封面中的班级、指导教师、学号等个人信息仍待 A 填写。
- Task 10 已在独立 Python 3.12.10 环境中完成并合并，`docs/reproducibility.md` 已入库；结果为 PASS，两项 mAP 在 ±0.5 个百分点容差内，FPS 三次实测存在波动。
- Codex 真实交互截图可按实际情况保存；WorkBuddy 截图不再作为交付要求，不以生成内容替代真实记录。
- 公开仓库已建立：`https://github.com/Hong-Xinzhi/litesmall-yolo`；最终未登录访问检查、压缩包 `组长姓名--报告名.zip` 和课程平台提交尚未完成。
- 实际贡献比例和报告最终表述必须由 A、B 结合 Git 记录与实验日志核实。
