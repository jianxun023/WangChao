# 关键数学理论与完整证明 {#theory-chain}

本章将原有理论整理为八组命题。除特别说明外，固定网格 $h$、材料参数及谱点；$G=R^*R>0$、$H=R_b^*R_b>0$，$\|u\|_X=\|Ru\|_2$，$\|g\|_Y=\|R_bg\|_2$。$L$ 表示某一源矩阵，$P$ 表示满列秩的 Galerkin 基，$C=J^T$ 为边界限制。星号为共轭转置，$T$ 上标为普通转置。源及降阶矩阵是否可逆必须针对所声明的区域另行核验。

下列结论均为有限维标准原理或其直接组合。它们构成本研究的方法依据，未宣称学术原创；对连续 Maxwell 问题的推广不自动成立。

## K1：约束、源线性、全纯性与互易性

**假设。** $M$ 为实对称正定矩阵；$D_0$ 的列线性无关，且 $CD_0=0$、$CE_I=0$、$CJ=I$。网络边积分输出 $F_\theta$ 为实矩阵，训练后对 $\eta$ 固定。定义

$$Q=I-D_0(D_0^TMD_0)^{-1}D_0^TM,\qquad P_b=QJ,\qquad Y_\theta=QE_IF_\theta.$$

另假设 $L(\eta)$ 在开集 $U$ 上全纯，$P^TL(\eta)P$ 在 $U$ 上可逆，其中 $P$ 是 $\operatorname{span}[P_b,Y_\theta]$ 的固定实基。对互易性进一步假设全阶 $L$ 在讨论点可逆，$L^T=L$，$J,H$ 为实矩阵且 $H^T=H$。

**结论。** $Q^2=Q$、$D_0^TMQ=0$、$CQ=C$。因此

$$CP_b=I,\qquad CY_\theta=0,\qquad D_0^TMY_\theta=0.$$

若 $\operatorname{rank}Y_\theta=p$，则总空间维数为 $m+p$。降阶源

$$\widetilde S(\eta)=P(P^TL(\eta)P)^{-1}P^TJH$$

对边界输入复线性，在 $U$ 上全纯。若 $F=C L^{-1}JH$，则全阶和降阶边界响应均满足 $(HF)^T=HF$，白化响应 $R_bFR_b^{-1}$ 为复对称矩阵。

**证明。** 记 $A=D_0^TMD_0$。由正定性和满秩，$A>0$。令 $V=D_0A^{-1}D_0^TM$，直接计算得 $V^2=V$，故 $Q^2=(I-V)^2=Q$，并且

$$D_0^TMQ=D_0^TM-AA^{-1}D_0^TM=0.$$

由 $CD_0=0$ 得 $CQ=C$，进而得到三个边界/散度恒等式。从 $Y_\theta$ 取出 $p$ 个独立列组成 $Y_0$。若 $P_ba+Y_0b=0$，左乘 $C$ 得 $a=0$；再由 $Y_0$ 满列秩得 $b=0$，因此总维数为 $m+p$。

源公式是固定矩阵对 $g$ 的作用，因此复线性。$P^TLP$ 的元素是全纯函数的固定线性组合；其逆可写成伴随矩阵除以非零行列式，所以在 $U$ 全纯。乘积仍全纯，且

$$\partial_\eta\widetilde S=-P L_r^{-1}L_r' L_r^{-1}P^TJH,\qquad L_r=P^TLP.$$

最后，$HF=HJ^TL^{-1}JH$ 在普通转置下不变；实基使 $P^TLP$ 也复对称，降阶同理。利用 $H=R_b^TR_b$，有

$$R_bFR_b^{-1}=R_bJ^TL^{-1}JR_b^T,$$

其转置不变。证毕。

**对研究的含义。** 这些结构由构造保证，而不是通过拟合损失近似满足。结论没有给出降阶矩阵在整个目标矩形可逆的保证。一般复空间未必有实基；原文印刷的非对称材料也不能直接使用上述互易假设。对应原编号 L1、L2、N1、RCP1。

## K2：最佳空间逼近、完整残差与输出误差

**假设。** 有限维半双线性型 $a(u,z)=z^*Lu$ 对第一变量线性、第二变量共轭线性，满足

$$|a(u,z)|\le M_a\|u\|_X\|z\|_X.$$

全阶解 $u_h$ 存在；子空间 $W$ 上的 inf-sup 常数定义为

$$\beta_r=\inf_{0\ne w\in W}\sup_{0\ne z\in W}
\frac{|a(w,z)|}{\|w\|_X\|z\|_X}>0.$$

令 $u_r\in W$ 满足精确 Galerkin 方程。对残差界，再假设全阶稳定常数 $\beta_h>0$。

**结论。**

$$\|u_h-u_r\|_X\le\left(1+\frac{M_a}{\beta_r}\right)\inf_{w\in W}\|u_h-w\|_X.$$

对任意近似场 $v$，完整残差 $r_v=JHg-Lv$ 满足

$$\|u_h-v\|_X\le\beta_h^{-1}\|R^{-*}r_v\|_2,\qquad
\beta_h=\sigma_{\min}(R^{-*}LR^{-1}).$$

**证明。** $\beta_r>0$ 意味着有限维降阶方阵可逆。任取 $w\in W$，Galerkin 正交性给

$$a(u_r-w,z)=a(u_h-w,z),\qquad z\in W.$$

所以 $\beta_r\|u_r-w\|_X\le M_a\|u_h-w\|_X$。由三角不等式，再对 $w$ 取下确界，得到第一式。对任意 $v$，误差满足 $L(u_h-v)=r_v$。白化后有

$$R(u_h-v)=(R^{-*}LR^{-1})^{-1}R^{-*}r_v.$$

逆矩阵二范数为 $\beta_h^{-1}$，得到第二式。证毕。

**完整输入算子形式。** 对 $S=L^{-1}JH$ 及任意 $\widetilde S$，逐列或直接右乘 $R_b^{-1}$ 得

$$\|R(S-\widetilde S)R_b^{-1}\|_2
\le\beta_h^{-1}\|R^{-*}(JH-L\widetilde S)R_b^{-1}\|_2.$$

以 Frobenius 范数替代右端二范数仍是上界。若 $\|C\|_{X\to Y}\le1$，则两个源的边界差误差满足

$$\|\widetilde T_w-T_w\|_2\le
\sum_{j=0}^1\|R(S_j-\widetilde S_j)R_b^{-1}\|_2.$$

这是先对单位边界输入应用迹有界性与三角不等式，再取上确界的结果。本模型 $G=K+M+B$，由 $u^*Bu\le u^*Gu$ 可得所需迹界。

**实现误差补充。** 若实际组装型、载荷和线性求解残差分别有界为 $\delta_a,\delta_\ell,\epsilon_{\rm solve}$，则对计算解 $\widetilde u\in W$，

$$\|u_r-\widetilde u\|_X\le\beta_r^{-1}
(\delta_\ell+\delta_a\|\widetilde u\|_X+\epsilon_{\rm solve}).$$

证明只需把 $a(u_r-\widetilde u,z)$ 分解为载荷差、双线性型差和代数残差，再使用 inf-sup。该项与准最优误差相加得到总源误差。

**对研究的含义。** 满秩、低损失和低降阶残差均不代替稳定性。浮点奇异值只是诊断值，认证需要可靠下界。对应原编号 T1–T3、L4、N5。

## K3：边界秩障碍与有限探测限制

**假设。** 完整边界空间维数为 $m$。两源使用基 $P_0,P_1$，列数为 $r_0,r_1$；相关降阶矩阵可逆。另设探测矩阵 $U\in\mathbb C^{m\times q}$ 满足 $U^*U=I_q$ 且 $q<m$。

**结论一。** $\operatorname{rank}\widetilde T\le r_0+r_1$；若两源共享同一个 $r$ 维基，则 $\operatorname{rank}\widetilde T\le r$。当相应上界小于 $m$ 时，边界矩阵对所有可逆源谱点都奇异。

**证明。** 每个降阶源算子的秩不超过其基维数，左右乘矩阵不增秩，两矩阵之差的秩不超过秩之和。共享基时可将 $CP$ 从左侧提出，所以秩至多 $r$。证毕。

**结论二。** 对任意 $c>0$，存在一般线性误差算子 $E$ 使

$$RER_b^{-1}U=0,\qquad\|RER_b^{-1}\|_2=c.$$

**证明。** 因 $q<m$，可取单位 $v\in\ker U^*$，再取单位 $a\in\mathbb C^n$。定义 $E=cR^{-1}av^*R_b$。前式由 $v^*U=0$ 得到，后式由单位向量秩一矩阵 $av^*$ 的唯一非零奇异值为 1 得到。证毕。

**对研究的含义。** 保留 288 个边界提升可避免最直接的秩不足障碍，但不保证无伪根。32 个方向上的小损失一般不能控制 288 维输入的全部误差。上述秩一反例不是本 Maxwell 神经空间可达性的证明，也不是第三轮误差唯一原因的证明。对应原编号 L3、N7。

## K4：Schur 求解与残差压缩的精确性

**假设。** $P_b,Z$ 为固定实矩阵，$CP_b=I$、$CZ=0$、$Z^TGZ=I$。$W$ 满列秩，$L^T=L$。定义 $F=JHR_b^{-1}$，

$$\begin{aligned}
C_b&=P_b^TLP_b, & D_b&=P_b^TLZ,\\
E_s&=Z^TLZ-D_b^TC_b^{-1}D_b,& b_0&=C_b^{-1}P_b^TF,\\
f&=-D_b^Tb_0,& A_s&=W^TE_sW.
\end{aligned}$$

假设 $C_b,A_s$ 均可逆。

**结论。** 令 $a=A_s^{-1}W^Tf$，则

$$\widetilde U=P_bb_0+(Z-P_bC_b^{-1}D_b)Wa$$

等于空间 $\operatorname{span}[P_b,ZW]$ 中、右端为 $F$ 的 Galerkin 解。

**证明。** $Z^TF=0$ 来自 $CZ=0$。块方程为

$$\begin{pmatrix}C_b&D_bW\\W^TD_b^T&W^TZ^TLZW\end{pmatrix}
\begin{pmatrix}t\\a\end{pmatrix}=
\begin{pmatrix}P_b^TF\\0\end{pmatrix}.$$

第一行给 $t=b_0-C_b^{-1}D_bWa$；代入第二行得 $A_sa=W^Tf$，再代回 $P_bt+ZWa$ 即得结论。可逆性保证过程可逆。证毕。

**残差压缩。** 将白化残差写为 $R_0-A_RX$，取薄 QR $A_R=Q_RB_R$，$Q_R^*Q_R=I$。令 $C_R=Q_R^*R_0$、$R_\perp=R_0-Q_RC_R$，则对任意探测矩阵 $U$，

$$\|(R_0-A_RX)U\|_F^2=
\|(C_R-B_RX)U\|_F^2+\|R_\perp U\|_F^2.$$

**证明。** $Q_R^*R_\perp=0$，将 $R_0-A_RX=Q_R(C_R-B_RX)+R_\perp$ 代入并展开平方范数，交叉项为零。证毕。

**逐点稳定性补充。** 令 $V=[P_b,ZW]$、$G_r=V^TGV$、$s=\sigma_{\min}(A_s)>0$、$d=\|C_b^{-1}D_bW\|_2$。精确块 LU 分解给

$$\beta_r\ge\left[\lambda_{\max}(G_r)(1+d)^2
\max\{\|C_b^{-1}\|_2,s^{-1}\}\right]^{-1}.$$

这里 $\beta_r$ 是 $\operatorname{range}(V)$ 上按 $X$ 范数定义的 inf-sup 常数。上下三角因子逆的范数至多 $1+d$，中间对角块逆的范数为上述最大值；再用 $G_r$ 白化即得。它解释了 Schur 奇异值与完整稳定常数的关系，同时表明只惩罚 Schur 奇异值不能忽略其余常数。

**对研究的含义。** 训练中从 416 阶缩到 128 阶是精确消元；残差 QR 未丢弃正交剩余项。浮点求值仍需预检；有限点稳定性不能推成区域证书。对应原编号 N4、N6、N8。

## K5：对偶误差恒等式及同空间指标退化

**假设。** $L$ 和 $P^*LP$ 可逆。$U=L^{-1}F$，$\widetilde U=P(P^*LP)^{-1}P^*F$，$r=F-L\widetilde U$。令全对偶矩阵满足 $L^*Z_d=C^*R_b^*$。

**结论。** 对任意同空间对偶 $Z_r=PA$，

$$R_bC(U-\widetilde U)=Z_d^*r=(Z_d-Z_r)^*r,\qquad Z_r^*r=0.$$

对两源边界差，

$$\Delta T_w=\widetilde T_w-T_w=-Z_{d,1}^*r_1+Z_{d,0}^*r_0.$$

**证明。** 由 $U-\widetilde U=L^{-1}r$ 及 $Z_d^*=R_bCL^{-1}$ 得第一恒等式。Galerkin 方程给 $P^*r=0$，所以 $Z_r^*r=A^*P^*r=0$。两源应用同一恒等式并按 $\widetilde T-T$ 取符号即可。证毕。

**非零真实误差的反例。** 取 $L=I_2$、$P=e_1$、$F=C^*=e_2$、$R_b=1$。此时 $\widetilde U=0$，同空间对偶加权残差为零，而真实输出误差为 1。这是一般有限矩阵反例，不宣称由当前 Maxwell 网络可达。

**误差乘积解释。** 对 $Y$ 范数为 1 的边界输入 $g,q$，定义全对偶解 $L^*z(q)=C^*Hq$。若 $a$ 的有界常数为 $M_a$，则

$$|q^*HC(u-u_r)|\le M_a\|u-u_r\|_X\inf_{z_r\in W}\|z(q)-z_r\|_X.$$

证明是在恒等式中减去任意 $z_r$，再应用双线性型有界性。对单位 $g,q$ 取上确界可得边界算子误差界。因此改善原、对偶共同空间有理论动机，但使用退化为零的同空间残差不能直接估计真实输出误差。对应原编号 RCP3、N10。

## K6：逆扰动、轮廓计数与节点间控制

**点态假设。** $T_w$ 可逆，$\Delta=\widetilde T_w-T_w$，$\rho=\|T_w^{-1}\Delta\|_2$。

**点态结论及证明。** 乘积范数界给

$$\rho\le\|T_w^{-1}\|_2\|\Delta\|_F
=\|T_w^{-1}\|_2\|T_w\|_F\,\epsilon_T,\qquad
\epsilon_T=\frac{\|\Delta\|_F}{\|T_w\|_F}.$$

若 $\rho<1$，写 $\widetilde T_w=T_w(I+T_w^{-1}\Delta)$，由 Neumann 级数及逆矩阵差恒等式，

$$\|\widetilde T_w^{-1}-T_w^{-1}\|_2
\le\frac{\rho}{1-\rho}\|T_w^{-1}\|_2.$$

**轮廓假设。** $D$ 为有界 Jordan 域、$\Gamma=\partial D$ 正向分段光滑；$T_w,\widetilde T_w$ 在 $\overline D$ 的某邻域全纯，$T_w$ 在 $\Gamma$ 可逆，且

$$\rho_\Gamma=\sup_{\eta\in\Gamma}\|T_w^{-1}(\eta)\Delta(\eta)\|_2<1.$$

**轮廓结论。** 两个行列式在 $D$ 内的零点数按代数重数计相同。

**证明。** 令 $T_t=T_w+t\Delta$，$0\le t\le1$。在轮廓上，$T_t=T_w(I+tT_w^{-1}\Delta)$，第二因子由 Neumann 级数可逆。因此 $\det T_t$ 在轮廓非零。辩值原理给

$$N(t)=\frac{1}{2\pi i}\int_\Gamma
\operatorname{tr}(T_t^{-1}T_t')\,d\eta.$$

该整数值函数随 $t$ 连续，所以恒定，$N(0)=N(1)$。证毕。

**节点间控制。** 按弧长参数化轮廓，令 $K(s)=T_w(\gamma(s))^{-1}\Delta(\gamma(s))$。若分段绝对连续且有可靠上界 $\|K'(s)\|\le L_K$，节点覆盖所有分段端点、最大弧长间距为 $\Delta s$，则

$$\rho_\Gamma\le\max_i\|K(s_i)\|+\tfrac12L_K\Delta s.$$

证明：任一点到最近节点弧长不超过 $\Delta s/2$，积分导数后用三角不等式。若已知可靠上界 $\|T_w^{-1}\|\le M$、$\|T_w'\|\le M_1$、$\|\Delta\|\le\epsilon$、$\|\Delta'\|\le\epsilon_1$，则逆矩阵导数公式给 $L_K\le M^2M_1\epsilon+M\epsilon_1$。

**对研究的含义。** 三个谱点上的平均损失不控制未见谱点；有限点 $\rho<1$ 不验证全轮廓条件。总根数相同也不保证位置正确，须对孤立根簇分别控制。当前未获得可靠节点间界和舍入证书。源矩阵存在极点时需使用亚纯计数，不能直接套用此处全纯结论。对应原编号 T4、T5、L5、N11。

## K7：直接谱等价、极点计数与根位置敏感度

**离散谱等价假设。** $H$、两个源矩阵 $L_1,L_0$ 可逆。以共享边界 $t$ 表示 $u=(u_I,t)$、$v=(v_I,t)$；$A_1=2K-16\eta M$、$A_0=K-\eta M$。定义

$$\mathcal P_h(\eta)=
\begin{pmatrix}
A_{1,II}&0&A_{1,Ib}\\
0&-A_{0,II}&-A_{0,Ib}\\
A_{1,bI}&-A_{0,bI}&A_{1,bb}-A_{0,bb}
\end{pmatrix}.$$

**结论与证明。** 若 $T_hg=0$、$g\ne0$，两个源解边界相同，内部方程给前两块行，边界方程相减使共同的载荷及阻抗项抵消，得到第三行。反之，对 $\mathcal P_h$ 的非零核向量定义

$$g=H^{-1}(A_{1,bI}u_I+A_{1,bb}t)-it.$$

第三块行保证两源的 $g$ 相同。若 $g=0$，源可逆性迫使两场为零，矛盾。因此核一一对应。相同论证适用于保留边界的降阶空间。

**亚纯计数关系。** 假设矩阵为多项式函数且在某点正则。构造

$$\mathcal F=\begin{pmatrix}L_1&0&-JH\\0&L_0&-JH\\C&-C&0\end{pmatrix}.$$

对前两块 Schur 消元得 $\det\mathcal F=(-1)^m\det L_1\det L_0\det T_h$，其中 $m$ 为边界维数，本实验 $m=288$。另一种消元先用变量 $t=v_b$、$d=u_b-v_b$，由最后一组方程令 $d=0$，边界行相减消去共同源，再消去源变量，剩下 $\mathcal P_h$。置换、行相减及变量变换仅带来非零常数，故

$$\det T_h=c_0\frac{\det H\det\mathcal P_h}{\det L_1\det L_0},\qquad c_0\ne0.$$

在相关行列式均无轮廓零点时，取对数导数积分，绕数等于传输根数减去两套源极点数；共同零点的抵消由恒等式计入。故跨下半平面的搜索不能忽略源极点。

**简单根敏感度假设。** $F,E$ 在 $\eta_0$ 附近全纯，$\operatorname{rank}F(\eta_0)=m-1$，存在非零 $x,y$ 满足

$$Fx=0,\quad y^*F=0,\quad y^*F'(\eta_0)x\ne0.$$

**结论及证明。** 对 $F_t=F+tE$，充分小 $t$ 下存在局部解析根支，

$$\eta(t)=\eta_0-t\frac{y^*E(\eta_0)x}{y^*F'(\eta_0)x}+O(t^2).$$

秩假设使 $\operatorname{adj}F(\eta_0)=cxy^*$、$c\ne0$。对 $f(\eta,t)=\det(F+tE)$ 使用行列式导数公式，有 $f_\eta=c y^*F'x\ne0$、$f_t=c y^*Ex$。解析隐函数定理给出根支，求导得上式。证毕。

**对研究的含义。** 平均输出误差未必对准敏感的左右核方向。当前重复根簇不能直接套简单根公式；$t=1$ 也不能在没有余项控制时当严格全局界。直接完整矩阵分解避免了粗轮廓采样误差，但浮点分解仍不是区间认证。对应原编号 D3、D5、N3、T6。

## K8：AdamW 重启与条件式下降

**假设。** 参数 $\theta\in\mathbb R^d$、原始梯度 $g=\nabla J(\theta)$ 有限。裁剪后 $q=\gamma g$，$\gamma=\min\{1,5/(\|g\|_2+10^{-6})\}$。历史状态为 $(m,v,t_0)$，$v\ge0$；$\beta_1=0.9$、$\beta_2=0.999$、$\epsilon=10^{-8}$、权重衰减 $\lambda=10^{-6}$，不使用 AMSGrad 或最大化模式。

**一步公式。** 各分量逐元素运算：

$$\begin{aligned}
t&=t_0+1,\\
m^+&=\beta_1m+(1-\beta_1)q,\\
v^+&=\beta_2v+(1-\beta_2)q^2,\\
p&=\frac{m^+/(1-\beta_1^t)}{\sqrt{v^+/(1-\beta_2^t)}+\epsilon},\\
\theta^+&=(1-\alpha\lambda)\theta-\alpha p.
\end{aligned}$$

**重置首步结论及证明。** 若 $m=v=0,t_0=0$，偏差修正因子约去后 $p_i=q_i/(|q_i|+\epsilon)$。当非零 $|q_i|\gg\epsilon$ 时，$|p_i|$ 接近 1，故其二范数可接近 $\sqrt d$。所以梯度裁剪本身不保证参数更新很小。保留状态则同时改变 $m,v$ 和偏差修正计数，不能仅凭当前梯度决定下一步。

**明确反例。** 一维 $J(\theta)=\theta^2/2$，$0<\theta<5-10^{-6}$、$\lambda=0$、重置状态时，裁剪不激活，

$$\theta^+=\theta\left(1-\frac{\alpha}{\theta+\epsilon}\right).$$

故 $J(\theta^+)>J(\theta)$ 当且仅当 $\alpha>2(\theta+\epsilon)$。这是一般优化反例，不是 Maxwell 可达性反例，也不说明 carry 一定优于 reset。

**下降假设。** 令 $d=\lambda\theta+p$，假设整个线段 $\theta-s\alpha d$、$0\le s\le1$ 位于 $J$ 可微且梯度 $L_J$-Lipschitz 的区域，$L_J>0$。

**结论。**

$$J(\theta-\alpha d)\le J(\theta)-\alpha g^Td+
\tfrac12L_J\alpha^2\|d\|_2^2.$$

若 $g^Td>0$ 且 $0<\alpha<2g^Td/(L_J\|d\|^2)$，则严格下降。

**证明。** 沿线段积分得到

$$J(\theta-\alpha d)-J(\theta)
=-\alpha\int_0^1\nabla J(\theta-s\alpha d)^Td\,ds.$$

减加 $g$，用 Lipschitz 条件和 Cauchy–Schwarz 估计余项为
$\alpha\int_0^1L_Js\alpha\|d\|^2ds=L_J\alpha^2\|d\|^2/2$。代入步长条件即得严格负差。证毕。

**对研究的含义。** 实际 $L_J$、整段光滑域以及奇异值重合处的可微性均未认证。第六轮观察支持当前固定目标下的小学习率协议，不构成全局训练收敛或其它目标上的结论。对应原编号 N12、N13。

## 理论链的整体使用方式

理论链为：空间最佳逼近经 $\beta_r^{-1}$ 放大形成源误差，完整残差可作后验检查，源误差传到边界输出，再经 $T_w^{-1}$ 和谱条件数放大，最后在全轮廓前提下连接根计数与根位置。每一环的常数、可逆域和误差范数都不能省略。

若在整个轮廓上有统一最佳逼近量 $d_j$、有界常数 $M_j$、降阶稳定下界 $b_j>0$，则

$$\Delta_\Gamma=\|C\|\sum_{j=0}^1(1+M_j/b_j)d_j$$

上界边界算子误差。再满足 K6 的全纯/无极点前提，且 $\sup_\Gamma\|T_w^{-1}\|\Delta_\Gamma<1$，即可由 K2 和 K6 得到固定离散的计数保持。该推论适用于任何满足条件的空间，不能单凭它宣称神经元优于 POD。

连续谱误差、网格一致稳定性、共同源解流形的近似效率与优化可达性仍是额外问题。当前最有价值的研究方向正位于这些条件尚未接通的地方。
