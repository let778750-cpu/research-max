# 许可证说明与适用范围

本仓库采用“主体 MIT + 明确列出的第三方适配脚本例外”的双许可结构。

## 1. 主体：MIT License

仓库中的七项技能规则与模板（除下方例外声明涉及的第三方权利外）、离线检查工具（`prose_audit.py`、`writing_lint.py`、`figure_lint.py`、`figstyle.py`、`layout_audit.py`、`palette_audit.py`、`reply_lint.py`、`research_infra.py` 等）、`integrations/` 跨端桥接与独立研究保管程序、`project-agents/`、`base-template/` 模板以及仓库级文档，均由 MIT License 授权（见根目录 [`LICENSE`](../LICENSE)），可用于商业与非商业用途，须保留 MIT 版权声明。

## 2. 例外：CC BY-NC 4.0（仅限两份脚本）

以下两份文件改编自 [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（作者 **shiujan**，许可证 **CC BY-NC 4.0**）：

- `paper-writing/scripts/ai_tone_detect.py`
- `paper-writing/scripts/ai_tone_report.py`

这两份文件及其衍生改编版适用 **CC BY-NC 4.0**（协议全文见 [`CC-BY-NC-4.0.txt`](CC-BY-NC-4.0.txt)），要点如下：

- **署名（BY）**：须保留作者 shiujan 与上游仓库链接的署名，并标明已做改动（文件头 docstring 与根目录 `NOTICE` 已列出改动摘要）。
- **非商业性使用（NC）**：仅限非商业用途复用或分发这两份脚本及其改编版。若需在商业产品或服务中使用去 AI 味检测能力，请只复用本仓库其余 MIT 工具（如 `prose_audit.py`、`writing_lint.py`），或自行独立实现。
- **无 SA 传染**：CC BY-NC 4.0 不含 ShareAlike（相同方式共享）条款，因此把这两份脚本与本仓库其余 MIT 代码放在一起分发，不会使其余 MIT 文件变成非商业许可；但调用方若分发包含这两份脚本的合并包，须为这两份文件单独标注其 CC BY-NC 4.0 许可并遵守 NC 限制。

逐条来源、采纳范围、排除项与反例见根目录 [`SOURCES.md`](../SOURCES.md)“成稿去AI味对标增量”条目。
