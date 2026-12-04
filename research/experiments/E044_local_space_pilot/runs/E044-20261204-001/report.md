# E044：局部参考基与公共边界压缩潜力

本次遵循实验模板，在固定单位立方体、A=2I、N=16I、η=k²下，
先构造无神经网络的局部约束空间和边界模式，再求小型直接传输谱。
全部公式、U1-A/B与U0-A至D的假设/证明、数据生成、指标、
对照和失败规则在下列不可变附件中，构成本报告的一部分。
构基不使用精确传输场；精确场只做开发评分。

- [16_u1_local_space_pilot.md](theory_snapshot/16_u1_local_space_pilot.md)，SHA-256 4a6956e2783484d8bd002d5735c36ca752f06ee4aecc4273c858caa5dc7d6a86。
- [15_u0_structure_and_sensitivity.md](theory_snapshot/15_u0_structure_and_sensitivity.md)，SHA-256 89898ec8fecea2ade2c37f6fd42caeb6b28822105900f3d0c60ed241989ed447。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056。

## 冻结配置

~~~json
{
  "phase": "U1",
  "mesh_level": 2,
  "axis_spacing_h": 0.25,
  "coarse_size_H": 0.5,
  "overlap": 0.25,
  "source_etas": [
    [
      1.35,
      0.25
    ],
    [
      1.8,
      0.25
    ],
    [
      2.25,
      0.25
    ]
  ],
  "rectangle": [
    1.2,
    2.4,
    -0.6,
    0.6
  ],
  "capacity_pairs": [
    [
      2,
      2
    ],
    [
      4,
      4
    ],
    [
      8,
      8
    ],
    [
      12,
      12
    ],
    [
      16,
      16
    ],
    [
      24,
      24
    ],
    [
      32,
      32
    ]
  ],
  "full_trace_capacities": [
    8,
    16,
    24,
    32
  ],
  "maximum_cases": 20,
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz",
    "research/experiments/E043_root_sensitivity/runs/E043-20261204-001/metrics/summary.json",
    "research/results/u0_20261204/baseline_runs.json"
  ],
  "new_training": false,
  "deterministic": true,
  "dtype": "float64/complex128",
  "reference_cluster_relative_tolerance": 1e-08,
  "matching_cutoff": 0.1,
  "eta_target": 0.001,
  "field_subspace_target": 0.01,
  "structural_tolerance": 1e-09,
  "control_root_tolerance": 1e-09,
  "control_field_tolerance": 1e-06,
  "compression_reference_dimension": 866,
  "rank_relative_tolerance": 1e-10,
  "constraint_rank_tolerance": 1e-11,
  "speedup_claim": false,
  "scope": "fixed-mesh development pilot with full-boundary source teachers"
}
~~~


## 实际完成与范围

本次生成6个完整边界源响应，构造8个补丁的两场内部参考模式和8组公共边界模式，
完成20个预设案例，包括同维全局POD、完整边界及完整约束空间对照。
局部共同压缩达到冻结精度且维数低于866的案例：0。
全部逐案维数、根、双场、残差与耗时见metrics/cases.csv，
空间与根/场原件见artifacts。算法为非神经参考构造，
使用全局物理提升与秩揭示正交化，不能据小矩阵求谱时间声称整体加速。

当前结果只相对固定细网格参考；没有材料/几何留出测试、
连续谱认证或训练新模型。失败容量与额外根均完整保留。
