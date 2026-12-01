# E041P：先核对公式和程序是否一致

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
  "seeds": [
    101,
    102,
    103,
    104,
    105
  ],
  "arms": [
    "boundary",
    "inverse"
  ],
  "gradient_steps": [
    1e-05,
    3e-06,
    1e-06
  ],
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_0.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_1.npz",
    "research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts/case_2.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/config.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/metrics/initial_objectives.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/config.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/metrics/initial_objectives.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/config.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/metrics/initial_objectives.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/config.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/metrics/initial_objectives.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/config.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/metrics/initial_objectives.json"
  ]
}
```


## 实际结果

三个训练教师的逆作用、五个起点的完整Galerkin对照、两种损失的方向导数、场子空间比较均通过预定检查。全部原始误差见metrics。本次没有训练候选、没有读取新验证或测试；检查通过只说明实现与所写公式一致，不代表新目标一定改善谱。
