# 10K 会话与 Arena 总榜的覆盖差异

10K 采集窗口为 2026-05-31 至 2026-12-12。对照 2026-12-23 的 Agent Capability 总榜及 Dubias fec1f13a。

32 项历史配置里，24 项与总榜同名同配置，2 项只有基础型号相同，6 项未直接对上。同配置中 18 项有指纹映射，2 项还有明确的同档数字样本。

这里只忽略英文大小写，不猜测别名或版本关系。未标档的名称一致也不能说明实际推理设置一致。“未直接对上”不表示下架。最后一列为 Dubias 参考回答数，0 表示该指纹未找到对应档位，— 表示未匹配或档位未标明。

| 10K 历史配置 | 会话数 | 总榜对照 | 对应指纹 | 同档数字样本 |
|---|---:|---|---|---:|
| Claude Fable 5.2 (high) | 312 | 同名，配置不同 | — | — |
| Claude Haiku 5.5 (High) | 313 | 同配置 | claude-haiku-5.5 | 0 |
| Claude Opus 5.5 (High) | 313 | 同配置 | claude-opus-5.5 | 0 |
| Claude Sonnet 5.5 (High) | 312 | 同配置 | claude-sonnet-5.5 | 0 |
| DeepSeek-V4-Pro (max) | 312 | 未直接对上 | — | — |
| DeepSeek-V4.1-Flash-20261017 (Max) | 312 | 同配置 | deepseek-v4.1-flash-1017 | 0 |
| Ergo 1.0 | 313 | 未直接对上 | — | — |
| GLM-5.3 (Max) | 312 | 同配置 | glm-5.3 | 0 |
| GLM-5.3-Flash | 313 | 同配置 | glm-5.3-flash | — |
| GPT-6 Luna (Max) | 312 | 同配置 | gpt-6-luna | 0 |
| GPT-6.1 Terra (Max) | 312 | 同配置 | gpt-6.1-terra | 0 |
| GPT-6.2 Astra (Max) | 313 | 同配置 | gpt-6.2-astra | 36 |
| GPT-6.2 Sol (Max) | 312 | 同配置 | gpt-6.2-sol | 36 |
| Gemini 3.8 Flash (High) | 312 | 同配置 | gemini-3.8-flash | 0 |
| Gemini 4 Carbon (high) | 313 | 同配置 | gemini-4-carbon | 0 |
| Gemini 4 Neon (high) | 312 | 同名，配置不同 | — | — |
| Gemma 4 31B | 313 | 未直接对上 | — | — |
| Grok 4.6 (xHigh) | 313 | 同配置 | grok-4.6 | 0 |
| Grok 4.7 (xHigh) | 313 | 同配置 | grok-4.7 | 0 |
| Inkling 2 Small | 313 | 同配置 | — | — |
| Kimi K3 (Max) | 312 | 同配置 | kimi-k3 | 0 |
| LongCat 2.0 | 312 | 未直接对上 | — | — |
| MiMo-V2.6-Flash | 312 | 同配置 | mimo-v2.6-flash | — |
| MiMo-V2.6-Pro | 313 | 同配置 | mimo-v2.6-pro | — |
| MiniMax-M2.7 | 312 | 未直接对上 | — | — |
| MiniMax-M3 | 313 | 同配置 | — | — |
| Mistral Large 4 | 312 | 同配置 | — | — |
| Muse Ember (Max) | 313 | 未直接对上 | — | — |
| Muse Wonder (Max) | 313 | 同配置 | muse-wonder | 0 |
| NVIDIA-Nemotron-3.5-Super-VL-120B-A12B (NVFP4) | 312 | 同配置 | — | — |
| Qwen3.7-Max | 313 | 同配置 | — | — |
| Qwen3.8-Max | 313 | 同配置 | — | — |

来源为 LMArena [10K 发布清单](https://huggingface.co/datasets/lmarena-ai/agent-arena-10k/raw/98b397aca56e6214c37f9c3c86c359be25511136/release_manifest.json) 和 [Agent Capability 总榜](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)），按配置名称与[固定版本的映射表](https://raw.githubusercontent.com/wpuu/modelf/46f248f2c37fbfc69e69b91519b2aec8cb12850d/arena/mapping/coverage.json)对照。未复制会话和文件。
