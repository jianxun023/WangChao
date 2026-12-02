# 第2类：可借鉴的有限元/神经方法、谱理论与神经元思想

已核对全文的20篇分别涉及混合方法、二维/源问题Maxwell、其他方程、神经元设计及通用谱理论。它们各有可借鉴之处，不把所有论文都称为NN/FEM混合方法；第21篇尚待补全文。分类不证明这些思想在全领域从未用于三维Maxwell谱问题。

## 已收全文（20篇）

| 编号与论文 | 类型/问题 | PDF及说明 | DOI |
|---|---|---|---|
| T01 An integral method for solving nonlinear eigenvalue problems | 全纯非线性矩阵特征值与特征向量 | [PDF](T01_Beyn_2012_1003.1580v1.pdf) · [证据卡](T01.md) | [10.1016/j.laa.2011.03.030](https://doi.org/10.1016/j.laa.2011.03.030) |
| T04 Galerkin Neural Networks: A Framework for Approximating Variational Equations with Error Control | 变分源问题，函数拟合、Poisson和biharmonic算例 | [PDF](T04_Ainsworth_2021_2105.14094v1.pdf) · [证据卡](T04.md) | [10.1137/20m1366587](https://doi.org/10.1137/20m1366587) |
| T05 Recurrent neural networks as optimal mesh refinement strategies | RNN近似estimate→mark步骤，二阶椭圆问题及可近似解假设下的最优细化存在性。 | [PDF](T05_Bohn_2021_1909.04275v2.pdf) · [证据卡](T05.md) | [10.1016/j.camwa.2021.05.018](https://doi.org/10.1016/j.camwa.2021.05.018) |
| T06 Physics-informed graph neural Galerkin networks: A unified framework for solving PDE-governed forward and inverse problems | Poisson、线弹性和稳态Navier–Stokes正反问题 | [PDF](T06_Gao_2022_2107.12146v1.pdf) · [证据卡](T06.md) | [10.1016/j.cma.2021.114502](https://doi.org/10.1016/j.cma.2021.114502) |
| T07 Learning robust marking policies for adaptive mesh refinement | Poisson等源问题的h/hp自适应策略 | [PDF](T07_Gillette_2023_2207.06339v2.pdf) · [证据卡](T07.md) | [10.48550/arXiv.2207.06339](https://doi.org/10.48550/arXiv.2207.06339) |
| T09 GPT-PINN: Generative Pre-Trained Physics-Informed Neural Networks toward non-intrusive Meta-learning of parametric PDEs | 参数化非线性时变PDE源问题 | [PDF](T09_Chen_2024_2303.14878v3.pdf) · [证据卡](T09.md) | [10.1016/j.finel.2023.104047](https://doi.org/10.1016/j.finel.2023.104047) |
| T10 TGPT-PINN: Nonlinear model reduction with transformed GPT-PINNs | 输运、反应、反应扩散参数化PDE与函数逼近 | [PDF](T10_Chen_2024_2403.03459v1.pdf) · [证据卡](T10.md) | [10.1016/j.cma.2024.117198](https://doi.org/10.1016/j.cma.2024.117198) |
| T11 A Least-Squares-Based Neural Network (LS-Net) for Solving Linear Parametric PDEs | 线性参数化源问题：神经基函数+最小二乘系数层；实验1D振子、1D Helmholtz、2D标量界面。 | [PDF](T11_Baharlouei_2025_2410.15089v2.pdf) · [证据卡](T11.md) | [10.1016/j.cma.2025.117757](https://doi.org/10.1016/j.cma.2025.117757) |
| T12 Accurate and scalable deep Maxwell solvers using multilevel iterative methods | 二维TE偏振时谐Maxwell，频域有限差分、神经局部误差校正、F-GMRES及两层Schwarz。 | [PDF](T12_Mao_2025_2509.03622v1.pdf) · [证据卡](T12.md) | [10.48550/arXiv.2509.03622](https://doi.org/10.48550/arXiv.2509.03622) |
| T13 Deep Fourier Residual method for solving time-harmonic Maxwell's equations | H0(curl)时谐 Maxwell 源问题：以弱残差对偶范数构造训练损失，频率给定。 | [PDF](T13_Taylor_2025_2305.09578v1.pdf) · [证据卡](T13.md) | [10.1016/j.jcp.2024.113623](https://doi.org/10.1016/j.jcp.2024.113623) |
| T14 Extended Galerkin neural network approximation of singular variational problems with error control | 非正定/非自伴边值问题，加权最小二乘、Poisson与稳态Stokes流 | [PDF](T14_Ainsworth_2025_2405.00815v2.pdf) · [证据卡](T14.md) | [10.1137/24m1658279](https://doi.org/10.1137/24m1658279) |
| T15 Finite Element Representation Network (FERN) for Operator Learning with a Localized Trainable Basis | 以ReLU精确构造局部hat基，学习支撑中心/宽度和展开系数的PDE算子学习。 | [PDF](T15_Zhang_2025_2510.26962v1.pdf) · [证据卡](T15.md) | [10.48550/arXiv.2510.26962](https://doi.org/10.48550/arXiv.2510.26962) |
| T16 On reduced basis methods for eigenvalue problems, and on its coupling with perturbation theory | 自伴算子特征值、降阶投影及参数扰动理论 | [PDF](T16_Garrigue_2025_2408.11924v3.pdf) · [证据卡](T16.md) | [10.48550/arXiv.2408.11924](https://doi.org/10.48550/arXiv.2408.11924) |
| T17 ReBaNO: Reduced Basis Neural Operator Mitigating Generalization Gaps and Achieving Discretization Invariance | 离线PINN基的贪心构造、在线物理残差系数求解，测试1D Poisson、2D Darcy、2D Navier–Stokes。 | [PDF](T17_Zheng_2025_2509.09611v1.pdf) · [证据卡](T17.md) | [10.48550/arXiv.2509.09611](https://doi.org/10.48550/arXiv.2509.09611) |
| T18 A mixed method for Maxwell’s transmission eigenvalue problem using H(curl^2) conforming finite elements | Maxwell transmission eigenvalues, H(curl²)+H(curl) mixed FEM; demonstrated2D | [PDF](T18_Wang_2026_doi_10.1016_j.cam.2025.117198.pdf) · [证据卡](T18.md) | [10.1016/j.cam.2025.117198](https://doi.org/10.1016/j.cam.2025.117198) |
| T19 An unconditionally convergent discontinuous Galerkin neural network method activated by plane waves for Helmholtz equation and Maxwell’s equations | 给定频率的Helmholtz/Maxwell边值问题，局部复指数平面波神经元、递归残差富集与DG/最小二乘框架。 | [PDF](T19_Yuan_2026_2506.09309v3.pdf) · [证据卡](T19.md) | [10.48550/arXiv.2506.09309](https://doi.org/10.48550/arXiv.2506.09309) |
| T20 Deep Eigenspace Network for Parametric Non-self-adjoint Eigenvalue Problems | 参数化非自伴Steklov特征值问题 | [PDF](T20_Li_2026_2512.20058v2.pdf) · [证据卡](T20.md) | [10.48550/arXiv.2512.20058](https://doi.org/10.48550/arXiv.2512.20058) |
| T21 Embedding a de Rham Complex Structure into Eig-PIELM for Maxwell Eigenvalue Problems | PEC 腔体/波导 Maxwell 单场本征问题，grad–curl 相容结构、边界约束及质量正交去梯度。 | [PDF](T21_Kang_2026_2611.02337v1.pdf) · [证据卡](T21.md) | [10.48550/arXiv.2611.02337](https://doi.org/10.48550/arXiv.2611.02337) |
| T22 Neural Enrichment Finite Element Method: A Hybrid Method for Problems with Strong Oscillations and Interface Problems | 标量椭圆/界面源问题的稳定广义有限元与局部神经富集；Ritz 训练。 | [PDF](T22_Guo_2026_2605.09700v1.pdf) · [证据卡](T22.md) | [10.48550/arXiv.2605.09700](https://doi.org/10.48550/arXiv.2605.09700) |
| T23 No One-Size-Fits-All Neurons: Task-based Neurons for Artificial Neural Networks | 通用人工神经元聚合公式设计；非有限元实现 | [PDF](T23_Fan_2026_2405.02369v2.pdf) · [证据卡](T23.md) | [10.48550/arXiv.2405.02369](https://doi.org/10.48550/arXiv.2405.02369) |

## 待补全文（1篇，范围待核验）

| 编号与论文 | 类型/问题 | PDF及说明 | DOI |
|---|---|---|---|
| T02 Non-intrusive reduced order modeling of nonlinear problems using neural networks | 非侵入神经降阶；具体全文范围待读 | [证据卡](T02.md) | [10.1016/j.jcp.2018.02.037](https://doi.org/10.1016/j.jcp.2018.02.037) |

[返回文献库](../README.md)
