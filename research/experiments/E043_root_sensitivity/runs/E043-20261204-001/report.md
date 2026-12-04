# E043：先核对结构，再分开空间和求解误差

本报告遵循研究归档模板。目的、完整方程、假设、公式、U0-A至D证明、
参数、指标、数值阈值和失败规则均在随运行冻结的理论附件中。
本轮不训练，不更换第七轮模型，不把已知根当成独立测试。
研究对象为单位立方体A=2I、N=16I的固定Nédélec离散，
η=k²，目标矩形(1.2,2.4)+i(-0.6,0.6)，k用主值平方根。
公共迹与两场内部独立计数；两场误差使用联合H(curl)子空间。

- [15_u0_structure_and_sensitivity.md](theory_snapshot/15_u0_structure_and_sensitivity.md)，SHA-256 89898ec8fecea2ade2c37f6fd42caeb6b28822105900f3d0c60ed241989ed447。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634。
- [14_inverse_weighted_goal_experiment.md](theory_snapshot/14_inverse_weighted_goal_experiment.md)，SHA-256 00dbbf04e63981459469b255a6a05ad58c59d3f0355531b96665fe6224a7d1ed。

## 运行前冻结的配置

~~~json
{
  "phase": "U0",
  "models": [
    {
      "run_id": "pod128",
      "arm": "pod",
      "seed": null,
      "artifact": null,
      "sha256": null
    },
    {
      "run_id": "initial-101",
      "arm": "initial",
      "seed": 101,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/learned_basis.npz",
      "sha256": "d5184adf2bcf3799ae9937272245a9aa2a6175f6a03cd318f203fc801796c08d"
    },
    {
      "run_id": "E038-20261201-001",
      "arm": "residual",
      "seed": 101,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/learned_basis.npz",
      "sha256": "a9fbbdf3b3662a89a5819298dc10221f83f2e55bee86abbd9354c77db3d1cc26"
    },
    {
      "run_id": "initial-102",
      "arm": "initial",
      "seed": 102,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
      "sha256": "0c306017ac4f1b9f5d47eab9d48456c6287a7209db1e6e957a5d42bac39a893c"
    },
    {
      "run_id": "E038-20261201-002",
      "arm": "residual",
      "seed": 102,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/learned_basis.npz",
      "sha256": "37c6e7a70c606d03799ae8e7a7c6aceb8aa401fefc2b0ebb24ebd5df06176a5d"
    },
    {
      "run_id": "initial-103",
      "arm": "initial",
      "seed": 103,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
      "sha256": "322fcd6800f2deb1867a740a932af0ad61415b30f22f0a99ca6b9690c004b889"
    },
    {
      "run_id": "E038-20261201-003",
      "arm": "residual",
      "seed": 103,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/learned_basis.npz",
      "sha256": "af275c3c5d819868cc656c812b6c5614cf273f785782b99a95dcee0dbda10282"
    },
    {
      "run_id": "initial-104",
      "arm": "initial",
      "seed": 104,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
      "sha256": "0a4ecf8dba214cb9a651c4fb61ccfe3e8bedc2aac1a07ffb0991fbd1e0866fb4"
    },
    {
      "run_id": "E038-20261201-004",
      "arm": "residual",
      "seed": 104,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/learned_basis.npz",
      "sha256": "7fbc0e2e149aa5e32f64f31456be307f36247dd4dc67d79a9f4fc01609d20a8d"
    },
    {
      "run_id": "initial-105",
      "arm": "initial",
      "seed": 105,
      "artifact": "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
      "sha256": "82576f1ecffaf9f29196802aed2d62d28fa4b77568b795aaa3b32f471509c1cb"
    },
    {
      "run_id": "E038-20261201-005",
      "arm": "residual",
      "seed": 105,
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/learned_basis.npz",
      "sha256": "c9895819ac0d3e85a6f0f110abbc1391a94e896c3dabda8365f411dfb7e53e39"
    },
    {
      "run_id": "E041-20261201-001",
      "arm": "boundary",
      "seed": 101,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/learned_basis.npz",
      "sha256": "777c0bd12059a610fd5b215c93df0aac866cc8193df6862558b2453c04893a6b"
    },
    {
      "run_id": "E041-20261201-002",
      "arm": "boundary",
      "seed": 102,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/learned_basis.npz",
      "sha256": "a30a5c265151763ec4dffcf3d8e210332993fe18cb803dca551594d32d50e341"
    },
    {
      "run_id": "E041-20261201-003",
      "arm": "boundary",
      "seed": 103,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/learned_basis.npz",
      "sha256": "d7052ba2bddbf0555e4c0bae8a581e1a4fd06b79775b17cc7b6b4eb7292d14e7"
    },
    {
      "run_id": "E041-20261201-004",
      "arm": "boundary",
      "seed": 104,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/learned_basis.npz",
      "sha256": "3e8d2a00a2d09a79e90aa11b2dd41e1ea002ec30bd77a6343fe967ca28f327d1"
    },
    {
      "run_id": "E041-20261201-005",
      "arm": "boundary",
      "seed": 105,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/learned_basis.npz",
      "sha256": "cc1bdf365c835e788f4e586b0f4b9817b3799506a495fd7126767d0c5a360fb5"
    },
    {
      "run_id": "E041-20261201-006",
      "arm": "inverse",
      "seed": 101,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/learned_basis.npz",
      "sha256": "f09f7dcfcf330e7d648e450648467d4c721af13a3e799da471433118ba18a406"
    },
    {
      "run_id": "E041-20261201-007",
      "arm": "inverse",
      "seed": 102,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/learned_basis.npz",
      "sha256": "d2990fe7acfe38e2c1824aeaf0ca5e8775f2eeea45ba993e477557a1aff812b4"
    },
    {
      "run_id": "E041-20261201-008",
      "arm": "inverse",
      "seed": 103,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/learned_basis.npz",
      "sha256": "7370807f6cf44b7a3e261d53a2485880356a6ec908e105c843000a807f38e77f"
    },
    {
      "run_id": "E041-20261201-009",
      "arm": "inverse",
      "seed": 104,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/learned_basis.npz",
      "sha256": "63b765b50318c7d09093819ffc86d3ecf5a60c0119dbaaa4de64ab7f986c0eb1"
    },
    {
      "run_id": "E041-20261201-010",
      "arm": "inverse",
      "seed": 105,
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/learned_basis.npz",
      "sha256": "a0c52cda387aca16767715afb65347b0b1c313622247e0d76942e34ef635bbed"
    }
  ],
  "mesh_levels": [
    0,
    1,
    2
  ],
  "rectangle": [
    1.2,
    2.4,
    -0.6,
    0.6
  ],
  "dtype": "float64/complex128",
  "new_training": false,
  "deterministic": true,
  "inherited_seeds": [
    101,
    102,
    103,
    104,
    105
  ],
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/config.json",
    "research/results/stage7_selection.json",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/metrics/summary.json",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/metrics/root_matching.csv",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/metrics/field_subspaces.csv",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz",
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
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/pod128_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/initial-101_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E038-20261201-001_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/initial-102_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E038-20261201-002_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/initial-103_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E038-20261201-003_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/initial-104_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E038-20261201-004_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/initial-105_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E038-20261201-005_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-001_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-002_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-003_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-004_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-005_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-006_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-007_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-008_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-009_spectrum.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/E041-20261201-010_spectrum.npz"
  ],
  "derivative_steps": [
    0.0001,
    1e-05,
    1e-06
  ],
  "homotopy_epsilons": [
    0.01,
    0.003,
    0.001
  ],
  "sparse_source_points": [
    [
      1.35,
      0.25
    ],
    [
      2.25,
      0.25
    ]
  ],
  "cluster_relative_tolerance": 1e-08,
  "structural_tolerance": 1e-11,
  "source_agreement_tolerance": 1e-10,
  "reference_root_absolute_tolerance": 1e-09,
  "null_relative_tolerance": 1e-10,
  "complement_relative_sigma_floor": 1e-08,
  "crossing_relative_sigma_floor": 1e-08,
  "source_relative_sigma_floor": 1e-12,
  "derivative_relative_tolerance": 1e-06,
  "projection_identity_tolerance": 1e-09,
  "old_field_gap_tolerance": 1e-07,
  "first_order_cancellation_tolerance": 1e-09,
  "representation_majority_fraction": 0.8,
  "homotopy_order_interpretation_floor_multiplier": 10.0,
  "maximum_relative_rank_threshold": 1e-10,
  "generalization_scope": "fixed historical mesh/material; development diagnostics"
}
~~~


## 本次实际完成

独立核对3层网格的直接耦合结构与稀疏源解；第2层重新计算完整离散谱。
对21个冻结空间、3个根簇共63组情况，记录左右核、解析导数、源稳定性、
一阶位移与小扰动残差，并把双场误差分成空间最佳表示与空间内偏差两部分。
所有结果逐项保存于metrics，参考核与修正向量保存于artifacts。

进入U1的实现及局部假设检查：True。独立根表最大偏差0.000000e+00。
本轮没有训练新模型或改善旧模型；它提供后续空间试验的依据。
完整数值解释另在本轮汇总中给出，不把ε=1预测失败当作局部渐近定理错误。
