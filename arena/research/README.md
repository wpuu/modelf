# Arena 10K 对模型探测的实际帮助

**建议默认只显示最相似的型号。** 本次对照没有提供给匿名会话标注 Max 或 Medium 的依据。保留 Dubias 的原始排序，历史榜单、工具调用和工作区容量不加分也不扣分。

## 公开数据能回答什么

[逐项对照表](coverage.md) 使用官方 [10K 发布清单](https://huggingface.co/datasets/lmarena-ai/agent-arena-10k/blob/98b397aca56e6214c37f9c3c86c359be25511136/release_manifest.json) 和 2026-12-23 的 [Agent Capability 总榜快照](https://github.com/wpuu/modelf/blob/46f248f2c37fbfc69e69b91519b2aec8cb12850d/arena/catalog/latest.json)。共 32 项历史配置，其中 24 项能直接对上榜单，18 项还映射到 Dubias 指纹。三方同时有明确同档标签的只有 GPT-6.2 Astra Max 和 GPT-6.2 Sol Max。这里统计的是标签覆盖情况，没有测量识别准确率。

- 10K 每个模型只有 312 或 313 个会话。这种近乎均衡的分配不代表实际用户抽到不同型号的概率。不能把历史样本占比用作排名权重。
- 10K 将 Claude Fable 5.2 和 Gemini 4 Neon 标为 High，后一期榜单分别列为 Max、xHigh。不能据此认定型号与档位永久绑定，也不能断言旧档位已经停用。
- 10K 没有 GPT-6.3 Astra。对照时不可拿 6.2 的会话代替。Dubias 中 6.3 的 [Low、xHigh、Max 探索](../../effort/研究报告.md) 缺少 Medium，不能推断 Medium 对 Max 的区分表现。

## 哪些信号可以使用

[工具调用汇总表](metadata/model_tool_calls.csv) 覆盖 10,000 个会话和 470,950 次工具调用。以 GPT-6.2 Astra Max 为例，每会话平均 36.72 次，GPT-6.2 Sol Max 为 42.99 次。均值不能说明单次会话的模型身份，也无法量化两者的分布重叠。[统计方法和限制](metadata/README.md)

| 观察 | 建议处理 | 理由 |
|---|---|---|
| 当前数字题明确由代码或计算器生成 | 排除受影响的回答，提示这道题需要重答 | 序列反映工具行为，可能掩盖模型偏好 |
| 会话之前使用过工具 | 不因此否定后续回答 | [Agent Mode](https://help.arena.ai/articles/5432423882-how-to-use-agent-mode) 自带多种工具，历史调用不说明当前数字由工具生成 |
| 工作区显示 128 MB 或 1024 MB | 不用于型号或档位判断 | 未查到官方的配额与型号对照。文件实际大小、[上传上限](https://help.arena.ai/articles/5595418316-arena-how-to-file-upload)和工作区配额是不同指标 |
| 同一个指纹对应两个名称 | 同时显示两个名称，解释无法细分 | 例为 GPT-6 Astra 与 GPT-6.1 Sol，强行取一个会造成误导 |
| 榜单缺少某型号或只列一个档位 | 保留原有候选，不推断档位 | 榜单是特定时期的配置统计，不能确认某次会话实际使用的设置 |

## 面向普通用户的建议文案

- 正常结果显示「最像 GPT-6.3 Astra」，附一句「只比较已收录的模型」。详情按需列出其他候选、数据日期和可用证据。
- 共用指纹显示「可能是 GPT-6 Astra 或 GPT-6.1 Sol，这次无法区分」。
- 检测器拒绝排名时显示「这组数字无法可靠判断型号」，保留具体原因。缺少可用的校准参数时不显示百分比。
- 没有档位证据时隐藏档位字段，不增加补测步骤。需要了解档位的用户可自行展开官方榜单资料，资料不作为本次识别结论。

以上是研究建议，未改动评分、自动同步配置或浏览器扩展。数值判定沿用 [Dubias 原版说明](../../upstream/docs/content/docs/principles/ranking.mdx)。[10K 数据卡](https://huggingface.co/datasets/lmarena-ai/agent-arena-10k) 区分用户提示词与各供应商输出的使用条件，本目录仅发布聚合统计及来源。
