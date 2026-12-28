<div align="center">
  <a href="docs/assets/banner.svg"><img src="docs/assets/banner.svg" alt="research-max：证据优先科研技能库 Banner" width="100%"></a>
  <p><b>简体中文</b> · <a href="README.en.md">English</a></p>
  <p>
    <a href="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml/badge.svg"></a>
    <a href="https://github.com/let778750-cpu/research-max/releases/tag/v0.3.0"><img alt="Release v0.3.0" src="https://img.shields.io/badge/release-v0.3.0-2563EB"></a>
    <a href="#许可证"><img alt="License: MIT (2 scripts CC BY-NC 4.0)" src="https://img.shields.io/badge/license-MIT%20(2%20scripts%20CC%20BY--NC%204.0)-2ea44f"></a>
    <a href="https://agentskills.io/specification"><img alt="Agent Skills Spec" src="https://img.shields.io/badge/Agent%20Skills-spec%20validated-0ea5e9"></a>
    <a href="https://www.python.org/"><img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB"></a>
  </p>
  <p>
    <a href="#30-秒安装">30 秒安装</a> ·
    <a href="#七项技能与即试提示词">七项技能</a> ·
    <a href="#离线画廊与真实自检">图库与自检</a> ·
    <a href="#搭配研究基座使用">基座搭配</a> ·
    <a href="#多模型独立研究与匿名互审">多模型互审</a> ·
    <a href="#与同类方案对比">同类对比</a> ·
    <a href="#能力边界">能力边界</a> ·
    <a href="#许可证">License</a>
  </p>
</div>

**research-max 是一套给 AI 编码与研究助手的证据优先科研技能库**：七项可独立使用的技能（选题与文献核验、实验与复现关卡、论文/学位写作、科研绘图、报告与答辩、结论交付、投入止损），配套不联网、不调用模型的离线检查脚本、可直接套用的“领域基座工作区”模板，以及可选的多模型独立研究与匿名互审程序。

> **Evidence-first Agent Skills for scientific research.** Thin, self-contained skills with offline linters, full-text pause gates, isolated multi-model peer review, and reproducible base-workspace templates — for Claude Code, Codex, Cursor, Gemini CLI, Kimi Code, Antigravity, and more.

它不是什么：**不是全自动论文工厂，不替你决定科学结论，也不把“机械检查通过”包装成“研究已经成立”**。在零成本离线多模型演练里，连封存归档完整性校验全绿时，保管程序返回的字段也是 `"accepted": false`——**接不接受结论，永远由研究者说了算**。

---

## 为什么不是“又一个论文生成器”：痛点与差异点

| 科研中的真实痛点 | 常见 AI 工作流的失效方式 | research-max 的做法 |
|---|---|---|
| 文献只读到摘要就开始下结论 | 把二手摘要或常识补全写成“原文证明”，引用幻觉或夸大 | `research-topic` **D8 全文硬前提**：依赖全文的精读必须先本地落盘全文并转为可用 Markdown；缺件合并成一次简报、标注统一补交路径并**暂停本线**，不拿摘要顶替 |
| 实验边做边改口径，失败结果悄悄消失 | 反复试到显著为止，只汇报最好的一次运行 | `research-execution` **先冻结协议与验收条件**、测试集/调参数据隔离、保留负结果与原分母；离线工具记录任务、计划修订与文件哈希快照 |
| 正文越改越像 AI，越改越防御 | 堆砌“值得注意的是/综上所述/仅供参考”，或删掉必要限定词 | `paper-writing` 正向句段工法与成稿审计分离；`reply_lint`/`ai_tone_detect` 分级提示候选，**不改事实、不反推作者是不是 AI**，X 级已否决特征绝不误改 |
| 图在屏幕上好看，投出去字号/灰度出问题 | 位图拉伸、期刊栏宽不对、颜色唯一编码灰度不可读 | `figure-craft` 期刊预设 + **两层检查**：出图前版面几何自检（`layout_audit`）+ 导出 PDF/SVG 后真实排印检查（`figure_lint`），自动附灰度预览与哈希清单 |
| 让几个模型互审，结果互相捧场或互相“抄作业” | 所有模型一开始就看同一份主持者摘要/笔记，或边答边看别人答案 | 可选 `integrations`：**先独立成案封存，再交换完整匿名原文互审**；逐段收件码、末项与哈希核对，故意保留失败尝试记录 |

**四个刻意做的不一样的地方：**

1. **薄入口、按需加载、单技能独立可用**　七项技能的 `SKILL.md` 入口只有 **13–29 行**（官方 Agent Skills 建议上限 500 行）。先看问题决定调哪一项，再按技能内规则地图只读需要的 `references/`。不需要为了画一张图而跑完一整套“35 阶段流水线”，也不必一次性安装全部七项。
2. **离线机械检查是真的离线**　`research_infra.py`、`writing_lint.py`、`prose_audit.py`（默认模式）、`figure_lint.py`、`figstyle.py`、`reply_lint.py`、`ai_tone_detect.py` 只读本地文件、不联网、不调 LLM、不改被检原件。检查什么、不认证什么（如 `check` 输出自带 `"本检查不认证科学正确、复核独立性、完整冻结范围或投稿合规"`），直接写在输出里。
3. **每条规则可溯源，写明适用边界与反例**　[`SOURCES.md`](SOURCES.md) 记录规则来源、采纳了什么、排除了什么和反例（例如实测中人机无差异的“句长参差”被明确列入**已否决特征、永不清理**）。它不是一本拍脑袋的“写作玄学”，也不把两篇文章的标定阈值冒充普适定律。
4. **跨端研究先封存、再匿名互审，保管程序不碰科研裁定权**　本地保管程序只做版本绑定、分段投递、收件核对和归档复算，不做最终科学裁判。跨 Harness 桥接和 GitHub 过程记录组件各自独立授权，不自动开启。

---

## 30 秒安装

技能规则本身是**纯 Markdown，零运行时依赖**。附带离线脚本在 Python 3.12+ 下运行（Python 3.10+ 基本可用，测试基线以 3.12 为准），按使用的工具安装可选依赖：

```bash
# 仅在需要使用仓库自带 Python 检查/绘图脚本时安装（纯读规则、让 AI 手动执行不需要）：
pip install matplotlib numpy pymupdf pillow jieba
# 可选深度句法分析（prose_audit --deep）另需 spaCy 模型与 textdescriptives；未装时该模式会如实提示或自动跳过
```

### 方式 A：Claude Code 插件市场（两行命令）

在 Claude Code 中直接输入：

```text
/plugin marketplace add let778750-cpu/research-max
/plugin install research-max@research-max
```

仓库根 `.claude-plugin/plugin.json` 与 `marketplace.json` 已显式声明 7 个技能目录（无需移动目录）。安装后重启会话或按客户端提示刷新技能列表即可触发。

### 方式 B：`npx skills` 一行安装（Claude Code / Codex / Cursor / Gemini / Kimi 等）

使用官方生态 CLI [`vercel-labs/skills`](https://github.com/vercel-labs/skills)（要求 **Node.js ≥ 22.20**，它会扫描本仓库根下的 7 个技能目录并读取插件清单）：

```bash
# 先只列出仓库里有哪些技能（不安装、不写文件）：
npx skills add let778750-cpu/research-max --list

# 安装到当前项目（Windows 推荐加 --copy 复制，避免符号链接权限限制；去掉 --copy 则用链接）：
npx skills add let778750-cpu/research-max -a claude-code --copy -y

# 只装其中一项技能（例如科研绘图）：
npx skills add let778750-cpu/research-max -s figure-craft -a claude-code --copy -y

# 安装到用户全局（所有项目可用），加 -g：
npx skills add let778750-cpu/research-max -g -a claude-code --copy -y
```

常用宿主的 `-a`（`--agent`）参数值与默认项目目录（来自 `vercel-labs/skills` 官方 `docs/agents.md`）：

| 宿主客户端 | `npx skills` 的 `-a` 参数值 | 默认项目内安装目录 |
|---|---|---|
| Claude Code | `claude-code` | `.claude/skills/` |
| Codex | `codex` | `.agents/skills/` |
| Cursor | `cursor` | `.agents/skills/` |
| Gemini CLI | `gemini-cli` | `.agents/skills/` |
| Antigravity | `antigravity`（项目级；`antigravity-cli` 走共享 `.agents`） | `.agents/skills/` |
| Kimi Code CLI | `kimi-code-cli` | `.agents/skills/` |
| GitHub Copilot | `github-copilot` | `.agents/skills/` |

> 小提示：
> - 不要把这里的 agent ID 和 GitHub CLI 的 `gh skill install` 混用——例如在 `gh skill` 里 Kimi 的 ID 是 `kimi-cli`，在 `npx skills` 里是 `kimi-code-cli`。
> - 其他 70+ 宿主支持见 [vercel-labs/skills 文档](https://github.com/vercel-labs/skills)。
> - `npx skills` 是第三方工具，默认会发送匿名使用遥测；如不希望发送，可在运行前设置环境变量 `DISABLE_TELEMETRY=1`。

### 方式 C：GitHub CLI `gh skill install`（本机复制安装，已实测）

已安装 GitHub CLI（`gh` 2.92+ 实测）时，可以把克隆到本地的仓库按单技能复制安装（复制而非链接，并写入来源跟踪元数据）：

```bash
git clone https://github.com/let778750-cpu/research-max.git
gh skill install --from-local ./research-max figure-craft --agent claude-code
gh skill install --from-local ./research-max research-topic --agent codex
```

### 方式 D：零终端“一句话安装”（复制给 Agent 即可）

把下面这段话原样发给支持安装技能的 AI 助手（中英文任选其一）：

```text
请从 https://github.com/let778750-cpu/research-max 获取仓库（克隆或下载 ZIP 到本机临时目录），先运行 python scripts/check_docs.py 检查文档与完整性；然后把 research-topic、research-execution、paper-writing、figure-craft、report-writing、turn-report、effort-guard 这 7 个技能目录安装到我当前使用的客户端技能目录（或项目级目录）。要求：先告诉我你的目标安装路径和是否有同名技能，绝不覆盖我原有的同名技能；Windows 上优先用复制（或单技能目录 junction 挂载）而非文件符号链接；安装后确认每个 <技能名>/SKILL.md 都可读，并告诉我怎样触发它们。
```

### 方式 E：Release 技能包 ZIP / 手动拷贝（适合内网、离线机器）

1. 在 [Releases](https://github.com/let778750-cpu/research-max/releases) 下载 `research-max-v0.3.0-skills.zip`（含顶层 7 个技能目录 + `LICENSE` + `NOTICE` + `LICENSES/`，不含测试缓存）。
2. 解压后，按需把需要的技能目录拷进你的客户端技能目录（例如 `.claude/skills/` 或 `.agents/skills/`）。因为七项技能**自包含**，只拷 `figure-craft` 一个目录也能独立工作（个别跨技能共享脚本见下条说明）。
3. **跨技能共享脚本说明**：按仓库约定，`report-writing` 自身不带 Python 脚本，它的写作机械自检按名调用 `paper-writing` 的 `writing_lint.py` 和 `ai_tone_detect.py`。如果你只安装了 `report-writing` 而没装 `paper-writing`，规则正文仍可使用；当模型要用对应离线脚本时，应如实告诉你该脚本未安装，而不是假装跑过。

---

## 七项技能与即试提示词

| 技能 | 一句话解决什么 | 典型触发方式（Try saying） | 入口与核心参考 |
|---|---|---|---|
| **research-topic** | 问题重构、查新与最近邻反证、全文精读与证据综合；D8 缺文暂停 | “我想做 X，先帮我查近三年的近邻工作，重点找有没有反证。没读到全文的不要下结论。” | [`SKILL.md`](research-topic/SKILL.md) · [调研与文献综合](research-topic/references/深度调研与文献综合规范.md) · [精读核验](research-topic/references/论文精读与证据核验规范.md) |
| **research-execution** | 接续研究、冻结实验协议与 G0–G9 关卡、数据准入、统计评价、跨端交接 | “帮我把这个实验方案整理成可执行的 TASKS 和验收条件，先冻结评价指标再跑实验。” | [`SKILL.md`](research-execution/SKILL.md) · [流程与关卡](research-execution/references/流程与关卡.md) · [方案落地与任务关卡](research-execution/references/方案落地与任务关卡.md) · [统计评价](research-execution/references/统计评价与结果诊断.md) |
| **paper-writing** | 论文/学位论文/开题正文起草与修订、公式引文核对、成稿去 AI 味审计、投稿修回 | “按这篇顶会模板的口径润色我的 Method 段落，保留所有数值和限定词，改完列出前后差异和疑点。” | [`SKILL.md`](paper-writing/SKILL.md) · [句段工法](paper-writing/references/正向起草与句段工法.md) · [去 AI 味判据](paper-writing/references/成稿去AI味检测与语义判据.md) · [投稿与修回](paper-writing/references/投稿与修回.md) |
| **figure-craft** | 期刊/学位论文数据图、误差与分布表达、示意图与架构图、图件契约与导出预检 | “把这组对比数据画成双栏宽度的收敛对比图，标注中位数和 95% 区间，导出 PDF 并跑字号和灰度检查。” | [`SKILL.md`](figure-craft/SKILL.md) · [期刊版式预设](figure-craft/references/期刊与学位论文版式预设.md) · [误差与分布表达](figure-craft/references/误差、不确定性与分布表达.md) |
| **report-writing** | 非论文工作进展报告、评审材料、正式记录、答辩 PPT 与讲稿 | “把这学期的实验进展整理成组会汇报大纲和 15 分钟答辩讲稿，标出哪些结论还没有实验证据。” | [`SKILL.md`](report-writing/SKILL.md) · [非论文报告规范](report-writing/references/非论文报告写作规范.md) |
| **turn-report** | 结论先行的正式交付、重要变更说明、复杂交接与失败复盘，清除免责套话 | “这轮结果做完了，给我一份结论先行的正式汇报：把证据锚点写清楚，边界集中放在边界段，删掉客套话。” | [`SKILL.md`](turn-report/SKILL.md) · [结论优先结构](turn-report/references/结论优先汇报结构.md) · [过度防御诊断](turn-report/references/过度防御表述诊断与改写.md) |
| **effort-guard** | 资源取舍与预算分级、保护早期探索、诊断重复失败与“防御性细查”、止损判断 | “这个子问题已经改了 8 轮还不稳定，帮我判断是该继续查、换方法还是止损，哪些验证其实是在空转？” | [`SKILL.md`](effort-guard/SKILL.md) · [过度补偿诊断](effort-guard/references/过度补偿诊断与止损判据.md) · [探索预算保护](effort-guard/references/探索预算与发散保护.md) |

<details>
<summary>展开查看：七项技能的完整可复制提示词（中文 + English）</summary>

**1. research-topic — 选题与文献核验**

```text
[中文] 请用 research-topic 技能处理这个候选方向：<一两句话描述方向与场景>。先做问题拆解与近邻反查，列出最接近的 3–5 类工作和各自局限。凡是要依赖全文才能判断的细节，先获取并精读全文 Markdown；必需全文拿不到的按 D8 合并成一份缺件清单（题名、DOI/链接、统一存放路径）并暂停该线，不要拿摘要充数。最后给出“值得做 / 已被做掉 / 需要改问题”的判断与证据位置。
[English] Use the research-topic skill on this candidate idea: <1–2 sentences>. Decompose the question and search for nearest neighbors and counter-evidence, listing 3–5 closest lines of work and their limitations. For any detail requiring full text, obtain and read full text converted to Markdown first. If required full texts are unavailable, follow D8: merge missing items into one briefing (title, DOI/link, single drop path) and pause that line instead of relying on abstracts. Conclude with pursue / already done / reframe, each tied to concrete evidence locations.
```

**2. research-execution — 实验设计、冻结与复现**

```text
[中文] 请用 research-execution 技能把下面的实验想法落到可执行协议：<描述实验想法、数据与算力约束>。先区分哪些已经在探索阶段看过、哪些必须作为隔离测试集；写明评价指标、基线/对照、随机种子与重复次数、失败判据，并映射到适用的 G0–G9 关卡。帮我初始化或更新项目的 TASKS.md（不要手编验收通过状态），指出哪些信息缺失需要我确认，不编造资源数字。
[English] Use research-execution to turn this experimental idea into an executable protocol: <idea, data, compute constraints>. Separate exploratory observations from held-out test data. Specify metrics, baselines/controls, seeds and repetitions, failure criteria, and applicable G0–G9 gates. Create or update TASKS.md (never fabricate acceptance status), list missing decisions I must confirm, and never invent resource numbers.
```

**3. paper-writing — 论文起草、润色与去 AI 味审计**

```text
[中文] 请用 paper-writing 技能处理下面的稿件/段落：<粘贴或给出文件路径>，目标期刊/学位论文模板是 <模板或 null 待填>。先核对主张、数字、公式符号与引文是否互相一致，再按句段工法做最小必要修改。如果是成稿冻结后的去 AI 味任务：先跑检测并交“改前报告”等我确认，只改确认的 A/B 级项，不动结构、不删必要限定、不碰已否决特征；不要宣称能证明文本出自 AI。
[English] Use paper-writing on this manuscript/paragraph: <paste or path>, target venue/template: <template or null>. Check claim–number–formula–citation consistency first, then apply minimal edits following sentence/paragraph craft rules. For post-freeze de-AI-tone cleanup: run detection and present a before-report for my confirmation first; change only confirmed items, keep structure and necessary qualifiers intact, leave vetoed non-signals alone, and never claim to prove AI authorship.
```

**4. figure-craft — 出版级科研图**

```text
[中文] 请用 figure-craft 技能把这组数据/结果画成论文图：<数据文件或数值>。目标期刊预设 <nature / ieee / aiaa / elsevier / cn-journal / thesis>，栏宽 <single / double>，语言 <zh / en>。先写清这张图要回答的一个科学问题和图件契约（误差棒/区间代表什么、样本量 n、是否合成示例数据），再选图型出矢量 PDF/SVG，并用导出后的 PDF 跑 figure_lint、检查灰度可读性。数据图优先用模板或配方结构改造，并在 manifest 的 sources 里登记真实数据来源。
[English] Use figure-craft to plot this data for a paper: <data file or values>. Target profile <nature / ieee / aiaa / elsevier / cn-journal / thesis>, width <single / double>, language <zh / en>. State the single scientific question and figure contract first (what error bars/bands mean, sample size n, whether data is synthetic), then produce vector PDF/SVG, run figure_lint on the exported PDF, and check grayscale readability. Record real data provenance in the manifest sources.
```

**5. report-writing — 非论文报告与答辩演示**

```text
[中文] 请用 report-writing 技能把以下材料整理成 <工作进展报告 / 项目评审材料 / 毕业答辩 PPT 大纲与逐页讲稿 / 学术报告讲稿>：<材料位置或要点>。听众是 <听众背景>，时长/篇幅 <约束或 null>。严格区分“已验证结论”“当前倾向解释”和“待验证假设”，每页/每节给出明确的论点句与支撑图表位置；涉及文本自检时用 paper-writing 的离线脚本并注明结果范围。
[English] Use report-writing to turn these materials into a <progress report / review dossier / thesis defense slide outline + speaker notes / talk script>: <materials>. Audience: <audience>, length/time budget: <budget or null>. Keep verified conclusions, working interpretations, and open hypotheses distinct; give each slide/section a claim-led message with supporting figures, and note the scope of any offline text checks used.
```

**6. turn-report — 证据锚定的正式交付**

```text
[中文] 请用 turn-report 技能为刚才这一轮工作写正式交付汇报（或者先只给框架示例）。要求：第一句就是核心结论；关键数字、代码位置或文件给出可核查锚点；所有局限、未做的验证和不确定性集中放进“边界与未做”段落，正文里不要反复出现“仅供参考/可能存在/一定程度上”；如实写明哪些是实际运行得到的、哪些尚未重跑。写完后可用 turn-report 的 reply_lint.py 自检并附上真实退出码。
[English] Use turn-report to write a formal delivery report for the work just completed. Lead with the core conclusion in the very first sentence; attach verifiable anchors (numbers, file/code locations) to key claims; consolidate all limitations, untested assumptions, and uncertainties into a dedicated "Boundaries / Not done" section without sprinkling hedging boilerplate throughout; state explicitly what was actually run vs not rerun. You may self-check with turn-report's reply_lint.py and report its real exit code.
```

**7. effort-guard — 投入权衡、止损与保护探索**

```text
[中文] 请用 effort-guard 技能帮我评估当前的投入处境：<描述已投入时间/算力、已尝试的修复、卡住的现象、Deadline 或预算约束>。区分三种情况：① 这是早期探索必须交的学费，不该过早掐死；② 这是同类失败反复发生、需要先改变方法或诊断假设；③ 这是低增益的防御性细查，继续投入也不会改变结论。给出继续 / 转向 / 暂停的触发条件与预算上限（缺约束的地方标 unknown，不替我编预算数字）。
[English] Use effort-guard to assess my current resource trade-off: <time/compute already spent, fixes tried, failure pattern, deadline or budget constraints>. Separate three cases: (1) necessary early exploration that should not be killed prematurely; (2) repeated failure modes requiring a method or hypothesis change; (3) low-yield defensive over-checking that cannot change the conclusion. Propose explicit continue / pivot / pause triggers and budget caps, marking unknown constraints as unknown instead of inventing numbers.
```

</details>

---

## 离线画廊与真实自检

下面这些图**不是效果图，也不是拿别人的论文图来示意**：它们全部来自本仓库 `figure-craft/templates/recipes/` 自带配方的**固定随机种子合成数据**（非真实实验结果），在本地离线生成矢量 PDF/SVG、300 DPI 预览图、灰度图和逐文件 SHA-256 溯源清单（`.manifest.json`），并已上传原始 `layout_audit` 和 `figure_lint` 报告供你核查。想自己复现，运行 `python scripts/build_gallery.py` 即可。

### 1. 主画廊（Nature 单栏预设，6/6 同时通过 `layout_audit` 与导出后 `figure_lint`）

| 收敛中位数 + 95% bootstrap 带 | 多水平响应分位区间 | 组间样本点与均值区间 |
|---|---|---|
| [![收敛曲线](docs/assets/gallery/convergence.preview.png)](docs/assets/gallery/convergence.pdf) | [![响应区间](docs/assets/gallery/response_band.preview.png)](docs/assets/gallery/response_band.pdf) | [![组间分布](docs/assets/gallery/group_comparison.preview.png)](docs/assets/gallery/group_comparison.pdf) |

| Friedman 临界差异图（CD） | 资源窗口与调度冲突 | 配对前后与个体差值（双联） |
|---|---|---|
| [![CD 图](docs/assets/gallery/cd_diagram.preview.png)](docs/assets/gallery/cd_diagram.pdf) | [![甘特冲突图](docs/assets/gallery/gantt.preview.png)](docs/assets/gallery/gantt.pdf) | [![配对比较图](docs/assets/gallery/paired.preview.png)](docs/assets/gallery/paired.pdf) |

> 汇总报告：[导出后 `figure_lint` 报告（`exit_code: 0`）](docs/assets/gallery/reports/figure_lint-main.txt) · [画廊完整索引与每张图的 manifest 链接](docs/assets/gallery/README.md)

### 2. 灰度打印自检与期刊预设差异

配色采用 Okabe-Ito 色盲友好基准色板，并叠加**线型（实线/虚线/点线）与标记（圆/方/三角）冗余编码**——所以同一配方在黑白激光打印下依然能分清三条曲线；同时自检器仍会如实报告灰度亮度差提示供人工判断。

| Nature 彩色预览 | Nature 灰度打印模拟（自动生成的 `.gray.png`） |
|---|---|
| ![彩色收敛曲线](docs/assets/gallery/convergence.preview.png) | ![灰度收敛曲线](docs/assets/gallery/convergence.gray.png) |

同一个 `convergence.py` 配方，只切换 `--profile` 和 `--lang`，自动适配不同期刊的栏宽、字体族、字号下限与语言习惯（IEEE 的 Times New Roman 与中文期刊的宋体 + 西文 Times New Roman 均通过各自预设 `figure_lint`）：

| Nature（英文 · Arial 7pt 基准） | IEEE（英文 · Times New Roman 8pt 基准） | 中文期刊（中文宋体 + 数字 Times New Roman） |
|---|---|---|
| ![Nature 预设](docs/assets/gallery/convergence.preview.png) | [![IEEE 预设](docs/assets/gallery/presets/ieee/convergence.preview.png)](docs/assets/gallery/presets/ieee/convergence.pdf) | [![中文期刊预设](docs/assets/gallery/presets/cn-journal/convergence.preview.png)](docs/assets/gallery/presets/cn-journal/convergence.pdf) |

### 3. 离线终端卡：不是手编 PASS，是真实命令输出

下面这张图由 `scripts/build_visuals.py` 在临时沙盒里**真实运行** `research_infra.py`、绘图配方、`figure_lint.py` 和 `reply_lint.py` 后按捕获输出绘制。完整未删减的命令、JSON 和退出码见 [`demo-terminal-transcript.txt`](docs/assets/demo-terminal-transcript.txt)。

<p align="center">
  <img src="docs/assets/demo-terminal.svg" alt="真实离线命令输出终端演示卡：任务初始化与检查、图件版面与 PDF 自检、汇报证据锚点与套话拦截" width="100%">
</p>

### 4. 自检器也会“说不”：两个真实拦截反例

很多工具的 demo 只展示绿灯。这里专门展示两个**自检器当场判失败**的真实案例（完整文件和报告在 [`docs/assets/gallery/audit-cases/`](docs/assets/gallery/audit-cases/README.md)，可用同一脚本离线复现）：

- **出图自检通过了，导出 PDF 却被 `figure_lint` 拦下字号不足**：`pareto` 配方在出图前 `layout_audit` 报“未发现可机械判定的版面问题”，但导出 PDF 后 `figure_lint` 检出最小字号 **4.90 pt < Nature 下限 5 pt**，结论“未通过，按规则不得交付”（[原始 `figure_lint.txt`](docs/assets/gallery/audit-cases/pareto-min-font/figure_lint.txt)）。原因是 matplotlib 的数学上下标在 7 pt 基准字号下按约 0.7 倍缩放渲染成了 4.9 pt——内存中的 `Text` 字号检查看不到，**只有查导出后的 PDF 才抓得到**。这说明两层检查各司其职、缺一不可。
- **把默认双栏配方强塞进单栏，画布出界被当场拦下**：`residual_diagnostics` 配方设计的默认栏宽是双栏（`default_width="double"`）。如果强行传 `--width single`，长轴标签 `Standardized residual` 越出画布，`layout_audit` 直接返回 `exit 2`（[单栏失败报告](docs/assets/gallery/audit-cases/residual-diagnostics-single-wrong/layout_audit.txt) vs [双栏正确用法报告](docs/assets/gallery/audit-cases/residual-diagnostics-double-correct/layout_audit.txt)）。

---

## 搭配研究基座使用

如果你的研究不止写一篇论文，而是要在本机长期维护一个领域的文献库、多个子课题、领域仿真/求解代码和跨周跨月的研究状态，推荐把 `research-max` 当作**方法库层**，在外面套一个自己的**私有领域基座工作区**（我们不公开你的私有基座，仓库里给的是可复用的**空白脱敏模板** `base-template/`）。

<p align="center">
  <img src="docs/assets/pairing-architecture.svg" alt="research-max 与领域基座四层搭配架构图" width="100%">
</p>

> 完整中英文指南与 Mermaid 源码：[基座搭配指南（中文）](docs/pairing-with-base.md) · [Pairing guide (English)](docs/pairing-with-base.en.md) · [配对模板说明](base-template/README.md) · [Mermaid 源码](docs/diagrams/pairing-architecture.mmd) · 单项目轻量接入可只用 [`project-agents/AGENTS.md`](project-agents/AGENTS.md)（[接入说明](project-agents/README.md)）。

### 基座搭配的六个核心思想（从长期多模型科研工作区提炼）

1. **薄常驻宪法 + 按需方法路由**　根 `AGENTS.md` 只放角色区分、独立判断、D8 与授权底线和七技能路由（复用 `project-agents/AGENTS.md`，约 45 行）；Claude Code 的 `.claude/CLAUDE.md` 第一行写 `@../AGENTS.md`，`GEMINI.md` 指回同一根规范——所有客户端读同一套规则，不各维护一份。上下文压缩或换窗后，先核用户当前问题与最新修正，再查 `TASKS.md`，必要时定点回查本场用户原话，不被同源摘要互相“证实”误导。
2. **扁平单技能挂载（junction / `--copy`）**　把 7 个技能目录**分别**挂载到基座的 `.claude/skills/<skill>` 和 `.agents/skills/<skill>`，而不是把仓库根（含 `docs/`、`integrations/`）直接塞进 skills 目录。用 `base-template/link_skills.py`：Windows 目录 junction 免管理员权限、跨本地盘可用；**整批预检，任一目标已有你手工建的同名目录就全部不动**；支持 `--check` 只读检查和 `--unlink` 安全卸载（只卸脚本自己创建且未被你改指向的项），并自动维护基座 `.gitignore`。
3. **中央文献库 × D8 缺文暂停 × 中性供件**　文献库用 `catalog.json` + `stable_id` 做唯一题录，同一研究的预印本/会议版/期刊版归并进 `versions`（避免同一成果算成三篇独立证据）；每条目存 `source.pdf`、带物理页锚点的 `fulltext.md` 和 `conversion.json`（源/全文 SHA-256 与页审计），`notes.md` 只在真读过才写。**给受邀独立研究模型供件时，导出“原件 + 同版全文 + 只含身份/页数/哈希的中性清单”，严格剥离 `notes.md`、阅读状态、批注和你的评价**——不让主持者的预筛观点替受邀者做判断。必需全文缺失按 D8 合并缺件一次简报并暂停，用户补齐核验后再续。
4. **三层记录分离 + 研究记忆 Vault 盲审隔离**　① 对话原文只读归档（回答“当时怎么说的”）② 项目 `PLAN.md`（已采纳设计与理由）/ `TASKS.md`（唯一进度源）③ 可选洞见与线索游标库（只放未立项灵感、搁置假设、关键分歧与重要负结果；工件只存路径指针，无变化零写入）。**铁律：受邀独立研究、匿名盲审和被测系统会话一律禁读禁写研究记忆库**，防止作者思路污染盲审。记忆层可自建 Markdown Vault，也可接公开工具 `dialogue-trace`。
5. **领域确定性执行框架：LLM 提案，程序提交**　如果你的领域有求解器、仿真器或规划系统，让 LLM 负责需求消歧、建模提案、方法候选和结构化失败解释；让**确定性验证器 + 事务提交**负责改状态——被测系统中的 LLM 不直接写状态库或执行记录。默认 offline/fake 配置跑工程回归，且把**工程自检通过、真实模型运行成功、物理/科学指标有效**分开举证；多 Agent 增量必须与同等数据/工具/预算条件的经典工作流和单 Agent 公平对照。
6. **投稿与评审经验库：按问题查反例，不把个案变教条**　当遇到“局部成功外推全程”“系统对比分不清部件贡献”“评分权重一改排名翻转”“评审意见与正式决定不一致”等问题时，按问题索引查对照案例（正反案例都查，避免幸存者偏差）；区分编辑拒稿/外审拒稿/主动撤稿/重投/录用/发表后更正，合并同源多稿多轮审稿关系，按“案例线索 → 条件性提醒 → 通用方法”三级分级入库。公开模板只给空白结构，不带任何真实私有案例。

### 5 分钟搭出你自己的基座骨架（在临时或新目录试，不动你现有项目）

以本仓库已克隆到 `<research-max路径>`、你新建的私有基座目录为 `<基座根>` 为例（占位符请连尖括号一起替换）：

```powershell
# Windows PowerShell（复制模板 + 挂载技能 junction，全程不需要管理员权限）
$repo = '<research-max路径>'
$base = '<基座根>'
New-Item -ItemType Directory -Force -Path $base | Out-Null
if (-not (Test-Path "$base\AGENTS.md")) { Copy-Item "$repo\project-agents\AGENTS.md" "$base\AGENTS.md" }
if (-not (Test-Path "$base\README.md")) { Copy-Item "$repo\base-template\workspace-README.template.md" "$base\README.md" }
New-Item -ItemType Directory -Force -Path "$base\.claude" | Out-Null
if (-not (Test-Path "$base\.claude\CLAUDE.md")) { Copy-Item "$repo\base-template\.claude\CLAUDE.md" "$base\.claude\CLAUDE.md" }

python "$repo\base-template\link_skills.py" --root $base --check   # 先只读检查（首次会提示尚未挂载，退出码 1 属正常）
python "$repo\base-template\link_skills.py" --root $base            # 挂载全部 7 个技能并写 .gitignore
python "$repo\base-template\link_skills.py" --root $base --check    # 复核全部就位（exit 0）
```

macOS / Linux 只需换成 `mkdir -p`、`cp -n` 后运行同一条 `python3 "$repo/base-template/link_skills.py" --root "$base"`。挂载脚本其余参数（`--skills`、`--copy`、`--unlink`、`--repo`）见 [base-template 文档](base-template/README.md) 或 `python link_skills.py --help`。

### 公开生态：四个可独立选用的姊妹项目

下面四个都是**公开仓库**，各自独立安装、许可证不同，按你需要的环节自由组合（不强制绑定）：

| 项目 | 许可证 | 它负责哪一环 | 在本体系里的位置 |
|---|---|---|---|
| [**research-max**](https://github.com/let778750-cpu/research-max)（本仓库） | MIT（2 个 `ai_tone` 脚本 CC BY-NC 4.0） | 七项科研方法规程、离线检查、基座模板、多模型隔离研究与匿名互审 | 方法层与协作治理核心 |
| [**transfer-plus**](https://github.com/let778750-cpu/transfer-plus) | AGPL-3.0 | Zotero 论文中文双语对照 PDF：BabelDOC 本地排版、公式矢量保留、文件不出本机，任意 OpenAI 兼容翻译接口 | 阅读侧辅助理解原文；原件与全文仍按 `research-topic` / D8 规范入库核验 |
| [**dialogue-trace**](https://github.com/let778750-cpu/dialogue-trace) | MIT | 面向 Codex 的跨任务科研记忆与研究时间线 skill（保留原始消息与证据，可选 Obsidian 时间线） | 可作基座“研究记忆层”的现成实现（其当前 preview 注明仅支持 Codex on Windows；接入时仍遵守受邀/盲审禁读规则） |
| [**autofigure**](https://github.com/let778750-cpu/autofigure) | MIT | 把论文插图 PNG 重建为原生可编辑 PowerPoint（文字与公式可再编辑），带哈希绑定与质量指标审计 | 接在 `figure-craft` / `report-writing` 之后做可编辑 PPT 重建与质量审计（工具处于重建与审计工具定位，复杂版式仍需人工复核） |

**一条组合起来的科研链路**：
`transfer-plus` 辅助读原文 → 入中央文献库（`research-topic` + D8）→ 灵感进研究记忆层（`memory` 模板或 `dialogue-trace`）→ `research-execution` 冻结与执行 → 可选 `integrations` 多模型独立研究与匿名互审 → `paper-writing` 成稿 → `figure-craft` 出图 → `report-writing` 做报告/PPT（需可编辑重绘时配 `autofigure`）→ `turn-report` 正式交付。

---

## 多模型独立研究与匿名互审

本仓库把跨端协作分成**两条独立的可选线路**，各组件按需授权、不自动开启：

| 线路 | 支持对象 | 适用场景 | 规则与程序入口 |
|---|---|---|---|
| **多模型独立研究与匿名互审**（`research`） | 受邀参与者：`codex`（Codex CLI）、`kimi-code`（Kimi Code CLI）、`antigravity`（Antigravity CLI，Gemini 系列）；多路可指定不同模型/思考档或同一客户端的不同配置 | 对一个关键研究判断，让 2–4 路模型各自独立取证作答、封存后交换完整匿名报告互审，保留分歧与实验复核记录 | [独立研究完整说明](integrations/独立研究.md) |
| **跨 Harness 单模块执行与记录** | Claude Code 桥接、Codex / Antigravity 独立实验、GitHub 模块记录组件 | 把明确授权的一个模块派给另一个 Harness 在独立副本执行并回收产物审核；或用 Issue/PR 记录模块推进（任务状态仍只在 Markdown） | [跨 Harness 任务执行](research-execution/references/跨Harness任务执行.md) · [跨模型研究与独立实验](integrations/README.md) · [Claude Code 桥接](integrations/claude-code/README.md) · [GitHub 记录组件](integrations/github/README.md) |

### 先花 0 成本跑一遍：零成本离线互审演练（默认模拟，不登录、不调真实模型）

你不需要先配好三个账号或掏 API 费用才能看懂它在干什么。下面三条命令在 `integrations/` 目录下用 Python 3.12 运行（`$out` 设为一个尚不存在的新目录）：

```powershell
cd <research-max路径>\integrations
$out = Join-Path $PWD '<临时演练目录>'
python -B offline_study.py --out $out
python -B codex/bridge.py research --root (Join-Path $out codex) --id trial --verify-zip
python -B antigravity/bridge.py research --root (Join-Path $out antigravity) --id trial --verify-zip
```

真实输出要点（我们刚在本机跑过，全部 `exit 0`）：
- `offline_study.py` 同时演练了 **Codex 主持**和 **Antigravity 主持**两个方向的独立研究 + 匿名互审流程：使用合成文献和两组不同数据，参与者由脚本模拟（`"simulated_participants": true`、`"clients_called": false`），每方经历 **2 轮互审**，过程中**故意制造并保留 2 次失败尝试**（`"failed_attempts": 2`）——失败不会被擦掉。
- 两端各自生成 `trial.zip` 归档包，`--verify-zip` 离线核对 **`"integrity": "ok"`、`"entries": 149`**（包内 149 个文件逐一验哈希），且不执行包内代码。
- 返回结果里明确写着 **`"accepted": false`**：程序只证明“归档完整、投递与互审过程按规程发生”，**绝不自动授予科学验收**。你可在各主持目录打开 `trial/问题归纳.md`、`trial/原始记录.md` 和 `实验索引.md` 亲自翻看。

### 日常怎么用：主用窗口里直接说自然语言

安装好 `research-max` 和对应客户端桥接后，你不需要手写 JSON 任务文件，直接在主对话里说，例如：

> - “这轮用 Codex 和 Kimi 独立讨论一下我这个方法假设是否成立，Kimi 思考开 max。先各自独立写，别互相看。”
> - “这次加上 Gemini，三路都读同一批 PDF 原件，全部交卷封存后再互审两轮。”
> - “只要 Codex 一个外部路，帮我核查这张对比表里的归因结论能不能站得住。”

主持端会把当轮选择写入本场任务的 `participants`（只留在本地保管端），先运行 `research --list` 查看本机可用配置。要查本机可选项可在 `integrations/` 目录运行：

```powershell
python -B codex/bridge.py research --list
python -B kimi-code/bridge.py research --list
python -B antigravity/bridge.py research --list
```

只有当你明确允许跨端、材料外发和完整匿名互审、并确认所选账户可用且授权有效后，主持人才能加 `--live` 派发真实客户端；不加 `--live` 不会调用外部模型。完整参数（`--rounds`、`--web`、分段帧长 `--frame-bytes`、超时与断点续跑 `--progress` 等）见 [`integrations/独立研究.md`](integrations/独立研究.md)。

### 诚实边界与已测版本（请务必读）

- **已实测过的客户端 CLI 版本**（来自 [`CHANGELOG.md`](CHANGELOG.md) 原始记录，超出这些版本的兼容性需自行核对）：
  - Codex CLI **0.179.0**（含一次获准真实短调用 `gpt-6.3-astra`、native web 事件与多轮离线回放测试）
  - Kimi Code CLI **2.11.1**（含一次获准真实短调用 `k3.1-pro` max 与回环协议核对）
  - Antigravity CLI **1.5.32**（Windows 安装校验与桥接接入验证；最近一次互审记录中未再调用 Gemini 真实账户）
  - 本机桥接离线测试也覆盖 `integrations/claude-code`（单模块执行桥接）与 `integrations/github`（本地 bare 远端 + 模拟 API，不访问真实 GitHub）。
- **默认离线/模拟，不花额度**：只有显式 `--live`（或 `experiment --approve`）才会调用真实账户并消耗该账户额度；程序禁止追加购买额度。
- **目录隔离不等于操作系统级安全沙箱**：临时工作目录、junction 和“禁读提示”不能阻止一个拥有本机磁盘权限的进程去翻其他目录。需要防恶意或强隔离场景时，必须自行验证真实 OS/容器沙箱边界；未验证前只用模拟或获准手工交接。同一模型的多个会话也不自动构成“独立模型”互证。
- **一致不等于正确**：多路模型意见一致可能只是共享了同一个错误前提。程序仍检查可能使结论反转的共同前提、核对具体数值和反例，但最终科学判断权与责任归研究者。外部模型的公开网页检索状态只按实际回执记录，未开启 `--web` 时不得据模型自述宣称已联网。

---

## 与同类方案对比

这个赛道已经有不少优秀项目。坦白说，**如果你的主要需求是生物医学数据库调用或想抄一套标准化流水线模板，下面这些项目可能是更合适的首选**——`research-max` 的优势在另一组取舍上（以下信息基于 2026-12 查阅各公开 README 的结构性描述，星数随时间变化故不列固定数字）：

| 项目 | 定位与结构 | 证据/全文与核验边界 | 离线机械工具 | 多模型独立与匿名互审 | 与基座工作区搭配 |
|---|---|---|---|---|---|
| **research-max**（本项目） | 7 个自包含薄技能（入口 13–29 行）+ 离线检查 + 基座模板，领域中性 | **D8 必需全文硬暂停**、协议冻结、证据锚点；`SOURCES.md` 写明边界与已否决特征 | **强**：任务哈希、版面/PDF 字号灰度、写作节奏与信息守恒、汇报锚点与套话（纯本地） | **内建保管程序**：先封存独立成案 → 完整匿名原文互审 → 逐段收件码与末项核对；0 成本模拟演练；`accepted:false` | **内建**空白基座骨架、跨平台挂载脚本、三层记忆隔离与中性供件规范；主体 MIT |
| [K-Dense `scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills) | 大型领域技能库（官方自述 177 个技能 + 100+ 科学数据库），强项在生物、化学、医学、药物发现等具体工具链 | 偏重领域工具与 API 工作流规范 | 偏各领域自带脚本 | 非其核心定位 | **可与本项目叠加使用**：需要专业数据库/生信技能时用 K-Dense，需要中文论文核验、实验关卡与证据审计时用 research-max |
| [Imbad0202 `academic-research-skills`（ARS）](https://github.com/Imbad0202/academic-research-skills) | 5 个论文全流程技能、多模式与审稿/修回角色，强调“AI is your copilot, not the pilot”，Claude Code 集成深 | 有分阶段人工确认门与引用忠实度/一致性检查（如确定性引文核验门） | 有契约审计与部分确定性核验脚本 | 主要为内置评审角色与多轮修订管线，非外部异构 CLI 匿名互审保管 | 面向论文产出管线（非生物医学 API 集）；CC BY-NC 4.0 许可（非商业限制） |
| [mikubaka88 `CCFA-Skills`](https://github.com/mikubaka88/CCFA-Skills) | 面向 CCF-A 论文故事线与发表打磨的中文技能族，强调只加载当前所需能力 | 强调文献事实、实验数字与正文一致性；按问题选用技能 | 有图件/一致性辅助脚本；流程图采用生图模型三阶段路线 | 多智能体辅助选题与写作打磨 | 聚焦 CCF-A 投稿打磨；本项目在独立 CLI 互审、离线全本地检查与基座接口上分工不同（其部分思路已在 `SOURCES.md` 注明并致谢） |
| [Yuan1z0825 `nature-skills`](https://github.com/Yuan1z0825/nature-skills) | 面向 Nature 风格润色与科研绘图的中文 Skill 包，网页与一句话安装传播力强 | 偏语言润色与绘图模板 | 以写作/绘图提示词与模板为主 | 非核心定位 | 偏单点润色/绘图提效；本项目覆盖查新核验 → 实验关卡 → 基座长期状态 |
| [GitHub `spec-kit`](https://github.com/github/spec-kit) | 通用软件规格驱动开发（SDD）：constitution → spec → plan → tasks | 面向软件需求与实现一致性，而非科研证据与文献原文 | 偏模板与 CLI 脚手架 | 非核心定位 | 思路相通（薄规则 + 契约前置）；可直接借用其思路管理软件工程类子项目，科研方法层仍用 research-max |
| 通用单条“帮我做科研”长 Prompt | 零安装，一段提示词走天下 | 依赖模型自觉，换会话即漂移 | 无持久化离线机械检查 | 通常同一上下文自问自答 | 无持久文件契约 |

**致谢与灵感来源**：本仓库规则的逐项来源、固定版本链接、采纳与排除项见 [`SOURCES.md`](SOURCES.md)，其中参考过 [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)、[academic-research-skills](https://github.com/Imbad0202/academic-research-skills)、[spec-kit](https://github.com/github/spec-kit)、[SciencePlots](https://github.com/garrettj403/SciencePlots)、[superpowers](https://github.com/obra/superpowers)、[lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone) 等公开项目与 Mensh & Kording、Swales CARS、Gopen & Swan、Kobak 等公开学术文献。灵感借鉴不等于代码照搬；两份有明确版权改编关系的脚本已在文件头和 [`NOTICE`](NOTICE) 单独标明。

---

## 能力边界

把边界写在显眼处，比藏在 FAQ 里更诚实。`research-max` **不能**保证以下事情：

1. **不能替你判断科学真理或替代同行评审**：`layout_audit`、`figure_lint`、`writing_lint`、`prose_audit`、`reply_lint` 全部是**机械检查**，通过只说明所检的格式、字号、节奏或锚点指标达标。程序返回 `accepted: false` 是刻意设计——实验设计是否合理、因果推断是否成立、创新是否足够，仍须由你和领域同行判断。
2. **不能自动获取所有付费墙全文或保证转换无误**：它不会破解订阅权限、不会绕过验证码，也不会替你购买文献；遇到 D8 必需全文缺失它会**停下来等你补件**，而不是假装读过。PDF 转 Markdown 后，关键公式、上下标和表格仍需回查原页。
3. **不能保证去 AI 味工具判定“是不是 AI 写的”**：`ai_tone_detect.py` 的阈值与正则源自通识中文语料研究，学术文体做了排除适配但样本仍有限；它是“改前风险候选提示”，单篇未做显著性检验不得宣称统计显著，更不能用来鉴定他人稿件的作者身份（两份脚本受上游 CC BY-NC 4.0 非商业约束）。
4. **不能保证跨客户端沙箱绝对隔离，也不能证明受邀模型“真的独立思考了”**：程序能核对材料版本、收件码、报告哈希与末项，核对不了模型内部思考过程；目录隔离不是 OS 级安全边界，跨模型一致也可能是共同偏见。同理，同模型开多个窗口不等于多模型互证。
5. **不自带账户、算力、文献数据库订阅，也不承诺论文被录用**：它不会替你创建 OpenAI/Google/Anthropic/Kimi 账户，不会替你买 GPU；安装技能不消耗模型额度，但**任何客户端真正调用模型都会消耗你自己的订阅额度或 API 费用**。也不承诺任何特定期刊的录用率或审稿结论。

---

## 仓库结构、规则三层与文档导航

### ASCII 目录树

```text
research-max/
├── README.md                      # 中文主 README（你在这里）
├── README.en.md                   # 完整英文 README
├── AGENTS.md                      # 本仓库自身的维护铁律（仅维护方法库时适用，不是你的项目规范）
├── LICENSE / NOTICE / LICENSES/   # MIT 主协议 + 2 个 CC BY-NC 4.0 脚本例外说明与全文
├── CITATION.cff                   # GitHub 引用元数据
├── SOURCES.md                     # 各规则来源、适用边界与反例（不含过程测试流水账）
├── CHANGELOG.md                   # 迁移史、实施验证、测试计数与版本过程记录
│
├── research-topic/                # 技能 1：选题、查新、全文精读与 D8 缺文暂停
├── research-execution/            # 技能 2：实验关卡 G0–G9、数据准入、统计、跨端交接与 research_infra.py
├── paper-writing/                 # 技能 3：论文/学位写作、句段工法、去 AI 味审计（含 2 个 CC BY-NC 4.0 脚本）
├── figure-craft/                  # 技能 4：期刊绘图预设、配方、版面与导出 PDF 自检
├── report-writing/                # 技能 5：非论文报告、评审材料与答辩演示（共享 paper-writing 检查脚本）
├── turn-report/                   # 技能 6：结论先行交付与 reply_lint.py
├── effort-guard/                  # 技能 7：投入止损、预算分级与探索保护
│
├── project-agents/                # 单个研究项目用的薄 AGENTS.md（R25）模板与接入说明
├── base-template/                 # 领域基座工作区空白模板 + 跨平台 link_skills.py（不是第 8 个技能）
│   ├── README.md                  # 基座模板 5 分钟上手
│   ├── workspace-README.template.md
│   ├── link_skills.py / test_link_skills.py
│   ├── .claude/CLAUDE.md / GEMINI.md
│   └── projects/ literature/ memory/ experience/
│
├── docs/
│   ├── pairing-with-base.md / .en.md   # 基座搭配完整指南（中文 + 英文）
│   ├── diagrams/                       # 架构图 Mermaid 源码
│   └── assets/                         # Banner、四层架构图、终端卡、社交预览图、离线画廊与自检报告
├── integrations/                  # 可选跨端组件：独立研究/匿名互审（codex/kimi-code/antigravity）、Claude Code 桥接、GitHub 记录
│   └── offline_study.py           # 零成本离线多模型互审模拟与归档演练
├── examples/领域示例.md            # 领域中性规则的示例化说明（航空航天、观测调度、科研互审等）
└── scripts/
    ├── check_docs.py              # 文档链接/锚点、私有路径、frontmatter、插件清单与画廊哈希自检（CI 必跑）
    ├── build_gallery.py           # 一键离线重建图库、预设对比和自检拦截反例
    └── build_visuals.py           # 一键离线重建 Banner、架构图、真实终端卡和社交预览图
```

### 总则：规则三层（沿用并保留原仓库约定）

1. **科学规范**：主张须有相称证据；保留负结果和原分母，写明单位、独立样本和关键假设；公平对照，隔离测试数据；机械检查只证明所检项目。
2. **协作偏好**：依据证据独立判断，用同行能读懂的话解释；写作与表达偏好见 `paper-writing` 示例。
3. **项目配置**：研究对象、资源、投稿和排版等依项目确定，未知填 `null`，不继承示例取值；空白配置模板见 `research-execution` 的 `templates/项目骨架/submission_profile.json`（目录骨架见 `research-execution/templates/项目骨架/`）。

更多导航：

| 文档/目录 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | research-max **自身**的仓库维护约定（修改技能前先读） |
| [SOURCES.md](SOURCES.md) | 各规则来源、适用边界与反例（规则溯源的权威台账） |
| [CHANGELOG.md](CHANGELOG.md) | 迁移说明、实施验证、测试计数与历史修复记录 |
| [project-agents/](project-agents/README.md) | 给单个研究项目用的薄 `AGENTS.md`（R25）与接入指南 |
| [base-template/](base-template/README.md) | 搭建私有“领域基座工作区”的空白骨架与挂载脚本 |
| [examples/领域示例.md](examples/领域示例.md) | 科研互审、图件、航空航天与观测调度的可选示例（正文规则保持领域中性） |
| [CITATION.cff](CITATION.cff) | 软件引用信息（GitHub 页面右侧会自动生成 BibTeX/APA） |

---

## 离线验证与测试

所有离线测试都**不访问外部账号、不调用模型、不访问真实 GitHub**（`integrations/github` 测试使用本地 bare 仓库、URL 重写与模拟 GitHub API）。

### 在本地一键自检文档与规范

```bash
python -B scripts/check_docs.py
```

### 在本地运行离线单元测试

在 Windows 上建议先设 `$env:PYTHONUTF8="1"; $env:PYTHONDONTWRITEBYTECODE="1"`（macOS/Linux 对应 `export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1`）。为避免同名 `bridge.py` 模块串扰，各套件请在**各自的工作目录**里用独立 Python 进程运行：

```powershell
python -B -m unittest discover -s research-execution/scripts -p 'test_*.py'
python -B -m unittest discover -s figure-craft/scripts -p 'test_*.py'
python -B -m unittest discover -s paper-writing/scripts -p 'test_*.py'
python -B -m unittest discover -s turn-report/scripts -p 'test_*.py'
python -B -m unittest discover -s base-template -p 'test_*.py'

# integrations/core 从 integrations/ 目录按 core 目录发现（使用 core 绝对导入）
Push-Location integrations
python -B -m unittest discover -s core -p 'test_*.py'
Pop-Location

foreach ($d in @('codex', 'antigravity', 'claude-code', 'github')) {
  Push-Location (Join-Path 'integrations' $d)
  python -B -m unittest discover -s . -p 'test_*.py'
  Pop-Location
}
```

### 实测规模（以最新一次本地全量运行和 CI 为准）

| 套件 | 工作目录 | 本地全量实测项数 | 说明 |
|---|---|---|---|
| `research-execution` | `research-execution/scripts` | 84 | Markdown 任务、计划修订、快照哈希、模块分组等 |
| `figure-craft` | `figure-craft/scripts` | 14 | 图件 PDF/SVG 字号、线宽、DPI、配色与版面自检 |
| `paper-writing` | `paper-writing/scripts` | 22 | `prose_audit`、`writing_lint` 等；其中 1 项深度句法用例需 spaCy 模型 + `textdescriptives`（未装模型时该用例自动 `skip`） |
| `turn-report` | `turn-report/scripts` | 15 | 结论先行、锚点密度、免责与模板腔正反例 |
| `base-template` | `base-template` | 9 | `link_skills.py` 挂载、预检防覆盖、只读检查、复制模式与卸载保护 |
| `integrations/core` | `integrations` | 66 | 独立研究、互审封存、分段交付、归档与末项定位 |
| `integrations/codex` | `integrations/codex` | 9 | Codex JSONL 回放离线测试 |
| `integrations/antigravity` | `integrations/antigravity` | 18 | Antigravity 离线 fixture 测试 |
| `integrations/claude-code` | `integrations/claude-code` | 41 | Claude Code 桥接离线测试（含 8.3/junction 别名路径下派发记录识别回归） |
| `integrations/github` | `integrations/github` | 25 | 本地 bare 仓与模拟 API（最慢一组，约 4 分钟） |
| **合计** | 10 个独立进程 | **303** | 完整依赖本机环境 **303/303 通过、0 跳过**；GitHub Actions Windows 上未装 spaCy 模型时 **303 项被发现（302 通过 + 1 跳过）** |

> **再次强调**：上述测试只证明**软件脚本、格式检查与本地保管流程**按预期工作，**不构成任何科研方法的科学有效性验收**。

CI 配置见 [`.github/workflows/ci.yml`](.github/workflows/ci.yml)（`permissions: contents: read`）：Ubuntu 任务跑 `check_docs.py` 和官方 `skills-ref==0.1.1` 对七项技能的规范校验；Windows 任务安装离线依赖并运行上述全部 10 组测试。

---

## Roadmap（计划但未实现，不提前宣称）

- **评估接入 Agent Plugins 1.0.0 标准打包**：当前 Agent Plugins 规范（`plugin.json` schema 为 `additionalProperties: false` 且不含自定义 `skills` 字段）默认按 `skills/` 子目录约定发现技能，而本仓库保持七技能在根目录平铺。在决定是调整目录还是等待规范支持显式路径前，根目录暂不加不合规的根 `plugin.json`（Claude Code 插件市场已通过 `.claude-plugin/` 正常工作）。
- **英文规则细则选译**：目前 7 个 `SKILL.md` 的 frontmatter 已是中英双语触发，正文规则为中文（英文 Agent 可正常阅读中文规则）。计划优先翻译最常用的离线工具使用说明与基座模板说明，而不是一次性机翻全部细则导致术语漂移。
- **发布 Zenodo 存档 DOI**：未来在 Zenodo 开启 GitHub 集成后为正式版本生成 DOI 并补进 `CITATION.cff`（目前**不编造 DOI**）。
- **真实沙箱边界验证清单**：针对容器/WSL 等隔离环境补充可复现的隔离自检步骤，而不依赖目录约定充当安全边界。

欢迎通过 Issues 反馈规则失效案例、反例或安装问题；提 PR 前请阅读 [`AGENTS.md`](AGENTS.md)（维护铁律）、[`SOURCES.md`](SOURCES.md)（新增规则须给来源/适用边界/反例）以及下面的贡献约定。

## 贡献约定（Contributing）

- **正文规则领域中性**：领域案例和特定对象参数放 `examples/领域示例.md` 或项目 `README`/`submission_profile`，不要把某次课题的模型、参数或样本量写进通用规则。
- **单一维护源**：每条规则在所属技能的 `references/` 内只维护一份；跨技能共享脚本只随一个技能分发（按名提及），不在第二个技能里复制粘贴。
- **链接与隔离**：技能内相对链接不得越出本技能目录；禁止跨技能 Markdown 链接（跨技能按名称纯文本提及）；公开文件不得包含本机私有绝对路径。这些都有 `scripts/check_docs.py` 自动拦截。
- **模板保持空白**：模板中未确定的项目参数写 `<占位>` 或 `null`，不预填示例答案或虚构验收状态。
- **过程记录归 CHANGELOG**：测试计数、迁移过程、哈希快照写 `CHANGELOG.md`，不混进 `SOURCES.md`（`SOURCES.md` 只写来源、边界与反例）。

## 安全、额度与隐私提醒

- 仓库技能与离线脚本**不会自动上传你的项目**：纯技能阅读与本地离线检查都在本机完成。只有当你显式授权跨端调用（`--live`）或让客户端联网检索时，相关客户端才会按你的账户与网络配置发送材料。
- 向外部云端模型提交**未发表手稿、机构订阅 PDF、合作方保密数据或他人未公开评审意见**前，请自行确认版权许可、保密义务与所在机构规定，并剔除本地私有路径与身份信息。
- 不要把 API 密钥写进 Prompt、任务文件、`.research-harness/` 或技能目录。仓库已开启 GitHub Secret Scanning 与 Push Protection（在 GitHub 侧拦截常见密钥误提交），但这不能替代你自己的密钥管理习惯。

## 许可证

本仓库采用 **主体 MIT + 明确两项脚本例外** 的许可结构（详情见 [`LICENSES/README.md`](LICENSES/README.md) 与 [`NOTICE`](NOTICE)）：

- **MIT License**（全文见 [`LICENSE`](LICENSE)，Copyright (c) 2026 Huang-Yi）：适用于七项技能规则与模板（下述例外除外）、离线检查工具（`prose_audit.py`、`writing_lint.py`、`figure_lint.py`、`figstyle.py`、`layout_audit.py`、`palette_audit.py`、`reply_lint.py`、`research_infra.py` 等）、`integrations/` 组件、`project-agents/`、`base-template/` 和文档。允许商业与非商业使用、修改与再分发，须保留版权声明。
- **CC BY-NC 4.0 例外（仅限 2 个文件）**：`paper-writing/scripts/ai_tone_detect.py` 与 `paper-writing/scripts/ai_tone_report.py` 改编自 [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（作者 **shiujan**，**CC BY-NC 4.0**）。这两份文件及其衍生改编版继续适用 **CC BY-NC 4.0**（协议全文见 [`LICENSES/CC-BY-NC-4.0.txt`](LICENSES/CC-BY-NC-4.0.txt)）：须保留署名并标明改动，**仅限非商业用途**复用与分发。
  - CC BY-NC 4.0 **不含 SA（相同方式共享）传染条款**，因此这 2 个脚本与周边 MIT 文件放在同一仓库或工具包中，不会把其余 MIT 代码变成非商业许可；但你若把这 2 个脚本打包进自己的分发物或商业产品，需要单独处理其许可限制。商业场景如需去 AI 味表层检查，可只使用 MIT 许可的 `prose_audit.py` / `writing_lint.py`，或独立实现。

## Citation

如果本仓库对你的研究工作有帮助，欢迎通过 GitHub 页面右侧 **Cite this repository**（读取 [`CITATION.cff`](CITATION.cff)）引用。当前版本 `0.3.0`，仓库地址：https://github.com/let778750-cpu/research-max 。尚无 DOI，不虚构 DOI 条目。

```bibtex
@software{research_max_2026,
  author = {Huang-Yi},
  title = {research-max: Evidence-first Agent Skills for Scientific Research},
  year = {2026},
  version = {0.3.0},
  url = {https://github.com/let778750-cpu/research-max}
}
```

---

如果这套“证据优先、先封存再互审、边界写明白”的科研技能库对你的研究有帮助，欢迎点一颗 Star 让更多人看到，也欢迎把你在使用中踩到的反例通过 Issue 带回来。
