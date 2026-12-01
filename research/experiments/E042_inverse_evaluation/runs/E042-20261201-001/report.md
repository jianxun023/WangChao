# E042：检查新源、特征值和两个电场

按实验报告模板记录。本报告的完整数学附件如下：包括Maxwell方程、材料/边界、空间与范数、网络公式、损失、算法、N14/N15及所用历史定理引理的完整假设和证明。附件在本次启动时冻结。

- [14_inverse_weighted_goal_experiment.md](theory_snapshot/14_inverse_weighted_goal_experiment.md)，SHA-256 `00dbbf04e63981459469b255a6a05ad58c59d3f0355531b96665fe6224a7d1ed`。
- [13_optimizer_restart_experiment.md](theory_snapshot/13_optimizer_restart_experiment.md)，SHA-256 `56014d82407c2c4c618d2972c3e7d8ce6d0e52099a7b097aa7e4d92f665a33af`。
- [12_spectral_coverage_goal_experiment.md](theory_snapshot/12_spectral_coverage_goal_experiment.md)，SHA-256 `169c87bbc725450423511d899ca9d13c7b53ce37b6df79a525cef5795c0c173a`。
- [11_boundary_coverage_experiment.md](theory_snapshot/11_boundary_coverage_experiment.md)，SHA-256 `17eb56eae0774d6fe6059ffafc433091319d0a2f988aa62adee0b45665cdc369`。
- [09_physics_training_experiment.md](theory_snapshot/09_physics_training_experiment.md)，SHA-256 `178783a172c387ed1c8234809457e9942502ef4179bf674b08eb1fe04cb53f43`。
- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [06_reciprocity_and_dual_error.md](theory_snapshot/06_reciprocity_and_dual_error.md)，SHA-256 `b43238973f3acd20b2c6ac0145551bc02628de1200e1da42d349133987c1b98d`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。
- [02_theory_ledger.md](theory_snapshot/02_theory_ledger.md)，SHA-256 `24497d93f8c95273b16366e4e730fb19e219563adf9af8724ed708870d99a860`。

本轮要检查：固定低学习率以后，直接拟合边界响应和逆加权边界误差，哪一种更能改善特征值及两场子空间。Ω=(0,1)³，A=2I、N=16I，η=k²。两场满足2curl curl u−16ηu=0、curl curl v−ηv=0和传输边界；一般独立源只满足各自阻抗条件。全阶604边元、288完整边界、128内部神经方向，总空间416。实基、四点边积分、精确Galerkin/Schur层；三个上半平面训练点与六个稳定点固定。

五配对种子从第四轮相同起点开始，AdamW清零，学习率3×10⁻⁵到3×10⁻⁶，500更新；最后步为主模型。两个目标都使用同样的完整边界教师，不声称无教师。新验证冻结后才做新源测试与已知持续谱。新增两场比较按根簇子空间进行，不任意比较双重根的单个向量。有限点、浮点残差和无极点记录不是全轮廓或连续问题的证明。

本次完整配置：

```json
{
  "selection_artifact": "research/results/stage7_selection.json",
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
      "run_id": "E038-20261201-001",
      "arm": "residual",
      "seed": 101,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/learned_basis.npz",
      "sha256": "a9fbbdf3b3662a89a5819298dc10221f83f2e55bee86abbd9354c77db3d1cc26",
      "previous_id": "E038-20261201-001"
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
      "run_id": "E038-20261201-002",
      "arm": "residual",
      "seed": 102,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/learned_basis.npz",
      "sha256": "37c6e7a70c606d03799ae8e7a7c6aceb8aa401fefc2b0ebb24ebd5df06176a5d",
      "previous_id": "E038-20261201-002"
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
      "run_id": "E038-20261201-003",
      "arm": "residual",
      "seed": 103,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/learned_basis.npz",
      "sha256": "af275c3c5d819868cc656c812b6c5614cf273f785782b99a95dcee0dbda10282",
      "previous_id": "E038-20261201-003"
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
      "run_id": "E038-20261201-004",
      "arm": "residual",
      "seed": 104,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/learned_basis.npz",
      "sha256": "7fbc0e2e149aa5e32f64f31456be307f36247dd4dc67d79a9f4fc01609d20a8d",
      "previous_id": "E038-20261201-004"
    },
    {
      "run_id": "initial-105",
      "arm": "initial",
      "seed": 105,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
      "sha256": "82576f1ecffaf9f29196802aed2d62d28fa4b77568b795aaa3b32f471509c1cb",
      "previous_id": "initial-105"
    },
    {
      "run_id": "E038-20261201-005",
      "arm": "residual",
      "seed": 105,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/learned_basis.npz",
      "sha256": "c9895819ac0d3e85a6f0f110abbc1391a94e896c3dabda8365f411dfb7e53e39",
      "previous_id": "E038-20261201-005"
    }
  ],
  "test_etas": [
    [
      1.34,
      -0.21
    ],
    [
      1.93,
      -0.36
    ],
    [
      2.29,
      0.16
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
  "reference_cluster_relative_tolerance": 1e-08,
  "field_metrics": [
    "joint L2",
    "joint Hcurl"
  ],
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/results/stage7_selection.json",
    "research/experiments/E041V_inverse_validation/runs/E041V-20261201-001/output_manifest.json",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/full_reference.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/metrics/summary.json",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/metrics/root_matching.csv",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/metrics/root_residuals.csv",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/model.pt",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/pod128_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/initial-101_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/E038-20261201-001_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/initial-102_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/E038-20261201-002_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/initial-103_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/E038-20261201-003_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/initial-104_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/E038-20261201-004_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/initial-105_spectrum.npz",
    "research/experiments/E039_restart_evaluation/runs/E039-20261201-001/artifacts/E038-20261201-005_spectrum.npz"
  ]
}
```


## 实际结果与范围

本次比较10个新模型、5个历史低学习率残差模型、5个共同起点和1个POD。三个新源点全部重算；10套新谱完整求解，11套不变谱/场从第六轮逐字节复用。全阶参考场重新计算并核对参考根，所有模型按一个单根和两个双根簇比较联合L²、H(curl)场子空间。

全部原始根、源极点、场、残差、匹配与场距离保存在metrics和artifacts。场距离是同一网格上的子空间误差，不是连续精确场误差；源算子误差也不等于特征场误差。所有比较发生在验证选择冻结之后，没有据测试结果改选模型或检查点。数值证据的组间解释见第七轮汇总报告。
