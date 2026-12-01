# E030 实值神经空间基训练与验证

## 身份、问题及条件式理论

本运行回答：在固定参数预算、种子和 1000 步优化预算下，指定聚合公式能否表示同一组 128 维 POD 内部空间，并保持物理源解精度？这是经验比较，不是神经元普遍优越性证明。

本次固定理论附件含全部符号、假设、公式、引理 N1/N2 的完整证明（v0.1）、Whitney 单元公式与 D1–D6、互易性 RCP1–RCP3、全残差界 T2。其版本与哈希如下：

- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。
- [06_reciprocity_and_dual_error.md](theory_snapshot/06_reciprocity_and_dual_error.md)，SHA-256 `b43238973f3acd20b2c6ac0145551bc02628de1200e1da42d349133987c1b98d`。
- [02_theory_ledger.md](theory_snapshot/02_theory_ledger.md)，SHA-256 `772438aadb7e8673d579c04132e1c1864b32ac675de4fdd2f566a3c3b9803812`。

Ω=(0,1)³，A=2I、N=16I、η=k²，主值平方根。模型为

$$2\operatorname{curl}\operatorname{curl}u-16\eta u=0,\quad
\operatorname{curl}\operatorname{curl}v-\eta v=0,\quad
(u-v)\times n=0,\quad(2\operatorname{curl}u-\operatorname{curl}v)\times n=0.$$

全部物理量无量纲化，复内积对第一变量线性。最低阶 Nédélec 空间有 604 个有向边系数（方向为顶点编号递增），边界维数 288。K、M、B 为旋度、体质量与切向边界质量矩阵。G=K+M+B=RᵀR 定义 X 范数，H=JᵀBJ=R_bᵀR_b 定义边界范数，C=Jᵀ 为迹。

辅助源问题及降阶解为

$$L_0=K-\eta M-iB,\quad L_1=2K-16\eta M-iB,\quad
S_j=L_j^{-1}JH,\quad
\widetilde S_j=P(P^TL_jP)^{-1}P^TJH,\quad T=C(S_1-S_0).$$

其弱式是 $(A_j\operatorname{curl}u_j,\operatorname{curl}z)-\eta(N_ju_j,z)-i\langle\gamma u_j,\gamma z\rangle=\langle g,\gamma z\rangle$。一般边界源不施加传输特征条件。两个源使用同一个实基 P。

网络输入 ξ=2x−1，两个隐藏层，线性输出 3×128。MLP 的隐藏层为 tanh(Wz+b)；quadratic 为 tanh(Wz+U(z⊙z)+b)；trigonometric 为 tanh(Wz+U sin(πz)+b)。W 为 Xavier uniform、隐藏偏置为零、U 初始零、输出权重正态标准差 0.02、输出偏置零。不使用 FiLM，不运行完整 VSR。

对内部边 e，$F_{ej}=\sum_{q=1}^4w_qd_e\cdot\phi_j(x_a+t_qd_e)$。令

$$Q=I-D_0(D_0^TMD_0)^{-1}D_0^TM,\quad P_b=QJ,\quad Y=QE_IF,\quad
W=\operatorname{span}[P_b,Y].$$

用 G 加权 SVD/QR 得到 P。内部奇异值阈值为相对 10⁻¹⁰，报告实际秩。N1 的完整假设为 M 正定、D₀ 满列秩、CD₀=CE_I=0、CJ=I、网络实值且所用源矩阵可逆；由 Q 恒等式得 CY=0、D₀ᵀMY=0、CP_b=I，内部秩 p 时 dim W=288+p，源输入复线性、谱变量局部全纯且边界互易性保持。该结论不保证稳定常数的统一下界。

教师 Φ* 来自 E020-20261201-002 的前 128 个实值原/对偶 POD 基，只使用三个训练谱点 1.25+0.2i、1.8+0.2i、2.35+0.2i 的完整边界源数据。损失

$$\mathcal L=\|R(Y-\Phi_*)\|_F^2/128$$

以 289 维等价坐标计算，等价性已由 E029 检查。N2 假设 Φ*ᵀGΦ*=I 且 ε=∥R(Y−Φ*)∥₂<1，则 σ_min(RY)≥1−ε、两方向空间距离分别≤ε 与 ε/(1−ε)；证明随附。pL<1 只是充分条件，本次直接报告 ε、该条件及实际秩。

## 算法、数据分离和失败规则

float64、CPU、Torch 两线程、固定随机种子，AdamW：weight_decay=10⁻⁶，学习率从 0.003 到 0.0003 余弦下降，梯度裁剪 10，1000 次更新。检查初始参数及每次更新后的训练损失，只据最低训练损失保存模型；保存最佳步优化器状态及最终步优化器状态。非有限损失/梯度使运行失败，保留原始记录，不自动换种子。秩不足是有记录的数值结果。

每种公式共用种子 101–105；MLP 宽度 128（66560 参数），两个候选宽度 109（66874 参数）。本次仅用验证点 1.55+0.17i、2.05−0.18i 评价，不读取测试点或参考谱。全部 15 次运行完成后，按五种子的平均最大验证 ρ_point 在两个任务公式中选择。E031 再统一评估冻结模型。

## 指标及适用性

$$e_{S,j}=\frac{\|R(S_j-\widetilde S_j)R_b^{-1}\|_2}{\|RS_jR_b^{-1}\|_2},\quad
\rho_{point}=\|(R_bTR_b^{-1})^{-1}R_b(\widetilde T-T)R_b^{-1}\|_2.$$

同时记录 β_h=σ_min(R⁻ᵀL_jR⁻¹)、β_r=σ_min(PᵀL_jP)、白化边界互易缺陷 ∥T_w−T_wᵀ∥_F/∥T_w∥_F，以及残差界 ∥R(S−S̃)R_b⁻¹∥₂≤∥R⁻ᵀ(JH−LS̃)R_b⁻¹∥₂/β_h。这是有限矩阵恒等式推得的界，数值求值并非可靠舍入认证。

检查内部迹、D₀ᵀMY、G Gram 缺陷、四点与八点积分差。这里四点积分定义离散网络，八点差仅为求积敏感性诊断。材料正定解析成立；源和降阶可逆性仅在验证点做浮点诊断。全轮廓极点排除、连续谱、个体特征场误差、VSR 和 FiLM 均未执行且不作相应推断。离散谱只在 E031 检查。

模型权重、优化器、逐步曲线、验证指标、全部空间基、理论与代码快照、输入输出哈希及环境保存在本目录。时间、依赖、硬件、代码基线及工作区差异见 provenance.json；逐步训练命令与本次控制配置见 config.json。

## 本次固定配置

```json
{
  "family": "trigonometric",
  "width": 109,
  "p": 128,
  "seed": 104,
  "steps": 1000,
  "dtype": "float64",
  "torch_threads": 2,
  "optimizer": "AdamW",
  "learning_rate_initial": 0.003,
  "learning_rate_final": 0.0003,
  "weight_decay": 1e-06,
  "gradient_clip": 10.0,
  "checkpoint": "minimum_training_loss",
  "quadrature_order": 4,
  "rank_relative_tolerance": 1e-10,
  "validation_etas": [
    [
      1.55,
      0.17
    ],
    [
      2.05,
      -0.18
    ]
  ],
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
  ]
}
```


## 实际结果及解释

本次 trigonometric，种子 104，参数 66874，完成 1000 次更新。最低训练损失 0.0337946036，位于第 1000 步。

内部数值秩 128，总维数 416。实际 ε=0.618475026，N2 的 ε<1 条件为 True，Frobenius 充分条件为 False。只有条件成立才能引用对应空间距离界；这些界仍不保证谱误差。

两个验证点的最大源算子相对 X 误差 1.77324638，最大 ρ_point=7.21644723。这两个数值只是预定点的诊断。全部指标见 metrics/summary.json 和 metrics/validation.csv；逐步损失和原始学习率见 metrics/training_curve.csv。

未使用测试谱点，未计算参考或预测特征值，未执行全轮廓认证。完整测试由冻结后的 E031 统一完成。该结果涉及 POD 教师监督表示，包含有限元教师数据成本，不是无数据学习或直接物理损失优化。最终比较须纳入全部五种子，不能只选本次结果。

模型和优化器已保存，最佳模型与最终参数分别为 artifacts/model.pt 和 artifacts/final_state.pt。原始积分、物理空间与奇异值为 artifacts/learned_basis.npz。图表在第二轮总报告从原始 CSV 统一生成。
