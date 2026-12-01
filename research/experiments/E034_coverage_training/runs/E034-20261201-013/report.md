# E034 边界覆盖配对训练

按实验报告模板归档。下面是本次不可变的完整理论附件，包含区域 Ω=(0,1)³、A=2I、N=16I、η=k² 的 Maxwell 传输方程、阻抗弱式、边界条件、空间/范数、全部算法和指标定义，以及 N1–N9 的完整假设、结论与证明：

- [11_boundary_coverage_experiment.md](theory_snapshot/11_boundary_coverage_experiment.md)，SHA-256 `17eb56eae0774d6fe6059ffafc433091319d0a2f988aa62adee0b45665cdc369`。
- [10_probe_coverage_theory.md](theory_snapshot/10_probe_coverage_theory.md)，SHA-256 `ce9b4940819b555bbcb038f208ce4e0a88a98e9962de95cda5cb79aac2ff3dbc`。
- [09_physics_training_experiment.md](theory_snapshot/09_physics_training_experiment.md)，SHA-256 `178783a172c387ed1c8234809457e9942502ef4179bf674b08eb1fe04cb53f43`。
- [08_neural_spectral_evaluation.md](theory_snapshot/08_neural_spectral_evaluation.md)，SHA-256 `e7a760efb62af4ec288f100a92d834a0c4c28ec905d475216993ffaed83233c6`。
- [07_neural_basis_experiment.md](theory_snapshot/07_neural_basis_experiment.md)，SHA-256 `61be4693346b490c7d87a8e72ddd3609d15fb707c2ba471870e8b87a0d3d7634`。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 `221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056`。

本次 604 维边元参考空间、288 个边界提升、128 个二次网络内部基（66874 实参数），保持实值、散度兼容与互易结构。L₀=K−ηM−iB，L₁=2K−16ηM−iB，S̃=P(PᵀLP)⁻¹PᵀJH；G=K+M+B、H=JᵀBJ，G/H 白化确定所有误差范数。最终传输条件为 (u−v)×n=0、(2curl u−curl v)×n=0。

11 的 BC1–BC11、N8/N9 和三组公共检查点规则是本轮的预注册设计；09 的 N4–N6 定义 Schur 消元、求解微分与逐点稳定性。N8 精确保留正交剩余 Gram 项；N9 只保证固定权重下新增子空间捕获能量最优，不保证训练收敛。全边界信息用于所有组的公共检查点及 adaptive 方向选择，不能宣称仅使用 32/96 方向数据。点态罚项不是全域证书，持续参考谱不是未知测试；全部结论限于当前有限矩阵。

E034P 不更新模型、不计算新验证/测试或特征根。按预注册阈值检查未压缩与压缩全残差、原32方向等价、全边界/冻结复方向中心差分，以及新增方向的正交/嵌套/能量增益。E034 执行固定500更新并保存所有11次公共评分，E035 在冻结后统一评价。

配置、模型/数据哈希、源码/理论快照、日志、原始结果和失败记录均保留。本次配置：

```json
{
  "arm": "adaptive",
  "seed": 103,
  "family": "quadratic",
  "width": 109,
  "p": 128,
  "steps": 500,
  "optimizer": "AdamW",
  "lr_initial": 0.0003,
  "lr_final": 3e-05,
  "weight_decay": 1e-06,
  "gradient_clip": 5,
  "dtype": "float64/complex128",
  "torch_threads": 2,
  "stability_weight": 1.0,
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
      1.61,
      0.15
    ],
    [
      2.18,
      -0.24
    ]
  ],
  "adaptive_update_steps": [
    50,
    100,
    150,
    200,
    250,
    300,
    350,
    400
  ],
  "adaptive_add_count": 8,
  "checkpoint": "minimum full residual plus stability among steps 0,50,...,500",
  "warm_start": "research/experiments/E032_physics_training/runs/E032-20261201-013/artifacts/model.pt",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/experiments/E034P_coverage_preflight/runs/E034P-20261201-001/artifacts/coverage_cache.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-013/artifacts/model.pt"
  ]
}
```


## 实际结果与适用性

adaptive，种子 103：完成500更新，11个公共检查点中最低完整指标 J=0.0456694984，最佳步 500，保存活动方向 96，最后方向 96。内部秩 128，总维数 416。

保存模型的完整训练残差由 0.0877327281 降/变为 0.0456694984；稳定性罚项 0.000e+00，阈值未达节点 0/6。原始值与全部公共评分、方向增益和曲线均随附。最优检查点不等同于最后步。

两个完整边界验证点最大源 X 相对误差 1.08672078，最大 ρ_point=1.21963771。本次尚未评价新测试或持续谱，结果不外推至复区域/连续谱。源覆盖与最终谱精度须分别检验。

所有组公共评分、adaptive方向搜索访问完整训练边界信息；时间分项见 summary.json。共享POD教师与前三轮训练成本仍存在。完整模型、优化器、当前/最佳探测、理论与源码/输入/输出哈希均归档。
