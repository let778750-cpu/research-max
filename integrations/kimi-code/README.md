# Kimi Code CLI

[组合与主持](../独立研究.md#选择参与者)沿用当前对话。Kimi Code 可受邀或用 `kimi-code/bridge.py research` 主持。用 `research --list` 查看本地候选。例子中的 K3.1 Pro 对应订阅 ID `k3.1-pro`，`effort` 可选 `max`。可用型号与档位取自本机登录后的配置。

桥接器从 `KIMI_CODE_HOME` 定位现有官方订阅，优先使用同级 npm 安装和专用 Node。通过 [CLI 非交互入口](https://www.kimi.com/code/docs/en/kimi-code-cli/reference/kimi-command.html)的标准输入发送整包。每次建立空工作目录、独立配置与会话，只临时引用登录存储，退出即清理。用户的模型偏好、会话、MCP 和技能目录保持原样。需要登录时在日常终端使用 `kimi login`。

日常讨论没有原生工具。获准 `--web` 时，独立取证阶段可使用 `WebSearch` 和 `FetchURL`。本路仍可查阅获准原件并请求公共只读 SQL 计算。Kimi 入口不执行工作区命令。会话隔离不等同于操作系统沙箱，账户和实际型号按可观察回执核实。
