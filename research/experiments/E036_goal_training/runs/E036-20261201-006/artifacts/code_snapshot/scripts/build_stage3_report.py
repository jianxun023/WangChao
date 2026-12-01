"""Build third-round statistics, paired comparisons, figures, and report."""
import csv
import json
import os
from pathlib import Path
import numpy as np
os.environ.setdefault("MPLCONFIGDIR","/tmp/maxwell-stage3-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results"
TRAIN=ROOT/"research/experiments/E032_physics_training/runs"
EVAL=ROOT/"research/experiments/E033_physics_evaluation/runs/E033-20261201-001"
ARMS=("fit","residual","stable")
ZH={"initial":"第二轮初始模型","fit":"继续拟合","residual":"物理残差","stable":"残差＋稳定性","pod":"实值 POD"}
LABELS={"initial":"Initial","fit":"Fit","residual":"Residual","stable":"Residual + stability","pod":"POD"}


def write_csv(path,rows):
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def main():
    assert json.loads((EVAL/"status.json").read_text())["state"]=="completed"
    evaluation=json.loads((EVAL/"metrics/summary.json").read_text())
    models=evaluation["models"]
    selection=json.loads((OUT/"stage3_selection.json").read_text())
    training=[];curves={arm:[] for arm in ARMS}
    for run in sorted(TRAIN.glob("E032-*")):
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        row=json.loads((run/"metrics/summary.json").read_text());row["run_id"]=run.name;training.append(row)
        with (run/"metrics/training_curve.csv").open() as f:
            curves[row["arm"]].append([float(r["objective"]) for r in csv.DictReader(f)])
    assert len(training)==15 and len(models)==21
    aggregates=[]
    keys=("max_relative_source_error_X","max_probe_source_error_X","max_probe_complement_source_error_X",
          "max_rho_point","minimum_beta_reduced","root_count","strict_1e_minus_3_count",
          "missed_reference_count","extra_prediction_count","source_1_poles_in_rectangle",
          "max_matched_relative_eta_error","max_full_pencil_residual")
    for arm in ("initial",)+ARMS+("pod",):
        rows=[r for r in models if r["arm"]==arm]
        result={"arm":arm,"count":len(rows)}
        for key in keys:
            values=np.array([r[key] for r in rows],dtype=float)
            result.update({key+"_mean":float(values.mean()),key+"_sample_std":float(values.std(ddof=1)) if len(values)>1 else 0.,
                key+"_minimum":float(values.min()),key+"_maximum":float(values.max())})
        result["all_five_strict_roots_without_extras_count"]=sum(r["strict_1e_minus_3_count"]==5 and r["extra_prediction_count"]==0 for r in rows)
        result["pole_free_count"]=sum(r["source_0_poles_in_rectangle"]+r["source_1_poles_in_rectangle"]==0 for r in rows)
        aggregates.append(result)
    write_csv(OUT/"stage3_aggregate.csv",aggregates)
    aggregate={r["arm"]:r for r in aggregates}
    paired=[]
    for left,right in (("fit","initial"),("residual","fit"),("stable","fit"),("stable","residual")):
        for seed in range(101,106):
            a=next(r for r in models if r["arm"]==left and r["seed"]==seed)
            b=next(r for r in models if r["arm"]==right and r["seed"]==seed)
            paired.append(dict(comparison=f"{left}_minus_{right}",seed=seed,
                source_error_difference=a["max_relative_source_error_X"]-b["max_relative_source_error_X"],
                rho_difference=a["max_rho_point"]-b["max_rho_point"],
                material_pole_count_difference=a["source_1_poles_in_rectangle"]-b["source_1_poles_in_rectangle"],
                max_spectral_error_difference=a["max_matched_relative_eta_error"]-b["max_matched_relative_eta_error"]))
    write_csv(OUT/"stage3_paired_differences.csv",paired)
    paired_summary=[]
    for comparison in dict.fromkeys(r["comparison"] for r in paired):
        rows=[r for r in paired if r["comparison"]==comparison]
        result={"comparison":comparison}
        for key in ("source_error_difference","rho_difference","material_pole_count_difference","max_spectral_error_difference"):
            values=np.array([r[key] for r in rows]);result.update({key+"_mean":float(values.mean()),
                key+"_sample_std":float(values.std(ddof=1)),key+"_maximum":float(values.max()),
                key+"_improved_seeds":int(np.sum(values<0))})
        paired_summary.append(result)
    write_csv(OUT/"stage3_paired_summary.csv",paired_summary)
    train_rows=[]
    for r in training:
        test=next(x for x in models if x["run_id"]==r["run_id"])
        train_rows.append(dict(run_id=r["run_id"],arm=r["arm"],seed=r["seed"],
            initial_residual_loss=r["initial_objectives"]["residual"],final_residual_loss=r["final_objectives"]["residual"],
            final_fit_loss=r["final_objectives"]["fit"],final_stability_loss=r["final_objectives"]["stability"],
            minimum_stability_ratio=r["final_objectives"]["minimum_stability_ratio"],
            stability_violating_nodes=r["final_objectives"]["stability_violating_nodes"],
            source_error=test["max_relative_source_error_X"],material_poles=test["source_1_poles_in_rectangle"],
            training_seconds=r["timing_seconds"]["training"],best_step=r["best_step"],
            original_basis_gram_condition=r["raw_internal_gram_condition"],
            edge_4_8_difference=r["edge_quadrature_4_8_relative_difference_X"]))
    write_csv(OUT/"stage3_per_seed.csv",train_rows)
    curve_rows=[]
    for arm in ARMS:
        a=np.array(curves[arm]);normalized=a/a[:,0,None]
        for step in range(501):
            curve_rows.append(dict(arm=arm,step=step,own_objective_mean=float(a[:,step].mean()),
                normalized_mean=float(normalized[:,step].mean()),normalized_sample_std=float(normalized[:,step].std(ddof=1))))
    write_csv(OUT/"stage3_training_curves.csv",curve_rows)
    colors={"initial":"#999999","fit":"#526d82","residual":"#007f73","stable":"#bb6748","pod":"#646464"}
    order=("initial",)+ARMS+("pod",)
    fig,axes=plt.subplots(2,2,figsize=(11.5,8.2),layout="constrained")
    for arm in ARMS:
        a=np.array(curves[arm]);a=a/a[:,0,None];m=a.mean(axis=0);s=a.std(axis=0,ddof=1)
        axes[0,0].plot(range(501),m,color=colors[arm],label=LABELS[arm])
        axes[0,0].fill_between(range(501),np.maximum(m-s,1e-6),m+s,color=colors[arm],alpha=.13)
    axes[0,0].set(yscale="log",xlabel="Additional optimizer updates",ylabel="Own objective / initial objective",title="Training objectives differ across arms")
    axes[0,0].legend(fontsize=8)
    x=np.arange(5)
    for shift,key,label,color in ((-.23,"max_probe_source_error_X","Probe directions","#526d82"),
                                 (0.,"max_probe_complement_source_error_X","Untrained complement","#bb6748"),
                                 (.23,"max_relative_source_error_X","Full boundary","#007f73")):
        axes[0,1].bar(x+shift,[aggregate[a][key+"_mean"] for a in order],width=.23,label=label,color=color)
    axes[0,1].set(title="Fresh source tests: operator error",ylabel="Max relative X-operator error")
    axes[0,1].legend(fontsize=8)
    for ax,key,title,ylabel in ((axes[1,0],"source_1_poles_in_rectangle","Material-source poles in target rectangle","Pole count"),
                              (axes[1,1],"max_matched_relative_eta_error","Persistent spectral benchmark","Max matched relative eta error")):
        ax.bar(x,[aggregate[a][key+"_mean"] for a in order],yerr=[aggregate[a][key+"_sample_std"] for a in order],capsize=4,color=[colors[a] for a in order],alpha=.8)
        for i,arm in enumerate(order):
            vals=[r[key] for r in models if r["arm"]==arm]
            ax.scatter(i+np.linspace(-.12,.12,len(vals)),vals,s=15,color="black",zorder=3)
        ax.set(title=title,ylabel=ylabel)
    axes[1,1].axhline(.001,color="#a23d3d",ls="--",lw=1,label="0.1% target")
    axes[1,1].legend(fontsize=8)
    for ax in (axes[0,1],axes[1,0],axes[1,1]):
        ax.set_xticks(x,["Initial","Fit","Residual","Res + stab","POD"],fontsize=8)
        ax.grid(axis="y",alpha=.15);ax.set_axisbelow(True)
    figures=OUT/"figures";figures.mkdir(exist_ok=True)
    fig.savefig(figures/"stage3_comparison.png",dpi=180);fig.savefig(figures/"stage3_comparison.svg");plt.close(fig)
    selected=selection["selected_physics_arm"]
    summary=dict(new_runs=17,training_runs=15,evaluated_spaces=21,selected_physics_arm=selected,
        aggregate=aggregates,paired=paired_summary,full_source_poles_in_rectangle=evaluation["full_source_poles_in_rectangle"],
        all_internal_full_rank=all(r["internal_rank"]==128 for r in training),
        all_residual_bounds_cover=evaluation["all_residual_bounds_cover"],
        max_reciprocity_defect=max(r["max_reciprocity_defect"] for r in models),
        max_divergence_defect=max(r["weighted_divergence_relative_defect"] for r in training),
        max_internal_trace_defect=max(r["orthogonal_internal_trace_defect"] for r in training),
        max_boundary_equivalence_defect=max(r["max_pencil_boundary_equivalence_defect"] for r in models),
        training_seconds_by_arm={arm:sum(r["timing_seconds"]["training"] for r in training if r["arm"]==arm) for arm in ARMS},
        preparation_seconds=sum(r["timing_seconds"]["preparation"] for r in training),
        basis_diagnostics_seconds=sum(r["timing_seconds"]["basis_diagnostics"] for r in training),
        validation_seconds=sum(r["timing_seconds"]["validation"] for r in training),
        test_setup_seconds=evaluation["setup_seconds"],
        test_source_seconds=sum(r["source_evaluation_seconds"] for r in models),
        new_spectrum_seconds=sum(r["spectrum_or_copy_seconds"] for r in models if not r["spectrum_reused_from_stage2"]),
        cached_spectrum_copy_seconds=sum(r["spectrum_or_copy_seconds"] for r in models if r["spectrum_reused_from_stage2"]))
    dump(OUT/"stage3_summary.json",summary)
    def value(arm,key):return aggregate[arm][key+"_mean"]
    source_table=[];spectrum_table=[];training_table=[]
    for arm in order:
        r=aggregate[arm]
        source_table.append(f"| {ZH[arm]} | {100*r['max_relative_source_error_X_mean']:.2f}% ± {100*r['max_relative_source_error_X_sample_std']:.2f}% | {100*r['max_probe_source_error_X_mean']:.2f}% | {100*r['max_probe_complement_source_error_X_mean']:.2f}% | {r['max_rho_point_mean']:.4f} | {r['source_1_poles_in_rectangle_minimum']:.0f}–{r['source_1_poles_in_rectangle_maximum']:.0f} |")
        spectrum_table.append(f"| {ZH[arm]} | {r['root_count_minimum']:.0f}–{r['root_count_maximum']:.0f} | {r['missed_reference_count_minimum']:.0f}–{r['missed_reference_count_maximum']:.0f} | {r['extra_prediction_count_minimum']:.0f}–{r['extra_prediction_count_maximum']:.0f} | {r['strict_1e_minus_3_count_minimum']:.0f}–{r['strict_1e_minus_3_count_maximum']:.0f} / 5 | {100*r['max_matched_relative_eta_error_mean']:.3f}% | {100*r['max_matched_relative_eta_error_maximum']:.3f}% |")
    for arm in ARMS:
        rows=[r for r in train_rows if r["arm"]==arm]
        initial=np.mean([r["initial_residual_loss"] for r in rows]);final=np.mean([r["final_residual_loss"] for r in rows])
        training_table.append(f"| {ZH[arm]} | {initial:.6f} → {final:.6f} | {np.mean([r['final_stability_loss'] for r in rows]):.3e} | {min(r['stability_violating_nodes'] for r in rows)}–{max(r['stability_violating_nodes'] for r in rows)} / 6 | {summary['training_seconds_by_arm'][arm]:.2f} s |")
    paired_table=[]
    for r in paired_summary:
        paired_table.append(f"| {r['comparison']} | {100*r['source_error_difference_mean']:.2f} ± {100*r['source_error_difference_sample_std']:.2f} | {r['source_error_difference_improved_seeds']} / 5 | {r['material_pole_count_difference_mean']:.2f} | {100*r['max_spectral_error_difference_mean']:.3f} |")
    selected_stats=aggregate[selected]
    successful=sum(r["all_five_strict_roots_without_extras_count"] for r in aggregates if r["arm"] in ARMS)
    preflight=json.loads((ROOT/"research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/metrics/summary.json").read_text())
    report=fr"""# 第三轮研究报告：物理残差与点态稳定性的作用边界

版本 v0.4，2026-12-01（Asia/Shanghai）。新增 17 次运行：E032P 预检 1 次，E032 配对训练 15 次，E033 冻结评价 1 次；累计 39 次实际运行。

## 1. 回答本轮研究问题

本轮把物理残差与稳定性惩罚实际接入神经网络反向传播，完成全部五种子对照。仅按验证选择的候选为 **{ZH[selected]}**。其新测试最大源误差的五种子均值为 **{100*value(selected,'max_relative_source_error_X'):.2f}%**，继续拟合对照为 **{100*value('fit','max_relative_source_error_X'):.2f}%**，第二轮初始模型为 **{100*value('initial','max_relative_source_error_X'):.2f}%**，同维 POD 为 **{100*value('pod','max_relative_source_error_X'):.2f}%**。

但候选的平均最大匹配相对 η 误差为 **{100*value(selected,'max_matched_relative_eta_error'):.3f}%**，继续拟合为 **{100*value('fit','max_matched_relative_eta_error'):.3f}%**：本组源误差下降没有转化为更好的谱位置。纯残差组在新 η 上的探测空间源误差均值为 {100*value('residual','max_probe_source_error_X'):.2f}%，未训练补空间为 {100*value('residual','max_probe_complement_source_error_X'):.2f}%，显示出明显的方向覆盖差异。

15 个新模型在浮点广义谱诊断中均未发现矩形内源极点，三个组都恢复五个参考根的数量；继续拟合组也做到这一点，因此不能将极点改善单独归功于稳定性惩罚。当前结论是物理训练的局部收益得到验证，整体高精度谱求解仍未实现。

新训练 15 个模型中，满足五个参考根全部达到相对 η 误差≤0.1% 且无额外根的模型数为 **{successful}/15**。训练残差、有限节点稳定性、完整边界源误差及最终谱表现必须分别判断；下表保留所有收益与退化，不按测试结果改选候选。

## 2. 控制变量、模型和训练成本

Ω=(0,1)³，A=2I、N=16I、η=k²（主值平方根），目标方程为 2curl curl u−16ηu=0、curl curl v−ηv=0，且 (u−v)×n=0、(2curl u−curl v)×n=0。全部量无量纲化，使用 604 维最低阶 Nédélec 空间，288 个边界提升＋128 个内部神经基，总维数 416。

二次网络 h'=tanh(Wh+U(h⊙h)+b)，两个 109 宽隐藏层、输入 2x−1、线性 3×128 输出，66874 实参数。网络经四点有向边积分与加权梯度投影 Q 生成实值内部基。源模型 L₀=K−ηM−iB、L₁=2K−16ηM−iB；G=K+M+B=RᵀR、H=JᵀBJ=R_bᵀR_b。实基 P 给出 S̃=P(PᵀLP)⁻¹PᵀJH，基在谱搜索中固定。

每个种子 101–105 的三个组从第二轮同一份二次权重出发，优化器重新初始化。每组增加 500 次 AdamW 更新，学习率 0.0003 余弦降至 0.00003，weight_decay=10⁻⁶，裁剪 5，float64/complex128。只按各组自身训练目标保存最低值检查点。比较为 fit（继续教师基拟合）、residual（物理残差）、stable（残差＋固定强度稳定性惩罚）。

前置 1000 步监督训练与 POD 教师均仍是成本；这不是无教师或从头训练对照。各组步数相同，但每步求解与 SVD 成本不同，不称为相同算力预算。

## 3. 实际损失、证明和覆盖范围

完整数学模型、材料/阻抗边界、空间、范数、全部假设及 N4/N5/N6 的证明见 [第三轮固定方案](../09_physics_training_experiment.md)。探测覆盖限制的完整引理 N7 见 [有限探测理论](../10_probe_coverage_theory.md)。每次运行有其当时的不可变全文快照及 SHA-256；旧运行未回写。

fit 使用 L_fit=∥R(Yθ−Φ*)∥²_F/128。另两组使用固定种子 20261203 生成的 288×32 正交探测 Ω：

$$\mathcal L_{{res}}=\frac16\sum_{{\eta,j}}
\frac{{\|R^{{-T}}(JHR_b^{{-1}}\Omega-L_j\widetilde S_jR_b^{{-1}}\Omega)\|_F^2}}
{{\|R^{{-T}}JHR_b^{{-1}}\Omega\|_F^2}}.$$

训练谱点为 1.25+0.2i、1.8+0.2i、2.35+0.2i，两个源均参与。stable 加上六个节点 {{1.35,1.8,2.25}}+i{{−0.2,−0.5}} 上材料源 Schur 最小奇异值的平方铰链罚项，阈值为同维 POD 的 80%。罚权为 1，没有测试驱动搜索。

N4 证明消去固定边界块后只需求解 128 阶 Schur 系统，和原 416 维 Galerkin 方程等价；N5 给出求解微分公式及受 β_h⁻¹ 放大的探测方向残差界；N6 给出在边界块与 Schur 块可逆时的逐点完整稳定性下界。这些是标准有限矩阵推导，不宣称原创或连续谱定理。

| 训练组 | 平均采样物理残差损失，初始→最终 | 最终平均稳定性罚项 | 最终未达阈值节点范围 | 五种子训练总时间 |
|---|---:|---:|---:|---:|
"""+"\n".join(training_table)+fr"""

稳定性组仍有两个种子各有一个节点略低于阈值，最低阈值比为 0.999777；罚项很小但非零。这里保留严格比较与科学计数法数值，不能把四舍五入后的 0 当作严格约束达标。

## 4. 冻结选择与新源测试

新的验证点为 1.52+0.12i、2.02−0.22i。residual 的五种子平均最大 ρ_point 为 {selection['validation_scores']['residual']:.6f}，stable 为 {selection['validation_scores']['stable']:.6f}，所以按规则选 {ZH[selected]}。选择及权重哈希在 [冻结记录](stage3_selection.json) 中保存，其 UTC 时刻早于 E033 启动。

新源测试点为 **1.28+0.07i、1.74−0.09i、2.34−0.27i**。完整源误差先对每个模型取三个测试点、两个源的最大 X 算子相对误差，再跨五种子报告均值±样本标准差；POD 为确定性结果，标准差列为 0。所有源误差都先按 G/H 白化，含完整 288 维输入，不是单个随机场的误差。

探测列在新 η 上评价原 32 维 Ω 空间；补空间列评价其 256 维正交补。两者均为算子相对范数，各自分母是相应限制的完整源算子范数，不能把两列直接相加。极点数列为五种子的最小–最大范围。

| 方法 | 完整源误差均值±标准差 | 探测空间误差均值 | 未训练补空间误差均值 | 最大 ρ_point 的均值 | 材料源极点数 |
|---|---:|---:|---:|---:|---:|
"""+"\n".join(source_table)+"""

结果定义及所有分项的均值、标准差、最小与最大值见 [汇总 CSV](stage3_aggregate.csv)。逐种子训练与测试对照见 [逐种子 CSV](stage3_per_seed.csv)；完整 L²/curl/trace 误差、β、绝对误差及分母见 [E033 源指标](../experiments/E033_physics_evaluation/runs/E033-20261201-001/metrics/sources.csv)。

## 5. 持续谱基准、极点与配对比较

目标矩形为 η∈(1.2,2.4)+i(−0.6,0.6)，五个参考根与第二轮相同。它们是已知持续基准，不称未知谱测试。完整广义分解提取根，以相对 η 距离≤0.1 匹配，严格目标为≤10⁻³。重复根按代数数目匹配，未对重根任意场向量逐个比较。

| 方法 | 预测根数 | 漏根 | 额外根 | 0.1% 达标根数 | 最大匹配 η 误差均值 | 最差种子的最大误差 |
|---|---:|---:|---:|---:|---:|---:|
"""+"\n".join(spectrum_table)+fr"""

全阶源的矩形内浮点极点数为 {evaluation['full_source_poles_in_rectangle']}。预测根、极点、全阶/降阶谱残差、弱边界平衡和源差等价性均完整保留，详见 [E033 报告](../experiments/E033_physics_evaluation/runs/E033-20261201-001/report.md)。初始五模型及 POD 的空间未变，其谱文件复用原 E031，哈希可核对；新源测试误差均重新求值。

以下为相同种子的配对差。源误差及谱误差列均为**百分点**，负值表示左组误差更低；“改善种子”不表示统计显著性。样本量仅 5，不对总体作显著性推断。

| 对照差（左减右） | 源误差差值均值±标准差 | 源误差改善种子 | 极点数差值均值 | 最大谱误差差值均值 |
|---|---:|---:|---:|---:|
"""+"\n".join(paired_table)+"""

[逐种子配对 CSV](stage3_paired_differences.csv) 和 [配对汇总](stage3_paired_summary.csv) 保留全部差值，不能用最好的单个种子替代总体结果。

![第三轮训练与物理评价](figures/stage3_comparison.png)

图左上是各组自身目标除以初始值，不是相同损失的绝对值对照；带/误差棒为样本标准差，黑点为逐个模型。其他图量无量纲，原始数据见本报告所链 CSV，绘图脚本为 scripts/build_stage3_report.py。[矢量图](figures/stage3_comparison.svg) 与数据 SHA-256 见 stage3_report_manifest.json。

## 6. 理论解释和仍然存在的缺口

N7 对一般线性算子证明：当 q<m 时，取单位 v∈ker Ω*、单位 a，E=C R⁻¹av*R_b 即满足 RE R_b⁻¹Ω=0 而完整算子范数为任意 C>0。因此小探测损失本身不能提供完整边界误差界。这不证明任意该秩一误差都能由本 Maxwell 神经空间实现，也不证明覆盖不足是观测的唯一原因；仍需全边界或探测加密的独立消融。

点态稳定性惩罚控制六个 Schur 奇异值，不是区域无极点约束，更不是全轮廓谱计数证书。必须并列查看实际完整源极点、误差与预测根。稳定性损失下降也可能以其他逼近方向为代价，配对表据实反映。

本轮已经实际反向传播穿过物理求解层；网络结构、材料、网格、内部/边界维数未变。没有实施 FiLM、FNO/PENN 比较、完整 VSR、跨网格学习或连续谱收敛认证。

## 7. 实现核验、时间和复现

"""+f"E032P 的完整/Schur 场相对差最大 {max(r['solution_relative_error'] for r in preflight['source_equivalence']):.3e}；自动微分的三个方向导数均通过预设差分容差。所有训练最终内部秩为 128：{summary['all_internal_full_rank']}，完整源残差界均覆盖观测：{summary['all_residual_bounds_cover']}。最大互易性缺陷 {summary['max_reciprocity_defect']:.3e}，散度相对缺陷 {summary['max_divergence_defect']:.3e}，内部迹缺陷 {summary['max_internal_trace_defect']:.3e}，源差/直接矩阵等价性诊断 {summary['max_boundary_equivalence_defect']:.3e}。这些是实现核验，不是连续谱认证。\n\n"+f"三组训练时间分别为 {summary['training_seconds_by_arm']} 秒；准备 {summary['preparation_seconds']:.2f} 秒，基构造/诊断 {summary['basis_diagnostics_seconds']:.2f} 秒，验证 {summary['validation_seconds']:.2f} 秒。E033 公共准备 {summary['test_setup_seconds']:.2f} 秒、新源评价 {summary['test_source_seconds']:.2f} 秒、新模型谱与极点评价 {summary['new_spectrum_seconds']:.2f} 秒，复用谱拷贝 {summary['cached_spectrum_copy_seconds']:.4f} 秒。CPU 两个 Torch 线程、BLAS 一线程，依赖沿用 PyTorch 2.9.1+cpu 与前轮环境；逐次 provenance 保存实际版本。\n\n"+r"""每次运行保存最佳和最终权重/优化器、501 个目标观测点、每 50 步的秩诊断、原始边积分和物理基、理论/代码快照、输入/输出哈希、日志及时间。只要出现异常，代码仍保存最后参数与已找到的最佳权重。本轮运行状态以登记表为准，性能失败不删除记录。

在包含前两轮固定输入的新副本中复现；既有 run_id 禁止覆盖。步骤为：

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
/workspace/.venvs/maxwell-neural/bin/python scripts/run_physics_preflight.py --run-id E032P-20261201-001
# 按 arm=fit,residual,stable、seed=101..105 的顺序运行 001..015。
/workspace/.venvs/maxwell-neural/bin/python scripts/run_physics_training.py --run-id E032-20261201-001 --arm fit --seed 101
/workspace/.venvs/maxwell-neural/bin/python scripts/run_physics_evaluation.py --run-id E033-20261201-001
/workspace/.venvs/maxwell-neural/bin/python scripts/build_stage3_report.py
```

上面只列首个训练命令作为格式，15 条实际命令均在各 provenance.json 中。若改 run_id，须显式同步新副本中的输入引用，不修改已有归档。

## 8. 下一步（尚未执行）

以完整边界残差（Ω=I₂₈₈）或逐轮加入最差残差方向的训练，与当前 32 方向方案做配对比较。完整残差的确定性界及其 β_h⁻¹ 常数已在 N7 附录写全；不能只把探测数增加称为问题解决。继续检验空间维数 128 的限制，保留同维 POD，并区分离散降阶误差与网格误差。

对极点控制需要从有限点罚项走向区域覆盖、可证明节点间界或精确降阶极点约束；涉及全域证书时必须重新核对 T4/L5 的所有假设。新一轮如果根据本轮测试调参，应将这些测试点转为开发点并重新保留测试集。
"""
    (OUT/"stage3_report.md").write_text(report)
    files=[OUT/"stage3_report.md",OUT/"stage3_summary.json",OUT/"stage3_aggregate.csv",OUT/"stage3_per_seed.csv",
           OUT/"stage3_training_curves.csv",OUT/"stage3_paired_differences.csv",OUT/"stage3_paired_summary.csv",
           figures/"stage3_comparison.png",figures/"stage3_comparison.svg"]
    dump(OUT/"stage3_report_manifest.json",{str(p.relative_to(ROOT)):sha256(p) for p in files})
    print(json.dumps({k:v for k,v in summary.items() if k not in ("aggregate","paired")},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
