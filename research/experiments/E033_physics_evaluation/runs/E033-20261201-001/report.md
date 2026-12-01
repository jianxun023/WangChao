# E033 第三轮冻结模型的完整源与谱评价

## 身份、模型、假设和完整证明

本报告按实验模板保存完整理论附件、算法、数据、指标及证据。下列固定快照含全部 Maxwell 方程、材料/区域/边界、空间与范数、实际神经公式、训练损失、N1–N6 的假设结论与完整证明；它们是本报告的不可变组成部分。

- [09_physics_training_experiment.md](theory_snapshot/09_physics_training_experiment.md)，SHA-256 `178783a172c387ed1c8234809457e9942502ef4179bf674b08eb1fe04cb53f43`。
- [10_probe_coverage_theory.md](theory_snapshot/10_probe_coverage_theory.md)，SHA-256 `ce9b4940819b555bbcb038f208ce4e0a88a98e9962de95cda5cb79aac2ff3dbc`。
- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。

Ω=(0,1)³，A=2I、N=16I、η=k²、主值平方根，604 个最低阶 Nédélec 边自由度，288 个边界自由度。最终方程为 2curl curl u−16ηu=0、curl curl v−ηv=0，传输条件为两场切向迹相同及 2curl u 与 curl v 的切向迹相同。源矩阵 L₀=K−ηM−iB、L₁=2K−16ηM−iB，完整载荷 JHg；G=K+M+B、H=JᵀBJ 定义 X 和边界范数，具体阻抗弱式与积分公式随附。

模型为二次神经元的实值兼容空间，保留全部边界提升，内部 128、总维数 416。fit/residual/stable 共 15 个模型和五个对应初始模型、同维 POD，共 21 个空间。训练和验证选择在测试前冻结，不重选种子或检查点。

## 新源测试、持续谱基准与复用

新源测试点为 1.28+0.07i、1.74−0.09i、2.34−0.27i，全部使用完整 288 维边界算子。三个点不用于训练、罚项或验证选择。第二轮同网格参考谱及矩形 (1.2,2.4)+i(−0.6,0.6) 已被查看，属于持续基准而非未知谱测试。

对新训练的 15 个模型，使用 08 的完整直接广义分解，逐个保存全部根、两个源谱及预测场。匹配相对 η 距离≤0.1，严格目标≤10⁻³，重复根按代数数目计数；保留漏根、额外根、全阶与降阶残差、两个迹诊断、源差/直接矩阵等价性。第一迹采用 H 范数，第二项仅是离散弱边界平衡，不冒充连续 L² 磁迹。个体重根特征场误差与几何重数未评估。

五个初始模型与 POD 的空间未变，因此其全部谱、源极点、根匹配与谱残差逐字节复用 E031 保存数据，并记录输入哈希及 reused 标记；它们在新源测试点的误差重新计算。全阶源极点和五个参考根同样复用固定矩阵的已有分解。复用成本不冒充重新计算，也不重新验证已经通过且未改变的代数系统。

## 指标、探测子空间与证明适用性

完整源指标 e_Q,j=∥(S_j−S̃_j)R_b⁻¹∥_{Q,2}/∥S_jR_b⁻¹∥_{Q,2}，Q∈{G,M,K,B}，∥Z∥_{Q,2}=sqrt(λ_max(Z*QZ))。保存绝对误差与分母，分母≤10⁻¹⁴时相对值为 null。边界扰动为 ρ_point=∥T_w⁻¹(T̃_w−T_w)∥₂，T_w=R_bJᵀ(S₁−S₀)R_b⁻¹。

额外区分 PH8 的固定探测空间与正交补。令 E_X=R(S−S̃)R_b⁻¹、S_X=RSR_b⁻¹，Π=ΩΩᵀ，则

$$e_{probe}=\|E_X\Omega\|_2/\|S_X\Omega\|_2,\qquad
e_{complement}=\|E_X(I-\Pi)\|_2/\|S_X(I-\Pi)\|_2.$$

两项在新 η 点求值，均不是训练损失；后者检验未训练的 256 维边界方向。分母处理同上。该诊断在查看新测试结果前设定，不改变原训练/选择规则。

保存全部 β_h/β_r、完整残差界、互易性、G Gram 条件数。N4/N5/N6 仅在相应可逆/正定假设成立的点适用；有限节点罚项不能排除整个矩形的极点。源矩形极点数量用完整浮点广义分解诊断，不能称区间认证。连续谱、全轮廓认证、材料/网格泛化均未执行。

## 冻结配置和归档

均值、样本标准差、最差值以及五种子配对差在阶段报告汇总。全部输入/输出、理论/源码 SHA-256、时间、日志、权重来源与选择规则保留。分项时间区分新源评价、新谱评价和缓存复用。

```json
{
  "selection_artifact": "research/results/stage3_selection.json",
  "selected_physics_arm": "stable",
  "baseline_models": [
    {
      "run_id": "pod128",
      "arm": "pod",
      "seed": null,
      "artifact": null,
      "previous_id": "pod128"
    },
    {
      "run_id": "initial-101",
      "arm": "initial",
      "seed": 101,
      "artifact": "research/experiments/E030_neural_basis/runs/E030-20261201-006/artifacts/learned_basis.npz",
      "sha256": "468dd9bf57b2265ae792e1b53ef0c0b8b1fae11a320722027e141ffd666dc7e4",
      "previous_id": "E030-20261201-006"
    },
    {
      "run_id": "initial-102",
      "arm": "initial",
      "seed": 102,
      "artifact": "research/experiments/E030_neural_basis/runs/E030-20261201-007/artifacts/learned_basis.npz",
      "sha256": "a287677a6e0698c9f4d34e13f2a734cd03ff89efc1fdd3a21c7e94ed512b8192",
      "previous_id": "E030-20261201-007"
    },
    {
      "run_id": "initial-103",
      "arm": "initial",
      "seed": 103,
      "artifact": "research/experiments/E030_neural_basis/runs/E030-20261201-008/artifacts/learned_basis.npz",
      "sha256": "e392287303c73a3b4ff426b4b64db5f7b5d0e7a8d7c0f3d34a8e49a543868301",
      "previous_id": "E030-20261201-008"
    },
    {
      "run_id": "initial-104",
      "arm": "initial",
      "seed": 104,
      "artifact": "research/experiments/E030_neural_basis/runs/E030-20261201-009/artifacts/learned_basis.npz",
      "sha256": "af94f606b4393f5059d339b01d3c38c18fd13b305a9c40635d7725fe62e42205",
      "previous_id": "E030-20261201-009"
    },
    {
      "run_id": "initial-105",
      "arm": "initial",
      "seed": 105,
      "artifact": "research/experiments/E030_neural_basis/runs/E030-20261201-010/artifacts/learned_basis.npz",
      "sha256": "95a50df53c72ecac8df7d2b2b050efc78e63591a1553b849bba08beff8f3f1f3",
      "previous_id": "E030-20261201-010"
    }
  ],
  "test_etas": [
    [
      1.28,
      0.07
    ],
    [
      1.74,
      -0.09
    ],
    [
      2.34,
      -0.27
    ]
  ],
  "rectangle": [
    1.2,
    2.4,
    -0.6,
    0.6
  ],
  "match_relative_eta_cutoff": 0.1,
  "strict_relative_eta_threshold": 0.001,
  "dtype": "float64/complex128",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/results/stage3_selection.json",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/full_reference.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/metrics/summary.json",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/metrics/root_matching.csv",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/metrics/root_residuals.csv",
    "research/experiments/E032_physics_training/runs/E032-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-015/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/pod128_spectrum.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/E030-20261201-006_spectrum.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/E030-20261201-007_spectrum.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/E030-20261201-008_spectrum.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/E030-20261201-009_spectrum.npz",
    "research/experiments/E031_neural_evaluation/runs/E031-20261201-001/artifacts/E030-20261201-010_spectrum.npz"
  ]
}
```


## 实际结果和原始证据

全部 21 个冻结空间已在新源测试点评价；15 个新模型完成新的全矩阵谱/极点诊断，6 个未变基线复用原谱文件。指标为 metrics/models.csv、sources.csv、root_matching.csv、root_residuals.csv；全部广义根、源极点与归一化预测场在 artifacts/。

选择文件在测试前冻结，后续没有更换胜者或检查点。完整五种子均值、样本标准差、最差值与配对差在第三轮总报告由原始数据生成。无论测试是否改善，均不将 PH9 的探测空间误差界扩展到未训练方向，也不将六个节点的罚项当作全域证书。所有额外根、漏根和剩余源极点均需保留。
