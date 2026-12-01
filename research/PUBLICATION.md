# 第一阶段实验结果上传说明

日期 2026-12-01。目标仓库 jianxun023/WangChao，分支 research/maxwell-stage1，基于提交 2d379f1c3981e17f0f01eebacc472bf0c9878a31 添加研究成果。

## 上传内容

- 第一阶段研究报告、图表及绘图数据。
- 六份研究/理论主文、实验规范、模板及登记表。
- 五次实际运行的报告、预注册、配置、原始指标、日志、源码快照、理论快照与状态。
- 原始网格、矩阵、特征向量、POD 快照和空间基等 NPZ 数据。
- Python 参考实现、运行与汇总脚本、依赖版本。
- 两篇参考论文与上游 MATLAB 三维代码的原样副本。

五次运行的目录和文件内容保持原样，其 snapshot_manifest.json 与 output_manifest.json 均逐项通过 SHA-256 核验。实验生成时尚无源码提交，因此历史 provenance.json 的 code_commit 为 null，复现依据是其代码快照和哈希，上传时不回填或改变该历史记录。

最大的新增单文件小于 20 MB，原始数据直接保存在 Git 中。两个本地汇总 ZIP 与本次上传的分散文件重复，因此未放入提交。Python 字节码与字体缓存也未上传。上游已有的 MATLAB 程序、矩阵和论文保持不变。

## 校验

在仓库根目录执行

~~~sh
sha256sum -c research/archive_manifest.sha256
~~~

该清单覆盖本次上传的研究文件，不包含清单自身，也不重列上游原有文件。旧的本地资料包清单保存在 releases/stage1_local_archive_manifest.sha256，仅用于识别此前本地打包版本，不作为本分支的文件存在性清单。

每次实验还提供独立的理论/源码快照清单与输出清单。校验统计记录在 publication_validation.json。完整复现命令见 results/stage1_report.md。

## 结论范围

已完成三维参考谱、结构核验和 POD/互易性对照。尚未训练神经网络或 VSR，尚未给出连续谱收敛与全轮廓区间认证。粗轮廓计数错误和低维 POD 误差较大的记录均已保留。
