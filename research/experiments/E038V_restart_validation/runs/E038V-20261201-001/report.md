# E038V 四组候选统一新验证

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
  "models": [
    {
      "run_id": "E036-20261201-001",
      "arm": "reset_high",
      "seed": 101,
      "run_path": "research/experiments/E036_goal_training/runs/E036-20261201-001",
      "artifact": "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/model.pt",
      "historical_training": true,
      "primary_step": 500,
      "sha256": "cd6d95ad03a73d4fd6334adf05f63a9eac923c9a355eb7d6360b9ee931c582a1",
      "model_sha256": "ae7fe3263565c45bcd9f24020a925d3d148f457b48c3d7f78910c13ef37a100a",
      "previous_id": "E036-20261201-001"
    },
    {
      "run_id": "E036-20261201-002",
      "arm": "reset_high",
      "seed": 102,
      "run_path": "research/experiments/E036_goal_training/runs/E036-20261201-002",
      "artifact": "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/model.pt",
      "historical_training": true,
      "primary_step": 500,
      "sha256": "103ac7cbb30cf86f528eebc31ce70ba2e3a1877d6df616e2735aca427dd842df",
      "model_sha256": "02c4d184048b95c12d9a74bd8ec9de1c57c5ebcfa8431032a58cec1ffae2ee03",
      "previous_id": "E036-20261201-002"
    },
    {
      "run_id": "E036-20261201-003",
      "arm": "reset_high",
      "seed": 103,
      "run_path": "research/experiments/E036_goal_training/runs/E036-20261201-003",
      "artifact": "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/model.pt",
      "historical_training": true,
      "primary_step": 500,
      "sha256": "0597c1c58a0f42e7ff490d6517e0420c451b8917dbc4017833d2bdc6feb17395",
      "model_sha256": "f95a21a3bfd3d96b75c2458829b89b5f224dc6011442b6ec982db9658e3531e2",
      "previous_id": "E036-20261201-003"
    },
    {
      "run_id": "E036-20261201-004",
      "arm": "reset_high",
      "seed": 104,
      "run_path": "research/experiments/E036_goal_training/runs/E036-20261201-004",
      "artifact": "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/model.pt",
      "historical_training": true,
      "primary_step": 500,
      "sha256": "c4f501785bfe1c52e65c9d5fd6b3ac2f63fc00f5dc6c3b67b9079d8803ac2e1e",
      "model_sha256": "2a77be04425f565b25cd1799f30ea855f561df203b35e7ab781a2e6c086b90b9",
      "previous_id": "E036-20261201-004"
    },
    {
      "run_id": "E036-20261201-005",
      "arm": "reset_high",
      "seed": 105,
      "run_path": "research/experiments/E036_goal_training/runs/E036-20261201-005",
      "artifact": "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/model.pt",
      "historical_training": true,
      "primary_step": 500,
      "sha256": "7d4ee2cdba2d93cf8adfbe7b3a20536e115bce54b30d8ec5c7e700e6bd504dee",
      "model_sha256": "b9e946cfa1dfa7b22fa9ee6b40835a6ecf52bb49bd8926c31b57c6a7beaf7d7b",
      "previous_id": "E036-20261201-005"
    },
    {
      "run_id": "E038-20261201-001",
      "arm": "reset_low",
      "seed": 101,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-001",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "a9fbbdf3b3662a89a5819298dc10221f83f2e55bee86abbd9354c77db3d1cc26",
      "model_sha256": "8a524365195c803655a2a5aa46ce8dece05d0746c2b2b962c4f81284c47bbc5d"
    },
    {
      "run_id": "E038-20261201-002",
      "arm": "reset_low",
      "seed": 102,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-002",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "37c6e7a70c606d03799ae8e7a7c6aceb8aa401fefc2b0ebb24ebd5df06176a5d",
      "model_sha256": "c2bf605d1493e9f6e4017fa336c25b45b8a8bd8e65aadf68a5edbb009b227bef"
    },
    {
      "run_id": "E038-20261201-003",
      "arm": "reset_low",
      "seed": 103,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-003",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "af275c3c5d819868cc656c812b6c5614cf273f785782b99a95dcee0dbda10282",
      "model_sha256": "0cd14e69a47431f5ff48c4536c72afc04afe33b6a9163af3ca5ca87134454631"
    },
    {
      "run_id": "E038-20261201-004",
      "arm": "reset_low",
      "seed": 104,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-004",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "7fbc0e2e149aa5e32f64f31456be307f36247dd4dc67d79a9f4fc01609d20a8d",
      "model_sha256": "ea18e636ccd253d21ec8d07a92db0e7a426f06512181696cde15768a93467b2e"
    },
    {
      "run_id": "E038-20261201-005",
      "arm": "reset_low",
      "seed": 105,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-005",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "c9895819ac0d3e85a6f0f110abbc1391a94e896c3dabda8365f411dfb7e53e39",
      "model_sha256": "d4492208a1d4f56d1cf2992cc9a1ad0baf20928d84b6ac41e391a12f16fd4e83"
    },
    {
      "run_id": "E038-20261201-006",
      "arm": "carry_high",
      "seed": 101,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-006",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-006/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-006/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "3e4ad4a7d0b49026f3ae54f68a8213b8ab6b84e16eb8c49e138cd71067005dc2",
      "model_sha256": "e4d2e07a4604451ac7b5e8c01dd1e9c81b2bc432316ac46a6aa7497d690c1a71"
    },
    {
      "run_id": "E038-20261201-007",
      "arm": "carry_high",
      "seed": 102,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-007",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-007/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-007/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "34c424a550d77d9a4d41ca067fe6812c1fbfb9b98f0d5402d132d29552e1eaf2",
      "model_sha256": "d28b2f877ca7b1a9654c1c90604b4643e32bc1afeb73587a9509d77a0941af0e"
    },
    {
      "run_id": "E038-20261201-008",
      "arm": "carry_high",
      "seed": 103,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-008",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-008/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-008/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "89daf5f5e74c43a753d0048a22c2c893e089b52d83d324da3f4891f371122244",
      "model_sha256": "f52ba93ac078443452aed5f65fe827244c1560156a6b2309f93922d9023a7103"
    },
    {
      "run_id": "E038-20261201-009",
      "arm": "carry_high",
      "seed": 104,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-009",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-009/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-009/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "254549c81f0352ac4ec129b8e7228b34273458ddd397ed5fb9f574133d62e72b",
      "model_sha256": "ecb01a10f467d79e058d45aff8bd61d408d1f00be44e25af1de37a00b790fa59"
    },
    {
      "run_id": "E038-20261201-010",
      "arm": "carry_high",
      "seed": 105,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-010",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-010/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-010/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "71526a3527388db688981ace145cb452a444ba4312d1c570b6e4f06efbc0e16d",
      "model_sha256": "baa2ec89c71ab09e19696b511fcafa673a5e719852099a5b928b4c2614f052de"
    },
    {
      "run_id": "E038-20261201-011",
      "arm": "carry_low",
      "seed": 101,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-011",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-011/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-011/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "36c992fed0519b4b551aff377523b66c4c751152cac3ddcee2dc85dcb04b3a5d",
      "model_sha256": "7587db6f1f6c5612218e7ab3626f53ba92a4a7148956e61240c35d50eebdf1b3"
    },
    {
      "run_id": "E038-20261201-012",
      "arm": "carry_low",
      "seed": 102,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-012",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-012/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-012/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "5750ddbc6bbb4c50c10e408fee76bb1a91ec38cb328a01b95a78757aea31f143",
      "model_sha256": "365ae8bb841055005cfadd587554284b880aba92dd66e5313a0cc48f1878817d"
    },
    {
      "run_id": "E038-20261201-013",
      "arm": "carry_low",
      "seed": 103,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-013",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-013/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-013/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "44dfbf818483edabf516c2cc1a8e5dfa068bcea9f3811d8cf44e651ea74a0969",
      "model_sha256": "96e9013927709263d0f006d2f69c7ded569a009954846af346120e59339850ed"
    },
    {
      "run_id": "E038-20261201-014",
      "arm": "carry_low",
      "seed": 104,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-014",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-014/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-014/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "753b5568191d653d879521a99e4ab9529e260ac43e5d765a42fe2e30af063e00",
      "model_sha256": "163db40c3ba9dba91f2e6afee85e3466bd224d2be8ccb5b39bbbdd20ad84c794"
    },
    {
      "run_id": "E038-20261201-015",
      "arm": "carry_low",
      "seed": 105,
      "run_path": "research/experiments/E038_restart_training/runs/E038-20261201-015",
      "artifact": "research/experiments/E038_restart_training/runs/E038-20261201-015/artifacts/learned_basis.npz",
      "model_artifact": "research/experiments/E038_restart_training/runs/E038-20261201-015/artifacts/model.pt",
      "historical_training": false,
      "primary_step": 500,
      "sha256": "bbccafb2eecfe8190814d48b7c5d89029eee2e93c0310e770dfcb55b565c1c6e",
      "model_sha256": "01c39d6688c304c799115eb3387979f3d6dce331058b7d18488f9a49d495a370"
    }
  ],
  "validation_etas": [
    [
      1.39,
      -0.27
    ],
    [
      2.19,
      0.17
    ]
  ],
  "rule": "minimum five-seed mean maximum validation rho_point; ties alphabetical",
  "input_artifacts": [
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/metrics/summary.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-001/status.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/metrics/summary.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-002/status.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/metrics/summary.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-003/status.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/metrics/summary.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-004/status.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/artifacts/model.pt",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/metrics/summary.json",
    "research/experiments/E036_goal_training/runs/E036-20261201-005/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-001/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-002/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-003/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-004/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-005/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-006/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-006/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-006/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-006/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-007/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-007/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-007/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-007/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-008/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-008/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-008/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-008/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-009/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-009/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-009/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-009/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-010/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-010/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-010/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-010/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-011/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-011/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-011/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-011/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-012/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-012/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-012/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-012/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-013/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-013/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-013/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-013/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-014/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-014/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-014/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-014/status.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-015/artifacts/learned_basis.npz",
    "research/experiments/E038_restart_training/runs/E038-20261201-015/artifacts/model.pt",
    "research/experiments/E038_restart_training/runs/E038-20261201-015/metrics/summary.json",
    "research/experiments/E038_restart_training/runs/E038-20261201-015/status.json"
  ]
}
```


## 实际结果

20个最后500步候选完成全边界新验证，四组分数为{'reset_high': 1.0656751862096816, 'reset_low': 0.9822313821873427, 'carry_high': 1.0901204938626088, 'carry_low': 1.1316377180307182}，预设规则选择reset_low。源/边界误差、ρ与残差界原值保留。没有读取新测试或重新计算谱标签；运行完成后才生成引用本运行哈希的外部冻结文件。历史RH五个模型按相同新验证点重新评价。
