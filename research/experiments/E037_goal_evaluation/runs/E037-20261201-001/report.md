# E037 冻结谱覆盖/边界目标模型的统一评价

按实验报告模板记录。完整方程、材料、边界、空间、范数、损失、算法及定理/引理的假设和证明以下列不可变全文附件为准，是本报告组成部分：

- [12_spectral_coverage_goal_experiment.md](theory_snapshot/12_spectral_coverage_goal_experiment.md)，SHA-256 `169c87bbc725450423511d899ca9d13c7b53ce37b6df79a525cef5795c0c173a`。
- [11_boundary_coverage_experiment.md](theory_snapshot/11_boundary_coverage_experiment.md)，SHA-256 `17eb56eae0774d6fe6059ffafc433091319d0a2f988aa62adee0b45665cdc369`。
- [09_physics_training_experiment.md](theory_snapshot/09_physics_training_experiment.md)，SHA-256 `178783a172c387ed1c8234809457e9942502ef4179bf674b08eb1fe04cb53f43`。
- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [06_reciprocity_and_dual_error.md](theory_snapshot/06_reciprocity_and_dual_error.md)，SHA-256 `b43238973f3acd20b2c6ac0145551bc02628de1200e1da42d349133987c1b98d`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。
- [02_theory_ledger.md](theory_snapshot/02_theory_ledger.md)，SHA-256 `601ed1f59ac19c71c40e50dfe58c19763cec4972a5ad6bc1a2535c60a9dab90e`。

Ω=(0,1)³，A=2I、N=16I、η=k²（主值平方根）。最终为2curl curl u−16ηu=0、curl curl v−ηv=0，两场切向迹及2curl u/curl v的切向迹分别匹配。独立源L₀=K−ηM−iB、L₁=2K−16ηM−iB满足SG2阻抗弱式，一般源不强加传输条件。G=K+M+B、H=JᵀBJ为场/边界Gram矩阵。

固定604维边元参考、288个边界提升、128个实值神经内部基，总维数416。二次聚合网络两个109宽隐藏层、66874参数，四点有向边积分与加权梯度投影，八点仅诊断。全部使用float64/complex128；源S̃=P(PᵀLP)⁻¹PᵀJH。完整可逆/正定/实基假设及检查范围在附件中逐项给出。

SG1–SG14定义本轮二因素设计：旧三个上半平面谱点或等数量的分散谱点，完整物理残差或全阶教师辅助的边界源差目标。全边界288输入不变。四组从同一逐种子第四轮full权重出发，500更新，统一取第500步主模型。最小自身损失状态仅诊断，不参与主评价。六节点稳定罚项不变。全阶训练教师成本单列，不能把boundary目标称为无教师物理训练。

N10给出全对偶残差恒等式与同空间对偶残差为零的退化；N11给出目标误差到点态ρ及条件式逆扰动界。SG8是完整边界目标的精确Schur表达。证明在12中完整给出，N8残差压缩证明在11中完整给出，均为有限矩阵的条件式推导，不宣称原创、连续谱或全轮廓认证。

E036P不优化、不读取新验证/测试；等价阈值10⁻⁹、中心差分最低相对误差10⁻⁴，实际目标非零和同空间退化均保留。E036固定500更新，E037在全部模型和验证选择冻结后评价26空间；完整源/边界误差、参考五根匹配、漏根/额外根、极点、残差、时间与失败均保留。持续参考谱不是未知谱测试。

本次配置：

```json
{
  "selection_artifact": "research/results/stage5_selection.json",
  "selected_physics_arm": "residual_spread",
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
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/learned_basis.npz",
      "sha256": "d5184adf2bcf3799ae9937272245a9aa2a6175f6a03cd318f203fc801796c08d",
      "previous_id": "E034-20261201-006"
    },
    {
      "run_id": "initial-102",
      "arm": "initial",
      "seed": 102,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
      "sha256": "0c306017ac4f1b9f5d47eab9d48456c6287a7209db1e6e957a5d42bac39a893c",
      "previous_id": "E034-20261201-007"
    },
    {
      "run_id": "initial-103",
      "arm": "initial",
      "seed": 103,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
      "sha256": "322fcd6800f2deb1867a740a932af0ad61415b30f22f0a99ca6b9690c004b889",
      "previous_id": "E034-20261201-008"
    },
    {
      "run_id": "initial-104",
      "arm": "initial",
      "seed": 104,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
      "sha256": "0a4ecf8dba214cb9a651c4fb61ccfe3e8bedc2aac1a07ffb0991fbd1e0866fb4",
      "previous_id": "E034-20261201-009"
    },
    {
      "run_id": "initial-105",
      "arm": "initial",
      "seed": 105,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
      "sha256": "82576f1ecffaf9f29196802aed2d62d28fa4b77568b795aaa3b32f471509c1cb",
      "previous_id": "E034-20261201-010"
    }
  ],
  "test_etas": [
    [
      1.31,
      -0.18
    ],
    [
      1.97,
      -0.38
    ],
    [
      2.27,
      0.09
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
    "research/results/stage5_selection.json",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/full_reference.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/metrics/summary.json",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/metrics/root_matching.csv",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/metrics/root_residuals.csv",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-015/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-016/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-017/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-018/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-019/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-020/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-006/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-007/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-008/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-009/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-010/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-011/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-012/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-013/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-014/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-015/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-016/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-017/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-018/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-019/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-020/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/pod128_spectrum.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/E034-20261201-006_spectrum.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/E034-20261201-007_spectrum.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/E034-20261201-008_spectrum.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/E034-20261201-009_spectrum.npz",
    "research/experiments/E035_coverage_evaluation/runs/E035-20261201-001/artifacts/E034-20261201-010_spectrum.npz"
  ]
}
```

本次26空间：20个第500步新模型、5个第四轮初始模型和POD。新源点评价完整288维输入；六个未变空间的谱文件精确复用E035，其余新分解。边界目标额外报告相对二范数；其训练Frobenius目标与点态逆放大rho分别解释。全部根、极点、场、匹配和残差保留。


## 实际结果与范围

全部26个冻结空间完成新源评价，20个新模型完成全矩阵谱/极点诊断，六个不变空间精确复用第四轮谱文件。所有神经主模型均为第500步；没有按测试改选检查点或候选。

原始完整源/边界误差、rho、稳定常数、残差界、互易性、根匹配、额外/漏根、两源极点、完整/降阶谱残差和场均保存。二因素配对差及交互由第五轮报告统一汇总。持续五根是已知基准；点态逆扰动、浮点无极点均不等于连续谱或全轮廓认证。边界教师、缓存及不同计算成本明确保留。
