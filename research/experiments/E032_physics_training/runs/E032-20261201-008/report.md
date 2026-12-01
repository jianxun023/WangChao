# E032 配对神经物理训练与验证

## 身份、完整数学模型和证明

本次按实验报告模板归档。完整问题、空间/范数、假设、算法、指标及证明作为本报告不可变附件，版本和哈希如下：

- [09_physics_training_experiment.md](theory_snapshot/09_physics_training_experiment.md)，SHA-256 `178783a172c387ed1c8234809457e9942502ef4179bf674b08eb1fe04cb53f43`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。

Ω=(0,1)³，A=2I、N=16I，η=k²、主值平方根。最终模型为 2curl curl u−16ηu=0、curl curl v−ηv=0，(u−v)×n=0、(2curl u−curl v)×n=0。全部量无量纲化，复内积对第一变量线性。最低阶 Nédélec 空间 604 维，边界 288 维，内部神经基目标 128，总维数 416；有向边按顶点编号递增。

K/M/B 分别是旋度/体质量/切向边界质量，G=K+M+B=RᵀR、H=JᵀBJ=R_bᵀR_b。源方程 L₀=K−ηM−iB、L₁=2K−16ηM−iB，右端 JHg。其阻抗弱式见附件 PH2；一般源不强加传输特征条件。

本次仅使用二次网络 h'=tanh(Wh+U(h⊙h)+b)，两个 109 宽隐藏层、输入 2x−1、线性输出 3×128，共 66874 参数。四点 Gauss 边积分给 Fθ，Q=I−D₀(D₀ᵀMD₀)⁻¹D₀ᵀM，Yθ=QE_IFθ，P_b=QJ。Z 是内部约束空间的固定 G 正交基，W=qr(\mathcal C Fθ)，Uθ=ZW。实空间 span[P_b,Yθ] 与 span[P_b,Uθ] 相同。N1 的假设与完整证明随附，结构保持不保证统一稳定性。

N4 在边界块 C_b=P_bᵀLP_b 及 Schur 矩阵 Wᵀ(E−DᵀC_b⁻¹D)W 可逆时，证明固定边界消元与完整 Galerkin 解等价。N5 在 G/H 正定及源可逆假设下给出 ∥R(S−S̃)R_b⁻¹Ω∥_F≤β_h⁻¹∥R⁻ᵀ(JHR_b⁻¹Ω−LS̃R_b⁻¹Ω)∥_F，并证明求解层微分公式。N6 在正定 Gram 与正 Schur 最小奇异值假设下，给出 PH12 的完整降阶逐点稳定性下界。三条完整证明均在 09 的固定快照。

## 本次算法、目标及公平性

对应种子从第二轮相同二次权重出发，AdamW 重新初始化，500 次更新，学习率 3×10⁻⁴ 余弦降到 3×10⁻⁵，weight_decay=10⁻⁶，裁剪 5，float64/complex128，CPU 两个 Torch 线程。三个组的步骤预算相同而计算成本不同，不声称相同算力。

fit 组优化 L_fit=∥R(Yθ−Φ*)∥²_F/128；residual 组优化

$$\mathcal L_{res}=\frac16\sum_{\eta,j}
\frac{\|R^{-T}(JHR_b^{-1}\Omega-L_j\widetilde S_jR_b^{-1}\Omega)\|_F^2}
{\|R^{-T}JHR_b^{-1}\Omega\|_F^2};$$

stable 组优化 L_res+L_stab，L_stab=(1/6)Σ[max(0,1−σ_min(WᵀE_sW)/τ)]²，τ=0.8×同节点同维实 POD Schur 最小奇异值。没有搜索罚权或读取测试结果调参。Ω 为种子 20261203 的固定 288×32 实高斯薄 QR，训练只覆盖 32 个边界方向；完整有限元测试残差不等于完整边界输入覆盖。

训练三个 η 为 1.25+0.2i、1.8+0.2i、2.35+0.2i，两个源均训练；稳定惩罚只用材料源在 {1.35,1.8,2.25}+i{−0.2,−0.5} 六点。初始化和 POD 阈值含教师成本，不声称从零或无教师学习。

只按本组最低训练目标选择检查点，包括初始权重，保留最佳与最终模型/优化器。每 50 步保存 QR/SVD 数值秩诊断；异常、中断或秩不足保留记录。五个种子 101–105 完整报告，不挑最佳种子。

## 验证与指标

本次只评价新的验证点 1.52+0.12i、2.02−0.22i，完整 288 维边界输入；三个新测试点与传输谱由之后 E033 统一评价。验证选择 residual/stable 的五种子平均最大 ρ_point，先冻结再测试。

源误差 e_X,j=∥R(S_j−S̃_j)R_b⁻¹∥₂/∥RS_jR_b⁻¹∥₂；T=Jᵀ(S₁−S₀)、T_w=R_bTR_b⁻¹，ρ_point=∥T_w⁻¹(T̃_w−T_w)∥₂。记录完整源残差界、全阶/降阶 β、互易缺陷 ∥T̃_w−T̃_wᵀ∥_F/∥T̃_w∥_F、数值秩、G Gram、内部迹/散度及四点/八点积分差。额外边界输出范数及特征场/极点由 E033 检查。

材料正定解析成立，固定矩阵和实基给出条件式结构；可逆性只在所列点做浮点诊断。节点惩罚不证明节点间或全矩形无极点；未知连续误差、材料/几何泛化、FiLM、VSR 均不推断。本次未计算新测试值或最终特征值。

## 固定配置与归档

权重、优化器、逐步曲线、空间基、验证表、日志、理论/源码与输入输出 SHA-256 均保留。provenance.json 保存时间、依赖、硬件、完整命令及代码版本。配置为

```json
{
  "arm": "residual",
  "family": "quadratic",
  "width": 109,
  "p": 128,
  "seed": 103,
  "steps": 500,
  "optimizer": "AdamW",
  "lr_initial": 0.0003,
  "lr_final": 3e-05,
  "weight_decay": 1e-06,
  "gradient_clip": 5,
  "dtype": "float64/complex128",
  "torch_threads": 2,
  "probe_seed": 20261203,
  "probe_count": 32,
  "stability_weight": 0.0,
  "stability_pod_fraction": 0.8,
  "training_etas": [
    [
      1.25,
      0.2
    ],
    [
      1.8,
      0.2
    ],
    [
      2.35,
      0.2
    ]
  ],
  "stability_etas": [
    [
      1.35,
      -0.2
    ],
    [
      1.35,
      -0.5
    ],
    [
      1.8,
      -0.2
    ],
    [
      1.8,
      -0.5
    ],
    [
      2.25,
      -0.2
    ],
    [
      2.25,
      -0.5
    ]
  ],
  "validation_etas": [
    [
      1.52,
      0.12
    ],
    [
      2.02,
      -0.22
    ]
  ],
  "warm_start": "research/experiments/E030_neural_basis/runs/E030-20261201-008/artifacts/model.pt",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-008/artifacts/model.pt"
  ],
  "checkpoint": "minimum_own_training_objective"
}
```


## 实际结果与适用性

本次 residual，种子 103，完成 500 次更新。最低自身训练目标 0.00754409331，最佳步 500。模型内部秩 128，总维数 416。

共同诊断下，采样物理残差损失由 0.131887997 变为 0.00754409331，稳定性罚项由 0.196537654 变为 0.000103757308，最终违反 80% POD Schur 阈值的节点为 1/6。实际奇异值与阈值比见 metrics/final_objectives.json。

两个完整边界验证点的最大源 X 算子相对误差为 1.11733437，最大 ρ_point=3.01099779。逐点 β、互易性和完整残差界见 metrics/validation.csv；全部曲线、秩诊断、空间、检查点和优化器均已保存。

本次没有计算新测试谱点或最终传输特征值。需要等待全部五种子、三个组冻结后统一评价；单次源误差或罚项下降不能替代全区域极点排除、谱计数或连续误差结论。采样残差只训练 32 个边界方向，完整边界泛化仍是待检验项。前置教师与第二轮训练成本未消失。
