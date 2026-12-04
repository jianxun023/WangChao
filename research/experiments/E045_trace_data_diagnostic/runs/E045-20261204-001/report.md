# E045：边界模式的数据来源诊断

单位立方体，A=2I、N=16I、η=k²，共享迹的三维Maxwell传输特征值问题。
本轮依照实验模板，完整公式、U1-C/D及此前所用证明在以下固定附件。
在E044之后冻结13个对照；oracle明确使用精确目标场，只作上限诊断。
没有训练、独立泛化测试或加速声明。

- [17_u1_trace_data_diagnostic.md](theory_snapshot/17_u1_trace_data_diagnostic.md)，SHA-256 5a21c079d39c833fa6c33634e64d7c8db6613b3fddf75dff311f27968e34d77b。
- [16_u1_local_space_pilot.md](theory_snapshot/16_u1_local_space_pilot.md)，SHA-256 4a6956e2783484d8bd002d5735c36ca752f06ee4aecc4273c858caa5dc7d6a86。
- [15_u0_structure_and_sensitivity.md](theory_snapshot/15_u0_structure_and_sensitivity.md)，SHA-256 89898ec8fecea2ade2c37f6fd42caeb6b28822105900f3d0c60ed241989ed447。

~~~json
{
  "phase": "U1_trace_diagnostic",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/metrics/summary.json",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/dictionary.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/local_p16_full_trace.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/local_p24_full_trace.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/local_p32_full_trace.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/control_global.npz"
  ],
  "probe_seed": 8045,
  "probe_count": 32,
  "source_etas": [
    [
      1.25,
      0.08
    ],
    [
      1.55,
      0.08
    ],
    [
      1.85,
      0.08
    ],
    [
      2.15,
      0.08
    ],
    [
      2.35,
      0.08
    ]
  ],
  "trace_capacities": [
    8,
    16,
    32,
    64
  ],
  "oracle_internal_dimensions": [
    128,
    192,
    256,
    289
  ],
  "rectangle": [
    1.2,
    2.4,
    -0.6,
    0.6
  ],
  "eta_target": 0.001,
  "field_subspace_target": 0.01,
  "structural_tolerance": 1e-09,
  "compression_reference_dimension": 866,
  "maximum_cases": 13,
  "source_relative_sigma_floor": 1e-12,
  "source_residual_tolerance": 1e-09,
  "new_training": false,
  "dtype": "float64/complex128",
  "oracle_is_deployable": false,
  "scope": "fixed development instance; global trace candidates and local interior spaces"
}
~~~


## 实际完成

完成13个冻结案例。由耦合源数据构成的边界方案达标0个；
使用精确目标场的oracle达标2个，二者分开统计。
全部谱、场、源响应、候选基和费用记录已保存。
本次只检验当前离散开发问题的边界数据来源，没有训练或泛化结论。
