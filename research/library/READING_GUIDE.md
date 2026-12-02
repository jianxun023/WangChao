# 怎样使用这份文献库

这份库先解决“资料在哪里、究竟做了什么”的问题。PDF已经入库不代表结论都已独立复核；每篇证据卡记录了实际读到的位置。

## 先建立三维目标与基线

| 建议顺序 | 文献 | 阅读目的 |
|---|---|---|
| 1 | [M10 色散传输谱](01_maxwell_3d_eigenpairs/M10.md) | 对齐最终计算目标：未知频率、传输条件、两个电场、色散与谱搜索。 |
| 2 | [M06 各向异性有限元](01_maxwell_3d_eigenpairs/M06.md) | 理解边元、约束、三维电场和误差分析怎样相连。 |
| 3 | [M03 后验误差](01_maxwell_3d_eigenpairs/M03.md)、[M08 多层PHJD](01_maxwell_3d_eigenpairs/M08.md) | 了解传统方法如何估计误差、应对局部奇异性和降低求解成本；注意腔体与传输条件不同。 |
| 4 | [M09 FieldTNN](01_maxwell_3d_eigenpairs/M09.md) | 查看已经完成的三维神经特征对计算，以及它与我们双场传输目标的差别。 |
| 5 | [M07 表面局域化](01_maxwell_3d_eigenpairs/M07.md) | 思考模态空间结构如何影响局部校正与网格；不能把球形严格结论自动推到所有几何。 |

M01、M02已由用户补齐，可先读其经典三维传输特征值算法与数值算例；T02也已补齐，可对照有限元快照—POD基—神经系数预测的流程。M04、M05的全文仍待补齐，不能仅凭题名当作已复核的强基线。

## 再挑可借鉴的机制

| 想研究的机制 | 优先文献 | 特别注意 |
|---|---|---|
| 神经网络帮助有限元修正误差 | [T04 Galerkin NN](02_transferable_methods/T04.md)、[T14 Extended Galerkin](02_transferable_methods/T14.md)、[T22 NEFEM](02_transferable_methods/T22.md) | 神经校正、富集和后验估计都有先例；其正定或变分假设不能直接搬到非自伴传输谱。 |
| 网络辅助迭代与局部求解 | [T12 多层神经Maxwell](02_transferable_methods/T12.md) | 这里求给定频率的源问题；减少迭代次数不等于减少总时间。 |
| 与Maxwell结构相关的神经元/空间 | [T19 平面波DGNN](02_transferable_methods/T19.md)、[T21 dR-Eig-PIELM](02_transferable_methods/T21.md)、[T23任务神经元](02_transferable_methods/T23.md) | 分清三维源场、二维谱算例、相容空间理论和通用公式搜索。 |
| 根簇与特征子空间 | [T20 DEN](02_transferable_methods/T20.md)、[T16 降阶与扰动](02_transferable_methods/T16.md) | DEN面向非自伴Steklov；Garrigue–Stamm主要分析自伴算子，适用条件不同。 |
| 可微物理系数层与降阶 | [T11 LS-Net](02_transferable_methods/T11.md)、[T09 GPT-PINN](02_transferable_methods/T09.md)、[T10 TGPT-PINN](02_transferable_methods/T10.md)、[T17 ReBaNO](02_transferable_methods/T17.md) | 检查教师成本、系数求解方式和定理究竟是存在性还是训练保证。 |
| 学习局部空间与网格策略 | [T06 GraphGalerkin](02_transferable_methods/T06.md)、[T15 FERN](02_transferable_methods/T15.md)、[T05 RNN](02_transferable_methods/T05.md)、[T07标记策略](02_transferable_methods/T07.md) | 有三维弹性或三维Poisson实验，不等于有三维Maxwell特征值实验。 |
| 数学基础 | [T01轮廓方法](02_transferable_methods/T01.md)、[M11三维自适应理论](01_maxwell_3d_eigenpairs/M11.md)、[M12三维混合边元误差](01_maxwell_3d_eigenpairs/M12.md)、[T18二维混合方法](02_transferable_methods/T18.md)、[T13 Maxwell弱残差](02_transferable_methods/T13.md) | 这些不是全都属于NN/FEM混合方法；分别为谱、有限元和残差范数提供依据。 |

## 后续读每篇时补什么

每篇继续记录：数学问题与边界条件；输入与输出；是否真的三维；是给定频率还是未知特征频率；场指标与谱指标；算法中学习部分和物理求解部分分别做什么；定理的完整假设；成本是否包括训练；与我们已有工作的重合和差异。

如果引用论文的定理进入实验，仍须按项目规范保存具体版本、定理号、完整假设、证明复核状态和适用性检查。仅把论文放进库，并不完成这些工作。

本次没有启动训练或新数值实验。补齐全文的任务清单见[DOWNLOAD_REQUESTS.md](DOWNLOAD_REQUESTS.md)。
