# 跨模型研究与独立实验

可用端与组合示例见[选择参与者](独立研究.md#选择参与者)。由当前平台的模型拟题，使用当前平台的 `research --auto` 组织新场次。只有显式 `--live` 才派发真实客户端。`--progress` 可查看进度。手动通道继续支持按次交接。研究者的授权、工具权限和真实客户端接通情况应逐项核实。

## 两端独立实验

[Codex](codex/README.md) 和 [Antigravity](antigravity/README.md) 共用下面两个可选命令。只讨论、核对一张表、交付候选文本时沿用原入口。这里的执行路径已用模拟客户端做离线验证，真实客户端能否按期望执行须按实际版本核对。

## 一个例子

在对应接入目录执行。示例中的 `$root` 是本场材料和回执目录，放有 `问题.md`、`数据.csv`。按 research-execution 的《跨Harness交接》写五栏问题。`$work` 是已获准承载本次副本的独立临时位置，与存档目录互不包含，祖先无项目或规则标记。两路使用不同的 `$id`。工作位置不符合项目存放约定时，不在其他位置自行暂存。

```powershell
python -B bridge.py prepare-experiment --root $root --id $id --work $work --brief 问题.md --input 数据.csv --artifact solve.py --artifact result.csv
```

准备阶段不启动外部模型。查看本路 `BRIEF.md` 和返回的清单，核对实际输入、预期输出、模型、工作位置、允许的操作和时间。输入可不提供或重复添加，输出列出要收回的脚本与结果。文件名不带目录，采用 UTF-8 文本，输入和输出各合计最多 16 MiB。处理更大的实验先确认数据访问和执行环境。`--model` 和 `--timeout` 在准备时指定，默认 480 秒，最长 600 秒。

仅在实际获准调用且材料可分享时，将本路核对过的 `approval` 赋给 `$key`。哈希只核对版本。Codex 使用已配置的独立安装，Antigravity 从 `AGY_EXE` 或 PATH 查找官方客户端。只有下一段第一条命令会启动实验。

```powershell
python -B bridge.py experiment --root $root --id $id --approve $key --authorized --public
# 两端各用原来的 inspect 入口
python -B bridge.py inspect --root $root --run $id   # Codex
python -B bridge.py inspect --root $root --id $id    # Antigravity
```

## 如何比较两路

- 需要并发时，主持端在两个独立终端同时启动各自已批准的 `experiment`，分别限时。先保存各路首份成果，另一端完成或明确结束后再交流。顺序运行也可独立复核。比较耗时应避开资源争用。
- 回执中的 `request.inputs` 核对共同输入，`execution` 记录本机观察到的命令事件。仅在同一时基下两路都有可辨认的开始和结束、实际任务区间交叠时，才有并发依据。缺开始事件或事件延迟无法区分时，如实标为未证实。
- `returned` 和 `autonomous_workspace_exec` 表示收到成功命令事件、报告和约定产物。它们不证明算法正确或每个样本都由所交代码算出。结合 `artifacts/`、指令和结果逐题核对。仅生成代码、由主持者代跑时，在原问题归纳注明执行者与版本，不改写对端回执。
- 未完成、权限拒绝或事件不足时查看 `run.json` 的原因。一次编号只试一次。仅在排清原因且仍有授权时准备新尝试。存档保留本场输入与运行目录的相对位置，复查无需原临时目录。脚本只作为待审材料，桥接器不会在主持端自动执行它。
- 运行入口要求沙箱内工作。独立目录和命令事件无法证明双方互不可读。禁传保留测试、其他答案、凭据、研究记忆与未获准材料。需要强隔离时先验证真实边界。不满足条件则保留讨论或只读核查。
