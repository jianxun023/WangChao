# 第1类：三维Maxwell特征值与电场计算的方法及直接理论依据

8篇有实际三维数值证据的论文、2篇直接相关理论、2篇待补全文候选分别列出。电场证据区分特征向量计算、场图和场误差，不把它们混称为完整场精度验证。

## 有实际三维数值证据（8篇）

| 编号与论文 | 类型/问题 | PDF及说明 | DOI |
|---|---|---|---|
| M01 Finite Element Methods for Maxwell's Transmission Eigenvalues | 三维 Maxwell 内部传输特征值及配对电场 E、E0；最低阶 Nédélec 棱元与 Arnoldi 求解；材料不随频率变化。 | [PDF](M01_Monk_2012_journal.pdf) · [证据卡](M01.md) · [阅读总结](M01_reading.md) | [10.1137/110839990](https://doi.org/10.1137/110839990) |
| M02 A Robust Numerical Algorithm for Computing Maxwell's Transmission Eigenvalue Problems | 三维 Maxwell 内部传输特征值问题；Nédélec 棱元离散为广义/二次特征值问题，割线型迭代结合不定 LOBPCG 求最小正特征对；材料不随频率变化。 | [PDF](M02_Huang_2015_journal.pdf) · [证据卡](M02.md) · [阅读总结](M02_reading.md) | [10.1137/15m1018927](https://doi.org/10.1137/15m1018927) |
| M03 Residual-based a posteriori error estimation for the Maxwell’s eigenvalue problem | 3D PEC Maxwell cavity eigenproblem; not transmission | [PDF](M03_Boffi_2017_1602.00675v1.pdf) · [证据卡](M03.md) · [阅读总结](M03_reading.md) | [10.1093/imanum/drw066](https://doi.org/10.1093/imanum/drw066) |
| M06 A Finite Element Method for Maxwell’s Transmission Eigenvalue Problem in Anisotropic Media | 3D anisotropic Maxwell transmission eigenvalues; frequency-independent material | [PDF](M06_Han_2026_2503.10165v1.pdf) · [证据卡](M06.md) · [阅读总结](M06_reading.md) | [10.1137/25m1741546](https://doi.org/10.1137/25m1741546) |
| M07 A Weyl-type law for surface-localized eigenfunctions of the Maxwell transmission problem | Maxwell传输特征值及表面局域化电场 | [PDF](M07_Jiang_2026_2608.18872v1.pdf) · [证据卡](M07.md) · [阅读总结](M07_reading.md) | [10.48550/arXiv.2608.18872](https://doi.org/10.48550/arXiv.2608.18872) |
| M08 Adaptive Multilevel Methods for the Maxwell Eigenvalue Problem | 3D PEC Maxwell cavity eigenproblem, mostly simple principal mode; not transmission | [PDF](M08_Liang_2026_2603.29718v1.pdf) · [证据卡](M08.md) · [阅读总结](M08_reading.md) | 未核验 |
| M09 FieldTNN-based machine learning method for Maxwell eigenvalue problems | 三维无损 PEC 腔体 Maxwell 单电场本征问题；非双场传输谱。 | [PDF](M09_Jiang_2026_2411.15828v1.pdf) · [证据卡](M09.md) · [阅读总结](M09_reading.md) | [10.1016/j.jcp.2025.114605](https://doi.org/10.1016/j.jcp.2025.114605) |
| M10 Numerical Approximation of Maxwell Transmission Eigenvalue Problem in Dispersive Media via Holomorphic Operator Function | 3D dispersive/nonlinear Maxwell transmission eigenvalues and paired electric eigenfields | [PDF](M10_Wang_2026_2610.34804v1.pdf) · [证据卡](M10.md) · [阅读总结](M10_reading.md) | 未核验 |

## 直接相关的三维理论支持（2篇，不计入数值验证）

| 编号与论文 | 类型/问题 | PDF及说明 | DOI |
|---|---|---|---|
| M11 Adaptive Finite Element Method for the Maxwell Eigenvalue Problem | 三维 Maxwell 腔体特征值问题的自适应有限元收敛理论 | [PDF](M11_Boffi_2019_1804.02377v1.pdf) · [证据卡](M11.md) · [阅读总结](M11_reading.md) | [10.1137/18m1179389](https://doi.org/10.1137/18m1179389) |
| M12 Error estimates for a mixed finite element method for the Maxwell’s transmission eigenvalue problem | 三维 Maxwell 传输双场及实特征值的混合有限元误差分析 | [PDF](M12_Wang_2024_doi_10.1051_m2an_2024033.pdf) · [证据卡](M12.md) · [阅读总结](M12_reading.md) | [10.1051/m2an/2024033](https://doi.org/10.1051/m2an/2024033) |

## 待补全文（2篇，候选）

| 编号与论文 | 类型/问题 | PDF及说明 | DOI |
|---|---|---|---|
| M04 A Two-Level Preconditioned Helmholtz Subspace Iterative Method for Maxwell Eigenvalue Problems | Maxwell cavity eigenproblem, simple/multiple/clustered modes; not transmission | [证据卡](M04.md) · [待全文记录](M04_reading.md) | [10.1137/21m1392012](https://doi.org/10.1137/21m1392012) |
| M05 A mixed finite element scheme for three-dimensional Maxwell’s transmission eigenvalue problems | 3D Maxwell transmission eigenvalues | [证据卡](M05.md) · [待全文记录](M05_reading.md) | [10.1088/1361-6420/adc597](https://doi.org/10.1088/1361-6420/adc597) |

[全部阅读总结](../READING_SUMMARIES.md) · [返回文献库](../README.md)
