# research-max：科研全流程技能集合

七项技能可独立使用。先看当前问题，只有需要具体方法时才打开相应入口，按其中的索引选读。简单问答和日常操作可直接处理。

| 技能 | 解决什么问题 | 入口 |
|---|---|---|
| research-topic | 重构研究问题，核查最近工作与反证，精读与综合文献 | [SKILL.md](research-topic/SKILL.md) |
| research-execution | 设计实验、验证与复现，管理数据、统计、协作和研究记录 | [SKILL.md](research-execution/SKILL.md) |
| paper-writing | 撰写和修订论文、学位论文与开题报告，核对公式、引文与投稿要求 | [SKILL.md](paper-writing/SKILL.md) |
| figure-craft | 选择和制作数据图、原理图与架构图，核对误差、版式和导出 | [SKILL.md](figure-craft/SKILL.md) |
| report-writing | 撰写进展报告、评审意见，制作答辩与学术演示 | [SKILL.md](report-writing/SKILL.md) |
| turn-report | 交付正式结论、重要变更或复杂交接 | [SKILL.md](turn-report/SKILL.md) |
| effort-guard | 权衡投入，诊断重复失败，保护探索空间 | [SKILL.md](effort-guard/SKILL.md) |

跨技能材料按名称从已登记的方法库查找。新项目可选用 research-execution 的骨架或 `scripts/research_infra.py init`。

| 仓库级文件 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | research-max 自身的维护约定（不适用于你的项目） |
| [SOURCES.md](SOURCES.md) | 各规则的来源、适用边界与反例 |
| [CHANGELOG.md](CHANGELOG.md) | 迁移说明、实施验证记录与提交史 |
| [examples/领域示例.md](examples/领域示例.md) | 科研互审、图件、航空航天与观测调度的可选示例，按技能分节；正文规则保持领域中性 |
| [project-agents/](project-agents/AGENTS.md) | 项目侧 AGENTS.md 模板与接入说明 |

## 项目侧 AGENTS.md：与技能搭配

新项目可采用[通用协作规范](project-agents/AGENTS.md)。已有项目按[接入说明](project-agents/README.md)合并差异，保留本项目的授权、断点、验证和投稿要求。项目 README 登记事实入口、方法库、研究记忆和存放位置。

手工项目通常用 PLAN.md 维护设计、TASKS.md 维护进度。已有等价记录直接复用，结构化工具按需启用。

## 总则：规则三层

1. **科学规范**　主张须有相称证据。保留负结果和原分母，写明单位、独立样本和关键假设。公平对照，隔离测试数据，机械检查只证明所检项目。
2. **协作偏好**　依据证据独立判断，用同行能读懂的话解释。写作偏好见 paper-writing 的示例。
3. **项目配置**　研究对象、资源、投稿和排版等依项目确定，未知填 `null`，不继承示例取值；空白模板见 research-execution 的 `templates/项目骨架/submission_profile.json`。

## 可选执行组件（仅在用户指定具体任务时启用）

| 组件 | 一句话 | 规则 | 命令与恢复 |
|---|---|---|---|
| 独立科研讨论与限定小任务 | 分别成案、交叉质疑、核验证据，按需接入外部模型 | [接续与复核](research-execution/references/协作与接续.md#独立研究与交叉质疑) | [Antigravity 接入](integrations/antigravity/README.md) · [Codex 接入](integrations/codex/README.md) |
| 跨 Harness 执行 | 主持会话把指定模块派给另一 Harness 执行，返回后审核 | [跨Harness任务执行](research-execution/references/跨Harness任务执行.md) | [Claude Code 桥接](integrations/claude-code/README.md) |
| GitHub 过程记录 | 用一个总览 Issue 与模块 PR 展示推进，任务状态仍只在 Markdown | [GitHub模块记录](research-execution/references/GitHub模块记录.md) | [GitHub 记录组件](integrations/github/README.md) |

各组件独立授权。离线任务工具不调用模型，真实模型调用会消耗所选账户的可用额度。Zotero 中文对照组件已独立为公开项目 [transfer-plus](https://github.com/let778750-cpu/transfer-plus)。
