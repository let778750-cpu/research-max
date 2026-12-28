<div align="center">
<a name="readme-top"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img src="docs/assets/banner.svg" alt="research-max：证据优先科研 Agent Skills 库" width="100%">
</picture>

# research-max

**Evidence-first Agent Skills for Scientific Research**
<br/>
为 AI 科研助手打造的**证据优先技能库**：薄入口按需加载、离线机械把关、先独立成案再匿名互审。

<p>
  <a href="README.md"><img alt="简体中文" src="https://img.shields.io/badge/简体中文-2563EB?style=for-the-badge"></a>
  <a href="README.en.md"><img alt="English" src="https://img.shields.io/badge/English-64748B?style=for-the-badge"></a>
</p>

<p>
  <a href="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/let778750-cpu/research-max/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/let778750-cpu/research-max/releases/latest"><img alt="Latest Release" src="https://img.shields.io/github/v/release/let778750-cpu/research-max?style=for-the-badge&logo=github&color=2563EB"></a>
  <a href="https://www.python.org/"><img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white"></a>
  <a href="https://agentskills.io/specification"><img alt="Agent Skills Spec" src="https://img.shields.io/badge/Agent_Skills-Spec_Validated-0EA5E9?style=for-the-badge"></a>
</p>

<p>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge"></a>
  <a href="#七项技能与即试提示词"><img alt="7 Skills" src="https://img.shields.io/badge/Skills-7_Self--Contained-4F46E5?style=for-the-badge"></a>
  <a href="#离线画廊与真实自检"><img alt="Offline Linters" src="https://img.shields.io/badge/Offline_Linters-0_Model_Calls-0891B2?style=for-the-badge"></a>
  <a href="https://github.com/let778750-cpu/research-max/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/let778750-cpu/research-max?style=for-the-badge&logo=github"></a>
</p>

<sub>许可说明：主体 MIT；<code>paper-writing</code> 中 2 个 <code>ai_tone</code> 脚本改编自 CC BY-NC 4.0 项目而单独保留 CC BY-NC 4.0（详见 <a href="NOTICE">NOTICE</a> 与 <a href="#许可证">许可证</a>）。</sub>

<p>
  <a href="#30-秒安装"><img alt="Quick Start" src="https://img.shields.io/badge/%E2%96%B8_Quick_Start-30_秒安装-2563EB?style=for-the-badge"></a>
  <a href="#七项技能与即试提示词"><img alt="Skills" src="https://img.shields.io/badge/7_Skills-七项技能-4F46E5?style=for-the-badge"></a>
  <a href="#离线画廊与真实自检"><img alt="Gallery" src="https://img.shields.io/badge/Gallery-图库与自检-0891B2?style=for-the-badge"></a>
  <a href="#多模型独立研究与匿名互审"><img alt="Peer Review" src="https://img.shields.io/badge/Peer_Review-多模型互审-7C3AED?style=for-the-badge"></a>
  <a href="#搭配研究基座使用"><img alt="Base Pairing" src="https://img.shields.io/badge/Base_Pairing-基座搭配-059669?style=for-the-badge"></a>
</p>
</div>

<details open>
<summary><kbd>📑 目录导航 / Table of Contents</kbd>（点击折叠或展开）</summary>

| 快速开始 | 方法与协作机制 |
|---|---|
| <a href="#30-秒安装">🚀 30 秒安装</a>（5 种实测安装渠道） | <a href="#多模型独立研究与匿名互审">🤝 多模型独立研究与匿名互审</a> |
| <a href="#痛点与四个差异化设计">💡 痛点与四个差异化设计</a> | <a href="#搭配研究基座使用">🧱 搭配研究基座使用</a> |
| <a href="#七项技能与即试提示词">🧰 七项技能与即试提示词</a>（含可复制 Prompt） | <a href="#与同类方案对比">⚖️ 与同类方案对比</a> |
| <a href="#离线画廊与真实自检">📊 离线画廊与真实自检</a>（含拦截反例） | <a href="#能力边界">🛡 能力边界</a>（请务必先读） |
| <a href="#离线验证与测试">✅ 离线验证与测试</a> | <a href="#仓库结构与文档导航">🗂 仓库结构与文档导航</a> |
| <a href="#路线图与贡献">🗺 路线图与贡献</a> | <a href="#许可证">📄 许可证</a> · <a href="#引用与致谢">📚 引用与致谢</a> |

</details>

**research-max** 是一套给 AI 编码与研究助手（Claude Code、Codex、Cursor、Gemini CLI、Kimi Code、Antigravity 等）的**领域中性**科研技能库：七项可独立使用的技能（选题与文献核验、实验与复现关卡、论文/学位写作、科研绘图、报告与答辩、结论交付、投入止损），配套**不联网、不调用模型**的离线检查脚本、可直接套用的“领域基座工作区”空白模板 `base-template/`，以及可选的多模型独立研究与匿名互审程序 `integrations/`。

> [!IMPORTANT]
> **它不是什么：** 不是全自动论文工厂，不替你决定科学结论，也不把“机械检查通过”包装成“研究已经成立”。在零成本离线多模型演练里，连封存归档完整性校验全绿时，保管程序返回的字段也是 **`"accepted": false`** —— **接不接受结论，永远由研究者说了算**。

---

<div align="center"><sub>QUICK START · FIVE TESTED CHANNELS</sub></div>

## 30 秒安装

技能规则本身是**纯 Markdown，零运行时依赖**。附带离线脚本在 Python 3.12+ 下运行，按需安装可选依赖：

```bash
# 仅在需要使用仓库自带 Python 检查/绘图脚本时安装（纯读规则、让 AI 手动执行不需要）：
pip install matplotlib numpy pymupdf pillow jieba
# 可选深度句法分析（prose_audit --deep）另需 spaCy 模型与 textdescriptives；未装时该模式会如实提示或自动跳过
```

### 两条主力命令（推荐）

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧩 Claude Code 插件市场</h3>
      <p>官方插件清单已声明 7 个技能目录，在 Claude Code 里粘贴两行即可：</p>
      <pre><code>/plugin marketplace add let778750-cpu/research-max
/plugin install research-max@research-max</code></pre>
      <p><sub>根 <code>.claude-plugin/plugin.json</code> 与 <code>marketplace.json</code> 已配置，无需移动目录；安装后按提示刷新会话技能列表。</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3>⚡ npx skills 全宿主安装</h3>
      <p>支持 Claude Code / Codex / Cursor / Gemini CLI / Kimi Code 等（要求 Node.js ≥ 22.20，使用第三方 <a href="https://github.com/vercel-labs/skills">vercel-labs/skills</a>）：</p>
      <pre><code>npx skills add let778750-cpu/research-max --list
npx skills add let778750-cpu/research-max -a claude-code --copy -y</code></pre>
      <p><sub>第一行只列出不安装；第二行装到当前项目（Windows 推荐 <code>--copy</code> 复制代替 symlink）。</sub></p>
    </td>
  </tr>
</table>

**`npx skills` 常用命令与宿主 `-a` 参数对照**（来自 `vercel-labs/skills` 官方文档，我们已实测 `--list` 与 `--copy`）：

| 目的 / 宿主 | 命令或 `-a` 参数值 | 默认项目目录 |
|---|---|---|
| 只装单个技能（如绘图） | `npx skills add let778750-cpu/research-max -s figure-craft -a claude-code --copy -y` | `.claude/skills/` |
| 装到用户全局（所有项目） | 在命令末尾加 `-g`（`--global`） | 用户级技能目录 |
| Claude Code / Codex / Cursor | `claude-code` / `codex` / `cursor` | `.claude/skills/` / `.agents/skills/` |
| Gemini CLI / GitHub Copilot | `gemini-cli` / `github-copilot` | `.agents/skills/` |
| Antigravity | `antigravity`（项目级） | `.agents/skills/` |
| Kimi Code CLI | `kimi-code-cli`（注意与 `gh skill` 的 `kimi-cli` 不同！） | `.agents/skills/` |

> [!NOTE]
> - 其他 70+ 宿主支持见 [vercel-labs/skills 文档](https://github.com/vercel-labs/skills)。
> - `npx skills` 是第三方工具，默认会发送匿名使用遥测；如不希望发送，可在运行前设置环境变量 `DISABLE_TELEMETRY=1`（我们在实测中也全程设置该变量）。

### 其他三种安装方式（同样实测可用）

<details>
<summary><kbd>展开方式 C：GitHub CLI gh skill install（本地或远程复制安装，均已实测）</kbd></summary>

**远程直接从 GitHub 安装**（已在公网对 `let778750-cpu/research-max` 实测 `exit 0`，自动识别根下 7 个技能）：

```bash
gh skill install let778750-cpu/research-max figure-craft --dir ./my-skills
# 或指定宿主（默认项目级目录，例如 Claude Code 的 .claude/skills/）：
gh skill install let778750-cpu/research-max research-topic --agent claude-code
```

**本地克隆后按单技能安装**（`gh` 2.92+ 实测 `exit 0`；复制而非链接，并注入来源追踪元数据）：

```bash
git clone https://github.com/let778750-cpu/research-max.git
gh skill install --from-local ./research-max figure-craft --agent claude-code
gh skill install --from-local ./research-max research-topic --agent codex
```

</details>

<details>
<summary><kbd>展开方式 D：零终端“一句话安装”（直接复制给 AI 助手）</kbd></summary>

把下面这段话原样发给支持安装技能的 AI 助手：

```text
请从 https://github.com/let778750-cpu/research-max 获取仓库（克隆或下载 ZIP 到本机临时目录），先运行 python scripts/check_docs.py 检查文档与完整性；然后把 research-topic、research-execution、paper-writing、figure-craft、report-writing、turn-report、effort-guard 这 7 个技能目录安装到我当前使用的客户端技能目录（或项目级目录）。要求：先告诉我你的目标安装路径和是否有同名技能，绝不覆盖我原有的同名技能；Windows 上优先用复制（或单技能目录 junction 挂载）而非文件符号链接；安装后确认每个 <技能名>/SKILL.md 都可读，并告诉我怎样触发它们。
```

</details>

<details>
<summary><kbd>展开方式 E：Release 技能包 ZIP / 手动拷贝（适合内网与离线机器）</kbd></summary>

1. 在 [Releases](https://github.com/let778750-cpu/research-max/releases/latest) 下载 `research-max-v0.3.0-skills.zip`（含顶层 7 个技能目录 + `LICENSE` + `NOTICE` + `LICENSES/`，不含测试缓存；SHA-256 已写在 Release 说明中供核验）。
2. 解压后按需把技能目录拷入 `.claude/skills/` 或 `.agents/skills/`。七项技能**自包含**，只拷 `figure-craft` 一个目录也能独立工作。
3. **跨技能共享脚本说明**：按仓库约定，`report-writing` 自身不带 Python 脚本，它的写作机械自检按名调用 `paper-writing` 的 `writing_lint.py` 和 `ai_tone_detect.py`。只装 `report-writing` 而不装 `paper-writing` 时规则正文仍可用；模型调用对应离线脚本时若未安装，应如实告知而不是假装跑过。

</details>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>WHY RESEARCH-MAX · NOT A PAPER FACTORY</sub></div>

## 痛点与四个差异化设计

很多科研 AI 工具试图替你“把整篇论文写出来”。`research-max` 刻意走另一条路：**把最容易出幻觉、最容易跑偏、最不该交给模型自觉的环节，变成明确规则与本地机械关卡。**

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>📄 1. D8 全文缺件硬暂停</h3>
      <p>读不到全文就不假装读过。依赖全文的精读必须先把全文落盘并转为可用 Markdown；必需全文缺失时合并成<b>一份</b>缺件简报、给出统一补交路径并<b>暂停本线</b>，绝不用摘要顶替机制细节。</p>
      <sub>对应技能：research-topic · 合并 D8 通知不刷屏，补件核验后续跑</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🧪 2. 协议冻结与 G0–G9 关卡</h3>
      <p>先冻结评价指标、对照与验收条件，再跑实验。区分探索集与隔离测试集，保留负结果与原分母；离线工具记录任务、计划修订与文件哈希快照，改计划不留暗账。</p>
      <sub>对应技能：research-execution · research_infra.py 离线可用</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔍 3. 离线检查是真的 0 API</h3>
      <p>写作节奏与信息守恒、PDF 真实字号与线宽、证据锚点密度、汇报套话检测——全部只读本地文件、不调模型、不改原件。连“已否决特征”（如误把句长参差当 AI 味）都公开写在台账里。</p>
      <sub>SOURCES.md 记录来源、适用边界与反例，不冒充普适定律</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🔒 4. 先封存互审，程序不自授验收</h3>
      <p>多模型讨论先各自独立成案并封存哈希，再交换完整匿名原文互审；逐段收件码与末项核对，故意保留失败尝试。归档全绿也返回 <code>accepted: false</code>——裁定权在人。</p>
      <sub>可选 integrations · 默认模拟不花额度 · 显式 --live 才调用</sub>
    </td>
  </tr>
</table>

<details>
<summary><kbd>展开查看：5 个典型科研失效场景对照表</kbd></summary>

| 科研中的真实痛点 | 常见 AI 工作流的失效方式 | research-max 的做法 |
|---|---|---|
| 文献只读到摘要就开始下结论 | 把二手摘要或常识补全写成“原文证明”，引用幻觉或夸大 | `research-topic` **D8 全文硬前提**：缺件合并一次简报并**暂停本线**，不拿摘要顶替 |
| 实验边做边改口径，失败结果悄悄消失 | 反复试到显著为止，只汇报最好的一次运行 | `research-execution` **先冻结协议与验收条件**、测试集/调参数据隔离、保留负结果与原分母；离线工具记录哈希快照 |
| 正文越改越像 AI，越改越防御 | 堆砌“值得注意的是/综上所述/仅供参考”，或删掉必要限定词 | `paper-writing` 正向工法与审计分离；`reply_lint`/`ai_tone_detect` 分级提示候选，**不改事实、不反推作者是不是 AI**，已否决特征绝不误改 |
| 图在屏幕上好看，投出去字号/灰度出问题 | 位图拉伸、期刊栏宽不对、颜色唯一编码灰度不可读 | `figure-craft` 期刊预设 + **两层检查**：出图前版面几何自检 + 导出后 PDF/SVG 排印检查，自动附灰度预览与哈希清单 |
| 让几个模型互审，结果互相捧场或互相“抄作业” | 所有模型一开始就看同一份主持者摘要/笔记，或边答边看别人答案 | 可选 `integrations`：**先独立成案封存，再交换完整匿名原文互审**；逐段收件码、末项与哈希核对，保留失败记录 |

补充阅读：[规则三层说明与原始仓库约定](#仓库结构与文档导航) · [`SOURCES.md`](SOURCES.md)（各规则的来源、边界与反例权威台账）

</details>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>SEVEN SELF-CONTAINED SKILLS · THIN ENTRYPOINTS (13–29 LINES)</sub></div>

## 七项技能与即试提示词

每项技能的 `SKILL.md` 入口只有 **13–29 行**（官方建议上限 500 行）：先看当前问题决定调哪一项，再按技能内规则地图只读需要的 `references/`。**不需要为了画一张图而跑完一整套 35 阶段流水线。**

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🔭 <a href="research-topic/SKILL.md">research-topic</a></h3>
      <p>选题重构、查新与最近邻反证、全文精读与证据综合；D8 缺文暂停。</p>
      <blockquote>“我想做 X，先查近三年的近邻工作，重点找有没有反证。没读到全文的不要下结论。”</blockquote>
      <sub>核心资产：深度调研与文献综合、单篇精读核验规范</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🧪 <a href="research-execution/SKILL.md">research-execution</a></h3>
      <p>实验设计与 G0–G9 关卡、数据准入、统计评价、跨 Harness 交接与骨架工具。</p>
      <blockquote>“把实验方案整理成可执行的 TASKS 和验收条件，先冻结评价指标再跑。”</blockquote>
      <sub>离线工具：research_infra.py（init / check / hash 等）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>✍️ <a href="paper-writing/SKILL.md">paper-writing</a></h3>
      <p>论文/学位论文/开题起草与修订、公式引文核对、成稿去 AI 味审计、投稿修回。</p>
      <blockquote>“润色我的 Method 段落，保留所有数值和限定词，改完列出差异和疑点。”</blockquote>
      <sub>离线工具：writing_lint.py · prose_audit.py（含 CC BY-NC 4.0 的 ai_tone 两脚本）</sub>
    </td>
    <td width="50%" valign="top">
      <h3>📈 <a href="figure-craft/SKILL.md">figure-craft</a></h3>
      <p>期刊/学位论文数据图、误差与分布表达、示意图与架构图、导出预检。</p>
      <blockquote>“画成双栏宽度的收敛图，标中位数和 95% 区间，导出 PDF 并查字号和灰度。”</blockquote>
      <sub>离线工具：figstyle.py · layout_audit.py · figure_lint.py + 期刊预设与配方</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎤 <a href="report-writing/SKILL.md">report-writing</a></h3>
      <p>非论文工作进展报告、评审材料、正式记录、答辩 PPT 大纲与逐页讲稿。</p>
      <blockquote>“整理成组会汇报大纲和 15 分钟讲稿，标出哪些结论还没实验证据。”</blockquote>
      <sub>共享自检：按名调用 paper-writing 的离线文本检查脚本</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🎯 <a href="turn-report/SKILL.md">turn-report</a></h3>
      <p>结论先行的正式交付、重要变更与失败复盘，证据锚点绑定，清除免责套话。</p>
      <blockquote>“给我结论先行的正式汇报：证据锚点写清，边界集中放，删掉客套话。”</blockquote>
      <sub>离线工具：reply_lint.py（结论行、锚点密度、免责分布、模板腔等）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🛟 <a href="effort-guard/SKILL.md">effort-guard</a></h3>
      <p>资源取舍与预算分级、保护早期探索空间、诊断重复失败与防御性细查。</p>
      <blockquote>“改了 8 轮还不稳定：该继续查、换方法还是止损？哪些验证在空转？”</blockquote>
      <sub>判据：过度补偿诊断、止损触发条件、探索预算保护</sub>
    </td>
    <td width="50%" valign="top">
      <h3>🌐 <a href="integrations/README.md">可选扩展：跨端组件</a></h3>
      <p>在七项核心技能之外，按需独立授权启用的跨客户端协作与记录程序。</p>
      <blockquote>“这轮用 Codex 和 Kimi 独立讨论，先各自写，封存后再互审两轮。”</blockquote>
      <sub><a href="integrations/独立研究.md">独立研究与匿名互审</a> · <a href="integrations/claude-code/README.md">Claude Code 桥接</a> · <a href="integrations/github/README.md">GitHub 记录组件</a></sub>
    </td>
  </tr>
</table>

<details open>
<summary><kbd>📋 点击展开 / 收起：七项技能的即试 Prompt 手册（中英双语 + 核心参考文件）</kbd></summary>

<details>
<summary><b>research-topic — 选题查新、全文精读与 D8 缺文核验</b></summary>

**核心参考细则**：[深度调研与文献综合规范](research-topic/references/深度调研与文献综合规范.md) · [论文精读与证据核验规范](research-topic/references/论文精读与证据核验规范.md)

```text
[中文] 请用 research-topic 技能处理这个候选方向：<一两句话描述方向与场景>。先做问题拆解与近邻反查，列出最接近的 3–5 类工作和各自局限。凡是要依赖全文才能判断的细节，先获取并精读全文 Markdown；必需全文拿不到的按 D8 合并成一份缺件清单（题名、DOI/链接、统一存放路径）并暂停该线，不要拿摘要充数。最后给出“值得做 / 已被做掉 / 需要改问题”的判断与证据位置。
[English] Use the research-topic skill on this candidate idea: <1–2 sentences>. Decompose the question and search for nearest neighbors and counter-evidence, listing 3–5 closest lines of work and their limitations. For any detail requiring full text, obtain and read full text converted to Markdown first. If required full texts are unavailable, follow D8: merge missing items into one briefing (title, DOI/link, single drop path) and pause that line instead of relying on abstracts. Conclude with pursue / already done / reframe, each tied to concrete evidence locations.
```

</details>

<details>
<summary><b>research-execution — 实验设计、冻结关卡与复现</b></summary>

**核心参考细则**：[方案落地与任务关卡](research-execution/references/方案落地与任务关卡.md) · [流程与关卡](research-execution/references/流程与关卡.md) · [统计评价与结果诊断](research-execution/references/统计评价与结果诊断.md) · [跨Harness任务执行](research-execution/references/跨Harness任务执行.md)

```text
[中文] 请用 research-execution 技能把下面的实验想法落到可执行协议：<描述实验想法、数据与算力约束>。先区分哪些已经在探索阶段看过、哪些必须作为隔离测试集；写明评价指标、基线/对照、随机种子与重复次数、失败判据，并映射到适用的 G0–G9 关卡。帮我初始化或更新项目的 TASKS.md（不要手编验收通过状态），指出哪些信息缺失需要我确认，不编造资源数字。
[English] Use research-execution to turn this experimental idea into an executable protocol: <idea, data, compute constraints>. Separate exploratory observations from held-out test data. Specify metrics, baselines/controls, seeds and repetitions, failure criteria, and applicable G0–G9 gates. Create or update TASKS.md (never fabricate acceptance status), list missing decisions I must confirm, and never invent resource numbers.
```

</details>

<details>
<summary><b>paper-writing — 论文起草、修订与去 AI 味审计</b></summary>

**核心参考细则**：[成稿去AI味检测与语义判据](paper-writing/references/成稿去AI味检测与语义判据.md) · [投稿与修回](paper-writing/references/投稿与修回.md) · [正向起草与句段工法](paper-writing/references/正向起草与句段工法.md)

```text
[中文] 请用 paper-writing 技能处理下面的稿件/段落：<粘贴或给出文件路径>，目标期刊/学位论文模板是 <模板或 null 待填>。先核对主张、数字、公式符号与引文是否互相一致，再按句段工法做最小必要修改。如果是成稿冻结后的去 AI 味任务：先跑检测并交“改前报告”等我确认，只改确认的 A/B 级项，不动结构、不删必要限定、不碰已否决特征；不要宣称能证明文本出自 AI。
[English] Use paper-writing on this manuscript/paragraph: <paste or path>, target venue/template: <template or null>. Check claim–number–formula–citation consistency first, then apply minimal edits following sentence/paragraph craft rules. For post-freeze de-AI-tone cleanup: run detection and present a before-report for my confirmation first; change only confirmed items, keep structure and necessary qualifiers intact, leave vetoed non-signals alone, and never claim to prove AI authorship.
```

</details>

<details>
<summary><b>figure-craft — 出版级科研图与导出预检</b></summary>

**核心参考细则**：[期刊与学位论文版式预设](figure-craft/references/期刊与学位论文版式预设.md) · [误差、不确定性与分布表达](figure-craft/references/误差、不确定性与分布表达.md)

```text
[中文] 请用 figure-craft 技能把这组数据/结果画成论文图：<数据文件或数值>。目标期刊预设 <nature / ieee / aiaa / elsevier / cn-journal / thesis>，栏宽 <single / double>，语言 <zh / en>。先写清这张图要回答的一个科学问题和图件契约（误差棒/区间代表什么、样本量 n、是否合成示例数据），再选图型出矢量 PDF/SVG，并用导出后的 PDF 跑 figure_lint、检查灰度可读性。数据图优先用模板或配方结构改造，并在 manifest 的 sources 里登记真实数据来源。
[English] Use figure-craft to plot this data for a paper: <data file or values>. Target profile <nature / ieee / aiaa / elsevier / cn-journal / thesis>, width <single / double>, language <zh / en>. State the single scientific question and figure contract first (what error bars/bands mean, sample size n, whether data is synthetic), then produce vector PDF/SVG, run figure_lint on the exported PDF, and check grayscale readability. Record real data provenance in the manifest sources.
```

</details>

<details>
<summary><b>report-writing — 非论文报告、评审与答辩演示</b></summary>

**核心参考细则**：[非论文报告写作规范](report-writing/references/非论文报告写作规范.md)

```text
[中文] 请用 report-writing 技能把以下材料整理成 <工作进展报告 / 项目评审材料 / 毕业答辩 PPT 大纲与逐页讲稿 / 学术报告讲稿>：<材料位置或要点>。听众是 <听众背景>，时长/篇幅 <约束或 null>。严格区分“已验证结论”“当前倾向解释”和“待验证假设”，每页/每节给出明确的论点句与支撑图表位置；涉及文本自检时用 paper-writing 的离线脚本并注明结果范围。
[English] Use report-writing to turn these materials into a <progress report / review dossier / thesis defense slide outline + speaker notes / talk script>: <materials>. Audience: <audience>, length/time budget: <budget or null>. Keep verified conclusions, working interpretations, and open hypotheses distinct; give each slide/section a claim-led message with supporting figures, and note the scope of any offline text checks used.
```

</details>

<details>
<summary><b>turn-report — 证据锚定的结论先行交付</b></summary>

**核心参考细则**：[结论优先汇报结构](turn-report/references/结论优先汇报结构.md) · [过度防御表述诊断与改写](turn-report/references/过度防御表述诊断与改写.md)

```text
[中文] 请用 turn-report 技能为刚才这一轮工作写正式交付汇报（或者先只给框架示例）。要求：第一句就是核心结论；关键数字、代码位置或文件给出可核查锚点；所有局限、未做的验证和不确定性集中放进“边界与未做”段落，正文里不要反复出现“仅供参考/可能存在/一定程度上”；如实写明哪些是实际运行得到的、哪些尚未重跑。写完后可用 turn-report 的 reply_lint.py 自检并附上真实退出码。
[English] Use turn-report to write a formal delivery report for the work just completed. Lead with the core conclusion in the very first sentence; attach verifiable anchors (numbers, file/code locations) to key claims; consolidate all limitations, untested assumptions, and uncertainties into a dedicated "Boundaries / Not done" section without sprinkling hedging boilerplate throughout; state explicitly what was actually run vs not rerun. You may self-check with turn-report's reply_lint.py and report its real exit code.
```

</details>

<details>
<summary><b>effort-guard — 投入权衡、止损与探索保护</b></summary>

**核心参考细则**：[探索预算与发散保护](effort-guard/references/探索预算与发散保护.md) · [过度补偿诊断与止损判据](effort-guard/references/过度补偿诊断与止损判据.md)

```text
[中文] 请用 effort-guard 技能帮我评估当前的投入处境：<描述已投入时间/算力、已尝试的修复、卡住的现象、Deadline 或预算约束>。区分三种情况：① 这是早期探索必须交的学费，不该过早掐死；② 这是同类失败反复发生、需要先改变方法或诊断假设；③ 这是低增益的防御性细查，继续投入也不会改变结论。给出继续 / 转向 / 暂停的触发条件与预算上限（缺约束的地方标 unknown，不替我编预算数字）。
[English] Use effort-guard to assess my current resource trade-off: <time/compute already spent, fixes tried, failure pattern, deadline or budget constraints>. Separate three cases: (1) necessary early exploration that should not be killed prematurely; (2) repeated failure modes requiring a method or hypothesis change; (3) low-yield defensive over-checking that cannot change the conclusion. Propose explicit continue / pivot / pause triggers and budget caps, marking unknown constraints as unknown instead of inventing numbers.
```

</details>


</details>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>OFFLINE GALLERY · REAL SELF-CHECKS & REAL FAILURES</sub></div>

## 离线画廊与真实自检

下面的图**不是效果图，也不是拿别人的论文图示意**：全部来自 `figure-craft/templates/recipes/` 自带配方的**固定随机种子合成数据（非真实实验结果）**，离线生成矢量 PDF/SVG、300 DPI 预览、灰度图和逐文件 SHA-256 溯源清单（`.manifest.json`）。

> [!TIP]
> **一键离线复现全部图库**：装好 `matplotlib numpy pymupdf pillow` 后运行 `python scripts/build_gallery.py`（[脚本源码](scripts/build_gallery.py)），自动重建画廊、预设对比与自检拦截反例，并逐字节核验哈希与无私有路径。

### 1. 主画廊（Nature 单栏预设，6/6 同时通过 `layout_audit` 与导出后 `figure_lint`）

| 收敛中位数 + 95% bootstrap 带 | 多水平响应分位区间 | 组间样本点与均值区间 |
|---|---|---|
| <p align="center"><a href="docs/assets/gallery/convergence.pdf"><img src="docs/assets/gallery/convergence.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/convergence.pdf">PDF</a> · <a href="docs/assets/gallery/convergence.svg">SVG</a> · <a href="docs/assets/gallery/convergence.gray.png">灰度</a></sub></p> | <p align="center"><a href="docs/assets/gallery/response_band.pdf"><img src="docs/assets/gallery/response_band.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/response_band.pdf">PDF</a> · <a href="docs/assets/gallery/response_band.svg">SVG</a> · <a href="docs/assets/gallery/response_band.gray.png">灰度</a></sub></p> | <p align="center"><a href="docs/assets/gallery/group_comparison.pdf"><img src="docs/assets/gallery/group_comparison.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/group_comparison.pdf">PDF</a> · <a href="docs/assets/gallery/group_comparison.svg">SVG</a> · <a href="docs/assets/gallery/group_comparison.gray.png">灰度</a></sub></p> |
| **Friedman 临界差异图（CD）** | **资源窗口与调度冲突** | **配对前后与个体差值（双联）** |
| <p align="center"><a href="docs/assets/gallery/cd_diagram.pdf"><img src="docs/assets/gallery/cd_diagram.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/cd_diagram.pdf">PDF</a> · <a href="docs/assets/gallery/cd_diagram.svg">SVG</a> · <a href="docs/assets/gallery/cd_diagram.gray.png">灰度</a></sub></p> | <p align="center"><a href="docs/assets/gallery/gantt.pdf"><img src="docs/assets/gallery/gantt.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/gantt.pdf">PDF</a> · <a href="docs/assets/gallery/gantt.svg">SVG</a> · <a href="docs/assets/gallery/gantt.gray.png">灰度</a></sub></p> | <p align="center"><a href="docs/assets/gallery/paired.pdf"><img src="docs/assets/gallery/paired.preview.png" width="100%"></a><br><sub><a href="docs/assets/gallery/paired.pdf">PDF</a> · <a href="docs/assets/gallery/paired.svg">SVG</a> · <a href="docs/assets/gallery/paired.gray.png">灰度</a></sub></p> |

> 汇总核验：[导出后 `figure_lint` 报告（`exit_code: 0`）](docs/assets/gallery/reports/figure_lint-main.txt) · [画廊完整索引与各图 manifest 链接](docs/assets/gallery/README.md)

### 2. 灰度打印与期刊预设自适应

采用 Okabe-Ito 色盲友好色板 + **线型（实线/虚线/点线）与标记（圆/方/三角）冗余编码**，黑白激光打印下三条曲线仍可区分（灰度亮度差提示仍如实打印供人工判断）。同一 `convergence.py` 只切换 `--profile` 和 `--lang`，自动适配栏宽、字体、字号下限与语言：

| Nature 灰度打印模拟（自动 `.gray.png`） | IEEE（英文 · Times New Roman 8pt） | 中文期刊（宋体 + 西文 Times New Roman） |
|---|---|---|
| <p align="center"><img src="docs/assets/gallery/convergence.gray.png" width="100%"></p> | <p align="center"><a href="docs/assets/gallery/presets/ieee/convergence.pdf"><img src="docs/assets/gallery/presets/ieee/convergence.preview.png" width="100%"></a></p> | <p align="center"><a href="docs/assets/gallery/presets/cn-journal/convergence.pdf"><img src="docs/assets/gallery/presets/cn-journal/convergence.preview.png" width="100%"></a></p> |

### 3. 文本自检 Before/After：真实 `reply_lint` 打分（脚本实时计算）

下图由 `scripts/build_visuals.py` 在生成时**真实运行** `turn-report/scripts/reply_lint.py`，输入取自 `turn-report` 自测文件 `test_reply_lint.py` 的两个固定字符串（套话样本 `HEDGED_SAMPLE` 与证据锚定样本 `GOOD_SAMPLE`），把真实 JSON 指标直接画成信息图——没有手工编造一个数字：

<p align="center">
  <img src="docs/assets/before-after-reply.svg" alt="reply_lint 真实 Before/After 对比：套话样本 0 锚点 5 处免责 exit 2，锚定样本 23 处锚点 exit 0" width="100%">
</p>

来源脚本：[scripts/build_visuals.py](scripts/build_visuals.py) · 样本定义：[turn-report/scripts/test_reply_lint.py](turn-report/scripts/test_reply_lint.py)

<details>
<summary><kbd>展开查看：6 段真实离线命令的完整终端实录（5 个 exit 0 + 1 个 exit 2）与转录文本</kbd></summary>

<p align="center">
  <img src="docs/assets/demo-terminal.svg" alt="真实离线命令输出终端演示卡" width="100%">
</p>

完整未删减命令、JSON 与退出码：[docs/assets/demo-terminal-transcript.txt](docs/assets/demo-terminal-transcript.txt)

</details>

### 4. 自检器也会“说不”：两个真实拦截反例

很多工具的 demo 只展示绿灯。我们把**自检器当场判失败**的真实案例完整留在仓库里（[查看反例目录说明](docs/assets/gallery/audit-cases/README.md)）：

| 真实反例 | 第一层检查怎么说 | 第二层检查怎么拦 | 原始报告链接 |
|---|---|---|---|
| **公式上下标缩放漏检**：`pareto` 在 7 pt 基准字号下，mathtext 上下标缩至 **4.90 pt** | 出图前内存层 `layout_audit` 报“未发现可机械判定的版面问题”（只读到 7 pt 基准值） | 导出 PDF 后 `figure_lint` 检出 **4.90 pt < Nature 下限 5 pt**，判“未通过，按规则不得交付”（exit 2） | [原始 `figure_lint.txt`](docs/assets/gallery/audit-cases/pareto-min-font/figure_lint.txt) |
| **双栏配方误传 `--width single`**：`residual_diagnostics` 长轴标签越出画布 | 正确按默认 `double` 使用：通过（exit 0） | 强行改单栏：`layout_audit` 检出 `Standardized residual` 越界，判失败（exit 2） | [单栏失败报告](docs/assets/gallery/audit-cases/residual-diagnostics-single-wrong/layout_audit.txt) · [双栏正确报告](docs/assets/gallery/audit-cases/residual-diagnostics-double-correct/layout_audit.txt) |

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>MULTI-MODEL PEER REVIEW · ZERO-COST OFFLINE REHEARSAL INCLUDED</sub></div>

## 多模型独立研究与匿名互审

本仓库把跨端协作分成**两条独立可选线路**，各组件按需授权、绝不自动开启：

<p align="center">
  <img src="docs/assets/peer-review-flow.svg" alt="多模型独立研究与匿名互审五步流程及权限边界图" width="100%">
</p>

| 线路 | 支持对象 | 适用场景 | 规则与程序入口 |
|---|---|---|---|
| **多模型独立研究与匿名互审**（`research`） | 受邀参与者：[`codex`](integrations/codex/README.md)、[`kimi-code`](integrations/kimi-code/README.md)、[`antigravity`](integrations/antigravity/README.md)（可指定不同模型/思考档或同客户端不同配置） | 让 2–4 路模型独立取证作答、封存后交换完整匿名报告互审，保留分歧与实验复核 | [独立研究完整说明](integrations/独立研究.md) |
| **跨 Harness 单模块执行与记录** | Claude Code 桥接、Codex / Antigravity 独立实验、GitHub 模块记录 | 把授权模块派给另一 Harness 在独立副本执行并回收产物审核；或用 Issue/PR 展示推进（任务状态仍只在 Markdown） | [跨 Harness 任务执行](research-execution/references/跨Harness任务执行.md) · [跨模型研究与实验](integrations/README.md) · [Claude Code 桥接](integrations/claude-code/README.md) · [GitHub 记录组件](integrations/github/README.md) |

### 0 成本上手演练（默认模拟，不登录、不调真实模型、不花额度）

不需要先配三个账号。下面三条命令在 `integrations/` 目录下运行（Python 3.12，把 `$out` 换成一个尚不存在的新目录）：

```powershell
cd <research-max路径>\integrations
$out = Join-Path $PWD '<临时演练目录>'
python -B offline_study.py --out $out
python -B codex/bridge.py research --root (Join-Path $out codex) --id trial --verify-zip
python -B antigravity/bridge.py research --root (Join-Path $out antigravity) --id trial --verify-zip
```

**我们在本机真实跑过的输出要点（三条全部 `exit 0`）：**
- 同时演练 **Codex 主持**和 **Antigravity 主持**两个方向：合成文献 + 两组数据，模拟参与者（`"simulated_participants": true`、`"clients_called": false`），每方经历 **2 轮互审**，过程中**故意制造并保留 2 次失败尝试**（`"failed_attempts": 2`）——失败不会被悄悄擦掉。
- 两端各自生成的 `trial.zip` 经 `--verify-zip` 离线核验：**`"integrity": "ok"`、`"entries": 149`**（149 个文件逐一验哈希，不执行包内代码）。
- 返回结果明确写着 **`"accepted": false`**。你可以打开演练目录下的 `trial/问题归纳.md`、`trial/原始记录.md` 和 `实验索引.md` 亲自翻看。

### 日常使用：在主用窗口里说自然语言就行

> **对话示例**
> - “这轮用 Codex 和 Kimi 独立讨论一下这个方法假设是否成立，Kimi 思考开 max。先各自独立写，别互相看。”
> - “这次加上 Gemini，三路都读同一批 PDF 原件，全部交卷封存后再互审两轮。”
> - “只要 Codex 一个外部路，帮我核查这张对比表里的归因结论能不能站得住。”

查看本机已配置与缓存的可用模型选项（只列选项，不登录也不派发任务）：

```powershell
# 在 integrations/ 目录运行，任一入口均可查看：
python -B codex/bridge.py research --list
```

主持人把当轮选择写入本场任务的 `participants`（只留本地保管端）。**只有当你明确允许跨端、材料外发和匿名互审，并核实账户可用后，主持人才可加 `--live` 派发真实客户端**。参数细节（`--rounds`、`--web`、`--frame-bytes`、`--progress` 断点续跑等）见 [`integrations/独立研究.md`](integrations/独立研究.md)。

> [!WARNING]
> **互审与跨端的真实边界：**
> - **已实测 CLI 版本**（以 [`CHANGELOG.md`](CHANGELOG.md) 原始记录为准）：Codex CLI `0.179.0` 与 Kimi Code CLI `2.11.1`（各一次获准真实短调用）；Antigravity CLI `1.5.32`（Windows 接入验证，近期互审未再调真实 Gemini 账户）。超出这些版本的兼容性须自行核对。
> - **额度与授权**：不加 `--live` 不会调用真实模型；显式 `--live`（或 `experiment --approve`）才消耗所选账户额度，程序禁止追加购买。
> - **目录隔离 ≠ OS 安全沙箱**：临时目录、junction 和“禁读提示”挡不住一个有本机磁盘权限的进程去翻其他目录。强隔离场景须自行验证真实 OS/容器边界。同一模型的多个会话也不自动构成“独立模型”互证。
> - **一致不等于正确**：多路模型可能共享同一个错误前提。程序核对版本、收件码、报告哈希与反例，但最终判断权归研究者；未开启 `--web` 时不得据模型自述宣称已联网。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>PAIRING WITH YOUR DOMAIN BASE WORKSPACE</sub></div>

## 搭配研究基座使用

如果研究不止写一篇论文，而是要在本机长期维护**一个领域的文献库、多个子课题、领域求解/仿真代码和跨周跨月的状态**，推荐把 `research-max` 放在**方法库层**，在外面套一个自己的**私有领域基座工作区**（本仓库给的是**空白脱敏模板** `base-template/`，不包含任何人的私有材料）。

<p align="center">
  <img src="docs/assets/pairing-architecture.svg" alt="research-max 与领域基座四层搭配架构图" width="100%">
</p>

> 完整指南与源码：[基座搭配指南（中文）](docs/pairing-with-base.md) · [Pairing guide (English)](docs/pairing-with-base.en.md) · [模板使用说明](base-template/README.md) · [Mermaid 源码](docs/diagrams/pairing-architecture.mmd) · 单项目轻量接入可只用 [project-agents/AGENTS.md](project-agents/AGENTS.md)（[接入说明](project-agents/README.md)）。

### 从长期科研工作区提炼的六个核心思想

<table>
  <tr>
    <td width="33%" valign="top">
      <b>1️⃣ 薄常驻宪法 + 按需路由</b><br/>
      根 <code>AGENTS.md</code> 只放角色区分、D8 与授权底线（复用 <code>project-agents/AGENTS.md</code>，约 45 行）；<code>.claude/CLAUDE.md</code> 首行 <code>@../AGENTS.md</code>，<code>GEMINI.md</code> 指回同一根规范。压缩/换窗后先核用户最新原话修正，再查 <code>TASKS.md</code>。
    </td>
    <td width="33%" valign="top">
      <b>2️⃣ 扁平挂载 + 安全预检</b><br/>
      七技能分别挂到 <code>.claude/skills/&lt;name&gt;</code> 与 <code>.agents/skills/&lt;name&gt;</code>。<a href="base-template/link_skills.py">link_skills.py</a> 在 Windows 用 <code>mklink /J</code> junction（免管理员），<b>整批预检、遇手工同名目录全部不动</b>，支持 <code>--check</code>、<code>--copy</code>、<code>--unlink</code>。
    </td>
    <td width="33%" valign="top">
      <b>3️⃣ 中央文献库 + 中性供件</b><br/>
      <code>stable_id</code> 归并预印本/会议/期刊多版本（防重复计证据）；<code>fulltext.md</code> 带物理页锚点；<b>给受邀模型供件时剥离 <code>notes.md</code>、批注与阅读状态</b>，只发原件、同版全文与纯元数据清单，必需缺件触发 D8 暂停。
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <b>4️⃣ 三层记录分离 + 盲审隔离</b><br/>
      对话原文归档、项目 <code>PLAN.md</code>/<code>TASKS.md</code>、灵感与搁置假设游标库三层分开；工件只存路径指针，无变化零写入。<b>受邀独立研究、匿名盲审与被测会话一律禁读禁写研究记忆库</b>，防止作者思路污染盲审。
    </td>
    <td width="33%" valign="top">
      <b>5️⃣ 确定性框架：LLM 只提案</b><br/>
      领域求解/仿真状态修改必须由<b>确定性验证器 + 事务提交</b>执行，LLM 无直接状态写权限。默认 offline/fake 跑工程回归，工程自检通过、真实模型跑通、科学指标有效<b>分开举证</b>；多 Agent 增量与同等预算经典工作流公平对照。
    </td>
    <td width="33%" valign="top">
      <b>6️⃣ 投稿经验库：查反例</b><br/>
      按“外推失效/归因混淆/指标敏感/评审与决定不一致”等问题查正反案例（防幸存者偏差）；区分拒稿/撤稿/重投并合并同源多轮；按<b>“案例线索 → 条件性提醒 → 通用方法”三级分级</b>入库，不把单次拒稿写成通用教条。
    </td>
  </tr>
</table>

### 5 分钟搭一个干净的基座骨架

在临时或新目录试（不碰你现有项目，占位符连尖括号一起替换）：

```powershell
# Windows PowerShell（复制模板 + 挂载技能 junction，全程不需要管理员权限）
$repo = '<research-max路径>'
$base = '<基座根>'
New-Item -ItemType Directory -Force -Path $base | Out-Null
if (-not (Test-Path "$base\AGENTS.md")) { Copy-Item "$repo\project-agents\AGENTS.md" "$base\AGENTS.md" }
if (-not (Test-Path "$base\README.md")) { Copy-Item "$repo\base-template\workspace-README.template.md" "$base\README.md" }
New-Item -ItemType Directory -Force -Path "$base\.claude" | Out-Null
if (-not (Test-Path "$base\.claude\CLAUDE.md")) { Copy-Item "$repo\base-template\.claude\CLAUDE.md" "$base\.claude\CLAUDE.md" }

python "$repo\base-template\link_skills.py" --root $base --check   # 先只读检查（未挂载时退出码 1 属正常）
python "$repo\base-template\link_skills.py" --root $base            # 挂载全部 7 个技能并写 .gitignore
python "$repo\base-template\link_skills.py" --root $base --check    # 复核全部就位（exit 0）
```

macOS / Linux 换成 `mkdir -p`、`cp -n` 后运行同一条 `python3 "$repo/base-template/link_skills.py" --root "$base"`。其余参数（`--skills`、`--copy`、`--unlink`、`--repo`）见 `python link_skills.py --help` 与 [base-template 文档](base-template/README.md)。

### 公开生态：四个可独立选用的姊妹项目

四个都是**公开仓库**，独立安装、许可证不同，按需要的环节自由组合（不强制绑定）：

| 项目 | 许可证 | 负责哪一环 | 在本体系里的位置 |
|---|---|---|---|
| [**research-max**](https://github.com/let778750-cpu/research-max)（本仓库） | MIT（2 脚本 CC BY-NC 4.0） | 七项科研规程、离线检查、基座模板、多模型隔离研究与匿名互审 | 方法层与协作治理核心 |
| [**transfer-plus**](https://github.com/let778750-cpu/transfer-plus) | AGPL-3.0 | Zotero 论文中文双语对照 PDF：BabelDOC 本地排版、公式矢量保留、文件不出本机 | 辅助阅读原文；入库核验仍按 `research-topic` / D8 规范执行 |
| [**dialogue-trace**](https://github.com/let778750-cpu/dialogue-trace) | MIT | 面向 Codex 的跨任务科研记忆与研究时间线 skill（可选 Obsidian 时间线） | 可作基座“研究记忆层”实现（其 preview 注明当前仅支持 Codex on Windows；仍须遵守受邀/盲审禁读规则） |
| [**autofigure**](https://github.com/let778750-cpu/autofigure) | MIT | 把论文插图 PNG 重建为原生可编辑 PPTX（文字/公式可编辑），带哈希与质量审计 | 接在 `figure-craft` / `report-writing` 后做可编辑重建与质量审计（复杂版式仍需人工复核） |

**一条组合起来的链路**：`transfer-plus` 辅助读原文 → 入中央文献库（`research-topic` + D8）→ 灵感进记忆层（`memory` 模板或 `dialogue-trace`）→ `research-execution` 冻结与执行 → 可选多模型互审 → `paper-writing` 成稿 → `figure-craft` 出图 → `report-writing` 做报告/PPT（需可编辑重绘时配 `autofigure`）→ `turn-report` 正式交付。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>HONEST COMPARISON · COMPOSE RATHER THAN REPLACE</sub></div>

## 与同类方案对比

这个赛道已有不少优秀项目。**如果你的主要需求是生物医学数据库调用或标准化论文流水线模板，下面这些项目可能是更合适的首选**——`research-max` 的优势在另一组取舍上（基于 2026-12 查阅各公开 README 的结构性描述；星数随时间变化故不列固定数字）：

| 项目 | 定位与结构 | 证据/全文与核验边界 | 离线机械工具 | 多模型独立与匿名互审 | 与基座工作区搭配 |
|---|---|---|---|---|---|
| **research-max**（本项目） | 7 个自包含薄技能（入口 13–29 行）+ 离线检查 + 基座模板，领域中性 | **D8 必需全文硬暂停**、协议冻结、证据锚点；`SOURCES.md` 写明边界与已否决特征 | **强**：任务哈希、版面/PDF 字号灰度、写作节奏与守恒、汇报锚点与套话（纯本地） | **内建保管程序**：独立成案封存 → 匿名原文互审 → 逐段收件码核对；0 成本模拟演练；`accepted:false` | **内建**空白骨架、跨平台挂载脚本、三层记忆隔离与中性供件；主体 MIT |
| [K-Dense `scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills) | 大型领域技能库（官方自述 177 技能 + 100+ 科学数据库），强在生医化药工具链 | 偏重领域工具与 API 工作流规范 | 偏各领域自带脚本 | 非其核心定位 | **可与本项目叠加**：要专业生信/数据库用 K-Dense，要中文论文核验与证据审计用本库 |
| [Imbad0202 `academic-research-skills`（ARS）](https://github.com/Imbad0202/academic-research-skills) | 5 个全流程论文技能、多模式与审稿角色，强调 copilot 不代驾，Claude Code 集成深 | 分阶段人工确认门与引用忠实度/一致性检查 | 有契约审计与部分确定性脚本 | 主要为内置评审角色与修订管线，非外部异构 CLI 匿名互审保管 | 面向论文产出管线；CC BY-NC 4.0 许可（非商业限制） |
| [mikubaka88 `CCFA-Skills`](https://github.com/mikubaka88/CCFA-Skills) | 面向 CCF-A 论文故事线与打磨的中文技能族，只加载当前所需能力 | 强调文献事实、实验数字与正文一致性 | 图件/一致性辅助脚本；流程图采用生图模型路线 | 多智能体辅助选题与写作打磨 | 聚焦 CCF-A 投稿；本库在独立 CLI 互审、全本地离线检查与基座接口上分工不同（部分思路已在 `SOURCES.md` 注明致谢） |
| [Yuan1z0825 `nature-skills`](https://github.com/Yuan1z0825/nature-skills) | 面向 Nature 风格润色与绘图的中文 Skill 包，传播与安装体验轻量 | 偏语言润色与绘图模板 | 以写作/绘图提示词与模板为主 | 非核心定位 | 偏单点润色/绘图提效；本库覆盖查新核验 → 实验关卡 → 长期基座状态 |
| [GitHub `spec-kit`](https://github.com/github/spec-kit) | 通用软件规格驱动开发（SDD）：constitution → spec → plan → tasks | 面向软件需求与实现一致性，而非科研证据与文献原文 | 偏模板与 CLI 脚手架 | 非核心定位 | 思路相通（薄规则 + 契约前置）；软件工程子项目可用它，科研方法层用本库 |
| 通用单条“帮我做科研”长 Prompt | 零安装，一段提示词走天下 | 依赖模型自觉，换会话即漂移 | 无持久化离线机械检查 | 同一上下文自问自答 | 无持久文件契约 |

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>CAPABILITY BOUNDARIES · READ BEFORE TRUSTING</sub></div>

## 能力边界

把边界写在显眼处，比藏在 FAQ 里更诚实。`research-max` **不能保证**以下事情：

> [!IMPORTANT]
> **一句话边界**：离线脚本只验证“所检格式、指标或本地流程契约是否达标”；**科学对不对、该不该接受结论，永远由你和同行判断。**

1. **不能替代科学判断或同行评审**：`layout_audit`、`figure_lint`、`writing_lint`、`prose_audit`、`reply_lint` 全部是**机械检查**。互审保管程序返回 `accepted: false` 是刻意设计——实验设计是否合理、因果推断是否成立、创新是否足够，仍须由人裁定。
2. **不能破解付费墙或保证 PDF 转换零误差**：不会绕过订阅、验证码或替你买文献；D8 必需全文缺失会**停下来等你补件**，不假装读过。PDF 转 Markdown 后关键公式、上下标和表格仍须回查原页。
3. **不能鉴定“是不是 AI 写的”**：`ai_tone_detect.py` 阈值源自特定语料研究，学术文体做了适配但样本仍有限；它是“改前风险候选提示”，单篇未做显著性检验不得宣称统计显著，更不能用来鉴定他人作者身份（这 2 个脚本受上游 **CC BY-NC 4.0** 非商业约束，商业场景可改用 MIT 许可的 `prose_audit.py` / `writing_lint.py` 或独立实现）。
4. **不能保证 OS 级沙箱隔离或“受邀模型绝对独立思考”**：程序核对版本、收件码、哈希与末项，核对不了模型内部思考过程；跨模型一致也可能是共同偏见，同模型多窗口不等于多模型互证。
5. **不自带账户、算力与订阅，也不承诺论文录用**：不会替你创建或购买 OpenAI/Google/Anthropic/Kimi 账户或 GPU。安装技能不消耗模型额度，但**任何客户端真正调用模型都会消耗你自己的订阅额度或 API 费用**。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>VERIFICATION & REPRODUCIBILITY</sub></div>

## 离线验证与测试

所有离线测试都**不访问外部账号、不调用模型、不访问真实 GitHub**（`integrations/github` 测试使用本地 bare 仓库、URL 重写与模拟 API）。GitHub Actions 工作流见 [`.github/workflows/ci.yml`](.github/workflows/ci.yml)（最小权限 `permissions: contents: read`）：

- **Ubuntu 规范检查**：`check_docs.py`（链接/锚点/私有路径/插件清单/画廊哈希）+ 官方 `skills-ref==0.1.1` 七技能校验 + `git diff --check`。
- **Windows 离线测试**：安装 `matplotlib numpy pymupdf pillow jieba` 后在 10 个独立进程里依次跑 10 个测试目录（`timeout-minutes: 30`）。
- 已通过的发布运行记录（可随时点开查看原始日志）：[`main` run 52261339877（success）](https://github.com/let778750-cpu/research-max/actions/runs/52261339877) · [`v0.3.0` tag run 52262266759（success）](https://github.com/let778750-cpu/research-max/actions/runs/52262266759)。

### 一条命令本地检查文档与规范

```bash
python -B scripts/check_docs.py
```

### 本地实测与 CI 测试规模

| 测试套件（工作目录） | 本地全量实测 | CI 实测（Windows） | 覆盖内容 |
|---|---|---|---|
| `research-execution` | 84 ✅ | 84 ✅ | Markdown 任务、计划修订、快照哈希、模块分组 |
| `figure-craft` | 14 ✅ | 14 ✅ | 图件 PDF/SVG 字号、线宽、DPI、配色与版面 |
| `paper-writing` | 22 ✅ | 22（21 过 + **1 跳过**） | `prose_audit`、`writing_lint`；1 项深度句法用例需 spaCy 模型 + `textdescriptives`（未装模型时按用例内建逻辑 `skip`） |
| `turn-report` | 15 ✅ | 15 ✅ | 结论先行、锚点密度、免责与模板腔正反例 |
| `base-template` | 9 ✅ | 9 ✅ | `link_skills.py` 挂载、预检防覆盖、只读检查、复制与卸载保护 |
| `integrations/core` | 66 ✅ | 66 ✅ | 独立研究、互审封存、分段交付、归档与末项定位 |
| `integrations/codex` | 9 ✅ | 9 ✅ | Codex JSONL 回放离线测试 |
| `integrations/antigravity` | 18 ✅ | 18 ✅ | Antigravity 离线 fixture 测试 |
| `integrations/claude-code` | 41 ✅ | 41 ✅ | Claude Code 桥接离线测试（含 8.3/junction 别名路径下派发记录识别回归） |
| `integrations/github` | 25 ✅ | 25 ✅ | 本地 bare 仓与模拟 API |
| **合计（10 个独立进程）** | **303/303 通过，0 跳过** | **303 被发现（302 通过 + 1 跳过）** | **机械通过 ≠ 科学有效性验收** |

<details>
<summary><kbd>展开查看：10 个套件的本地独立进程运行命令（PowerShell / bash）</kbd></summary>

在 Windows 上建议先设 `$env:PYTHONUTF8="1"; $env:PYTHONDONTWRITEBYTECODE="1"`（macOS/Linux 对应 `export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1`）。为避免同名 `bridge.py` 模块串扰，各套件请在**各自的工作目录**里用独立 Python 进程运行（以下写法在 Windows PowerShell 与 bash 均可执行；`Push-Location`/`Pop-Location` 在 PowerShell 与 PowerShell Core 通用，bash 请换成 `cd`/`cd -`）：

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

</details>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>REPOSITORY LAYOUT & RULE HIERARCHY</sub></div>

## 仓库结构与文档导航

### 总则：规则三层（保留原仓库约定）

1. **科学规范**：主张须有相称证据；保留负结果和原分母，写明单位、独立样本和关键假设；公平对照，隔离测试数据；机械检查只证明所检项目。
2. **协作偏好**：依据证据独立判断，用同行能读懂的话解释；个人写作偏好记录见 `paper-writing` 的偏好表示例。
3. **项目配置**：研究对象、资源、投稿和排版等依项目确定，未知填 `null`，不继承示例取值（配置模板见 `research-execution` 的 `templates/项目骨架/submission_profile.json`）。

### 文档与目录导航

| 文档 / 目录 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | research-max **自身**的仓库维护铁律（修改技能前先读；不适用于你的项目） |
| [SOURCES.md](SOURCES.md) | 各规则的来源、适用边界与反例权威台账（不含测试流水账） |
| [CHANGELOG.md](CHANGELOG.md) | 迁移说明、实施验证、测试计数与历史修复过程记录 |
| [project-agents/README.md](project-agents/README.md) | 给单个研究项目用的薄 `AGENTS.md`（R25）与接入指南 |
| [base-template/README.md](base-template/README.md) | 搭建私有“领域基座工作区”的空白骨架与挂载脚本 |
| [examples/领域示例.md](examples/领域示例.md) | 科研互审、图件、航空航天与观测调度的可选示例（正文规则保持领域中性） |
| [CITATION.cff](CITATION.cff) | 软件引用元数据（GitHub 页面右侧自动生成 BibTeX/APA） |
| [scripts/check_docs.py](scripts/check_docs.py) · [scripts/build_gallery.py](scripts/build_gallery.py) · [scripts/build_visuals.py](scripts/build_visuals.py) | 文档/隐私/哈希自检脚本、画廊一键重建脚本、视觉资产一键重建脚本 |

<details>
<summary><kbd>展开查看：仓库 ASCII 目录树</kbd></summary>

```text
research-max/
├── README.md / README.en.md       # 中英双语主 README（支持深浅色自适应首屏）
├── AGENTS.md                      # 本仓库自身的维护铁律
├── LICENSE / NOTICE / LICENSES/   # MIT 主协议 + 2 个 CC BY-NC 4.0 脚本例外说明与全文
├── CITATION.cff                   # GitHub 引用元数据
├── SOURCES.md / CHANGELOG.md      # 规则来源与边界台账 / 过程验证与测试计数史
├── research-topic/                # 技能 1：选题、查新、全文精读与 D8 缺文暂停
├── research-execution/            # 技能 2：实验关卡 G0–G9、数据准入、统计、跨端交接与 research_infra.py
├── paper-writing/                 # 技能 3：论文/学位写作、句段工法、去 AI 味审计（含 2 个 CC BY-NC 4.0 脚本）
├── figure-craft/                  # 技能 4：期刊绘图预设、配方、版面与导出 PDF 自检
├── report-writing/                # 技能 5：非论文报告、评审材料与答辩演示（共享 paper-writing 检查脚本）
├── turn-report/                   # 技能 6：结论先行交付与 reply_lint.py
├── effort-guard/                  # 技能 7：投入止损、预算分级与探索保护
├── project-agents/                # 单个研究项目用的薄 AGENTS.md（R25）模板与接入说明
├── base-template/                 # 领域基座工作区空白模板 + 跨平台 link_skills.py（不是第 8 个技能）
├── docs/
│   ├── pairing-with-base.md / .en.md   # 基座搭配完整指南（中英）
│   ├── diagrams/                       # 架构图 Mermaid 源码
│   └── assets/                         # 深浅 Banner、架构图、互审流程图、Before/After 卡、终端卡、社交预览图、画廊
├── integrations/                  # 可选跨端组件与 offline_study.py（零成本离线互审演练）
├── examples/领域示例.md            # 领域中性规则的示例化说明
└── scripts/                       # check_docs.py、build_gallery.py、build_visuals.py
```

</details>

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>ROADMAP · CONTRIBUTING · SAFETY</sub></div>

## 路线图与贡献

### Roadmap（已完成与规划分开写，不提前吹）

| 状态 | 项目 | 说明 |
|---|---|---|
| ✅ 已发布 `v0.3.0` | 公开展示与双语 README、Claude 插件市场清单、基座搭配模板、CI 与离线自检 | 7 项 `SKILL.md` frontmatter 已带中英双语触发；正文规则保持原样 |
| 🧪 评估中 | Agent Plugins 1.0.0 标准根打包 | 当前根 `plugin.json` schema 不含自定义 `skills` 路径字段，为避免不合规暂不加根 `plugin.json`（`.claude-plugin/` 已正常工作） |
| 🗓 计划中 | 英文规则细则选译 | frontmatter 与工具使用说明已可中英触发；优先翻译常用工具说明与基座说明，不一次性机翻全部细则导致术语漂移 |
| 🗓 计划中 | Zenodo 存档 DOI | 未来在 Zenodo 开启 GitHub 集成后为正式版本生成 DOI 并补进 `CITATION.cff`（当前**无 DOI、不编造**） |
| 🗓 计划中 | 真实沙箱边界验证清单 | 针对容器 / WSL 等隔离环境补充可复现的隔离自检步骤，不依赖目录约定充当安全边界 |

### 贡献约定（提 PR / Issue 前请看一眼）

欢迎通过 Issues 反馈规则失效案例、反例或安装问题。提 PR 前请阅读 [`AGENTS.md`](AGENTS.md)（维护铁律）和 [`SOURCES.md`](SOURCES.md)，并遵守以下五条：
- **正文规则领域中性**：领域案例和特定参数放 `examples/领域示例.md` 或项目配置，不把某次课题的模型、样本量写进通用规则。
- **单一维护源**：每条规则在所属技能内只维护一份；共享脚本只随一个技能分发，跨技能按纯文本名称提及，禁止跨技能 Markdown 链接，技能内链接不得越出本技能目录。
- **模板保持空白**：未确定参数写 `<占位>` 或 `null`，不预填示例答案或虚构验收状态。
- **溯源三件套**：新增/修改规则在 `SOURCES.md` 写清来源、适用边界与反例；测试计数和过程记录写 `CHANGELOG.md`，不混进 `SOURCES.md`。
- **私有信息零外泄**：公开文件绝不包含本机私有绝对路径或私有仓库名（`python -B scripts/check_docs.py` 会自动拦截）。

> [!WARNING]
> **安全、额度与隐私提醒**
> - 技能与离线脚本不会自动上传你的项目；只有显式 `--live` 跨端授权或你让客户端联网检索时，相关客户端才按你的账户配置发送材料。
> - 向外部云端模型提交**未发表手稿、机构订阅 PDF、合作方保密数据或他人未公开评审意见**前，请自行确认版权许可、保密义务与机构规定，并剔除本地私有路径。
> - 不要把 API 密钥写进 Prompt、任务文件或技能目录。仓库已开启 GitHub Secret Scanning 与 Push Protection，但这不能替代你自己的密钥管理习惯。

<div align="right"><a href="#readme-top"><sub>⬆ 回到顶部</sub></a></div>

---

<div align="center"><sub>LICENSE & CITATION</sub></div>

## 许可证

本仓库采用 **主体 MIT + 明确两项脚本例外** 的许可结构（完整说明见 [`LICENSES/README.md`](LICENSES/README.md) 与 [`NOTICE`](NOTICE)）：

| 适用范围 | 许可证 | 说明与全文链接 |
|---|---|---|
| **其余全部内容**：七项技能规则与模板（除右侧 2 文件）、离线工具（`prose_audit.py`、`writing_lint.py`、`figure_lint.py`、`figstyle.py`、`layout_audit.py`、`palette_audit.py`、`reply_lint.py`、`research_infra.py` 等）、`integrations/`、`project-agents/`、`base-template/`、文档与视觉脚本 | **MIT License** | Copyright (c) 2026 Huang-Yi。允许商业与非商业使用、修改与再分发，须保留版权声明。全文见 [`LICENSE`](LICENSE)。 |
| **仅 2 个文件**：`paper-writing/scripts/ai_tone_detect.py` 与 `paper-writing/scripts/ai_tone_report.py` | **CC BY-NC 4.0** | 改编自 [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（作者 **shiujan**）。须保留署名并标明改动，**仅限非商业用途**复用与分发。协议全文见 [`LICENSES/CC-BY-NC-4.0.txt`](LICENSES/CC-BY-NC-4.0.txt)，说明见 [`NOTICE`](NOTICE)。 |

**为什么两者可以同仓而不互相污染？** CC BY-NC 4.0 **不含 SA（相同方式共享）条件**，因此这 2 个脚本与周边 MIT 文件放在同一仓库或工具包中，不会把其余 MIT 代码变成非商业许可；但你若把这 2 个脚本打包进自己的分发物或商业产品，须单独处理其非商业限制。

## 引用与致谢

### Citation

如果本仓库对你的研究有帮助，欢迎用 GitHub 右侧 **Cite this repository**（读取 [`CITATION.cff`](CITATION.cff)）。当前发布版本 `0.3.0`；**尚无 DOI，不虚构 DOI 条目**。

```bibtex
@software{research_max_2026,
  author = {Huang-Yi},
  title = {research-max: Evidence-first Agent Skills for Scientific Research},
  year = {2026},
  version = {0.3.0},
  url = {https://github.com/let778750-cpu/research-max}
}
```

### 灵感致谢

规则的逐项来源、固定版本链接、采纳与排除项见 [`SOURCES.md`](SOURCES.md)。设计过程中参考并致谢以下公开项目与文献（灵感借鉴不等于代码照搬；规则正文独立撰写，两份有明确改编关系的脚本已在文件头和 [`NOTICE`](NOTICE) 单独标明）：

- **科研与 Skill 工作流**：[academic-research-skills (ARS)](https://github.com/Imbad0202/academic-research-skills)、[CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)、[spec-kit](https://github.com/github/spec-kit)、[superpowers](https://github.com/obra/superpowers)、[vercel-labs/skills](https://github.com/vercel-labs/skills)
- **去 AI 味表层研究**：[lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（CC BY-NC 4.0）
- **绘图样式与学术写作方法**：SciencePlots（`garrettj403/SciencePlots`）、Mensh & Kording (2017) 信息论文结构、Swales CARS 模型、Gopen & Swan (1990) 读者期望理论，以及 Kobak 等关于 LLM 影响学术词汇的研究（具体链接见 `SOURCES.md`）

---

<div align="center">

**让每一次科研交付都有证据可溯，让每一次互审都真正独立。**

<sub>如果这套“证据优先、先封存再互审、边界写明白”的工具箱帮你少踩了一次坑，欢迎点一颗 ⭐ 让更多人看到；也欢迎把踩到的反例通过 Issue 带回来。</sub>

<p>
  <a href="README.md">简体中文</a> ·
  <a href="README.en.md">English</a> ·
  <a href="https://github.com/let778750-cpu/research-max/issues">Issues</a> ·
  <a href="https://github.com/let778750-cpu/research-max/releases">Releases</a> ·
  <a href="#readme-top">⬆ 回到顶部</a>
</p>

</div>
