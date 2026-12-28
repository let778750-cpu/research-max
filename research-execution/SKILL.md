---
name: research-execution
description: 接续研究、组织跨模型讨论与交接、设计验证、做实验、分析数据或复现。只查既有结论时直接定位原始依据。 Also for experimental design, protocol freezing, data admission, reproducible execution, cross-harness delegation, and multi-model isolated review; skip simple lookups.
license: MIT
---

# 研究设计、执行与接续

接续先核所属任务的授权、版本、断点和证据。必需全文缺失时按 research-topic D8 处理。讨论只提出判别设计，获准执行后保护冻结协议，保留失败与负结果。

## 选择当前工作

| 需要 | 方法与可选记录 |
|---|---|
| 跨模型独立讨论、互审与有限执行 | [分工与留档](references/协作与接续.md#独立研究与交叉质疑)及[实际任务说明](templates/跨Harness交接.md#给另一端的短说明) |
| 接续、判断证据依赖 | [流程与关卡 G0—G9](references/流程与关卡.md)与[协作与接续](references/协作与接续.md)，必要时用[交接模板](templates/交接与修回模板.md) |
| 设计、拆分及核验 | [方案落地与任务关卡](references/方案落地与任务关卡.md)、[任务卡](templates/任务与验收.md)、[验收记录](templates/验收记录.md) |
| 数据复用、知识与评测隔离 | [数据准入与知识隔离](references/数据准入与知识隔离.md)、[数据与划分卡](templates/数据与划分卡.md) |
| 探索、异常、反证或调整设计 | [证据反馈与变更控制](references/证据反馈与变更控制.md)，必要时回到 research-topic 重构问题 |
| 实验、数值验证、复现与冻结 | [实验运行与复现](references/实验运行与复现.md)、[实验协议与冻结单](templates/实验协议与冻结单.md) |
| 统计推断、偏差与外推 | [统计评价与结果诊断](references/统计评价与结果诊断.md)、[主张与证据表](templates/主张与证据表.md) |
| 投稿经验、版本和材料 | [可选的投稿经验索引](references/归档与复用.md#投稿经验按需查阅)与[归档要求](references/归档与复用.md) |

每项已采纳的设计由所属 PLAN 解释，进度与证据由对应 TASKS 维护。沿用项目已有等价文件。正式测试后的改动遵守[变更分流](references/证据反馈与变更控制.md#正式测试后的变更分流)。工程检查、独立复核和科学验收分别判断。

## 可选工具

- 人工维护不依赖脚本。新项目可参考[项目骨架](templates/项目骨架/README.md)和[设计模板](templates/项目骨架/PLAN.md)。不要覆盖已有项目或因模板增加一套任务账。
- 机械检查适用[结构化任务格式](references/Markdown任务格式.md)。`scripts/research_infra.py` 提供 `init`、`check`、`board`、`snapshot`、`verify`，参数见各子命令 `--help`。初始化只接受不存在或完全空的目录，旧 JSON 格式仍可选。工具校验不认证科学正确性。
- 仅在用户明确指定具体任务后才可采用[跨 Harness 执行](references/跨Harness任务执行.md)与[交接单](templates/跨Harness交接.md)，或[GitHub 模块记录](references/GitHub模块记录.md)与[接入说明](templates/GitHub记录接入.md)。两项独立授权，外部看板不替代项目任务记录。
