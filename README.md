# wpuu-model-f

## Dubias 模型指纹库镜像

本仓库独立维护 [Ikaleio/Dubias](https://github.com/Ikaleio/dubias) 的完整 Git 文件快照。上游代码与数据按原始精度保留，未修改评分、候选重排或校准参数。

- [快照清单](SNAPSHOT.json) 记录上游提交、目录哈希、模型列表、每个文件的大小和 SHA-256。同步时间为 UTC。
- [完整数据](upstream/data/) 包含参考回答、统计库、冻结检测器、采样题和分词器数据。[检测算法](upstream/shared/) 与 [独立评估](upstream/holdout/) 同步保留。
- [同步状态](https://github.com/wpuu/modelf/actions/workflows/sync-dubias.yml) 每 6 小时检查一次，计划北京时间 02:17、08:17、14:17、20:17。GitHub 可能延迟调度，公开仓库连续 60 天没有活动时可能停用定时任务。

每次固定上游 main 的单个提交，校验模型顺序、参考数据绑定关系和完整 Git 目录哈希。校验通过才发布，失败时保留上次快照。上游工作流仅作为文件归档。外部托管的发布附件及采样归档保留上游索引链接。

使用时先取得本仓库某个提交的清单，再按同一个本仓库提交读取文件，避免混用版本。清单中的 commit 是上游提交。镜像一致性不代表对未知模型的识别准确率，候选排名仅反映与库内样本的相似程度。

原项目版权及许可见 [MIT License](upstream/LICENSE) 及各文件附带的第三方声明。相关说明见 [Dubias 中文文档](upstream/README.zh-CN.md)。
