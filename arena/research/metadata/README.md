# Agent Arena 10k 元数据分析（2.3）

## 来源与范围

- 官方数据集：[lmarena-ai/agent-arena-10k](https://huggingface.co/datasets/lmarena-ai/agent-arena-10k)，固定版本 `98b397aca56e6214c37f9c3c86c359be25511136`；[发布清单](https://huggingface.co/datasets/lmarena-ai/agent-arena-10k/raw/98b397aca56e6214c37f9c3c86c359be25511136/release_manifest.json)，build `20261216T152946Z`，schema `0.25.0`，时间窗口 2026-05-31 至 2026-12-12。
- 官方说明用户提示词采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，模型输出受各提供商条款约束。本分析只使用 LMArena 官方发布清单的模型级统计，未使用会话内容或文件内容。
- `aggregate.py` 读取固定版本清单，仅输出模型、机构、会话数、工具调用总数和每会话平均调用次数至 `model_tool_calls.csv`。每会话平均调用次数 = 模型工具调用总数 / 模型会话数。

## 结果与边界

- 32 个模型合计 10,000 个会话、470,950 次工具调用；各模型 312 或 313 个会话，数据集按模型近似均衡采样，不代表实际使用量。
- 每会话平均调用数最低为 Gemma 4 31B（19.87），最高为 GLM-5.3 (Max)（82.71）。调用次数受任务组合与工作方式影响，不表示成功率或能力排名。
- 官方 sessions schema 有 `primary_intent`、`languages`、`n_tool_calls` 和 `n_errors`，但本次远程列裁剪尝试未完成；发布清单没有每模型有工具调用会话数、错误会话数、任务或语言分布。因此无法计算有工具调用比例、错误比例或任务构成对比，不能将每会话平均调用数当成调用比例。未下载完整会话作为替代。
- 官方 schema 未列 Workspace 配额字段；`turns.workspace` 描述文件路径、媒体类型、哈希和状态，不能推断容量、已用额度或剩余额度。
- 数据取样范围、标签及错误定义以官方说明为准；这里的统计属于观察性描述，不能推断因果或排名。
