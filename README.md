# 三维 Maxwell 传输特征值研究

三维 Maxwell 传输特征值研究，基于 Maxwell 数值计算论文与任务型神经元论文。

当前结果见 [第一阶段研究报告](research/results/stage1_report.md)。完整计划、定理证明、运行报告及后续记录要求见 [研究档案入口](research/README.md)。

本次上传范围、文件校验方式和历史快照说明见 [上传说明](research/PUBLICATION.md)。

已实现独立三维最低阶 Nédélec 装配、直接传输谱、阻抗源边界算子、结构检查、边界保留 POD 与互易性对照。所有实际运行有代码和理论快照、配置、原始数据与哈希。神经网络训练和 VSR 尚未实施。

复现环境依赖在 requirements-reference.txt，运行命令在阶段报告中。reference/ 保存原始 MATLAB 网格及源码副本，其上游提交为 2d379f1c3981e17f0f01eebacc472bf0c9878a31。实验生成时工作区尚无本地源码提交，因此每次运行保存了源码快照及 SHA-256；本分支将这些历史记录连同结果一起归档。
