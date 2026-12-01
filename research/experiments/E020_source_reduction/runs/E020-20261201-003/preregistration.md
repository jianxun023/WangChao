# E020 保留边界的加权 POD 基线

## 完整数学问题

Ω=(0,1)³，A=2I，N=16I，η=k²。计算两套阻抗源问题

$$
(A_j\operatorname{curl}u,\operatorname{curl}z)-\eta(N_ju,z)
-i\langle\gamma u,\gamma z\rangle=\langle g,\gamma z\rangle,
\quad (A_1,N_1)=(2I,16I),\ (A_0,N_0)=(I,I).
$$

采用上游第 2 层网格，384 个四面体、604 条边，其中 288 条边界边。空间为最低阶 Nédélec 空间，G=K+M+B、H=JᵀBJ，复内积对第一变量线性。全部量无量纲化，k 使用主值平方根。本次是源算子和点态边界算子比较，不进行特征值求解。

## 算法、定理和证明附件

本次所有公式、边界提升、POD 最优性、完整残差界和空间对照的假设与证明见固定附件 [POD 理论全文](theory_snapshot/05_boundary_pod_theory.md)，原始边基及源矩阵见 [离散理论全文](theory_snapshot/04_discrete_reference_theory.md)，Galerkin 准最优性及谱结论的使用限制见 [理论台账](theory_snapshot/02_theory_ledger.md)。文件哈希保存在 snapshot_manifest.json。

$$
Q=I-D_0(D_0^*MD_0)^{-1}D_0^*M,\quad P_b=QJ,\quad
L_1=2K-16\eta M-iB,\quad L_0=K-\eta M-iB.
$$

以完整 H 正交边界输入训练，取训练源快照的内部剩余 (I−P_bC)S_jg。对 G 加权快照做 SVD，保留 p 个内部 POD 向量，再与全部 288 个边界提升向量一起 G 正交化。两套物理场共享同一个空间 P，该空间对 η 固定。

$$\widetilde S_j=P(P^*L_jP)^{-1}P^*JH,\quad
T=C(S_1-S_0),\quad\widetilde T=C(\widetilde S_1-\widetilde S_0).$$

引理 P1 保证内部剩余为零切向迹、散度兼容场。定理 P2 证明训练快照正交投影的尾部奇异值最优误差。T1 在 inf-sup 正下界下给出 Galerkin 准最优误差。POD8/T2 给出完整源残差界，L4 给出边界误差界。以上完整假设与逐步证明均随本次固定归档，未把训练最佳性当作测试最优性。

## 冻结实验设计

训练谱点为 1.25+0.2i、1.8+0.2i、2.35+0.2i，完整边界输入均参与训练。独立测试谱点为 1.4+0.13i、1.7+0.05i、2.15−0.12i。没有测试点参与 POD 选择。

内部维数 p∈{0,8,16,32,64,128,256}，仅使用不超过快照数值秩的 p。总维数必须报告为 288+p。另加入完整散度约束空间 ker(D₀*M) 作为实现对照，其维数预期为 577。SVD 数值秩阈值为 10⁻¹² 倍最大奇异值。全部计算使用 float64/complex128，确定性，无随机种子。

误差采用完整边界输入的算子 2 范数

$$e_j=\frac{\|R(S_j-\widetilde S_j)R_b^{-1}\|_2}{\|RS_jR_b^{-1}\|_2},
\quad G=R^*R,\quad H=R_b^*R_b.$$

记录 β_j、β_{j,p}、完整残差后验界、边界算子误差及 ρ_point。后验界须覆盖实际误差，允许相对 10⁻⁸ 和绝对 10⁻¹⁰ 的浮点裕量。满约束空间相对源误差目标≤10⁻⁸。低维 POD 误差过大属于有效负结果，不删除。

记录样本生成、SVD、各设置验证时间。当前小矩阵验证时间包含完整 SVD 和全阶对照，不能作为在线加速结果。三个点的 ρ_point<1 也不等于完整轮廓认证。神经网络、FiLM、VSR 尚不属于本次实验。


## 本次补充预注册，互易性对照

本次的 basis_mode 由 config.json 指定。complex 使用原始复快照做 SVD，real_primal_dual 使用 [Re Z, Im Z] 的实 SVD。两者使用相同的原始源解和验证点，后者等价于原/对偶共同快照目标，SVD 成本单独记录。

完整假设、互易性证明、共轭关系与对偶误差推导见本次固定附件 [互易性与对偶误差](theory_snapshot/06_reciprocity_and_dual_error.md)。

新增指标为 ||Tw−Twᵀ||F/||Tw||F 和 ||R(bar(P)−PP*Gbar(P))||F/√r。理论保证实值空间的互易性结构，误差改善属于待比较现象，不预设必须提高。
