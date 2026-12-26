# wpuu-model-f

## Arena 公开配置与档位研究

- [Arena 10K 研究与结果展示建议](arena/research/) 对照历史会话配置、官方榜单和 Dubias 的样本覆盖，说明哪些信号可用于提醒用户，哪些信息无法确认档位。
- [官方配置与指纹覆盖对照表](arena/mapping/README.md) 列出 Arena 型号、公开档位、对应的 Dubias 指纹和同档回答数。[机器可读对照表](arena/mapping/coverage.json) 还保留每个身份的参考档位分布和 Dubias 版本。
- [榜单快照](arena/catalog/latest.json) 取自 [LMArena 官方数据集](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset) 的 Agent Capability 总榜。原榜单采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。这里筛选总榜、拆分型号与档位，保留原名和来源，按榜单发布日期记录[增删和变化](arena/history/)。首次记录是基线，不代表所有型号都在当天首次发布。
- [同步任务](https://github.com/wpuu/modelf/actions/workflows/sync-arena.yml) 计划北京时间 02:37、08:37、14:37、20:37 检查，和 Dubias 错开 20 分钟。每次也按当前参考库重算对照表。榜单和映射一同发布，失败时保留此前的公开版本。
- [GPT-6.3 Astra 档位研究](effort/研究报告.md) 是基于指定版本的离线分析，不随榜单自动改写。榜单有某个档位只说明该配置公开参与过评估。样本档位来自请求设置，无法证明某次会话的真实档位。研究结果不参与 Dubias 打分。

## Dubias 模型指纹库镜像

本仓库独立维护 [Ikaleio/Dubias](https://github.com/Ikaleio/dubias) 的完整 Git 文件快照。上游代码与数据按原始精度保留，未修改评分、候选重排或校准参数。

- [快照清单](SNAPSHOT.json) 记录上游提交、目录哈希、模型列表、每个文件的大小和 SHA-256。同步时间为 UTC。
- [完整数据](upstream/data/) 包含参考回答、统计库、冻结检测器、采样题和分词器数据。[检测算法](upstream/shared/) 与 [独立评估](upstream/holdout/) 同步保留。
- [同步状态](https://github.com/wpuu/modelf/actions/workflows/sync-dubias.yml) 每 6 小时检查一次，计划北京时间 02:17、08:17、14:17、20:17。GitHub 可能延迟调度，公开仓库连续 60 天没有活动时可能停用定时任务。

每次固定上游 main 的单个提交，校验模型顺序、参考数据绑定关系和完整 Git 目录哈希。校验通过才发布，失败时保留上次快照。上游工作流仅作为文件归档。外部托管的发布附件及采样归档保留上游索引链接。

使用时先取得本仓库某个提交的清单，再按同一个本仓库提交读取文件，避免混用版本。清单中的 commit 是上游提交。镜像一致性不代表对未知模型的识别准确率，候选排名仅反映与库内样本的相似程度。

原项目版权及许可见 [MIT License](upstream/LICENSE) 及各文件附带的第三方声明。相关说明见 [Dubias 中文文档](upstream/README.zh-CN.md)。
