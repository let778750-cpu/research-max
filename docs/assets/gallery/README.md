# 离线示例图库（合成数据，非真实实验结果）

本目录全部由 `python scripts/build_gallery.py` 使用 `figure-craft/templates/recipes/` 自带配方离线生成。
**所有数据均为配方内固定随机种子生成的合成示例数据（非真实实验结果）**，每个 `.manifest.json` 记录了生成参数、依赖版本与逐文件 SHA-256，且与目录内副本逐字节匹配。`script.path` 已规范为仓库相对路径以便跨机器阅读。

## 1. 主画廊（Nature 单栏预设，6/6 同时通过 `layout_audit` 与 `figure_lint`）

汇总报告：[`reports/figure_lint-main.txt`](reports/figure_lint-main.txt)（exit 0）· 样式一致性检查：[`reports/figstyle-check-styles.txt`](reports/figstyle-check-styles.txt)

| 配方 | 图型与表达要点（引自配方 docstring） | 产物与核验 |
|---|---|---|
| `convergence` | 多次独立运行的中位数 + 中位数的 95% bootstrap 区间；对数纵轴，线型与标记冗余编码，不画单次最好运行。 | [`preview`](convergence.preview.png) · [`灰度`](convergence.gray.png) · [`PDF`](convergence.pdf) · [`SVG`](convergence.svg) · [`manifest`](convergence.manifest.json) |
| `group_comparison` | 逐点显示原始观测，叠加均值与 95% bootstrap 区间；不用均值柱状图掩盖分布。 | [`preview`](group_comparison.preview.png) · [`灰度`](group_comparison.gray.png) · [`PDF`](group_comparison.pdf) · [`SVG`](group_comparison.svg) · [`manifest`](group_comparison.manifest.json) |
| `response_band` | 中位数线 + 50% / 80% / 95% 嵌套区间（Wilke 分级带），区间定义写进图例与图注。 | [`preview`](response_band.preview.png) · [`灰度`](response_band.gray.png) · [`PDF`](response_band.pdf) · [`SVG`](response_band.svg) · [`manifest`](response_band.manifest.json) |
| `cd_diagram` | N 个数据集上 k 个方法的平均秩，Friedman 检验后按 Nemenyi CD 连接无显著差异的方法组。 | [`preview`](cd_diagram.preview.png) · [`灰度`](cd_diagram.gray.png) · [`PDF`](cd_diagram.pdf) · [`SVG`](cd_diagram.svg) · [`manifest`](cd_diagram.manifest.json) |
| `gantt` | 每行一个资源；斜线框为可用窗口，实心块为已排任务，交叉线为同资源冲突段；时间轴统一 UTC 并注明历元。 | [`preview`](gantt.preview.png) · [`灰度`](gantt.gray.png) · [`PDF`](gantt.pdf) · [`SVG`](gantt.svg) · [`manifest`](gantt.manifest.json) |
| `paired` | (a) 同一单位前后连线；(b) 差值分布与差值均值的 95% bootstrap 区间，零线为无差异。 | [`preview`](paired.preview.png) · [`灰度`](paired.gray.png) · [`PDF`](paired.pdf) · [`SVG`](paired.svg) · [`manifest`](paired.manifest.json) |

## 2. 同一配方的期刊预设差异（全部通过对应预设 `figure_lint`）

主画廊同款的 Nature 版见上表 `convergence` 行。

| 预设 profile | 栏宽 / 语言 | 产物与核验 |
|---|---|---|
| `ieee` | `single` / `en` | [`preview`](presets/ieee/convergence.preview.png) · [`PDF`](presets/ieee/convergence.pdf) · [`SVG`](presets/ieee/convergence.svg) · [`figure_lint`](presets/ieee/figure_lint.txt) |
| `cn-journal` | `single` / `zh` | [`preview`](presets/cn-journal/convergence.preview.png) · [`PDF`](presets/cn-journal/convergence.pdf) · [`SVG`](presets/cn-journal/convergence.svg) · [`figure_lint`](presets/cn-journal/figure_lint.txt) |

## 3. 自检器抓到的真实拦截反例

见 [`audit-cases/README.md`](audit-cases/README.md)：包含 PDF 内数学上下标缩至 4.90 pt 被 `figure_lint` 拦截的真实报告，以及双栏配方误设单栏触发画布出界失败的真实报告。均不作为推荐图件展示。
