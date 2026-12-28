# 领域基座模板（base-template）

“领域基座”是研究者自己在本地维护的**私有研究工作区**：放领域问题、多个研究项目（各自的 `PLAN.md` 设计与 `TASKS.md` 进度）、中央文献库、领域确定性工具（如仿真或数值求解框架），以及可选的研究记忆库与投稿经验库，并通过 junction / symlink 挂载 `research-max` 的七项技能。`research-max` 提供公开、领域中性、证据优先的方法；基座保存你的私有数据、证据、断点与项目状态。

## 与 `project-agents/` 的区别

| 目录 | 适用对象 | 提供什么 |
|---|---|---|
| `project-agents/` | 单个研究项目或任意已有目录 | 约 45 行的薄常驻共同规范 `AGENTS.md` 与接入说明；不含目录骨架、文献库契约或挂载工具 |
| `base-template/` | 一整套本地“领域基座”工作区 | 多项目索引、中央文献库接口契约、可选研究记忆与投稿经验库、客户端共用入口、隔离讨论约定与技能扁平挂载脚本 |

两者可搭配使用：基座根目录的 `AGENTS.md` 直接复制自 [project-agents/AGENTS.md](../project-agents/AGENTS.md)，项目接入原则见 [project-agents/README.md](../project-agents/README.md)。若只给单个项目接入规范，不必复制整套基座骨架。

## 推荐目录布局

```text
<基座根目录>/
├── AGENTS.md                   # 从 research-max 的 project-agents/AGENTS.md 复制的共同规范
├── README.md                   # 由 workspace-README.template.md 复制并填写的项目约定与目录地图
├── GEMINI.md                   # 可选：Gemini CLI / Antigravity 补充规范（复制自本目录 GEMINI.md）
├── .claude/
│   ├── CLAUDE.md               # Claude Code 入口：含 @../AGENTS.md，引入根规范
│   └── skills/<name>           # 由 link_skills.py 挂载的七项技能（junction / symlink，或 --copy 副本）
├── .agents/
│   └── skills/<name>           # 同上，供读取 .agents/skills 的客户端使用
├── projects/                   # 多项目索引与各研究项目（README.md / PLAN.md / TASKS.md / 过程记录/ 隔离讨论/）
├── literature/                 # 中央文献库：catalog.json、条目原件、fulltext.md、conversion.json
├── memory/                     # 可选：研究记忆层节点与线索游标索引
├── experience/                 # 可选：投稿与评审经验案例库
├── archive/                    # 可选（自行新建）：只读历史归档与冻结材料
└── tools/                      # 可选（自行新建）：领域确定性工具（仿真、数值求解、数据处理等）
```

- **根规范与客户端入口**：根目录只需一份 `AGENTS.md`。`.claude/CLAUDE.md` 里写 `@../AGENTS.md` 引入根规范——这是 Claude Code **相对于 `.claude/` 目录**解析的导入语法，指向 `<基座根目录>/AGENTS.md`。若某客户端只在根目录查找 `CLAUDE.md`，可自行新建根 `CLAUDE.md` 写入 `@AGENTS.md` 作转发，不要把共同规范复制成多份。
- **目录名可自定义**：`projects/`、`literature/`、`memory/`、`experience/` 可按习惯改为中文名（如 `研究项目/`、`参考文献/`、`研究记忆/`、`投稿经验/`），改后同步根 `README.md` 的目录地图及各处引用路径即可。`.claude/skills/` 与 `.agents/skills/` 是客户端约定的技能发现路径，请勿改名。

## 5 分钟上手（6 步）

> 下文命令中的 `<...>` 全部是占位符，执行前请连同尖括号一起替换为真实路径或取值（保留尖括号会被 shell 当作重定向符）。
> PowerShell 与 bash 两组命令任选其一执行；每组内未注明“可选”的复制命令可按需取舍。

### 1. 放置 `research-max` 并准备基座目录

克隆或复制 `research-max` 到本地位置（记为 `<research-max路径>`），并准备你的基座目录 `<基座根目录>`。也可以直接使用已有的 `research-max` 本地副本，不必另克隆。

PowerShell：
```powershell
New-Item -ItemType Directory -Force "<基座根目录>" | Out-Null
# 若尚未获取 research-max，可执行：git clone <research-max仓库URL> "<research-max路径>"
```

macOS / Linux bash：
```bash
mkdir -p "<基座根目录>"
# 若尚未获取 research-max，可执行：git clone <research-max仓库URL> "<research-max路径>"
```

### 2. 复制根 `AGENTS.md` 与客户端入口

PowerShell：
```powershell
Copy-Item "<research-max路径>\project-agents\AGENTS.md" "<基座根目录>\AGENTS.md"
New-Item -ItemType Directory -Force "<基座根目录>\.claude" | Out-Null
Copy-Item "<research-max路径>\base-template\.claude\CLAUDE.md" "<基座根目录>\.claude\CLAUDE.md"
Copy-Item "<research-max路径>\base-template\GEMINI.md" "<基座根目录>\GEMINI.md"
```

macOS / Linux bash：
```bash
cp "<research-max路径>/project-agents/AGENTS.md" "<基座根目录>/AGENTS.md"
mkdir -p "<基座根目录>/.claude"
cp "<research-max路径>/base-template/.claude/CLAUDE.md" "<基座根目录>/.claude/CLAUDE.md"
cp "<research-max路径>/base-template/GEMINI.md" "<基座根目录>/GEMINI.md"
```

`GEMINI.md` 不需要时可跳过。已有自己的 `AGENTS.md` 时，请按差异合并，保留基座已有的暂停范围、证据与授权约定，不要直接覆盖。

### 3. 复制根 `README.md`

PowerShell：
```powershell
Copy-Item "<research-max路径>\base-template\workspace-README.template.md" "<基座根目录>\README.md"
```

macOS / Linux bash：
```bash
cp "<research-max路径>/base-template/workspace-README.template.md" "<基座根目录>/README.md"
```

### 4. 按需复制子目录骨架

`projects` 与 `literature` 建议复制；`memory`（研究记忆）与 `experience`（投稿经验）可选，不需要就不复制。

PowerShell：
```powershell
Copy-Item -Recurse "<research-max路径>\base-template\projects" "<基座根目录>\projects"
Copy-Item -Recurse "<research-max路径>\base-template\literature" "<基座根目录>\literature"
# 可选：
Copy-Item -Recurse "<research-max路径>\base-template\memory" "<基座根目录>\memory"
Copy-Item -Recurse "<research-max路径>\base-template\experience" "<基座根目录>\experience"
```

macOS / Linux bash：
```bash
cp -R "<research-max路径>/base-template/projects" "<基座根目录>/projects"
cp -R "<research-max路径>/base-template/literature" "<基座根目录>/literature"
# 可选：
cp -R "<research-max路径>/base-template/memory" "<基座根目录>/memory"
cp -R "<research-max路径>/base-template/experience" "<基座根目录>/experience"
```

复制后把 `memory/threads-INDEX.template.md` 另存为正式索引文件（如 `threads-INDEX.md`，文件名自定并登记到根 `README.md`），`experience/case-review.template.md` 保留作空白母版，新建案例时另存填写。`archive/` 与领域 `tools/` 按需自行新建。

### 5. 先 `--check` 只读检查，再挂载技能

在 `research-max` 仓库根目录运行（`link_skills.py` 也可用绝对路径调用）：

PowerShell：
```powershell
python base-template/link_skills.py --root <基座根目录> --check
python base-template/link_skills.py --root <基座根目录>
```

macOS / Linux bash：
```bash
python3 base-template/link_skills.py --root <基座根目录> --check
python3 base-template/link_skills.py --root <基座根目录>
```

`--check` 只读校验、不写文件；正式命令把七项技能分别挂载到 `.claude/skills/<name>` 与 `.agents/skills/<name>`（Windows 优先创建无需管理员权限的 junction，失败时尝试 symlink；POSIX 用 symlink）。可选参数：`--copy` 复制技能目录代替链接（不可在链接环境或不支持链接时使用），`--skills <名称>...` 只挂载指定技能，`--unlink` 卸载本工具清单记录的技能挂载。脚本不会覆盖已存在的真实目录或指向别处的链接。完整说明见 [link_skills.py](link_skills.py) 内帮助。

**`.gitignore` 提醒**：脚本会自动确保基座 `.gitignore` 包含 `/.claude/skills/`、`/.agents/skills/` 与 `/.research-max-links.json`。若基座纳入 Git 管理，请核对这些条目存在，避免把本机链接或技能副本提交入库；中央文献库原件、未发表证据和私有数据是否入库或推送远端，请单独按版权与保密要求决定。

### 6. 填写占位符并核对入口

打开根 `README.md`、各子目录 `README.md` 与 `GEMINI.md`，把所有 `<尖括号占位符>` 替换为本机实际配置，暂不启用或未知的项填 `null`；按本机客户端在根 `README.md` 的“隔离讨论”表登记可选客户端与本机入口，不填真实型号也可运行。最后在宿主客户端中确认能读到根 `AGENTS.md` 与根 `README.md`。

更完整的搭配原理、多模型协作与交接说明见 [完整基座搭配指南](../docs/pairing-with-base.md)。
