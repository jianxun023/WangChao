# 相关工作与创新边界

2026-12-04。本方案基于仓库已有阅读资料；本轮没有新增全文阅读或PDF下载。只对接口/局部空间相关题名补做了Crossref检索：一个准确匹配、一个未找到准确题名匹配、一个请求返回429。原始结果保存在search_logs，不用这些有限查询宣称已完成系统查新。

## 已有且可直接借鉴的方向

| 来源 | 本方案借鉴什么 | 不能直接继承什么 |
| --- | --- | --- |
| [Bayesian Multiscale，2021阅读记录](../../literature/L006_learned_basis/readings/2103.09056v2.md)，DOI 10.3934/fods.2021016 | 学习局部基、物理投影求系数 | 二维固定区域的压力结果不是三维传输双场/谱保证；边界基仍传统构造 |
| [N-Adaptive Ritz，2024阅读记录](../../literature/L006_learned_basis/readings/2401.08544v1.md)，DOI 10.1016/j.cma.2024.117070 | 局部神经基、几何迁移 | 二维弹性和势能比较不等于Maxwell相容/谱稳定性 |
| [Learning a generalized multiscale prolongation operator](../../literature/L006_learned_basis/readings/2410.06832v2.md) | 局部子空间损失与粗细映射 | 原文主要用作两网格预条件；全文定理的阅读疑点尚需核查 |
| [H(curl)数值均匀化，2018](../../literature/L006_learned_basis/readings/1706.02966v1.md)，DOI 10.1137/17M1133932 | 相容局部校正、投影与多尺度理论 | 强制源问题假设不自动覆盖非自伴传输谱 |
| [H(curl)计算均匀化，2020](../../literature/L006_learned_basis/readings/1910.07390v2.md)，DOI 10.1137/19M1293818 | 局部化方法的二维/三维实现基础 | 本文源问题实验不是未知传输谱实验 |
| [Compatible FEINN](../../literature/L006_learned_basis/readings/2411.04591v2.md)，DOI 10.1016/j.cma.2025.117889 | 网络输出接入相容向量有限元空间 | 学习场插值不等于低维谱空间；不保证整体加速 |
| [FieldTNN，M09](../../library/01_maxwell_3d_eigenpairs/M09_reading.md) | 神经向量基和Galerkin谱求解 | 三维腔体单场不同于色散传输双场、公共迹和复杂几何 |
| [DEN，T20](../../library/02_transferable_methods/T20_reading.md) | 非自伴问题的子空间视角 | 不把已有非自伴子空间学习本身当作新贡献，具体证明仍需核对 |

旧L003/L004文献库及L006的11份补充PDF保持原样；全文与重点阅读数量不因本方案更新而增加。

## 本轮补充核验的经典书目

Kathrin Smetana、Anthony T. Patera，**Optimal Local Approximation Spaces for Component-Based Static Condensation Procedures**，2016。Crossref准确题名、作者和年份匹配；DOI：[10.1137/15M1009603](https://doi.org/10.1137/15M1009603)。本轮只核验书目，没有取得或通读全文，不引用其具体定理条件、实验数字或证明。该题名明确提示：组件局部空间、接口/端口压缩与静力凝聚必须纳入进一步相关工作比较，不能把这些概念本身称为本研究首次提出。

另两个查询分别为“Port reduced static condensation for parametrized partial differential equations approximation a posteriori error estimation”和“Randomized local model order reduction”。前者返回相邻题名而非精确匹配，后者429；两者均不作为已核实文献或理论来源。若后续论文要用其具体结论，应另行获取准确版本并精读。

## 本方案能提出怎样的创新主张

可以提出待验证的研究问题：对于明确三维材料/几何族，学习少量相容公共迹和局部双场方向，通过被舍弃空间的稳定性与反馈分析，将模式压缩误差联系到传输根簇和双场误差，再研究误差驱动的维数分配。

不能提前提出的主张：首次学习有限元基、首次接口压缩、首次神经网络求Maxwell特征值、任意区域通用、固定极小维数统一逼近所有频率、已完成无漏根认证、已实现网格无关加速。

Schur补根数条件、SVD尾部界、正交投影和公共迹的维数计算是标准基础。真正的新理论需要证明针对本问题的稳定分解、学习误差传播、补空间界或模式选择效率；仅把几个已有定理连接成流程不足以支撑“重大原创”。
