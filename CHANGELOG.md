# CHANGELOG：research-max 过程史

本文件记录迁移、实施验证、测试计数与哈希快照等**过程史**；规则来源与边界见 [SOURCES.md](SOURCES.md)，规则正文见各技能 `references/`。过程记录只描述当时版本，不构成现行验收依据；现有回归以随附测试重新运行为准。

## 2026-12-28 仓库主页视觉与信息架构升级

- **范围说明**：本次仅升级仓库主页（`README.md`、`README.en.md`）与可复现视觉资产，面向公开访问者改善首屏可读性、视觉辨识度与快速跳转效率；**不移动 `v0.3.0` 标签、不推送历史旧标签、不打新 tag**。七项技能的 `SKILL.md` 正文与 `references/` 规则**未改**，全部 Python 离线工具源码与单元测试**未改**（测试总数仍为 10 套件 303 项；`check_docs.py` 为脚本化文档自检，不在那 10 个 unittest 套件内）。CI 工作流文件仅把 Windows 任务显示名从旧称 `9 suites + base-template` 更正为实际的 `10 suites`，运行逻辑与权限未变。
- **版式参考与 GitHub 渲染边界**：查阅了 `lobehub/lobe-chat`、`infiniflow/ragflow`、`HKUDS/LightRAG` 等公开仓库 README 排版：借鉴了参考式徽章分组的视觉秩序、`<details>`/`<kbd>` 折叠目录、`<sub>` 眉题 + 标题、`<table>` 多列卡片、`#readme-top` 与背部回到顶部锚点、语言切换胶囊徽章、统一 `for-the-badge` 徽章栏以及 GitHub 原生 `> [!NOTE]/[!TIP]/[!IMPORTANT]/[!WARNING]` 提示框。实测与规范确认 GitHub sanitizer 会剥除 `<div>` 上的 `background`/`linear-gradient`/`border-radius` 等 CSS 样式（如部分仓库用 `<div style="background:linear-gradient(...)">` 制作的横幅在 GitHub 实际不显示渐变），因此所有渐变、网格、圆角、卡片底色与光效均内嵌在自包含 SVG 内部渲染，外层只用 GitHub 支持的原生 HTML 属性（`align`、`width`、`valign`、`colspan`、`srcset`、`media` 等）。
- **视觉资产一键脚本化生成（`scripts/build_visuals.py`）**：
  - `docs/assets/banner.svg`（浅色）与新增的 `docs/assets/banner-dark.svg`（深色）双主题首屏横幅（1280×336），配右侧“证据流水线”四卡矢量插画（D8 全文核验 → G0–G9 关卡 → SHA-256 封存互审 → `accepted:false` 证据交付），在 README 中通过 `<picture><source media="(prefers-color-scheme: dark)" srcset=...>` 随系统主题自动切换；
  - 新增 `docs/assets/peer-review-flow.svg`（1280×560）：中性供件 → 独立作答封存 → 匿名原文互审 → 核对与补件 → 归档与裁定五步流程图，底部绿/黄双栏标明“保管程序负责核对什么”与“永远留给研究者判断什么”；
  - 新增 `docs/assets/before-after-reply.svg`（1280×560）：生成脚本每次运行时**真实调用** `turn-report/scripts/reply_lint.py --stdin --json` 分别跑 `turn-report/scripts/test_reply_lint.py` 中的 `HEDGED_SAMPLE` 与 `GOOD_SAMPLE`（断言退出码分别为 2 与 0），用真实 JSON 的 `stats.anchors`（0 vs 23）、`density_per_kcjk`（0.0 vs 87.8）、`TR2.hits` 条数（5 vs 0）及 `TR4` 消息解析的模板化表达种数（4 种）绘制对比卡，附真实原文摘录与规则判定消息；
  - `docs/assets/social-preview.png`（1280×640）同步刷新为同风格网格与 `accepted: false` 标签；所有新 SVG 均经本机 Chrome headless 渲染为 PNG 并逐张人工目检（期间修复了 SVG 默认 `objectBoundingBox` 渐变在零宽度竖直线段上不渲染导致时间轴连线不可见的问题，以及摘录项目符号拼接问题），全部防文字重叠断言与私有路径断言通过。
- **文档自检脚本扩展（`scripts/check_docs.py`）**：`extract_links` 新增解析 `<source ... srcset="...">`（支持逗号分隔候选，纳入目标存在性、锚点与私有路径检查及中英 README 相对资源集合对等）与参考式链接（仅解析文中真实定义过的参考标签 `[ref]: target`，避免把 `x[i]` 代码下标误判为引用）；非模板 Markdown 链接计数随之覆盖更多真实目标。文档自检结果：私有路径/私仓名/密钥扫描零命中、技能 frontmatter 与隔离检查通过、插件清单一致、画廊 11 份 manifest 与 44 个文件 SHA-256 核验通过、中英 README 相对链接与图片资源集合完全一致。

## 2026-12-28 公开展示、基座搭配模板与 v0.3.0 发布

- **版本与推送范围**：将本机此前未推送的 R18–R25（Codex / Kimi Code / Antigravity 桥接与多模型独立研究、匿名互审保管程序、`offline_study.py`、跨 Harness 桥接、GitHub 记录模块、R25 `project-agents/AGENTS.md` 等）连同公开展示升级一并发布至 `origin/main`，标记版本 `v0.3.0`。不 rebase、不 force-push，不推送本地历史遗留旧标签 `v0.1.0`/`v0.2.0`。
- **原有未提交修复独立成 commit**：发布前先将工作树原有的匿名互审末项定位修复（`CHANGELOG.md` 原 12-27 条目、`integrations/core/research_records.py`、`integrations/core/test_study_auto.py`）按包入口运行 core 测试 66/66 通过后单独提交为 `fix: 匿名互审末项定位兼容核对点引文`，不混入文档或展示改动。
- **许可证合规安排**：主体采用 MIT License（根 `LICENSE` 为纯 MIT 文本以保证 GitHub 识别为 MIT，`Copyright (c) 2026 Huang-Yi`）；`paper-writing/scripts/ai_tone_detect.py` 与 `paper-writing/scripts/ai_tone_report.py` 因改编自 `lieflat-less-ai-tone`（作者 shiujan，CC BY-NC 4.0），单独保留 **CC BY-NC 4.0**（文件头署名与改动说明保留），附 `NOTICE`、`LICENSES/CC-BY-NC-4.0.txt` 官方全文与 `LICENSES/README.md` 双语说明，并同步更新 `SOURCES.md` 与 `paper-writing/SKILL.md` 的 `license` 字段（CC BY-NC 4.0 无 SA 条款，不向周边 MIT 文件传染）。
- **工程清单与换行规范**：新增 `.claude-plugin/plugin.json` 与 `marketplace.json`（通过显式 `skills` 路径声明根下 7 个自包含技能，支持 Claude Code `/plugin marketplace add` 与 `/plugin install` 以及 `npx skills` 发现，无需移动目录；因 Agent Plugins 1.0.0 根 `plugin.json` schema 不允许自定义 `skills` 路径，不加不合规的根 `plugin.json`）；新增 `.gitattributes`（`* text=auto eol=lf` + 常见二进制格式标记；当时 167 个已跟踪文本文件均为 LF，零重排），防止跨平台换行变化破坏证据 SHA-256 绑定；新增 `CITATION.cff`（version 0.3.0，无虚构 DOI）；`.gitignore` 补充 `.pytest_cache/` 与 `.pytest_tmp/`。
- **七项 `SKILL.md` frontmatter**：原中文 `description` 字符串逐字保留在开头，末尾追加英文触发场景与不触发边界说明（总长度 163–218 字符，远低于 1024 上限），新增 `license` 字段；**七个 `SKILL.md` 正文与 `references/` 规则一字未改**。离线使用 PyPI `skills-ref==0.1.1` 逐一校验：7/7 `Valid skill`（exit 0）；`gh skill publish --dry-run`（gh 2.92.0）exit 0、0 条技能警告（当时仅有仓库级 secret scanning 未开提示，本次发布时在 GitHub 设置中开启 secret scanning 与 push protection）。
- **测试导入与隔离检查小修**：`integrations/core/test_research_clients.py` 内 `test_scope_notice` 的 `from .research_delivery import pack` 统一为 `from core.research_delivery import pack`，与文件其余 `from core...` 导入一致，使 `cwd=integrations`、`python -B -m unittest discover -s core -p 'test_*.py'` 直接可跑（66 项 OK）。
- **基座搭配内容**：新增 `docs/pairing-with-base.md`（中文）与 `docs/pairing-with-base.en.md`（英文）及 `docs/diagrams/pairing-architecture.mmd`；新增 `base-template/`（工作区 README、`.claude/CLAUDE.md`、`GEMINI.md`、`projects/`、`literature/` 含中性供件契约、`memory/` 三层分离与游标模板、`experience/` 三级分级经验模板等空白脱敏文件，以及 `link_skills.py` 跨平台挂载脚本）。`link_skills.py` 默认向 `.claude/skills/<skill>` 与 `.agents/skills/<skill>` 扁平挂载（Windows 优先 `mklink /J` junction 免管理员），整批预检遇人工同名目录冲突零写入退出、自动维护 `.gitignore`，支持 `--check`（纯只读）、`--copy` 与 `--unlink`（只移除清单内且状态未变的项）。根 `AGENTS.md` 第 3、5 条补充 `base-template/` 组成说明与仓库级链接例外；`SOURCES.md` 新增“base-template 与基座搭配”来源/边界/反例条目（未写入测试流水账）。
- **可复现图库、预设对比与自检拦截反例**：新增 `scripts/build_gallery.py` 离线重建 `docs/assets/gallery/`。所有图均来自配方内固定随机种子的**合成示例数据（非真实实验结果）**，保留原始文件名并逐字节核验 manifest 哈希；仅将 manifest 的 `script.path` 规范为仓库相对路径、将 SVG 换行统一为 LF 并同步更新对应 `bytes`/`sha256`，确保任何系统克隆后哈希一致、无本机绝对路径。
  - 主画廊 6 张（`convergence`、`group_comparison`、`response_band`、`cd_diagram`、`gantt`、`paired`，Nature 单栏英文）**全部同时通过**出图 `layout_audit`（exit 0）与导出后 PDF `figure_lint`（`exit_code: 0`，报告存 `reports/figure_lint-main.txt`）；`figstyle.py --check-styles` 输出“styles 与 JSON 一致”（exit 0）。
  - 预设对比：同一 `convergence` 在 `ieee`（`--lang en`）与 `cn-journal`（`--lang zh`，SimSun + Times New Roman）下均通过各自预设的 `layout_audit` 与 `figure_lint`（exit 0）。
  - 真实拦截反例（不冒充推荐图件，如实存于 `audit-cases/`）：① 首次试渲染发现 `residual_diagnostics` 的默认宽度为 `double`，若强传 `--width single` 会触发 `layout_audit` 失败（exit 2，`Standardized residual` 越出画布），改回 `--width double` 则通过（两个版本均保留作正反例）；② `pareto`（及同批的 `multipanel`、`performance_profile`）出图时内存层 `layout_audit` 通过，但导出 PDF 后 `figure_lint` 检出数学上下标经 mathtext 缩放至约 **4.90 pt < Nature 下限 5 pt**（判失败）；据此选择双检查全绿的 6 个配方作主画廊，并把 `pareto` 的 PDF 与原始 `figure_lint` 报告保留为“为什么出图自检不能代替 PDF 导出后检查”的实证反例。目检过程中还发现 `ground_track`（无 cartopy 时警告图例压点，exit 1）与 `orbit_3d`（单栏下 3D 轴标签越界/重叠，exit 2）未通过版面自检，未选入主画廊。
- **视觉资产与真实终端卡**：新增 `scripts/build_visuals.py`，生成 `docs/assets/banner.svg`、`pairing-architecture.svg`、`demo-terminal.svg`、`social-preview.png`（1280×640，48 KB 左右，边距 ≥80px）。终端卡与 `demo-terminal-transcript.txt` 在临时沙盒真实执行 `research_infra.py init/check`、`convergence` 配方、`figure_lint` 和 `reply_lint`（`GOOD_SAMPLE` 与 `HEDGED_SAMPLE` 来自 `turn-report` 自测常量）后按真实退出码与 JSON 字段绘制：前 5 条真实命令均 exit 0，套话样本 `HEDGED_SAMPLE` 为 exit 2（0 证据锚点、5 处免责、4 种模板腔）。脚本内置私有路径硬断言（防 JSON 双反斜杠路径漏网）。全部 SVG 经本机 Chrome headless 渲染为临时 PNG 后用图像查看逐一目检，修掉了英文词中断字、重复标签与初版把展示用 `<scratch>` 字面量误传给子进程的问题；正式资产不含私有路径，临时预览 PNG 随 `.pytest_tmp` 一并删除。
- **零成本离线演练与安装实测**：本机重跑 `integrations/offline_study.py` 及 Codex / Antigravity 双向 `research --verify-zip`：全部 exit 0，`"integrity": "ok"`、`"entries": 149`、`"simulated_participants": true`、`"clients_called": false`、`"failed_attempts": 2`、互审 `"peer_rounds": 2`，终态 `"accepted": false`（不自动授予科学验收）。实测 `gh skill install --from-local <本地仓库> figure-craft --dir <临时目录>`（gh 2.92.0）exit 0，按复制方式成功安装单技能。`npx skills`（vercel-labs/skills）的 agent ID（`claude-code`、`codex`、`kimi-code-cli` 等）与 `--list`/`--skill`/`--copy` 参数均核对其官方 `agents.md` 与 `--help` 原文后写入 README；并在库外系统临时目录（测试结束已删除）实测 `npx skills add <本地仓库> --list` exit 0 列出全部 7 个技能、`npx skills add <本地仓库> --skill figure-craft -a claude-code --copy -y` exit 0 只安装单个技能到 `.claude/skills/figure-craft`（普通文件复制，含脚本），以及 `link_skills.py` 在新临时基座目录首次 `--check`（exit 1）→ 挂载（exit 0）→ `--check`（exit 0）→ `--unlink`（exit 0，链接全部移除）全流程。交付前已删除整个 `.pytest_tmp`（含临时 `skillsref` 库、日志与预览）与所有 `__pycache__`。
- **自检脚本与 CI**：新增 `scripts/check_docs.py`（纯标准库可跑，可选 PyYAML）：全仓文本私有路径/私仓名/密钥扫描（自身也受检）、7 个 frontmatter 与原中文前缀保留、技能隔离与跨技能共享脚本规则、Markdown 链接与 GitHub 中文锚点（跳过代码块与行内代码及模板文件链接目标）、`<a href>`、`.claude-plugin` 两清单一致性、`README.md` 与 `README.en.md` 相对链接与图片集合对等、模板空白性与许可证文件齐备、画廊 manifest 逐字节哈希核验。新增 `.github/workflows/ci.yml`（`permissions: contents: read`）：`ubuntu-latest` 跑 `check_docs.py` 与 `skills-ref==0.1.1` 七技能校验；`windows-latest`（`PYTHONUTF8=1`，`timeout-minutes: 30`，安装 `matplotlib numpy pymupdf pillow jieba`）按独立进程运行全部 10 个测试套件目录。
- **首次 GitHub Actions 运行发现并修复的真实路径归一化 bug（及两处 CI 适配）**：首次推送 `main`（`5a69442`）触发 CI（run `52260009817`）未通过，我们按规则**未打标签**而先查根因：
  - Ubuntu 规范任务中 `pip install skills-ref` 后 `skills-ref` 可执行文件不在 PATH（`command not found`，exit 127），改为经解释器调用 `python -c "from skills_ref.cli import main; main()" validate "./$s"`，不依赖 pip scripts 目录是否在 PATH。
  - Windows 任务 `integrations/claude-code` 大量失败报 `ValueError: 派发记录项目或尝试ID不匹配`：日志显示 runner 的 `%TEMP%` 为 8.3 短路径 `C:\Users\RUNNER~1\AppData\Local\Temp`，而 `claude-code/bridge.py` 的 `prepare`（166 行）在写入 `dispatch.json` 前做了 `root = Path(root).resolve()`（存成长路径），同文件 `execute`/`status`/`release` 入口也都 `.resolve()`，唯独 `read_dispatch`（276 行）拿未 `.resolve()` 的 `str(root)` 与已解析存储值做字符串比较（`cancel` 甚至专门在调用处手写 `Path(root).resolve()` 绕过）。这在 Windows 账户名带中文/较长导致 `%TEMP%` 为 8.3 短名、或项目经 junction/符号链接访问时同样会触发，属真实产品缺陷而非仅 CI 配置差异。
  - 本地用目录联接别名设为 `TEMP` 完整复现（改前 `Ran 40 ... FAILED (failures=6, errors=25)`）。最小修复仅在 `read_dispatch` 入口补 `root = Path(root).resolve()`；`test_bridge.py` 同步把 `test_npm_native_and_js_entrypoints_without_shell` 的路径断言改为对 `argv` 与期望值统一 `resolve()` 后规范化比较（`claude_command` 内 `inside()` 本就对路径 `.resolve()`，原断言假设字符串拼写完全一致，在 `RUNNER~1` 短路径下同样误报），并新增 `test_read_dispatch_accepts_directory_alias_root` 回归测试（Windows `mklink /J` / POSIX `symlink` 建别名，只删联接本身，OS 禁建链接时才 `skipTest`）。CI 中**刻意不覆盖 runner 原生 `TEMP`**，让真实 8.3 短路径环境持续充当该回归测试的守卫。修复后 `claude-code` 套件由 40 项变为 **41 项**，本地普通 TEMP 与 junction 别名 TEMP 下均 **41/41 通过（0 跳过）**；也核对了 `integrations` 其余桥接无同款 `str(root)` 裸比较（grep `["root"]` 字符串比较仅此处）。
- **本地全量测试统计（Python 3.12.4，每个目录独立 Python 进程、`PYTHONDONTWRITEBYTECODE=1`）**：修复前重跑 10 套件为 302 项全过、0 跳过；补入上述 `claude-code` 别名路径回归测试后总数为 **303 项**：`research-execution` 84、`figure-craft` 14、`paper-writing` 22（本机含 spaCy+textdescriptives，0 跳过）、`turn-report` 15、`base-template` 9、`integrations/core` 66、`integrations/codex` 9、`integrations/antigravity` 18、`integrations/claude-code` 41、`integrations/github` 25。GitHub Actions Windows 任务未预装 spaCy 模型/TextDescriptives 时，`test_deep_mode_spacy_and_textdescriptives` 1 项按用例内建 `skipTest` 自动跳过（发现总数 303，预期 302 通过 + 1 跳过），其余全部须通过方可打 tag。
- **远程发布与设置**：推送 `main` 后开启 GitHub Secret Scanning 与 Secret Scanning Push Protection，设置中英双语 description 与 20 个仓库 topics（不含误导性 `mcp` 标签），确认 License 识别为 MIT；待 CI 通过后再打注释标签 `v0.3.0` 并创建 GitHub Release，附 `research-max-v0.3.0-skills.zip`（顶层 7 技能目录 + `LICENSE` + `NOTICE` + `LICENSES/`，排除 `__pycache__`/`*.pyc`）及中英双语 Release Notes。GitHub REST/GraphQL API 不支持上传 Social preview 图片，已将符合尺寸与大小限制的 `docs/assets/social-preview.png` 放入仓库，由仓库所有者在 Settings → Social preview 手动上传。

## 2026-12-27 隔离讨论按场次选路

- 选择来自主用窗口的当轮对话。三个入口共用 `research --list`，只读本机配置与缓存。新任务的 `participants` 可只给客户端，也可选型号、思考档或同一客户端的其他模型。预检、独立封存、互审、补件、续跑和归档均按本场名单处理。匿名编号在场内稳定，逐路校验所收其余各方原文与上一轮答辩。旧场次沿用原配对及原投递方式。
- Kimi Code CLI 2.11.1 使用标准输入及独立会话。回环服务收到合成文本、`k3.1-pro` 和 `max`。空工具列表仍可能出现 `select_tools`，隔离配置去掉动态工具能力后，普通请求无工具，开启检索的合成请求只列 WebSearch、FetchURL。未实测外网检索或工作区命令。
- 获准各一次真实短调用，Codex CLI 0.179.0 与 Kimi Code CLI 2.11.1 分别按 `gpt-6.3-astra`、`k3.1-pro` 请求 max。两路回答及独立收件码正确，无工具事件，实际型号未回显。未调用 Gemini。真实多轮和系统级隔离未验。
- 本机工作树的核心及桥接离线测试 93 项通过，含已存在的末项定位回归和新增 9 项。三路模拟在单路配额受限后恢复，四路模拟逐人核对其余三份原文和两轮互审。三个主持入口分别完成离线进程演练。7 份既有自动研究 ZIP 逐份核验通过。

## 2026-12-27 匿名互审中的末项定位

- integrations 的归档器先前取“【核对点】”第一次出现之前的末行。答辩引用该词时，已核收的真实末行会被误拒。现按实际投递结构核查，主持与独立附件取末个独立成行的标记，评审按第一轮完整匿名原件及其紧邻分隔行定位，仍逐项核对正文、末行哈希、任务指纹及帧回执。未修改已封存数据或在线权限。
- 新增行内引用、独占行引用、后续轮次、错文、缺标记与篡改末行哈希的正反例。core.test_study_auto、core.test_study、core.test_research_clients、core.test_experiment、core.test_harness 共 57 项通过。两份旧自动研究 ZIP 与出错的真实终态通过，后者沿原断点完成归档。

## 2026-12-27 R25 收尾

D8 按本次证据需要复核旧缺件。双端保留在途回执，向参与者仅提示暂停，由主持者合并待补项。离线场次与自动研究 38 项通过，另核对并发报缺、错版、部分供件和恢复。

## 2026-12-26 R25 精简与必需文献补件

- 项目模板精简为 1,838 字符。D8 合并通知并等待，双端复用 `needs` 和 `supply`。借鉴 SCI-Skills 3.0.2 的选刊、预审、补实验与可用性判断，压缩原投稿细则。
- 旧版两个反例均复现，修正后通过。离线集成 83、Claude Code 40、模拟 GitHub 25、研究执行 84、写作 22、绘图 14、交付 15 项通过。另测并发缺件、部分补齐、版本错误、非必需资料与恢复。首轮离线演练因改写了收件检查要求的“独立研究”未通过，恢复明确措辞后双向各 149 项验包通过。参与者为脚本，未调用账户。

## 2026-12-26 R25 接续修正

- 模板分开共享判断与跨模型通道。接续先辨角色，普通主持按研究影响核对本场修正。合并投入判据，保留未知异常与正式检验。修复 Markdown 任务格式表中两个示例的竖线转义。
- 离线通过研究执行 84、集成包 83、Claude Code 40、写作 22、绘图 14、交付 15 项。另测 GitHub 未启用、暂停和公开库保护两项，不含推送流程。双向 offline_study 各 149 项，验包通过，模拟参与者未调用客户端。直接在 core 目录发现测试曾报相对导入错误，改用 integrations 包入口后通过。

## 2026-12-26 R25 研究主线、自主判断与去冗余

- 通用项目模板 `project-agents/AGENTS.md` 升至 R25：前置“问题首次明确或实质修正时在获准范围内及时更新、纯讨论/只读不强写盘”“压缩后（含连续工作自动压缩）重核主线”“受邀独立研究会话不读主持方项目记录与记忆”，并在独立判断节对称补入“局部核查以能否改变研究判断、区分竞争解释或发现关键反证为准，继续核查只添无关细节则保留边界收束，正式协议验证照常完成”；`effort-guard` 路由补入“低增益重复验证”。
- 职责去重与行为校准：`research-execution/references/协作与接续.md` 明确内部维护与关键节点展示原则，并指向 `证据反馈与变更控制.md#局部核查与新方法探索` 作为分支价值判断单一权威；后者补入“连续通过但无判断增量的局部检查应主动收束”说明；`effort-guard` 在 `SKILL.md` 触发描述及《过度补偿诊断与止损判据》补入“防御性细查”形态（连续通过却挤占上下文）。来源与边界同步登记至 [SOURCES.md](SOURCES.md)。
- 本地离线验证：`research-execution` 84 项、`integrations`（core/codex/antigravity）83 项、`claude-code` 40 项、`paper-writing` 22 项、`figure-craft` 14 项、`turn-report` 15 项共 258 项单元测试通过；全仓 Markdown 断链/断锚/跨技能越界/私有路径均为 0；使用 R25 根规范执行 `offline_study.py` 双向模拟及 `--verify-zip` 校验通过（各 149 项）。未改动的 `integrations/github` 因 Windows git 子进程 180s 超时未计入本轮通过数。本轮未启动新的真机双端模型评测，不能据此声称自然压缩漂移率已实测下降。

## 2026-12-25 长会话中的研究问题与用户修正

- 通用项目模板 R24 将找回用户问题和最新修正放在进度核对前。research-execution 的《协作与接续》合并初始澄清、按证据判断分支价值和自然停顿时的记录。保留自由探索和必要复核。沿用现有记录，不要求每轮复述、打分或建表。依据及适用范围见 [SOURCES.md](SOURCES.md)。
- 相关任务与研究方法测试通过 78 项，集成与两端桥接测试通过 83 项。Codex 和 Antigravity 先做两对，同题同端比较旧版与新版。因一次记录明显增长，另在 Antigravity 换题复核一对。累计 6 个独立会话、120 轮、12 次主动触发的原生压缩。两版均在所测条件下保持修正后的研究问题，成本变化方向不一致。未验证自然饱和时的改善，不添加自动注入。采用方文档检查首轮有 4 处断链，其他项目同期新增文档后有 7 处。固定同一时点对照改前文件，结果一致。

## 2026-12-24 独立研究的原生网页事件与回执

- 在 Codex CLI 0.179.0 的单会话公开检索中复现了原生网页项外层的工具事件被统一拒绝。原有过滤先丢弃工具名，范围错误又与会话、回合错误合并。现仅在获准阶段按配对编号、非空原生检索和三类动作检查。保留直接原生项的兼容路径。无载荷外层也须有完整子项。仍拒绝空外层、其他工具、额外载荷、错序、未知动作和报错回合。客户端未明示的操作不作保证。
- 关闭不需要的工具，细分固定类别计数。联网独立研究按需分批回送查证依据，完整交付和匿名互审继续使用原核对流程。公开网页实测和长研究请求均通过相同范围检查。归档旧失败时不推测未保存的细节。
- 运行 core.test_research_clients、core.test_study_auto、core.test_study、core.test_experiment 与 core.test_harness，56 项通过。覆盖直接及带外层检索、完整性与越界反例、长短分段、回执与非联网阶段。

## 2026-12-24 探索阶段的证据依赖

- 在 research-execution 的证据反馈流程中区分局部核查与方法探索，阶段表链接到同一处。同步来源与反例，未更改正式验证要求。
- 核对已有强对照时继续探索、关键条件缺失时局部暂停、重复核查不再改变决定时转向、保留协议规定的重复与正式核验四种情境。检查两个方法文件的本地链接与领域中性。属于条文与引用核查，未做模型行为评测。

## 2026-12-24 R23 双端自动独立研究

- Codex 和 Antigravity 共用 `research --auto`。按当轮授权拟题，两路分别查阅、实验、修正和封存。收齐后交换匿名全文，主持者每轮单列争议，最后综合。自动流程只开放获准文本、原生公开检索与公共只读计算。原生工作区执行仍用独立入口。
- 增加逐段回执和末项核对、重复长附件分批复核、分节提交、超时恢复、场次锁与断点核对。保留未通过检查的查询、原始错误、退回稿及改动依据。单独记录客户端回显、配置与模型自述，未取得证据的内容不作已核实处理。
- 新增 SQLite 数学函数自检与兼容、别名冲突检查、形状、数值及可空原因核查。适用的内存或超时失败另编号尝试一次物化中间表。归档前用同版输入复算成功查询。新增实验索引、互审与订正、查证与收件，正式发布不覆盖历史。
- 本地回归 142 项通过，包含核心 50 项、双端接入 27 项、其他接入与记录工具 65 项。独立离线流程轮换主持端并核对归档。故障注入覆盖截断、错码、坏回包、上下文压缩、缺件、超时、退回、重启、重复投递及归档变更。
- 两个方向各用一项新公开问题，各完成两轮互审。Codex 主持场 36 次实验中 32 次成功，Antigravity 主持场 62 次中 49 次成功。共 81 条同版复算逐字节一致，17 次失败均可定位。临时移交后按 CommonMark 检查 1075 处本地链接，均有对应文件。重复启动已完成场次返回同一原件包，不再派发。
- 反向第二轮曾在约 791 KB 输入时发生上下文压缩和缺码，旧进程耗尽重试。升级程序后从原编号重启一次，未代写答复、转送对方片段或重做已完成的研究。完整复核 24 项附件后继续，逐字核对对方原报告及答辩。此场验证了断点恢复。升级前后没有对同一大场次从头重复实测。新增同轮同版本复核复用，已用模拟回归验证。真机回归后清除本次公开测试材料、过程记录、临时移交副本和测试包，只保留工程改动和核验结论。
- 验收边界为公开文本、可见的原生检索事件、公共只读计算和应用层会话隔离。两端均使用真实客户端。Codex 仅确认配置型号，未取得可定位的网页检索事件。Antigravity 有型号回显与可定位检索记录。不能据此推断每方均通读外部全文，亦不能以一致复算替代外部验证。

## 2026-12-23 独立研究和完整匿名互审

- 新增两端共用的 `research` 本地通道及 `offline_study.py`。主持者按当轮目标生成问题，按路读取版本化材料和七项方法，独立查证，收齐报告后交换匿名全文。保留实际提问、依据、失败、脚本、输出、互审、补证和逐轮订正。原有盲答、限定评议和实验入口继续适用。
- 离线合成验收使用两组新数据轮换主持端，各自执行只读 SQL，保留出错与修正，分段交换超过 120,000 字节的报告，并完成两轮互审和异地归档复查。原生执行入口另用模拟客户端和本地子进程验证回执导入及实现、结果的字节完整性。
- 本地入口、公共模块及既有接入回归共 98 项通过，其中新增研究测试 19 项。新发布只生成本场问答、归纳和原件包，拒绝同名覆盖。未连接真实账号、调用外部模型或验证真实系统隔离。方法与依据见 SOURCES 独立意见部分。

## 2026-12-20 独立探索与可选实验

- 保留五栏交接、七种分工和普通评议入口。开放问题允许各自定义，核查材料范围和共同依赖，互审可依据推理错误改判。
- 两端另设准备与实验入口。复用进程组、文件清单、回执核对和原有 inspect。只收取声明的产物，不自动执行或合并对端代码。保留 Claude Code 原导入入口。
- Windows 离线验证通过 79 项（公共与 Codex 21、Antigravity 18、Claude Code 40）。使用模拟客户端和本地子进程，模拟中性工作目录的上级环境。另核对两端命令帮助及 6 份历史回执。真实客户端的实验权限、事件字段和并发未实测。

## 2026-12-20 R21 按研究项目接续

- 项目模板、设计与任务说明、独立讨论归档统一按研究问题确定归属。跨项目引用共享依据，保留轻量探索与既有文档入口。接入程序的运行格式不变。

## 2026-12-19 R20 接续与结果核验修订

- 新旧跨模型记录可从总目录或会话目录读取。同名编号需定位会话，区分历史返回状态与当前报告完整性。独立 CLI 只在 Windows 非盲读且附有材料时提示 UTF-8 读取方式。
- 调研说明与 D8 的依赖范围对齐。论文改写检查保留分数和变化方向，新增可选的 `rates`，供已按同一口径计分的配对二元结果复算。通用入口及技能调用频率未变。
- 本地离线核验通过集成测试 32 项及配对结果正反例。实际 4 份报告摘要一致，2 份已移位旧记录可按编号复核。未调用在线模型。

## 2026-12-19 R20：core/codex 接入、manuscript 模式与文献按用途分级

- 新增 `integrations/core/harness.py` 共用原语与 `integrations/codex` 独立 CLI 适配器（支持 `--blind`、`--image`、`doctor --probe`、JSONL 审计与新旧布局 `inspect`）；`integrations/antigravity/bridge.py` 迁移至 core、3 文件布局与任意 `gemini-*` 模型名。
- `research-execution/templates/跨Harness交接.md` 新增 `manuscript` 冷读者审稿模式，强化 `challenge` 反顺从裁决；`project-agents/AGENTS.md` 升至 R20，文献与 `research-topic` D8 改为按用途分级与仅暂停依赖结论。
- 去重：`SKILL.md`/`协作与接续.md`/`跨Harness任务执行.md`/`AGENTS.md` 删除重复暂停条款、两节冗余与 8 处 `SOURCES.md` 纯文本提及，`figure-craft/绘图补强计划.md` 移至 `docs/plans/`，39 份 references 总字节 306,801→293,817。
- 测试计数：`integrations`（core 5 + codex 8 + antigravity 18 = 31/31）、`claude-code` 40/40 全过；`不得拆分同题` 全仓 0 命中。

## 2026-12-19 按问题选择科研方法（配套模板 R19）

- 区分开放联想、会改变研究判断的新想法和正式验证。相近问题可共用查证记录，独立意见按证据变化复核。普通查证不套系统综述，单条评议不要求先整理整轮修回材料。
- 支持等价提纲、多问题、复现与负结果。删除预设旧方法必然失效、固定路线数和段首字数要求。重复采样、图例重查与额外互审按所能补充的证据决定。
- 走读七项技能和通用模板，核对适用与不适用情形、文档链接及格式。模板的缺文暂停与恢复条款、D8 缺文段落保持原文，未改工具或启动新模型评测。文档篇幅的变化不能推定实际调用成本或创造力变化。

## 2026-12-19 投稿经验改为可选参考

- 撤下配套项目根规则中的时机要求。方法库保留入口、用途和适用边界，选题、执行和写作由模型自主选择是否查阅。未增加启动步骤、脚本或自动评测。
- 两个模型在同一客户端完成 16 题、三组共 96 次独立作答。自主组与增加原句组在各自 14 次重要判断中均未打开经验索引，按三项标准分别得到 40/42 分。显式查找先例的独立诊断能定位案例。不能从短任务推断长期研究效果。后续补测按用户要求提前结束，最终说明文字未作新一轮模型评测。

## 2026-12-18 投稿经验按需查阅

- 在研究执行《归档与复用》增加七项按问题查阅的经验，调整选题、执行、论文写作三处入口，补充采纳依据和一则示例。保持七项技能的职责及原有模板。完整案例独立保存。
- 核对三个入口、技能内链接和私有路径，逐项比对七个问题与采纳依据、外部索引。沿八个已知情境做文档走查，包含无需展开、无匹配和主张扩大等情况。上述检查通过。
- 配套项目的全库文档检查仍有既存断链，变更前后报错明细相同。独立模型会话未测，文档走查不能估计主动调用效果。

## 2026-12-17 R18 补充验收

- 项目模板将“必要全文或附件缺失时暂停同题研究”放在 D8 引用之前。区分初筛候选、同题暂停、无关工作和恢复条件。检查项目五个启动位置的实际提示，不能据此推定所有模型的遵从率。
- 非数据类图件的双模型比选默认收取两端各自的原生位图。只收到设计或文字不算出图。用公开光学原理案例获一份 PNG 和一份 JPEG，两份均经解码和原件签名核对。一次会话报成功却因服务不可用未取得图片，另一次取得图片但包含工具错误。证据限该次运行，不估计服务可靠性。
- 此次实测单独使用官方图像生成通道。保留文本桥接的权限和接口，明确 figure 只返回构图文字。

## 2026-12-17 R18 科研协作与隔离委托

- 升级前先发布 R17 基线 `73e063bf206c9b8a2ab177726bb328b3945d83e1`。R18 在本地实施。七项技能保持原有分发结构。调整选题、复核、执行、绘图、论文、投入和交付相关段落，非论文写作未受影响。更新通用项目模板与既有交接模板，复用六类任务说明。Claude Code 委托将目标和验收前置，保留原接口。
- 新增可选 [Antigravity 客户端组件](integrations/antigravity/README.md)。本轮 Windows 验证使用官方 CLI 1.5.32，校验下载清单及 Google LLC 签名。通过已有 OAuth、配额、插件与 MCP 检查，独立工作位置不加载主项目。授权核实与筛选可分享资料仍由主持者承担。未调用 Claude、未接入私人科研数据、未开启额外积分。
- 七项技能元数据通过。82 份 Markdown 的 291 个本地链接通过检查，排除代码示例，核查技能边界和锚点。39 份 Python 通过语法检查。分目录运行单元测试共 216 项通过，研究执行 84、图件 14、论文 21、交付 15、Claude Code 40、模拟 GitHub 25、Antigravity 17。模拟 GitHub 初次外层限时 160 秒不足，延长后原套件通过。桥接已修复 Windows 换行、合法网址误报和空栏识别，增加权限、版本漂移、异常事件与隔离输出的反例。
- 公开合成题对比单答、同系列独立补充及互审、跨模型独立补充及互审。交叉质疑纠正了把总体推断用于确认本批配对状态的建议。外部候选表的 15 种配对分布全部经程序独立穷举核对。两份构图使用同一渲染器按已核数据输出 PNG，通过机械检查和主持者目视自检。没有验证两套原生图像模型，也未做独立读者试验。
- 除早期直连样例外，桥接有四次有效返回、一次未通过警告检查、两次明确超时。成功回执报告 `gemini-4-neon-xhigh`，包含一份超过六分钟的文字构图。调整默认超时与回执检查后，重新核实既存结果并通过离线测试。部分首答共用，资源和提示并非严格配平，不据此推出跨模型协作的普遍效果。

## 2026-12-14 论文精读 P3 原页核验

- 在原有 P3 内合并阅读本、原页和差异记录的说明。核对精读入口、D1 与 D8 链接，走查待查假设、表格错列和原件缺失三种情形。未更改技能触发范围或断点要求，未做模型行为对照。

## 2026-12-13 科研接续 R17

- 保留七个技能名和现有脚本接口。项目模板与接入说明改成新项目可采用、已有项目按差异合并。研究接续先核断点，再决定是否查证。D2、D8 与执行接续共享项目适用范围。选题和执行入口均阻止将同题工作拆开续做。
- 收窄报告、交付说明、投入和制图的触发。论文起草按语义处理句长与句式提示，保留论证、引用、事实守恒及终稿验收。
- 七项技能入口验证通过。执行、论文、图件、交付四组工具的本机测试分别通过 84、21、14、15 项。论文测试通过 CPU 语言处理路径执行，可选深度学习运行库未验收。未运行独立模型评测，不据此推断能力增益。

## 2026-12-12 科研协作 R16

- 保留七个技能名、独立目录和脚本接口。七份入口合计由 28,159 字符调整为 6,582 字符（UTF-8 解码、换行统一为 LF，含元数据）。方法细则由 36 份增至 39 份。这个差异只描述源文件，不推算上下文、费用或能力收益。
- 项目模板将路径和事实入口交给项目 README。设计与进度分属 PLAN 和 TASKS，保留结构化项目的配置模板和自动化接口。只在需要专门方法时查阅技能。
- 选题细则将提出假设、当轮逐项检索、全文核验、反证与取舍串联。保留 D8 及版本去重。执行按主张选证，改变设计时复核关联任务和证据。投入判断取消路线数量与无条件重试上限，重复失败先重新诊断。
- 论文按蓝图、起草、冻结、审计与实际交付分流。F6 负责最终页面的视觉审阅，F7 负责可测坐标。非论文材料按受众与媒介取舍，答辩演示沿用 R6。日常交流不强制逐轮汇报、审计或填表。
- 图件增加预设说明、FIG12 领域图型和 FIG13—14 示意图与架构图。现有配方、工具与未完计划保留。最小示意图示例经 XeLaTeX 编译并审读。收敛图初检发现对数上标 5.6 pt 低于 8 pt 下限，维持对数坐标并改用同字号刻度后，aiaa 和 cn-journal 预设的布局与 PDF、SVG 检查均通过。灰度区分仍需结合线型与标记审读，本次抽看了彩色和灰度输出。未做整套配方、三维图或 PGF 联排验收。
- 技术回归通过七项元数据校验。分别在技能 scripts 下运行 `python -B -m pytest -q -p no:cacheprovider`，research-execution 84 项、paper-writing 21 项、figure-craft 14 项、turn-report 15 项，共 134 项通过。论文工具依赖报告 8 条弃用警告。检查 Markdown 实际链接、锚点、编号归属、目录边界和通用模板，代码中的链接语法示例不作实际路径。
- 15 个场景和 3 个另列问题对照旧规则、仅常驻核心要求及带新版技能的规则，标注应触发、误触发与证据边界。仅完成静态走查和本地工具测试。未启动额外模型，没有独立回答、盲评或能力增益结论。

## 2026-12-07 反软件工程过程化报告、公式自足与答辩演示双轨零冗余升级（R4）

- **零新建文件原位补强方法章、学位开题与答辩演示盲区**：
  - `paper-writing`：适用范围明确纳入学位论文与学位开题报告；原位改写 `W4/W5` 中易诱发 I/O 状态机说明书的旧表述，在 `WC4—WC6` 补齐“声明式科学机理 vs. 命令式过程流水账、交叉学科领域第一性、运维账务与缩略黑话寄存器隔离、跨章抽象梯度与反未验先定、主语完整性、全文唯一自称锁定及禁中文正文加粗强调”；在 `M1—M4` 补齐常规直观符号、一式一号、后文不用不设符号、无公式节禁提前露字母及后文求解节禁密集裸`式(x-y)`回引拐杖；在 `F1/F3` 补齐架构与流程图纯白底细描边简朴科研风、框内 2–6 字标签、并列用 `+` 不用 `→` 与图文同页要求；修复模板 2 处历史过期链接锚点。
  - `report-writing`：在 `非论文报告写作规范.md` 原位增补 `R6 学术答辩与汇报演示双轨规范`（评委信息自足禁引报告公式号、单向认知序、全片主谓完整句与现状页零人名、评价指标页零公式分类模块框、东亚字体真加粗左对齐与 1:1 逐页口头讲稿协同）及 `R3` 禁引本机过程文件充当文献要求。
  - 脚本与示例：`prose_audit.py` 新增 `--section method` 及工程运维黑话词簇、漏主语操作短句链（含 `--deep` 无 `nsubj` 率）、跨节裸公式回引拐杖、章节机械缝合语、中文段内加粗与自称混用诊断；`ai_tone_detect.py` 原位扩充 7 个运维黑话词兜底；清理 `examples/领域示例.md` 与 `test_prose_audit.py` 自污染行话并补齐正反例单测，清理 `figure-craft/绘图补强计划.md` 私有绝对路径。
  - 验证结果：全仓 6 套离线回归单测 `199/199` 通过（`paper-writing` 21、`figure-craft` 14、`turn-report` 15、`research-execution` 84、`integrations/claude-code` 40、`integrations/github` 25，含 `--deep` 中英依存句法实测）；真实长稿只读对比中，历史工程化初稿检出运维对账黑话 5 处、跨节裸公式回引 10 处与自称混用，修订定稿上述 6 类新增项零误报；全仓 Markdown 断链、断锚、跨技能越界链接与正文私有路径均为 `0`。

## 2026-11-25 结构去冗余、绘图补强与论文正向起草工法（R2—R3）

- **paper-writing 正向起草与去AI味单点合一升级（R3）**：新增 `paper-writing/references/正向起草与句段工法.md`（`WC1—WC8`，全仓撞号零冲突），并将原 `W9` 全部语言、防机械腔、套语替换、已否决特征（X 级）与范文拆解统一归口至该文件，显式写入四级冲突裁决优先级（科学准确 > 论证因果咬尾 > 语序与防机械腔 > 版式）；`论文组织与语言规范.md` 精简消除 101 行重复条文（保留 `W9` 路由指针与终稿 `writing_lint` 节奏带），`成稿去AI味检测与语义判据.md` 退回纯成稿冻结后审计 SOP；配套空白模板 `起草前问题因果链与段落蓝图.md` 与离线诊断脚本 `prose_audit.py`（默认纯 Python + `jieba`，可选 `--deep` 挂载 `spaCy + TextDescriptives`；附 9 组领域中性单测 `test_prose_audit.py`），并确立“起草预防（`prose_audit`）→ 成稿审计（`ai_tone_detect`）→ 交付闸门（`writing_lint`）”三阶段单向状态机。
  - 依据与清理：规则提炼自 5 个 MIT/Apache-2.0 开源写作仓库只读审计、一手科学写作文献及 17 篇跨层顶刊（24 节）量化与 `--deep` 依存句法实证；随后按真实起草复盘补充三项通用防线——反中文段首孤立短贴签/空宣示句（WC4，中文真刊实测 ≤22 字占比 0%）、反同段相邻句重复单引（WC3/M3，APA 7/IEEE/Nature 过引规范与中文真刊 0/34 实测，保留插他文/跨段/定位符例外）与反正文叙事斜线拼接短语 `A/B`（WC5，GB/T 15834—2011 §4.17、APA 7/CMOS/IEEE/Nature 与 11.4 万字中文真刊 0.26/万字实测，放行单位/分数/代码 URL/固定缩写/表头）、控正文特指/强调引号 `“”`（WC5，APA 7/Nature 禁强调＋首现即止与中文真刊中位 0.00/均值 0.14/千字实测，放行直接引语与单次首现，同步修正 `ai_tone_detect.py` 引号注释），以及控正文解释性括号夹注与嵌套（WC5）、前向逻辑单调防因果/定义倒挂（WC4）、中文西文/数字紧排＋GB 3101 数值单位间隔保留（WC5）、英文顶会顶刊正文引用双体系（M4，明确著者-出版年制仅写作者姓 Surname）与文末参考文献悬挂缩进＋两端对齐（M4，严禁分散对齐）；过程语料、开源克隆仓与旧版案例对照目录已从仓库彻底移除，只保留领域中性通用规则、空白模板与离线回归测试（`test_prose_audit.py` 18/18 通过）。
- 过程史从 SOURCES.md 迁入本文件；SOURCES 按技能重排，只保留来源、采纳与边界。
- 删除各技能 README.md（与 SKILL.md 重复且多份过期），技能唯一入口为 SKILL.md。
- 编号去撞：turn-report 表述病灶 D1—D8 → TD1—TD8，reply_lint 检查项 R1—R7 → TR1—TR7。
- 跨 Harness 与 GitHub 记录说明各收敛为一份权威 reference；删除 `research-execution/templates/现有项目跨Harness接入.md`。
- 项目与宿主相关例句中性化；领域例子集中到 `examples/领域示例.md`；`integrations/github/record.py` 分支前缀改为可配置。
- 文献入库联动：research-topic D1 增"项目登记本地文献库时先入库、版本关联、强转换器与回查原件"段；project-agents 模板项目硬边界增"文献库"条（适用所有 Harness 与子代理）；SOURCES 登记依据。
- 深读八问与断点暂停：research-topic P2 增深读八问（P9 加对应检查项），精读模板第6、7节升为核心节并补大问题、先记后释、外部评价；D8 改为与用户协同的分析停在断点、补入后入库转换再接续；SKILL 与 project-agents 模板同步。
- 设计源与任务源二分：research-execution《方案落地与任务关卡》写明总体计划（方案或 PLAN，命名随项目）为唯一设计源、TASKS 为唯一状态源、不另建只列步骤的第三份计划；项目骨架 PLAN、project-agents 模板与根 README 同步。
- figure-craft 补强（进行中，已暂停；续做入口 `figure-craft/绘图补强计划.md`）：已新增期刊版式预设 `journal_profiles.json`、生成的 mplstyle、12 个可运行配方与 figstyle / layout_audit / palette_audit 工具，重写 figure_lint 修复其对真实 matplotlib 导出的失效；TikZ 骨架、references 与 SKILL.md 的 FIG12—FIG14 尚未写入。

## 迁移说明（2026-11-01）

本集合由一个中文科研方法库的 v1.8 工作区技能化迁移而来：精读编号 R1—R9 改为 P1—P9 以消除撞号；W/M/F/A、R1—R5、G0—G9 不变。迁移时的分叉调和与共享物归属裁决已提炼进 SOURCES.md；完整历史裁定与逐版字节史保存在迁移源仓库的 git 标签（v1.5.0 / v1.8.0），仅作档案。figure-craft 的 FIG1—FIG11 由 paper-writing 原 F8—F14 迁出改写（2026-11-21）。Zotero 中文对照组件已独立为 [transfer-plus](https://github.com/let778750-cpu/transfer-plus)（2026-11-18）。

## 实施验证记录

### 跨Harness 本机验证记录（2026-11-07）

本机验证发现并修正：输出管道关闭不能证明子进程已结束；项目内占用不足以阻止不同项目共写一个副本；Windows状态读写须处理短暂共享冲突。另拒绝非有限超时、大小写变体的保留目录、损坏交接及不匹配的恢复会话。真实示例完成三数统计的串行交接与两个前台子代理交接；bare代理能力不足的两次返回保留为失败依据。该示例只验证本机接口与产物复核，不证明复杂科研能力、并行加速或长期正确率提升。

### GitHub 记录独立应用检查（2026-11-08）

独立应用检查暴露并推动修正两项具体缺陷：CLI执行入口先于渲染函数定义导致部分发布后失败；新main已合入模块后仍按启动基线计算范围，误拒绝已发布的上游文件。分别加入实际脚本入口与真实上游文件集成的回归；当前发布基线与历史启动快照分开，仍检查未进入基线的中间越界提交。另外比较Git blob原字节与本地证据，拒绝换行/clean过滤造成“链接内容与哈希不一致”。这些是软件行为验证，不外推科研正确率提升。

### 绘图生产迁出（2026-11-21）

**绘图生产迁出（2026-11-21）**：原 F8—F14 的规则、模板与来源整体迁至 figure-craft 技能，改写为 FIG1—FIG11 并扩写；本条只保留历史指向，不再维护，现行登记见 SOURCES.md figure-craft 节。

### 交付验证摘要与过程材料清理（2026-11-08）

用户要求测试稳定后清理C盘过程文件。清理前重新逐文件核对：当前69个产品文件与最终测试清单及独立回验候选一致，无产品漂移；未重新调用模型或干预另一窗口正在运行的实验。正式代码、模板、随附回归测试和本摘要保留在技能库，候选副本、合成夹具、备份、临时日志与已完成派发材料不作为另一套产品继续保留。

| 验证范围 | 已观察结果 |
|---|---|
| 最终自动化回归 | 离线任务/Markdown/JSON检查84项、GitHub记录24项、Claude桥接40项，共148项通过；三个进程exit 0，运行期间产品未变 |
| 最终文档 | 技能元数据校验通过；198个本地引用及技能目录边界通过 |
| GitHub独立应用 | 首轮11个场景中9个通过、2个缺陷；修复后的6个针对性测试方法对应场景通过，含真实CLI入口、上游集成、隐藏越界历史、字节绑定及封存复用 |
| 早期Markdown与计划变更 | Markdown作者52项及修订后独立35＋15项通过；计划变更作者78项及修订后独立46＋28＋4项通过。这些是当时版本的历史结果，不能与最终148项简单相加 |
| 早期跨Harness及审核规则 | 桥接最终作者40项及独立20项通过；开发候选曾完成真实串行与两个前台子代理的小型示例。后续审核规则的独立应用通过；没有把候选真实调用外推为最终版本再次付费实测 |

清理时确认的实现SHA256（之后如改动须按影响重验）：

| 实现 | SHA256 |
|---|---|
| research-execution/scripts/research_infra.py | `4a61aeede9de90d0773a0fe9a43451ae91a343da394a94218810e90a3b133398` |
| research-execution/scripts/markdown_tasks.py | `447ccffddd8d583d832bd7e6d403d11e926461df18e0b621e6ed803b6a5a4ef9` |
| research-execution/scripts/module_groups.py | `22a3977e9ba104b0fe13f55ff3a5ecd4b4fc53a99a790584270af8be378965d8` |
| integrations/github/record.py | `2cebb684b55ca17f8fcc339d2001b6ac6c99d3a3c601ffc6a3aef3c98508a087` |
| integrations/claude-code/bridge.py | `0d8a17733b1b47614d2d7d23cf349928b454a2e0a7600ac65d3ea2b72846c231` |
| integrations/claude-code/process_scope.py | `d92913c0430cf874eb2797bb0208e7dfa7ad9c7c6aded08ce02932a0ad0e3cb5` |

历史独立报告与运行细节在清理后不再保留原始文件；本节是经核对的精简结果记录，不冒充完整原始证据。现有软件回归可由随附测试重新运行。真实GitHub仓库仍未指定，尚未做真实创建/推送/合并演练；科学正确性与长期效率不由这些检查认证。

清理执行状态：本次对已核对的C盘过程目录与已完成派发文件发起删除，但自动审批在命令启动前拒绝，仅返回`blocked by policy`，未提供更具体原因。因此本次并未删除这些文件，也未改用其他执行方式绕过拒绝；已准备限定目标、默认只检查的本地清理脚本供用户手动运行。本节保留此未完成状态，不将清理计划写成已经完成。
## 提交史

- 2026-11-01 68c8078 chore: 初始化 research-max 仓库（README、AGENTS、.gitignore）
- 2026-11-01 bd1f16d feat: 迁入 paper-writing 技能并与源库 v1.6—v1.8 完成分叉调和
- 2026-11-01 0a83ff3 feat: 新增 research-execution 技能（流程关卡、数据、推进、实验、分析、归档与检查工具）
- 2026-11-01 f804034 feat: 新增 report-writing 技能（非论文文体 R1—R5 与风格契约卡）
- 2026-11-01 f3a2fec feat: 新增 research-topic 技能（四步法、问题论证、精读 P1—P9）
- 2026-11-01 42e0a13 docs: 补全迁移说明与技能索引
- 2026-11-01 891806a feat: 补齐总则、项目配置域、分歧处理与 SOURCES 来源边界，实现仓库完全自包含
- 2026-11-12 583567f feat: research-topic 调研选题规则精化（按证据动态聚焦与探索行动取舍）
- 2026-11-12 66ef7c8 docs: paper-writing 修正 writing_lint 回归预期表述
- 2026-11-12 db9cc0c feat: 任务状态改用 Markdown 权威载体并支持计划调整同步任务
- 2026-11-12 56a31d6 feat: 新增跨Harness任务执行与GitHub模块记录能力（integrations 显式例外）
- 2026-11-12 64a4972 feat: 新增深度调研与文献综合规范（D1—D8）与近邻命中的处置规则
- 2026-11-12 5865a04 feat: 新增科研绘图生产规范（F8—F14）
- 2026-11-12 ce19ac0 docs: 顶层索引与 SOURCES 登记第一期三项新规则来源
- 2026-11-12 cc049bb feat: 审稿修回补强（意见路线图与回复信）与统计报告完整性清单
- 2026-11-12 af43b43 feat: 投稿阶段要求差异核对与发表阶段版本分存
- 2026-11-12 c95e157 feat: 审稿意见解读排序与修回可行性评估（源自 Rebuttal-Skill 对标）
- 2026-11-12 e6a19d6 feat: 吸收克隆件对标增量（D域检索工艺、W域写作判据、修回优先级）
- 2026-11-12 f2ffeba feat: zotero-bilingual 0.4.0——内核更换 BabelDOC 本地引擎，一键完整性重做
- 2026-11-12 792e37f fix: package_release 允许 0.4.0 运行包携带 BabelDOC/onnxruntime 本地引擎
- 2026-11-15 98fda65 feat: 吸收 lieflat-less-ai-tone 成稿去AI味对标增量
- 2026-11-18 a865143 feat: 全文获取硬前提与前沿覆盖倾斜（D1/D8/P3 链路补强）
- 2026-11-18 067b79d refactor: 移除 zotero-bilingual 集成，插件独立为 transfer-plus 仓库
- 2026-11-20 b902212 feat: 新增 turn-report 逐轮汇报技能（T1—T7）
- 2026-11-20 97c2a8f docs: README 按模块功能描述技能，不列内部规则编号
- 2026-11-20 137a7fb docs: 新增项目侧 AGENTS.md 模板与技能搭配说明
- 2026-11-20 cd50137 feat: 新增 effort-guard 投入与止损技能并接入基座
- 2026-11-20 c46c03b fix: reply_lint 把 AGENTS/README/SOURCES 等文件名排除在缩写检查外
- 2026-11-21 99ae25f feat: 新增 figure-craft 科研图件技能并从 paper-writing 迁出绘图规则
- 2026-11-21 e679f0f fix: reply_lint 把 FIG 编号与 SKILL 文件名排除在缩写检查外
