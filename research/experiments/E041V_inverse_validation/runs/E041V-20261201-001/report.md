# E041V 两组候选统一新验证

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
  "models": [
    {
      "run_id": "E041-20261201-001",
      "arm": "boundary",
      "seed": 101,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-001",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "777c0bd12059a610fd5b215c93df0aac866cc8193df6862558b2453c04893a6b",
      "model_sha256": "3096e94311dc52aa0f29e704aa20b01c3523deceffdb31dcd0d2b0b63a437736"
    },
    {
      "run_id": "E041-20261201-002",
      "arm": "boundary",
      "seed": 102,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-002",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "a30a5c265151763ec4dffcf3d8e210332993fe18cb803dca551594d32d50e341",
      "model_sha256": "50ccdee3fcecfb10d28a4fb3c7ec53a9a9deaffec742cd5d3ff6af84ee8786a1"
    },
    {
      "run_id": "E041-20261201-003",
      "arm": "boundary",
      "seed": 103,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-003",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "d7052ba2bddbf0555e4c0bae8a581e1a4fd06b79775b17cc7b6b4eb7292d14e7",
      "model_sha256": "2f95de9dfdec9dcbe24cebf7f6d6e4f27b82d7c6edf3fa00070c8704b34fcdb0"
    },
    {
      "run_id": "E041-20261201-004",
      "arm": "boundary",
      "seed": 104,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-004",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "3e8d2a00a2d09a79e90aa11b2dd41e1ea002ec30bd77a6343fe967ca28f327d1",
      "model_sha256": "2057283cabc2bbc54f9eaa138905da33e141c156c85cac6e6e3d40e4130fdb29"
    },
    {
      "run_id": "E041-20261201-005",
      "arm": "boundary",
      "seed": 105,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-005",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "cc1bdf365c835e788f4e586b0f4b9817b3799506a495fd7126767d0c5a360fb5",
      "model_sha256": "5d49c903e466e6acd741c8815b80436e8b9b34f8b13ae3074293a499535d7d8b"
    },
    {
      "run_id": "E041-20261201-006",
      "arm": "inverse",
      "seed": 101,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-006",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "f09f7dcfcf330e7d648e450648467d4c721af13a3e799da471433118ba18a406",
      "model_sha256": "0cea7f71cc735637b0f28a9dd317a2177c09da484b13ab896d9d9d1f51ac6b85"
    },
    {
      "run_id": "E041-20261201-007",
      "arm": "inverse",
      "seed": 102,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-007",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "d2990fe7acfe38e2c1824aeaf0ca5e8775f2eeea45ba993e477557a1aff812b4",
      "model_sha256": "4e42d1c5ee67af0bb57f6ecf52e842379802b294682ee84a86115c9afc591e77"
    },
    {
      "run_id": "E041-20261201-008",
      "arm": "inverse",
      "seed": 103,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-008",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "7370807f6cf44b7a3e261d53a2485880356a6ec908e105c843000a807f38e77f",
      "model_sha256": "8fb7bdc113851c036bf55f6d79bff83d6b150730245191793e0dec486de87660"
    },
    {
      "run_id": "E041-20261201-009",
      "arm": "inverse",
      "seed": 104,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-009",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "63b765b50318c7d09093819ffc86d3ecf5a60c0119dbaaa4de64ab7f986c0eb1",
      "model_sha256": "5f233130fa8c965cf3f52ef7cf0bd59ea4ee9bc5b9233132284a66f8ec0ec93b"
    },
    {
      "run_id": "E041-20261201-010",
      "arm": "inverse",
      "seed": 105,
      "run_path": "research/experiments/E041_inverse_training/runs/E041-20261201-010",
      "artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "a0c52cda387aca16767715afb65347b0b1c313622247e0d76942e34ef635bbed",
      "model_sha256": "8de8826907365e6421360e006d2a25a1187e1c754ef9f64a855aa170a86bd596"
    }
  ],
  "validation_etas": [
    [
      1.43,
      -0.24
    ],
    [
      2.16,
      0.13
    ]
  ],
  "rule": "minimum five-seed mean maximum validation rho_point; ties alphabetical",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-001/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-001/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-001/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-002/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-002/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-002/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-003/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-003/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-003/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-004/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-004/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-004/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-005/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-005/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-005/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-006/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-006/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-006/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-007/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-007/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-007/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-008/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-008/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-008/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-009/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-009/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-009/status.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E041_inverse_training/runs/E041-20261201-010/artifacts/model.pt",
    "research/experiments/E041_inverse_training/runs/E041-20261201-010/metrics/summary.json",
    "research/experiments/E041_inverse_training/runs/E041-20261201-010/status.json"
  ]
}
```


## 实际结果

10个最后500步候选完成全边界新验证，两组分数为{'boundary': 1.0051131912301066, 'inverse': 0.7827087764495934}，预设规则选择inverse。源/边界误差、ρ与残差界原值保留。没有读取新测试或重新计算谱标签；运行完成后才生成引用本运行哈希的外部冻结文件。两组都使用相同的完整训练教师。
