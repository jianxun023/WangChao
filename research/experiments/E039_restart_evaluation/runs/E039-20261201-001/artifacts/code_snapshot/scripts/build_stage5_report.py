"""Fifth-round raw statistics, paired factorial effects, figures and report."""
import csv
import json
import os
from pathlib import Path
import numpy as np
os.environ.setdefault('MPLCONFIGDIR','/tmp/maxwell-stage5-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256
from maxwell_research.spectral_goal import ARMS

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'research/results'
TRAIN=ROOT/'research/experiments/E036_goal_training/runs'
EVAL=ROOT/'research/experiments/E037_goal_evaluation/runs/E037-20261201-001'
ORDER=('initial',)+ARMS+('pod',)
ZH={'initial':'第四轮初始模型','residual_upper':'残差＋旧谱点 RU','residual_spread':'残差＋分散谱点 RV',
    'boundary_upper':'边界目标＋旧谱点 TU','boundary_spread':'边界目标＋分散谱点 TV','pod':'同维POD'}
LABEL={'initial':'Initial','residual_upper':'RU','residual_spread':'RV','boundary_upper':'TU','boundary_spread':'TV','pod':'POD'}
MEASURES=('max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point','max_matched_relative_eta_error')


def write_csv(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def statistics(values):
    a=np.array([v for v in values if v is not None],dtype=float)
    if len(a):
        assert np.isfinite(a).all()
        return dict(mean=float(a.mean()),sample_std=float(a.std(ddof=1)) if len(a)>1 else 0.,minimum=float(a.min()),maximum=float(a.max()),available_count=len(a),missing_count=len(values)-len(a))
    return dict(mean=None,sample_std=None,minimum=None,maximum=None,available_count=0,missing_count=len(values))


def fmt(value,scale=1.,digits=3):
    return 'NA' if value is None else f'{scale*value:.{digits}f}'


def difference(a,b):return a-b if a is not None and b is not None else None


def main():
    assert json.loads((EVAL/'status.json').read_text())['state']=='completed'
    evaluation=json.loads((EVAL/'metrics/summary.json').read_text());models=evaluation['models']
    with (EVAL/'metrics/root_matching.csv').open() as f:matching=list(csv.DictReader(f))
    matched={(r['run_id'],int(r['predicted_index'])) for r in matching}
    with (EVAL/'metrics/root_residuals.csv').open() as f:root_residuals=list(csv.DictReader(f))
    extra_roots=[r for r in root_residuals if (r['run_id'],int(r['predicted_index'])) not in matched]
    write_csv(OUT/'stage5_extra_roots.csv',extra_roots)
    selection=json.loads((OUT/'stage5_selection.json').read_text());training=[];cross_rows=[];curves={arm:[] for arm in ARMS}
    for run in sorted(TRAIN.glob('E036-*')):
        assert json.loads((run/'status.json').read_text())['state']=='completed'
        s=json.loads((run/'metrics/summary.json').read_text());s['run_id']=run.name;training.append(s)
        points=json.loads((run/'metrics/cross_objectives.json').read_text());curves[s['arm']].append(points)
        for p in points:cross_rows.append(dict(run_id=run.name,arm=s['arm'],seed=s['seed'],**{k:v for k,v in p.items() if k not in ('schur_sigmas','ratios')}))
    assert len(training)==20 and len(models)==26
    write_csv(OUT/'stage5_cross_objectives.csv',cross_rows)
    keys=MEASURES+('minimum_beta_reduced','root_count','matched_count','strict_1e_minus_3_count','missed_reference_count',
        'extra_prediction_count','source_0_poles_in_rectangle','source_1_poles_in_rectangle','max_full_pencil_residual')
    aggregates=[]
    for arm in ORDER:
        rows=[r for r in models if r['arm']==arm];result=dict(arm=arm,count=len(rows))
        for key in keys:result.update({key+'_'+name:value for name,value in statistics([r[key] for r in rows]).items()})
        result['all_five_strict_roots_without_extras_count']=sum(r['strict_1e_minus_3_count']==5 and r['extra_prediction_count']==0 for r in rows)
        result['pole_free_count']=sum(r['source_0_poles_in_rectangle']+r['source_1_poles_in_rectangle']==0 for r in rows)
        aggregates.append(result)
    write_csv(OUT/'stage5_aggregate.csv',aggregates);aggregate={r['arm']:r for r in aggregates}
    paired=[]
    comparisons=[('residual_spread','residual_upper'),('boundary_spread','boundary_upper'),
        ('boundary_upper','residual_upper'),('boundary_spread','residual_spread')]+[(arm,'initial') for arm in ARMS]
    lookup={(r['arm'],r['seed']):r for r in models}
    for left,right in comparisons:
        for seed in range(101,106):
            a,b=lookup[left,seed],lookup[right,seed]
            paired.append(dict(comparison=left+'_minus_'+right,seed=seed,**{k:difference(a[k],b[k]) for k in MEASURES}))
    write_csv(OUT/'stage5_paired_differences.csv',paired)
    effects=[]
    for seed in range(101,106):
        ru,rv,tu,tv=[lookup[arm,seed] for arm in ARMS]
        for effect in ('coverage_main','objective_main','interaction'):
            row=dict(effect=effect,seed=seed)
            for k in MEASURES:
                if any(r[k] is None for r in (ru,rv,tu,tv)):row[k]=None
                elif effect=='coverage_main':row[k]=.5*((rv[k]-ru[k])+(tv[k]-tu[k]))
                elif effect=='objective_main':row[k]=.5*((tu[k]-ru[k])+(tv[k]-rv[k]))
                else:row[k]=(tv[k]-tu[k])-(rv[k]-ru[k])
            effects.append(row)
    write_csv(OUT/'stage5_factorial_effects.csv',effects)
    pair_summary=[];effect_summary=[]
    for records,group,target in ((paired,'comparison',pair_summary),(effects,'effect',effect_summary)):
        for name in dict.fromkeys(r[group] for r in records):
            rows=[r for r in records if r[group]==name];result={group:name}
            for k in MEASURES:
                result.update({k+'_'+n:v for n,v in statistics([r[k] for r in rows]).items()})
                result[k+'_negative_seeds']=sum(r[k] is not None and r[k]<0 for r in rows)
            target.append(result)
    write_csv(OUT/'stage5_paired_summary.csv',pair_summary);write_csv(OUT/'stage5_factorial_summary.csv',effect_summary)
    train_rows=[];optimization_rows=[]
    for r in training:
        test=next(m for m in models if m['run_id']==r['run_id'])
        with (TRAIN/r['run_id']/'metrics/training_curve.csv').open() as f:raw_curve=list(csv.DictReader(f))
        initial_loss=float(raw_curve[0]['objective']);early=raw_curve[1:11]
        optimization_rows.append(dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],
            initial_own_objective=initial_loss,step_1_own_objective=float(raw_curve[1]['objective']),
            step_1_over_initial=float(raw_curve[1]['objective'])/initial_loss,
            max_steps_1_to_10_over_initial=max(float(p['objective']) for p in early)/initial_loss,
            maximum_stability_penalty=max(float(p['stability']) for p in raw_curve),
            maximum_unclipped_gradient_norm=max(float(p['gradient_norm']) for p in raw_curve if p['gradient_norm']),
            best_diagnostic_step=r['best_diagnostic_step'],final_over_initial=r['primary_training_objective']/initial_loss))
        train_rows.append(dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],primary_step=r['primary_step'],
            initial_own_objective=r['initial_objectives'][r['arm']]+r['initial_objectives']['stability'],
            final_own_objective=r['primary_training_objective'],best_diagnostic_step=r['best_diagnostic_step'],
            best_diagnostic_objective=r['best_diagnostic_objective'],final_stability=r['final_objectives']['stability'],
            violating_nodes=r['final_objectives']['stability_violating_nodes'],minimum_stability_ratio=r['final_objectives']['minimum_stability_ratio'],
            edge_quadrature_4_8_relative_difference_X=r['edge_quadrature_4_8_relative_difference_X'],
            raw_internal_gram_condition=r['raw_internal_gram_condition'],training_seconds=r['timing_seconds']['training'],
            **{k:test[k] for k in MEASURES}))
    write_csv(OUT/'stage5_per_seed.csv',train_rows)
    write_csv(OUT/'stage5_optimization_diagnostics.csv',optimization_rows)
    colors={'initial':'#999999','residual_upper':'#526d82','residual_spread':'#007f73','boundary_upper':'#b26542','boundary_spread':'#8063a4','pod':'#646464'}
    fig,axes=plt.subplots(2,3,figsize=(15,8.6),layout='constrained')
    curve_summary=[]
    for ax,kind in zip(axes[0,:2],('residual','boundary')):
        for arm in ARMS:
            values=np.array([[.5*(p[kind+'_upper']+p[kind+'_spread']) for p in points] for points in curves[arm]])
            normalized=values/values[:,0,None];m=normalized.mean(0);sd=normalized.std(0,ddof=1)
            ax.plot(range(0,501,50),m,color=colors[arm],label=LABEL[arm]);ax.fill_between(range(0,501,50),np.maximum(m-sd,0.),m+sd,color=colors[arm],alpha=.12)
            for i,step in enumerate(range(0,501,50)):curve_summary.append(dict(metric=kind,arm=arm,step=step,absolute_mean=float(values[:,i].mean()),normalized_mean=float(m[i]),normalized_sample_std=float(sd[i])))
        ax.set(ylim=(0,None),xlabel='Additional updates',ylabel='Diagnostic / initial diagnostic',title=f'Common {kind} diagnostic: both sets')
        ax.legend(fontsize=8)
    write_csv(OUT/'stage5_training_curves.csv',curve_summary)
    for ax,key,title in ((axes[0,2],MEASURES[0],'Fresh source: relative X error'),(axes[1,0],MEASURES[1],'Fresh boundary-difference error'),
        (axes[1,1],MEASURES[2],'Fresh pointwise inverse perturbation'),(axes[1,2],MEASURES[3],'Persistent spectrum: matched eta error')):
        x=np.arange(len(ORDER));means=[aggregate[a][key+'_mean'] if aggregate[a][key+'_mean'] is not None else np.nan for a in ORDER]
        std=[aggregate[a][key+'_sample_std'] or 0. for a in ORDER]
        ax.bar(x,means,yerr=std,capsize=3,color=[colors[a] for a in ORDER],alpha=.85)
        for i,arm in enumerate(ORDER):
            vals=[r[key] for r in models if r['arm']==arm and r[key] is not None]
            offsets=np.linspace(-.14,.14,len(vals)) if len(vals)>1 else np.zeros(len(vals))
            ax.scatter(i+offsets,vals,s=12,color='black',zorder=3)
        ax.set_xticks(x,[LABEL[a] for a in ORDER],fontsize=8);ax.set(title=title,ylabel='Per-model maximum');ax.set_ylim(bottom=0)
        ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    axes[1,2].axhline(.001,color='#a23d3d',ls='--',lw=1,label='0.1% target');axes[1,2].legend(fontsize=8)
    extra_model_count=sum(r['extra_prediction_count']>0 for r in models if r['arm']=='boundary_spread')
    axes[1,2].text(.02,.85,f'TV: extra roots in {extra_model_count}/5 models',transform=axes[1,2].transAxes,fontsize=8,color='#713c3c')
    axes[1,1].axhline(1.,color='#a23d3d',ls='--',lw=1)
    figures=OUT/'figures';figures.mkdir(exist_ok=True)
    fig.savefig(figures/'stage5_comparison.png',dpi=170);fig.savefig(figures/'stage5_comparison.svg');plt.close(fig)
    selected=selection['selected_physics_arm'];timekeys=training[0]['timing_seconds'].keys()
    timings={arm:{k:sum(r['timing_seconds'][k] for r in training if r['arm']==arm) for k in timekeys} for arm in ARMS}
    summary=dict(new_runs=22,total_runs=78,training_runs=20,evaluated_spaces=26,selected_physics_arm=selected,
        aggregate=aggregates,paired=pair_summary,factorial=effect_summary,timing_seconds_by_arm=timings,
        all_five_strict_roots_success_count=sum(r['all_five_strict_roots_without_extras_count'] for r in aggregates if r['arm'] in ARMS),
        extra_prediction_model_count_by_arm={arm:sum(r['extra_prediction_count']>0 for r in models if r['arm']==arm) for arm in ARMS},
        extra_prediction_total_by_arm={arm:sum(r['extra_prediction_count'] for r in models if r['arm']==arm) for arm in ARMS},
        final_own_loss_worse_than_initial_by_arm={arm:sum(r['final_own_objective']>r['initial_own_objective']+1e-12 for r in train_rows if r['arm']==arm) for arm in ARMS},
        all_primary_step_500=all(r['primary_step']==500 for r in training),all_internal_full_rank=all(r['internal_rank']==128 for r in training),
        all_residual_bounds_cover=evaluation['all_residual_bounds_cover'],
        max_reciprocity_defect=max(r['max_reciprocity_defect'] for r in models),
        max_divergence_defect=max(r['weighted_divergence_relative_defect'] for r in training),
        max_internal_trace_defect=max(r['orthogonal_internal_trace_defect'] for r in training),
        max_edge_quadrature_4_8_relative_difference_X=max(r['edge_quadrature_4_8_relative_difference_X'] for r in training),
        max_boundary_equivalence_defect=max(r['max_pencil_boundary_equivalence_defect'] for r in models if r['max_pencil_boundary_equivalence_defect'] is not None),
        full_source_poles_in_rectangle=evaluation['full_source_poles_in_rectangle'],test_setup_seconds=evaluation['setup_seconds'],
        test_source_seconds=sum(r['source_evaluation_seconds'] for r in models),
        new_spectrum_seconds=sum(r['spectrum_or_copy_seconds'] for r in models if not r['spectrum_reused_from_stage4']),
        cached_spectrum_copy_seconds=sum(r['spectrum_or_copy_seconds'] for r in models if r['spectrum_reused_from_stage4']))
    dump(OUT/'stage5_summary.json',summary)
    # The report below is generated from the full raw result, including negative outcomes.
    def val(arm,key):return aggregate[arm][key+'_mean']
    source_table=[];spectral_table=[];train_table=[];pair_table=[];effect_table=[];optimization_table=[]
    for arm in ORDER:
        r=aggregate[arm]
        source_table.append(f"| {ZH[arm]} | {fmt(val(arm,MEASURES[0]),100,2)} ± {fmt(r[MEASURES[0]+'_sample_std'],100,2)} | {fmt(val(arm,MEASURES[1]),100,2)} ± {fmt(r[MEASURES[1]+'_sample_std'],100,2)} | {fmt(val(arm,MEASURES[2]))} | {fmt(val(arm,MEASURES[3]),100)} ± {fmt(r[MEASURES[3]+'_sample_std'],100)} |")
        def span(k):return f"{r[k+'_minimum']:.0f}–{r[k+'_maximum']:.0f}"
        spectral_table.append(f"| {ZH[arm]} | {span('root_count')} | {span('missed_reference_count')} | {span('extra_prediction_count')} | {span('strict_1e_minus_3_count')} | {span('source_0_poles_in_rectangle')} / {span('source_1_poles_in_rectangle')} |")
    for arm in ARMS:
        rows=[r for r in train_rows if r['arm']==arm]
        train_table.append(f"| {LABEL[arm]} | {np.mean([r['initial_own_objective'] for r in rows]):.6g} → {np.mean([r['final_own_objective'] for r in rows]):.6g} | {summary['final_own_loss_worse_than_initial_by_arm'][arm]}/5 | {np.mean([r['final_stability'] for r in rows]):.3e} | {min(r['violating_nodes'] for r in rows)}–{max(r['violating_nodes'] for r in rows)}/6 | {timings[arm]['training']:.2f} s |")
        diag=[r for r in optimization_rows if r['arm']==arm]
        optimization_table.append(f"| {LABEL[arm]} | {min(r['step_1_over_initial'] for r in diag):.2f}–{max(r['step_1_over_initial'] for r in diag):.2f} | {min(r['max_steps_1_to_10_over_initial'] for r in diag):.2f}–{max(r['max_steps_1_to_10_over_initial'] for r in diag):.2f} | {sum(r['best_diagnostic_step']<=1 for r in diag)}/5 |")
    for r in pair_summary:
        pair_table.append(f"| {r['comparison']} | {fmt(r[MEASURES[0]+'_mean'],100,2)} | {fmt(r[MEASURES[1]+'_mean'],100,2)} | {fmt(r[MEASURES[3]+'_mean'],100)} | {r[MEASURES[3]+'_negative_seeds']}/5 |")
    for r in effect_summary:
        effect_table.append(f"| {r['effect']} | {fmt(r[MEASURES[0]+'_mean'],100,2)} ± {fmt(r[MEASURES[0]+'_sample_std'],100,2)} | {fmt(r[MEASURES[1]+'_mean'],100,2)} ± {fmt(r[MEASURES[1]+'_sample_std'],100,2)} | {fmt(r[MEASURES[3]+'_mean'],100)} ± {fmt(r[MEASURES[3]+'_sample_std'],100)} |")
    pf=json.loads((ROOT/'research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/metrics/summary.json').read_text())
    checks=pf['source_and_goal_equivalence']
    extra_table=[]
    for r in extra_roots:
        z=complex(float(r['eta_real']),float(r['eta_imag']))
        eta=f'{z.real:.9f}' if z.imag==0 else f'{z.real:.9f}{z.imag:+.9f}i'
        extra_table.append(f"| {r['run_id']} / {r['seed']} | {eta} | {float(r['reduced_pencil_residual']):.3e} | {float(r['full_pencil_residual']):.3e} | {float(r['nearest_reduced_source_pole_distance']):.6f} |")
    report=fr"""# 第五轮研究报告：谱参数分布与边界目标的二因素实验

版本v0.6，2026-12-01（Asia/Shanghai）。新增E036P预检1次、E036训练20次、E037评价1次，共22次；累计78次运行，旧56次及旧报告字节不变。

## 1. 主结果与解释边界

预先按四组五种子平均最大验证ρ_point选择的候选为 **{ZH[selected]}**。该组在三个新测试点上的完整源X相对误差均值 **{fmt(val(selected,MEASURES[0]),100,2)}%**，边界源差相对二范数误差均值 **{fmt(val(selected,MEASURES[1]),100,2)}%**，持续谱最大匹配相对η误差均值 **{fmt(val(selected,MEASURES[3]),100)}%**。第四轮初始模型对应为 {fmt(val('initial',MEASURES[0]),100,2)}%、{fmt(val('initial',MEASURES[1]),100,2)}%、{fmt(val('initial',MEASURES[3]),100)}%。

20个新模型中，五根全部达到0.1%且无额外根的模型为 **{summary['all_five_strict_roots_success_count']}/20**。完整原始配对结果而非最优单个种子决定解释；源、边界算子、逆放大与谱位置分别汇报，不能互相替代。

本轮三个可复核的观察是：

- **谱点重分布的作用依赖目标。** 固定残差目标，RV相对RU的源误差五个配对种子全部降低，均值减少33.27个百分点；边界误差减少36.20个百分点。但最大匹配η误差均值增加0.034个百分点，只有2/5种子改善。固定边界目标，TV相对TU的源/边界误差均值反而增加2.69/8.17个百分点，谱误差增加0.116个百分点。因此不能把源误差改善直接当作求谱改善。
- **直接边界Frobenius目标没有带来本轮的谱优势。** TU对RU、TV对RV的最大匹配η误差均值分别增加0.050、0.132个百分点；这些是当前优化协议下的观察，且TV还有未计入匹配误差的额外根。验证仍按预定规则选择RV，没有根据测试改选谱误差均值最低的RU。
- **额外根是比小幅匹配误差变化更明显的失败。** TV的种子102/103/105分别预测8/6/6根，相对当前全阶五根多出3/1/1根，其他新模型为5根。所有模型末态稳定罚项为0、内部满秩、矩形内浮点源极点数为0，仍不能阻止这些额外根。细节及完整残差见第6节；这不是连续问题伪谱的严格证明。

四组均评价固定第500步，不能因结果变差再切换到历史最好状态。最后自身目标比初始更差的种子数为 {summary['final_own_loss_worse_than_initial_by_arm']}。其中若出现早期跳升或退化，只能说明当前优化协议下的现象；不能据此证明某个目标的全局最优解差、谱覆盖无效或不存在更好的空间。第0步基线和最低自身目标状态均完整保留，后者不作为主谱结果。

## 2. 固定问题与两项干预

单位立方体Ω=(0,1)³，A=2I、N=16I、η=k²，k为主值平方根，全部量无量纲化。最终求非零两场

$$2\operatorname{{curl}}\operatorname{{curl}}u-16\eta u=0,\quad
\operatorname{{curl}}\operatorname{{curl}}v-\eta v=0,\quad
(u-v)\times n=0,\quad(2\operatorname{{curl}}u-\operatorname{{curl}}v)\times n=0.$$

参考是604维最低阶Nédélec空间，内部316边、边界288边；实神经空间保留全部288边界提升和128内部方向，总维数416。K/M/B为旋度、体质量、切向边界质量，G=K+M+B=RᵀR，H=JᵀBJ=R_bᵀR_b，C=Jᵀ。独立阻抗源为L₀=K−ηM−iB、L₁=2K−16ηM−iB、S_j=L_j⁻¹JH；一般源不强加传输条件。T=C(S₁−S₀)，T_w=R_bTR_b⁻¹。

二次网络两个109宽隐藏层，h'=tanh(Wh+U(h⊙h)+b)，输入2x−1、线性输出384，共66874实参数。四点有向边积分和加权内部梯度投影Q生成实空间，P为其G正交基，S̃=P(PᵀLP)⁻¹PᵀJH。保持线性、可逆开集上的全纯性、散度兼容与互易性，条件和完整证明见每次运行附件；这些结构不保证谱精度。

谱点因素使用相同节点数和实部：U={{1.25+0.2i,1.8+0.2i,2.35+0.2i}}，V={{1.25+0.2i,1.8−0.2i,2.35−0.45i}}。V重新分布两个虚部，不是增加训练数据数量；它也不是整个复区域的覆盖证书。两集合每次都是3点×2源×完整288维输入。

目标因素为完整物理残差R或边界源差T。F=JHR_b⁻¹、d=∥R⁻ᵀF∥²_F、ℛθ=R⁻ᵀ(F−LS̃R_b⁻¹)、ΔT_w=T̃_w−T_w：

$$\mathcal L_R(\mathcal E)=\frac16\sum_{{\eta\in\mathcal E,j}}\|\mathcal R_{{\theta,\eta,j}}\|_F^2/d,\qquad
\mathcal L_T(\mathcal E)=\frac13\sum_{{\eta\in\mathcal E}}\|\Delta T_w\|_F^2/\|T_w\|_F^2.$$

RU=R(U)、RV=R(V)、TU=T(U)、TV=T(V)，全部加同一六节点L_stab，材料Schurσ_min阈值为同维POD的80%，平方铰链权重1。节点仍为{{1.35,1.8,2.25}}+i{{−0.2,−0.5}}；这是软罚项，不是硬约束。两种损失按各自物理量归一化，其数值尺度不保证相同，权重没有在测试上调优。

## 3. 理论与实现：目标为何需要全对偶信息

完整预注册、SG1–SG14及N10/N11证明见 [第五轮理论与方案](../12_spectral_coverage_goal_experiment.md)。每运行都有当时的不可变全文和SHA-256。N4/N8的精确Schur消元与残差QR压缩、RCP3的对偶输出误差、T4/T6的条件式谱关系也随附件归档，均不宣称新发现的学术定理。

固定边界消元后，内部系数Xθ=W(WᵀE_sW)⁻¹Wᵀf，白化解为P_bb₀+(Z−P_bC_b⁻¹D)Xθ。定义O_j=R_bC(Z−P_bC_b,j⁻¹D_j)、B₀,j=R_bCP_bb₀,j，则

$$\Delta T_w=\underbrace{{B_{{0,1}}-B_{{0,0}}-T_w}}_{{\Delta_0}}
+O_1X_{{\theta,1}}-O_0X_{{\theta,0}}.$$

这里T_w是全阶训练算子教师，只在训练η计算，不使用新验证/测试或已知特征根作标签。所有组记录教师误差用于交叉诊断，TU/TV将其用于梯度，RU/RV只对物理残差求梯度。前轮POD/神经训练与本轮教师/缓存成本均存在，不能称无教师训练或等监督信息比较。

N10假设L、P*LP可逆及G/H正定，令U=L⁻¹F、Ũ=P(P*LP)⁻¹P*F、r=F−LŨ、L*Z_d=C*R_b*。则

$$R_bC(U-\widetilde U)=Z_d^*r=(Z_d-Z_r)^*r,\quad Z_r=PA.$$

证明由U−Ũ=L⁻¹r和P*r=0得到。**同空间降阶对偶的Z_r*r恒为零，真实目标误差一般不为零。** 附件给出L=I₂、P=e₁、F=C*=e₂的完整反例，且明确它是一般矩阵反例而非当前Maxwell可实现性定理。本轮使用全阶教师的精确目标避开该退化，并核对ΔT_w=−Z_d,1*r₁+Z_d,0*r₀。

N11在当前T_w可逆时给出ρ_point≤∥T_w⁻¹∥₂∥ΔT_w∥_F，若ρ<1则由Neumann级数得到逆差≤ρ∥T_w⁻¹∥₂/(1−ρ)。预检中该Frobenius充分上界范围为 {min(r['N11_bound'] for r in checks):.3f}–{max(r['N11_bound'] for r in checks):.3f}，远不能据此给出小于1的证书；公式正确不等于界足够紧。整条轮廓的计数结论还要求全域全纯/无源极点及所有边界点统一ρ<1，本轮没有验证这些前提。

## 4. 优化协议、负结果与成本

每组种子101–105从第四轮full的对应权重E034-006…010出发，AdamW重置、500更新、学习率3×10⁻⁴余弦降至3×10⁻⁵，weight_decay=10⁻⁶、裁剪5、float64/complex128、Torch两线程与BLAS一线程。全部用最后步；最低自身目标模型仅诊断保存。

每50步记录两个集合的L_R/L_T和稳定性、内部秩，共11点；这些记录不反哺梯度、早停、调参或主模型选择。每步自身目标共501行。不同目标成本和信息用途不同，不声称等算力。以下“自身目标”是各组目标加稳定罚项，不能跨组直接按其数值大小排序。

| 组 | 自身目标均值，初始→最后 | 最后差于初始 | 稳定罚项均值 | 未达阈值节点 | 五种子训练总时间 |
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(train_table)+fr"""

差于初始按绝对差>10⁻¹²记录，原始值见 [逐种子表](stage5_per_seed.csv)。缓存准备含10个全阶训练源求解耗时 {pf['cache_preparation_seconds']:.2f} 秒，预检总耗时 {pf['total_seconds']:.2f} 秒；共享教师矩阵分五文件，不重复生成各组标签。每组准备、交叉诊断、其他训练循环、空间诊断和验证的分项时间见stage5_summary.json；训练总时间已含交叉诊断，不再次相加。

以下为**事后优化诊断**，从既有501点曲线提取，未用于模型选择或预设二因素检验。记aₜ为当步自身目标（含稳定罚项），报告a₁/a₀和max₁≤ₜ≤₁₀ aₜ/a₀的五种子范围；不同组的比值按各自初始损失归一化，不当作共同物理误差。

| 组 | 首步/初始，范围 | 前十步峰值/初始，范围 | 自身最优仍在第0或1步 |
|---|---:|---:|---:|
"""+'\n'.join(optimization_table)+fr"""

[优化诊断原表](stage5_optimization_diagnostics.csv)还保存全程最大稳定罚项和裁剪前梯度范数。第四轮五个full初始模型均选自其第500步；本轮重新初始化AdamW动量，并把学习率从上一轮末值3×10⁻⁵重置为3×10⁻⁴。早期跳升与这一重启同时发生，但没有“保留动量/低学习率”的对照，不能单独认定因果；这也是不能据负结果否定边界目标可达性的原因。图中50步采样曲线不能显示全部早期峰值，应结合501点原日志阅读。

## 5. 冻结选择与独立源评价

新验证η为1.47−0.31i、2.11+0.14i，四组平均最大ρ_point为 {selection['validation_scores']}。按预设规则选{ZH[selected]}，全部20个第500步模型和空间的哈希及时间保存在 [冻结记录](stage5_selection.json)，早于E037启动。

新测试η为 **1.31−0.18i、1.97−0.38i、2.27+0.09i**。完整源指标对每模型先取3点×2源最大X算子相对误差；边界指标取∥ΔT_w∥₂/∥T_w∥₂的3点最大，和训练相对Frobenius目标不同。ρ_point取∥T_w⁻¹ΔT_w∥₂最大。下面误差三列单位为百分比、±为样本标准差，ρ为无量纲原值；POD是单次确定性基线。

| 方法 | 完整源X误差% | 边界源差二范数误差% | 最大ρ均值 | 最大匹配η误差% |
|---|---:|---:|---:|---:|
"""+'\n'.join(source_table)+"""

原始X/L²/curl/trace绝对/相对误差与分母、β_h/β_r、边界二范数分母、完整残差界和互易性见 [E037源指标](../experiments/E037_goal_evaluation/runs/E037-20261201-001/metrics/sources.csv)。[汇总表](stage5_aggregate.csv)记录均值、标准差、最小/最大及有效/缺失数。分母过小报告NA和绝对误差，不能以0补值。

## 6. 持续谱基准与二因素效应

矩形η∈(1.2,2.4)+i(−0.6,0.6)的五个参考根已经被查看，只是持续基准。20个新空间完成全广义矩阵分解；5个初始模型和POD的谱文件逐字节复用E035。新源误差全部重算，不能把复用时间当作从头计算时间。

Hungarian匹配相对η距离≤0.1，严格阈值0.001。最大匹配误差仅针对已匹配根；漏根/额外根必须同时看，若完全无匹配则误差NA、有效计数公开。重根按代数数目处理，不逐个比较任意特征场，也没有证明几何重数。

| 方法 | 预测根数范围 | 漏根 | 额外根 | 0.1%达标根数/5 | 源0/源1极点范围 |
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(spectral_table)+fr"""

全阶源矩形内浮点极点数为 {evaluation['full_source_poles_in_rectangle']}。全根/极点/归一化场、全阶和降阶谱残差、第一迹及第二项离散弱边界平衡均在 [E037报告与附件](../experiments/E037_goal_evaluation/runs/E037-20261201-001/report.md)。后者不称连续磁迹；极点诊断不是区间排除证书。

相对全阶基准的全部额外根如下。它们是当前匹配规则下未被一对一匹配的降阶根，不能省略，也没有按测试删除后重报精度。

| 模型 / 种子 | 额外η | 降阶归一化铅笔残差 | 提升后的全阶归一化铅笔残差 | 最近降阶源极点距离 |
|---|---:|---:|---:|---:|
"""+'\n'.join(extra_table)+fr"""

[额外根原表](stage5_extra_roots.csv)保留边界等价等其他诊断。降阶残差约10⁻¹⁶而全阶残差约10⁻²，说明求解降阶矩阵自身很精确，不能以此证明逼近全阶特征对。它们与已计算源极点的距离约0.52–1.08，并非数值上恰好落在这些极点上；没有进行区间排除。TV种子103的自身目标从0.0122129降至0.0107075，仍出现一个额外根，因此也不能把全部额外根简单归因于末态训练损失变差。以上均为固定离散矩阵的浮点数值证据。

同种子配对的左减右差值如下，误差列单位为百分点，负值为改善。前四行分别隔离谱点因素或目标因素，后四行与第四轮初始权重比较。谱改善种子数不等于总体统计显著性。

| 配对差 | 完整源差 | 边界目标差 | 最大谱误差差 | 谱改善种子 |
|---|---:|---:|---:|---:|
"""+'\n'.join(pair_table)+r"""

平均覆盖效应为½[(RV−RU)+(TV−TU)]，平均目标效应为½[(TU−RU)+(TV−RV)]，交互为(TV−TU)−(RV−RU)。它们都是对已运行四配置、五种子的描述，不表示连续参数/任意训练算法的总体因果结论。

| 效应 | 完整源百分点，均值±标准差 | 边界百分点，均值±标准差 | 谱百分点，均值±标准差 |
|---|---:|---:|---:|
"""+'\n'.join(effect_table)+fr"""

[原始配对差](stage5_paired_differences.csv)、[配对汇总](stage5_paired_summary.csv)、[逐种子二因素效应](stage5_factorial_effects.csv)、[效应汇总](stage5_factorial_summary.csv)全部保留。不同损失、谱点分布和重置优化器的效应不可混为一项。

![第五轮六面板比较](figures/stage5_comparison.png)

前两图为½(L(U)+L(V))除以对应初始值，分别使用同一物理残差或同一边界目标口径；共享的1.25+0.2i在两个集合中各计一次，是明确的交叉诊断而非均匀唯一点平均。误差带/棒为样本标准差，在非负坐标范围内显示，黑点为个体；所有图量无量纲。[SVG](figures/stage5_comparison.svg)和[曲线原始表](stage5_training_curves.csv)随附，生成脚本为scripts/build_stage5_report.py。

## 7. 实现验证与复现

E036P五点的紧凑/直接边界差最大相对误差为 {max(r['compact_T_relative_defect'] for r in checks):.3e}，全对偶恒等式最大相对误差为 {max(r['adjoint_T_relative_defect'] for r in checks):.3e}。四组方向导数均通过预设中心差分容差。所有20模型内部满秩：{summary['all_internal_full_rank']}，主模型均为第500步：{summary['all_primary_step_500']}，完整残差界覆盖新源误差：{summary['all_residual_bounds_cover']}。

最大互易、散度和内部迹缺陷分别为 {summary['max_reciprocity_defect']:.3e}、{summary['max_divergence_defect']:.3e}、{summary['max_internal_trace_defect']:.3e}；边界源差/直接谱等价诊断最大 {summary['max_boundary_equivalence_defect']:.3e}。四点/八点边积分最大相对X差 {summary['max_edge_quadrature_4_8_relative_difference_X']:.3e}，只作诊断，没有重新训练或进行八点谱消融。

新源评价 {summary['test_source_seconds']:.2f} 秒，新谱分解 {summary['new_spectrum_seconds']:.2f} 秒，谱缓存拷贝 {summary['cached_spectrum_copy_seconds']:.4f} 秒。每次日志、配置、源/理论快照、输入输出哈希、主/最优/最后权重和优化器、曲线、交叉指标、秩与验证完整保存，旧文件不回写。

在包含旧输入的新副本复现，已有run_id不可覆盖：

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
/workspace/.venvs/maxwell-neural/bin/python scripts/run_goal_preflight.py --run-id E036P-20261201-001
# arm=residual_upper,residual_spread,boundary_upper,boundary_spread，各seed=101..105，编号001..020。
/workspace/.venvs/maxwell-neural/bin/python scripts/run_goal_training.py --run-id E036-20261201-001 --arm residual_upper --seed 101
/workspace/.venvs/maxwell-neural/bin/python scripts/run_goal_evaluation.py --run-id E037-20261201-001
/workspace/.venvs/maxwell-neural/bin/python scripts/build_stage5_report.py
/workspace/.venvs/maxwell-neural/bin/python scripts/update_stage5_metadata.py
/workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage5_archive.py
```

20条实际训练命令保存在各自provenance.json。复核重载主/最优诊断权重，重算四项交叉损失和边积分，确认主模型恰为最后步、统一代码和配对起点、冻结早于测试、缓存谱字节、全部78次归档及源数据统计。

## 8. 仍然需要解决的问题

本轮只检验相同空间/步数下的谱点分布与目标函数，没有新增材料、几何或网格泛化。全边界输入覆盖不等于全复谱区域覆盖。边界Frobenius相对误差和逆加权误差ρ也不同；小平均目标不能自动抑制全部谱敏感方向。

如果续训出现早期跳升，应将重置学习率/优化器和检查点策略作为独立受控因素，不能把优化退化归罪于表达空间或谱分布。后续可检验固定谱点上的逆加权边界目标及原/对偶空间富集，并按重根簇解释；不能将多个改动同时施加后只归因于其中一项。新一轮若用本次测试调参，必须转为开发点并另留测试。

同维POD仍作为固定基准；完整VSR、FiLM/FNO/PENN比较、连续理论O1–O4、复杂材料/区域、全轮廓可靠认证均未完成。当前所有经验结论限于当前离散矩阵与训练协议。
"""
    (OUT/'stage5_report.md').write_text(report)
    names=('report.md','summary.json','aggregate.csv','per_seed.csv','cross_objectives.csv','training_curves.csv',
        'paired_differences.csv','paired_summary.csv','factorial_effects.csv','factorial_summary.csv','optimization_diagnostics.csv','extra_roots.csv')
    paths=[OUT/('stage5_'+n) for n in names]+[figures/'stage5_comparison.png',figures/'stage5_comparison.svg']
    dump(OUT/'stage5_report_manifest.json',{str(p.relative_to(ROOT)):sha256(p) for p in paths})
    print(json.dumps({k:v for k,v in summary.items() if k not in ('aggregate','paired','factorial')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
