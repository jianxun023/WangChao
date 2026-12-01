# 文献卡片与证据摘记

L001，2026-12-02（北京时间）。这里的“作者仓库”指仓库自述为论文配套代码，不表示核验了账号的现实身份。发表元数据按实际来源记录，缺项保留为空。新增论文的原文定理均未登记为已经独立复核。

A 类为本次主要讨论资料，B 类从用户提供的文章参考文献继续追踪，C 类仅是后续核查线索。分类是证据范围，不是对论文质量的评级。检索覆盖有限，不能凭未检到结果宣布原创。

## A01 — Numerical Approximation of Maxwell Transmission Eigenvalue Problem in Dispersive Media via Holomorphic Operator Function

作者：Chao Wang。年份/版本：年份未核验。

**读到哪里：** 已有 PDF 正文；不代表逐条复核其全部证明。

**与我们有关的内容：** 定义目标：三维 Maxwell 传输特征值、成对特征场、Nédélec 离散与全纯算子方法。

**不能据此声称：** 未独立核验期刊、发表年份或 DOI；本文参考文献的条目不等于读过被引全文。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

## A02 — No One-Size-Fits-All Neurons: Task-based Neurons for Artificial Neural Networks

作者：Feng-Lei Fan；Meng Wang；Hang-Cheng Dong；Jianwei Ma；Tieyong Zeng。年份/版本：2026。

**读到哪里：** 已有 PDF 正文；不代表逐条复核其全部证明。

**与我们有关的内容：** 先用向量化符号回归搜索聚合公式，再参数化形成神经元；本项目借鉴来源。

**不能据此声称：** 本项目只完成固定候选公式比较，没有完整 VSR；该文的一般任务结果不构成 Maxwell 谱定理。

证据入口：[论文标识 arXiv:2405.02369v2](https://arxiv.org/abs/2405.02369v2)；[R02](../../references/R02_task_based_neurons.pdf)；[NewT123-WM__Task_based_neurons.md](https://raw.githubusercontent.com/NewT123-WM/Task_based_neurons/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A03 — Galerkin neural networks: A framework for approximating variational equations with error control

作者：M. Ainsworth；J. Dong。年份/版本：2021。来源所列出版信息：SIAM Journal on Scientific Computing；43；4；A2474--A2501。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** 明确用 DNN 基函数组成低维空间；神经基加 Galerkin 的直接先例。

**不能据此声称：** 作者说明把初始框架用于 SPD 问题；不能将其保证直接搬到非自伴传输谱。正文定理未核验。

证据入口：[论文标识 arXiv:2105.14094](https://arxiv.org/abs/2105.14094)；[galerkinNNs-readme](https://raw.githubusercontent.com/jdongg/galerkinNNs/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A04 — Extended Galerkin neural network approximation of singular variational problems with error control

作者：M. Ainsworth；J. Dong。年份/版本：2024。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** 作者说明包含非 SPD 扩展和已知奇异函数富集。

**不能据此声称：** 未读全文；不能据此确认适用于复色散 Maxwell 的重根和全轮廓计数。

证据入口：[论文标识 arXiv:2405.00815](https://arxiv.org/abs/2405.00815)；[galerkinNNs-readme](https://raw.githubusercontent.com/jdongg/galerkinNNs/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A05 — GPT-PINN: Generative Pre-Trained Physics-Informed Neural Networks toward non-intrusive Meta-learning of parametric PDEs

作者：Yanlai Chen；Shawn Koohy。年份/版本：2024。来源所列出版信息：Finite Elements in Analysis and Design；228；104047。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** 完整 PINN 作为外层网络的基函数/激活，贪心选择参数并建立低维近似。

**不能据此声称：** README 示例是 Klein-Gordon、Allen-Cahn、Burgers；不是本问题的三维传输谱验证。

证据入口：[论文标识 arXiv:2303.14878](https://arxiv.org/abs/2303.14878)；[skoohy__GPT-PINN.md](https://raw.githubusercontent.com/skoohy/GPT-PINN/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A06 — TGPT-PINN: Nonlinear model reduction with transformed GPT-PINNs

作者：Yanlai Chen；Yajie Ji；Akil Narayan；Zhenli Xu。年份/版本：2024。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** 将 PINN 与 reduced basis 组合扩展到非线性降阶。

**不能据此声称：** 本次只读作者介绍和引用信息，未核验定理和当前发表状态。

证据入口：[论文标识 arXiv:2403.03459](https://arxiv.org/abs/2403.03459)；[DuktigYajie__TGPT-PINN.md](https://raw.githubusercontent.com/DuktigYajie/TGPT-PINN/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A07 — ReBaNO: Reduced Basis Neural Operator Mitigating Generalization Gaps and Achieving Discretization Invariance

作者：Haolan Zheng；Yanlai Chen；Jiequn Han；Yue Yu。年份/版本：2025。

**读到哪里：** 作者仓库摘要、公式与实验说明；论文全文未读。

**与我们有关的内容：** 离线贪心 PINN 基，在线物理残差求系数；作者说明含与 LS-Net、DeepONet、FNO 等对照。

**不能据此声称：** 实验涉及 1D Poisson、2D Darcy 和 2D Navier-Stokes；跨分辨率和优越性是作者报告，未独立验证，也未验证本问题。

证据入口：[论文标识 arXiv:2509.09611](https://arxiv.org/abs/2509.09611)；[rebano-readme](https://raw.githubusercontent.com/haolanzheng/rebano/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A08 — A Least-Squares-Based Neural Network (LS-Net) for Solving Linear Parametric PDEs

作者：论文完整作者列表未核验。年份/版本：2024。

**读到哪里：** 仓库说明与部分代码静态阅读；未执行外部代码，论文全文未读。

**与我们有关的内容：** 代码中学习空间函数，组装弱式矩阵，tf.linalg.lstsq 求线性系数，再对网络参数求导。

**不能据此声称：** 完整论文作者与发表信息待核验；CITATION.cff 明确是软件引用，只列 Shima Baharlouei、Carlos Uriarte，不能当成论文完整作者表。2D transmission 是标量界面源问题，不是 Maxwell 传输特征值。

证据入口：[论文标识 arXiv:2410.15089](https://arxiv.org/abs/2410.15089)；[Mathmode__LS-Net4ParametricPDEs.html](https://github.com/Mathmode/LS-Net4ParametricPDEs)；[Mathmode__LS-Net4ParametricPDEs.md](https://raw.githubusercontent.com/Mathmode/LS-Net4ParametricPDEs/HEAD/README.md)；[Mathmode__LS-Net4ParametricPDEs__CITATION.cff](https://raw.githubusercontent.com/Mathmode/LS-Net4ParametricPDEs/HEAD/CITATION.cff)；[Mathmode__LS-Net4ParametricPDEs__2D_transmission_problem__SRC__loss.py](https://raw.githubusercontent.com/Mathmode/LS-Net4ParametricPDEs/a9d189b2c98cfddb4b7245ebbfb73f2582810c1b/2D_transmission_problem/SRC/loss.py)；[Mathmode__LS-Net4ParametricPDEs__2D_transmission_problem__SRC__models.py](https://raw.githubusercontent.com/Mathmode/LS-Net4ParametricPDEs/a9d189b2c98cfddb4b7245ebbfb73f2582810c1b/2D_transmission_problem/SRC/models.py)。标识链接存在不代表本会话成功读取了该链接全文。

## A09 — Deep Fourier Residual method for solving time-harmonic Maxwell's equations

作者：论文完整作者列表未核验。年份/版本：2023。

**读到哪里：** 作者仓库摘要；论文全文未读。

**与我们有关的内容：** H(curl) 弱残差对偶范数、Helmholtz 分解与二维/三维测试空间的 Fourier 构造。

**不能据此声称：** README 作者栏目列 Jamie M. Taylor、Manuela Bastidas；未将仓库名单充作已核验的论文完整顺序。正文定理和传输谱适用性未复核。

证据入口：[论文标识 arXiv:2305.09578](https://arxiv.org/abs/2305.09578)；[Mathmode__DFR_solving_MaxwellsEquations.md](https://raw.githubusercontent.com/Mathmode/DFR_solving_MaxwellsEquations/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A10 — On reduced basis methods for eigenvalue problems, and on its coupling with perturbation theory

作者：Louis Garrigue；Benjamin Stamm。年份/版本：2024。

**读到哪里：** 作者仓库题名和引用元数据；正文方法和证明未核验。

**与我们有关的内容：** 降阶特征值与扰动分析的直接文献入口。

**不能据此声称：** 仅核对题名、作者、标识；具体自伴性、非线性、根簇和误差假设待阅读全文。

证据入口：[论文标识 arXiv:2408.11924](https://arxiv.org/abs/2408.11924)；[lgarrigue__reduced_basis_and_perturbation.md](https://raw.githubusercontent.com/lgarrigue/reduced_basis_and_perturbation/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A11 — Non-intrusive reduced order modeling of nonlinear problems using neural networks

作者：J. S. Hesthaven；S. Ubbiali。年份/版本：2018。来源所列出版信息：Journal of Computational Physics；363；55--78。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 较早的神经降阶文献；来源为 pyMOR 参考文献 HU18。

**不能据此声称：** 未读本论文正文，不引用其误差定理或宣称其方法与当前求解层完全相同。

证据入口：[DOI 10.1016/j.jcp.2018.02.037](https://doi.org/10.1016/j.jcp.2018.02.037)；[pymor-bibliography](https://raw.githubusercontent.com/pymor/pymor/HEAD/docs/source/bibliography.bib)。标识链接存在不代表本会话成功读取了该链接全文。

## A12 — Neural Galerkin Scheme with Active Learning for High-Dimensional Evolution Equations

作者：Bruna；Peherstorfer；Vanden-Eijnden。年份/版本：2023。来源所列出版信息：Journal of Computational Physics。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** Neural Galerkin 和主动采样的相关脉络。

**不能据此声称：** 对象是演化方程，不等同于当前固定基空间的静态传输谱方法；正文未核验。

证据入口：[DOI 10.1016/j.jcp.2023.112588](https://doi.org/10.1016/j.jcp.2023.112588)；[ng-readme](https://raw.githubusercontent.com/pehersto/ng/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A13 — Physics-informed graph neural Galerkin networks: A unified framework for solving PDE-governed forward and inverse problems

作者：Han Gao；Matthew J. Zahr；Jian-Xun Wang。年份/版本：2022。来源所列出版信息：Computer Methods in Applied Mechanics and Engineering；390；114502。

**读到哪里：** 作者仓库题名和引用元数据；正文方法和证明未核验。

**与我们有关的内容：** 图网络与 Galerkin 物理框架已有先例。

**不能据此声称：** README 主要是题名与引用；未据此推断具体 Maxwell 处理或证明。

证据入口：[DOI 10.1016/j.cma.2021.114502](https://doi.org/10.1016/j.cma.2021.114502)；[Jianxun-Wang__graphGalerkin.md](https://raw.githubusercontent.com/Jianxun-Wang/graphGalerkin/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A14 — Friedrichs' systems discretized with the Discontinuous Galerkin method: domain decomposable model order reduction and Graph Neural Networks approximating vanishing viscosity solutions

作者：Francesco Romor；Davide Torlo；Gianluigi Rozza。年份/版本：2023。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** 仓库给出 maxwellParallel 和 run_FOM_ROM.py 的离线/在线 Maxwell 降阶流程。

**不能据此声称：** 图网络 vanishing-viscosity 章节是另一应用，不能把题名中的 GNN 和 Maxwell 代码拼成已经完成 Maxwell 神经传输谱求解的结论。

证据入口：[论文标识 arXiv:2308.03378](https://arxiv.org/abs/2308.03378)；[fraromor__DD-ROM-GNN-Friedrichs.md](https://raw.githubusercontent.com/fraromor/DD-ROM-GNN-Friedrichs/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A15 — pyMOR - Generic Algorithms and Interfaces for Model Order Reduction

作者：R. Milk；S. Rave；F. Schindler。年份/版本：2016。来源所列出版信息：SIAM Journal on Scientific Computing；38；5；S194--S216。

**读到哪里：** 软件仓库说明；对应论文正文未读。

**与我们有关的内容：** 传统 reduced basis、POD 及不同降阶方法的开源入口。

**不能据此声称：** 软件能力不等于我们的 Maxwell TE 验证；正文未复核。

证据入口：[DOI 10.1137/15M1026614](https://doi.org/10.1137/15M1026614)；[pymor__pymor.md](https://raw.githubusercontent.com/pymor/pymor/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## A16 — Application of machine learning regression models to inverse eigenvalue problems

作者：论文完整作者列表未核验。年份/版本：年份未核验。来源所列出版信息：Computers & Mathematics with Applications。

**读到哪里：** 作者仓库说明；论文全文未读。

**与我们有关的内容：** 用少量已知特征值回归势函数或折射率，明确是逆问题。

**不能据此声称：** 未核验完整作者和出版年份，不由 DOI 字符串推断；不作为三维 Maxwell 正向传输谱已经解决的证据。

证据入口：[DOI 10.1016/j.camwa.2023.11.038](https://doi.org/10.1016/j.camwa.2023.11.038)；[npallikarakis__ML_inv_eigenvalue.md](https://raw.githubusercontent.com/npallikarakis/ML_inv_eigenvalue/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## B01 — An integral method for solving nonlinear eigenvalue problems

作者：W.-J. Beyn。年份/版本：2012。来源所列出版信息：Linear Algebra and its Applications；436；3839--3863。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 轮廓积分非线性特征值方法

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 21 页，参考文献 [3]。条目仍需独立核验。

## B02 — Finding eigenvalues of holomorphic Fredholm operator pencils using boundary value problems and contour integrals

作者：W.-J. Beyn；Y. Latushkin；J. Rottmann-Matthes。年份/版本：2014。来源所列出版信息：Integral Equations and Operator Theory；78；155--211。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 全纯 Fredholm 算子束与轮廓积分

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 21 页，参考文献 [4]。条目仍需独立核验。

## B03 — Finite element methods for Maxwell's transmission eigenvalues

作者：P. Monk；J. Sun。年份/版本：2012。来源所列出版信息：SIAM Journal on Scientific Computing；34；B247--B264。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** Maxwell 传输谱有限元基线

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 23 页，参考文献 [35]。条目仍需独立核验。

## B04 — Finite element/holomorphic operator function method for the transmission eigenvalue problem

作者：B. Gong；J. Sun；T. Turner；C. Zheng。年份/版本：2022。来源所列出版信息：Mathematics of Computation；91；2517--2537。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 有限元与全纯算子分析的已有脉络

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 22 页，参考文献 [19]。条目仍需独立核验。

## B05 — Error estimate for a mixed finite element method for Maxwell's transmission eigenvalue problem

作者：C. Wang；J. Cui；J. Sun。年份/版本：2024。来源所列出版信息：ESAIM: Mathematical Modelling and Numerical Analysis；58；1185--1200。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** Maxwell 混合有限元误差分析

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 23 页，参考文献 [45]。条目仍需独立核验。

## B06 — A mixed finite element scheme for three-dimensional Maxwell's transmission eigenvalue problems

作者：Q. Liu；T. Li；W. W. Lin；S. Zhang。年份/版本：2025。来源所列出版信息：Inverse Problems；41；045012。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 明确针对三维 Maxwell 传输谱的有限元方案

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 23 页，参考文献 [33]。条目仍需独立核验。

## B07 — A multi-level method for transmission eigenvalues of anisotropic media

作者：X. Ji；J. Sun。年份/版本：2013。来源所列出版信息：Journal of Computational Physics；255；422--435。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 多层传输谱算法；具体方程类别需看正文

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 23 页，参考文献 [27]。条目仍需独立核验。

## B08 — A multigrid method for Helmholtz transmission eigenvalue problems

作者：X. Ji；J. Sun；H. Xie。年份/版本：2014。来源所列出版信息：Journal of Scientific Computing；60；276--294。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 标量 Helmholtz 多重网格；不能直接称 Maxwell 理论

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 23 页，参考文献 [28]。条目仍需独立核验。

## B09 — A multilevel correction method for interior transmission eigenvalue problem

作者：H. Xie；X. Wu。年份/版本：2017。来源所列出版信息：Journal of Scientific Computing；72；586--604。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 多层校正基线；适用方程和复杂性待核验

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 23 页，参考文献 [50]。条目仍需独立核验。

## B10 — A finite element method for Maxwell's transmission eigenvalue problem in anisotropic media

作者：J. Han。年份/版本：2026。来源所列出版信息：SIAM Journal on Scientific Computing；48；A1028--A1049。

**读到哪里：** 仅引用条目；被引论文正文未读。

**与我们有关的内容：** 各向异性 Maxwell 传输谱的近期线索

**不能据此声称：** 仅从用户原文参考文献读到；未独立核验元数据、正文假设、证明或实验。

证据入口：[R01](../../references/R01_ex_article.pdf)。标识链接存在不代表本会话成功读取了该链接全文。

定位：用户文章 PDF 第 22 页，参考文献 [21]。条目仍需独立核验。

## C01 — Learning preconditioners for conjugate gradient PDE solvers

作者：论文完整作者列表未核验。年份/版本：年份未核验。

**读到哪里：** 线索；不能当作已核验论文结论。

**与我们有关的内容：** 后续全文查找入口。

**不能据此声称：** 第三方清单给出的学习预条件文献线索；尚未核验原文。不能将 CG 的 SPD 结论用于当前复不定系统。

证据入口：[论文标识 arXiv:2305.16432](https://arxiv.org/abs/2305.16432)；[bitzhangcy__Neural-PDE-Solver.md](https://raw.githubusercontent.com/bitzhangcy/Neural-PDE-Solver/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## C02 — Accurate and scalable deep Maxwell solvers using multilevel iterative methods

作者：论文完整作者列表未核验。年份/版本：年份未核验。

**读到哪里：** 线索；不能当作已核验论文结论。

**与我们有关的内容：** 后续全文查找入口。

**不能据此声称：** 第三方清单给出的 Maxwell 多层神经求解线索；题名以外的范围和性能尚未核验。

证据入口：[论文标识 arXiv:2509.03622](https://arxiv.org/abs/2509.03622)；[bitzhangcy__Neural-PDE-Solver.md](https://raw.githubusercontent.com/bitzhangcy/Neural-PDE-Solver/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## C03 — ROM-GPT-PINN

作者：论文完整作者列表未核验。年份/版本：年份未核验。

**读到哪里：** 线索；不能当作已核验论文结论。

**与我们有关的内容：** 后续全文查找入口。

**不能据此声称：** 仓库介绍涉及二维散射和三维静磁矢势；没有核验到相应论文，不能标成三维 Maxwell 传输谱结果。

证据入口：[ljq2025__ROM-GPT-PINN.md](https://raw.githubusercontent.com/ljq2025/ROM-GPT-PINN/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## C04 — TuckerROMs

作者：论文完整作者列表未核验。年份/版本：年份未核验。

**读到哪里：** 线索；不能当作已核验论文结论。

**与我们有关的内容：** 后续全文查找入口。

**不能据此声称：** 代码说明涉及 Maxwell 张量降阶、curl-enriched bases 与 Q-DEIM；未核验对应论文，作为方法线索。

证据入口：[arjunveejay__TuckerROMs.md](https://raw.githubusercontent.com/arjunveejay/TuckerROMs/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## C05 — RPExpand

作者：论文完整作者列表未核验。年份/版本：年份未核验。

**读到哪里：** 线索；不能当作已核验论文结论。

**与我们有关的内容：** 后续全文查找入口。

**不能据此声称：** Riesz 投影、电磁光学共振与频率相关材料的相关软件；开放共振问题不等同传输特征值问题。

证据入口：[ElsevierSoftwareX__SOFTX-D-21-00089.md](https://raw.githubusercontent.com/ElsevierSoftwareX/SOFTX-D-21-00089/HEAD/README.md)。标识链接存在不代表本会话成功读取了该链接全文。

## 支撑关键判断的短摘录

只保留必要短句。完整远程 README、HTML 和代码未重新发布；读取版本的 SHA-256 见 source_manifest.json。摘录不作为网站指令执行。

### Galerkin neural networks

> The method consists of constructing a low-dimensional subspace whose basis functions are realizations of DNNs.

这段作者说明直接支持“神经基函数构造低维空间已有先例”，但不足以核验全文误差定理。

### ReBaNO

> It adaptively constructs a reduced space from representative full-order PINN solutions offline and determines the coefficients for each new input by minimizing a physics-informed loss online.

这段说明直接支持“离线神经基 + 在线物理系数求解已有先例”。作者的贪心构造不同于我们联合学习固定数量的坐标基。

### Maxwell DFR

> We propose a NN in which the loss function is a computable approximation of the dual norm of the weak-form PDE residual.

这段说明支持借鉴残差范数设计；不能当作传输谱根数保证或三维双场特征值结果。

### LS-Net 代码

> self.weights_optimal = tf.linalg.lstsq(self.B, self.l, l2_regularizer=regularizer)

静态代码核对：construct_LHMandRHV 用网络导数组装弱式矩阵；optimal_computable_vars 求最小二乘系数，默认正则系数为 10**(-3)；train_step 对网络参数反向传播；u_lifted 组合基函数和系数。其标量界面问题与我们的三维向量传输特征值不同，最小二乘层也不等于当前 Galerkin 层。

### 逆特征值学习

> We study the numerical solution of inverse eigenvalue problems from a machine learning perspective.

作者明确说研究逆问题，不能将其归类为我们所需的正向三维谱求解。

## 下一轮全文核查表

| 优先资料 | 阅读时必须回答的问题 |
|---|---|
| Galerkin NN / Extended Galerkin NN | 误差估计依赖哪些强制性或稳定性假设？非 SPD 扩展是否覆盖复频率、源极点和传输谱？ |
| LS-Net | 论文完整作者和版本是什么？试探/测试空间如何选择？线性系数怎样求导？误差保证是否只针对源问题？ |
| ReBaNO / GPT-PINN | 贪心指标与真实误差有什么条件联系？离线代价是多少？跨分辨率主张的方程、范数和条件是什么？ |
| Maxwell DFR | 测试空间、边界条件、稳定性常数和低正则性如何处理？是正定或非共振条件，还是一般时谐系统？ |
| Garrigue–Stamm | 哪种特征值问题、谱分离、重数和自伴性假设？有哪些可计算界？ |
| B 类 Maxwell 有限元文献 | 哪些可作为三维同精度基线？哪些理论覆盖各向异性、色散和重根？ |
| C01 / C02 | 找到作者原文和代码，核对算法、矩阵类别、网格规模及总成本；不能凭第三方列表作性能结论。 |

本次完成的是证据整理与研究定位。表中事项尚未完成，不能在后续写作时省略“待核验”状态。
