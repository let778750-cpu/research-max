<div align="center">
  <a href="docs/assets/banner.svg"><img src="docs/assets/banner.svg" alt="research-max: Evidence-first research skill library banner" width="100%"></a>
  <p><a href="README.md">简体中文</a> · <b>English</b></p>
  <p>
    <a href="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml/badge.svg"></a>
    <a href="https://github.com/let778750-cpu/research-max/releases/tag/v0.3.0"><img alt="Release v0.3.0" src="https://img.shields.io/badge/release-v0.3.0-2563EB"></a>
    <a href="#license"><img alt="License: MIT (2 scripts CC BY-NC 4.0)" src="https://img.shields.io/badge/license-MIT%20(2%20scripts%20CC%20BY--NC%204.0)-2ea44f"></a>
    <a href="https://agentskills.io/specification"><img alt="Agent Skills Spec" src="https://img.shields.io/badge/Agent%20Skills-spec%20validated-0ea5e9"></a>
    <a href="https://www.python.org/"><img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB"></a>
  </p>
  <p>
    <a href="#30-second-install">30-second install</a> ·
    <a href="#seven-skills-and-ready-to-run-prompts">Seven skills</a> ·
    <a href="#offline-gallery-and-real-self-checks">Gallery &amp; self-checks</a> ·
    <a href="#pairing-with-a-research-base-workspace">Base workspace pairing</a> ·
    <a href="#multi-model-independent-research-and-anonymous-peer-review">Multi-model peer review</a> ·
    <a href="#comparison-with-similar-projects">Comparison</a> ·
    <a href="#capability-boundaries">Boundaries</a> ·
    <a href="#license">License</a>
  </p>
</div>

**research-max is an evidence-first research skill library for AI coding and research assistants**: seven independently usable skills (topic selection and literature verification, experiment and reproducibility gates, paper/thesis writing, scientific plotting, reports and defense presentations, conclusion-led delivery, and effort stop-loss), paired with offline checker scripts that neither access the network nor call models, ready-to-use "domain base workspace" templates, and an optional multi-model independent research and anonymous peer-review program.

> **Evidence-first Agent Skills for scientific research.** Thin, self-contained skills with offline linters, full-text pause gates, isolated multi-model peer review, and reproducible base-workspace templates — for Claude Code, Codex, Cursor, Gemini CLI, Kimi Code, Antigravity, and more.

What it is not: **not a fully automated paper factory, it does not decide scientific conclusions for you, and it never packages "mechanical checks passed" as "the research holds"**. In the zero-cost offline multi-model rehearsal, even when sealed-archive integrity verification comes back all green, the custody program still returns the field `"accepted": false` — **whether a conclusion is accepted is always up to the researcher**.

---

## Why Not Another "Paper Generator": Pain Points and Differences

| Real pain point in research | How common AI workflows fail | What research-max does |
|---|---|---|
| Drawing conclusions after reading only abstracts | Writing secondhand abstracts or common-sense completions up as "proven by the paper", hallucinating or exaggerating citations | `research-topic` **D8 full-text hard prerequisite**: close reading that depends on full text must first save the full text locally and convert it to usable Markdown; missing items are merged into a single briefing, tagged with one unified drop path, and **this line is paused** — abstracts are never substituted |
| Moving goalposts mid-experiment while failed results quietly disappear | Re-running until significant and reporting only the best run | `research-execution` **freezes the protocol and acceptance criteria first**, isolates test/tuning data, and preserves negative results and original denominators; offline tools record tasks, plan revisions, and file hash snapshots |
| Prose sounding increasingly AI-like and defensive with each revision | Piling up "it is worth noting / in summary / for reference only", or deleting necessary qualifiers | `paper-writing` separates positive sentence/paragraph craft from final-draft auditing; `reply_lint`/`ai_tone_detect` flag tiered candidates **without changing facts or inferring whether an author is AI**, and never touch vetoed X-tier non-signals |
| Figures looking fine on screen but failing on font size or grayscale in submission | Stretched bitmaps, wrong journal column width, color-only encoding that is unreadable in grayscale | `figure-craft` journal presets + **two-layer checks**: pre-export layout geometry audit (`layout_audit`) + real typesetting checks on the exported PDF/SVG (`figure_lint`), with automatic grayscale previews and hash manifests |
| Asking several models to review each other, only to get mutual praise or mutual "copying" | Every model reads the same moderator summary/notes from the start, or sees others' answers while writing | Optional `integrations`: **independent cases are sealed first, then complete anonymized originals are exchanged for review**; per-segment receipt codes, final-item and hash checks, and deliberately retained failed-attempt records |

**Four things deliberately done differently:**

1. **Thin entry points, on-demand loading, standalone skills**　Each of the seven `SKILL.md` entry files is only **13–29 lines** long (the official Agent Skills recommended cap is 500 lines). Decide which skill fits the problem first, then read only the `references/` files needed according to the skill's internal rule map. You do not have to run an entire "35-stage pipeline" just to draw one figure, nor install all seven skills at once.
2. **Offline mechanical checks are genuinely offline**　`research_infra.py`, `writing_lint.py`, `prose_audit.py` (default mode), `figure_lint.py`, `figstyle.py`, `reply_lint.py`, and `ai_tone_detect.py` read only local files, never access the network, never call an LLM, and never modify the original file being checked. What they check — and what they do not certify (such as the built-in `check` output `"本检查不认证科学正确、复核独立性、完整冻结范围或投稿合规"`, i.e. that the check does not certify scientific correctness, review independence, full freeze scope, or submission compliance) — is stated directly in their output.
3. **Every rule is traceable, with stated scope and counterexamples**　[`SOURCES.md`](SOURCES.md) records where rules come from, what was adopted, what was excluded, and counterexamples (for example, "sentence-length variation", which showed no human–AI difference in testing, is explicitly listed as a **vetoed feature that is never cleaned up**). This is not a rulebook of arbitrary "writing mysticism", nor does it pass off thresholds calibrated on two articles as universal laws.
4. **Cross-harness research seals first and reviews anonymously; the custody program never touches scientific judgment**　The local custody program only handles version binding, segmented delivery, receipt verification, and archive recomputation — it is not the final scientific judge. Cross-harness bridging and GitHub process-logging components are authorized independently and are never enabled automatically.

---

## 30-Second Install

The skill rules themselves are **pure Markdown with zero runtime dependencies**. The bundled offline scripts run on Python 3.12+ (largely usable on Python 3.10+, with 3.12 as the test baseline). Install optional dependencies according to the tools you use:

```bash
# Install only if you need the repository's bundled Python check/plot scripts (pure rule reading and manual AI execution do not):
pip install matplotlib numpy pymupdf pillow jieba
# Optional deep syntactic analysis (prose_audit --deep) also needs a spaCy model and textdescriptives; without them, that mode reports this honestly or skips automatically
```

### Option A: Claude Code Plugin Marketplace (Two Commands)

Type directly into Claude Code:

```text
/plugin marketplace add let778750-cpu/research-max
/plugin install research-max@research-max
```

The repository root `.claude-plugin/plugin.json` and `marketplace.json` explicitly declare all 7 skill directories (no moving directories required). After installing, restart the session or refresh the skill list as prompted by your client to trigger them.

### Option B: One-Line Install via `npx skills` (Claude Code / Codex / Cursor / Gemini / Kimi, etc.)

Uses the official-ecosystem CLI [`vercel-labs/skills`](https://github.com/vercel-labs/skills) (requires **Node.js ≥ 22.20**; it scans the 7 skill directories under this repository's root and reads the plugin manifests):

```bash
# First just list which skills are in the repository (no install, no files written):
npx skills add let778750-cpu/research-max --list

# Install into the current project (on Windows, adding --copy is recommended to avoid symlink permission limits; omit --copy to use links):
npx skills add let778750-cpu/research-max -a claude-code --copy -y

# Install only one of the skills (e.g. scientific plotting):
npx skills add let778750-cpu/research-max -s figure-craft -a claude-code --copy -y

# Install globally for the user (available in all projects) by adding -g:
npx skills add let778750-cpu/research-max -g -a claude-code --copy -y
```

Common host `-a` (`--agent`) parameter values and default project directories (from `vercel-labs/skills` official `docs/agents.md`):

| Host client | `npx skills` `-a` value | Default in-project install directory |
|---|---|---|
| Claude Code | `claude-code` | `.claude/skills/` |
| Codex | `codex` | `.agents/skills/` |
| Cursor | `cursor` | `.agents/skills/` |
| Gemini CLI | `gemini-cli` | `.agents/skills/` |
| Antigravity | `antigravity` (project-level; `antigravity-cli` uses shared `.agents`) | `.agents/skills/` |
| Kimi Code CLI | `kimi-code-cli` | `.agents/skills/` |
| GitHub Copilot | `github-copilot` | `.agents/skills/` |

> Quick tips:
> - Do not confuse the agent IDs here with those of GitHub CLI's `gh skill install` — for example, Kimi's ID is `kimi-cli` in `gh skill` and `kimi-code-cli` in `npx skills`.
> - For the other 70+ supported hosts, see the [vercel-labs/skills docs](https://github.com/vercel-labs/skills).
> - `npx skills` is a third-party tool that sends anonymous usage telemetry by default; to opt out, set the environment variable `DISABLE_TELEMETRY=1` before running it.

### Option C: GitHub CLI `gh skill install` (Local Copy Install, Tested)

If GitHub CLI is installed (tested with `gh` 2.92+), you can install from a locally cloned repository as single-skill copies (copied rather than linked, with provenance-tracking metadata written):

```bash
git clone https://github.com/let778750-cpu/research-max.git
gh skill install --from-local ./research-max figure-craft --agent claude-code
gh skill install --from-local ./research-max research-topic --agent codex
```

### Option D: Zero-Terminal "One-Sentence Install" (Copy to an Agent)

Send the text below verbatim to an AI assistant that supports installing skills (either English or Chinese):

**English:**

```text
Fetch the repository from https://github.com/let778750-cpu/research-max (clone it or download the ZIP to a local temp directory), and first run python scripts/check_docs.py to check the documentation and integrity. Then install these 7 skill directories — research-topic, research-execution, paper-writing, figure-craft, report-writing, turn-report, effort-guard — into the skill directory of the client I am currently using (or a project-level directory). Requirements: first tell me your target install paths and whether any skills with the same names already exist, and never overwrite my existing skills with the same names; on Windows prefer copying (or mounting a per-skill directory junction) over file symlinks; after installation confirm that every <skill-name>/SKILL.md is readable, and tell me how to trigger them.
```

**中文：**

```text
请从 https://github.com/let778750-cpu/research-max 获取仓库（克隆或下载 ZIP 到本机临时目录），先运行 python scripts/check_docs.py 检查文档与完整性；然后把 research-topic、research-execution、paper-writing、figure-craft、report-writing、turn-report、effort-guard 这 7 个技能目录安装到我当前使用的客户端技能目录（或项目级目录）。要求：先告诉我你的目标安装路径和是否有同名技能，绝不覆盖我原有的同名技能；Windows 上优先用复制（或单技能目录 junction 挂载）而非文件符号链接；安装后确认每个 <技能名>/SKILL.md 都可读，并告诉我怎样触发它们。
```

### Option E: Release Skills ZIP / Manual Copy (For Intranets and Offline Machines)

1. Download `research-max-v0.3.0-skills.zip` from [Releases](https://github.com/let778750-cpu/research-max/releases) (contains the top-level 7 skill directories + `LICENSE` + `NOTICE` + `LICENSES/`, with no test caches).
2. After extracting, copy whichever skill directories you need into your client's skill directory (e.g. `.claude/skills/` or `.agents/skills/`). Because the seven skills are **self-contained**, copying only the single `figure-craft` directory still works on its own (see the next item for a few cross-skill shared scripts).
3. **Note on cross-skill shared scripts**: by repository convention, `report-writing` ships no Python scripts of its own — its mechanical writing self-checks call `paper-writing`'s `writing_lint.py` and `ai_tone_detect.py` by name. If you installed only `report-writing` and not `paper-writing`, the rule text still works; when the model wants to use those offline scripts, it should tell you honestly that the scripts are not installed rather than pretending they ran.

---

## Seven Skills and Ready-to-Run Prompts

| Skill | One-line purpose | Typical trigger (Try saying) | Entry and core references |
|---|---|---|---|
| **research-topic** | Question reframing, novelty search and nearest-neighbor counter-evidence, full-text close reading and evidence synthesis; D8 missing-text pause | "I want to work on X; first check related work from the past three years, focusing on counter-evidence. Don't draw conclusions from anything you haven't read in full text." | [`SKILL.md`](research-topic/SKILL.md) · [Survey & literature synthesis](research-topic/references/深度调研与文献综合规范.md) · [Close reading & verification](research-topic/references/论文精读与证据核验规范.md) |
| **research-execution** | Resuming research, freezing experiment protocols and G0–G9 gates, data admission, statistical evaluation, cross-harness handoff | "Turn this experiment plan into executable TASKS and acceptance criteria; freeze the evaluation metrics before running any experiments." | [`SKILL.md`](research-execution/SKILL.md) · [Workflow & gates](research-execution/references/流程与关卡.md) · [Plan execution & task gates](research-execution/references/方案落地与任务关卡.md) · [Statistical evaluation](research-execution/references/统计评价与结果诊断.md) |
| **paper-writing** | Drafting and revising paper/thesis/proposal body text, formula and citation checks, final-draft de-AI-tone audit, submission and revision responses | "Polish my Method section in the style of this top-conference template, keep every number and qualifier, and list before/after differences and open questions afterward." | [`SKILL.md`](paper-writing/SKILL.md) · [Sentence & paragraph craft](paper-writing/references/正向起草与句段工法.md) · [De-AI-tone criteria](paper-writing/references/成稿去AI味检测与语义判据.md) · [Submission & revision](paper-writing/references/投稿与修回.md) |
| **figure-craft** | Journal/thesis data plots, uncertainty and distribution encoding, schematics and architecture diagrams, figure contracts and export preflight | "Plot this comparison data as a double-column-width convergence comparison, annotate medians and 95% intervals, export PDF, and run font-size and grayscale checks." | [`SKILL.md`](figure-craft/SKILL.md) · [Journal layout presets](figure-craft/references/期刊与学位论文版式预设.md) · [Error & distribution encoding](figure-craft/references/误差、不确定性与分布表达.md) |
| **report-writing** | Non-paper progress reports, review dossiers, formal records, defense slides and speaker scripts | "Turn this semester's experiment progress into a group-meeting outline and a 15-minute defense script, flagging which conclusions still lack experimental evidence." | [`SKILL.md`](report-writing/SKILL.md) · [Non-paper report rules](report-writing/references/非论文报告写作规范.md) |
| **turn-report** | Conclusion-first formal delivery, major change summaries, complex handoffs and failure retrospectives, stripping disclaimer boilerplate | "This round of results is done — give me a conclusion-first formal report: make evidence anchors explicit, put boundaries in one boundaries section, and cut the polite filler." | [`SKILL.md`](turn-report/SKILL.md) · [Conclusion-first structure](turn-report/references/结论优先汇报结构.md) · [Over-defensive phrasing diagnosis](turn-report/references/过度防御表述诊断与改写.md) |
| **effort-guard** | Resource trade-offs and budget tiers, protecting early exploration, diagnosing repeated failures and "defensive over-checking", stop-loss decisions | "This sub-problem has been revised 8 times and is still unstable. Help me decide whether to keep digging, switch methods, or stop — and which checks are just spinning wheels?" | [`SKILL.md`](effort-guard/SKILL.md) · [Overcompensation diagnosis](effort-guard/references/过度补偿诊断与止损判据.md) · [Exploration budget protection](effort-guard/references/探索预算与发散保护.md) |

<details>
<summary>Expand: full copy-paste prompts for all 7 skills (English + 中文)</summary>

**1. research-topic — Topic Selection and Literature Verification**

```text
[English] Use the research-topic skill on this candidate idea: <1–2 sentences>. Decompose the question and search for nearest neighbors and counter-evidence, listing 3–5 closest lines of work and their limitations. For any detail requiring full text, obtain and read full text converted to Markdown first. If required full texts are unavailable, follow D8: merge missing items into one briefing (title, DOI/link, single drop path) and pause that line instead of relying on abstracts. Conclude with pursue / already done / reframe, each tied to concrete evidence locations.
[中文] 请用 research-topic 技能处理这个候选方向：<一两句话描述方向与场景>。先做问题拆解与近邻反查，列出最接近的 3–5 类工作和各自局限。凡是要依赖全文才能判断的细节，先获取并精读全文 Markdown；必需全文拿不到的按 D8 合并成一份缺件清单（题名、DOI/链接、统一存放路径）并暂停该线，不要拿摘要充数。最后给出“值得做 / 已被做掉 / 需要改问题”的判断与证据位置。
```

**2. research-execution — Experiment Design, Freezing, and Reproduction**

```text
[English] Use research-execution to turn this experimental idea into an executable protocol: <idea, data, compute constraints>. Separate exploratory observations from held-out test data. Specify metrics, baselines/controls, seeds and repetitions, failure criteria, and applicable G0–G9 gates. Create or update TASKS.md (never fabricate acceptance status), list missing decisions I must confirm, and never invent resource numbers.
[中文] 请用 research-execution 技能把下面的实验想法落到可执行协议：<描述实验想法、数据与算力约束>。先区分哪些已经在探索阶段看过、哪些必须作为隔离测试集；写明评价指标、基线/对照、随机种子与重复次数、失败判据，并映射到适用的 G0–G9 关卡。帮我初始化或更新项目的 TASKS.md（不要手编验收通过状态），指出哪些信息缺失需要我确认，不编造资源数字。
```

**3. paper-writing — Paper Drafting, Polishing, and De-AI-Tone Audit**

```text
[English] Use paper-writing on this manuscript/paragraph: <paste or path>, target venue/template: <template or null>. Check claim–number–formula–citation consistency first, then apply minimal edits following sentence/paragraph craft rules. For post-freeze de-AI-tone cleanup: run detection and present a before-report for my confirmation first; change only confirmed items, keep structure and necessary qualifiers intact, leave vetoed non-signals alone, and never claim to prove AI authorship.
[中文] 请用 paper-writing 技能处理下面的稿件/段落：<粘贴或给出文件路径>，目标期刊/学位论文模板是 <模板或 null 待填>。先核对主张、数字、公式符号与引文是否互相一致，再按句段工法做最小必要修改。如果是成稿冻结后的去 AI 味任务：先跑检测并交“改前报告”等我确认，只改确认的 A/B 级项，不动结构、不删必要限定、不碰已否决特征；不要宣称能证明文本出自 AI。
```

**4. figure-craft — Publication-Grade Scientific Figures**

```text
[English] Use figure-craft to plot this data for a paper: <data file or values>. Target profile <nature / ieee / aiaa / elsevier / cn-journal / thesis>, width <single / double>, language <zh / en>. State the single scientific question and figure contract first (what error bars/bands mean, sample size n, whether data is synthetic), then produce vector PDF/SVG, run figure_lint on the exported PDF, and check grayscale readability. Record real data provenance in the manifest sources.
[中文] 请用 figure-craft 技能把这组数据/结果画成论文图：<数据文件或数值>。目标期刊预设 <nature / ieee / aiaa / elsevier / cn-journal / thesis>，栏宽 <single / double>，语言 <zh / en>。先写清这张图要回答的一个科学问题和图件契约（误差棒/区间代表什么、样本量 n、是否合成示例数据），再选图型出矢量 PDF/SVG，并用导出后的 PDF 跑 figure_lint、检查灰度可读性。数据图优先用模板或配方结构改造，并在 manifest 的 sources 里登记真实数据来源。
```

**5. report-writing — Non-Paper Reports and Defense Presentations**

```text
[English] Use report-writing to turn these materials into a <progress report / review dossier / thesis defense slide outline + speaker notes / talk script>: <materials>. Audience: <audience>, length/time budget: <budget or null>. Keep verified conclusions, working interpretations, and open hypotheses distinct; give each slide/section a claim-led message with supporting figures, and note the scope of any offline text checks used.
[中文] 请用 report-writing 技能把以下材料整理成 <工作进展报告 / 项目评审材料 / 毕业答辩 PPT 大纲与逐页讲稿 / 学术报告讲稿>：<材料位置或要点>。听众是 <听众背景>，时长/篇幅 <约束或 null>。严格区分“已验证结论”“当前倾向解释”和“待验证假设”，每页/每节给出明确的论点句与支撑图表位置；涉及文本自检时用 paper-writing 的离线脚本并注明结果范围。
```

**6. turn-report — Evidence-Anchored Formal Delivery**

```text
[English] Use turn-report to write a formal delivery report for the work just completed. Lead with the core conclusion in the very first sentence; attach verifiable anchors (numbers, file/code locations) to key claims; consolidate all limitations, untested assumptions, and uncertainties into a dedicated "Boundaries / Not done" section without sprinkling hedging boilerplate throughout; state explicitly what was actually run vs not rerun. You may self-check with turn-report's reply_lint.py and report its real exit code.
[中文] 请用 turn-report 技能为刚才这一轮工作写正式交付汇报（或者先只给框架示例）。要求：第一句就是核心结论；关键数字、代码位置或文件给出可核查锚点；所有局限、未做的验证和不确定性集中放进“边界与未做”段落，正文里不要反复出现“仅供参考/可能存在/一定程度上”；如实写明哪些是实际运行得到的、哪些尚未重跑。写完后可用 turn-report 的 reply_lint.py 自检并附上真实退出码。
```

**7. effort-guard — Resource Trade-Offs, Stop-Loss, and Protecting Exploration**

```text
[English] Use effort-guard to assess my current resource trade-off: <time/compute already spent, fixes tried, failure pattern, deadline or budget constraints>. Separate three cases: (1) necessary early exploration that should not be killed prematurely; (2) repeated failure modes requiring a method or hypothesis change; (3) low-yield defensive over-checking that cannot change the conclusion. Propose explicit continue / pivot / pause triggers and budget caps, marking unknown constraints as unknown instead of inventing numbers.
[中文] 请用 effort-guard 技能帮我评估当前的投入处境：<描述已投入时间/算力、已尝试的修复、卡住的现象、Deadline 或预算约束>。区分三种情况：① 这是早期探索必须交的学费，不该过早掐死；② 这是同类失败反复发生、需要先改变方法或诊断假设；③ 这是低增益的防御性细查，继续投入也不会改变结论。给出继续 / 转向 / 暂停的触发条件与预算上限（缺约束的地方标 unknown，不替我编预算数字）。
```

</details>

---

## Offline Gallery and Real Self-Checks

The figures below are **not mockups or illustrations borrowed from other people's papers**: they are all generated locally offline from **fixed-random-seed synthetic data** (not real experimental results) produced by recipes bundled in this repository's `figure-craft/templates/recipes/`. For each figure we generated vector PDF/SVG, 300 DPI previews, grayscale images, and per-file SHA-256 provenance manifests (`.manifest.json`), and uploaded the raw `layout_audit` and `figure_lint` reports so you can inspect them. To reproduce them yourself, run `python scripts/build_gallery.py`.

### 1. Main Gallery (Nature single-column profile, 6/6 passing both `layout_audit` and post-export `figure_lint`)

| Convergence median + 95% bootstrap band | Multi-level response quantile intervals | Between-group sample points and mean intervals |
|---|---|---|
| [![Convergence curves](docs/assets/gallery/convergence.preview.png)](docs/assets/gallery/convergence.pdf) | [![Response intervals](docs/assets/gallery/response_band.preview.png)](docs/assets/gallery/response_band.pdf) | [![Group distributions](docs/assets/gallery/group_comparison.preview.png)](docs/assets/gallery/group_comparison.pdf) |

| Friedman critical-difference (CD) diagram | Resource windows and scheduling conflicts | Paired before/after and individual differences (two-panel) |
|---|---|---|
| [![CD diagram](docs/assets/gallery/cd_diagram.preview.png)](docs/assets/gallery/cd_diagram.pdf) | [![Gantt conflict chart](docs/assets/gallery/gantt.preview.png)](docs/assets/gallery/gantt.pdf) | [![Paired comparison](docs/assets/gallery/paired.preview.png)](docs/assets/gallery/paired.pdf) |

> Summary reports: [Post-export `figure_lint` report (`exit_code: 0`)](docs/assets/gallery/reports/figure_lint-main.txt) · [Full gallery index with manifest links for each figure](docs/assets/gallery/README.md)

### 2. Grayscale Print Self-Checks and Journal Profile Differences

The color palette uses the Okabe-Ito colorblind-safe base palette, overlaid with **redundant encoding of line styles (solid/dashed/dotted) and markers (circle/square/triangle)** — so the same recipe still separates all three curves on a black-and-white laser printer, while the self-checker still reports grayscale luminance-difference hints honestly for human judgment.

| Nature color preview | Nature grayscale print simulation (auto-generated `.gray.png`) |
|---|---|
| ![Color convergence curves](docs/assets/gallery/convergence.preview.png) | ![Grayscale convergence curves](docs/assets/gallery/convergence.gray.png) |

For the same `convergence.py` recipe, switching only `--profile` and `--lang` automatically adapts column width, font family, minimum font size, and language conventions to different journals (both IEEE's Times New Roman and the Chinese journal combination of SimSun for Chinese plus Times New Roman for Latin text pass `figure_lint` under their respective presets):

| Nature (English · Arial 7pt baseline) | IEEE (English · Times New Roman 8pt baseline) | Chinese journal (SimSun for Chinese + Times New Roman for digits) |
|---|---|---|
| ![Nature preset](docs/assets/gallery/convergence.preview.png) | [![IEEE preset](docs/assets/gallery/presets/ieee/convergence.preview.png)](docs/assets/gallery/presets/ieee/convergence.pdf) | [![Chinese journal preset](docs/assets/gallery/presets/cn-journal/convergence.preview.png)](docs/assets/gallery/presets/cn-journal/convergence.pdf) |

### 3. Offline Terminal Card: Real Command Output, Not Hand-Written PASS

The image below is drawn by `scripts/build_visuals.py` from captured outputs after **actually running** `research_infra.py`, a plotting recipe, `figure_lint.py`, and `reply_lint.py` in a temporary sandbox. Full unedited commands, JSON, and exit codes are in [`demo-terminal-transcript.txt`](docs/assets/demo-terminal-transcript.txt).

<p align="center">
  <img src="docs/assets/demo-terminal.svg" alt="Real offline command output terminal demo card: task initialization and checks, figure layout and PDF self-checks, report evidence anchors and boilerplate interception" width="100%">
</p>

### 4. The Checkers Also Say "No": Two Real Rejection Cases

Many tools' demos only show green lights. Here we specifically show two real cases where **the self-checkers judged failure on the spot** (full files and reports in [`docs/assets/gallery/audit-cases/`](docs/assets/gallery/audit-cases/README.md), reproducible offline with the same scripts):

- **Passed pre-export figure check, then blocked by `figure_lint` for insufficient font size in the exported PDF**: for the `pareto` recipe, `layout_audit` before export reported "no mechanically decidable layout issues found", yet after PDF export `figure_lint` detected a minimum font size of **4.90 pt < Nature's 5 pt minimum** and concluded "failed; delivery prohibited under the rules" ([raw `figure_lint.txt`](docs/assets/gallery/audit-cases/pareto-min-font/figure_lint.txt)). The cause: matplotlib renders math superscripts/subscripts at roughly 0.7x the 7 pt base size, yielding 4.9 pt — the in-memory `Text` font-size check cannot see this; **only inspecting the exported PDF catches it**. This shows why the two check layers each do their own job and neither is dispensable.
- **Forcing a default double-column recipe into a single column caught immediately for canvas overflow**: the `residual_diagnostics` recipe's default width is double-column (`default_width="double"`). If you force `--width single`, the long axis label `Standardized residual` extends beyond the canvas and `layout_audit` directly returns `exit 2` ([single-column failure report](docs/assets/gallery/audit-cases/residual-diagnostics-single-wrong/layout_audit.txt) vs [double-column correct-usage report](docs/assets/gallery/audit-cases/residual-diagnostics-double-correct/layout_audit.txt)).

---

## Pairing with a Research Base Workspace

If your research is more than a single paper — if you maintain a domain literature library, multiple subprojects, domain simulation/solver code, and research state spanning weeks and months on your own machine — we recommend using `research-max` as the **methodology layer** inside your own **private domain base workspace** (we do not publish your private base; what the repository provides is a reusable **blank, sanitized template** `base-template/`).

<p align="center">
  <img src="docs/assets/pairing-architecture.svg" alt="Four-layer pairing architecture of research-max and a domain base workspace" width="100%">
</p>

> Full Chinese and English guides plus Mermaid source: [Base pairing guide (Chinese)](docs/pairing-with-base.md) · [Pairing guide (English)](docs/pairing-with-base.en.md) · [Pairing template guide](base-template/README.md) · [Mermaid source](docs/diagrams/pairing-architecture.mmd) · For lightweight single-project onboarding you can use only [`project-agents/AGENTS.md`](project-agents/AGENTS.md) ([onboarding guide](project-agents/README.md)).

### Six Core Ideas of Base Pairing (Distilled from Long-Term Multi-Model Research Workspaces)

1. **Thin resident constitution + on-demand method routing**　The root `AGENTS.md` holds only role separation, independent judgment, the D8 and authorization bottom lines, and seven-skill routing (reusing `project-agents/AGENTS.md`, about 45 lines); Claude Code's `.claude/CLAUDE.md` has `@../AGENTS.md` on its first line, and `GEMINI.md` points back to the same root specification — every client reads the same rules instead of maintaining separate copies. After context compaction or switching windows, check the user's current question and latest corrections first, then consult `TASKS.md`, and only when necessary look back at specific verbatim user messages from this session — do not be misled by same-source summaries "confirming" each other.
2. **Flat single-skill mounting (junction / `--copy`)**　Mount the 7 skill directories **individually** into the base's `.claude/skills/<skill>` and `.agents/skills/<skill>`, rather than dropping the repository root (including `docs/` and `integrations/`) straight into a skills directory. Use `base-template/link_skills.py`: Windows directory junctions need no admin rights and work across local drives; **preflight checks the whole batch and touches nothing if any target already has a same-named directory you created manually**; supports read-only `--check` and safe `--unlink` (removing only links created by the script whose targets you have not changed), and maintains the base's `.gitignore` automatically.
3. **Central literature library × D8 missing-text pause × neutral supply**　The library uses `catalog.json` + `stable_id` for unique bibliographic entries, merging preprint/conference/journal versions of the same study into `versions` (so one piece of work is not counted as three independent pieces of evidence); each entry stores `source.pdf`, `fulltext.md` with physical page anchors, and `conversion.json` (source/full-text SHA-256 and page audit), with `notes.md` written only after actually reading it. **When supplying materials to invited independent research models, export "original file + full text of the same version + a neutral manifest containing only identity/page count/hashes", strictly stripping `notes.md`, reading status, annotations, and your evaluations** — do not let the moderator's pre-screening opinions judge for the invitees. Missing required full texts are merged into one D8 briefing and paused until the user supplies and verifies them.
4. **Three separated record layers + research memory Vault blind-review isolation**　① Read-only archive of raw conversation transcripts (answering "what was actually said back then"); ② project `PLAN.md` (adopted designs and rationale) / `TASKS.md` (single source of truth for progress); ③ optional insight and lead-cursor store (holding only unproposed inspirations, shelved hypotheses, key disagreements, and important negative results; artifacts store path pointers only, with zero writes when nothing changes). **Iron rule: invited independent research, anonymous blind review, and sessions of the system under test must never read or write the research memory store**, preventing the author's thinking from contaminating blind review. The memory layer can be a self-built Markdown Vault or an external public tool such as `dialogue-trace`.
5. **Domain deterministic execution framework: LLM proposes, program commits**　If your domain has solvers, simulators, or planning systems, let the LLM handle requirement disambiguation, modeling proposals, method candidates, and structured failure explanations; let **deterministic verifiers + transactional commits** change state — the LLM inside the system under test never writes directly to state stores or execution records. Default offline/fake configurations run engineering regression, and **engineering self-check passing, real-model run success, and physical/scientific metric validity** are evidenced separately; multi-agent gains must be compared fairly against a classical workflow and a single agent given equal data, tools, and budget.
6. **Submission and review experience base: look up counterexamples by problem, never turn single cases into dogma**　When facing problems such as "extrapolating local success to the whole run", "system comparisons that cannot separate component contributions", "rankings flipping when a score weight changes", or "reviewer comments inconsistent with the formal decision", query control cases indexed by problem (both positive and negative cases, to avoid survivorship bias); distinguish editor desk reject / reviewer reject / author withdrawal / resubmission / acceptance / post-publication correction, merge same-origin multi-paper multi-round review relationships, and store entries in three tiers: "case lead → conditional reminder → general method". The public template provides only the blank structure, with no real private cases.

### Build Your Own Base Skeleton in 5 Minutes (Try in a Temp or New Directory Without Touching Existing Projects)

Suppose this repository is cloned at `<path-to-research-max>` and your new private base directory is `<base-root>` (replace the placeholders together with their angle brackets):

```powershell
# Windows PowerShell (copy template + mount skill junctions; no admin rights needed at any step)
$repo = '<path-to-research-max>'
$base = '<base-root>'
New-Item -ItemType Directory -Force -Path $base | Out-Null
if (-not (Test-Path "$base\AGENTS.md")) { Copy-Item "$repo\project-agents\AGENTS.md" "$base\AGENTS.md" }
if (-not (Test-Path "$base\README.md")) { Copy-Item "$repo\base-template\workspace-README.template.md" "$base\README.md" }
New-Item -ItemType Directory -Force -Path "$base\.claude" | Out-Null
if (-not (Test-Path "$base\.claude\CLAUDE.md")) { Copy-Item "$repo\base-template\.claude\CLAUDE.md" "$base\.claude\CLAUDE.md" }

python "$repo\base-template\link_skills.py" --root $base --check   # Read-only check first (on first run, not-yet-mounted is expected and exit code 1 is normal)
python "$repo\base-template\link_skills.py" --root $base            # Mount all 7 skills and write .gitignore
python "$repo\base-template\link_skills.py" --root $base --check    # Re-check that everything is in place (exit 0)
```

On macOS / Linux, simply switch to `mkdir -p` and `cp -n`, then run the same `python3 "$repo/base-template/link_skills.py" --root "$base"`. For the mount script's remaining flags (`--skills`, `--copy`, `--unlink`, `--repo`), see the [base-template docs](base-template/README.md) or `python link_skills.py --help`.

### Public Ecosystem: Four Independently Optional Sister Projects

All four below are **public repositories**, installed independently under different licenses — combine them freely for the stages you need (no forced coupling):

| Project | License | Stage it covers | Position in this ecosystem |
|---|---|---|---|
| [**research-max**](https://github.com/let778750-cpu/research-max) (this repo) | MIT (2 `ai_tone` scripts CC BY-NC 4.0) | Seven research methodology protocols, offline checks, base templates, multi-model isolated research and anonymous peer review | Methodology layer and core of collaboration governance |
| [**transfer-plus**](https://github.com/let778750-cpu/transfer-plus) | AGPL-3.0 | Chinese–English bilingual side-by-side PDFs for Zotero papers: local BabelDOC layout, preserved vector formulas, files never leave your machine, any OpenAI-compatible translation endpoint | Reading-side aid for understanding originals; originals and full texts still follow `research-topic` / D8 rules for library intake and verification |
| [**dialogue-trace**](https://github.com/let778750-cpu/dialogue-trace) | MIT | Cross-task research memory and research timeline skill for Codex (preserving raw messages and evidence, optional Obsidian timeline) | Ready-made implementation of a base workspace's "research memory layer" (its current preview states support for Codex on Windows only; when integrated, the rule still applies that invitees/blind review must not read it) |
| [**autofigure**](https://github.com/let778750-cpu/autofigure) | MIT | Rebuilds paper figure PNGs into natively editable PowerPoint (re-editable text and formulas), with hash binding and quality-metric auditing | Sits after `figure-craft` / `report-writing` for editable PPT reconstruction and quality auditing (positioned as a reconstruction and audit tool; complex layouts still need human review) |

**One combined research chain**:
`transfer-plus` aids reading originals → intake into the central literature library (`research-topic` + D8) → inspirations into the research memory layer (`memory` template or `dialogue-trace`) → `research-execution` freezing and execution → optional `integrations` multi-model independent research and anonymous peer review → `paper-writing` manuscript → `figure-craft` figures → `report-writing` reports/slides (paired with `autofigure` when editable redraws are needed) → `turn-report` formal delivery.

---

## Multi-Model Independent Research and Anonymous Peer Review

This repository splits cross-client collaboration into **two separate optional tracks**; components are authorized on demand and never enabled automatically:

| Track | Supported targets | Use cases | Rules and program entry |
|---|---|---|---|
| **Multi-model independent research & anonymous peer review** (`research`) | Invited participants: `codex` (Codex CLI), `kimi-code` (Kimi Code CLI), `antigravity` (Antigravity CLI, Gemini series); different tracks can specify different models/reasoning efforts or different configurations of the same client | For a critical research judgment, have 2–4 model tracks independently gather evidence and answer, seal their work, exchange complete anonymized reports for peer review, and keep disagreements and experimental recheck records | [Full independent research guide](integrations/独立研究.md) |
| **Cross-harness single-module execution & logging** | Claude Code bridge, Codex / Antigravity independent experiments, GitHub module logging component | Delegate a clearly authorized module to another harness to execute in an isolated copy and collect artifacts for review; or use Issues/PRs to record module progress (task status still lives only in Markdown) | [Cross-harness task execution](research-execution/references/跨Harness任务执行.md) · [Cross-model research & independent experiments](integrations/README.md) · [Claude Code bridge](integrations/claude-code/README.md) · [GitHub logging component](integrations/github/README.md) |

### Try It at Zero Cost First: Offline Peer-Review Rehearsal (Simulated by Default, No Login, No Real Model Calls)

You do not need to configure three accounts or pay API fees up front to understand what it does. Run the three commands below inside the `integrations/` directory with Python 3.12 (`$out` set to a new directory that does not yet exist):

```powershell
cd <path-to-research-max>\integrations
$out = Join-Path $PWD '<temp-rehearsal-dir>'
python -B offline_study.py --out $out
python -B codex/bridge.py research --root (Join-Path $out codex) --id trial --verify-zip
python -B antigravity/bridge.py research --root (Join-Path $out antigravity) --id trial --verify-zip
```

Key real outputs (we just ran these on our machine; all `exit 0`):
- `offline_study.py` exercises both the **Codex-moderated** and **Antigravity-moderated** directions of independent research + anonymous peer review: using synthetic literature and two distinct datasets, with participants simulated by scripts (`"simulated_participants": true`, `"clients_called": false`), each side goes through **2 peer-review rounds**, with **2 failed attempts deliberately induced and preserved along the way** (`"failed_attempts": 2`) — failures are never wiped.
- Each side produces a `trial.zip` archive, and `--verify-zip` checks offline that **`"integrity": "ok"`, `"entries": 149`** (hash-verifying all 149 files inside one by one) without executing any code in the archive.
- The returned result explicitly states **`"accepted": false`**: the program only proves that "the archive is intact and delivery and peer review happened according to protocol" — **it never grants scientific acceptance automatically**. You can open `trial/问题归纳.md`, `trial/原始记录.md`, and `实验索引.md` in each moderator directory to read them yourself.

### Day-to-Day Use: Just Speak Naturally in Your Main Session

Once `research-max` and the corresponding client bridges are installed, you do not need to hand-write JSON task files — just speak directly in your main conversation, for example:

> - "Use Codex and Kimi this round to independently discuss whether my method hypothesis holds; turn Kimi's thinking to max. Each writes independently first — no peeking at each other."
> - "Add Gemini this time; all three read the same batch of original PDFs, and peer review starts only after everyone has submitted and sealed their work, for two rounds."
> - "Just one external track with Codex — help me check whether the attribution conclusion in this comparison table holds up."

The moderator writes that round's choices into `participants` for this task session (kept only locally on the moderator side) and first runs `research --list` to see available local configurations. To list local options, run inside `integrations/`:

```powershell
python -B codex/bridge.py research --list
python -B kimi-code/bridge.py research --list
python -B antigravity/bridge.py research --list
```

Only after you explicitly permit cross-client access, sending materials out, and full anonymous peer review — and confirm the selected accounts are usable and properly authorized — may the moderator add `--live` to dispatch real clients; without `--live` no external model is called. For full parameters (`--rounds`, `--web`, segment frame size `--frame-bytes`, timeout and resumable progress `--progress`, etc.), see [`integrations/独立研究.md`](integrations/独立研究.md).

### Honest Boundaries and Tested Versions (Please Read)

- **Client CLI versions actually tested** (from raw records in [`CHANGELOG.md`](CHANGELOG.md); compatibility beyond these versions is yours to verify):
  - Codex CLI **0.179.0** (including one approved real short call to `gpt-6.3-astra`, native web events, and multi-round offline replay tests)
  - Kimi Code CLI **2.11.1** (including one approved real short call to `k3.1-pro` max and loopback protocol checks)
  - Antigravity CLI **1.5.32** (Windows installation verification and bridge integration checks; the most recent peer-review record did not make further real Gemini account calls)
  - Local offline bridge tests also cover `integrations/claude-code` (single-module execution bridge) and `integrations/github` (local bare remote + simulated API, never touching real GitHub).
- **Offline/simulated by default, spending zero quota**: only explicit `--live` (or `experiment --approve`) calls real accounts and consumes that account's quota; the program forbids purchasing additional quota.
- **Directory isolation is not an OS-level security sandbox**: temporary working directories, junctions, and "do not read" prompts cannot stop a process with local disk access from browsing other directories. For adversarial or strong-isolation scenarios, you must verify a real OS/container sandbox boundary yourself; until verified, use only simulation or approved manual handoff. Multiple sessions of the same model likewise do not automatically constitute cross-checking by "independent models".
- **Agreement is not correctness**: multiple models agreeing may simply share the same false premise. The program still checks common premises that could reverse a conclusion and verifies concrete numbers and counterexamples, but final scientific judgment and responsibility rest with the researcher. External models' public web search status is recorded strictly from actual receipts; when `--web` is not enabled, you must not claim web access based on a model's self-report.

---

## Comparison with Similar Projects

This space already has many strong projects. Frankly, **if your main need is calling biomedical databases or adopting a ready-made standardized pipeline template, the projects below are likely better first choices** — `research-max`'s strengths lie in a different set of trade-offs (the information below reflects structural descriptions in public READMEs checked in 2026-12; star counts change over time and are deliberately not pinned here):

| Project | Positioning and structure | Evidence/full-text and verification boundaries | Offline mechanical tools | Multi-model independence & anonymous review | Pairing with base workspaces |
|---|---|---|---|---|---|
| **research-max** (this project) | 7 self-contained thin skills (entry files 13–29 lines) + offline checks + base templates, domain-neutral | **D8 hard pause for missing required full text**, protocol freezing, evidence anchors; `SOURCES.md` states boundaries and vetoed features | **Strong**: task hashes, layout/PDF font size and grayscale, prose rhythm and information conservation, report anchors and boilerplate (purely local) | **Built-in custody program**: seal independent work first → review complete anonymized originals → per-segment receipt codes and final-item checks; zero-cost simulated rehearsal; `accepted:false` | **Built-in** blank base skeleton, cross-platform mount script, three-layer memory isolation and neutral-supply spec; primarily MIT |
| [K-Dense `scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills) | Large domain skill library (self-described as 177 skills + 100+ scientific databases), strongest in bio, chemistry, medicine, drug discovery, and other specific toolchains | Focuses on domain tools and API workflow conventions | Mostly per-domain bundled scripts | Not its core positioning | **Can be combined with this project**: use K-Dense when you need specialist databases/bioinformatics skills, and research-max for Chinese paper verification, experiment gates, and evidence auditing |
| [Imbad0202 `academic-research-skills` (ARS)](https://github.com/Imbad0202/academic-research-skills) | 5 end-to-end paper skills, multi-mode and reviewer/revision roles, emphasizing "AI is your copilot, not the pilot", deep Claude Code integration | Staged human confirmation gates and citation faithfulness/consistency checks (e.g. deterministic citation verification gates) | Has contract auditing and some deterministic verification scripts | Mainly built-in reviewer personas and multi-round revision pipelines, not an external heterogeneous CLI anonymous-review custodian | Oriented toward a paper-production pipeline (not a biomedical API collection); CC BY-NC 4.0 license (non-commercial restriction) |
| [mikubaka88 `CCFA-Skills`](https://github.com/mikubaka88/CCFA-Skills) | Chinese skill family aimed at CCF-A paper storylines and publication polish, emphasizing loading only currently needed capabilities | Emphasizes consistency among literature facts, experimental numbers, and body text; choose skills per problem | Has figure/consistency helper scripts; flowcharts use a three-stage generative-image-model route | Multi-agent assistance for topic selection and writing polish | Focused on CCF-A submission polishing; this project differs in its division of labor on independent CLI peer review, fully local offline checks, and base-workspace interfaces (some of its ideas are credited in `SOURCES.md`) |
| [Yuan1z0825 `nature-skills`](https://github.com/Yuan1z0825/nature-skills) | Chinese Skill pack for Nature-style polishing and scientific plotting, with strong web and one-sentence install distribution | Leans toward language polishing and plotting templates | Mostly writing/plotting prompts and templates | Not its core positioning | Focused on point-specific polishing/plotting productivity; this project covers novelty verification → experiment gates → long-term base-workspace state |
| [GitHub `spec-kit`](https://github.com/github/spec-kit) | General software spec-driven development (SDD): constitution → spec → plan → tasks | Targets consistency between software requirements and implementation, rather than research evidence and original literature | Leans toward templates and a CLI scaffold | Not its core positioning | Kindred ideas (thin rules + contracts up front); borrow it directly to manage software-engineering subprojects while keeping research-max for the research-method layer |
| Generic single long "help me do research" prompt | Zero installation, one prompt for everything | Relies on model self-discipline and drifts in a new session | No persistent offline mechanical checks | Usually asking and answering itself in the same context | No persistent file contracts |

**Acknowledgments and sources of inspiration**: per-rule origins, pinned-version links, adoptions, and exclusions are in [`SOURCES.md`](SOURCES.md), which references public projects such as [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills), [academic-research-skills](https://github.com/Imbad0202/academic-research-skills), [spec-kit](https://github.com/github/spec-kit), [SciencePlots](https://github.com/garrettj403/SciencePlots), [superpowers](https://github.com/obra/superpowers), and [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone), plus public academic literature by Mensh & Kording, Swales CARS, Gopen & Swan, Kobak, and others. Borrowing inspiration is not copying code; the two scripts with explicit copyright adaptation relationships are noted separately in their file headers and in [`NOTICE`](NOTICE).

---

## Capability Boundaries

Putting boundaries in plain sight is more honest than burying them in an FAQ. `research-max` **cannot** guarantee the following:

1. **It cannot judge scientific truth for you or replace peer review**: `layout_audit`, `figure_lint`, `writing_lint`, `prose_audit`, and `reply_lint` are all **mechanical checks**; passing only means the checked formatting, font size, rhythm, or anchor metrics meet their thresholds. Programs returning `accepted: false` is deliberate — whether an experiment design is sound, whether causal inference holds, and whether novelty suffices must still be judged by you and peers in the field.
2. **It cannot automatically obtain all paywalled full texts or guarantee error-free conversion**: it does not crack subscriptions, bypass CAPTCHAs, or buy papers for you; when required D8 full texts are missing, it **stops and waits for you to supply them** rather than pretending to have read them. After PDF-to-Markdown conversion, key formulas, superscripts/subscripts, and tables still need checking against the original pages.
3. **It cannot guarantee that de-AI-tone tools determine "whether something was written by AI"**: the thresholds and regexes in `ai_tone_detect.py` come from general Chinese corpus research; academic writing has been adapted for exclusion, but the sample remains limited. It provides "pre-edit risk candidate hints" — without significance testing on a single piece you must not claim statistical significance, let alone use it to identify the authorship of someone else's manuscript (both scripts remain under upstream CC BY-NC 4.0 non-commercial terms).
4. **It cannot guarantee absolute isolation across client sandboxes, nor prove invited models "truly thought independently"**: the program can verify material versions, receipt codes, report hashes, and final items, but cannot inspect a model's internal reasoning; directory isolation is not an OS-level security boundary, and cross-model agreement can be shared bias. Likewise, opening multiple windows of the same model is not multi-model corroboration.
5. **It bundles no accounts, compute, or literature database subscriptions, and promises no paper acceptance**: it will not create OpenAI/Google/Anthropic/Kimi accounts or buy GPUs for you; installing skills consumes no model quota, but **every real model call by a client consumes your own subscription quota or API fees**. Nor does it promise acceptance rates or review outcomes at any specific journal.

---

## Repository Layout, Three Rule Layers, and Documentation Navigation

### ASCII Directory Tree

```text
research-max/
├── README.md                      # Main Chinese README
├── README.en.md                   # Full English README (you are here)
├── AGENTS.md                      # Maintenance rules for this repository itself (apply only when maintaining the method library, not your project's rules)
├── LICENSE / NOTICE / LICENSES/   # MIT main license + notice and full text of the 2 CC BY-NC 4.0 script exceptions
├── CITATION.cff                   # GitHub citation metadata
├── SOURCES.md                     # Origins, scope boundaries, and counterexamples for rules (no process test logs)
├── CHANGELOG.md                   # Migration history, implementation verification, test counts, and release process records
│
├── research-topic/                # Skill 1: topic selection, novelty search, full-text close reading & D8 missing-text pause
├── research-execution/            # Skill 2: experiment gates G0–G9, data admission, statistics, cross-harness handoff & research_infra.py
├── paper-writing/                 # Skill 3: paper/thesis writing, sentence-paragraph craft, de-AI-tone audit (includes 2 CC BY-NC 4.0 scripts)
├── figure-craft/                  # Skill 4: journal plot presets, recipes, layout & exported PDF self-checks
├── report-writing/                # Skill 5: non-paper reports, review dossiers & defense slides (shares paper-writing check scripts)
├── turn-report/                   # Skill 6: conclusion-first delivery & reply_lint.py
├── effort-guard/                  # Skill 7: effort stop-loss, budget tiers & exploration protection
│
├── project-agents/                # Thin AGENTS.md (R25) template and onboarding guide for a single research project
├── base-template/                 # Blank domain base workspace template + cross-platform link_skills.py (not an 8th skill)
│   ├── README.md                  # Base template 5-minute quickstart
│   ├── workspace-README.template.md
│   ├── link_skills.py / test_link_skills.py
│   ├── .claude/CLAUDE.md / GEMINI.md
│   └── projects/ literature/ memory/ experience/
│
├── docs/
│   ├── pairing-with-base.md / .en.md   # Full base pairing guides (Chinese + English)
│   ├── diagrams/                       # Architecture diagram Mermaid source
│   └── assets/                         # Banner, four-layer architecture diagram, terminal card, social preview, offline gallery & self-check reports
├── integrations/                  # Optional cross-client components: independent research/anonymous review (codex/kimi-code/antigravity), Claude Code bridge, GitHub logging
│   └── offline_study.py           # Zero-cost offline multi-model peer-review simulation and archive rehearsal
└── examples/领域示例.md            # Domain-neutral rules illustrated with examples (aerospace, observation scheduling, peer review, etc.)
└── scripts/
    ├── check_docs.py              # Self-checks for doc links/anchors, private paths, frontmatter, plugin manifests & gallery hashes (required in CI)
    ├── build_gallery.py           # One-command offline rebuild of the gallery, preset comparisons, and rejection cases
    └── build_visuals.py           # One-command offline rebuild of the banner, architecture diagram, real terminal card, and social preview
```

### General Principles: Three Rule Layers (Preserving the Original Repository Conventions)

1. **Scientific norms**: claims require commensurate evidence; keep negative results and original denominators, state units, independent samples, and key assumptions; use fair controls and isolate test data; mechanical checks prove only what they check.
2. **Collaboration preferences**: judge independently based on evidence and explain in terms peers can understand; for writing and expression preferences, see the `paper-writing` examples.
3. **Project configuration**: research subject, resources, target venue, and layout are determined per project — fill unknowns with `null` rather than inheriting example values; for blank config templates see `templates/项目骨架/submission_profile.json` in `research-execution` (directory skeleton in `research-execution/templates/项目骨架/`).

More navigation:

| Document/directory | Contents |
|---|---|
| [AGENTS.md](AGENTS.md) | Repository maintenance conventions for **research-max itself** (read before modifying skills) |
| [SOURCES.md](SOURCES.md) | Rule origins, scope boundaries, and counterexamples (authoritative ledger for rule provenance) |
| [CHANGELOG.md](CHANGELOG.md) | Migration notes, implementation verification, test counts, and historical fix records |
| [project-agents/](project-agents/README.md) | Thin `AGENTS.md` (R25) and onboarding guide for a single research project |
| [base-template/](base-template/README.md) | Blank skeleton and mount script for building a private "domain base workspace" |
| [examples/领域示例.md](examples/领域示例.md) | Optional examples for research peer review, figures, aerospace, and observation scheduling (body rules stay domain-neutral) |
| [CITATION.cff](CITATION.cff) | Software citation metadata (GitHub auto-generates BibTeX/APA on the right sidebar) |

---

## Offline Verification and Tests

All offline tests **never access external accounts, never call models, and never touch real GitHub** (`integrations/github` tests use a local bare repository, URL rewriting, and a simulated GitHub API).

### Run the One-Command Documentation and Convention Self-Check Locally

```bash
python -B scripts/check_docs.py
```

### Run the Offline Unit Tests Locally

On Windows, set `$env:PYTHONUTF8="1"; $env:PYTHONDONTWRITEBYTECODE="1"` first (`export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1` on macOS/Linux). To avoid cross-talk between same-named `bridge.py` modules, run each suite in its **own working directory** in a separate Python process:

```powershell
python -B -m unittest discover -s research-execution/scripts -p 'test_*.py'
python -B -m unittest discover -s figure-craft/scripts -p 'test_*.py'
python -B -m unittest discover -s paper-writing/scripts -p 'test_*.py'
python -B -m unittest discover -s turn-report/scripts -p 'test_*.py'
python -B -m unittest discover -s base-template -p 'test_*.py'

# integrations/core is discovered from the integrations/ directory under core (uses absolute imports from core)
Push-Location integrations
python -B -m unittest discover -s core -p 'test_*.py'
Pop-Location

foreach ($d in @('codex', 'antigravity', 'claude-code', 'github')) {
  Push-Location (Join-Path 'integrations' $d)
  python -B -m unittest discover -s . -p 'test_*.py'
  Pop-Location
}
```

### Measured Test Scale (Based on the Latest Full Local Run and CI)

| Suite | Working directory | Measured local full-run count | Notes |
|---|---|---|---|
| `research-execution` | `research-execution/scripts` | 84 | Markdown tasks, plan revisions, snapshot hashes, module grouping, etc. |
| `figure-craft` | `figure-craft/scripts` | 14 | Figure PDF/SVG font size, line width, DPI, color palette, and layout self-checks |
| `paper-writing` | `paper-writing/scripts` | 22 | `prose_audit`, `writing_lint`, etc.; of these, 1 deep-syntax case requires a spaCy model + `textdescriptives` (auto-`skip`s when the model is not installed) |
| `turn-report` | `turn-report/scripts` | 15 | Conclusion-first ordering, anchor density, positive and negative examples of disclaimers and template-speak |
| `base-template` | `base-template` | 9 | `link_skills.py` mounting, preflight overwrite protection, read-only checks, copy mode, and unlink safeguards |
| `integrations/core` | `integrations` | 66 | Independent research, peer-review sealing, segmented delivery, archiving, and final-item location |
| `integrations/codex` | `integrations/codex` | 9 | Codex JSONL replay offline tests |
| `integrations/antigravity` | `integrations/antigravity` | 18 | Antigravity offline fixture tests |
| `integrations/claude-code` | `integrations/claude-code` | 41 | Claude Code bridge offline tests (including dispatch root matching under 8.3/junction alias paths) |
| `integrations/github` | `integrations/github` | 25 | Local bare repo and simulated API (slowest group, ~4 minutes) |
| **Total** | 10 separate processes | **303** | With full local dependencies: **303/303 passed, 0 skipped**; on GitHub Actions Windows without a spaCy model: **303 discovered (302 passed + 1 skipped)** |

> **Worth repeating**: these tests only prove that **software scripts, format checks, and local custody procedures** work as expected; **they do not constitute scientific validity acceptance of any research method**.

The CI configuration is in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (`permissions: contents: read`): the Ubuntu job runs `check_docs.py` and official `skills-ref==0.1.1` spec validation on all seven skills; the Windows job installs offline dependencies and runs all 10 test groups above.

---

## Roadmap (Planned but Not Implemented, Not Claimed Early)

- **Evaluate adopting Agent Plugins 1.0.0 standard packaging**: the current Agent Plugins spec (`plugin.json` schema with `additionalProperties: false` and no custom `skills` field) discovers skills by the `skills/` subdirectory convention by default, whereas this repository keeps all seven skills flat in the root. Until we decide whether to adjust directory layout or wait for spec support for explicit paths, we will not add a non-compliant root `plugin.json` (Claude Code marketplace installation already works via `.claude-plugin/`).
- **Selective English translation of detailed rule text**: the frontmatter of all 7 `SKILL.md` files already triggers in both Chinese and English, while the body rules are in Chinese (English-capable agents can read Chinese rules normally). We plan to prioritize translating the most-used offline tool instructions and base template docs rather than machine-translating every detailed rule at once and causing terminology drift.
- **Publish a Zenodo archive DOI**: generate a DOI for formal releases after enabling Zenodo–GitHub integration and add it to `CITATION.cff` (we **do not fabricate a DOI** for now).
- **Real sandbox-boundary verification checklist**: add reproducible isolation self-check steps for containers/WSL and other isolated environments instead of relying on directory conventions as a security boundary.

You are welcome to report broken rules, counterexamples, or installation problems via Issues; before opening a PR, please read [`AGENTS.md`](AGENTS.md) (maintenance rules), [`SOURCES.md`](SOURCES.md) (new rules require sources / scope boundaries / counterexamples), and the contribution conventions below.

## Contributing

- **Body rules stay domain-neutral**: put domain cases and object-specific parameters in `examples/领域示例.md` or a project's `README`/`submission_profile` — do not bake a specific project's model, parameters, or sample size into general rules.
- **Single maintenance source**: maintain each rule in only one place under its owning skill's `references/`; distribute a cross-skill shared script with only one skill (mentioning it by name elsewhere), never copy-pasting it into a second skill.
- **Links and isolation**: relative links inside a skill must not leave that skill's directory; cross-skill Markdown links are forbidden (mention across skills in plain text by name); public files must not contain private local absolute paths. `scripts/check_docs.py` automatically blocks violations of all of these.
- **Keep templates blank**: undetermined project parameters in templates are written as `<placeholder>` or `null` — never pre-filled with example answers or fabricated acceptance status.
- **Process records belong in CHANGELOG**: write test counts, migration processes, and hash snapshots to `CHANGELOG.md`, not into `SOURCES.md` (`SOURCES.md` holds only sources, boundaries, and counterexamples).

## Security, Quota, and Privacy Notes

- The repository's skills and offline scripts **do not upload your project automatically**: reading skills and running local offline checks both happen on your machine. Only when you explicitly authorize cross-client invocation (`--live`) or enable web search in a client will the relevant client send materials according to your account and network settings.
- Before submitting **unpublished manuscripts, institutionally subscribed PDFs, confidential partner data, or others' unpublished review comments** to external cloud models, confirm copyright permissions, confidentiality obligations, and your institution's rules yourself, and strip local private paths and identifying information.
- Never put API keys into prompts, task files, `.research-harness/`, or skill directories. This repository has GitHub Secret Scanning and Push Protection enabled (blocking common key formats on the GitHub side), but that is no substitute for your own key-hygiene habits.

## License

This repository uses a **primarily MIT license with two explicit script exceptions** (details in [`LICENSES/README.md`](LICENSES/README.md) and [`NOTICE`](NOTICE)):

- **MIT License** (full text in [`LICENSE`](LICENSE), Copyright (c) 2026 Huang-Yi): applies to the seven skills' rules and templates (except as noted below), offline check tools (`prose_audit.py`, `writing_lint.py`, `figure_lint.py`, `figstyle.py`, `layout_audit.py`, `palette_audit.py`, `reply_lint.py`, `research_infra.py`, etc.), `integrations/` components, `project-agents/`, `base-template/`, and documentation. Commercial and non-commercial use, modification, and redistribution are permitted with preservation of copyright notices.
- **CC BY-NC 4.0 exception (only 2 files)**: `paper-writing/scripts/ai_tone_detect.py` and `paper-writing/scripts/ai_tone_report.py` are adapted from [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone) (author **shiujan**, **CC BY-NC 4.0**). These two files and their derivative adaptations remain under **CC BY-NC 4.0** (full license text in [`LICENSES/CC-BY-NC-4.0.txt`](LICENSES/CC-BY-NC-4.0.txt)): attribution and indication of changes are required, and reuse and redistribution are **for non-commercial purposes only**.
  - CC BY-NC 4.0 **has no SA (ShareAlike) copyleft clause**, so placing these 2 scripts alongside surrounding MIT files in the same repository or toolkit does not turn the remaining MIT code non-commercial; however, if you bundle these 2 scripts into your own distribution or commercial product, you must handle their license restrictions separately. For de-AI-tone surface checks in commercial settings, use only the MIT-licensed `prose_audit.py` / `writing_lint.py`, or implement your own.

## Citation

If this repository helps your research, you are welcome to cite it via **Cite this repository** on the right side of the GitHub page (reading [`CITATION.cff`](CITATION.cff)). Current version `0.3.0`, repository URL: https://github.com/let778750-cpu/research-max . There is no DOI yet, and no fabricated DOI entry.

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

If this "evidence-first, seal before review, write boundaries plainly" research skill library helps your work, a Star is appreciated so more people can find it — and bring back counterexamples you run into via Issues.
