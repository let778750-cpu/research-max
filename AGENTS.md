# research-max 维护约定

- 本仓库维护七个自包含科研技能、project-agents 项目模板、base-template 基座接入模板（文档与挂载脚本，非第八项技能）和 integrations 可选组件。技能用途见 README。本页只约束方法库维护。
- 每条规则在所属技能的 references/ 内单一维护；技能间共享的模板与脚本只随一个技能分发，消费方按名提及（技能名 + 文件名纯文本）。`report-writing` 无自有脚本，写作机械自检按名使用 `paper-writing` 的 `scripts/writing_lint.py`，去 AI 味检测按名使用 `paper-writing` 的 `scripts/ai_tone_detect.py`。
- 技能内的相对链接（含 `../`）不得越出该技能目录；禁止跨技能 markdown 链接；不得出现私有绝对路径。顶层 README、README.en.md、SOURCES、CHANGELOG 与 examples/、docs/、base-template/、LICENSES/ 是跨技能链接和仓库级说明的例外（复制到外部基座使用的模板文件中的跨文件位置用反引号或占位符表示，不引用基座私有路径）；integrations 文档按名提及 research-execution 的文件。
- 改规则前核对 [SOURCES.md](SOURCES.md)，同步维护来源、理由、适用边界与反例。新增经验先核实依据和反例。迁移史、实施验证、测试计数和哈希只记入 [CHANGELOG.md](CHANGELOG.md)。
- 技能正文保持领域中性；有教学价值的领域例子（航空航天、观测调度等）只放 [examples/领域示例.md](examples/领域示例.md)，按技能分节并标“示例”。figure-craft 的领域图型配方属于技能本身，不受此限。
- 模板保持空白（待填/null）；示例必须标注“示例”；不携带任何来源项目的模型、题名、预算、样本量与验收状态（通用反例清单见 SOURCES.md）。
- 规则编号前缀在仓库内唯一（各技能 SKILL.md 规则地图为准）；新增前缀先做撞号扫描。
- 各技能内工具脚本只用本地文件，不联网、不调用模型、不付费；机械通过不代表实质审查通过。
- 验证与改动相称。文档查内容与链接，判断规则查受影响的适用与不适用情境，工具查相关正反例。需要实测且获准时再做独立模型评测。
- 交付前清除本轮产生的临时备份、脚本、预览和日志，包括库外临时副本。保留正式产物和必要证据，核对受影响的引用。
