# 独立 Codex CLI 接入

主持或受邀的完整研究使用[独立研究协议](../独立研究.md)的 `research`。由本端主持[所选组合](../独立研究.md#选择参与者)时，用 `codex/bridge.py research --auto`，按当轮授权添加 `--live` 和可选的 `--web`。由其他端主持时不重复启动。普通 `run` 可能返回命令明细，不把该回执交给未封存的其他参与者。以下用法中盲答只解决明确限定的问题。

调用隔离目录 `D:\Codex` 下的独立 Codex CLI，获取跨模型独立判断、证据复核或冷读者审稿。普通调用在 `--root/<run_id>/` 生成 `BRIEF.md`、`REPORT.md`、`run.json` 三份文件，不写入 `accepted` 字段。

## 命令示例

```powershell
python -B bridge.py doctor --probe
python -B bridge.py run --root <本场工作目录> --slug <短题> --mode challenge --brief BRIEF.md --blind --authorized
python -B bridge.py run --root <本场工作目录> --slug <短题> --mode verify --brief BRIEF.md --material data.csv --authorized
python -B bridge.py inspect --root <本场工作目录>
```

`inspect` 可从 runs 或具体会话目录核对新旧记录。`status` 保留历史状态，`report_integrity` 表示当前文件核验结果。缺失、改动或不可读时退出码为 1，无旧摘要时标为 `unverified`。同名任务请缩小到具体会话目录。

## 隔离语义与安全边界

- **`--blind`**：不向隔离工作区复制任何材料，仅凭 `BRIEF.md` 作答；一旦 JSONL 出现工具或命令执行事件立即终止进程并记为 `failed (tool_use_in_blind)`。
- **非 blind**：将 `--material` 复制到 `D:\Codex\workspace\<run_id>\`，记录 `commands`；命令中出现工作区与 `D:\Codex\tmp` 之外的盘符路径时，在 `flags` 中标出 `outside_path:<路径>`。
- **支持 `--image`**：接受 `png`/`jpg`/`webp`（单个 ≤20 MB），以 `-i` 传给 CLI。
- **如实声明**：read-only 沙箱只禁止写入，非 blind 时对端可读本机文件，因此只用于公开或已获授权的材料；命令审计是事后核对，不是 OS 级隔离。

## 独立实验

获准的多文件实现和执行使用[两端共用的独立实验入口](../README.md)。单独的 `experiment` 子命令与 `run --blind` 分开，实验使用新工作副本、重定向的用户配置和禁用命令联网的工作区写入设置，不回退到原用户目录。真实沙箱边界受本机配置影响。普通交接回执中 `text_only` 表示只收到文本，`readonly_command` 表示观察到成功的只读命令。

## 典型用法

- 仅需材料内构思时用 idea --blind，只给现象、约束和困惑，不给本方初判。
- 收敛主路线前：verify，附最近邻全文的关键段落，查"换名已解"。
- 实验冻结前：design，找"指标上升但机制未起作用"的反例。
- 结果反常时：verify（非 blind），附逐例结果文件，请对方自写脚本复算。
- 图件定稿前：figure --image 图.png。
- 投稿前：manuscript --blind，只给稿件与图表。
