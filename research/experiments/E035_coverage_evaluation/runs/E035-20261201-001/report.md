# E035 冻结覆盖模型的源与持续谱评价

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
  "selection_artifact": "research/results/stage4_selection.json",
  "selected_physics_arm": "full",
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
      "artifact": "research/experiments/E032_physics_training/runs/E032-20261201-011/artifacts/learned_basis.npz",
      "sha256": "5e3b2bf770f6baf21faa910652e7011ebc2f8bdddc3032d58e3eb151a6b189a4",
      "previous_id": "E032-20261201-011"
    },
    {
      "run_id": "initial-102",
      "arm": "initial",
      "seed": 102,
      "artifact": "research/experiments/E032_physics_training/runs/E032-20261201-012/artifacts/learned_basis.npz",
      "sha256": "a065e45f23be201cafb3b7d4d4cfa599b1eef0858806f9d22f60d2dad053b7a2",
      "previous_id": "E032-20261201-012"
    },
    {
      "run_id": "initial-103",
      "arm": "initial",
      "seed": 103,
      "artifact": "research/experiments/E032_physics_training/runs/E032-20261201-013/artifacts/learned_basis.npz",
      "sha256": "7d487332a992c4f16d06bd9311e641f3142c91ee65b48de6cb8635fe7aef698a",
      "previous_id": "E032-20261201-013"
    },
    {
      "run_id": "initial-104",
      "arm": "initial",
      "seed": 104,
      "artifact": "research/experiments/E032_physics_training/runs/E032-20261201-014/artifacts/learned_basis.npz",
      "sha256": "a7d80bbaa730cb5b2bf89e028bf9a1f7f41b00c2b710a08ed98892447b21f945",
      "previous_id": "E032-20261201-014"
    },
    {
      "run_id": "initial-105",
      "arm": "initial",
      "seed": 105,
      "artifact": "research/experiments/E032_physics_training/runs/E032-20261201-015/artifacts/learned_basis.npz",
      "sha256": "3a8d51298535e60a47a306d10e85cefc1a453e2155003ccd1106686c03c55960",
      "previous_id": "E032-20261201-015"
    }
  ],
  "test_etas": [
    [
      1.37,
      0.08
    ],
    [
      1.89,
      -0.14
    ],
    [
      2.31,
      0.26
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
    "research/results/stage4_selection.json",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/full_reference.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/metrics/summary.json",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/metrics/root_matching.csv",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/metrics/root_residuals.csv",
    "research/experiments/E034_coverage_training/runs/E034-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-015/artifacts/learned_basis.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-001/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-002/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-003/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-004/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-005/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-011/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-012/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-013/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-014/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-015/artifacts/model.pt",
    "research/experiments/E034_coverage_training/runs/E034-20261201-001/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-002/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-003/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-004/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-005/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-006/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-007/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-008/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-009/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-010/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-011/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-012/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-013/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-014/artifacts/best_directions.npz",
    "research/experiments/E034_coverage_training/runs/E034-20261201-015/artifacts/best_directions.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E032_physics_training/runs/E032-20261201-015/artifacts/learned_basis.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/pod128_spectrum.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/E032-20261201-011_spectrum.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/E032-20261201-012_spectrum.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/E032-20261201-013_spectrum.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/E032-20261201-014_spectrum.npz",
    "research/experiments/E033_physics_evaluation/runs/E033-20261201-001/artifacts/E032-20261201-015_spectrum.npz"
  ]
}
```

E035 对21个冻结空间进行完整边界新源评价；新15空间全矩阵谱诊断，5个第三轮初始空间及POD逐字节复用E033谱文件。三新测试点与全部指标见11和08固定附件。原始32方向的256维补空间对于full/adaptive不称未训练空间。全根、源极点、匹配与残差均保留。


## 实际结果和原始证据

全部21个冻结空间已在新源测试点评价；15个新模型完成全矩阵谱/极点诊断，6个未变基线复用第三轮原谱文件。指标为 metrics/models.csv、sources.csv、root_matching.csv、root_residuals.csv，全部广义根、源极点与归一化场在 artifacts/。

选择文件和权重/方向哈希在测试前冻结；不按测试换候选或检查点。第四轮报告由全部原始数据生成均值、样本标准差、最差值和配对差。32方向补空间对full/adaptive不称未训练空间；所有组都访问过全边界信息，不能据方向数宣称计算节约。完整残差只在训练点受控，有限点稳定性罚项不是区域或连续谱证书。
