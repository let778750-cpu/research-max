<div align="center">
<a name="readme-top"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img src="docs/assets/banner.svg" alt="research-max: Evidence-first Agent Skills library" width="100%">
</picture>

# research-max

**Evidence-first Agent Skills for Scientific Research**
<br/>
An **evidence-first skill library** built for AI research assistants: thin entry points with on-demand loading, offline mechanical checks, and independent write-ups before anonymous peer review.

<p>
  <a href="README.en.md"><img alt="English" src="https://img.shields.io/badge/English-2563EB?style=for-the-badge"></a>
  <a href="README.md"><img alt="简体中文" src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-64748B?style=for-the-badge"></a>
</p>

<p>
  <a href="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/let778750-cpu/research-max/releases/latest"><img alt="Latest Release" src="https://img.shields.io/github/v/release/let778750-cpu/research-max?style=for-the-badge&logo=github&color=2563EB"></a>
  <a href="https://www.python.org/"><img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white"></a>
  <a href="https://agentskills.io/specification"><img alt="Agent Skills Spec" src="https://img.shields.io/badge/Agent_Skills-Spec_Validated-0EA5E9?style=for-the-badge"></a>
</p>

<p>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge"></a>
  <a href="#seven-skills-and-ready-to-use-prompts"><img alt="7 Skills" src="https://img.shields.io/badge/Skills-7_Self--Contained-4F46E5?style=for-the-badge"></a>
  <a href="#offline-gallery-and-real-self-checks"><img alt="Offline Linters" src="https://img.shields.io/badge/Offline_Linters-0_Model_Calls-0891B2?style=for-the-badge"></a>
  <a href="https://github.com/let778750-cpu/research-max/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/let778750-cpu/research-max?style=for-the-badge&logo=github"></a>
</p>

<sub>Licensing: MIT overall; 2 <code>ai_tone</code> scripts in <code>paper-writing</code> are adapted from a CC BY-NC 4.0 project and remain separately under CC BY-NC 4.0 (see <a href="NOTICE">NOTICE</a> and <a href="#license">License</a>).</sub>

<p>
  <a href="#30-second-installation"><img alt="Quick Start" src="https://img.shields.io/badge/%E2%96%B8_Quick_Start-30_Sec_Install-2563EB?style=for-the-badge"></a>
  <a href="#seven-skills-and-ready-to-use-prompts"><img alt="Skills" src="https://img.shields.io/badge/7_Skills-Self_Contained-4F46E5?style=for-the-badge"></a>
  <a href="#offline-gallery-and-real-self-checks"><img alt="Gallery" src="https://img.shields.io/badge/Gallery-Self_Checks-0891B2?style=for-the-badge"></a>
  <a href="#multi-model-independent-research-and-anonymous-peer-review"><img alt="Peer Review" src="https://img.shields.io/badge/Peer_Review-Anonymous-7C3AED?style=for-the-badge"></a>
  <a href="#pairing-with-a-research-base-workspace"><img alt="Base Pairing" src="https://img.shields.io/badge/Base_Pairing-Workspace-059669?style=for-the-badge"></a>
</p>
</div>

<details open>
<summary><kbd>📑 Table of Contents</kbd> (click to collapse or expand)</summary>

| Quick Start | Methods & Collaboration |
|---|---|
| <a href="#30-second-installation">🚀 30-Second Installation</a> (5 tested installation channels) | <a href="#multi-model-independent-research-and-anonymous-peer-review">🤝 Multi-Model Independent Research & Anonymous Peer Review</a> |
| <a href="#pain-points-and-four-differentiating-designs">💡 Pain Points and Four Differentiating Designs</a> | <a href="#pairing-with-a-research-base-workspace">🧱 Pairing with a Research Base Workspace</a> |
| <a href="#seven-skills-and-ready-to-use-prompts">🧰 Seven Skills and Ready-to-Use Prompts</a> (with copy-paste Prompts) | <a href="#comparison-with-similar-solutions">⚖️ Comparison with Similar Solutions</a> |
| <a href="#offline-gallery-and-real-self-checks">📊 Offline Gallery and Real Self-Checks</a> (including interception counterexamples) | <a href="#capability-boundaries">🛡 Capability Boundaries</a> (please read first) |
| <a href="#offline-verification-and-testing">✅ Offline Verification and Testing</a> | <a href="#repository-structure-and-documentation-guide">🗂 Repository Structure and Documentation Guide</a> |
| <a href="#roadmap-and-contributing">🗺 Roadmap and Contributing</a> | <a href="#license">📄 License</a> · <a href="#citation-and-acknowledgments">📚 Citation and Acknowledgments</a> |

</details>

**research-max** is a **domain-neutral** scientific research skill library for AI coding and research assistants (Claude Code, Codex, Cursor, Gemini CLI, Kimi Code, Antigravity, etc.): seven independently usable skills (topic selection and literature verification, experiment and reproducibility gates, paper/thesis writing, scientific plotting, reports and defense presentations, conclusion delivery, and effort stop-loss), paired with offline checker scripts that **neither access the network nor call models**, a ready-to-adapt blank **"domain base workspace"** template `base-template/`, and an optional multi-model independent research and anonymous peer-review program in `integrations/`.

> [!IMPORTANT]
> **What it is not:** It is not an autonomous paper factory, it does not decide scientific conclusions for you, and it never packages "mechanical checks passed" as "the research holds". In the zero-cost offline multi-model rehearsal, even when sealed-archive integrity verification comes back all green, the custody program still returns the field **`"accepted": false`** — **whether a conclusion is accepted is always up to the researcher**.

---

<div align="center"><sub>QUICK START · FIVE TESTED CHANNELS</sub></div>

## 30-Second Installation

The skill rules themselves are **pure Markdown with zero runtime dependencies**. The bundled offline scripts run on Python 3.12+; install optional dependencies as needed:

```bash
# Install only if you need the repository's bundled Python check/plot scripts (pure rule reading and manual AI execution do not):
pip install matplotlib numpy pymupdf pillow jieba
# Optional deep syntactic analysis (prose_audit --deep) also needs a spaCy model and textdescriptives; without them, that mode reports this honestly or skips automatically
```

### Two Primary Commands (Recommended)

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧩 Claude Code Plugin Marketplace</h3>
      <p>The official plugin manifest already declares all 7 skill directories. Paste two lines into Claude Code:</p>
      <pre><code>/plugin marketplace add let778750-cpu/research-max
/plugin install research-max@research-max</code></pre>
      <p><sub>Root <code>.claude-plugin/plugin.json</code> and <code>marketplace.json</code> are preconfigured — no need to move directories. After installation, refresh the session skill list as prompted.</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ npx skills Universal Host Install</h3>
      <p>Supports Claude Code / Codex / Cursor / Gemini CLI / Kimi Code, etc. (requires Node.js ≥ 22.20; uses the third-party <a href="https://github.com/vercel-labs/skills">vercel-labs/skills</a>):</p>
      <pre><code>npx skills add let778750-cpu/research-max --list
npx skills add let778750-cpu/research-max -a claude-code --copy -y</code></pre>
      <p><sub>The first line only lists without installing; the second installs into the current project (on Windows, <code>--copy</code> is recommended over symlinks).</sub></p>
    </td>
  </tr>
</table>

**Common `npx skills` commands and host `-a` parameter reference** (from the official `vercel-labs/skills` docs; we have tested `--list` and `--copy` hands-on):

| Goal / Host | Command or `-a` Value | Default Project Directory |
|---|---|---|
| Install a single skill only (e.g. plotting) | `npx skills add let778750-cpu/research-max -s figure-craft -a claude-code --copy -y` | `.claude/skills/` |
| Install globally for the user (all projects) | Append `-g` (`--global`) to the command | User-level skill directory |
| Claude Code / Codex / Cursor | `claude-code` / `codex` / `cursor` | `.claude/skills/` / `.agents/skills/` |
| Gemini CLI / GitHub Copilot | `gemini-cli` / `github-copilot` | `.agents/skills/` |
| Antigravity | `antigravity` (project-level) | `.agents/skills/` |
| Kimi Code CLI | `kimi-code-cli` (note: different from `gh skill`'s `kimi-cli`!) | `.agents/skills/` |

> [!NOTE]
> - For the other 70+ supported hosts, see the [vercel-labs/skills documentation](https://github.com/vercel-labs/skills).
> - `npx skills` is a third-party tool that sends anonymous usage telemetry by default; if you do not want this, set the environment variable `DISABLE_TELEMETRY=1` before running it (we set this variable throughout our own testing as well).

### Three Other Installation Methods (Also Tested)

<details>
<summary><kbd>Expand Method C: GitHub CLI gh skill install (remote or local copy install, both tested)</kbd></summary>

**Remote install directly from GitHub** (tested over the public internet against `let778750-cpu/research-max` with `exit 0`, auto-detecting the 7 skills at the repository root):

```bash
gh skill install let778750-cpu/research-max figure-craft --dir ./my-skills
# Or specify a host (defaults to project-level directory, e.g. Claude Code's .claude/skills/):
gh skill install let778750-cpu/research-max research-topic --agent claude-code
```

**Install single skills after cloning locally** (tested on `gh` 2.92+ with `exit 0`; copies rather than links, and injects provenance-tracking metadata):

```bash
git clone https://github.com/let778750-cpu/research-max.git
gh skill install --from-local ./research-max figure-craft --agent claude-code
gh skill install --from-local ./research-max research-topic --agent codex
```

</details>

<details>
<summary><kbd>Expand Method D: Zero-terminal "one-sentence install" (copy directly to your AI assistant)</kbd></summary>

Send the following text verbatim to an AI assistant that supports installing skills:

```text
Please fetch the repository from https://github.com/let778750-cpu/research-max (clone it or download the ZIP to a temporary local directory) and first run python scripts/check_docs.py to check documentation and integrity. Then install these 7 skill directories — research-topic, research-execution, paper-writing, figure-craft, report-writing, turn-report, and effort-guard — into the skill directory of the client I am currently using (or a project-level directory). Requirements: tell me your target installation path first and whether any skills with the same names already exist; never overwrite my existing same-named skills; on Windows prefer copying (or junction mounts for single-skill directories) over file symlinks; after installation confirm that every <skill-name>/SKILL.md is readable and tell me how to trigger them.
```

</details>

<details>
<summary><kbd>Expand Method E: Release skill bundle ZIP / manual copy (for intranets and offline machines)</kbd></summary>

1. Download `research-max-v0.3.0-skills.zip` from [Releases](https://github.com/let778750-cpu/research-max/releases/latest) (contains the top-level 7 skill directories + `LICENSE` + `NOTICE` + `LICENSES/`, with no test caches; SHA-256 checksums are listed in the Release notes for verification).
2. After unzipping, copy the skill directories into `.claude/skills/` or `.agents/skills/` as needed. All seven skills are **self-contained** — copying just the `figure-craft` directory alone works independently.
3. **Note on cross-skill shared scripts**: By repository convention, `report-writing` ships no Python scripts of its own; its mechanical writing checks call `paper-writing`'s `writing_lint.py` and `ai_tone_detect.py` by name. If you install `report-writing` without `paper-writing`, the rule text itself still works; when the model tries to invoke those offline scripts and they are not installed, it should state that honestly rather than pretend to have run them.

</details>

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>WHY RESEARCH-MAX · NOT A PAPER FACTORY</sub></div>

## Pain Points and Four Differentiating Designs

Many research AI tools try to "write the whole paper for you". `research-max` deliberately takes the opposite path: **turn the stages most prone to hallucination, most prone to drifting off course, and least deserving of blind model discretion into explicit rules and local mechanical gates.**

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>📄 1. D8 Full-Text Missing-Item Hard Pause</h3>
      <p>If full text cannot be read, it never pretends otherwise. Close reading that depends on full text must first save the full text locally and convert it to usable Markdown. When required full texts are missing, it merges them into <b>one</b> missing-item briefing, gives a single unified drop path, and <b>pauses that line</b> — never substituting abstracts for mechanism details.</p>
      <sub>Skill: research-topic · Batched D8 notices instead of alert spam; resumes after supplementary files are verified</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🧪 2. Protocol Freeze & G0–G9 Gates</h3>
      <p>Freeze metrics, baselines/controls, and acceptance criteria before running experiments. Separate exploratory sets from held-out test sets, and preserve negative results and original denominators. Offline tools record tasks, plan revisions, and file hash snapshots — changing a plan never leaves an unrecorded backroom edit.</p>
      <sub>Skill: research-execution · research_infra.py works fully offline</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔍 3. Offline Checks Truly Use 0 API</h3>
      <p>Prose rhythm and information conservation, real PDF font sizes and line widths, evidence anchor density, boilerplate detection in reports — all read only local files, call no models, and never touch originals. Even "vetoed features" (such as mistaking sentence-length variation for AI tone) are published openly in the ledger.</p>
      <sub>SOURCES.md records provenance, scope boundaries, and counterexamples without posing as universal laws</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🔒 4. Seal First, Review Anonymously; Program Never Self-Approves</h3>
      <p>Multi-model discussion requires each participant to write an independent case and seal its hash first, then exchange complete anonymized originals for review. Per-segment receipt codes and final-item checks are verified, and failed attempts are deliberately retained. Even an all-green archive returns <code>accepted: false</code> — the verdict belongs to humans.</p>
      <sub>Optional integrations · Simulated by default at zero cost · Real calls only with explicit --live</sub>
    </td>
  </tr>
</table>

<details>
<summary><kbd>Expand to view: comparison of 5 typical research failure scenarios</kbd></summary>

| Real Pain Point in Research | How Common AI Workflows Fail | How research-max Responds |
|---|---|---|
| Concluding after reading only abstracts | Presenting secondhand abstracts or common-sense gap-filling as "proven by the paper", hallucinating or exaggerating citations | `research-topic` **D8 full-text hard prerequisite**: missing items merged into a single briefing and **that line paused** — abstracts never substitute |
| Moving goalposts mid-experiment while failed results quietly vanish | Re-running until significant and reporting only the best run | `research-execution` **freezes protocol and acceptance criteria first**, isolates test/tuning data, and preserves negative results and original denominators; offline tools record hash snapshots |
| Prose sounding more AI-like and defensive with every revision | Piling up "it is worth noting / in conclusion / for reference only", or deleting necessary qualifiers | `paper-writing` separates positive craft from auditing; `reply_lint`/`ai_tone_detect` flag tiered candidates **without altering facts or inferring whether an author is AI**, never touching vetoed features |
| Figures looking fine on screen but failing font-size or grayscale checks on submission | Stretched bitmaps, wrong journal column width, color-only encoding unreadable in grayscale | `figure-craft` journal presets + **two-layer checks**: pre-export layout geometry check + post-export PDF/SVG typography check, with automatic grayscale previews and hash manifests |
| Asking several models to review each other, only to get mutual praise or mutual "copying" | All models start from the same moderator summary/notes, or read each other's answers while writing | Optional `integrations`: **independent cases sealed first, then complete anonymized originals exchanged for review**; per-segment receipt codes, final-item and hash checks, and retained failure logs |

Further reading: [Three-layer rule explanation and original repository conventions](#repository-structure-and-documentation-guide) · [`SOURCES.md`](SOURCES.md) (authoritative ledger of rule provenance, scope boundaries, and counterexamples)

</details>

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>SEVEN SELF-CONTAINED SKILLS · THIN ENTRYPOINTS (13–29 LINES)</sub></div>

## Seven Skills and Ready-to-Use Prompts

Each skill's `SKILL.md` entry point is only **13–29 lines** long (the official recommended cap is 500 lines): first decide which skill matches the current problem, then read only the `references/` files you need according to the rule map inside that skill. **You do not need to run an entire 35-stage pipeline just to draw one figure.**

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🔭 <a href="research-topic/SKILL.md">research-topic</a></h3>
      <p>Topic reframing, novelty search and nearest-neighbor counter-evidence, full-text close reading, and evidence synthesis; D8 missing-text pause.</p>
      <blockquote>"I want to work on X — first check neighboring work from the last three years, focusing on counter-evidence. Do not draw conclusions on anything whose full text you haven't read."</blockquote>
      <sub>Core assets: deep research & literature synthesis, single-paper close-reading verification protocol</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🧪 <a href="research-execution/SKILL.md">research-execution</a></h3>
      <p>Experimental design and G0–G9 gates, data admission, statistical evaluation, cross-Harness handoff, and skeleton tooling.</p>
      <blockquote>"Turn the experimental plan into executable TASKS and acceptance criteria — freeze the evaluation metrics before running."</blockquote>
      <sub>Offline tool: research_infra.py (init / check / hash, etc.)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>✍️ <a href="paper-writing/SKILL.md">paper-writing</a></h3>
      <p>Paper/thesis/proposal drafting and revision, formula–citation cross-checking, final-draft de-AI-tone auditing, and submission/revision responses.</p>
      <blockquote>"Polish my Method paragraphs, keep every number and qualifier, and list the changes and open questions afterward."</blockquote>
      <sub>Offline tools: writing_lint.py · prose_audit.py (plus the two ai_tone scripts under CC BY-NC 4.0)</sub>
    </td>
    <td width="50%" valign="top">
      <h3>📈 <a href="figure-craft/SKILL.md">figure-craft</a></h3>
      <p>Journal/thesis data plots, error and distribution representation, schematics and architecture diagrams, and export preflight checks.</p>
      <blockquote>"Plot convergence at double-column width with median and 95% bands, export PDF, and check font sizes and grayscale."</blockquote>
      <sub>Offline tools: figstyle.py · layout_audit.py · figure_lint.py + journal presets and recipes</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎤 <a href="report-writing/SKILL.md">report-writing</a></h3>
      <p>Non-paper progress reports, review dossiers, formal records, and defense slide outlines with page-by-page scripts.</p>
      <blockquote>"Organize this into a group-meeting outline and a 15-minute script, flagging which conclusions still lack experimental evidence."</blockquote>
      <sub>Shared checks: calls paper-writing's offline text checker scripts by name</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🎯 <a href="turn-report/SKILL.md">turn-report</a></h3>
      <p>Conclusion-led formal delivery, major-change and failure retrospectives, evidence anchor binding, and removal of disclaimer boilerplate.</p>
      <blockquote>"Give me a formal conclusion-first report: clear evidence anchors, boundaries grouped in one place, no polite filler."</blockquote>
      <sub>Offline tool: reply_lint.py (conclusion line, anchor density, disclaimer distribution, template tone, etc.)</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🛟 <a href="effort-guard/SKILL.md">effort-guard</a></h3>
      <p>Resource trade-offs and budget tiers, protecting early exploration space, diagnosing repeated failures and defensive over-checking.</p>
      <blockquote>"Eight revision rounds and still unstable: keep investigating, switch methods, or cut losses? Which checks are just spinning wheels?"</blockquote>
      <sub>Criteria: overcompensation diagnosis, stop-loss triggers, exploration budget protection</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🌐 <a href="integrations/README.md">Optional Extension: Cross-Client Components</a></h3>
      <p>Cross-client collaboration and record-keeping programs beyond the seven core skills, enabled on demand under separate authorization.</p>
      <blockquote>"Use Codex and Kimi for an independent discussion this round: write separately first, then run two peer-review rounds after sealing."</blockquote>
      <sub><a href="integrations/独立研究.md">Independent Research & Anonymous Peer Review</a> · <a href="integrations/claude-code/README.md">Claude Code Bridge</a> · <a href="integrations/github/README.md">GitHub Record Component</a></sub>
    </td>
  </tr>
</table>

<details open>
<summary><kbd>📋 Click to expand / collapse: Ready-to-use Prompt handbook for all seven skills (bilingual + core reference files)</kbd></summary>

<details>
<summary><b>research-topic — topic novelty search, full-text close reading, and D8 missing-text verification</b></summary>

**Core reference rules**: [Deep Research & Literature Synthesis Protocol](research-topic/references/深度调研与文献综合规范.md) · [Paper Close-Reading & Evidence Verification Protocol](research-topic/references/论文精读与证据核验规范.md)

```text
[中文] 请用 research-topic 技能处理这个候选方向：<一两句话描述方向与场景>。先做问题拆解与近邻反查，列出最接近的 3–5 类工作和各自局限。凡是要依赖全文才能判断的细节，先获取并精读全文 Markdown；必需全文拿不到的按 D8 合并成一份缺件清单（题名、DOI/链接、统一存放路径）并暂停该线，不要拿摘要充数。最后给出“值得做 / 已被做掉 / 需要改问题”的判断与证据位置。
[English] Use the research-topic skill on this candidate idea: <1–2 sentences>. Decompose the question and search for nearest neighbors and counter-evidence, listing 3–5 closest lines of work and their limitations. For any detail requiring full text, obtain and read full text converted to Markdown first. If required full texts are unavailable, follow D8: merge missing items into one briefing (title, DOI/link, single drop path) and pause that line instead of relying on abstracts. Conclude with pursue / already done / reframe, each tied to concrete evidence locations.
```

</details>

<details>
<summary><b>research-execution — experimental design, freeze gates, and reproducibility</b></summary>

**Core reference rules**: [Protocol Implementation & Task Gates](research-execution/references/方案落地与任务关卡.md) · [Workflow & Gates](research-execution/references/流程与关卡.md) · [Statistical Evaluation & Result Diagnosis](research-execution/references/统计评价与结果诊断.md) · [Cross-Harness Task Execution](research-execution/references/跨Harness任务执行.md)

```text
[中文] 请用 research-execution 技能把下面的实验想法落到可执行协议：<描述实验想法、数据与算力约束>。先区分哪些已经在探索阶段看过、哪些必须作为隔离测试集；写明评价指标、基线/对照、随机种子与重复次数、失败判据，并映射到适用的 G0–G9 关卡。帮我初始化或更新项目的 TASKS.md（不要手编验收通过状态），指出哪些信息缺失需要我确认，不编造资源数字。
[English] Use research-execution to turn this experimental idea into an executable protocol: <idea, data, compute constraints>. Separate exploratory observations from held-out test data. Specify metrics, baselines/controls, seeds and repetitions, failure criteria, and applicable G0–G9 gates. Create or update TASKS.md (never fabricate acceptance status), list missing decisions I must confirm, and never invent resource numbers.
```

</details>

<details>
<summary><b>paper-writing — paper drafting, revision, and de-AI-tone auditing</b></summary>

**Core reference rules**: [Final-Draft De-AI-Tone Detection & Semantic Criteria](paper-writing/references/成稿去AI味检测与语义判据.md) · [Submission & Revision Responses](paper-writing/references/投稿与修回.md) · [Positive Drafting & Sentence/Paragraph Craft](paper-writing/references/正向起草与句段工法.md)

```text
[中文] 请用 paper-writing 技能处理下面的稿件/段落：<粘贴或给出文件路径>，目标期刊/学位论文模板是 <模板或 null 待填>。先核对主张、数字、公式符号与引文是否互相一致，再按句段工法做最小必要修改。如果是成稿冻结后的去 AI 味任务：先跑检测并交“改前报告”等我确认，只改确认的 A/B 级项，不动结构、不删必要限定、不碰已否决特征；不要宣称能证明文本出自 AI。
[English] Use paper-writing on this manuscript/paragraph: <paste or path>, target venue/template: <template or null>. Check claim–number–formula–citation consistency first, then apply minimal edits following sentence/paragraph craft rules. For post-freeze de-AI-tone cleanup: run detection and present a before-report for my confirmation first; change only confirmed items, keep structure and necessary qualifiers intact, leave vetoed non-signals alone, and never claim to prove AI authorship.
```

</details>

<details>
<summary><b>figure-craft — publication-grade scientific figures and export preflight</b></summary>

**Core reference rules**: [Journal & Thesis Layout Presets](figure-craft/references/期刊与学位论文版式预设.md) · [Error, Uncertainty & Distribution Representation](figure-craft/references/误差、不确定性与分布表达.md)

```text
[中文] 请用 figure-craft 技能把这组数据/结果画成论文图：<数据文件或数值>。目标期刊预设 <nature / ieee / aiaa / elsevier / cn-journal / thesis>，栏宽 <single / double>，语言 <zh / en>。先写清这张图要回答的一个科学问题和图件契约（误差棒/区间代表什么、样本量 n、是否合成示例数据），再选图型出矢量 PDF/SVG，并用导出后的 PDF 跑 figure_lint、检查灰度可读性。数据图优先用模板或配方结构改造，并在 manifest 的 sources 里登记真实数据来源。
[English] Use figure-craft to plot this data for a paper: <data file or values>. Target profile <nature / ieee / aiaa / elsevier / cn-journal / thesis>, width <single / double>, language <zh / en>. State the single scientific question and figure contract first (what error bars/bands mean, sample size n, whether data is synthetic), then produce vector PDF/SVG, run figure_lint on the exported PDF, and check grayscale readability. Record real data provenance in the manifest sources.
```

</details>

<details>
<summary><b>report-writing — non-paper reports, reviews, and defense presentations</b></summary>

**Core reference rules**: [Non-Paper Report Writing Standard](report-writing/references/非论文报告写作规范.md)

```text
[中文] 请用 report-writing 技能把以下材料整理成 <工作进展报告 / 项目评审材料 / 毕业答辩 PPT 大纲与逐页讲稿 / 学术报告讲稿>：<材料位置或要点>。听众是 <听众背景>，时长/篇幅 <约束或 null>。严格区分“已验证结论”“当前倾向解释”和“待验证假设”，每页/每节给出明确的论点句与支撑图表位置；涉及文本自检时用 paper-writing 的离线脚本并注明结果范围。
[English] Use report-writing to turn these materials into a <progress report / review dossier / thesis defense slide outline + speaker notes / talk script>: <materials>. Audience: <audience>, length/time budget: <budget or null>. Keep verified conclusions, working interpretations, and open hypotheses distinct; give each slide/section a claim-led message with supporting figures, and note the scope of any offline text checks used.
```

</details>

<details>
<summary><b>turn-report — evidence-anchored, conclusion-first delivery</b></summary>

**Core reference rules**: [Conclusion-First Reporting Structure](turn-report/references/结论优先汇报结构.md) · [Over-Defensive Wording Diagnosis & Rewrite](turn-report/references/过度防御表述诊断与改写.md)

```text
[中文] 请用 turn-report 技能为刚才这一轮工作写正式交付汇报（或者先只给框架示例）。要求：第一句就是核心结论；关键数字、代码位置或文件给出可核查锚点；所有局限、未做的验证和不确定性集中放进“边界与未做”段落，正文里不要反复出现“仅供参考/可能存在/一定程度上”；如实写明哪些是实际运行得到的、哪些尚未重跑。写完后可用 turn-report 的 reply_lint.py 自检并附上真实退出码。
[English] Use turn-report to write a formal delivery report for the work just completed. Lead with the core conclusion in the very first sentence; attach verifiable anchors (numbers, file/code locations) to key claims; consolidate all limitations, untested assumptions, and uncertainties into a dedicated "Boundaries / Not done" section without sprinkling hedging boilerplate throughout; state explicitly what was actually run vs not rerun. You may self-check with turn-report's reply_lint.py and report its real exit code.
```

</details>

<details>
<summary><b>effort-guard — effort trade-offs, stop-loss, and exploration protection</b></summary>

**Core reference rules**: [Exploration Budget & Divergence Protection](effort-guard/references/探索预算与发散保护.md) · [Overcompensation Diagnosis & Stop-Loss Criteria](effort-guard/references/过度补偿诊断与止损判据.md)

```text
[中文] 请用 effort-guard 技能帮我评估当前的投入处境：<描述已投入时间/算力、已尝试的修复、卡住的现象、Deadline 或预算约束>。区分三种情况：① 这是早期探索必须交的学费，不该过早掐死；② 这是同类失败反复发生、需要先改变方法或诊断假设；③ 这是低增益的防御性细查，继续投入也不会改变结论。给出继续 / 转向 / 暂停的触发条件与预算上限（缺约束的地方标 unknown，不替我编预算数字）。
[English] Use effort-guard to assess my current resource trade-off: <time/compute already spent, fixes tried, failure pattern, deadline or budget constraints>. Separate three cases: (1) necessary early exploration that should not be killed prematurely; (2) repeated failure modes requiring a method or hypothesis change; (3) low-yield defensive over-checking that cannot change the conclusion. Propose explicit continue / pivot / pause triggers and budget caps, marking unknown constraints as unknown instead of inventing numbers.
```

</details>


</details>

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>OFFLINE GALLERY · REAL SELF-CHECKS & REAL FAILURES</sub></div>

## Offline Gallery and Real Self-Checks

The figures below **are neither mockups nor borrowed illustrations from other papers**: every one is generated from **fixed-seed synthetic data (not real experimental results)** using the built-in recipes in `figure-craft/templates/recipes/`, exported offline to vector PDF/SVG, 300 DPI previews, grayscale images, and a per-file SHA-256 provenance manifest (`.manifest.json`).

> [!TIP]
> **Reproduce the entire gallery offline with one command**: After installing `matplotlib numpy pymupdf pillow`, run `python scripts/build_gallery.py` ([script source](scripts/build_gallery.py)). It automatically rebuilds the gallery, preset comparisons, and self-check interception counterexamples, and verifies hashes and the absence of private paths byte-for-byte.

### 1. Main Gallery (Nature single-column preset, 6/6 passing both `layout_audit` and post-export `figure_lint`)

| Convergence Median + 95% Bootstrap Band | Multi-Regime Response Quantile Bands | Between-Group Sample Points & Mean Intervals |
|---|---|---|
| <p align="center"><a href="docs/assets/gallery/convergence.pdf"><img src="docs/assets/gallery/convergence.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/convergence.pdf">PDF</a> · <a href="docs/assets/gallery/convergence.svg">SVG</a> · <a href="docs/assets/gallery/convergence.gray.png">Grayscale</a></sub></p> | <p align="center"><a href="docs/assets/gallery/response_band.pdf"><img src="docs/assets/gallery/response_band.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/response_band.pdf">PDF</a> · <a href="docs/assets/gallery/response_band.svg">SVG</a> · <a href="docs/assets/gallery/response_band.gray.png">Grayscale</a></sub></p> | <p align="center"><a href="docs/assets/gallery/group_comparison.pdf"><img src="docs/assets/gallery/group_comparison.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/group_comparison.pdf">PDF</a> · <a href="docs/assets/gallery/group_comparison.svg">SVG</a> · <a href="docs/assets/gallery/group_comparison.gray.png">Grayscale</a></sub></p> |
| **Friedman Critical Difference (CD) Diagram** | **Resource Windows & Scheduling Conflicts** | **Paired Before/After & Individual Deltas (Two-Panel)** |
| <p align="center"><a href="docs/assets/gallery/cd_diagram.pdf"><img src="docs/assets/gallery/cd_diagram.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/cd_diagram.pdf">PDF</a> · <a href="docs/assets/gallery/cd_diagram.svg">SVG</a> · <a href="docs/assets/gallery/cd_diagram.gray.png">Grayscale</a></sub></p> | <p align="center"><a href="docs/assets/gallery/gantt.pdf"><img src="docs/assets/gallery/gantt.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/gantt.pdf">PDF</a> · <a href="docs/assets/gallery/gantt.svg">SVG</a> · <a href="docs/assets/gallery/gantt.gray.png">Grayscale</a></sub></p> | <p align="center"><a href="docs/assets/gallery/paired.pdf"><img src="docs/assets/gallery/paired.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/paired.pdf">PDF</a> · <a href="docs/assets/gallery/paired.svg">SVG</a> · <a href="docs/assets/gallery/paired.gray.png">Grayscale</a></sub></p> |

> Summary verification: [Post-export `figure_lint` report (`exit_code: 0`)](docs/assets/gallery/reports/figure_lint-main.txt) · [Full gallery index and per-figure manifest links](docs/assets/gallery/README.md)

### 2. Grayscale Printing and Journal Preset Adaptation

Using the Okabe-Ito colorblind-safe palette plus **redundant encoding by line style (solid/dashed/dotted) and marker (circle/square/triangle)**, the three curves remain distinguishable under black-and-white laser printing (grayscale luminance contrast notices are still printed honestly for human judgment). The same `convergence.py` switches only `--profile` and `--lang` to adapt column width, fonts, minimum font size, and language automatically:

| Nature Grayscale Print Simulation (automatic `.gray.png`) | IEEE (English · Times New Roman 8pt) | Chinese Journal (SimSun + Times New Roman for Western text) |
|---|---|---|
| <p align="center"><img src="docs/assets/gallery/convergence.gray.png" width="100%"></p> | <p align="center"><a href="docs/assets/gallery/presets/ieee/convergence.pdf"><img src="docs/assets/gallery/presets/ieee/convergence.preview.png" width="100%"></a></p> | <p align="center"><a href="docs/assets/gallery/presets/cn-journal/convergence.pdf"><img src="docs/assets/gallery/presets/cn-journal/convergence.preview.png" width="100%"></a></p> |

### 3. Text Self-Check Before/After: Real `reply_lint` Scores (Computed Live by Script)

The infographic below was generated by `scripts/build_visuals.py` **actually running** `turn-report/scripts/reply_lint.py` at build time. Its inputs are two fixed strings from `turn-report`'s self-test file `test_reply_lint.py` (the boilerplate sample `HEDGED_SAMPLE` and the evidence-anchored sample `GOOD_SAMPLE`), plotted directly from the real JSON metrics — not a single number is hand-fabricated:

<p align="center">
  <img src="docs/assets/before-after-reply.svg" alt="Real reply_lint Before/After comparison: boilerplate sample with 0 anchors and 5 disclaimers exits 2; anchored sample with 23 anchors exits 0" width="100%">
</p>

Source scripts: [scripts/build_visuals.py](scripts/build_visuals.py) · Sample definitions: [turn-report/scripts/test_reply_lint.py](turn-report/scripts/test_reply_lint.py)

<details>
<summary><kbd>Expand to view: full terminal transcripts of 6 real offline commands (5 exit 0 + 1 exit 2) and transcript text</kbd></summary>

<p align="center">
  <img src="docs/assets/demo-terminal.svg" alt="Real offline command output terminal demo card" width="100%">
</p>

Full unabridged commands, JSON, and exit codes: [docs/assets/demo-terminal-transcript.txt](docs/assets/demo-terminal-transcript.txt)

</details>

### 4. Self-Checkers Also Say "No": Two Real Interception Counterexamples

Many tool demos show nothing but green lights. We keep complete real cases in the repository where **the self-checker itself fails an output on the spot** ([view the counterexample directory README](docs/assets/gallery/audit-cases/README.md)):

| Real Counterexample | What Layer 1 Check Says | How Layer 2 Blocks It | Raw Report Links |
|---|---|---|---|
| **Superscript/subscript scaling missed**: in `pareto` at a 7 pt base font size, mathtext super/subscripts shrink to **4.90 pt** | In-memory pre-export `layout_audit` reports "no mechanically detectable layout issues found" (it only reads the 7 pt base value) | Post-export PDF `figure_lint` detects **4.90 pt < Nature minimum 5 pt** and judges "not passed; must not be delivered per rules" (exit 2) | [Raw `figure_lint.txt`](docs/assets/gallery/audit-cases/pareto-min-font/figure_lint.txt) |
| **Double-column recipe mistakenly given `--width single`**: long axis label of `residual_diagnostics` overflows the canvas | Used correctly at default `double`: passes (exit 0) | Forced to single-column: `layout_audit` flags `Standardized residual` out of bounds and fails it (exit 2) | [Single-column failure report](docs/assets/gallery/audit-cases/residual-diagnostics-single-wrong/layout_audit.txt) · [Double-column correct report](docs/assets/gallery/audit-cases/residual-diagnostics-double-correct/layout_audit.txt) |

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>MULTI-MODEL PEER REVIEW · ZERO-COST OFFLINE REHEARSAL INCLUDED</sub></div>

## Multi-Model Independent Research and Anonymous Peer Review

This repository splits cross-client collaboration into **two independent, optional tracks**, with each component authorized on demand and never enabled automatically:

<p align="center">
  <img src="docs/assets/peer-review-flow.svg" alt="Five-step workflow and permission boundaries diagram for multi-model independent research and anonymous peer review" width="100%">
</p>

| Track | Supported Targets | Use Case | Rules & Program Entry |
|---|---|---|---|
| **Multi-model independent research and anonymous peer review** (`research`) | Invited participants: [`codex`](integrations/codex/README.md), [`kimi-code`](integrations/kimi-code/README.md), [`antigravity`](integrations/antigravity/README.md) (different models/reasoning tiers can be specified, or different configs of the same client) | Let 2–4 model tracks gather evidence and answer independently, exchange complete anonymized reports for review after sealing, and preserve disagreements and experimental rechecks | [Full independent research guide](integrations/独立研究.md) |
| **Cross-Harness single-module execution & logging** | Claude Code bridge, Codex / Antigravity standalone experiments, GitHub module records | Dispatch an authorized module to another Harness for execution in an isolated copy and retrieve artifacts for review; or use Issues/PRs to present progress (task status still lives only in Markdown) | [Cross-Harness task execution](research-execution/references/跨Harness任务执行.md) · [Cross-model research & experiments](integrations/README.md) · [Claude Code bridge](integrations/claude-code/README.md) · [GitHub record component](integrations/github/README.md) |

### Zero-Cost Hands-On Rehearsal (Simulated by Default: No Login, No Real Model Calls, No Quota Used)

You do not need to configure three accounts first. Run the three commands below inside the `integrations/` directory (Python 3.12; replace `$out` with a new directory that does not yet exist):

```powershell
cd <research-max-path>\integrations
$out = Join-Path $PWD '<temp-rehearsal-dir>'
python -B offline_study.py --out $out
python -B codex/bridge.py research --root (Join-Path $out codex) --id trial --verify-zip
python -B antigravity/bridge.py research --root (Join-Path $out antigravity) --id trial --verify-zip
```

**Key points from our real local run (all three commands exited `exit 0`):**
- Rehearses both **Codex as moderator** and **Antigravity as moderator**: synthetic literature + two data groups, simulated participants (`"simulated_participants": true`, `"clients_called": false`), with each party undergoing **2 peer-review rounds** and the run **deliberately producing and retaining 2 failed attempts** (`"failed_attempts": 2`) — failures are never silently wiped away.
- The `trial.zip` files generated at both ends pass offline `--verify-zip` verification: **`"integrity": "ok"`, `"entries": 149`** (hashes verified for all 149 files individually, without executing any code inside the archives).
- The returned result explicitly states **`"accepted": false`**. You can open `trial/问题归纳.md`, `trial/原始记录.md`, and `实验索引.md` in the rehearsal directory to inspect them yourself.

### Daily Use: Just Speak Naturally in Your Main Window

> **Conversation examples**
> - "Use Codex and Kimi to independently discuss whether this method assumption holds — set Kimi's reasoning effort to max. Write independently first without looking at each other."
> - "Add Gemini this time. All three tracks read the same original PDFs; run two peer-review rounds only after everyone has submitted and sealed."
> - "Just one external track with Codex: help me check whether the attribution conclusions in this comparison table hold up."

View locally configured and cached available model options (lists options only — no login, no task dispatch):

```powershell
# Run inside the integrations/ directory; either entry works to inspect:
python -B codex/bridge.py research --list
```

The moderator writes the current round's choices into `participants` for this session task (kept only on the local custody side). **Only when you explicitly permit cross-client sharing, external material transfer, and anonymous peer review, and have verified account availability, may the moderator add `--live` to dispatch to real clients.** For parameter details (`--rounds`, `--web`, `--frame-bytes`, `--progress` checkpoint resumption, etc.), see [`integrations/独立研究.md`](integrations/独立研究.md).

> [!WARNING]
> **Real boundaries of peer review and cross-client runs:**
> - **Tested CLI versions** (per the original records in [`CHANGELOG.md`](CHANGELOG.md)): Codex CLI `0.179.0` and Kimi Code CLI `2.11.1` (one authorized real short call each); Antigravity CLI `1.5.32` (Windows integration verification; recent peer-review runs did not call the real Gemini account again). Compatibility beyond these versions must be verified on your own.
> - **Quota and authorization**: Without `--live`, no real model is called; only explicit `--live` (or `experiment --approve`) consumes the selected account's quota, and the program forbids purchasing top-ups.
> - **Directory isolation ≠ OS security sandbox**: Temporary directories, junctions, and "do not read" prompts cannot stop a process with local disk permissions from inspecting other directories. For strong isolation, verify real OS/container boundaries yourself. Multiple sessions of the same model also do not automatically constitute corroboration by "independent models".
> - **Agreement does not equal correctness**: Multiple model tracks can share the same false premise. The program checks versions, receipt codes, report hashes, and counterexamples, but final judgment belongs to the researcher; when `--web` is not enabled, you must not claim web access based on a model's self-report.

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>PAIRING WITH YOUR DOMAIN BASE WORKSPACE</sub></div>

## Pairing with a Research Base Workspace

If your research goes beyond writing a single paper — if you maintain **a domain literature library, multiple sub-projects, domain solver/simulation code, and state across weeks and months** on your local machine — we recommend placing `research-max` at the **method library layer**, wrapped inside your own **private domain base workspace** (this repository provides a **blank, de-identified template** `base-template/` that contains no personal private materials).

<p align="center">
  <img src="docs/assets/pairing-architecture.svg" alt="Four-layer pairing architecture diagram of research-max and a domain base workspace" width="100%">
</p>

> Full guides and source code: [Pairing guide (Chinese)](docs/pairing-with-base.md) · [Pairing guide (English)](docs/pairing-with-base.en.md) · [Template README](base-template/README.md) · [Mermaid source](docs/diagrams/pairing-architecture.mmd) · For lightweight single-project onboarding, use just [project-agents/AGENTS.md](project-agents/AGENTS.md) ([onboarding guide](project-agents/README.md)).

### Six Core Ideas Distilled from a Long-Term Research Workspace

<table>
  <tr>
    <td width="33%" valign="top">
      <b>1️⃣ Thin Resident Constitution + On-Demand Routing</b><br/>
      Root <code>AGENTS.md</code> holds only role separation, D8, and authorization bottom lines (reuse <code>project-agents/AGENTS.md</code>, about 45 lines); <code>.claude/CLAUDE.md</code> starts with <code>@../AGENTS.md</code>, and <code>GEMINI.md</code> points back to the same root spec. After context compaction or switching windows, check the user's latest verbatim corrections first, then consult <code>TASKS.md</code>.
    </td>
    <td width="33%" valign="top">
      <b>2️⃣ Flat Mounting + Safe Preflight</b><br/>
      Mount the seven skills separately into <code>.claude/skills/&lt;name&gt;</code> and <code>.agents/skills/&lt;name&gt;</code>. <a href="base-template/link_skills.py">link_skills.py</a> uses Windows <code>mklink /J</code> junctions (no admin rights needed), with <b>batch-wide preflight checks that leave everything untouched if any manual same-named directory exists</b>, supporting <code>--check</code>, <code>--copy</code>, and <code>--unlink</code>.
    </td>
    <td width="33%" valign="top">
      <b>3️⃣ Central Literature Library + Neutral Evidence Packets</b><br/>
      <code>stable_id</code> deduplicates preprint/conference/journal versions (preventing double-counted evidence); <code>fulltext.md</code> carries physical page anchors. <b>When supplying packets to invited models, strip <code>notes.md</code>, annotations, and reading status</b> — send only originals, matching-version full text, and pure metadata manifests; missing required items trigger a D8 pause.
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <b>4️⃣ Three-Layer Record Separation + Blind-Review Isolation</b><br/>
      Verbatim dialogue archives, project <code>PLAN.md</code>/<code>TASKS.md</code>, and an idea/shelved-hypothesis cursor library are kept separate. Artifacts store path pointers only, and unchanged runs write nothing. <b>Invited independent research, anonymous blind review, and tested sessions are strictly forbidden from reading or writing the research memory library</b>, preventing author thinking from contaminating blind reviews.
    </td>
    <td width="33%" valign="top">
      <b>5️⃣ Deterministic Framework: LLMs Only Propose</b><br/>
      Modifications to domain solver/simulation state must be executed by a <b>deterministic verifier + transactional commit</b>; LLMs have no direct state-write permission. Run engineering regressions on offline/fake mode by default, with <b>separate evidence</b> for engineering self-checks passing, real models completing runs, and scientific metrics being valid; compare multi-Agent gains fairly against classic workflows under equal budgets.
    </td>
    <td width="33%" valign="top">
      <b>6️⃣ Submission Experience Library: Query Counterexamples</b><br/>
      Query positive and negative cases by problem types such as "extrapolation failure / confounded attribution / metric sensitivity / reviewer–decision mismatch" (guarding against survivorship bias). Distinguish desk rejection / withdrawal / resubmission and merge multiple rounds from the same source. Ingest entries under a <b>three-tier grading of "case clue → conditional reminder → general method"</b>, never turning one rejection into a universal dogma.
    </td>
  </tr>
</table>

### Build a Clean Base Skeleton in 5 Minutes

Try this in a temporary or new directory (it will not touch your existing projects; replace the placeholders including the angle brackets):

```powershell
# Windows PowerShell (copies template + mounts skill junctions; never requires admin rights)
$repo = '<research-max-path>'
$base = '<base-root>'
New-Item -ItemType Directory -Force -Path $base | Out-Null
if (-not (Test-Path "$base\AGENTS.md")) { Copy-Item "$repo\project-agents\AGENTS.md" "$base\AGENTS.md" }
if (-not (Test-Path "$base\README.md")) { Copy-Item "$repo\base-template\workspace-README.template.md" "$base\README.md" }
New-Item -ItemType Directory -Force -Path "$base\.claude" | Out-Null
if (-not (Test-Path "$base\.claude\CLAUDE.md")) { Copy-Item "$repo\base-template\.claude\CLAUDE.md" "$base\.claude\CLAUDE.md" }

python "$repo\base-template\link_skills.py" --root $base --check   # Read-only check first (exit code 1 when unmounted is expected)
python "$repo\base-template\link_skills.py" --root $base            # Mount all 7 skills and write .gitignore
python "$repo\base-template\link_skills.py" --root $base --check    # Re-verify everything is in place (exit 0)
```

On macOS / Linux, replace with `mkdir -p` and `cp -n`, then run the same `python3 "$repo/base-template/link_skills.py" --root "$base"`. For the remaining flags (`--skills`, `--copy`, `--unlink`, `--repo`), see `python link_skills.py --help` and the [base-template docs](base-template/README.md).

### Public Ecosystem: Four Independently Selectable Sister Projects

All four are **public repositories**, installed independently under different licenses. Mix and match only the stages you need (no forced bundling):

| Project | License | Stage Covered | Place in This System |
|---|---|---|---|
| [**research-max**](https://github.com/let778750-cpu/research-max) (this repo) | MIT (2 scripts CC BY-NC 4.0) | Seven research protocols, offline checks, base template, multi-model isolated research & anonymous peer review | Method layer and collaboration governance core |
| [**transfer-plus**](https://github.com/let778750-cpu/transfer-plus) | AGPL-3.0 | Bilingual Chinese–English PDFs for Zotero papers: local BabelDOC layout, vector formula preservation, files never leave your machine | Helps read original texts; ingestion verification still follows `research-topic` / D8 rules |
| [**dialogue-trace**](https://github.com/let778750-cpu/dialogue-trace) | MIT | Cross-task research memory and research timeline skill for Codex (optional Obsidian timeline) | Can serve as the base's "research memory layer" implementation (its preview notes it currently supports only Codex on Windows; invited/blind-review read bans still apply) |
| [**autofigure**](https://github.com/let778750-cpu/autofigure) | MIT | Rebuilds paper illustration PNGs into natively editable PPTX (editable text/equations), with hash and quality audits | Plugs in after `figure-craft` / `report-writing` for editable reconstruction and quality audit (complex layouts still need human review) |

**A combined end-to-end chain**: `transfer-plus` helps read originals → ingest into central library (`research-topic` + D8) → ideas into memory layer (`memory` template or `dialogue-trace`) → `research-execution` freeze & execution → optional multi-model peer review → `paper-writing` drafting → `figure-craft` figures → `report-writing` reports/slides (paired with `autofigure` when editable redraws are needed) → `turn-report` formal delivery.

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>HONEST COMPARISON · COMPOSE RATHER THAN REPLACE</sub></div>

## Comparison with Similar Solutions

There are already many excellent projects in this space. **If your primary need is biomedical database calls or standardized paper-pipeline templates, the projects below may be a better first choice** — `research-max` shines under a different set of trade-offs (based on structural descriptions in each public README reviewed in 2026-12; star counts change over time and are deliberately omitted):

| Project | Positioning & Structure | Evidence / Full-Text & Verification Boundaries | Offline Mechanical Tools | Multi-Model Independence & Anonymous Peer Review | Pairing with Base Workspace |
|---|---|---|---|---|---|
| **research-max** (this project) | 7 self-contained thin skills (13–29 line entry points) + offline checks + base template, domain-neutral | **D8 required full-text hard pause**, protocol freeze, evidence anchors; `SOURCES.md` states boundaries and vetoed features | **Strong**: task hashes, layout/PDF font size & grayscale, prose rhythm & conservation, report anchors & boilerplate (purely local) | **Built-in custody program**: independent sealed cases → anonymized original-text review → per-segment receipt code checks; zero-cost simulated rehearsal; `accepted:false` | **Built-in** blank skeleton, cross-platform mount script, three-layer memory isolation, and neutral evidence packets; MIT overall |
| [K-Dense `scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills) | Large domain skill library (officially stated 177 skills + 100+ scientific databases), strong in biomed/chem/pharma toolchains | Focuses more on domain tools and API workflow conventions | Mostly per-domain bundled scripts | Not its core positioning | **Can be layered with this project**: use K-Dense for specialized bioinformatics/databases, and this library for paper verification and evidence auditing |
| [Imbad0202 `academic-research-skills` (ARS)](https://github.com/Imbad0202/academic-research-skills) | 5 full-pipeline paper skills, multiple modes and reviewer roles, emphasizes copilot-not-autopilot, deep Claude Code integration | Stage-by-stage human confirmation gates and citation fidelity/consistency checks | Has contract audits and some deterministic scripts | Mainly built-in reviewer roles and revision pipelines, rather than external heterogeneous CLI anonymous peer-review custody | Oriented toward a paper-output pipeline; CC BY-NC 4.0 license (non-commercial restriction) |
| [mikubaka88 `CCFA-Skills`](https://github.com/mikubaka88/CCFA-Skills) | Chinese skill family focused on CCF-A paper storylines and polishing, loading only currently needed capabilities | Emphasizes consistency among literature facts, experimental numbers, and body text | Figure/consistency helper scripts; flowcharts use image-generation models | Multi-agent assisted topic selection and writing polish | Focused on CCF-A submissions; this library has a different division of labor on independent CLI peer review, fully local offline checks, and base interfaces (some ideas credited in `SOURCES.md`) |
| [Yuan1z0825 `nature-skills`](https://github.com/Yuan1z0825/nature-skills) | Chinese Skill bundle for Nature-style polishing and plotting, lightweight distribution and installation | Focused on language polishing and plotting templates | Primarily writing/plotting prompts and templates | Not a core focus | Focused on point-task polishing/plotting efficiency; this library covers novelty verification → experiment gates → long-term base state |
| [GitHub `spec-kit`](https://github.com/github/spec-kit) | General software spec-driven development (SDD): constitution → spec → plan → tasks | Aimed at software requirement–implementation consistency rather than scientific evidence and original papers | Templates and CLI scaffolding | Not a core focus | Kindred philosophy (thin rules + contract first); use it for software engineering subprojects and this library for the research method layer |
| Generic single long "help me do research" Prompt | Zero installation, one prompt for everything | Relies on model discretion; drifts across sessions | No persistent offline mechanical checks | Self-questioning and self-answering in one context | No persistent file contracts |

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>CAPABILITY BOUNDARIES · READ BEFORE TRUSTING</sub></div>

## Capability Boundaries

Putting boundaries up front is more honest than burying them in an FAQ. `research-max` **cannot guarantee** any of the following:

> [!IMPORTANT]
> **One-sentence boundary**: Offline scripts only verify whether checked formats, metrics, or local workflow contracts meet their specs; **whether the science is right and whether a conclusion should be accepted is always for you and your peers to judge.**

1. **Cannot replace scientific judgment or peer review**: `layout_audit`, `figure_lint`, `writing_lint`, `prose_audit`, and `reply_lint` are all **mechanical checks**. The peer-review custody program returning `accepted: false` is deliberate design — whether an experimental design is sound, causal inference valid, or novelty sufficient must still be decided by people.
2. **Cannot bypass paywalls or guarantee error-free PDF conversion**: It will not circumvent subscriptions or CAPTCHAs or buy papers for you; missing D8-required full texts **stop and wait for you to supply them**, never pretending to have read them. After PDF-to-Markdown conversion, key formulas, super/subscripts, and tables must still be cross-checked against the original pages.
3. **Cannot determine "whether text was written by AI"**: The thresholds in `ai_tone_detect.py` come from specific corpus studies — adapted for academic prose, but based on still-limited samples. They are "pre-edit risk candidate hints"; without significance testing on a single manuscript you must not claim statistical significance, let alone use them to judge someone else's authorship (these 2 scripts are under upstream **CC BY-NC 4.0** non-commercial terms; for commercial use, switch to the MIT-licensed `prose_audit.py` / `writing_lint.py` or an independent implementation).
4. **Cannot guarantee OS-level sandbox isolation or "absolute independent thinking by invited models"**: The program verifies versions, receipt codes, hashes, and final items — it cannot inspect models' internal thought processes. Cross-model agreement can also be shared bias, and multiple windows of the same model do not equal multi-model corroboration.
5. **Includes no accounts, compute, or subscriptions, and promises no paper acceptance**: It will not create or buy OpenAI/Google/Anthropic/Kimi accounts or GPUs for you. Installing skills consumes no model quota, but **any actual model invocation by a client consumes your own subscription quota or API fees**.

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>VERIFICATION & REPRODUCIBILITY</sub></div>

## Offline Verification and Testing

All offline tests **never access external accounts, never call models, and never reach real GitHub** (the `integrations/github` tests use local bare repositories, URL rewriting, and simulated APIs). The GitHub Actions workflow is at [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (minimal permission `permissions: contents: read`):

- **Ubuntu spec checks**: `check_docs.py` (links / anchors / private paths / plugin manifests / gallery hashes) + official `skills-ref==0.1.1` validation of all seven skills + `git diff --check`.
- **Windows offline tests**: After installing `matplotlib numpy pymupdf pillow jieba`, run 10 test directories sequentially across 10 separate processes (`timeout-minutes: 30`).
- Passing release run records (click anytime to view raw logs): [`main` run 52261339877 (success)](https://github.com/let778750-cpu/research-max/actions/runs/52261339877) · [`v0.3.0` tag run 52262266759 (success)](https://github.com/let778750-cpu/research-max/actions/runs/52262266759).

### Check Docs and Specs Locally with One Command

```bash
python -B scripts/check_docs.py
```

### Local and CI Test Scale

| Test Suite (working directory) | Full Local Run | CI Run (Windows) | Coverage |
|---|---|---|---|
| `research-execution` | 84 ✅ | 84 ✅ | Markdown tasks, plan revisions, snapshot hashes, module grouping |
| `figure-craft` | 14 ✅ | 14 ✅ | Figure PDF/SVG font size, line width, DPI, color palettes, and layout |
| `paper-writing` | 22 ✅ | 22 (21 passed + **1 skipped**) | `prose_audit`, `writing_lint`; 1 deep-syntax case requires a spaCy model + `textdescriptives` (skips via built-in case logic when model not installed) |
| `turn-report` | 15 ✅ | 15 ✅ | Conclusion-first structure, anchor density, positive/negative cases for disclaimers and template tone |
| `base-template` | 9 ✅ | 9 ✅ | `link_skills.py` mounting, preflight overwrite protection, read-only checks, copy and unlink safeguards |
| `integrations/core` | 66 ✅ | 66 ✅ | Independent research, peer-review sealing, segmented delivery, archives, and final-item location |
| `integrations/codex` | 9 ✅ | 9 ✅ | Codex JSONL replay offline tests |
| `integrations/antigravity` | 18 ✅ | 18 ✅ | Antigravity offline fixture tests |
| `integrations/claude-code` | 41 ✅ | 41 ✅ | Claude Code bridge offline tests (including dispatch-record recognition regression under 8.3/junction alias paths) |
| `integrations/github` | 25 ✅ | 25 ✅ | Local bare repositories and simulated APIs |
| **Total (10 separate processes)** | **303/303 passed, 0 skipped** | **303 discovered (302 passed + 1 skipped)** | **Mechanical pass ≠ scientific validity acceptance** |

<details>
<summary><kbd>Expand to view: local per-process run commands for all 10 suites (PowerShell / bash)</kbd></summary>

On Windows, set `$env:PYTHONUTF8="1"; $env:PYTHONDONTWRITEBYTECODE="1"` first (on macOS/Linux: `export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1`). To avoid cross-talk between same-named `bridge.py` modules, run each suite in its **own working directory** in a separate Python process (the snippet below runs in both Windows PowerShell and bash; `Push-Location`/`Pop-Location` work in PowerShell and PowerShell Core, while in bash use `cd`/`cd -`):

```powershell
python -B -m unittest discover -s research-execution/scripts -p 'test_*.py'
python -B -m unittest discover -s figure-craft/scripts -p 'test_*.py'
python -B -m unittest discover -s paper-writing/scripts -p 'test_*.py'
python -B -m unittest discover -s turn-report/scripts -p 'test_*.py'
python -B -m unittest discover -s base-template -p 'test_*.py'

# integrations/core is discovered from the integrations/ directory via the core directory (uses core absolute imports)
Push-Location integrations
python -B -m unittest discover -s core -p 'test_*.py'
Pop-Location

foreach ($d in @('codex', 'antigravity', 'claude-code', 'github')) {
  Push-Location (Join-Path 'integrations' $d)
  python -B -m unittest discover -s . -p 'test_*.py'
  Pop-Location
}
```

</details>

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>REPOSITORY LAYOUT & RULE HIERARCHY</sub></div>

## Repository Structure and Documentation Guide

### General Principles: Three Rule Layers (Preserving Original Repository Conventions)

1. **Scientific norms**: Claims must have commensurate evidence; preserve negative results and original denominators, state units, independent samples, and key assumptions; use fair controls and isolate test data; mechanical checks prove only what they check.
2. **Collaboration preferences**: Judge independently based on evidence and explain in language peers can understand; for personal writing preferences, see the preference-file examples in `paper-writing`.
3. **Project configuration**: Research targets, resources, target venues, and formatting are project-specific — fill unknowns with `null` and do not inherit example values (configuration template at `research-execution`'s `templates/项目骨架/submission_profile.json`).

### Documentation and Directory Guide

| Document / Directory | Contents |
|---|---|
| [AGENTS.md](AGENTS.md) | Repository maintenance ironclad rules for **research-max itself** (read before modifying skills; does not apply to your own project) |
| [SOURCES.md](SOURCES.md) | Authoritative ledger of rule provenance, applicability boundaries, and counterexamples (no test run logs) |
| [CHANGELOG.md](CHANGELOG.md) | Migration notes, implementation verification, test counts, and historical fix records |
| [project-agents/README.md](project-agents/README.md) | Thin `AGENTS.md` (R25) for individual research projects and onboarding guide |
| [base-template/README.md](base-template/README.md) | Blank skeleton and mount script for building a private "domain base workspace" |
| [examples/领域示例.md](examples/领域示例.md) | Optional examples for research peer review, figures, aerospace, and observation scheduling (body rules stay domain-neutral) |
| [CITATION.cff](CITATION.cff) | Software citation metadata (GitHub auto-generates BibTeX/APA on the right sidebar) |
| [scripts/check_docs.py](scripts/check_docs.py) · [scripts/build_gallery.py](scripts/build_gallery.py) · [scripts/build_visuals.py](scripts/build_visuals.py) | Documentation/privacy/hash self-check script, one-command gallery rebuild script, and one-command visual asset rebuild script |

<details>
<summary><kbd>Expand to view: repository ASCII directory tree</kbd></summary>

```text
research-max/
├── README.md / README.en.md       # Bilingual main READMEs (with dark/light adaptive hero banner)
├── AGENTS.md                      # Maintenance ironclad rules for this repository itself
├── LICENSE / NOTICE / LICENSES/   # MIT main license + exception notice and full text for 2 CC BY-NC 4.0 scripts
├── CITATION.cff                   # GitHub citation metadata
├── SOURCES.md / CHANGELOG.md      # Rule provenance & boundary ledger / process verification & test count history
├── research-topic/                # Skill 1: topic selection, novelty search, full-text close reading & D8 missing-text pause
├── research-execution/            # Skill 2: experiment gates G0–G9, data admission, statistics, cross-client handoff & research_infra.py
├── paper-writing/                 # Skill 3: paper/thesis writing, sentence/paragraph craft, de-AI-tone audit (incl. 2 CC BY-NC 4.0 scripts)
├── figure-craft/                  # Skill 4: journal plotting presets, recipes, layout & exported-PDF self-checks
├── report-writing/                # Skill 5: non-paper reports, review dossiers & defense slides (shares paper-writing checker scripts)
├── turn-report/                   # Skill 6: conclusion-first delivery & reply_lint.py
├── effort-guard/                  # Skill 7: effort stop-loss, budget tiers & exploration protection
├── project-agents/                # Thin AGENTS.md (R25) template and onboarding docs for a single research project
├── base-template/                 # Blank domain base workspace template + cross-platform link_skills.py (not an 8th skill)
├── docs/
│   ├── pairing-with-base.md / .en.md   # Full base pairing guide (Chinese & English)
│   ├── diagrams/                       # Mermaid source for architecture diagrams
│   └── assets/                         # Dark/light banners, architecture diagram, peer-review flowchart, Before/After card, terminal card, social preview image, gallery
├── integrations/                  # Optional cross-client components and offline_study.py (zero-cost offline peer-review rehearsal)
├── examples/领域示例.md            # Illustrative domain examples for domain-neutral rules
└── scripts/                       # check_docs.py, build_gallery.py, build_visuals.py
```

</details>

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>ROADMAP · CONTRIBUTING · SAFETY</sub></div>

## Roadmap and Contributing

### Roadmap (Completed vs Planned, No Premature Claims)

| Status | Item | Notes |
|---|---|---|
| ✅ Released `v0.3.0` | Public showcase & bilingual READMEs, Claude plugin marketplace manifest, base pairing template, CI & offline self-checks | All 7 `SKILL.md` frontmatters already carry Chinese–English triggers; body rules remain unchanged |
| 🧪 Under evaluation | Agent Plugins 1.0.0 standard root packaging | Current root `plugin.json` schema lacks a custom `skills` path field; to avoid non-compliance, a root `plugin.json` is temporarily omitted (`.claude-plugin/` works properly) |
| 🗓 Planned | Selective translation of English rule details | Frontmatter and tool usage instructions already trigger in both Chinese and English; prioritize translating commonly used tool and base instructions rather than machine-translating every detail at once and causing terminology drift |
| 🗓 Planned | Zenodo archive DOI | Once GitHub integration is enabled on Zenodo in the future, mint a DOI for formal releases and add it to `CITATION.cff` (currently **no DOI, none fabricated**) |
| 🗓 Planned | Real sandbox boundary verification checklist | Add reproducible isolation self-check steps for containers / WSL and other isolated environments rather than relying on directory conventions as a security boundary |

### Contribution Conventions (Read Before Submitting a PR or Issue)

We welcome rule failure cases, counterexamples, and installation issues via Issues. Before opening a PR, please read [`AGENTS.md`](AGENTS.md) (maintenance rules) and [`SOURCES.md`](SOURCES.md), and follow these five rules:
- **Domain-neutral body rules**: Put domain cases and specific parameters in `examples/领域示例.md` or project configuration — never write one project's model or sample size into general rules.
- **Single maintenance source**: Maintain each rule in exactly one place within its owning skill. Shared scripts ship with only one skill; cross-skill references are plain-text names only — cross-skill Markdown links are forbidden, and links inside a skill must never point outside that skill's directory.
- **Keep templates blank**: Write `<placeholder>` or `null` for undetermined parameters; never prefill example answers or fabricate acceptance status.
- **Provenance triad**: For new or modified rules, document source, applicability boundaries, and counterexamples in `SOURCES.md`; put test counts and process notes in `CHANGELOG.md`, never mixed into `SOURCES.md`.
- **Zero private-information leakage**: Public files must never contain local private absolute paths or private repository names (`python -B scripts/check_docs.py` blocks them automatically).

> [!WARNING]
> **Safety, quota, and privacy reminders**
> - Skills and offline scripts do not automatically upload your project; relevant clients send materials according to your account configuration only when you explicitly authorize cross-client `--live` runs or ask a client to search the web.
> - Before submitting **unpublished manuscripts, institutionally subscribed PDFs, confidential partner data, or other people's unpublished review comments** to external cloud models, verify copyright permissions, confidentiality obligations, and institutional policies yourself, and strip local private paths.
> - Never put API keys into Prompts, task files, or skill directories. This repository has GitHub Secret Scanning and Push Protection enabled, but they are no substitute for your own secret-management hygiene.

<div align="right"><a href="#readme-top"><sub>⬆ Back to top</sub></a></div>

---

<div align="center"><sub>LICENSE & CITATION</sub></div>

## License

This repository uses a **mainly MIT license + two explicit script exceptions** structure (full details in [`LICENSES/README.md`](LICENSES/README.md) and [`NOTICE`](NOTICE)):

| Scope | License | Explanation & Full Text Links |
|---|---|---|
| **Everything else**: seven skill rules and templates (except the 2 files on the right), offline tools (`prose_audit.py`, `writing_lint.py`, `figure_lint.py`, `figstyle.py`, `layout_audit.py`, `palette_audit.py`, `reply_lint.py`, `research_infra.py`, etc.), `integrations/`, `project-agents/`, `base-template/`, docs and visual scripts | **MIT License** | Copyright (c) 2026 Huang-Yi. Commercial and non-commercial use, modification, and redistribution permitted with copyright notice retained. Full text: [`LICENSE`](LICENSE). |
| **Only 2 files**: `paper-writing/scripts/ai_tone_detect.py` and `paper-writing/scripts/ai_tone_report.py` | **CC BY-NC 4.0** | Adapted from [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone) (author **shiujan**). Attribution and indication of changes required; reuse and distribution **for non-commercial purposes only**. Full license: [`LICENSES/CC-BY-NC-4.0.txt`](LICENSES/CC-BY-NC-4.0.txt); notice: [`NOTICE`](NOTICE). |

**Why can both coexist in one repository without contaminating each other?** CC BY-NC 4.0 **contains no SA (ShareAlike) condition**, so placing these 2 scripts alongside MIT files in the same repository or toolkit does not turn the remaining MIT code non-commercial. However, if you bundle those 2 scripts into your own distribution or commercial product, you must handle their non-commercial restriction separately.

## Citation and Acknowledgments

### Citation

If this repository helps your research, feel free to use GitHub's **Cite this repository** button on the right sidebar (reads [`CITATION.cff`](CITATION.cff)). Current release version: `0.3.0`; **no DOI yet, and no fabricated DOI entry**.

```bibtex
@software{research_max_2026,
  author = {Huang-Yi},
  title = {research-max: Evidence-first Agent Skills for Scientific Research},
  year = {2026},
  version = {0.3.0},
  url = {https://github.com/let778750-cpu/research-max}
}
```

### Inspiration Acknowledgments

For item-by-item rule provenance, pinned-version links, adopted and excluded items, see [`SOURCES.md`](SOURCES.md). We reference and thank the following public projects and literature consulted during design (inspiration is not code copying; rule bodies are written independently, and the two scripts with explicit adaptation relationships are separately marked in their file headers and in [`NOTICE`](NOTICE)):

- **Research & Skill workflows**: [academic-research-skills (ARS)](https://github.com/Imbad0202/academic-research-skills), [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills), [spec-kit](https://github.com/github/spec-kit), [superpowers](https://github.com/obra/superpowers), [vercel-labs/skills](https://github.com/vercel-labs/skills)
- **Surface-level de-AI-tone research**: [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone) (CC BY-NC 4.0)
- **Plotting style and academic writing methods**: SciencePlots (`garrettj403/SciencePlots`), Mensh & Kording (2017) information paper structure, Swales CARS model, Gopen & Swan (1990) reader expectation theory, and Kobak et al.'s research on LLM influence on academic vocabulary (specific links in `SOURCES.md`)

---

<div align="center">

**May every research deliverable be traceable to evidence, and every peer review be truly independent.**

<sub>If this toolkit of "evidence first, seal before review, and boundaries stated plainly" saved you from one pitfall, a ⭐ helps more people find it; and we welcome the counterexamples you hit along the way via Issues.</sub>

<p>
  <a href="README.md">简体中文</a> ·
  <a href="README.en.md">English</a> ·
  <a href="https://github.com/let778750-cpu/research-max/issues">Issues</a> ·
  <a href="https://github.com/let778750-cpu/research-max/releases">Releases</a> ·
  <a href="#readme-top">⬆ Back to top</a>
</p>

</div>
