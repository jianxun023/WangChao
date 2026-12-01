# 三维 Maxwell 传输特征值研究

三维 Maxwell 传输特征值研究，基于 Maxwell 数值计算论文与任务型神经元论文。

当前结果见 [第二轮研究报告](research/results/stage2_report.md)：已完成三类实值神经空间基的 15 次训练与冻结谱评价。第一轮参考谱与 POD 基线见 [第一阶段报告](research/results/stage1_report.md)。完整计划、定理证明、运行报告及后续记录要求见 [研究档案入口](research/README.md)。

本次上传范围、文件校验方式和历史快照说明见 [上传说明](research/PUBLICATION.md)。

已实现独立三维最低阶 Nédélec 装配、直接传输谱、阻抗源边界算子、结构检查、边界保留 POD、实值神经基训练与互易性对照。二次聚合改善教师基拟合并恢复目标根数，但当前源误差、降阶极点与谱精度仍未满足最终目标。所有实际运行有代码和理论快照、配置、模型、原始数据与哈希。完整 VSR、FiLM、端到端物理损失训练及连续谱认证尚未实施。

复现依赖在 requirements-reference.txt 和 requirements-neural.txt，运行命令在阶段报告中。reference/ 保存原始 MATLAB 网格及源码副本，其上游提交为 2d379f1c3981e17f0f01eebacc472bf0c9878a31。首轮运行保存源码快照及 SHA-256；第二轮还记录 Git 基线与工作区差异。当前分支 research/maxwell-stage2 基于已上传的首轮提交 8cd4fac。
