# E052：自身预测场残差驱动的一次约束修正

本报告按research/templates/experiment_report.md的0—10节结构建立。

## 0. 身份与版本

状态：运行前planned。run_id、开始/结束时间、代码基线、源代码逐字快照、
输入/网格SHA-256、Python依赖、硬件和线程见本目录config.json、provenance.json、
snapshot_manifest.json、status.json。当前设计为float64/complex128、单线程，未训练。
所有候选/节点/随机种子在配置中冻结，不修改历史档案。

## 1. 问题、主张与反驳条件

自身预测场残差驱动的一次约束修正。本轮仅在固定开发实例上诊断，完整控制变量、案例矩阵和失败规则
在下列不可变附件和配置中。不能把小空间表示良好当作谱完整性保证。

## 2. 完整数学模型

Ω=(0,1)³，A=2I、N=16I，η=k²、主值平方根，无量纲。

$$2\operatorname{curl}\operatorname{curl}u-16\eta u=0,\quad
\operatorname{curl}\operatorname{curl}v-\eta v=0,$$
$$ (u-v)\times n=0,\quad
(2\operatorname{curl}u-\operatorname{curl}v)\times n=0.$$

同一h=1/4轴向网格，Nédélec边元604个单场边自由度，288个共同边界自由度，
完整双场920维；剔除54个内部梯度方向后的完整约束空间866维。
场采用联合L²归一化，主评价范数H(curl)。搜索区Reη∈(1.2,2.4)、Imη∈(−0.6,0.6)。

## 3. 全部假设及证据

M与物理Gram正定、边元相容、共享迹、梯度约束和坐标转换在代码中检查。
所有逆移位/源解/补空间逆都记录可逆性或残差；失效时记录失败，不延用其公式。
基在每次求谱中固定，投影为线性矩阵铅笔。没有全轮廓可逆性证书、连续谱保证或新几何测试。

## 4. 定理、引理及完整证明附件

以下为本次固定附件的完整公式、假设、结论、逐步证明与适用边界；均为标准条件式推导。
它们构成本报告的一部分，不依赖可变主文。15号原件排版校勘在20号附件中写明。

- [24_u1_self_residual_correction.md](theory_snapshot/24_u1_self_residual_correction.md)，SHA-256 30de2645f7520a4cbd3a88d781ce413b21152dd501056be4d4431662eeccaded。
- [21_u1_local_test_spaces.md](theory_snapshot/21_u1_local_test_spaces.md)，SHA-256 25f17b8a2749a30e2aae97fcf18c7d712b6aeb298df7448602fc403ce1289f63。
- [20_u1_field_metrics.md](theory_snapshot/20_u1_field_metrics.md)，SHA-256 98a42c55b8bd88a893645e8c1f8820a611310c6a00c9e48da830dcdfe2abd876。
- [18_u1_projection_stability.md](theory_snapshot/18_u1_projection_stability.md)，SHA-256 78540cc95b83caca8b155938530a6c94615483166a2e02eaaa1d61f147b6eb3b。
- [15_u0_structure_and_sensitivity.md](theory_snapshot/15_u0_structure_and_sensitivity.md)，SHA-256 89898ec8fecea2ade2c37f6fd42caeb6b28822105900f3d0c60ed241989ed447。
- [16_u1_local_space_pilot.md](theory_snapshot/16_u1_local_space_pilot.md)，SHA-256 4a6956e2783484d8bd002d5735c36ca752f06ee4aecc4273c858caa5dc7d6a86。
- [04_discrete_reference_theory.md](theory_snapshot/04_discrete_reference_theory.md)，SHA-256 221c2aa8e5786d0be7660d4b0f8e53c30f3963a89b5aca33c9986e255e3c2056。

## 5. 离散模型与方法

所有有向边、矩阵、积分、源载荷、物理提升、试探/测试空间和直接投影公式在上述附件写全。
本次无新增网络、神经元、FiLM、优化器或训练损失；对这些项目记为不适用。
参考根只作开发评分，不用来删根、选移位或在线生成基。

## 6. 数据、配置与算法

按冻结附件的步骤顺序执行，所有数据路径与哈希在provenance中。
运行使用scripts目录中本实验入口、--run-id唯一编号，已有编号不可覆盖。
没有Beyn轮廓求根或随机残差筛选；所有有限广义谱照实保留。

~~~json
{
  "phase": "U1_self_residual",
  "sources": [
    "local_o25",
    "balanced_o25_c0",
    "balanced_o25_c1"
  ],
  "arms": [
    "field",
    "adjoint"
  ],
  "budgets": [
    2,
    4,
    "all"
  ],
  "planned_cases": 22,
  "shift": [
    1.8,
    0.08
  ],
  "rectangle": [
    1.2,
    2.4,
    -0.6,
    0.6
  ],
  "eta_target": 0.001,
  "field_subspace_target": 0.01,
  "matching_cutoff": 0.1,
  "cluster_tolerance": 0.001,
  "cluster_rank_floor": 1e-10,
  "zero_residual_floor": 1e-12,
  "direction_rank_floor": 1e-10,
  "direction_absolute_floor": 1e-12,
  "inverse_rank_floor": 1e-12,
  "basis_rank_floor": 1e-12,
  "structural_tolerance": 1e-09,
  "representation_rank_floor": 1e-10,
  "timing_repeats": 3,
  "correction_sweeps": 1,
  "new_training": false,
  "dtype": "float64/complex128",
  "deterministic": true,
  "exact_target_spectrum_used_for_generation": false,
  "exact_inverse_teacher_used_for_generation": false,
  "generation_inputs": [
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/coordinate_system.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/local_o25_test.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/balanced_o25_c0_test.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/balanced_o25_c1_test.npz"
  ],
  "input_artifacts": [
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/coordinate_system.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/local_o25_test.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/balanced_o25_c0_test.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/balanced_o25_c1_test.npz",
    "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz",
    "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/dictionary.npz",
    "research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/control_global.npz",
    "research/experiments/E045_trace_data_diagnostic/runs/E045-20261204-001/artifacts/coupled_q64.npz",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/metrics/summary.json",
    "research/experiments/E048_local_test_spaces/runs/E048-20261204-001/output_manifest.json",
    "research/results/u1_self_residual_20261205/baseline_runs.json"
  ]
}
~~~

## 7. 指标的精确定义

η/k误差、一一匹配、漏根/额外根、两场联合及各自根簇距离、单根共同相位、
完整弱对偶残差、β及费用见20号固定附件。精度目标η≤0.001、双场簇距离≤0.01，
全部五根匹配且无额外根。参考离散误差尚未包含。有限节点结果不能写成ρ_cert。

## 8. 实际结果与原始证据

运行前未执行。运行完成后，本报告末尾追加实际结果，metrics、artifacts保存所有案例，
包括未达标与失败案例，output_manifest.json固定全部文件哈希。

## 9. 理论解释与限制

结果只说明当前网格和冻结配方的表现，数值不代替条件式命题的假设。
精确补空间反馈和全局逆测试构造是昂贵参考，不能作为已有廉价神经求解器成绩。
本轮不自动触发U2/U3训练，需结合稳定性、局部成本和后续独立参数验证。

## 10. 复现、归档与后续

运行前源码和理论逐字保存，失败也留存。只允许新编号重新运行。
结束时更新登记表、理论台账与自然语言总结，不覆盖117次历史运行。


## 实际执行结果

22个冻结案例，进入求谱22个，构造失败[]。
预测场残差方向通过：[]；普通伴随残差对照通过：[]。
21个候选在2026-12-04T16:53:38.568364+00:00封存；参考场于2026-12-04T16:53:38.582980+00:00之后读取，封存文件复核未改。
每条修正管线计入初次预测和第二次求谱；只作一次修正，电场一直留在原576维空间。
分别保存单场、联合场、额外根、最佳表示下限和全部费用；没有网络训练或泛化结论。
总工作计时126.489268秒，原117次运行不修改。
