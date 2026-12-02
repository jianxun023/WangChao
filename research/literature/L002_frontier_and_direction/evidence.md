# 原文证据与阅读范围

L002，2026-12-02。取得全文不等于复核全部证明；以下逐项给出实际核读范围。PDF保留在本次环境缓存中，不随本报告重复发布；版本链接与哈希足以定位原文。

## Maxwell有限元与传输谱

### F01 Residual-based a posteriori error estimation for the Maxwell’s eigenvalue problem

作者：Daniele Boffi、Lucia Gastaldi、Rodolfo Rodríguez、Ivana Šebestová。版本日期：2016-02-01。

来源：https://arxiv.org/abs/1602.00675v1

核读范围：PDF abstract, problem setup, simple eigenvalue assumption and estimator/result sections, numerical example; proofs not independently verified；定位：PDF pp.1–3,9,14–17。

内容：Nédélec cavity eigenproblem; L2 eigenfield residual estimator using Helmholtz decomposition and superconvergence; reliability up to higher order terms, local efficiency. Analysis explicitly restricts a simple eigenvalue.

适用边界：Not dispersive/nonselfadjoint transmission pair; not unconditional computable constant-one certification.

### F02 Adaptive finite element method for the Maxwell eigenvalue problem

作者：Daniele Boffi、Lucia Gastaldi。版本日期：2018-04-06。

来源：https://arxiv.org/abs/1804.02377v1

核读范围：PDF abstract, sections1–3, theorem2 and properties1–3, selected proof setup；定位：PDF p.2 scope discussion; pp.6–8 Theorem2,Proposition1,Properties1–3。

内容：Optimal adaptive edge-FEM convergence under sufficiently fine initial mesh/sufficiently small bulk parameter and approximation-class assumptions. Uses discrete reliability, quasiorthogonality, contraction. Paper develops simple-eigenvalue case, notes cluster extension is needed for proper adaptivity.

适用边界：Standard selfadjoint cavity, simplifying epsilon=mu=1 in analysis; not Maxwell TE/dispersion. Cannot claim cluster awareness new merely because this proof focuses simple eigenvalues.

### F03 A Two-Level Preconditioned Helmholtz Subspace Iterative Method for Maxwell Eigenvalue Problems

作者：Qigang Liang、Xuejun Xu。版本日期：2023-03-28。

来源：https://doi.org/10.1137/21M1392012

核读范围：Crossref publisher abstract + cited by 2026 PHJD; full paper not read；定位：cluster_crossref.json first result; 2603.29718 bibliography ref18。

内容：Author/publisher abstract explicitly handles simple,multiple,clustered eigenpairs; domain decomposition, parallel preconditioned systems and Helmholtz projection; claims error reduction constant independent of h and internal gaps.

适用边界：Math formula partly omitted in Crossref XML. Do not recreate constants or import cavity theorem to transmission/nonlinear spectra. Strong prior art against generic cluster-robust Maxwell correction novelty.

### F04 Adaptive Multilevel Methods for the Maxwell Eigenvalue Problem

作者：Qigang Liang、Xuejun Xu、Qingquan Zhang。版本日期：2026-03-31。

来源：https://arxiv.org/abs/2603.29718v1

核读范围：PDF abstract, sections1–2, algorithm,Theorem4.1 and numerical setup；定位：PDF p.4 principal eigenvalue simple; p.9 Theorem4.1; section5 adaptive tests。

内容：Local multilevel preconditioned Helmholtz–Jacobi–Davidson (PHJD), addresses singular cavity fields on adaptive meshes; convergence factor independent of h and number of levels for sufficiently fine coarse mesh, as claimed/proved under paper conditions.

适用边界：Homogeneous isotropic PEC cavity with simple principal eigenvalue. Shows classical FEM frontier already includes scalable solvers; compare neural against strong baseline, not dense eigensolve.

### F05 A finite element method for Maxwell’s transmission eigenvalue problem in anisotropic media

作者：Jiayu Han。版本日期：2025-03-13。

来源：https://arxiv.org/abs/2503.10165v1

核读范围：PDF abstract, introduction, problem and source setup,Lemma3.3,Theorems3.2–3.3；定位：PDF p.9 Lemma3.3; pp.12–13 Theorems3.2–3.3。

内容：Nédélec scheme for anisotropic Maxwell transmission eigenvalues. Uses weak divergence constraint,T-coercivity,discrete compactness and collectively compact convergence. Thm3.3 error rates contain regularity and ascent alpha: eigenvalue O(h^(2 min(s,k+1)/alpha)),paired-field O(h^(min(s,k+1)/alpha)) under stated assumptions.

适用边界：Frequency-independent coefficients; alpha is ascent/Jordan-chain length, not automatically algebraic multiplicity; semisimple multiple eigenvalues can have alpha=1. Cannot say all double roots halve rates.

### F06 Numerical Approximation of Maxwell Transmission Eigenvalue Problem in Dispersive Media via Holomorphic Operator Function

作者：Chao Wang。版本日期：2026-10-26。

来源：https://arxiv.org/abs/2610.34804v1

核读范围：PDF abstract,intro,Theorem4.7,conclusions; supplied manuscript previously available；定位：PDF p.13 Theorem4.7; conclusion pp.19–20。

内容：Publicly verifies title/author of supplied target manuscript. Holomorphic Fredholm operator + Nédélec discretization + parallel multistep contour integral. Thm4.7 assumes extra Fredholm/trace-space conditions, rates depend on kappa(T,lambda), maximum Jordan chain length. Conclusion explicitly calls for more efficient preconditioned solvers and more general dispersive material models/Fredholm theory.

适用边界：Downloaded arXiv PDF is a separate file/version; not asserted byte-identical to supplied PDF. This is preprint, not verified journal publication. No generic unconditional nonlinear spectral convergence.

### F07 A Weyl-type law for surface-localized eigenfunctions of the Maxwell transmission problem

作者：Yan Jiang、Hongyu Liu、Kai Zhang、Haoran Zheng。版本日期：2026-08-19。

来源：https://arxiv.org/abs/2608.18872v1

核读范围：PDF abstract,scope,Theorems2.2–2.4, numerical-scope caveat；定位：PDF p.1 constant permittivity; pp.3–4 main theorems; section6 numerical extensions。

内容：Quantifies full and surface-localized TE/TM counting functions with cubic R-growth, giving localized modes non-negligible asymptotic fraction in its setting.

适用边界：Rigorous theory for unit ball,constant radial/isotropic refractive index; cube and kite are numerical evidence only, not general theorem. Does not prove localization on current low-frequency A=2I,N=16I case.

### F08 Learning robust marking policies for adaptive mesh refinement

作者：Andrew Gillette、Brendan Keith、Socratis Petrides。版本日期：2023-12-26。

来源：https://arxiv.org/abs/2207.06339v2

核读范围：PDF abstract,introduction,marking rules and training design；定位：PDF pp.1–2 motivation; section2 greedy/Dörfler; sections3–5 learned policies。

内容：RL optimizes marking parameters in classical SOLVE–ESTIMATE–MARK–REFINE; Poisson h/hp benchmarks; shows empirical transfer from simple2D domains to complicated2D/3D domains.

适用边界：Learning mesh marking and balancing error reduction/DoF/iteration cost already exists. This is not Maxwell nonselfadjoint transmission eigenspace certification. Do not claim generic neural marking novelty or theoretical universal generalization.


## 神经方法原文卡片

## 1. 最需要改变研究定位的四篇论文

### Neural Enrichment Finite Element Method: A Hybrid Method for Problems with Strong Oscillations and Interface Problems

Shihan Guo、Thomas Richter。arXiv:2605.09700v1，2026-05-10。预印本，未独立核验正式发表。

链接：https://arxiv.org/abs/2605.09700

读到：摘要、§2.3–2.4（PDF pp4–7）、Algorithm 2.2（p6）、§3.1 Theorem 3.1（p8，可靠性）、Assumptions 3.1–3.2 与相关逆估计（pp8–11）、Theorem 3.9（p12，局部有效性）、界面理论结果和结论定位。

已做：在稳定广义有限元 SGFEM 框架中，以神经网络提供局部富集函数，使用 Ritz 能量训练，按残差指标自适应挑选/扩充富集节点。Theorem 3.1 用 P1 子空间包含性、Galerkin 正交性和 Clément 插值导出残差估计可靠性；Theorem 3.9 的效率常数依赖局部富集函数及网格形状规则性，正文另要求富集 Gram/正则性方面的条件。

不能再作为我们创新的宽泛表述：神经网络 + FEM、局部神经富集、残差引导自适应、带可靠性/效率分析的神经富集。

区别：其理论主对象是标量椭圆与材料界面源问题，能量/Ritz 框架依赖相关强制性；不是非自伴、色散、两个场耦合的 Maxwell 传输特征值，也不是根簇和左右敏感性驱动的谱误差控制。不能直接引用其 Céa 或能量下降论证来证明我们的谱目标下降。

### Accurate and scalable deep Maxwell solvers using multilevel iterative methods

Chenkai Mao、Jonathan A. Fan。arXiv:2509.03622v1，2025-09-03。

链接：https://arxiv.org/abs/2509.03622

读到：§2.1（pp4–7）、§2.2 与 Fig.5（pp8–12）、§3 Discussion（pp13–14）、Methods 的问题和训练数据设置。题目很近，但必须区分其“TE”指二维电磁偏振，不是 transmission eigenvalue。

已做：二维时谐 Maxwell TE 偏振，经 FDFD（频域有限差分）离散。网络接收残差与材料/频率/Robin 边界信息，预测误差校正；作为 F-GMRES 的可变预条件器。进一步用 Robin-to-Robin 子域算子和 Rayleigh–Ritz 获取慢衰减子域模态，构建两层重叠 Schwarz 粗空间。它已经把神经局部校正、谱粗空间和经典迭代求解连接起来。

特别重要的性能限制：§3 p14 明确说，在其测试规模上，一张 RTX A6000 GPU 的方案比 80 核 PARDISO 约慢两倍；超过该规模、尤其大三维问题的优势是作者预期，尚待规范 benchmark。其 20–50 倍更少迭代等结果不能改写为比最佳 FEM 全流程快同等倍数。正文还指出不定系统上的大尺度稳定收敛仍需研究，尺度增加时对重叠量和更新超参数更敏感。

不能再作为我们创新的宽泛表述：网络预测误差 + GMRES、神经子域校正、用网络帮助构建谱粗空间、大域/多分辨率泛化。

区别：它求给定频率下的受迫场，子域谱用于预条件，不是求材料传输特征根及成对电场；没有由正文得到非自伴传输根簇的漏根、伪根和连续谱误差保证。残差停止准则也不自动等同未经稳定性常数放大的电场误差界。

### FieldTNN-based machine learning method for Maxwell eigenvalue problems

Jiantao Jiang、Yanli Wang、Yifan Wang、Hehu Xie。所读 arXiv:2411.15828v1，2024-11-24（稿内标注 November 26, 2024）。Crossref 核验正式文章：Journal of Computational Physics 549 (2026), 114605，published-print 为 2026-03；DOI 虽含 2025，不能因此把正式出版年写成 2025。

链接：https://arxiv.org/abs/2411.15828 ；https://doi.org/10.1016/j.jcp.2025.114605

读到：§2（pp3–4）问题；§3 和 §5 算法与积分设计；§5.2.1（p14）散度筛选；§6.4–6.5（pp22–25）立方体和三维 L 形腔体。

已做：用向量张量神经网络作为 Galerkin 基，求解多个 Maxwell 腔体特征对；用可分离结构降低高精度积分成本；非张量区域采用局部分域/紧支撑基；损失中使用散度与旋度的比值抑制不希望的模态。已经有三维电场与本征值、奇异区域及多特征对实验。

区别：PEC 腔体问题，单场 E，curl(mu^-1 curl E)=lambda epsilon E，E×n=0，实谱变分框架；不等于两种材料场 u/v 的传输条件，非线性色散谱更不能用同一 Rayleigh 商论证。不能声称“用神经网络算三维 Maxwell 特征值与电场”本身全新。

### Embedding a de Rham Complex Structure into Eig-PIELM for Maxwell Eigenvalue Problems

Hao Kang、Liang Li、Xing Li。arXiv:2611.02337v1，2026-11-02。非常近期预印本，正式发表和外部验证未核验。

链接：https://arxiv.org/abs/2611.02337

读到：§2–3（pp3–10）相容空间与梯度投影；Theorem 4.2 / Corollary 4.3（pp11–12）、正定性结论和采样条件（pp12–13）；§6 Conclusion（p20）。

已做：把 de Rham 相容的张量积 grad–curl 空间、PEC 边界零空间与质量正交梯度去除嵌入线性系数神经特征求解。固定多项式阶次、指定域和采样单射性/材料正性条件下，建立精确序列秩/维数关系和对称正定约化本征问题。不能将“神经试探空间 + de Rham + 去梯度 + 一次多模态求解”称为我们的新组合。

作者自述的未完成内容：p20 明确把完整谱收敛理论（统一稳定交换投影、离散紧性）列为未来工作；实际三维还需把稠密全局约束约化改为稀疏、局部或块结构。固定阶代数消除已表示梯度，不等于整个离散序列没有谱污染。

区别：无损正系数 PEC 腔体/波导单场问题；不是色散传输谱的成对场和非自伴根簇问题。二维/三维相容空间理论不能当成已完成实际大三维测试。

## 2. 另外五篇有助于确定边界的工作

### LS-Net

完整作者：Shima Baharlouei、Jamie M. Taylor、Carlos Uriarte、David Pardo。
所读 arXiv:2410.15089v2，2025-02-12；初稿标识属 2024。
https://arxiv.org/abs/2410.15089

重点：§2.1 pp3–4、Theorem 2.2 p5、算法与 Appendix。它学习参数无关基函数，用最小二乘求每个参数的线性系数。Theorem 2.2 假设参数集紧、解映射连续可测、统一有界性和正的统一 inf-sup 常数，且陈述 U=V=H^k 的逼近存在性。不是训练算法保证，也不能直接覆盖正好奇异的本征值点或 Maxwell H(curl) 传输谱。例子为一维振子、1D Helmholtz、2D 标量界面源问题。

### Deep Fourier Residual method for solving time-harmonic Maxwell's equations

完整作者：Jamie M. Taylor、Manuela Bastidas、David Pardo、Ignacio Muga。
所读 arXiv:2305.09578v1，2023-05-16。
https://arxiv.org/abs/2305.09578

重点：§2.3 pp4–5、§3 pp5–8、§5、结论 p16。测试空间是 H0(curl)，不是任意无边界条件的 H(curl)。式 (2.8) 的残差—误差等价依赖非共振频率可逆性，常数依赖频率和材料。用 Helmholtz 分解构造正交测试基，二维/三维采用 Fourier 正弦余弦变换，3D 构造限制于可用横截面 Laplace 谱的 Cartesian product 域。本文值得借鉴正确残差范数，但未解决未知传输特征根。

### ReBaNO

Haolan Zheng、Yanlai Chen、Jiequn Han、Yue Yu。
所读 arXiv:2509.09611v1，2025-09-11。
https://arxiv.org/abs/2509.09611

重点：框架与算法、§5 实验、§6 结论（PDF p23）。离线以 PINN 作基函数，贪心选基；在线最小化物理残差找系数。当前获取的 v1 正文与其不断更新的 GitHub README 不能混作同一版本；例如 README 中 LS-Net 对照未出现在这份 v1 的相同实验描述。正文 §6 明确将理论收敛率、变化边界条件的稳健 OOD 性能列为未来工作。它的 1D Poisson、2D Darcy、2D Navier–Stokes 数值跨分辨率结果不能证明我们 H(curl) 传输谱的跨网格正确性。

### FERN

Zecheng Zhang、Hao Liu、Guosheng Fu、Hayden Schaeffer、Guang Lin。
所读 arXiv:2510.26962v1，2025-10-30。
https://arxiv.org/abs/2510.26962

重点：§2.1–2.4 pp4–6。把局部 FEM hat 函数写成 ReLU 组合，学习其中心/宽度，由 branch 网络输出展开系数。已有可学习局部支撑/自适应空间的 operator-learning 范例；与我们保留边元相容关系、物理求解系数及传输根簇不同。不能简单称“让神经元变成有限元基函数”全新。

### Recurrent neural networks as optimal mesh refinement strategies

正式元数据：Jan Bohn、Michael Feischl，Computers & Mathematics with Applications 97 (2021), 61–76，DOI 10.1016/j.camwa.2021.05.018。
所读 arXiv:1909.04275v2，2020-08-07，预印本作者顺序 Michael Feischl、Jan Bohn；不要把预印本首页期刊样式当作最终期刊。
https://arxiv.org/abs/1909.04275

重点：摘要、§2.7 Theorem 2.3（p6）与 Corollary 2.5（p7）、§2.8 Theorem 2.8（pp7–8）、§3 的解释。已有用 RNN 实现 estimate→mark、模型参数数目不随网格规模增长，并在给定假设下建立最优网格细化策略的存在性。理论构造存在不等于实际训练必然找到。主例为二阶椭圆，另有依赖可近似解的广义存在性结果；不能直接给传输根簇提供后验指标或收敛率。

## 3. 对新方向的建议

宽泛组合已经非常拥挤。最有希望的窄问题不是“NN + FEM + 物理残差”，而是：

**针对三维非自伴/色散 Maxwell 传输根簇，构造与共同 (u,v) 场子空间相关、对相位和簇内换基不敏感的局部后验误差量；用它训练/筛选相容局部神经富集，再由可靠的物理方程检查和保底自适应步骤控制精度。**

可能的新贡献应明确落在：1）根簇/双场/局部误差之间的分析；2）在传输谱环境里保持相容性、全纯或适当亚纯结构及稳定性的局部富集构造；3）真正的同精度总成本结果。网络选位置、Dörfler 标记、神经富集和迭代校正分别都有先例。

重要障碍：不能假设存在普通正定 Ritz 能量；不能把未知特征根处的逆算子当成有界源映射；双根应比较子空间而非任意编号向量；源问题残差小不直接等于传输场误差小；自适应变化的网络若依赖复频率且不是解析，可能破坏全纯框架。可先对一个根簇/轮廓冻结富集空间，再做该轮谱求解，把自适应作为外层更新。

对当前项目，先用现有三个根簇做 E043 诊断。更进一步的窄选题可以是“传输根簇敏感性引导的相容局部神经富集及双场后验误差分析”。这是一项有研究价值的候选，不能写成已证明具有原创优先权。


## 新增最接近的非自伴子空间学习先例

**Haoqian Li**，共同作者 **Jiguang Sun、Zhiwen Zhang**。*Deep Eigenspace Network for Parametric Non-self-adjoint Eigenvalue Problems*，arXiv:2512.20058v2，2026-03-12。

链接：https://arxiv.org/abs/2512.20058v2

核读：摘要与§1–3框架/问题定义；§4.1（PDF第12–15页）Assumption4.1、Lemma4.2、Theorem4.4；§4.2（第17–18页）与Theorem4.8陈述及推导。未独立复核全部定理。

内容：以参数化非自伴Steklov为应用，学习整组特征子空间，用几何适应POD、FNO及跨模态耦合，Grassmann损失避免逐向量标签不连续；作者讨论预解式小扰动条件下的投影稳定性，以及可对角化受限铅笔、条件数相关的Ritz值误差界。

边界：其根簇学习和子空间扰动分析是直接先例，不能将这些宽泛思路称为我们的新意。该文不是三维色散Maxwell双场传输的局部神经校正/后验估计；也不能仅因对象不同就自动确认我们的原创性。
