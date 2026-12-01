# E036 谱覆盖与边界目标二因素训练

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
  "arm": "boundary_spread",
  "objective": "boundary",
  "domain": "spread",
  "seed": 101,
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
      -0.2
    ],
    [
      2.35,
      -0.45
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
      1.47,
      -0.31
    ],
    [
      2.11,
      0.14
    ]
  ],
  "checkpoint": "fixed final step 500; best own objective diagnostic only",
  "warm_start": "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/model.pt",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_0.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_1.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_2.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_3.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_4.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/model.pt"
  ]
}
```


## 实际结果与范围

boundary_spread、种子101完成500更新，主模型固定第500步，实际自身目标0.000984929428。最低自身目标0.000984929428在第500步，仅作诊断，不替换主模型。内部秩128、总维数416。

两个谱点集合的完整残差与边界目标的初始/最后值及11次交叉诊断保存在metrics/，稳定性罚项为0.000e+00、未达阈值节点0/6。交叉损失不用于梯度、早停或主检查点选择。

新验证最大源X相对误差0.282365289、最大ρ_point=1.06429233。尚未评价新测试或持续特征根。不能用该单次结果决定全区域或连续谱结论。

保存主/最后/自身最优权重与优化器、全部曲线、空间基、积分/秩/结构诊断、理论证明全文快照、代码及输入输出哈希。全部组访问全阶训练目标作交叉诊断，boundary组用其优化，residual组不以教师误差求梯度。缓存教师、POD和前四轮训练成本均不抹去。
