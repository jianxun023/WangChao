# 三维 Maxwell 传输特征值研究

研究结构保持的神经降阶方法，基于Maxwell数值计算论文与任务型神经元论文。

当前结果见 [第五轮研究报告](research/results/stage5_report.md)：用等数量谱点分布U/V与物理残差R/边界目标T作二因素对照，20模型全部固定评价第500步，包含26空间统一评价。验证选择为residual_spread。三个新源点与已知持续谱的五种子平均最大相对误差：RU：源91.184%、边界80.561%、η0.993%；RV：源57.913%、边界44.364%、η1.027%；TU：源79.461%、边界63.165%、η1.043%；TV：源82.149%、边界71.330%、η1.160%。新20模型中，五根全部达到0.1%且无额外根为0/20。TV有3/5模型出现额外根，种子102/103/105分别多出3/1/1根；匹配误差不包含这些额外根。

完整方案、定理/引理证明和全部记录见 [研究档案](research/README.md)。历史报告：[第四轮](research/results/stage4_report.md)、[第三轮](research/results/stage3_report.md)、[第二轮](research/results/stage2_report.md)、[第一轮](research/results/stage1_report.md)。上传范围与校验见 [发布说明](research/PUBLICATION.md)。

已实现Nédélec参考、直接传输谱、阻抗源算子、边界保留POD、实值兼容神经空间、可微Schur求解、完整残差/自适应方向和全阶训练教师辅助的边界源差目标。N10说明同空间降阶对偶残差退化，N11给出点态逆扰动界；完整公式/假设/证明随运行归档。

累计78次独立运行，前四轮56次字节不变。主/诊断最优/最后权重、优化器、曲线、二因素配对差、原始谱/场/极点和哈希完整保留。有限点或浮点诊断不等于连续谱/全轮廓认证。完整VSR、FiLM/FNO/PENN比较、跨网格泛化未执行。

依赖见requirements-reference.txt与requirements-neural.txt，复现命令见阶段报告。reference/保存原MATLAB网格/源码，上游提交2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支research/maxwell-stage5，基于第四轮60b5944；历史provenance不回写。
