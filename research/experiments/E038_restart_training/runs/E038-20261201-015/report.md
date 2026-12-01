# E038 固定物理目标的优化器状态/学习率二因素训练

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
  "arm": "carry_low",
  "seed": 105,
  "family": "quadratic",
  "width": 109,
  "p": 128,
  "steps": 500,
  "objective": "residual_upper+stability",
  "optimizer": "AdamW",
  "optimizer_state": "carry complete m/v/step500",
  "lr_initial": 2.9999999999999997e-05,
  "lr_final": 3e-06,
  "betas": [
    0.9,
    0.999
  ],
  "eps": 1e-08,
  "weight_decay": 1e-06,
  "gradient_clip": 5.0,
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
  "dtype": "float64/complex128",
  "torch_threads": 2,
  "warm_start": "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/model.pt",
  "checkpoint": "fixed final step 500; own-best diagnostic only; no validation read",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_0.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_1.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_2.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/model.pt"
  ]
}
```


## 实际结果

carry_low种子105完成500更新，主模型固定最后步。J从0.0147936043到0.0137464545，诊断最优0.0137464545在第500步。内部秩128、最终优化器计数[1000]；稳定罚项0.000e+00，0/6节点未达阈值。

保存501点曲线、11次秩/稳定性检查、每步梯度/参数更新/方向内积、初始优化器、主/最后/诊断最优状态、空间基与4/8点积分诊断、完整理论证明及输入输出/代码哈希。没有读取新验证、测试或特征值标签。时间分项见metrics/summary.json。是否改善源/谱须等待统一冻结评价；N13条件未认证。
