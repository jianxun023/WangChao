# 三维离散参考模型与源问题极点分析 v0.1

日期 2026-12-01。本文件给出 E000/E010 的全部离散定义及新增标准推导，和连续问题收敛理论分开。所有矩阵谱结论均针对固定网格。

## 1. 问题、空间与方向

Ω=(0,1)³，A=2I，N=16I，η=k²。寻找 u,v≠(0,0) 满足

$$
2\operatorname{curl}\operatorname{curl}u-16\eta u=0,\qquad
\operatorname{curl}\operatorname{curl}v-\eta v=0,
$$
$$
(u-v)\times n=0,\qquad
(2\operatorname{curl}u-\operatorname{curl}v)\times n=0.
$$

所有量已按单位立方体无量纲化，复内积对第一变量线性。令 V_h 为最低阶第一类 Nédélec 空间。每条全局边从较小顶点编号指向较大编号，自由度为该方向的线积分。定义 γw=(I−nnᵀ)w，τw=w×n。

在四面体 K 上，以 λ_a 为重心坐标，局部边 a<b 的基函数为

$$
\psi_{ab}=\lambda_a\nabla\lambda_b-\lambda_b\nabla\lambda_a,\qquad
\operatorname{curl}\psi_{ab}=2\nabla\lambda_a\times\nabla\lambda_b.
\tag{D01}
$$

先按全局顶点编号排序单元，再使用 D01，可固定全局边方向。体积取行列式绝对值，排序不要求雅可比正定。

## 2. 引理 D1，基函数与精确积分

**假设。** 单元为非退化仿射四面体，边方向与 D01 一致。

**结论。** 有向边线积分满足

$$\int_{e_{cd}}\psi_{ab}\cdot t\,ds=\delta_{(ab),(cd)}.\tag{D02}$$

且

$$
\int_K\lambda_a\lambda_b\,dx=\frac{|K|}{20}(1+\delta_{ab}),
\quad
\int_F\lambda_a\lambda_b\,ds=\frac{|F|}{12}(1+\delta_{ab}),\quad a,b\in F.
\tag{D03}
$$

**证明。** 在边 cd 上，λ_c=1−s、λ_d=s，其他 λ 为零，梯度沿该边积分分别为 −1、1 或零。因此对应边的积分为 ∫₀¹[(1−s)+s]ds=1，其他边为零。单纯形矩公式

$$
\int_S\prod_{j=0}^{d}\lambda_j^{\alpha_j}
=d!|S|\frac{\prod_j\alpha_j!}{(d+\sum_j\alpha_j)!}
$$

可由参考单纯形上的逐次一维 Beta 积分得到，再经仿射变换乘以雅可比。分别取 d=3 与 d=2、总次数 2，得到 D03。证毕。

本次实现采用 D03 直接组装质量矩阵，并用四点四面体二次精确公式独立核验。四点重心坐标由 α=(5+3√5)/20、β=(5−√5)/20 的排列构成，权重均 |K|/4。边界用 (2/3,1/6,1/6) 的三个排列，权重均 |F|/3。

## 3. 全局矩阵与边界表示

$$
K_{ij}=(\operatorname{curl}\psi_j,\operatorname{curl}\psi_i),\quad
M_{ij}=(\psi_j,\psi_i),\quad
B_{ij}=\langle\gamma\psi_j,\gamma\psi_i\rangle.
\tag{D04}
$$

K、B 半正定，M 正定。X 范数的 Gram 矩阵为 G=K+M+B。

用 I、b 分别表示内部边和边界边。J 为边界系数的零延拓矩阵，C=Jᵀ，H=JᵀBJ。边界输入用 g_h=Σ_b g_b γψ_b 表示，载荷矩阵为 BJ=JH，H 正定。输出用 γψ_b 的系数表示 γ(u−v)，其零点与 τ(u−v)=0 等价。

此处明确选择了输入 γψ_b 和输出 γψ_b 的离散空间。它与原文使用的旋转切向迹之间需注意基变换，不能直接把不同边界基下的矩阵逐项比较。

$$
L_1=2K-16\eta M-iB,\qquad L_0=K-\eta M-iB,\qquad
T_h(\eta)=C(L_1^{-1}-L_0^{-1})JH.
\tag{D05}
$$

## 4. 引理 D2，离散梯度与精确结构

**假设。** D 的每行在有向边起点为 −1、终点为 1，其余为零。

**结论。** Dq 是连续分片线性标量函数 q_h 的梯度边系数，KD=0。若 D₀ 只保留内部顶点列，则 BD₀=0。

**证明。** 梯度沿边的线积分等于端点值之差，因此其系数为 Dq。由于单元内 curl grad q_h=0，且连续标量的梯度属于兼容边空间，curl 对应的双线性型给出 KD=0。若 q_h 在边界顶点为零，其边界三角面上线性迹为零，沿面梯度为零，因此 BD₀=0。证毕。

以上矩阵恒等式在精确算术下成立。浮点实现记录归一化缺陷。

## 5. 定理 D3，直接传输矩阵与边界源算子等价

记 A₁=2K−16ηM、A₀=K−ηM。共享边界未知量 t，设 u=(u_I,t)、v=(v_I,t)。定义

$$
P_h(\eta)=
\begin{pmatrix}
A_{1,II}&0&A_{1,Ib}\\
0&-A_{0,II}&-A_{0,Ib}\\
A_{1,bI}&-A_{0,bI}&A_{1,bb}-A_{0,bb}
\end{pmatrix}
=\mathcal A_h-\eta\mathcal B_h.
\tag{D06}
$$

**假设。** H 可逆，L₁(η)、L₀(η) 可逆。

**结论。** P_h(η) 奇异当且仅当 T_h(η) 奇异，两个核通过源问题和共享边界场一一对应。

**证明。** 若 T_hg=0、g≠0，令 u=L₁⁻¹JHg、v=L₀⁻¹JHg。边界迹相同为 t。源方程内部行就是 D06 前两行。两套源方程的边界行相减时 −iHt 和 Hg 抵消，得到第三行。场不能同时为零，否则 JHg=0，结合 J 满列秩及 H 可逆得 g=0，矛盾。

反之，设 D06 有非零核向量 (u_I,v_I,t)。由共享 t 构造 u,v。定义

$$g=H^{-1}(A_{1,bI}u_I+A_{1,bb}t)-it.\tag{D07}$$

D06 第三行保证用 v 的边界行得到相同 g，故 L₁u=JHg、L₀v=JHg。若 g=0，源矩阵可逆导致 u=v=0，矛盾。因此 g≠0，且 T_hg=0。两种构造互逆。证毕。

该等价性属于同一离散模型，不能替代连续谱收敛证明。

## 6. 引理 D4，常系数源问题极点的半平面位置

**假设。** a,c>0，K、B Hermitian 半正定，M Hermitian 正定。考虑源矩阵 L(ζ)=aK−iB−cζM。

**结论。** 对 L=aK−iB−cζM 的任何特征对 (ζ,w)，

$$
\operatorname{Re}\zeta=\frac{a\,w^*Kw}{c\,w^*Mw}\ge0,\qquad
\operatorname{Im}\zeta=-\frac{w^*Bw}{c\,w^*Mw}\le0.
\tag{D08}
$$

**证明。** 左乘 w* 并除以 c w*Mw>0，得到 ζ=(a w*Kw−i w*Bw)/(c w*Mw)。三个二次型均为实数，分离实虚部即得。证毕。

该结论允许零点和实轴极点，不能直接证明实轴可逆。原文采用的跨越上下半平面矩形需要检查是否包含源极点。B1 的色散模型可由 ζ=η+δη² 的映射研究极点，不能原样沿用 η 平面的 D08。

## 7. 定理 D5，源极点与边界行列式的亚纯关系

**假设。** 使用 D04–D06，H 可逆。所有矩阵依赖 η 为多项式，至少存在一点使 L₁、L₀ 可逆且 P_h 正则。

**结论。** 存在与 η 无关的非零常数 c₀，使

$$
\det T_h(\eta)=
c_0\frac{\det H\,\det P_h(\eta)}
{\det L_1(\eta)\det L_0(\eta)}.
\tag{D09}
$$

该式先在源矩阵可逆处成立，随后按亚纯函数恒等式延拓。对 Γ 上各行列式均非零的轮廓，

$$
\operatorname{wind}_\Gamma\det T_h
=N_\Gamma(\det P_h)-N_\Gamma(\det L_1)-N_\Gamma(\det L_0),
\tag{D10}
$$

其中 N 按代数重数计多项式零点。共同零点的抵消由此恒等式自动计入。

**证明。** 构造

$$
\mathcal F(\eta)=
\begin{pmatrix}
L_1&0&-JH\\
0&L_0&-JH\\
C&-C&0
\end{pmatrix}.
$$

对前两块作 Schur 消元得到 det F=det L₁ det L₀ det T_h。另一方面将变量换成 (u_I,v_I,t=v_b,d=u_b−v_b,g)。这些置换和变量变换的行列式是非零常数。最后一组方程为 d=0，两组边界方程相减消去 g 与共享阻抗项，另一组边界方程的 g 系数为 −H。再消去 d 和 g 后剩下 D06（第二行乘 −1），故 det F=c₀ det H det P_h。合并得 D09。对数导数积分或标量辩值原理给出 D10。证毕。

**适用边界。** D10 的绕数不是在有源极点时的传输根数本身。浮点 QZ 与有限轮廓采样只是数值诊断，没有区间误差控制时不称严格认证。

## 8. 引理 D6，解析导数与物理稳定常数

源矩阵可逆时，

$$
S_j'= -L_j^{-1}L_j'S_j,\qquad
T_h'=C(S_1'-S_0'),\quad S_j=L_j^{-1}JH.
\tag{D11}
$$

证明由 L_j S_j=JH 求导后左乘 L_j⁻¹直接得到。对任意 g、a,b∈ℂ，S_j(ag₁+bg₂)=aS_jg₁+bS_jg₂，因为矩阵固定且作用线性。

G=R*R 为 Cholesky 分解时，物理 X 范数下

$$\beta_j=\sigma_{\min}(R^{-*}L_jR^{-1}).\tag{D12}$$

证明是对 trial/test 系数分别以 R 变换成 Euclidean 单位球，再应用最小奇异值定义。对误差 e，完整残差 r=L_je 满足

$$\|e\|_G\le\beta_j^{-1}\|R^{-*}r\|_2.$$

这也是理论台账 T2 的本次矩阵形式。E010 以完整残差和解析导数检验实现，不把有限差分曲线当作全纯性的证明。
