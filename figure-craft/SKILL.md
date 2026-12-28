---
name: figure-craft
description: 制作或核查科研数据图、专用图、示意图与架构图。单纯讨论结果或解释概念无需制图。 Also for publication figures, matplotlib journal styles, error and distribution plots, multi-panel layouts, diagrams, and figure lint; skip pure discussion.
license: MIT
---

# 科研图件

先定读者、判读任务与刊印尺寸。混合图逐面板核对证据，按需用[图件契约卡](templates/图件契约卡.md)。表达任务或投稿要求改变时查[适用图例](references/多面板、配色与刊印版式.md#按需找图)。重要概念图和双端原生位图比较见[独立出稿与选图](references/示意图与架构图.md#独立出稿与选图)。

| 任务 | 方法 |
|---|---|
| 从结果数据确定图型 | [FIG1—3 契约与选择](references/图件契约与图型决策.md)，[FIG4—6 误差、分布与诊断](references/误差、不确定性与分布表达.md) |
| 多面板、颜色、字体与刊印尺寸 | [FIG7—9 刊印版式](references/多面板、配色与刊印版式.md)，[预设和字体](references/期刊与学位论文版式预设.md) |
| 导出、图注与复核 | [FIG10—11 导出与自检](references/导出、自检与图注.md)，[反模式](references/反模式清单.md) |
| 收敛、比较、排程或轨迹 | [FIG12 领域图型](references/领域图型.md)及[可运行配方](templates/recipes/) |
| 原理、流程、架构与机制 | [FIG13—14 关系设计与审读](references/示意图与架构图.md)，无需填写无关的统计字段 |

数据图从冻结或独立核实的输入确定性绘制。缺数据只给设计，不用合成数据或生图工具补结果。论文图源与论证按 paper-writing 的 F1—F7，非论文图按交付用途检查。

按媒介使用 [figure_lint](scripts/figure_lint.py)、[布局](scripts/layout_audit.py)、[配色](scripts/palette_audit.py) 检查。以真实输出在目标尺寸和必要的灰度条件下审读。保留可编辑源、关键参数、输入版本、导出件与未验证项。
