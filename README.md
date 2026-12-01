# 三维 Maxwell 传输特征值研究

三维 Maxwell 传输特征值研究，基于 Maxwell 数值计算论文与任务型神经元论文。

当前结果见 [第三轮研究报告](research/results/stage3_report.md)：已完成继续拟合、物理残差、残差加稳定性三个组的 15 次配对训练。物理求解层已参与反向传播，但完整边界泛化和谱精度仍未达标。前期结果见 [第二轮报告](research/results/stage2_report.md) 与 [第一轮报告](research/results/stage1_report.md)。完整计划、定理证明、运行报告及后续要求见 [研究档案入口](research/README.md)。

本次上传范围、文件校验方式和历史快照说明见 [上传说明](research/PUBLICATION.md)。

已实现三维 Nédélec 装配、直接传输谱、阻抗源算子、边界保留 POD、实值神经空间、可微 Schur 物理残差与点态稳定性训练。累计 39 次实际运行有源码/理论快照、配置、权重、优化器、原始指标与哈希。第三轮目标矩形内未发现新模型源极点，源误差下降却未带来谱位置改善，负结果完整保留。完整 VSR、FiLM、连续谱认证及跨网格泛化尚未实施。

复现依赖在 requirements-reference.txt 和 requirements-neural.txt，运行命令在阶段报告中。reference/ 保存原始 MATLAB 网格及源码副本，上游提交为 2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支 research/maxwell-stage3 基于第二轮已上传提交 3865c69；各轮历史归档不回写。
