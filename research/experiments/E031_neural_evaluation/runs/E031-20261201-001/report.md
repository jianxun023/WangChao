# E031 冻结模型的统一源问题与离散谱测试

## 实验身份与研究问题

本次按照第二轮已冻结方案，对 15 个神经模型和同维数实值 POD 统一评价。验证选择先冻结，之后不训练、不选择种子、不改变测试谱点。状态、时刻、代码版本、硬件依赖与完整命令见 provenance.json/config.json。

## 完整数学模型、定理与假设

下列不可变附件是本报告组成部分，含完整 Maxwell 方程、区域、全部材料元素、边界与阻抗条件、复内积与平方根、有限元空间、三类神经元及损失、N1/N2/N3 的假设结论和完整证明、全部源/谱指标、残差界证明、匹配规则及未核验项。此报告以这些固定版本及 SHA-256 为依据：

- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。
- [02_theory_ledger.md](theory_snapshot/02_theory_ledger.md)，SHA-256 `772438aadb7e8673d579c04132e1c1864b32ac675de4fdd2f566a3c3b9803812`。

核心条件：Ω=(0,1)³、A=2I、N=16I、η=k²；K、M、B 为最低阶 Nédélec 矩阵，604 个边自由度，288 个边界自由度。G=K+M+B，实空间 P 保留全部边界提升。内部目标维数 128，总维数 416。源矩阵 L₀=K−ηM−iB、L₁=2K−16ηM−iB；全部源问题可逆性用浮点广义谱和点态最小奇异值诊断。N1/N3 为固定离散矩阵的条件式结论，不保证谱精度。未给出全轮廓或连续谱证书。

## 算法和冻结规则

测试点为 1.33+0.11i、1.95+0.09i、2.28−0.16i，完整边界输入算子。直接广义矩阵分解在 η∈(1.2,2.4)+i(−0.6,0.6) 提取根，和 E000 同网格 5 个参考根按相对 η 距离≤0.1 做匹配，另报告≤10⁻³ 达标数、漏根和额外根。重复根按代数重复数匹配，个体特征场误差不评价。每个模型的全阶/降阶残差、两个迹诊断、源极点及全部原始根保存。矩形根数来自全矩阵浮点分解，不采用轮廓采样计数。

记录 X/L²/curl/trace 的完整源算子误差、β_h/β_r、互易性、点态 ρ、残差界、基 Gram 条件数与分项时间。单个种子的失败必须保留，不能按测试结果改模型。文件布局遵循实验报告模板：附录承担模型及证明全文，metrics 保存逐项证据，artifacts 保存原始根/场/极点，日志、代码、输入输出与理论 SHA-256 完整归档。

## 本次配置及预定未执行项

不执行 FiLM、VSR、跨网格学习、连续误差估计、全轮廓区间认证或端到端物理损失训练。配置如下。

```json
{
  "selection_artifact": "research/results/stage2_selection.json",
  "selected_task_formula": "quadratic",
  "test_etas": [
    [
      1.33,
      0.11
    ],
    [
      1.95,
      0.09
    ],
    [
      2.28,
      -0.16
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
  "dtype": "complex128/float64",
  "input_artifacts": [
    "research/results/stage2_selection.json",
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E000_reference_audit/runs/E000-20261201-001/artifacts/mesh_level_2.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E030_neural_basis/runs/E030-20261201-015/artifacts/learned_basis.npz"
  ]
}
```


## 实际结果、证据与限制

全部冻结模型已按预设规则评价。逐模型主要结果见 metrics/models.csv，三个谱点的完整源误差见 metrics/sources.csv；根匹配、未匹配计数与全阶/降阶残差分别见 metrics/root_matching.csv、models.csv、root_residuals.csv。所有广义根、两个源谱及归一化场保存在 artifacts/*_spectrum.npz；完整参照与全阶极点见 full_reference.npz。

选择结果已经在输入的 stage2_selection.json 中冻结；本次不因测试结果更换胜者。五种子汇总在第二轮总报告完成，任何大源误差、漏根、额外根和未达标均须保留。具体数值不支持跨材料、跨网格、连续谱或全轮廓认证推断。N1 的结构保持与 N3 的有限矩阵等价性不等于足够逼近能力。
