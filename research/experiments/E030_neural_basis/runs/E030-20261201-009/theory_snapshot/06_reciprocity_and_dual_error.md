# 实值空间、离散互易性与对偶误差 v0.1

日期 2026-12-01。本文件由 E020 的低维误差现象引出，给出标准代数与 Galerkin 正交性的推导。其对神经空间的用途是研究方向，是否提高精度由后续对照检验。

## 1. 设置

沿用单位立方体、A=2I、N=16I 的源问题。V_h 为实 Whitney 基的复线性扩张。K、M、B 为实对称矩阵，M 正定，G=K+M+B。边界映射 C=Jᵀ，H=JᵀBJ 正定。

$$
L_1=2K-16\eta M-iB,\qquad L_0=K-\eta M-iB,\quad
S_j=L_j^{-1}JH,\quad F_j=CS_j,\quad T=F_1-F_0.
$$

本文仅在所用 L_j 及其降阶矩阵可逆处讨论。L_j 复对称 L_jᵀ=L_j，但通常不是 Hermitian。双线性型 a(u,z)=z*Lu，内积对第一变量线性。

## 2. 定理 RCP1，保持互易性的充分条件

**假设。** Lᵀ=L，J、H 为实矩阵，Hᵀ=H>0。全阶及降阶矩阵可逆。Galerkin 空间存在实基 V∈ℝⁿˣʳ，也可用任意同空间的复基 P=VC，其中 C 可逆。

**结论。** 全阶与降阶边界响应均满足

$$
(HF)^T=HF,\qquad
(H\widetilde F)^T=H\widetilde F .
\tag{RCP1}
$$

对两套材料的差 T 同样成立。若 H=R_bᵀR_b，则白化矩阵 F_w=R_b F R_b⁻¹ 为复对称矩阵。

**证明。** HF=HJᵀL⁻¹JH。由 Lᵀ=L 和 Hᵀ=H，转置后不变。使用实基时，H F̃=HJᵀV(VᵀLV)⁻¹VᵀJH，仍是复对称。任意复基 P=VC 满足

$$P(P^*LP)^{-1}P^*=V(V^TLV)^{-1}V^T,$$

因为中间可逆 C 与 C* 相互抵消，故结论只依赖空间。最后 F_w=R_bJᵀL⁻¹JR_bᵀ，其转置仍不变，降阶同理。证毕。

**边界。** 一般复 Galerkin 空间不保证具有实基，因此仅保持 η 全纯性和源线性尚不足以自动保留该互易关系。存在实基等价于空间对复共轭封闭。该充分条件不能不经检查应用到原文印刷的非对称 F₂。

## 3. 引理 RCP2，共轭快照与实值 POD

**假设。** 质量和边界矩阵实，Lᵀ=L，训练输入为实 H 正交基。

**结论。** 对偶方程 L*z=JHq 的解算子为 S_dual=bar(S)。如果 Z 为 G 白化后的原始复快照，则

$$Z_{\mathbb R}=[\operatorname{Re}Z,\operatorname{Im}Z]\tag{RCP2}$$

与 [Z,bar(Z)]/√2 只相差右侧酉变换，所以有相同的非零奇异值和相同的左侧投影目标。Z_ℝ 的 SVD 可产生实值空间。

**证明。** L*=bar(L) 来自复对称性，因此 (L*)⁻¹JH=bar(L⁻¹JH)。右乘酉矩阵

$$
\frac1{\sqrt2}\begin{pmatrix}I&-iI\\I&iI\end{pmatrix}
$$

把 [Z,bar(Z)]/√2 变成 [Re Z,Im Z]。右侧酉变换不改变 ZZ* 或奇异值，结论成立。证毕。

该操作相当于同时提供原问题和对偶问题的训练信息，保留原快照的总平方能量。它改变了训练目标，不能把两个设置视为完全相同的信息预算。当前对称模型的对偶快照可通过共轭得到，无需额外源求解，但 SVD 工作量仍需记录。

## 4. 定理 RCP3，对偶加权的边界输出误差

**假设。** L 可逆，V_h 范数为 G。降阶 u_r∈W 满足精确 Galerkin 方程 a(u_r,w)=a(u,w)，∀w∈W。对单位边界输入 g 令 u=Sg。对单位边界测试 q，令 z(q) 解 L*z=C*Hq。双线性型满足 |a(e,z)|≤M_a||e||G||z||G。

**结论。**

$$
q^*HC(u-u_r)=z(q)^*(JHg-Lu_r)
=(z(q)-z_r)^*(JHg-Lu_r),\quad z_r\in W.
\tag{RCP3}
$$

故

$$
\|C(S-\widetilde S)\|_{Y\to Y}
\le M_a
\left(\sup_{\|g\|_H\le1}\|Sg-\widetilde Sg\|_G\right)
\left(\sup_{\|q\|_H\le1}\inf_{z_r\in W}\|z(q)-z_r\|_G\right).
\tag{RCP4}
$$

**证明。** 令 e=u−u_r，残差 r=JHg−Lu_r=Le。由 L*z=C*Hq，有 q*HCe=z*Le=z*r。Galerkin 正交性给出 z_r*r=0，因此可减去任意 z_r∈W。用 a 的有界性估计 |a(e,z−z_r)|，对 z_r 取下确界，再对单位 g、q 取上确界即得算子范数界。证毕。

若进一步满足 T1 的 Galerkin inf-sup 条件，则第一因子可由 (1+M_a/β_r) 乘原问题最佳逼近误差控制。该结论解释了同时改善原问题和对偶空间可能有助于边界算子，但并不保证每个维数上都优于原 POD。

## 5. 实验指标与适用边界

使用白化边界矩阵定义互易性缺陷

$$
e_{\rm rec}=\frac{\|T_w-T_w^T\|_F}{\|T_w\|_F}.
\tag{RCP5}
$$

对 G 正交基 P 定义共轭封闭缺陷

$$
e_{\rm conj}=\frac{\|R(\bar P-PP^*G\bar P)\|_F}{\sqrt r}.
\tag{RCP6}
$$

比较相同网格、原始源求解、训练和测试谱点、内部维数及边界维数下的复 POD 与实值原/对偶 POD。记录全部训练和 SVD 时间。理论只保证 RCP1 结构，在误差上是否受益由实际数据判断。
