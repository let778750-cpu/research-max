# research-max：科研全流程技能集合

七个自包含技能，供研究者与其 AI 助手在科研各环节按需加载。每项技能的专业方法在自身目录维护，可以独立分发。搭配使用的工具与方法按名称查找，完整组合可使用整仓。

| 技能 | 解决什么问题 | 入口 |
|---|---|---|
| research-topic | 选题与调研：从未知出发展开或聚焦问题，做最近邻反证、深度检索与文献综合、单篇精读与核验 | [SKILL.md](research-topic/SKILL.md) |
| research-execution | 研究执行：流程关卡、数据准入、计划拆分与模块状态、实验层次与冻结、统计分析、归档复用；含项目初始化与检查工具 | [SKILL.md](research-execution/SKILL.md) |
| paper-writing | 论文与学位开题写作全链路：期刊会议论文、学位论文与开题报告逐章写法、声明式原理与反工程说明书、公式与引用、图表与附录、投稿修回、去 AI 味 | [SKILL.md](paper-writing/SKILL.md) |
| figure-craft | 科研图件：数据图（契约、选型、误差与分布、多面板、配色、期刊版式、导出与自检）、领域图型（收敛、Pareto、性能剖面、临界差、甘特、轨迹）、示意图与架构图、LaTeX 字体与版式选择；含样式、配方与离线检查工具 | [SKILL.md](figure-craft/SKILL.md) |
| report-writing | 非期刊投稿文体：进展与交流报告、工作记录、评审意见、开题/学位答辩与学术汇报演示文稿（PPT 与逐页讲稿） | [SKILL.md](report-writing/SKILL.md) |
| turn-report | 正式结论与交付：先给判断与可用性，结论带证据锚点，边界集中交代，措辞随证据强度，缩写首现给全称；含机械自检 | [SKILL.md](turn-report/SKILL.md) |
| effort-guard | 资源取舍、重复失败诊断与探索保护，低成本常规工作无需填表 | [SKILL.md](effort-guard/SKILL.md) |

用法：按当前任务进入对应 SKILL.md，再按其“规则地图”只读需要的文件。新研究项目可用 research-execution 的项目骨架或 `scripts/research_infra.py init` 起步。

| 仓库级文件 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | research-max 自身的维护约定（不适用于你的项目） |
| [SOURCES.md](SOURCES.md) | 各规则的来源、适用边界与反例 |
| [CHANGELOG.md](CHANGELOG.md) | 迁移说明、实施验证记录与提交史 |
| [examples/领域示例.md](examples/领域示例.md) | 航空航天与观测调度领域的可选示例，按技能分节；正文规则保持领域中性 |
| [project-agents/](project-agents/AGENTS.md) | 项目侧 AGENTS.md 模板与接入说明 |

## 项目侧 AGENTS.md：与技能搭配

新项目可采用[通用协作规范](project-agents/AGENTS.md)。已有项目先比较差异，保留本项目的授权与断点要求，避免整份覆盖。项目 README 登记事实入口、方法库位置、研究记忆、存放与授权约定。专业操作放对应子目录规则。常驻文件不复制方法全文，[接入说明](project-agents/README.md)提供迁移检查。

- 科研诚信、授权与相关任务的原始证据核验必须遵守。先查所属任务的 D8 状态，未暂停的实质性科研想法当轮逐项查证。既定设计、验证和投稿规程按项目约定执行。
- 方法与模板按问题选取。开放探索允许重构问题，执行中按证据复核方向，无需为日常操作加载七套工作流。依赖其他技能时按名称从已登记的位置查阅，不假定客户端自动发现。
- 手工项目默认 PLAN.md 维护设计、TASKS.md 维护状态，按项目层级组织。结构化任务、检查工具和快照按需启用，工具骨架中的 project.json 不必复制到手工项目。

## 总则：规则三层

1. **科学不可妥协项**：不编造数据、引用、执行、模型身份或评审；结论与证据匹配；负结果可追溯；分母、单位与独立样本量明确；测试信息不进入开发；对照公平；数学与测量假设准确；哈希一致不等于内容正确，编译通过不等于公式正确。细节由各技能相应方法维护。
2. **用户协作偏好**：领域同行视角、具体自然表达、证据驱动修订；个人化样式的记录方式见 paper-writing 的偏好表示例，具体项目值写入项目 `submission_profile.json`。
3. **项目可配置项**：十个配置域（研究对象外推、模型与执行团队、费用与重复、引用与字数、字体版式、图件载体、PDF 生成链、引文位置、中西文间距、图中文字）由当前项目决定，未知填 null，不继承任何来源项目取值；判据表见 research-execution 协作与接续的“项目配置域”。

## 可选执行组件（仅在用户指定具体任务时启用）

| 组件 | 一句话 | 规则 | 命令与恢复 |
|---|---|---|---|
| 跨 Harness 执行 | 主持会话把指定模块派给另一 Harness 执行，返回后审核 | [跨Harness任务执行](research-execution/references/跨Harness任务执行.md) | [Claude Code 桥接](integrations/claude-code/README.md) |
| GitHub 过程记录 | 用一个总览 Issue 与模块 PR 展示推进，任务状态仍只在 Markdown | [GitHub模块记录](research-execution/references/GitHub模块记录.md) | [GitHub 记录组件](integrations/github/README.md) |

两者相互独立；离线任务工具不调用模型，桥接的真实 run 会使用已配置账户的模型额度。Zotero 中文对照组件已独立为公开项目 [transfer-plus](https://github.com/let778750-cpu/transfer-plus)。
