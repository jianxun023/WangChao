# 三维 Maxwell 传输特征值研究

2026-12-04最新进展：[同空间投影与数据对照](research/results/u1_projection_20261204/README.md)。E046/E047新增2次运行、14个案例，累计114次；没有新训练。保持576维试探空间不变，三个预设逆移位测试空间均恢复5个目标根且无额外根，最大η误差0.00317%—0.00408%，双场空间距离约0.7954%。测试构造仍使用866阶参考解，未实现全流程加速。

匹配频率和32个载荷后，q=64耦合源空间最佳表示距离约0.795%，独立源约64.37%；原Galerkin下的压缩候选仍未整体达标。下一项仍是U1：验证廉价、局部或可学习的测试空间，[具体数学目标](research/results/u1_projection_20261204/next_step.md)已写清。下文是此前阶段记录，112次/109次等计数保留当时语境。

2026-12-04当前进度：[U0与U1实测总结](research/results/u0_20261204/README.md)。已完成E043、E044、E045三次运行，累计112次；本轮没有新神经训练。U0结构和敏感性检查通过，U1共同压缩边界的实际候选尚未达标，下一步先查投影后的额外根和场误差。

固定网格上，保留完整边界的800阶局部内部空间达到最大η误差0.0219%、双场H(curl)子空间距离0.7904%，五根无额外根。520阶使用精确场构造的理想对照也达标，但不能算作已部署方法。耦合源576阶方案的最佳表示距离约0.795%，实际距离约7.493%，并有4个额外根。误差均相对同网格有限元；未证明跨网格/几何泛化或整体加速。

[完整理论与运行报告](research/results/u0_20261204/reports/E045_report_r1.md)、[全部33个空间案例](research/results/u0_20261204/all_space_cases.csv)、[实验登记表](research/experiment_register.csv)已归档。最初109次运行、文献原件和P001各方案版本保持不变。

以下是此前交付和历史状态；其中“109次”“E043未执行”指对应记录当时，不代表当前进度。

2026-12-04：[完整研究方案与PDF](research/proposals/P001_complete_v1/README.md)已将局部神经基、公共迹共同压缩、结构化选组和物理求谱整合为一条离线/在线流程。正文补全损失、双场指标、部署选组、成本和实验顺序，附11项标准条件式证明全文；未新增训练或数值结果。

2026-12-04：[P001的压缩感知补充](research/proposals/P001_CS_sparsity/README.md)讨论结构化组稀疏选基与随机残差观测。P001的小空间求解主线不变；不假设网格电场天然稀疏，也不把特征值齐次方程直接当作普通稀疏恢复。[理论附件](research/proposals/P001_CS_sparsity/theory.md)给出适用边界和固定字典下的标准概率推导，未新增实验。

2026-12-04：[少量局部基的具体研究方案P001](research/proposals/P001_joint_local_basis/README.md)固定采用“减少最终未知系数”的路线：公共边界模式与两套内部模式共同压缩，直接求小型耦合传输矩阵。[通俗说明](research/proposals/P001_joint_local_basis/plain_summary.md)解释分工，[理论附件](research/proposals/P001_joint_local_basis/theory.md)给出七项标准条件式推导和仍需证明的Maxwell结果。没有新训练或数值实验。

2026-12-03新增[学习基函数专题L006](research/literature/L006_learned_basis/README.md)：按用户“细网格解析细节、少量基减少全局求解系数、适配不同区域”的目标，推荐研究局部多尺度H(curl)神经基。新增11份PDF及重点阅读记录单独保存，不并入此前31篇全文阅读数量；有直接先例，不作全领域首创判断。L005的完整系统校正保留为基线与备选；新空间的相容性、稳定性和双场谱误差仍需验证。累计109次实际运行，E043仍未执行。

2026-12-03：[可研创新主线L005](research/literature/L005_feasible_direction/README.md)将方向收窄到根簇与双电场误差驱动的局部神经校正，先建立无网络稀疏基线并检验局部校正潜力，再训练；[理论附件](research/literature/L005_feasible_direction/theory.md)给出标准原/对偶残差恒等式及待证边界。这是方案建议，未新增实验。

最新交付：[31篇文献的逐篇全文阅读总结（L004）](research/library/READING_SUMMARIES.md)。每篇独立保存为Markdown，写明研究目的、内容、方案、过程、数值实验与结论，并整理公式、定理条件、输入输出和适用局限；另2篇缺失全文已明确标记。全文阅读不等于全部证明已经独立审计，本次没有新增数值运行。

已建立[两类文献库](research/library/README.md)：33条记录，31份PDF已放入仓库；另有[2篇待补全文及已核验DOI](research/library/DOWNLOAD_REQUESTS.md)。[第一类](research/library/01_maxwell_3d_eigenpairs/README.md)区分三维数值计算、直接相关理论和待核验候选；[第二类](research/library/02_transferable_methods/README.md)整理可迁移的混合方法、神经元及相关理论。每篇都有版本、来源、三维/电场证据和阅读范围。

我们用神经网络学习低维空间，再通过Maxwell方程计算传输特征值和两组向量场。最终目标包括谱精度、漏根/额外根、场质量和完整计算成本。

最新[文献深化与方向建议 L002](research/literature/L002_frontier_and_direction/README.md)：已取得17篇原文并核读重点章节，建议研究“面向三维色散传输根簇和两个电场的神经局部校正”。第一阶段保留完整有限元方程，让网络辅助校正；第二阶段再研究局部加密/富集。方案尚未实施，不能把已有神经富集、非自伴子空间学习或Maxwell重根算法单独称为原创。[理论附件](research/literature/L002_frontier_and_direction/theory.md)和[证据卡片](research/literature/L002_frontier_and_direction/evidence.md)写明假设及待证内容。

2026-12-02 新增[文献初查的通俗说明](research/literature/2026-12-02/plain_summary.md)和[完整分析](research/literature/2026-12-02/README.md)。降阶、神经基加物理系数求解已有直接先例；目前不能把这些组合或固定二次公式本身称为原创。初查记录了 31 条文献与线索，明确区分正文、作者仓库说明和待核验引用。下一步优先解释根簇与两场误差，再决定具体算法改动。本次没有新增数值运行，E043 仍未执行。

当前先看[第七轮通俗总结](research/results/stage7_plain_summary.md)，完整数据与解释见[第七轮报告](research/results/stage7_report.md)。本轮没有得到整体更好的方案。新验证按原定规则选择逆加权组。直接边界拟合：平均最大源误差59.059%，最大匹配η误差1.126%；逆加权边界拟合：分别为67.299%和1.103%。五根全部达到0.1%且无额外根的模型为0/10；有额外根的模型为0/10。逆加权虽在五个种子上都减小有限点逆扰动，但相对历史残差模型，五个种子的源误差和两场H(curl)空间距离都更大。

本轮固定已经选好的低学习率、相同五个起点和500步预算，比较直接边界拟合与逆加权边界拟合。新增13次运行，其中10次训练；累计109次运行。新增两个电场的单根/重根簇子空间比较，结果以同网格全阶场为参考，不冒充连续精确解。

下一步E043先诊断单根/双根簇的左右核方向和局部敏感性，再决定如何改训练目标；尚未执行，不能宣称已经找到误差原因。 具体理由见[下一轮准备说明](research/experiments/E043_root_sensitivity/plan.md)。

[研究档案](research/README.md)保存全部方程、证明、方案、运行记录与原始文件；[本轮完整方案](research/14_inverse_weighted_goal_experiment.md)包含N14/N15的假设、证明和有限点反例。普通线性代数结果不宣称原创。

前六轮报告和96次原始运行不改动。完整复现及发布范围见[发布说明](research/PUBLICATION.md)。本次文献库分支为 `research/literature-library-20261202`，基于L002提交 `4367c3d`；第七轮数值工作起点为 `8751b31`。不把历史教师、POD和暖启动训练计为零成本，也未宣称整体加速或全轮廓认证。
