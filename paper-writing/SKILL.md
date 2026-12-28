---
name: paper-writing
description: 撰写、修订或核验论文、学位论文、开题正文，选刊与投稿修回。答辩演示用 report-writing。 Also for academic paper writing, revision, rebuttal, de-AI-tone review, and thesis proposals; use report-writing for slides or oral defense.
license: "MIT (scripts/ai_tone_detect.py and scripts/ai_tone_report.py under CC BY-NC 4.0; see NOTICE)"
---

# 论文与学位材料

核对稿件、模板、主张与证据。局部修改只查受影响部分。主张、数据或方法变化须回查原件并同步摘要、图表和结论。句式与长度信号供复核，不按配额改写。

## 按写作阶段选读

1. **起草或重构**　按[章节职责 W1—W8](references/论文组织与语言规范.md)与[正向起草 WC1—WC8](references/正向起草与句段工法.md)梳理问题、证据和论证顺序。可用[问题与段落蓝图](templates/起草前问题因果链与段落蓝图.md)或已有等价提纲。起草诊断用 `scripts/prose_audit.py`，此阶段不加载成稿审计。
2. **成稿审计**　内容冻结后才按 W9、W10 和[成稿语义判据](references/成稿去AI味检测与语义判据.md)检查。`scripts/ai_tone_detect.py` 与 `ai_tone_report.py` 的候选须结合语义复核，按[报告模板](templates/成稿去AI味检测报告模板.md)区分问题与误报。修订保留事实、数值、条件、原意和引文。
3. **终稿交付**　按[稿件与图表审查单](templates/稿件与图表审查单.md)核对实际交付物。`scripts/writing_lint.py` 的 `parity`、`rhythm`、`layout` 分别检查改写前后的数字与引文、节奏和可测版式。核心结果回查原始数据与比较方向，配对二元指标可用 [rates](templates/稿件与图表审查单.md#逐例核对) 复算。警告人工复查，适用检查失败须处理后再交付。F6 要逐页看最终 PDF，F7 用文本坐标核对可测问题，互不替代。

## 专项方法

- [公式与引用 M1—M4](references/公式与引用规范.md)核验变量、单位、推导与原文。新增研究想法和文献查证按 research-topic，不能用润色掩盖缺证、失败或未完成的实验。
- [图表、图源与出版版式 F1—F7](references/科研图表与模板验收.md)管理科学表达和最终稿验收。制作交给 figure-craft。结果图从核验数据确定性生成，概念图记录实际来源。
- [附录 A1—A7](references/附录与补充材料规范.md)与[正文分工](templates/正文与附录规划模板.md)。正文保留足以评价结论的条件。
- [选刊、投稿与修回](references/投稿与修回.md)与[审稿意见路线图](templates/审稿意见路线图.md)。未解决意见保持可见，提交须明确授权。
- research-execution《归档与复用》提供可选的投稿经验与评审争议索引。
- 需要学习表达时用[范文拆解卡](templates/范文拆解与句式学习卡.md)。[偏好示例](references/偏好表示例.md)不覆盖投稿要求或当前用户选择。
