---
name: turn-report
description: 交付正式研究结论、重要变更、复杂交接或失败复盘。进度查询与开放讨论直接答复。 Also for evidence-anchored final reports, handoffs, decision summaries, and failure postmortems; skip casual status updates.
license: MIT
---

# 正式结论与交付说明

说明判断、证据和适用范围。披露关键限制、失败、原分母及版本。缺必需文献只按 `research-topic` D8 短报等待。涉及协作时说明实际参与者、决定性分歧、认识变化与尚未复核的影响；有原件直接链接。

- T1—T3、T6　[判断与证据的组织](references/结论优先汇报结构.md)。按任务需要决定篇幅和次序，只有真实下一步才列行动。
- T4、T5、TD1—TD7　[证据强度与防御性表达](references/过度防御表述诊断与改写.md)。区分事实、推断和假设，删套话时保留影响判断的条件。
- T7、TD8　[缩写和术语](references/缩写与术语首现规范.md)。按读者解释必要缩写，不编造全称。

复杂交付可选[自检卡](templates/汇报自检卡.md)。仅需机械审查 TR1—TR7 时用 `python scripts/reply_lint.py --file <草稿>`，退出码 0、1、2 对应通过、警告、失败。结合原文处理命中和误报。论文与报告分别按 paper-writing、report-writing，不重复审查。
