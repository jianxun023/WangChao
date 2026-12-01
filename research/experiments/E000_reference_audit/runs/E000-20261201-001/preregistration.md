# E000 三维参考装配、直接谱与源极点审计

## 目的与预注册

本次建立单位立方体、A=2I、N=16I 的独立三维参考离散。研究问题是装配是否满足精确结构，以及原文 η 搜索矩形是否含源问题极点。没有神经网络、训练、数据划分或随机种子，本次全部操作确定性。

数值精度 float64/complex128。使用上游前三层网格，层号从 0 开始，四面体数为 6、48、384。目标区域为 Re η∈(1.2,2.4)、Im η∈(−0.6,0.6)，k 使用主值平方根。材料是常数标量乘单位阵，所有量按单位立方体无量纲化。

完整模型为

$$2\operatorname{curl}\operatorname{curl}u-16\eta u=0,\quad
\operatorname{curl}\operatorname{curl}v-\eta v=0,$$
$$
(u-v)\times n=0,\quad
(2\operatorname{curl}u-\operatorname{curl}v)\times n=0,\quad
\|u\|_{L^2}^2+\|v\|_{L^2}^2=1.
$$

空间为最低阶第一类 Nédélec V_h⊂H(curl,Ω)，所有离散场有 L² 切向迹，X 范数由 G=K+M+B 表示。边界系数空间的 L² Gram 矩阵为 H=JᵀBJ。复内积对第一变量线性。有向边线积分、局部基、所有矩阵、弱式对应关系、直接传输矩阵与证明完整写在本次固定附件 [离散理论全文](theory_snapshot/04_discrete_reference_theory.md)。

## 方程、算法与命题

$$
\psi_{ab}=\lambda_a\nabla\lambda_b-\lambda_b\nabla\lambda_a,\quad
K_{ij}=(\operatorname{curl}\psi_j,\operatorname{curl}\psi_i),\quad
M_{ij}=(\psi_j,\psi_i),\quad
B_{ij}=\langle\gamma\psi_j,\gamma\psi_i\rangle.
$$

$$L_1=2K-16\eta M-iB,\quad L_0=K-\eta M-iB,\quad
T_h=C(L_1^{-1}-L_0^{-1})JH.$$

直接传输矩阵为

$$
P_h=
\begin{pmatrix}
A_{1,II}&0&A_{1,Ib}\\
0&-A_{0,II}&-A_{0,Ib}\\
A_{1,bI}&-A_{0,bI}&A_{1,bb}-A_{0,bb}
\end{pmatrix},\quad
A_1=2K-16\eta M,\ A_0=K-\eta M.
$$

各结果的完整假设、陈述与证明在上述固定附件 D1–D6 中，附件哈希见 snapshot_manifest.json。

- D1 证明边自由度 Kronecker 性和二次矩公式。体/面质量矩阵分别使用四点/三点独立积分核验。
- D2 证明 KD=0 和内部梯度 BD₀=0。
- D3 在源矩阵和边界 Gram 矩阵可逆时证明 P_h 与 T_h 的核等价。
- D4 证明常系数源极点满足 Re ζ≥0、Im ζ≤0。
- D5 给出 det T_h=c₀ det H det P_h/(det L₁ det L₀)，以及绕数等于传输根数减去两套源极点数。

以上为标准离散代数推导，均有完整证明。连续问题的 Fredholm 性、连续谱收敛未在本次假设中使用。

## 冻结指标与流程

1. 从原始 MAT 文件读取网格，独立枚举边界面，核对上游边和边界面集合。
2. 解析单纯形矩组装 K、M、B；独立二次积分误差、边自由度误差、KD 缺陷以 10⁻¹¹ 为实现检查阈值。
3. 直接使用 SciPy 广义特征值分解求 P_h 的全部离散根，保存全部特征值。使用 float64 QZ，源极点使用 complex128 广义特征值分解。
4. 在目标区域内按代数重数记录根。重根只列原始根及计数，不把排序后的场误差当作模态对应。用直接谱向量构造边界输入，独立解两套源问题核验同一特征场。
5. 以每边 16、32 个节点计算边界行列式的相位增量绕数。它是采样诊断，不是严格计数证书。
6. 参考残差为 ||Ax−ηBx||₂/[(||A||F+|η|||B||F)||x||₂]。源解交叉误差用联合 G 范数。设实现核验阈值 10⁻⁸，超出时记录并调查，不能直接进入训练。

参数已在 config.json 冻结。程序的完整运行命令、版本、源码快照、网格哈希、日志与数据均随本目录保存。当前 Python 环境无 MATLAB/Octave，因此不宣称执行了 MATLAB 原程序。使用其网格及相同边基公式，借助独立积分与两套离散谱表示交叉核验。
