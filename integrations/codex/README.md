# 独立 Codex CLI 接入

调用隔离目录 `D:\Codex` 下的独立 Codex CLI，获取跨模型独立判断、证据复核或冷读者审稿。每次运行在 `--root/<run_id>/` 生成 `BRIEF.md`、`REPORT.md`、`run.json` 三份文件，不写入 `accepted` 字段。

## 命令示例

```powershell
python -B bridge.py doctor --probe
python -B bridge.py run --root <讨论目录>/<对象>/runs --slug <短题> --mode challenge --brief BRIEF.md --blind --authorized
python -B bridge.py run --root <讨论目录>/<对象>/runs --slug <短题> --mode verify --brief BRIEF.md --material data.csv --authorized
python -B bridge.py inspect --root <讨论目录>/<对象>/runs
```

## 隔离语义与安全边界

- **`--blind`**：不向隔离工作区复制任何材料，仅凭 `BRIEF.md` 作答；一旦 JSONL 出现工具或命令执行事件立即终止进程并记为 `failed (tool_use_in_blind)`。
- **非 blind**：将 `--material` 复制到 `D:\Codex\workspace\<run_id>\`，记录 `commands`；命令中出现工作区与 `D:\Codex\tmp` 之外的盘符路径时，在 `flags` 中标出 `outside_path:<路径>`。
- **支持 `--image`**：接受 `png`/`jpg`/`webp`（单个 ≤20 MB），以 `-i` 传给 CLI。
- **如实声明**：read-only 沙箱只禁止写入，非 blind 时对端可读本机文件，因此只用于公开或已获授权的材料；命令审计是事后核对，不是 OS 级隔离。

## 典型用法

- 新课题或卡住时：idea --blind，只给现象、约束和困惑，不给本方初判。
- 收敛主路线前：verify，附最近邻全文的关键段落，查"换名已解"。
- 实验冻结前：design，找"指标上升但机制未起作用"的反例。
- 结果反常时：verify（非 blind），附逐例结果文件，请对方自写脚本复算。
- 图件定稿前：figure --image 图.png。
- 投稿前：manuscript --blind，只给稿件与图表。
