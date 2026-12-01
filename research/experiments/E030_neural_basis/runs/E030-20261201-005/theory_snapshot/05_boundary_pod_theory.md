# 保留边界的加权 POD 基线 v0.1

日期 2026-12-01。本文件给出 E020 的全部空间构造与理论依据。POD 是后续神经空间的确定性比较基线，不包含神经训练。

## 1. 完整数学设置

Ω=(0,1)³、A=2I、N=16I、η=k²，复内积对第一变量线性。V_h 为最低阶 Nédélec 空间，矩阵 K、M、B 分别对应旋度、L²、切向边界质量双线性型，G=K+M+B。设 C 为边界系数限制、J=Cᵀ，H=JᵀBJ。定义

$$
L_1(\eta)=2K-16\eta M-iB,\qquad
L_0(\eta)=K-\eta M-iB,\qquad
S_j(\eta)=L_j^{-1}JH.
\tag{POD1}
$$

其源问题弱式为

$$
(A_j\operatorname{curl}u,\operatorname{curl}z)
-\eta(N_ju,z)-i\langle\gamma u,\gamma z\rangle
=\langle g,\gamma z\rangle,\quad z\in V_h.
$$

源输入 g∈Y_h 的范数为 ||g||H，场范数为 ||u||G。全部量无量纲化。L_j 可逆性仅在所用训练与验证点检查。

令 D₀ 为内部顶点梯度矩阵，M 正定，D₀ 满列秩。构造

$$
Q=I-D_0(D_0^*MD_0)^{-1}D_0^*M,\qquad
P_b=QJ .
\tag{POD2}
$$

## 2. 引理 P1，边界提升与内部剩余

**假设。** CD₀=0，CJ=I。Q 使用 POD2。源解 u=S_jg 满足 D₀*Mu=0。

**结论。** CP_b=I。内部剩余 w=u−P_bCu 满足 Cw=0、D₀*Mw=0。

**证明。** 因 CD₀=0，CQ=C，因此 CP_b=CQJ=CJ=I。于是 Cw=Cu−CP_bCu=0。另一方面 D₀*MQ=0，故 D₀*Mw=D₀*Mu−D₀*MQJCu=0。证毕。

源解的约束由 D₀*L_ju=D₀*JHg=0 推出。利用 KD₀=0、BD₀=0 和 η≠0，得到 D₀*Mu=0。这里 N 是非零常数倍 I，无法不加分析地推广到一般 η 依赖各向异性材料。

## 3. 训练快照与加权 POD

取 G=R*R、H=R_b*R_b。用 g_q=R_b⁻¹e_q 作为完整 H 标准正交边界输入。对训练点 η_ℓ 和 j∈{0,1}，收集

$$
W_\ell^{(j)}=
(I-P_bC)S_j(\eta_\ell)R_b^{-1},
\qquad
Z=R[W_1^{(0)},W_1^{(1)},\ldots,W_L^{(1)}].
\tag{POD3}
$$

设 Z=UΣV* 为奇异值分解，内部 POD 基 Φ_p=R⁻¹U[:,1:p]。整体空间为

$$W_p=\operatorname{span}[P_b,\Phi_p],\quad \dim W_p=m+p.\tag{POD4}$$

在精确算术且选取非零奇异值时，Φ_p 属于零迹、离散散度兼容内部空间。随后对 R[P_b,Φ_p] 做 QR，得到 G 标准正交基 P。P 对 η 固定，且总空间不变。

## 4. 定理 P2，加权 POD 的训练最佳性

**假设。** Z 是固定快照矩阵，p 不超过其秩。比较所有 p 维 G 正交内部子空间的正交投影误差。

**结论。**

$$
\min_{\Psi^*G\Psi=I_p}
\|R(W-\Psi\Psi^*GW)\|_F^2
=\sum_{q>p}\sigma_q(Z)^2,
\tag{POD5}
$$

其中 W 是 POD3 的快照拼接，Φ_p 达到该值。若快照满足引理 P1 的约束，则选择 Φ_p 也满足同一约束。

**证明。** 令 U_p=RΨ，约束等价于 U_p*U_p=I。投影误差平方为 ||Z||F²−tr(U_p*ZZ*U_p)。设 ZZ* 的本征向量为 v_q，对应本征值 σ_q²，则后一项为 Σ_q σ_q² t_q，其中 t_q=||U_p*v_q||²，0≤t_q≤1 且 Σ_qt_q=p。按本征值降序，最大值不超过前 p 个本征值之和，取前 p 个本征向量达到。故最小残差为尾部平方和。对非零奇异值，其左奇异向量属于 Z 的列空间，反变换后属于 W 的列空间，因而保留线性约束。证毕。

P2 只证明训练快照的正交投影最佳性，不证明 Galerkin 解最佳，不保证测试谱点精度，也不证明 POD 优于任何神经方法。

## 5. Galerkin、完整源误差与边界误差

对整体 G 正交基 P，定义

$$
L_{j,p}=P^*L_jP,\quad
\widetilde S_j=PL_{j,p}^{-1}P^*JH,\quad
T=C(S_1-S_0),\quad \widetilde T=C(\widetilde S_1-\widetilde S_0).
\tag{POD6}
$$

源算子绝对误差和相对误差为

$$
E_j=\|R(S_j-\widetilde S_j)R_b^{-1}\|_2,\qquad
e_j=E_j/\|RS_jR_b^{-1}\|_2.
\tag{POD7}
$$

因为输入使用完整边界空间，该量是该谱点处的最坏源误差，超出有限随机源的平均误差。

L_j 的全阶稳定常数 β_j=σ_min(R^{-*}L_jR⁻¹)，降阶稳定常数 β_{j,p}=σ_min(L_{j,p})，后者利用 P*GP=I。对完整残差矩阵 ℛ_j=JH−L_jS̃_j，有

$$
E_j\le
\beta_j^{-1}\|R^{-*}\mathcal R_jR_b^{-1}\|_2.
\tag{POD8}
$$

**证明。** 对任意 ||g||H=1，误差满足 L_j(S_j−S̃_j)g=ℛ_jg。使用完整 inf-sup 常数得到场误差界，再对所有单位 g 取上确界，得到 POD8。

边界误差与相对扰动为

$$
E_T=\|R_b(\widetilde T-T)R_b^{-1}\|_2,\qquad
\rho_{\rm point}=
\|(R_bTR_b^{-1})^{-1}R_b(\widetilde T-T)R_b^{-1}\|_2.
\tag{POD9}
$$

因为 X 范数含边界迹项，||C||_{X→Y}≤1，所以 E_T≤E₀+E₁。这是理论台账 L4 的本次具体形式。

ρ_point 只针对测试点，本次三个测试点不构成闭合轮廓，不能据此宣称轮廓计数认证。完整 T1–T4 的假设和证明随每次运行快照保存。

## 6. 满约束空间对照

对照空间为 V_h^0=ker(D₀*M)，维数 n−rank D₀。它包含全部非零谱参数处的源解。以该空间作为 Galerkin 空间时，在降阶矩阵可逆的条件下，源解应与全阶源解相同。

**证明。** 全阶源解属于 V_h^0，故满足该空间内所有测试方程。降阶问题唯一性使它就是降阶解。证毕。

该对照用于发现空间构造、复共轭或求解层错误。其维数减少仅来自解析梯度约束消除，不能归因于 POD 学习。
