# E039 冻结优化重启模型的统一评价

按实验报告模板记录。以下不可变全文附件是本报告组成部分，包含全部方程、空间、材料、边界、损失、算法、假设、定理/引理陈述与完整证明：

- [13_optimizer_restart_experiment.md](theory_snapshot/13_optimizer_restart_experiment.md)，SHA-256 `56014d82407c2c4c618d2972c3e7d8ce6d0e52099a7b097aa7e4d92f665a33af`。
- [12_spectral_coverage_goal_experiment.md](theory_snapshot/12_spectral_coverage_goal_experiment.md)，SHA-256 `169c87bbc725450423511d899ca9d13c7b53ce37b6df79a525cef5795c0c173a`。
- [11_boundary_coverage_experiment.md](theory_snapshot/11_boundary_coverage_experiment.md)，SHA-256 `17eb56eae0774d6fe6059ffafc433091319d0a2f988aa62adee0b45665cdc369`。
- [09_physics_training_experiment.md](theory_snapshot/09_physics_training_experiment.md)，SHA-256 `178783a172c387ed1c8234809457e9942502ef4179bf674b08eb1fe04cb53f43`。
- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [06_reciprocity_and_dual_error.md](theory_snapshot/06_reciprocity_and_dual_error.md)，SHA-256 `b43238973f3acd20b2c6ac0145551bc02628de1200e1da42d349133987c1b98d`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。
- [02_theory_ledger.md](theory_snapshot/02_theory_ledger.md)，SHA-256 `71941b545be8363d8e9c0ddeef99873e8492d56834568f73a2aed7f22bb827bb`。

Ω=(0,1)³，A=2I、N=16I、η=k²取主值平方根。2curl curl u−16ηu=0、curl curl v−ηv=0，两场切向迹和2curl u/curl v切向迹匹配。独立阻抗源L₀=K−ηM−iB、L₁=2K−16ηM−iB，一般源不强加传输条件。固定604边元、G=K+M+B、H=JᵀBJ；保留288边界提升与128内部实基，总维数416。二次网络两个109宽隐藏层，66874参数，四点有向边积分及内部梯度投影，八点仅诊断；不使用FiLM或VSR。

源为P(PᵀLP)⁻¹PᵀJH。目标固定为三个上半平面训练谱点、两源、完整288维输入的白化物理残差，另加原六点Schur稳定罚项，见OR1–OR7；使用N4/N8精确Schur消元与保留余项的残差QR压缩。dtype为float64/complex128。N12给出AdamW完整状态与首步代数/裁剪反例，N13给出带明确Lipschitz假设的局部下降充分条件，完整证明见附件13；本轮不核验实际L，不宣称全局训练或连续谱定理。

本轮固定目标、谱点、架构、初始权重、步数、裁剪和衰减，仅比较reset/carry完整优化器状态及high/low学习率幅度。五个RH模型逐字节复用第五轮第500步，其历史训练成本保留；新增RL/CH/CL各五种子，全部500更新，仅最后步进入主评价，最优自身目标仅诊断。E038P的单步是实现诊断，不作为候选；E038V在训练完成后统一新验证并冻结，E039才评价新测试与已知五根持续基准。先取每模型最大误差再五种子统计，全部漏根、额外根、极点、残差和失败保留。

本次配置：

```json
{
  "selection_artifact": "research/results/stage6_selection.json",
  "selected_arm": "reset_low",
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
      "previous_id": "initial-101"
    },
    {
      "run_id": "initial-102",
      "arm": "initial",
      "seed": 102,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
      "sha256": "0c306017ac4f1b9f5d47eab9d48456c6287a7209db1e6e957a5d42bac39a893c",
      "previous_id": "initial-102"
    },
    {
      "run_id": "initial-103",
      "arm": "initial",
      "seed": 103,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
      "sha256": "322fcd6800f2deb1867a740a932af0ad61415b30f22f0a99ca6b9690c004b889",
      "previous_id": "initial-103"
    },
    {
      "run_id": "initial-104",
      "arm": "initial",
      "seed": 104,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
      "sha256": "0a4ecf8dba214cb9a651c4fb61ccfe3e8bedc2aac1a07ffb0991fbd1e0866fb4",
      "previous_id": "initial-104"
    },
    {
      "run_id": "initial-105",
      "arm": "initial",
      "seed": 105,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
      "sha256": "82576f1ecffaf9f29196802aed2d62d28fa4b77568b795aaa3b32f471509c1cb",
      "previous_id": "initial-105"
    }
  ],
  "test_etas": [
    [
      1.29,
      -0.23
    ],
    [
      1.88,
      -0.41
    ],
    [
      2.32,
      0.11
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
    "research/results/stage6_selection.json",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/full_reference.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/metrics/summary.json",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/metrics/root_matching.csv",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/metrics/root_residuals.csv",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-015/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-006/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-007/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-008/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-009/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-010/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-011/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-012/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-013/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-014/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-015/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/pod128_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/initial-101_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/initial-102_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/initial-103_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/initial-104_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/initial-105_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/E036-20261201-001_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/E036-20261201-002_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/E036-20261201-003_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/E036-20261201-004_spectrum.npz",
    "research/experiments/E037_goal_evaluation/runs/E037-20261201-001/artifacts/E036-20261201-005_spectrum.npz",
    "research/experiments/E038V_restart_validation/runs/E038V-20261201-001/metrics/summary.json",
    "research/experiments/E038V_restart_validation/runs/E038V-20261201-001/output_manifest.json"
  ]
}
```

26空间：20候选（5个历史RH、15个新增）、5初始和POD。15新空间分解，11不变谱逐字节复用E037。全部新源重算，额外根/漏根与误差一起保留。


## 实际结果与范围

全部26空间完成三个新源点评价；15个新增模型完成全矩阵谱/极点分解，11个不变空间逐字节复用E037。候选均为固定500步，未按测试改选状态。所有根、极点、场、原始源/边界误差、rho、残差界、匹配和额外/漏根及耗时保留。历史RH是已知对照，参考五根是已知持续基准，不是盲测。点态量和浮点无极点不等于全轮廓或连续谱认证。二因素配对统计由第六轮报告生成。
