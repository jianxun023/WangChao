# 三维 Maxwell 传输特征值研究

研究结构保持的神经降阶方法。当前见 [第六轮研究报告](research/results/stage6_report.md)：固定物理残差和谱点，独立比较清零/保留AdamW完整状态与高/低学习率幅度。验证选择reset_low。新源与持续谱的五种子平均最大相对误差为RH：源90.855%、η0.993%；RL：源57.617%、η1.093%；CH：源107.681%、η1.065%；CL：源61.223%、η1.058%。五根全部≤0.1%且无额外根为0/20候选；额外根模型0/20。

第六轮新增18次实际运行：预检1、训练15、统一新验证1、冻结测试1；另复用5个第五轮RH历史模型，20候选及5初始/POD共26空间统一评价。累计96次运行。最后共同目标高于初始的数量：{'reset_high': 3, 'reset_low': 0, 'carry_high': 5, 'carry_low': 0}。 全部主模型固定最后500步，最优自身目标仅诊断；保留全部负结果、额外根和原始数据。

[完整研究档案](research/README.md) 包含方程、理论台账、实验登记和每次不可变证明附件。新增N12的AdamW一步代数及裁剪反例、N13带Lipschitz假设的局部下降充分条件；不宣称全局优化或连续谱认证。历史 [第五轮](research/results/stage5_report.md)、[第四轮](research/results/stage4_report.md)、[第三轮](research/results/stage3_report.md)、[第二轮](research/results/stage2_report.md)、[第一轮](research/results/stage1_report.md) 保持原样。

代码、权重/优化器、501点曲线、配对/二因素统计、谱/极点/场及SHA-256均上传，见 [发布说明](research/PUBLICATION.md)。RH历史训练成本和11个不变谱文件复用明确标注；所有新源量重算。逆加权边界目标留为E041独立实验，尚未运行；完整VSR、FiLM/FNO/PENN比较与跨网格泛化未完成。

依赖见requirements-reference.txt、requirements-neural.txt，复现入口见报告。reference/保留原MATLAB资料，上游提交2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支research/maxwell-stage6，基于第五轮72c3fdc；前78次归档不变。
