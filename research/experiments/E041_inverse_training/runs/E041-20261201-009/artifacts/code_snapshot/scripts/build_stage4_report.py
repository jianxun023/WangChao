"""Build fourth-round statistics, paired comparisons, figures, and report."""
import csv
import json
import os
from pathlib import Path
import numpy as np
os.environ.setdefault("MPLCONFIGDIR","/tmp/maxwell-stage4-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results"
TRAIN=ROOT/"research/experiments/E034_coverage_training/runs"
EVAL=ROOT/"research/experiments/E035_coverage_evaluation/runs/E035-20261201-001"
ARMS=("fixed32","full","adaptive")
ZH={"initial":"第三轮初始模型","fixed32":"固定32方向","full":"完整288方向","adaptive":"自适应32→96方向","pod":"实值POD"}
LABELS={"initial":"Initial","fixed32":"Fixed 32","full":"Full 288","adaptive":"Adaptive","pod":"POD"}


def write_csv(path,rows):
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def main():
    assert json.loads((EVAL/"status.json").read_text())["state"]=="completed"
    evaluation=json.loads((EVAL/"metrics/summary.json").read_text())
    models=evaluation["models"]
    selection=json.loads((OUT/"stage4_selection.json").read_text())
    training=[];curves={arm:[] for arm in ARMS}
    for run in sorted(TRAIN.glob("E034-*")):
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        row=json.loads((run/"metrics/summary.json").read_text());row["run_id"]=run.name;training.append(row)
        curves[row["arm"]].append([r["common_objective"] for r in json.loads((run/"metrics/common_checkpoints.json").read_text())])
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
    write_csv(OUT/"stage4_aggregate.csv",aggregates)
    aggregate={r["arm"]:r for r in aggregates}
    paired=[]
    for left,right in (("fixed32","initial"),("full","fixed32"),("adaptive","fixed32"),("adaptive","full")):
        for seed in range(101,106):
            a=next(r for r in models if r["arm"]==left and r["seed"]==seed)
            b=next(r for r in models if r["arm"]==right and r["seed"]==seed)
            paired.append(dict(comparison=f"{left}_minus_{right}",seed=seed,
                source_error_difference=a["max_relative_source_error_X"]-b["max_relative_source_error_X"],
                rho_difference=a["max_rho_point"]-b["max_rho_point"],
                material_pole_count_difference=a["source_1_poles_in_rectangle"]-b["source_1_poles_in_rectangle"],
                max_spectral_error_difference=a["max_matched_relative_eta_error"]-b["max_matched_relative_eta_error"]))
    write_csv(OUT/"stage4_paired_differences.csv",paired)
    paired_summary=[]
    for comparison in dict.fromkeys(r["comparison"] for r in paired):
        rows=[r for r in paired if r["comparison"]==comparison]
        result={"comparison":comparison}
        for key in ("source_error_difference","rho_difference","material_pole_count_difference","max_spectral_error_difference"):
            values=np.array([r[key] for r in rows]);result.update({key+"_mean":float(values.mean()),
                key+"_sample_std":float(values.std(ddof=1)),key+"_maximum":float(values.max()),
                key+"_improved_seeds":int(np.sum(values<0))})
        paired_summary.append(result)
    write_csv(OUT/"stage4_paired_summary.csv",paired_summary)
    train_rows=[];direction_rows=[]
    for r in training:
        test=next(x for x in models if x["run_id"]==r["run_id"])
        train_rows.append(dict(run_id=r["run_id"],arm=r["arm"],seed=r["seed"],best_step=r["best_step"],
            initial_full_residual=r["initial_objectives"]["full_residual"],final_full_residual=r["final_objectives"]["full_residual"],
            final_stability=r["final_objectives"]["stability"],minimum_stability_ratio=r["final_objectives"]["minimum_stability_ratio"],
            violating_nodes=r["final_objectives"]["stability_violating_nodes"],best_active_count=r["best_active_count"],
            final_active_count=r["final_active_count"],source_error=test["max_relative_source_error_X"],
            spectral_error=test["max_matched_relative_eta_error"],training_seconds=r["timing_seconds"]["training"],
            common_scoring_seconds=r["timing_seconds"]["common_scoring"],direction_seconds=r["timing_seconds"]["direction_selection"],
            edge_quadrature_4_8_relative_difference_X=r["edge_quadrature_4_8_relative_difference_X"],
            raw_internal_gram_condition=r["raw_internal_gram_condition"],teacher_subspace_gap=r["teacher_to_learned_subspace_gap"]))
        for update in r["direction_updates"]:
            direction_rows.append(dict(run_id=r["run_id"],seed=r["seed"],**{k:v for k,v in update.items() if k!="selected_eigenvalues"}))
    write_csv(OUT/"stage4_per_seed.csv",train_rows);write_csv(OUT/"stage4_direction_updates.csv",direction_rows)
    curve_rows=[]
    for arm in ARMS:
        values=np.array(curves[arm]);normalized=values/values[:,0,None]
        for i,step in enumerate(range(0,501,50)):
            curve_rows.append(dict(arm=arm,step=step,common_objective_mean=float(values[:,i].mean()),
                normalized_mean=float(normalized[:,i].mean()),normalized_sample_std=float(normalized[:,i].std(ddof=1))))
    write_csv(OUT/"stage4_training_curves.csv",curve_rows)
    colors={"initial":"#929292","fixed32":"#526d82","full":"#007f73","adaptive":"#bb6748","pod":"#646464"}
    order=("initial",)+ARMS+("pod",);x=np.arange(5)
    fig,axes=plt.subplots(2,2,figsize=(11.5,8.2),layout="constrained")
    for arm in ARMS:
        a=np.array(curves[arm]);a=a/a[:,0,None];mean=a.mean(0);std=a.std(0,ddof=1)
        axes[0,0].plot(range(0,501,50),mean,color=colors[arm],label=LABELS[arm])
        axes[0,0].fill_between(range(0,501,50),np.maximum(mean-std,1e-8),mean+std,color=colors[arm],alpha=.15)
    axes[0,0].set(yscale="log",xlabel="Additional optimizer updates",ylabel="Full objective / initial full objective",title="Common full-boundary training metric")
    axes[0,0].legend(fontsize=8)
    for shift,key,label,color in ((-.23,"max_probe_source_error_X","Original 32 directions","#526d82"),
            (0.,"max_probe_complement_source_error_X","Original orthogonal complement","#bb6748"),
            (.23,"max_relative_source_error_X","Full boundary","#007f73")):
        axes[0,1].bar(x+shift,[aggregate[a][key+"_mean"] for a in order],width=.23,label=label,color=color)
    axes[0,1].set(title="Fresh source tests",ylabel="Max relative X-operator error",ylim=(0,1.4*max(aggregate[a]["max_relative_source_error_X_mean"] for a in order)))
    axes[0,1].legend(fontsize=7)
    for ax,key,title,ylabel in ((axes[1,0],"source_1_poles_in_rectangle","Material-source poles in target rectangle","Pole count"),
            (axes[1,1],"max_matched_relative_eta_error","Persistent spectral benchmark","Max matched relative eta error")):
        ax.bar(x,[aggregate[a][key+"_mean"] for a in order],yerr=[aggregate[a][key+"_sample_std"] for a in order],capsize=4,color=[colors[a] for a in order])
        for i,arm in enumerate(order):
            vals=[r[key] for r in models if r["arm"]==arm];ax.scatter(i+np.linspace(-.12,.12,len(vals)),vals,s=15,color="black",zorder=3)
        ax.set(title=title,ylabel=ylabel)
    axes[1,1].axhline(.001,color="#a23d3d",ls="--",lw=1,label="0.1% target");axes[1,1].legend(fontsize=8)
    axes[1,0].set_ylim(0,max(1,axes[1,0].get_ylim()[1]))
    from matplotlib.ticker import MaxNLocator
    axes[1,0].yaxis.set_major_locator(MaxNLocator(integer=True))
    if all(r["source_1_poles_in_rectangle"]==0 for r in models):
        axes[1,0].text(.5,.55,"No material-source poles detected\nin the target rectangle (all 21 spaces)\nFloating-point diagnostic",
            transform=axes[1,0].transAxes,ha="center",va="center",fontsize=11,color="#555555")
    for ax in (axes[0,1],axes[1,0],axes[1,1]):
        ax.set_xticks(x,[LABELS[a] for a in order],fontsize=8);ax.grid(axis="y",alpha=.15);ax.set_axisbelow(True)
    figures=OUT/"figures";figures.mkdir(exist_ok=True)
    fig.savefig(figures/"stage4_comparison.png",dpi=180);fig.savefig(figures/"stage4_comparison.svg");plt.close(fig)
    selected=selection["selected_physics_arm"]
    timekeys=next(iter(training))["timing_seconds"].keys()
    timings={arm:{k:sum(r["timing_seconds"][k] for r in training if r["arm"]==arm) for k in timekeys} for arm in ARMS}
    success=sum(r["all_five_strict_roots_without_extras_count"] for r in aggregates if r["arm"] in ARMS)
    summary=dict(new_runs=17,total_runs=56,training_runs=15,evaluated_spaces=21,selected_physics_arm=selected,
        aggregate=aggregates,paired=paired_summary,timing_seconds_by_arm=timings,
        all_internal_full_rank=all(r["internal_rank"]==128 for r in training),
        all_residual_bounds_cover=evaluation["all_residual_bounds_cover"],
        max_reciprocity_defect=max(r["max_reciprocity_defect"] for r in models),
        max_divergence_defect=max(r["weighted_divergence_relative_defect"] for r in training),
        max_internal_trace_defect=max(r["orthogonal_internal_trace_defect"] for r in training),
        max_edge_quadrature_4_8_relative_difference_X=max(r["edge_quadrature_4_8_relative_difference_X"] for r in training),
        max_boundary_equivalence_defect=max(r["max_pencil_boundary_equivalence_defect"] for r in models),
        max_direction_orthogonality_defect=max(r["orthogonality_defect"] for r in direction_rows),
        max_direction_nesting_defect=max(r["nesting_defect"] for r in direction_rows),
        max_direction_gain_defect=max(r["gain_relative_defect"] for r in direction_rows),
        all_five_strict_roots_success_count=success,
        step_zero_selected_count_by_arm={arm:sum(r["best_step"]==0 for r in training if r["arm"]==arm) for arm in ARMS},
        full_source_poles_in_rectangle=evaluation["full_source_poles_in_rectangle"],
        test_setup_seconds=evaluation["setup_seconds"],test_source_seconds=sum(r["source_evaluation_seconds"] for r in models),
        new_spectrum_seconds=sum(r["spectrum_or_copy_seconds"] for r in models if not r["spectrum_reused_from_stage3"]),
        cached_spectrum_copy_seconds=sum(r["spectrum_or_copy_seconds"] for r in models if r["spectrum_reused_from_stage3"]))
    dump(OUT/"stage4_summary.json",summary)
    def val(arm,key):return aggregate[arm][key+"_mean"]
    source_table=[];spectral_table=[];training_table=[];paired_table=[]
    for arm in order:
        r=aggregate[arm]
        source_table.append(f"| {ZH[arm]} | {100*r['max_relative_source_error_X_mean']:.2f}% ± {100*r['max_relative_source_error_X_sample_std']:.2f}% | {100*r['max_probe_source_error_X_mean']:.2f}% | {100*r['max_probe_complement_source_error_X_mean']:.2f}% | {r['max_rho_point_mean']:.4f} |")
        spectral_table.append(f"| {ZH[arm]} | {r['root_count_minimum']:.0f}–{r['root_count_maximum']:.0f} | {r['missed_reference_count_minimum']:.0f}–{r['missed_reference_count_maximum']:.0f} | {r['extra_prediction_count_minimum']:.0f}–{r['extra_prediction_count_maximum']:.0f} | {r['strict_1e_minus_3_count_minimum']:.0f}–{r['strict_1e_minus_3_count_maximum']:.0f}/5 | {100*r['max_matched_relative_eta_error_mean']:.3f}% | {r['source_1_poles_in_rectangle_minimum']:.0f}–{r['source_1_poles_in_rectangle_maximum']:.0f} |")
    for arm in ARMS:
        rows=[r for r in train_rows if r["arm"]==arm]
        training_table.append(f"| {ZH[arm]} | {np.mean([r['initial_full_residual'] for r in rows]):.6f} → {np.mean([r['final_full_residual'] for r in rows]):.6f} | {np.mean([r['final_stability'] for r in rows]):.3e} | {min(r['violating_nodes'] for r in rows)}–{max(r['violating_nodes'] for r in rows)}/6 | {timings[arm]['training']:.2f} s | {timings[arm]['direction_selection']:.2f} s |")
    for r in paired_summary:
        paired_table.append(f"| {r['comparison']} | {100*r['source_error_difference_mean']:.2f} ± {100*r['source_error_difference_sample_std']:.2f} | {r['source_error_difference_improved_seeds']}/5 | {100*r['max_spectral_error_difference_mean']:.3f} | {r['max_spectral_error_difference_improved_seeds']}/5 |")
    preflight=json.loads((ROOT/"research/experiments/E034P_coverage_preflight/runs/E034P-20261201-001/metrics/summary.json").read_text())
    source_gain=100*(val('fixed32','max_relative_source_error_X')-val(selected,'max_relative_source_error_X'))
    spectral_gain=100*(val('fixed32','max_matched_relative_eta_error')-val(selected,'max_matched_relative_eta_error'))
    full_pair=next(r for r in paired_summary if r['comparison']=='full_minus_fixed32')
    report=fr"""# 第四轮研究报告：完整边界残差与自适应最差方向

版本 v0.5，2026-12-01（Asia/Shanghai）。新增 E034P 预检1次、E034配对训练15次、E035冻结评价1次，累计56次独立运行。前三轮39次运行原样保留。

## 1. 本轮回答和证据口径

仅按新验证点选择的候选为 **{ZH[selected]}**。其新测试完整源误差的五种子均值为 **{100*val(selected,'max_relative_source_error_X'):.2f}%**，固定32方向对照为 **{100*val('fixed32','max_relative_source_error_X'):.2f}%**，相差 {source_gain:.2f} 个百分点（正值表示候选改善）。同维POD为 {100*val('pod','max_relative_source_error_X'):.2f}%。

候选最大匹配相对η误差的五种子均值为 **{100*val(selected,'max_matched_relative_eta_error'):.3f}%**，固定32对照为 **{100*val('fixed32','max_matched_relative_eta_error'):.3f}%**，相差 {spectral_gain:.3f} 个百分点。源改善和谱改善必须分别判断；满足五根全部≤0.1%且无额外根的新增模型为 **{success}/15**。

完整边界相对固定32的源/谱配对改善种子数分别为 {full_pair['source_error_difference_improved_seeds']}/5、{full_pair['max_spectral_error_difference_improved_seeds']}/5，支持在本配置下继续以完整边界方案为主线。自适应组完整源误差均值 {100*val('adaptive','max_relative_source_error_X'):.2f}%，没有在该指标上取得整体改善；其谱误差均值 {100*val('adaptive','max_matched_relative_eta_error'):.3f}%仍低于固定32。当前贪心规则不能替代完整目标。

完整边界的谱指标均值低于同维POD的 {100*val('pod','max_matched_relative_eta_error'):.3f}%，但其源误差更大，且源误差样本标准差达到 {100*aggregate['full']['max_relative_source_error_X_sample_std']:.2f} 个百分点。因此不能把体源误差排名直接当作谱精度排名，也不能宣称已经稳定解决高精度问题。这些是本轮数值观察，不是一般优越性定理。

所有误差均相对于当前604维离散参考。源误差先取每模型三个新谱点、两个源的最大白化X算子相对误差，再跨种子汇总，不是对随机边界场平均。谱表采用已知五根持续基准，不能称未知谱泛化。样本量5，报告均值、样本标准差、全部个体和配对差，不作总体统计显著性声明。

## 2. 共同模型与控制变量

Ω=(0,1)³，A=2I、N=16I、η=k²，主值平方根。最终问题为

$$2\operatorname{{curl}}\operatorname{{curl}}u-16\eta u=0,\quad
\operatorname{{curl}}\operatorname{{curl}}v-\eta v=0,\quad
(u-v)\times n=0,\quad(2\operatorname{{curl}}u-\operatorname{{curl}}v)\times n=0.$$

最低阶Nédélec参考604维；保留288个边界提升及128个内部基，总降阶维数416。K/M/B为旋度、体质量和切向边界质量，G=K+M+B=RᵀR、H=JᵀBJ=R_bᵀR_b。源 L₀=K−ηM−iB、L₁=2K−16ηM−iB，一般阻抗源不施加两场传输条件。P为固定实值G正交基，S̃=P(PᵀLP)⁻¹PᵀJH。

二次网络 h'=tanh(Wh+U(h⊙h)+b)，两个宽度109隐藏层、输入2x−1、线性输出384，共66874实参数；四点有向边积分、Q加权梯度投影与实值正交化生成内部空间。完整空间/弱式/边积分/误差定义及N1–N9证明见每次运行不可变附件，主入口为 [预注册与N8/N9](../11_boundary_coverage_experiment.md)、[物理求解N4–N6](../09_physics_training_experiment.md)、[源谱指标N3](../08_neural_spectral_evaluation.md)。

三个组逐种子从第三轮stable最佳权重E032-011…015出发，优化器重置，新增500次AdamW更新，学习率3×10⁻⁴余弦降至3×10⁻⁵、weight_decay=10⁻⁶、裁剪5、float64/complex128、Torch两线程/BLAS一线程。POD教师及此前训练成本仍存在，不是无教师从头训练。

## 3. 实际目标、数学证明和自适应规则

令 F=JHR_b⁻¹，D_F=F*G⁻¹F，白化完整残差为 ℛθ=R⁻ᵀ(F−LS̃R_b⁻¹)。对 U*U=I，

$$\mathcal L_U=\frac16\sum_{{\eta,j}}\frac{{\|\mathcal R_{{\theta,\eta,j}}U\|_F^2}}{{\operatorname{{tr}}(U^*D_FU)}}.$$

训练η固定为1.25+0.2i、1.8+0.2i、2.35+0.2i。全部组加同一L_stab：六材料节点{{1.35,1.8,2.25}}+i{{−0.2,−0.5}}的Schurσ_min平方铰链，阈值为同维POD的80%，权重1。fixed32用原32实方向；full用I₂₈₈；adaptive从原32起，在更新计数50…400每50步加入8个复正交补最差方向，最后100步不扩充。

N8在薄QR A_R=Q_RB_R、Q_R*Q_R=I假设下证明：令C_R=Q_R*R₀、R_⊥=R₀−Q_RC_R，

$$(R_0-A_RX)^*(R_0-A_RX)=(C_R-B_RX)^*(C_R-B_RX)+R_\perp^*R_\perp.$$

证明是代入分解并用Q_R*R_⊥=0消去交叉项；完整附件还给任意U的迹形式与梯度等价。实现保留剩余Gram项，不作截断；此压缩没有减少full组覆盖的288维输入。

N9令Hθ=(1/6d)Σℛθ*ℛθ，d=trD_F，在当前固定θ、Hθ半正定和U正交假设下，(I−UU*)Hθ(I−UU*)最大的k个正交补特征向量最大化新增捕获能量，增量=Σ前k特征值。证明通过酉对角化后权重0≤a_l≤1、Σa_l=k的迹最大化完成。该结论不保证归一化损失随扩充单调，也不保证后续训练收敛。低于10⁻¹²∥Hθ∥₂的方向跳过；方向选择不反向传播。

完整残差在当前点给出 ∥R(S−S̃)R_b⁻¹∥₂≤β_h⁻¹∥ℛθ∥_F。β_h需为正，训练点的界不能自动推广至整条轮廓。N8/N9均为标准有限矩阵推导，不宣称原创连续谱理论。

**公共检查点：** 全部组只在0、50、…、500共11次候选按同一J=L_I+L_stab取最低。fixed32选择第0步的种子数为 {summary['step_zero_selected_count_by_arm']['fixed32']}/5，full为 {summary['step_zero_selected_count_by_arm']['full']}/5，adaptive为 {summary['step_zero_selected_count_by_arm']['adaptive']}/5。第0步被选中表示后续候选未改善共同目标，不删除已完成的训练或最后状态。

所有组的公共选择和adaptive方向搜索都使用完整训练边界信息，方向数不是数据量/算力节约的证据。各组只匹配更新次数；总训练时间包含公共评分与方向搜索，方向搜索列是其中子项，不可再次相加。

| 组 | 完整训练残差，初始→保存模型 | 稳定罚项均值 | 未达阈值节点范围 | 五种子总训练时间 | 其中方向搜索 |
|---|---:|---:|---:|---:|---:|
"""+"\n".join(training_table)+fr"""

方向明细见 [40次方向扩充](stage4_direction_updates.csv) 与每运行的directions_step_*.npz；实际最佳/最终维数见 [逐种子表](stage4_per_seed.csv)。罚项非零或阈值比小于1都按原值报告，不把浮点接近阈值说成硬约束达标。

## 4. 验证冻结与新源评价

新验证η=1.61+0.15i、2.18−0.24i。full与adaptive五种子平均最大ρ_point分别为 {selection['validation_scores']['full']:.6f}、{selection['validation_scores']['adaptive']:.6f}，按预设规则选{ZH[selected]}。fixed32为对照不参选。[冻结记录](stage4_selection.json)保存全部权重、空间和方向SHA-256以及早于E035启动的时间；测试后不换候选。

新测试η=**1.37+0.08i、1.89−0.14i、2.31+0.26i**。原始32方向及其256维补空间分别使用各自限制算子的范数作分母，不能直接相加。对于full/adaptive，补空间不称“未训练空间”。ρ_point为白化边界源差算子的逆乘扰动范数。

| 方法 | 完整源误差均值±样本标准差 | 原32方向误差 | 原32方向补空间误差 | 最大ρ_point均值 |
|---|---:|---:|---:|---:|
"""+"\n".join(source_table)+"""

原始X/L²/curl/trace算子绝对与相对误差、分母、β_h/β_r、完整残差界和互易性见 [E035源指标](../experiments/E035_coverage_evaluation/runs/E035-20261201-001/metrics/sources.csv)。POD为确定性单次结果，标准差标0。汇总中的最小/最大值见 [完整汇总CSV](stage4_aggregate.csv)。

## 5. 持续谱基准、极点和配对差

目标η矩形(1.2,2.4)+i(−0.6,0.6)，参考五根在前轮已知。新模型全矩阵广义分解，Hungarian匹配相对η距离≤0.1，严格目标≤0.001。保留额外根、漏根、代数重复根、完整/降阶谱残差、第一迹与第二项离散弱边界平衡；不把后者称连续磁迹。重根个体特征场和几何重数未评价。

| 方法 | 根数 | 漏根 | 额外根 | 0.1%达标根 | 最大η误差均值 | 材料源极点 |
|---|---:|---:|---:|---:|---:|---:|
"""+"\n".join(spectral_table)+fr"""

全阶两源矩形内浮点极点数为 {evaluation['full_source_poles_in_rectangle']}。未变的五个初始模型及POD谱文件逐字节复用E033，新源测试全部重新计算。全根、源极点与场数组见 [E035完整报告及附件](../experiments/E035_coverage_evaluation/runs/E035-20261201-001/report.md)。这些是浮点谱诊断，不是区间极点排除、轮廓认证或连续谱结论。

下面差值均为左减右，误差单位为百分点，负值表示左组更小。源和谱改善种子分开计数，不能相互替代。

| 配对比较 | 源误差差值均值±标准差 | 源改善种子 | 最大谱误差差值均值 | 谱改善种子 |
|---|---:|---:|---:|---:|
"""+"\n".join(paired_table)+fr"""

[逐种子配对差](stage4_paired_differences.csv)与[配对汇总](stage4_paired_summary.csv)保留全部记录。

![第四轮比较](figures/stage4_comparison.png)

图左上为11个公共指标候选除以各自初始值，并非各组不同的活动目标；误差带/棒是五种子样本标准差，黑点为个体，所有量无量纲。[SVG](figures/stage4_comparison.svg)、原始CSV与生成脚本可复现。

## 6. 实现核验与复现

E034P原32损失等价相对差 {preflight['old32_loss_relative_defect']:.3e}，未压缩/压缩完整残差Gram最大相对差 {max(r['gram_relative_defect'] for r in preflight['full_equivalence']):.3e}；full与冻结复方向中心差分均通过10⁻⁴阈值。15模型全部内部秩128：{summary['all_internal_full_rank']}，新源完整残差界全部覆盖：{summary['all_residual_bounds_cover']}。

方向正交、嵌套和能量增益最大缺陷分别为 {summary['max_direction_orthogonality_defect']:.3e}、{summary['max_direction_nesting_defect']:.3e}、{summary['max_direction_gain_defect']:.3e}。最大互易、散度、内部迹与边界源差/直接矩阵等价诊断分别为 {summary['max_reciprocity_defect']:.3e}、{summary['max_divergence_defect']:.3e}、{summary['max_internal_trace_defect']:.3e}、{summary['max_boundary_equivalence_defect']:.3e}。

新源评价 {summary['test_source_seconds']:.2f} 秒，新谱评价 {summary['new_spectrum_seconds']:.2f} 秒，复用谱拷贝 {summary['cached_spectrum_copy_seconds']:.4f} 秒。各组准备、公共评分、方向搜索、其余训练循环、空间构造与验证的详细时间见stage4_summary.json；不把前轮共享成本抹去。预检耗时 {preflight['seconds']:.2f} 秒。

每次保存最佳/最终权重及优化器、501目标点、11公共评分、方向文件、秩检查、配置、输入/代码/理论/输出哈希和日志。独立复核脚本重载模型复现边积分和完整/活动损失，核对公共最优选择、方向贪心增益、冻结时序、缓存谱字节与全部56次归档。它不提供连续谱认证。

在包含前轮输入的新副本中复现，既有run_id禁止覆盖：

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
/workspace/.venvs/maxwell-neural/bin/python scripts/run_coverage_preflight.py --run-id E034P-20261201-001
# arm=fixed32,full,adaptive，各seed=101..105，顺序编号001..015。
/workspace/.venvs/maxwell-neural/bin/python scripts/run_coverage_training.py --run-id E034-20261201-001 --arm fixed32 --seed 101
/workspace/.venvs/maxwell-neural/bin/python scripts/run_coverage_evaluation.py --run-id E035-20261201-001
/workspace/.venvs/maxwell-neural/bin/python scripts/build_stage4_report.py
/workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage4_archive.py
```

15条训练实际命令均在各自provenance.json；改run_id时需同步新副本输入引用，不能覆盖历史。

## 7. 适用范围与后续问题

本轮直接检验边界方向覆盖，没有增加材料、几何或网格泛化，没有实施FiLM/FNO/PENN比较或完整VSR。N7的有限探测反例与N8/N9的代数结论不构成神经训练全局可达性的证明。四点/八点边积分最大相对X差为 {summary['max_edge_quadrature_4_8_relative_difference_X']:.3e}，这里只是诊断；未执行八点重新训练或谱敏感性消融，不能据此忽略积分误差。

下一步须依据源、谱两类实际结果决定：优先检查谱参数覆盖和面向边界源差的原/对偶共同目标，区分相同128维空间的表达/优化限制及源稳定性放大；保留同维POD。本轮完整覆盖的是边界输入，源残差仍只训练三个上半平面η；六个下半平面稳定节点只罚奇异值，不训练场逼近，因此不能称复谱区域已覆盖。

理论上对边界输出泛函q，$L^*z=C^*Hq$和Galerkin正交性给出$q^*HC(S-\widetilde S)g=(z-z_r)^*r$；RCP3的完整假设与证明在06的各运行固定快照中。该恒等式提示同时考虑原/对偶逼近，但不是方法必然优胜的证明；T6的简单根局部分析也不能直接用于重根，重根应按簇/轮廓研究。谱参数覆盖与目标变化需做各自控制的消融，而不是同时修改后归因。

若将本轮测试用于调参，转为开发集并另留新测试。整个轮廓的误差/稳定性仍需节点间界或可验证的区域证据。连续理论O1–O4和原文复杂材料/区域问题仍未完成。
"""
    (OUT/"stage4_report.md").write_text(report)
    paths=[OUT/f"stage4_{name}" for name in ("report.md","summary.json","aggregate.csv","per_seed.csv","direction_updates.csv",
        "training_curves.csv","paired_differences.csv","paired_summary.csv")]+[figures/"stage4_comparison.png",figures/"stage4_comparison.svg"]
    dump(OUT/"stage4_report_manifest.json",{str(p.relative_to(ROOT)):sha256(p) for p in paths})
    print(json.dumps({k:v for k,v in summary.items() if k not in ("aggregate","paired")},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
