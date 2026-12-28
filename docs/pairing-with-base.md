# 搭配研究基座使用：从方法库到完整科研工作台

**English**：[pairing-with-base.en.md](pairing-with-base.en.md) · **返回 README**：[README.md](../README.md)

`research-max` 是**领域中性方法库**：七项技能回答“选题怎么查新、实验怎么冻结、论文怎么写、图怎么出、结论怎么交代”，附带不联网的机械检查脚本和可选的跨模型研究程序。

但真实科研还有另一半：私有文献原件与全文转换、未发表的想法与搁置假设、领域专用的数值求解与验证代码、跨周跨月的状态接续、审稿反例积累，以及“哪份材料能发给哪个模型”的边界。把这些东西硬塞进通用技能库，会让技能失去领域中性；完全交给模型在对话里临场回忆，又会丢失证据与授权。

**领域基座工作区（domain base workspace）**就是承载这另一半的本地私有骨架。`research-max` 通过技能挂载与它搭配：**基座管材料、状态、工具与权限边界，方法库管做事的规程与质量标准。**

> 边界提醒：本指南与 `base-template/` 都是领域中性模板，不包含也不引用任何特定使用者的私有文献、未发表题目、本地目录或项目状态。请把模板复制到你自己的私有仓库中填写。

---

## 一、四层搭配架构

<p align="center">
  <img src="assets/pairing-architecture.svg" alt="research-max 与领域基座四层搭配架构图" width="100%">
</p>

<details>
<summary>查看可编辑的 Mermaid 架构源码</summary>

```mermaid
flowchart TB
  subgraph L4["层 4 · 外部支撑层（可选，各自独立）"]
    LIT["中央文献库<br/>题录与版本 · 原件 · 全文页锚点 · 中性供件"]
    MEM["研究记忆层（可选）<br/>原文归档 / PLAN+TASKS / 洞见游标 三层分离"]
    EXP["投稿与评审经验库（可选）<br/>按问题查反例 · 三级证据分级"]
    ECO["公开生态工具<br/>transfer-plus · dialogue-trace · autofigure"]
  end

  subgraph L3["层 3 · 领域基座工作区（你的私有仓库）"]
    RULE["薄常驻共同规范 AGENTS.md<br/>角色区分 · 授权与 D8 · 按任务选方法"]
    MAP["README.md 目录地图与项目约定<br/>存放 / 证据只读 / 外发授权"]
    PROJ["按研究问题组织的项目<br/>README · PLAN.md · TASKS.md · 隔离讨论/ · 过程记录/"]
    DET["领域确定性执行框架（可选）<br/>LLM 提案 · 确定性验证与事务提交<br/>LLM 无直接状态写权限"]
  end

  subgraph L2["层 2 · 技能挂载与客户端入口"]
    LINK["扁平单技能挂载<br/>.claude/skills/skill-name · .agents/skills/skill-name<br/>junction / symlink / --copy"]
    CLI["客户端入口共用根规范<br/>AGENTS.md · .claude/CLAUDE.md · GEMINI.md"]
  end

  subgraph L1["层 1 · 方法库 research-max"]
    S1["七项自包含技能（13–29 行薄入口）<br/>按需加载 references / templates / scripts"]
    S2["离线确定性检查（不联网、不调模型）<br/>writing_lint · figure_lint · reply_lint · research_infra"]
    S3["可选 integrations（须当轮授权）<br/>跨 Harness 桥接 · 多模型独立研究与匿名互审"]
  end

  USER["研究者（最终判断与授权来源）"] --> L3
  CLI --> RULE
  LINK --> S1
  RULE --> S1
  PROJ --> S1
  PROJ --> LIT
  LIT -->|中性供件 剥离批注| S3
  MEM -.->|受邀盲审禁读| S3
  EXP -.->|按需查反例| PROJ
  DET --> S2
  S3 --> PROJ
```

</details>

| 层 | 放什么 | 归谁维护 | 典型规模 |
|---|---|---|---|
| 层 1 · 方法库 | 七项 `research-max` 技能、离线 lint 工具、可选 `integrations/` | 上游仓库独立版本化，用户只读使用或提 PR | `SKILL.md` 每项 13–29 行；细则按需读 |
| 层 2 · 挂载与入口 | 技能目录 junction/symlink（或复制）、根 `AGENTS.md`、`.claude/CLAUDE.md`、`GEMINI.md` | 本机一次配置，上游更新源目录即同步生效（`--copy` 方式需重新复制） | 根 `AGENTS.md` 约 45 行 |
| 层 3 · 基座工作区 | 根 `README.md` 项目约定与目录地图、按问题组织的项目目录、`PLAN.md`/`TASKS.md`、隔离讨论与过程记录、领域确定性工具代码 | 你的私有 Git 仓库；大体积原件与冻结归档可分层忽略入库但本地 100% 保留 | 随研究规模增长 |
| 层 4 · 外部支撑 | 中央文献库、可选研究记忆库、可选投稿经验库、公开姊妹工具 | 独立目录或独立私有仓库，被根 `README.md` 按路径登记引用 | 跨项目复用，单一事实源 |

---

## 二、先辨角色：谁能读什么、能写什么

基座搭配最容易出问题的地方不是技术，而是**角色混同**：把受邀来独立挑错的模型放进了主持者的记忆库，或者让它边读作者笔记边“独立审稿”。下表是四条常见角色在本架构中的默认权限契约（项目更严格的约定优先）：

| 数据 / 能力 | 主持会话（Host） | 受邀独立研究路（Peer lane） | 限定评议路（Scoped reviewer） | 被测系统会话（System under test） |
|---|---|---|---|---|
| 本场共同规范 `AGENTS.md` 与七项技能目录 | 读；按需选方法 | 读获准提供的同一版本共同规范与方法目录 | 只读本路任务所需的规范与材料 | 只读被测系统自身的角色提示词与规则（不读主持研究规则） |
| 本场本路获准原件与材料 | 读 | 读（本路可见范围内检索、查询、补件） | 只读限定范围材料 | 只读该样本或该次运行明确提供的输入 |
| 中央文献库**原件与同版全文** | 读 | 通过中性供件包读取（不直接翻中央库目录） | 按授权范围提供 | 不开放（防测试题泄漏进被测系统） |
| 文献库的 `notes.md`、阅读状态、批注、`claims` 摘录 | 可读（仍需回原文核对） | **不可见**（供件时已剥离） | **不可见** | **不可见** |
| 项目 `PLAN.md` / `TASKS.md` / 当前缺口清单 | 读；在授权范围内更新 | 默认不读主持方 PLAN（防主持方结论锚定）；只接收本场中性任务书 | 不读（除非任务明确要求） | 不读 |
| 研究记忆库 / Vault / 对话原文归档 | 按授权读、写（讨论可记） | **禁止读、禁止写** | **禁止读、禁止写** | **禁止读、禁止写** |
| 其他参与方的报告、代码、互审发言 | 主持者收齐封存后方可读；若主持者参赛也先封存本路成果 | 首答封存前不可见；互审阶段按场次规则读其余各路的完整匿名原文 | 不读（仅看用户交来的稿件/意见） | 不可见 |
| 领域确定性执行框架状态库 / 正式评价器 | 主持者审核结果；不手改冻结证据 | 若获准用本路独立副本调用，走只读或受控事务接口 | 不开放写权限 | 只受被测接口调用，无后台改库权限 |

> **关键区分**：目录 junction、临时工作目录和“提示词里叫它别看”都**不等于操作系统级隔离**。若环境允许被测会话自由遍历磁盘，就必须把测试答案、其他路报告和私有记忆放在其可读范围之外，或仅开放不泄露信息的只读服务接口。跨模型一致也不等于独立验证，更不能自授科学验收。

---

## 三、六大核心搭配机制

### 机制 1：薄常驻宪法 + 按任务选方法（拒绝上下文膨胀）

- **做法**：基座根 `AGENTS.md` 直接复制 `research-max` 的 [`project-agents/AGENTS.md`](../project-agents/AGENTS.md)（R25，约 45 行、不到 2 KB），只写五件事：进入与接续、独立判断、跨模型研究与委派、科研诚信与证据（含 D8）、按任务选择七个方法库技能 + 授权与沟通底线。
- **按需触发**：日常问答和明确的小修改直接处理；遇到选题查新、实验设计、正文起草、图件制作等具体任务时，模型再打开对应技能的 `SKILL.md`（13–29 行），并按其中的规则地图只读需要的 `references/` 文件。**不需要为了检查一张图而跑完 35 个阶段或加载 13 个角色。**
- **客户端共用一份根规范**：
  - Claude Code：根 `.claude/CLAUDE.md` 第一行写 `@../AGENTS.md`（相对于 `.claude/` 目录解析为根目录的 `AGENTS.md`），下面只写 Claude 专属补充（如 hook/权限差异）。
  - Gemini / Antigravity：根 `GEMINI.md` 写明“主持时读 `AGENTS.md` 与 `README.md`；受邀时只依本场材料”，并指定本地产物存放位置与终端输出风格。
  - Codex / Kimi Code / 通用 Agent：直接读根 `AGENTS.md`；若客户端支持 `.agents/skills/`，七项技能在 `.agents/skills/<name>/SKILL.md` 自动可发现。
- **与单项目的关系**：基座是跨项目的宿主骨架；单个独立研究项目若不在基座内，也可直接用 `project-agents/`（配套说明见 [`project-agents/README.md`](../project-agents/README.md)）。若项目更具体的授权、断点或投稿规程与模板不同，**合并差异、保留项目更严格的要求**，不整份覆盖。

### 机制 2：扁平单技能挂载 + 免管理员 junction

- **为什么按单个技能目录挂载，而不是把整个 `research-max` 根目录联接到 `.claude/skills`？**
  - Claude Code 等宿主按 `<skills目录>/<技能名>/SKILL.md` **扁平扫描**。把 `research-max` 的七个子目录分别链接为 `.claude/skills/research-topic`、`.claude/skills/figure-craft`……得到的就是标准扁平技能目录。
  - 如果把整个 `research-max` 根目录当成 `.claude/skills`（即 `.claude/skills` 直接指向仓库根），虽然也能凑出 `<skills>/research-topic/SKILL.md`，但同时把 `docs/`、`integrations/`、`examples/`、`base-template/`、`.git/` 等非技能内容都带进了 skills 扫描根，不够干净，也不利于只给某个基座开放部分技能。
  - `research-max` 内部跨技能协作**按技能名纯文本提及**（例如“用 `research-topic` D8”），不依赖 `../paper-writing/...` 这样的越界相对链接，所以单技能独立安装（如 `npx skills add ... --skill figure-craft`）也不会拉断内部链接。前提是：跨技能提到的配套脚本（如 `report-writing` 提及 `paper-writing` 的 `writing_lint.py`）若只在当前项目安装了部分技能而未在同级找到，AI 应如实说明该工具未安装并改用纯文本规则或请你补装，而不是编造检查结论。
- **工具化挂载**：使用 [`base-template/link_skills.py`](../base-template/link_skills.py)：
  - 同时写入 `.claude/skills/<name>` 和 `.agents/skills/<name>`，一次照顾 Claude Code 与 Codex/Cursor/Kimi/Gemini 等走 `.agents/skills` 的宿主。
  - Windows 用 `mklink /J` 创建**目录 junction**（**不需要管理员权限，也不需要开启开发者模式**，可跨本地盘符）；失败再回退符号链接，或用 `--copy` 直接复制。
  - **整批预检**：先检查所有目标位置；任何一个位置已有用户自己的同名目录或指向别处的链接，整批不写入、非零退出并列出冲突，绝不静默覆盖。
  - **可检查、可卸载**：`--check` 纯只读不写盘；卸载用 `--unlink`，只移除脚本自己清单（`.research-max-links.json`）中记录且目标未变的链接/副本，用户后来手动改指向或自建的目录一律保留。
  - 自动把 `/.claude/skills/`、`/.agents/skills/` 和清单文件加入基座 `.gitignore`（本机磁盘上是链接或副本，Git 不重复追踪源码）。

### 机制 3：中央文献库 × D8 全文断点 × 中性供件

这套机制把 `research-topic` 的文献核验规则落到具体文件系统上，同时解决多模型协作中的一个隐蔽问题：**主持人读过的笔记会“泄题”**。

#### 3.1 身份、版本与全文资产

- **唯一题录与单一事实源**：用一个 `catalog.json`（或等价索引）登记全部条目，`stable_id` 作为唯一机器键（目录名可带人类可读标题后缀，工具按 `stable_id` 解析）。DOI、题名+年份+作者主键用于去重；**同一研究的预印本、会议版、期刊版放进同一个条目的 `versions` 列表，不拆成多条独立文献**——否则同一个结论的三个版本会被误算成“三篇独立文献支持”（伪重复）。
- **每条目文件契约**（模板见 `base-template/literature/README.md`）：
  - `source.pdf`（或网页/源码真实格式）：合法获得的原件，记录来源与 `acquisition` 信息；
  - `fulltext.md`：带 PDF 物理页锚点（如 `<!-- PDF physical page 4 -->`）的可读全文，图片落 `assets/`；
  - `conversion.json`：转换回执（源文件 SHA-256、转换工具与版本参数、页数审计、缺陷标记）；
  - `notes.md`：**只有真实阅读过的条目才存在**；未读条目不预填“种子结论”（空表也如实标 0 条，不编造填充）；
  - 派生导航（BibTeX、分类 README）由脚本从 `catalog.json` 生成，不手改第二份题录。
- **阅读与回查纪律**：格式转换工具（如 PDF 解析器）报告“转换成功”只说明机械流程完成，**不证明公式符号、上下标、表格行列和图注没有错位**。写入 `PLAN.md`、冻结实验、正文引用或主张首创前，必须连续阅读全文 Markdown，关键公式、数值与图表回查原页（按物理页码渲染原页图核对）。复用同一版本已核验的全文，不重复转换。

#### 3.2 与 D8 缺文暂停的闭环

`research-topic` 的 D8 定义“缺必需全文怎么办”，基座负责“放到哪、补到哪、怎么通知”：

1. **合并缺件一次简报**：本轮所有阻塞性缺件合并成一张清单（题名、所缺版本或附件、已知 DOI/官方链接、统一补交目录的完整路径），不逐篇零散打断用户。
2. **暂停并收齐在途**：暂停依赖该全文的精读/研究线，已发出的在途请求如实收齐并标记暂停原因；保留断点，不截断报告冒充完整结论。
3. **补交后核验再续跑**：用户把文件放入约定补交位置并通知后，核对版本、哈希/页数、入库并转换核验，再继续精读。**只有用户明确放行时**才在指定范围带局限推进，并记录“哪部分结论尚未核对原文”。
4. **状态口径一致**：D8 的暂停状态按**当前证据需要**复核——旧任务曾缺某文献，不等于当前新问题仍缺它；由主持者按本任务实际依赖判断，不机械把历史 D8 永远挂住，也不因历史放行而自动解除新任务的必需缺件。

#### 3.3 中性供件：给独立研究路“干净弹药”

在多模型独立研究或匿名互审中，如果只给每个模型你自己写的摘要或阅读笔记，它们只是围着你的观点打转。基座文献库应提供一个**中性导出接口**（脚本或受控导出流程）：

| 供件包内允许包含 | 供件包内禁止包含 |
|---|---|
| 原始 PDF/原件（或经许可的附件页图） | `notes.md`、个人阅读笔记、文献摘要改写 |
| 同一版本的 `fulltext.md` 及必要 `assets/` 图片 | `catalog.json` 中的阅读状态、`reading` 字段、`claims` 表 |
| **中性 manifest**：仅含条目标识、版本标签、标题（如标题本身不泄主持方立场）、文件相对名、页数、SHA-256 | 高亮批注、书签备注、你对该文的可信度评价或“正/反方”标注 |
| 本场共享的共同规范与方法目录（同一版本） | 其他参与方名单、模型身份映射、历史场次问答、私有目录结构 |

操作边界：
- 导出目录放在本场的获准目录中（不在中央库目录里直接建共享子目录，避免污染中央库结构）；导出本身**不修改中央题录、不处理其他待办**。
- 单篇可支持只导出指定物理页图（用于核对公式或图表而不附带多余上下文，或反之减少材料体积）。
- **版权与订阅许可优先**：机构订阅下载的 PDF 往往限制二次分发。向外部云端模型客户端供件前，核实许可与当轮用户授权；未发表手稿、受保密约束的数据必须单独授权。拿不到可分享版本时，受邀者指出缺口、由主持者按授权回查或报告局限，**不偷换为未核实的转述**。

### 机制 4：三层记忆/记录分离 + 研究记忆盲审隔离

很多 AI 科研 workspace 把“聊天记录”“项目进度”和“灵感笔记”混在一个 `memory.md` 里，结果不是越积越乱，就是盲审模型读到了作者此前的全部推理倾向。建议严格分三层：

| 层 | 存什么 | 不存什么 | 读写时机 |
|---|---|---|---|
| ① 对话原文归档 | 可见对话原文、时间与会话标识（可用宿主 hooks 自动落盘） | 改写后的“结论摘要” | 只追加、只读追溯；用于核对“用户当时到底怎么说的” |
| ② 项目文档层 | 各项目 `README.md`（问题与事实入口）、`PLAN.md`（已采纳设计、理由与验收）、`TASKS.md`（当前状态、阻碍、证据与下一步） | 未采纳的脑暴、未验证猜想 | 采纳设计时改 `PLAN`；状态变化只更新负责的 `TASKS`；跨项目引用不复制 |
| ③ 研究记忆库（可选） | 发散洞见、搁置假设、关键分歧、重要负结果、未立项问题、跨会话**线索游标**（`_threads/INDEX.md` 类索引） | 代码、原始数据、长日志（只存相对路径指针）；常规进度流水账 | 主持会话产生新洞见时增量写；新会话先读游标再定点读节点，不整库倾倒 |

配套纪律（模板见 `base-template/memory/`）：

- **长会话与压缩后接续**：接手、换窗或上下文自动压缩后，先核用户当前问题与最新修正，再查所属 `TASKS.md` 与缺口依据。摘要和旧记录可能源自同一次表述，表面一致也会漏掉后来的口头修正；口径不明且影响下一步决策时，定点回查本场用户原话。历史委托、引用附件或他方模型意见不扩大授权、不解除暂停。
- **Vault 最小纪律**：无变化零写入；单轮捕获不超过 3 个高价值节点；建节点前按标题/别名/标签去重（命中更新原节点）；召回简报设预算（如 ≤15 条、约 ≤2000 字）；负结果与死胡同与正结果同等记录并打标签。用户说“记一下”时立即捕获，纯例行问答不记。
- **硬隔离红线**：**受邀独立研究、匿名互审、盲审和被测系统会话一律不读也不写研究记忆库**；纯只读审阅或未获写盘授权时不写。这是 `project-agents/AGENTS.md`“先辨角色”与记忆库协议交汇处的执行保证——可以在目录权限或会话工作目录上物理隔开，或至少把禁读写入本路首答任务书并检查工具事件。
- **可直接替换的外部工具**：研究记忆库是接口不是强制软件。你可以用本目录模板自建 Markdown Vault，也可以接入公开项目 [`dialogue-trace`](https://github.com/let778750-cpu/dialogue-trace)（面向 Codex 的跨任务科研工作流记忆与可选 Obsidian 时间线，MIT 许可；其当前 preview 版本明确标注仅支持 Codex on Windows，以该仓库 README 为准）。

### 机制 5：领域确定性执行框架——LLM 提案，程序提交

如果你研究的是任务规划、调度、控制、仿真、优化或任何有明确约束的系统，基座里通常还有一套**领域软件框架/求解器**。这里要和 `research-max` 的方法关卡分工清楚：

- **`research-max` 管“研究过程是否诚实合规”**：协议是否冻结、数据划分是否隔离、对照是否公平、负结果是否保留、结论证据锚点是否齐全（`research-execution` G0–G9 与统计评价规则）。
- **领域确定性框架管“系统状态是否被合法改变”**：模型提案要变成系统状态，必须穿过确定性的验证器与事务提交边界。

提炼出的通用工程契约：

1. **三层职责与四类分工**：把“建模/方案提案”“候选求解/算法选择”“验证与失败诊断”视为业务职责，**不等于固定三次 LLM 调用**；简单任务已知规则可解就直接进算法，不强行走 LLM。
2. **三条必须接通的链**：
   - 任务自然语言 → **可消费的问题模型**（明确输入来源、单位/坐标系/时空基准、决策变量、目标、约束、未知项，用类型契约校验）；
   - 问题模型 → **工作声明与工具调用图**（记录为何调用某角色或工具、依赖与屏障关系，独立工具可并行，必要结果构成屏障）；
   - 结构化诊断 → **有界方法修订**（把失败分成“数据缺失 / 约束不可行 / 算法失败 / 预算不足”，再决定补数据、改模型、换算法还是停预算；**不是把一段报错文本反复丢回同一个模型**）。
3. **LLM 无直接写权**：被测系统或执行框架中的 LLM **无权直接写入状态库、计划表或执行记录**；它只能提交**完整候选对象**，由确定性验证器校验全部硬约束，校验通过后由事务存储提交并生成回执（提交未知时按回执/查询对账，不靠重试瞎猜）。
4. **新算法研发与在线运行分开**：确需 LLM 生成新算法代码时，走“独立验证 → 基线对比 → 审核 → 注册为受管工具”的离线研发链；未接通这条链时，如实写“未实现”，不通过新建目录宣称具备能力。
5. **默认 offline/fake + 三层举证分开**：日常工程回归默认用 fake 模型与合成小案例，不消耗 API、不需要 GPU；**工程测试通过、真实模型实际运行成功、物理/科学指标有效**是三件事，分别举证。多智能体方案要和同等数据、工具、预算、信息与并行条件下的经典自适应工作流、单 Agent 公平比较——多 Agent 的额外价值必须来自更好的建模、方法选择或诊断，不能把单 Agent 也能做的拆分与并行冒充为优势。
6. **代码与契约单一源**：领域模型、单位与约束放在领域适配器和数值后端里，通用协作控制器不硬编码具体领域公式；配置由代码契约派生（配 `--check` 防漂移），不靠手改多份 JSON/YAML 保持一致。

### 机制 6：投稿与评审经验库——按需查反例，不把个案变教条

`research-execution` 的归档与复用规则允许按需查阅外部投稿/审稿经验。基座（或其外部私有目录）可以为这类经验库提供组织模板（见 `base-template/experience/`）：

- **按问题查，不按情绪查**：当遇到“把局部成功率推成全程成功”“整套方案对比做了但不知道哪个部件起效”“评分指标一改排名就翻转”“审稿人意见互相矛盾”等具体问题时，按问题索引表去找**对照案例**——既查因这条意见被拒的稿子，也查出现同样问题却获接收的稿子，避免只搜支持自己判断的例子（幸存者偏差）。
- **决定状态分开记**：编辑初筛拒稿、外审后拒稿、作者主动撤稿、拒稿后重投、正式录用、校样、正式发表、发表后更正/撤稿是不同事件；个人评分、作者回复与正式决定分别记录，缺哪项就写“未知”。
- **同源去重**：同一篇稿的多位审稿人、多轮版本和多次重投先标记**同源关系**，不把同一案例的五份意见当成五个独立统计证据。
- **三级证据分级与可撤销**：
  - `案例线索`：单例或未经核实的解释，只能留作提醒；
  - `条件性提醒`：单例中可独立验证、且已写明适用条件和反例的风险；
  - `通用方法`：有多项独立证据和不同情境检验支撑，且**可写明反例收窄条件**后才考虑进入方法层（即便如此，正式修改 `research-max` 规则仍须走仓库维护规程与 `SOURCES.md` 审计）。
- **三条不越界**：案例不能替代文献查证、不能解除 D8 暂停、不能进入被测系统充当标准答案；不用非随机案例库估算期刊真实录用率；他人未公开的评审意见与稿件受保密和版权约束，只在许可范围内本机保存和阅读，放进公开仓库或发给外部模型前必须单独核实授权。

---

## 四、从零搭出自己的基座：6 步清单

以下以 `<research-max路径>` 为本仓库在本机的绝对路径，`<基座根>` 为你新建的私有基座目录（请用你自己的路径替换占位符；目录名 `projects/`、`literature/` 等可换成中文名，改后同步根 `README.md` 的目录地图即可）。

### 方式 A：Windows PowerShell

```powershell
# 1. 建私有基座目录（不要放进 research-max 仓库内部）
$repo = '<research-max路径>'
$base = '<基座根>'
New-Item -ItemType Directory -Force -Path $base | Out-Null

# 2. 复制薄共同规范与基座 README 模板（不覆盖已有文件：已存在时请先比较合并）
if (-not (Test-Path "$base\AGENTS.md")) { Copy-Item "$repo\project-agents\AGENTS.md" "$base\AGENTS.md" }
if (-not (Test-Path "$base\README.md")) { Copy-Item "$repo\base-template\workspace-README.template.md" "$base\README.md" }

# 3. 复制基座目录骨架与客户端入口模板
Copy-Item "$repo\base-template\projects" "$base\projects" -Recurse -ErrorAction SilentlyContinue
Copy-Item "$repo\base-template\literature" "$base\literature" -Recurse -ErrorAction SilentlyContinue
# 可选：研究记忆与投稿经验库
Copy-Item "$repo\base-template\memory" "$base\memory" -Recurse -ErrorAction SilentlyContinue
Copy-Item "$repo\base-template\experience" "$base\experience" -Recurse -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path "$base\.claude" | Out-Null
if (-not (Test-Path "$base\.claude\CLAUDE.md")) { Copy-Item "$repo\base-template\.claude\CLAUDE.md" "$base\.claude\CLAUDE.md" }
if (-not (Test-Path "$base\GEMINI.md")) { Copy-Item "$repo\base-template\GEMINI.md" "$base\GEMINI.md" }

# 4. 先只读检查挂载状态，再创建 junction（无需管理员权限）
python "$repo\base-template\link_skills.py" --root $base --check
python "$repo\base-template\link_skills.py" --root $base
python "$repo\base-template\link_skills.py" --root $base --check

# 5. 编辑 $base\README.md 与各子目录 README 中的 <尖括号占位符>
```

### 方式 B：macOS / Linux（bash）

```bash
repo='<research-max路径>'
base='<基座根>'
mkdir -p "$base/.claude"

[ -f "$base/AGENTS.md" ] || cp "$repo/project-agents/AGENTS.md" "$base/AGENTS.md"
[ -f "$base/README.md" ] || cp "$repo/base-template/workspace-README.template.md" "$base/README.md"
cp -rn "$repo/base-template/projects" "$base/"
cp -rn "$repo/base-template/literature" "$base/"
cp -rn "$repo/base-template/memory" "$base/"        # 可选
cp -rn "$repo/base-template/experience" "$base/"    # 可选
[ -f "$base/.claude/CLAUDE.md" ] || cp "$repo/base-template/.claude/CLAUDE.md" "$base/.claude/CLAUDE.md"
[ -f "$base/GEMINI.md" ] || cp "$repo/base-template/GEMINI.md" "$base/GEMINI.md"

# 6. 先检查后挂载（符号链接）
python3 "$repo/base-template/link_skills.py" --root "$base" --check || true
python3 "$repo/base-template/link_skills.py" --root "$base"
python3 "$repo/base-template/link_skills.py" --root "$base" --check
```

挂载完成后：
- 把 `AGENTS.md` 视作本机薄规范——上游 `research-max` 的 `project-agents/AGENTS.md` 更新时，先看差异再决定是否同步（本机若加了基座专属条款，手工合并，保留授权与暂停红线）。
- 用 junction/symlink 挂载后，在 `research-max` 里 `git pull` 更新技能正文会立即反映到基座各客户端；若使用 `--copy`，更新源码后需重新执行 `--copy` 同步（注意先卸载或确认目标为本工具管理的副本）。

---

## 五、公开生态四件套：怎么串成一条完整科研工作流

下面四个公开仓库各自独立安装、许可证不同，可以按需挑选，互不强制：

| 公开项目 | 许可证 | 解决哪一段 | 与本基座的组合位置 |
|---|---|---|---|
| [**research-max**](https://github.com/let778750-cpu/research-max) | MIT（`ai_tone_detect.py` / `ai_tone_report.py` 为 CC BY-NC 4.0，见 `NOTICE`） | 七项科研规程、离线机械检查、多模型隔离研究与互审保管 | 层 1 方法库（本仓库） |
| [**transfer-plus**](https://github.com/let778750-cpu/transfer-plus) | AGPL-3.0 | Zotero 论文中文对照阅读：BabelDOC 本地排版，数学公式矢量保留，论文文件不出本机；翻译后端可接任意 OpenAI 兼容接口 | 放在层 4 文献阅读侧：读原文理解后，原件仍入中央文献库按 `research-topic` D8/精读规范核验 |
| [**dialogue-trace**](https://github.com/let778750-cpu/dialogue-trace) | MIT | 面向 Codex 的科研记忆：按研究问题串联不同任务里的讨论、保留原始消息与证据、可选 Obsidian 时间线 | 可替代或作为层 4 的研究记忆层（当前 preview 仅支持 Codex on Windows；接入时仍遵守受邀/盲审会话禁读规则） |
| [**autofigure**](https://github.com/let778750-cpu/autofigure) | MIT | 把论文插图 PNG 重建为原生可编辑 PowerPoint（文字与公式可再编辑），并用哈希、对象绑定与指标审计质量 | 接在 `report-writing`（答辩/组会 PPT）之后：先按 `figure-craft` 出图或从论文定稿图出发，再重建为可编辑 PPT 图形 |

**一条典型组合链路**：

1. **读原文**（`transfer-plus` 本地双语对照辅助理解）→ 原件与全文入库（`literature/` 契约，`catalog.json` 记版本，`fulltext.md` 页锚点，`research-topic` D8 管缺件）。
2. **定问题与查新**（`research-topic` 最近邻反证与全文精读）→ 采纳的课题写入某项目 `PLAN.md`，未立项的灵感先留在研究记忆层。
3. **实验设计与冻结**（`research-execution` G0–G9、`research_infra.py` 离线任务/快照工具）→ 若基座有领域确定性框架，模型提案经确定性验证与事务提交进入系统，负结果和失败账照常保留。
4. **跨模型关键把关**（`integrations` 多模型独立研究与匿名互审，或单模块跨 Harness 桥接）→ 用**中性供件包**给各独立路供原文，主持者先封存自己的判断，收齐后交换完整匿名报告；归档复算后才向研究者汇报。
5. **成文、配图、汇报与交付**（`paper-writing` 起草与成稿审计 → `figure-craft` 出期刊图与灰度自检 → `report-writing` 写答辩 PPT 与讲稿，可配 `autofigure` 做可编辑重建 → `turn-report` 写结论先行、带证据锚点的正式交付，交付前跑对应离线 lint）。

---

## 六、常见误用与正确做法

| 误用 | 为什么出问题 | 正确做法 |
|---|---|---|
| 把研究记忆库或历史对话直接开放给受邀“独立”模型 | 它还没开始想就被主持方的偏好、旧结论锚定，失去独立价值 | 受邀会话只给本场中性任务书 + 获准原件 + 方法目录；物理隔开工作目录与禁读规则双保险 |
| 给受邀模型发你自己的 `notes.md` 或“这篇论文证明 XX”摘要 | 你代替它完成了文献筛选与结论判断，它只是在复述你 | 用中性供件导出原件、同版 `fulltext.md` 和纯元数据 manifest |
| 认为目录 junction / 独立临时目录 = 安全沙箱 | 进程若有系统读权限仍能扫到其他路文件或私有库 | 敏感场景验证真实沙箱边界；只把本路可读材料放在其可读范围内 |
| 同一篇论文的 arXiv 版、会议版、期刊版算作 3 篇独立支持文献 | 同源结果被当成多源独立印证 | 按 `stable_id` 归并多版本，引用与证据计数按一个研究处理 |
| 转 Markdown 成功就跳过原 PDF 核对公式和表格 | 上下标、分式、表格行列错位会直接改变科学含义 | 全文连续阅读 + 关键处按物理页回查原页图，回执只记实际读到的范围 |
| 缺必需全文时让模型“先根据摘要和常识写一版” | 摘要不足以支撑机制细节，容易写成未核实断言 | 触发 D8：合并缺件短报、标明统一补交目录并暂停本线；除非用户明确放行并写明局限 |
| 把 LLM 返回的 JSON 直接写进执行框架状态库 | 漏约束、非法状态或幻觉工具名会污染系统状态 | 完整候选经确定性验证器和事务提交，LLM 无直接写权限 |
| 遇到单次拒稿就把某条“经验”写死进通用规则 | 单案例存在领域与审稿人偶然性，容易过度防御 | 先记 `案例线索`；核实适用条件与反例后再按三级分级考虑升格 |

---

## 相关入口

- 单项目薄规范模板与接入说明：[`project-agents/`](../project-agents/README.md)
- 基座空白模板与挂载脚本：[`base-template/`](../base-template/README.md)
- 独立研究与匿名互审程序说明：[`integrations/独立研究.md`](../integrations/独立研究.md)
- 跨端实验桥接与比较边界：[`integrations/README.md`](../integrations/README.md)
- 规则来源、适用边界与反例：[`SOURCES.md`](../SOURCES.md)
