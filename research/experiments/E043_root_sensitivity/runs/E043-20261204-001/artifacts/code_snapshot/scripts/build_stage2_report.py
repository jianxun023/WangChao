"""Summarize immutable E029/E030/E031 outputs without running experiments."""
import csv
import json
import os
from pathlib import Path
import numpy as np
os.environ.setdefault("MPLCONFIGDIR","/tmp/maxwell-stage2-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results"
TRAIN=ROOT/"research/experiments/E030_neural_basis/runs"
EVAL=ROOT/"research/experiments/E031_neural_evaluation/runs/E031-20261201-001"
FAMILIES=("mlp","quadratic","trigonometric")
LABELS={"mlp":"MLP","quadratic":"Quadratic","trigonometric":"Trigonometric","pod":"POD"}
ZH={"mlp":"普通 MLP","quadratic":"二次神经元","trigonometric":"三角神经元","pod":"实值 POD"}


def write_csv(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    assert json.loads((EVAL/"status.json").read_text())["state"]=="completed"
    evaluation=json.loads((EVAL/"metrics/summary.json").read_text())
    models=evaluation["models"];pod=models[0]
    selection=json.loads((OUT/"stage2_selection.json").read_text())
    training=[];curves={family:[] for family in FAMILIES}
    for run in sorted(TRAIN.glob("E030-*")):
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        row=json.loads((run/"metrics/summary.json").read_text())
        row["run_id"]=run.name
        training.append(row)
        with (run/"metrics/training_curve.csv").open() as f:
            curves[row["family"]].append([float(r["loss"]) for r in csv.DictReader(f)])
    assert len(training)==15
    aggregated=[]
    for family in FAMILIES:
        train=[r for r in training if r["family"]==family]
        test=[r for r in models if r["family"]==family]
        row=dict(family=family,seeds=5,parameters=train[0]["parameters"])
        for key,items in (("best_training_loss",train),("validation_max_rho_point",train),
                          ("basis_operator_fitting_error_epsilon",train),
                          ("teacher_to_learned_subspace_gap",train),
                          ("edge_quadrature_4_8_relative_difference_X",train),
                          ("max_relative_source_error_X",test),("max_rho_point",test),
                          ("root_count",test),("strict_1e_minus_3_count",test),
                          ("missed_reference_count",test),("extra_prediction_count",test),
                          ("source_1_poles_in_rectangle",test),("max_matched_relative_eta_error",test)):
            values=np.array([r[key] for r in items],dtype=float)
            row.update({key+"_mean":float(values.mean()),key+"_std":float(values.std(ddof=1)),
                        key+"_minimum":float(values.min()),key+"_maximum":float(values.max())})
        row["training_seconds_total"]=sum(r["timing_seconds"]["training"] for r in train)
        aggregated.append(row)
    write_csv(OUT/"stage2_aggregate.csv",aggregated)
    per_seed=[]
    for r in training:
        t=next(x for x in models if x["run_id"]==r["run_id"])
        per_seed.append({"run_id":r["run_id"],"family":r["family"],"seed":r["seed"],
                         "training_loss":r["best_training_loss"],
                         "training_seconds":r["timing_seconds"]["training"],
                         "space_gap":r["teacher_to_learned_subspace_gap"],
                         "test_source_error":t["max_relative_source_error_X"],
                         "test_rho_point":t["max_rho_point"],"root_count":t["root_count"],
                         "strict_root_count":t["strict_1e_minus_3_count"],
                         "missed_roots":t["missed_reference_count"],"extra_roots":t["extra_prediction_count"],
                         "reduced_material_source_poles":t["source_1_poles_in_rectangle"]})
    write_csv(OUT/"stage2_per_seed.csv",per_seed)
    curve_rows=[]
    for family in FAMILIES:
        values=np.array(curves[family])
        for step in range(values.shape[1]):
            curve_rows.append(dict(family=family,step=step,mean=float(values[:,step].mean()),
                                   sample_std=float(values[:,step].std(ddof=1))))
    write_csv(OUT/"stage2_training_curves.csv",curve_rows)
    figures=OUT/"figures";figures.mkdir(exist_ok=True)
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout="constrained")
    colors=dict(mlp="#526d82",quadratic="#007f73",trigonometric="#bb6748")
    for family in FAMILIES:
        values=np.array(curves[family]);mean=values.mean(axis=0);std=values.std(axis=0,ddof=1)
        x=np.arange(len(mean))
        axes[0,0].plot(x,mean,label=LABELS[family],color=colors[family])
        axes[0,0].fill_between(x,np.maximum(mean-std,1e-6),mean+std,alpha=.13,color=colors[family])
    axes[0,0].set(yscale="log",xlabel="Optimizer updates",ylabel="Mean basis-fitting loss",title="Training: mean ± one sample SD")
    axes[0,0].legend(fontsize=9)
    labels=[LABELS[f] for f in FAMILIES]+["POD"]
    for ax,key,podval,title,ylabel in (
        (axes[0,1],"max_relative_source_error_X",pod["max_relative_source_error_X"],"Held-out source error","Max relative X-operator error"),
        (axes[1,0],"extra_prediction_count",pod["extra_prediction_count"],"Extra predicted roots (relative to 5 references)","Unmatched predictions"),
        (axes[1,1],"source_1_poles_in_rectangle",pod["source_1_poles_in_rectangle"],"Reduced material-source poles in target rectangle","Pole count")):
        means=[r[key+"_mean"] for r in aggregated]+[podval]
        stds=[r[key+"_std"] for r in aggregated]+[0]
        ax.bar(np.arange(4),means,yerr=stds,capsize=4,color=[colors[f] for f in FAMILIES]+["#9a9a9a"],alpha=.85)
        for i,family in enumerate(FAMILIES):
            vals=[r[key] for r in models if r["family"]==family]
            ax.scatter(i+np.linspace(-.12,.12,5),vals,color="black",s=17,zorder=3)
        ax.set(xticks=np.arange(4),xticklabels=labels,title=title,ylabel=ylabel)
        ax.tick_params(axis="x",labelsize=8)
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    fig.savefig(figures/"stage2_comparison.png",dpi=180)
    fig.savefig(figures/"stage2_comparison.svg")
    plt.close(fig)
    summary={"training_runs":15,"actual_new_runs":17,"selected_task_formula":selection["selected_task_formula"],
        "aggregate":aggregated,"pod":pod,
        "max_reciprocity_defect":max(r["max_reciprocity_defect"] for r in models),
        "max_weighted_divergence_relative_defect":max(r["weighted_divergence_relative_defect"] for r in training),
        "max_internal_trace_defect":max(r["orthogonal_internal_trace_defect"] for r in training),
        "max_boundary_equivalence_defect":max(r["max_pencil_boundary_equivalence_defect"] for r in models),
        "all_full_rank":all(r["internal_rank"]==128 for r in training),
        "N2_epsilon_condition_count":sum(r["lemma_N2_spectral_condition"] for r in training),
        "N2_frobenius_condition_count":sum(r["lemma_N2_frobenius_sufficient_condition"] for r in training),
        "full_source_poles_in_rectangle":evaluation["full_source_poles_in_rectangle"],
        "all_residual_bounds_cover":evaluation["all_residual_bounds_cover"],
        "training_seconds_total":sum(r["timing_seconds"]["training"] for r in training),
        "training_preparation_seconds_total":sum(r["timing_seconds"]["preparation"] for r in training),
        "basis_diagnostics_seconds_total":sum(r["timing_seconds"]["basis_diagnostics"] for r in training),
        "validation_seconds_total":sum(r["timing_seconds"]["validation"] for r in training),
        "test_setup_seconds":evaluation["setup_seconds"],
        "test_source_seconds_total":sum(r["source_evaluation_seconds"] for r in models),
        "test_spectrum_seconds_total":sum(r["spectral_evaluation_seconds"] for r in models)}
    dump(OUT/"stage2_summary.json",summary)
    table=[]
    for r in aggregated:
        table.append(f"| {ZH[r['family']]} | {r['parameters']} | {r['best_training_loss_mean']:.5f} ± {r['best_training_loss_std']:.5f} | "
            f"{100*r['max_relative_source_error_X_mean']:.2f}% ± {100*r['max_relative_source_error_X_std']:.2f}% | "
            f"{r['root_count_minimum']:.0f}–{r['root_count_maximum']:.0f} | {r['extra_prediction_count_minimum']:.0f}–{r['extra_prediction_count_maximum']:.0f} | "
            f"{r['source_1_poles_in_rectangle_minimum']:.0f}–{r['source_1_poles_in_rectangle_maximum']:.0f} |")
    table.append(f"| 实值 POD | 不适用 | 0（教师自身） | {100*pod['max_relative_source_error_X']:.2f}% | {pod['root_count']} | {pod['extra_prediction_count']} | {pod['source_1_poles_in_rectangle']} |")
    strict_table=[]
    for r in aggregated:
        strict_table.append(f"| {ZH[r['family']]} | {r['strict_1e_minus_3_count_minimum']:.0f}–{r['strict_1e_minus_3_count_maximum']:.0f} / 5 | "
            f"{r['missed_reference_count_minimum']:.0f}–{r['missed_reference_count_maximum']:.0f} | "
            f"{100*r['max_matched_relative_eta_error_mean']:.3f}% | {100*r['max_matched_relative_eta_error_maximum']:.3f}% |")
    strict_table.append(f"| 实值 POD | {pod['strict_1e_minus_3_count']} / 5 | {pod['missed_reference_count']} | {100*pod['max_matched_relative_eta_error']:.3f}% | 同左 |")
    traincost=json.loads((ROOT/"research/experiments/E020_source_reduction/runs/E020-20261201-002/metrics/summary.json").read_text())
    mlp,quad,trig=aggregated
    report=r"""# 第二轮研究报告：任务型神经基的表示收益与离散谱失真

版本 v0.3，2026-12-01（Asia/Shanghai）。新增 17 次独立运行：E029 预检 1 次、E030 训练 15 次、E031 冻结评价 1 次。所有运行完成；性能未达标的结果完整保留。

## 1. 本轮结论

在本轮固定网格、参数量及 1000 步预算下，二次与三角聚合改善了 POD 基函数拟合，其中二次公式在预设验证规则下被选中。两种任务公式的五个种子都恢复了目标内五个根的数量，最大匹配特征值误差约 1.2%，略低于同维数 POD 的 1.48%，仍高于 0.1% 目标。普通 MLP 出现 6–8 个额外预测根。

三种神经模型的测试源误差均大于同维数 POD，且部分任务模型及全部普通 MLP 在目标矩形引入降阶源极点。当前神经方案未达到原定完整谱求解目标，但任务公式的表示收益和根数改善有数值支持。

结构约束保持正确，并不意味着逼近精度和目标区域稳定性充分。下一轮优先针对物理残差、关键源方向及极点控制改训练目标，而不据本轮结果直接增加 FiLM、FNO 或宣称完整 VSR 有效。

## 2. 完整数学设置及证据入口

Ω=(0,1)³，A=2I、N=16I、η=k²，主值平方根。方程与条件为

$$2\operatorname{curl}\operatorname{curl}u-16\eta u=0,\quad
\operatorname{curl}\operatorname{curl}v-\eta v=0,\quad
(u-v)\times n=0,\quad(2\operatorname{curl}u-\operatorname{curl}v)\times n=0.$$

固定 604 自由度的最低阶 Nédélec 网格，保留 288 个边界提升，学习 128 个内部基，总维数 416。每个网络输出 128 个实三维函数，通过四点有向边积分和加权梯度消去 Q 转为兼容边元系数。网络在谱搜索中固定。

$$G=K+M+B=R^TR,\quad H=J^TBJ=R_b^TR_b,\quad
L_0=K-\eta M-iB,\quad L_1=2K-16\eta M-iB,$$
$$S_j=L_j^{-1}JH,\quad\widetilde S_j=P(P^TL_jP)^{-1}P^TJH,\quad
T=J^T(S_1-S_0).$$

本轮是 POD 教师监督表示训练：$\mathcal L_{fit}=\|R(Y_\theta-\Phi_*)\|_F^2/128$。教师来自第一轮三个训练谱点的完整边界源快照。尚未按 Maxwell 残差端到端优化网络，也未训练 η 或材料条件化系数网络。

普通层为 tanh(Wz+b)；二次层为 tanh(Wz+U(z⊙z)+b)；三角层为 tanh(Wz+U sin(πz)+b)。均为两个隐藏层和线性输出；宽度分别 128、109、109，参数预算相差 0.47%。每组种子 101–105，float64，AdamW，1000 次更新，只以最低训练损失选检查点。

完整输入定义、初始化、边积分、损失、理论及证明见 [07 神经基方案](../07_neural_basis_experiment.md) 与 [08 谱评价理论](../08_neural_spectral_evaluation.md)。每次运行保留了自己当时版本的不可变 theory_snapshot/，报告给出 SHA-256，不依赖主文后续修订。N1/N2/N3 均为有限矩阵的条件式标准推导，未宣称原创或连续谱结果。

## 3. 数据划分、统计与主要比较

训练教师谱点为 1.25+0.2i、1.8+0.2i、2.35+0.2i。验证点为 1.55+0.17i、2.05−0.18i。两个任务公式以五种子平均最大验证 ρ_point 选择：

"""+f"二次为 {selection['validation_scores']['quadratic']:.6f}，三角为 {selection['validation_scores']['trigonometric']:.6f}。因此冻结选择二次公式，见 [选择记录](stage2_selection.json)。记录中的 test_has_been_evaluated=false 描述冻结当时的状态，之后保持原样；E031 是随后单独保存的测试结果。\n\n"+r"""测试点为 1.33+0.11i、1.95+0.09i、2.28−0.16i。表中源误差先对每个种子取三个测试点、两个源的最大 X 算子相对误差，再报告五种子的均值±样本标准差；百分数超过 100% 是实际结果。根数、额外根、极点列为五种子最小–最大范围。POD 为同维数的确定性对照。

| 方法 | 参数量 | 拟合损失均值±标准差 | 测试最大源误差均值±标准差 | 目标内预测根数 | 额外预测根 | 材料降阶源极点 |
|---|---:|---:|---:|---:|---:|---:|
"""+"\n".join(table)+f"\n\n二次公式的平均拟合损失比普通 MLP 低 {mlp['best_training_loss_mean']/quad['best_training_loss_mean']:.2f} 倍；测试源误差仍为 POD 的 {quad['max_relative_source_error_X_mean']/pod['max_relative_source_error_X']:.2f} 倍。这个结论限于当前模型、优化预算与训练损失，不能解释为所有二次网络的逼近定理。\n\n"+r"""完整均值、标准差、最小和最大值见 [汇总 CSV](stage2_aggregate.csv)，逐种子结果见 [逐种子 CSV](stage2_per_seed.csv)。

![训练、测试源误差、额外根与极点](figures/stage2_comparison.png)

图中黑点为全部五种子，误差棒/带为一个样本标准差。量均无量纲。数据来源是上述 CSV 与 [训练曲线 CSV](stage2_training_curves.csv)，脚本为 scripts/build_stage2_report.py；矢量版为 [SVG](figures/stage2_comparison.svg)。图及数据哈希见 stage2_report_manifest.json。

## 4. 谱目标与源极点

矩形为 η∈(1.2,2.4)+i(−0.6,0.6)。同网格全阶参考含五个根，计代数重复数。匹配允许相对 η 距离≤0.1，另以 10⁻³ 为严格精度目标。下表“最大误差”先在每个种子的匹配根中取最大，再跨种子统计；额外根已在上表列出，不能因少数根精度较好而忽略。

| 方法 | 达到 10⁻³ 的参考根数 | 未匹配参考根 | 最大匹配 η 误差的五种子均值 | 最差种子的最大匹配误差 |
|---|---:|---:|---:|---:|
"""+"\n".join(strict_table)+f"\n\n全阶两个源在目标矩形内的浮点广义谱极点数为 {evaluation['full_source_poles_in_rectangle']}。神经空间中的降阶源出现矩形内极点，说明‘全阶在目标区无源极点’不能直接传递给近似空间。POD 对照也未达到全部五根相对 η 误差≤10⁻³，故现有 416 维对照本身仍不是最终高精度求解器。\n\n"+r"""原始广义根、预测场、匹配关系、额外根和极点均在 [E031 报告](../experiments/E031_neural_evaluation/runs/E031-20261201-001/report.md) 下保存。本轮使用完整矩阵分解，结果不受第一轮粗轮廓绕数采样问题影响；这也不是区间认证。

## 5. 理论与实现核验

"""+f"所有神经内部数值秩均为 128：{summary['all_full_rank']}。全组最大互易性缺陷 {summary['max_reciprocity_defect']:.3e}，加权散度相对缺陷 {summary['max_weighted_divergence_relative_defect']:.3e}，内部迹缺陷 {summary['max_internal_trace_defect']:.3e}。预测根处的直接矩阵/边界源差等价性最大相对奇异值诊断 {summary['max_boundary_equivalence_defect']:.3e}。所有完整源残差界覆盖数值误差：{summary['all_residual_bounds_cover']}。\n\n"+r"""N1 保证实基、零内部迹、加权离散散度、源输入线性及局部全纯与互易结构。N3 保证在对应源矩阵可逆处，降阶直接传输矩阵与降阶边界源差的核等价。这两者不保证降阶模型接近全阶模型。

N2 的假设是 ε=∥R(Y−Φ*)∥₂<1，结论为列满秩及两方向空间距离界 ε、ε/(1−ε)。

"""+f"15 次训练中 {summary['N2_epsilon_condition_count']} 次满足直接计算的 ε<1，{summary['N2_frobenius_condition_count']} 次满足更强的充分条件 128 L_fit<1。这些 ε 通常仍较大；满足满秩充分条件不能等同于谱精度充分。具体 ε、实际空间间距与四点/八点求积差均保留。\n\n"+r"""完整残差界来自 $L(S-S̃)=JH-LS̃$，误差受 β_h⁻¹ 放大；边界谱扰动还受 T⁻¹ 放大。单纯均匀拟合 128 个教师基向量，未直接控制这些对最终谱敏感的量。此解释与观测一致，但本轮未通过额外因果消融区分表示容量、优化不充分、基向量取向和损失权重各自的贡献。

三角神经元的四点/八点求积差也大于普通 MLP，详见 CSV。本轮四点公式明确定义离散映射，后续若更换求积需另建实验，不能在本轮测试后静默替换模型。

## 6. 时间、成本及可复现性

"""+f"15 次网络训练累计 {summary['training_seconds_total']:.2f} 秒；数据装载/模型准备 {summary['training_preparation_seconds_total']:.2f} 秒；基构造及诊断 {summary['basis_diagnostics_seconds_total']:.2f} 秒；验证 {summary['validation_seconds_total']:.2f} 秒。E031 公共参考与缓存准备 {summary['test_setup_seconds']:.2f} 秒，16 个模型的测试源评价 {summary['test_source_seconds_total']:.2f} 秒、谱/极点/等价性评价 {summary['test_spectrum_seconds_total']:.2f} 秒。\n\n教师沿用第一轮数据；其当时源快照生成 {traincost['sample_generation_seconds']:.3f} 秒、POD SVD {traincost['svd_seconds']:.3f} 秒，完整 E020 对照运行 {traincost['elapsed_seconds']:.3f} 秒。这些是对应机器与代码下的分项墙钟观测，包含快照构造与网络训练的整个流程没有证明加速。\n\n"+r"""运行环境是 CPU、Python 3.12、PyTorch 2.9.1+cpu，训练 Torch 两线程，BLAS 一线程；具体依赖及机器信息随 provenance.json 和 stage2_environment.json 归档。每个运行保存最佳模型、最终模型、优化器、完整曲线、原始空间、理论/源码快照和哈希。首轮五次运行未改动，本轮 17 次均有独立编号，没有删除负结果。

复现时使用新的运行编号和新的研究工作副本，既有目录禁止覆盖。按固定编号重现应在不含新运行结果的独立副本中执行：

```sh
python -m venv --system-site-packages /workspace/.venvs/maxwell-neural
/workspace/.venvs/maxwell-neural/bin/python -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
/workspace/.venvs/maxwell-neural/bin/python scripts/run_neural_preflight.py --run-id E029-20261201-001
# 按 family=mlp,quadratic,trigonometric、seed=101..105 的顺序运行 001..015。
/workspace/.venvs/maxwell-neural/bin/python scripts/run_neural_training.py --run-id E030-20261201-001 --family mlp --seed 101
/workspace/.venvs/maxwell-neural/bin/python scripts/run_neural_evaluation.py --run-id E031-20261201-001
/workspace/.venvs/maxwell-neural/bin/python scripts/build_stage2_report.py
```

上述训练命令示例只列第一个模型；所有 15 条实际命令及固定配置在各运行 provenance.json/config.json 中。脚本内部引用了冻结教师/预检编号，若改编号须同时在新副本中显式更新引用并形成新代码快照。仅重建汇总图表无需重跑实验。

## 7. 下一轮的研究问题（尚未执行）

优先在已冻结二次聚合公式上，比较“教师基拟合”与“可微 Galerkin 物理残差训练”。可采用完整边界源或固定训练探测子空间上的归一化损失

$$\mathcal L_{res}=\sum_{\eta\in\mathcal Z_{train}}\sum_{j=0}^1
\frac{\|R^{-T}(JH-L_j\widetilde S_j)R_b^{-1}\|_F^2}
{\|R^{-T}JHR_b^{-1}\|_F^2},\qquad
\widetilde S_j=P(P^TL_jP)^{-1}P^TJH.$$

再以预定训练/验证节点的降阶稳定性约束或惩罚控制源矩阵退化，另行检查整个目标区域极点。有限节点惩罚仍不构成全区域证书；正式认证需处理节点间界与可靠舍入。保留同一全边界提升、实值基及独立新测试点，避免把本轮测试变成下一轮仍称未知的测试。

理论任务为：给出受控残差到完整源/边界误差的常数，再在极点排除和轮廓可逆假设下连接谱扰动；连续网格极限继续标为待证。材料固定时 FiLM 缺少可学习参数变化，本轮不能据此判断其跨材料价值。完整 VSR、FNO/PENN 比较也未被本轮两种固定公式试验覆盖。
"""
    (OUT/"stage2_report.md").write_text(report)
    files=[OUT/"stage2_report.md",OUT/"stage2_summary.json",OUT/"stage2_aggregate.csv",
           OUT/"stage2_per_seed.csv",OUT/"stage2_training_curves.csv",
           figures/"stage2_comparison.png",figures/"stage2_comparison.svg"]
    dump(OUT/"stage2_report_manifest.json",{str(p.relative_to(ROOT)):sha256(p) for p in files})
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=="__main__":main()
