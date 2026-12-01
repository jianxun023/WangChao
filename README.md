# 三维 Maxwell 传输特征值研究

基于 Maxwell 数值计算论文与任务型神经元论文，研究结构保持的神经降阶方法。

当前结果见 [第四轮研究报告](research/results/stage4_report.md)：完成固定32方向、完整288方向、自适应32→96方向三个组的15次配对训练和21个空间的统一评价。验证选择为full。新源测试最大X算子相对误差的五种子均值：initial 105.89%、fixed32 105.70%、full 62.82%、adaptive 107.70%、pod 12.82%；最大匹配η误差均值：fixed32 2.023%、full 1.052%、adaptive 1.278%、pod 1.475%。新增15模型中，五根全部达到0.1%且无额外根的模型为0/15。

完整计划、定理证明、运行记录及后续要求见 [研究档案入口](research/README.md)。历史报告：[第三轮](research/results/stage3_report.md)、[第二轮](research/results/stage2_report.md)、[第一轮](research/results/stage1_report.md)。上传范围与校验见 [发布说明](research/PUBLICATION.md)。

已实现三维Nédélec装配、直接传输谱、阻抗源算子、边界保留POD、实值兼容神经空间、可微Schur求解、完整残差压缩与自适应最差方向。累计56次实际运行保留完整公式/证明、理论与源码快照、配置、权重/优化器、方向、原始指标及哈希。前三轮39次运行字节不变。完整VSR、FiLM/FNO/PENN比较、跨网格泛化和连续谱认证未执行；有限点罚项和浮点极点诊断不是全域证书。

复现依赖见 requirements-reference.txt、requirements-neural.txt，命令见阶段报告。reference/保存原MATLAB网格和源码，上游提交2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支research/maxwell-stage4基于第三轮提交0ef7d9d，各运行provenance和快照保持原样。
