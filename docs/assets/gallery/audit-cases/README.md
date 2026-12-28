# 自检器抓到的真实拦截案例（反例演示，非推荐图件）

这些文件由 `scripts/build_gallery.py` 离线真实生成，用来证明 `figure-craft` 的两层检查**会拦截真实问题**，不是摆设。
完整可复现命令见各子目录中的 `layout_audit.txt` / `figure_lint.txt`。

## 案例 1：出图版面自检通过，但导出 PDF 后被 `figure_lint` 拦下字号不足

- 目录：`pareto-min-font/`（Nature 单栏预设，下限 5 pt）
- 出图时 `layout_audit` 结果（exit 0）：未发现可机械判定的版面问题。
- 导出 PDF 后 `figure_lint` 结果（exit 2）：
  > 最小字号：最小值约 4.90 pt，低于下限 5 pt（结论：未通过，按规则不得交付）
- **原因**：差异来自数学模式（mathtext）里的上下标。`layout_audit` 在内存中读取 matplotlib `Text` 对象基准字号（本图 7 pt），而 `10²` 上标或公式下标经 mathtext 缩放后，在 PDF 里实际排印只有约 `7 × 0.7 = 4.9 pt`。
- **教训**：`layout_audit`（版面几何/内存层）与 `figure_lint`（导出 PDF/SVG 真实排印层）**互补，不能互相替代**；投稿前必须对最终导出文件跑 `figure_lint`。

## 案例 2：把默认双栏配方强行放进单栏，版面自检当场拦下出界裁切

- 错误用法目录：`residual-diagnostics-single-wrong/`（`--width single`）
  - `layout_audit` exit **2**：`[失败] 出界裁切：「Standardized residual」 越出画布`
- 配方设计的正确栏宽目录：`residual-diagnostics-double-correct/`（`--width double`，即脚本 `default_width`）
  - `layout_audit` exit **0**：未发现可机械判定的版面问题。
- **教训**：图件契约先定目标刊印栏宽，再按该尺寸排版；换栏宽后版面几何改变，必须重新做版面自检，不能缩放旧图了事。
