"""Sixth-round statistics and report from immutable raw restart experiments."""
import csv
import json
import os
from pathlib import Path
import numpy as np
os.environ['MPLCONFIGDIR']='/tmp/maxwell-stage6-matplotlib'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256
from maxwell_research import optimizer_restart as opt

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'research/results'
EVAL=ROOT/'research/experiments/E039_restart_evaluation/runs/E039-20261201-001'
ORDER=('initial',)+opt.ARMS+('pod',)
LABEL={'initial':'Initial','reset_high':'RH','reset_low':'RL','carry_high':'CH','carry_low':'CL','pod':'POD'}
ZH={'initial':'第四轮初始模型','reset_high':'清零＋高学习率 RH','reset_low':'清零＋低学习率 RL',
    'carry_high':'保留状态＋高学习率 CH','carry_low':'保留状态＋低学习率 CL','pod':'同维POD'}
MEASURES=('max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point','max_matched_relative_eta_error')


def read_csv(path):
    with path.open() as f:return list(csv.DictReader(f))


def write_csv(path,rows,fields=None):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields or list(rows[0]));writer.writeheader();writer.writerows(rows)


def stats(values):
    x=np.array([v for v in values if v is not None],dtype=float)
    assert np.isfinite(x).all()
    return dict(mean=float(x.mean()) if len(x) else None,sample_std=float(x.std(ddof=1)) if len(x)>1 else (0. if len(x) else None),
        minimum=float(x.min()) if len(x) else None,maximum=float(x.max()) if len(x) else None,available_count=len(x),missing_count=len(values)-len(x))


def fmt(value,scale=1.,digits=3):return 'NA' if value is None else f'{value*scale:.{digits}f}'


def difference(a,b):return a-b if a is not None and b is not None else None


def training_records():
    records=[];curves=[];checkpoints=[]
    for r in opt.candidate_records(ROOT):
        run=ROOT/r['run_path'];s=json.loads((run/'metrics/summary.json').read_text());raw=read_csv(run/'metrics/training_curve.csv')
        assert len(raw)==501
        initial=float(raw[0]['objective']);last=float(raw[-1]['objective'])
        records.append(dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],historical_training=r['historical_training'],primary_step=s['primary_step'],
            initial_objective=initial,final_objective=last,final_over_initial=last/initial,best_diagnostic_step=s['best_diagnostic_step'],best_diagnostic_objective=s['best_diagnostic_objective'],
            maximum_first_ten_over_initial=max(float(p['objective']) for p in raw[1:11])/initial,
            maximum_all_steps_over_initial=max(float(p['objective']) for p in raw)/initial,
            maximum_objective_step=int(max(raw,key=lambda p:float(p['objective']))['step']),
            objective_increase_count=sum(float(b['objective'])>float(a['objective'])+1e-12 for a,b in zip(raw,raw[1:])),
            final_stability=float(raw[-1]['stability']),internal_rank=s['internal_rank'],
            weighted_divergence_relative_defect=s['weighted_divergence_relative_defect'],orthogonal_internal_trace_defect=s['orthogonal_internal_trace_defect'],
            edge_quadrature_4_8_relative_difference_X=s['edge_quadrature_4_8_relative_difference_X'],training_seconds=s['timing_seconds']['training']))
        for p in raw:
            row=dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],historical_training=r['historical_training'],step=int(p['step']),
                objective=float(p['objective']),residual=float(p['primary_loss'] if r['historical_training'] else p['residual']),stability=float(p['stability']))
            for key in ('learning_rate','gradient_norm','clip_scale','parameter_update_norm','relative_parameter_update','gradient_dot_direction','seconds'):
                row[key]=float(p[key]) if p.get(key) else None
            curves.append(row)
        if r['historical_training']:
            for p in json.loads((run/'metrics/cross_objectives.json').read_text()):
                checkpoints.append(dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],step=p['step'],objective=p['residual_upper']+p['stability'],
                    stability=p['stability'],minimum_stability_ratio=p['minimum_stability_ratio'],stability_violating_nodes=p['stability_violating_nodes']))
        else:
            for p in json.loads((run/'metrics/checkpoints.json').read_text()):
                checkpoints.append(dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],**{k:p[k] for k in ('step','objective','stability','minimum_stability_ratio','stability_violating_nodes')}))
    return records,curves,checkpoints


def main():
    assert json.loads((EVAL/'status.json').read_text())['state']=='completed'
    evaluation=json.loads((EVAL/'metrics/summary.json').read_text());models=evaluation['models']
    selection=json.loads((OUT/'stage6_selection.json').read_text());training,curves,checkpoints=training_records()
    lookup={(r['arm'],r['seed']):r for r in models};aggregates=[]
    keys=MEASURES+('minimum_beta_reduced','root_count','matched_count','strict_1e_minus_3_count','missed_reference_count','extra_prediction_count',
        'source_0_poles_in_rectangle','source_1_poles_in_rectangle','max_full_pencil_residual')
    for arm in ORDER:
        rows=[r for r in models if r['arm']==arm];a=dict(arm=arm,count=len(rows))
        for k in keys:a.update({k+'_'+n:v for n,v in stats([r[k] for r in rows]).items()})
        a.update(all_five_strict_roots_without_extras_count=sum(r['strict_1e_minus_3_count']==5 and r['extra_prediction_count']==0 for r in rows),
            extra_prediction_model_count=sum(r['extra_prediction_count']>0 for r in rows),pole_free_count=sum(r['source_0_poles_in_rectangle']+r['source_1_poles_in_rectangle']==0 for r in rows))
        aggregates.append(a)
    paired=[]
    comparisons=[('reset_low','reset_high'),('carry_low','carry_high'),('carry_high','reset_high'),('carry_low','reset_low')]+[(a,'initial') for a in opt.ARMS]
    for left,right in comparisons:
        for seed in range(101,106):paired.append(dict(comparison=left+'_minus_'+right,seed=seed,
            **{k:difference(lookup[left,seed][k],lookup[right,seed][k]) for k in MEASURES}))
    effects=[]
    for seed in range(101,106):
        rh,rl,ch,cl=[lookup[a,seed] for a in opt.ARMS]
        for effect in ('learning_rate_main','optimizer_state_main','interaction'):
            row=dict(effect=effect,seed=seed)
            for k in MEASURES:
                if any(r[k] is None for r in (rh,rl,ch,cl)):row[k]=None
                elif effect=='learning_rate_main':row[k]=.5*((rl[k]-rh[k])+(cl[k]-ch[k]))
                elif effect=='optimizer_state_main':row[k]=.5*((ch[k]-rh[k])+(cl[k]-rl[k]))
                else:row[k]=(cl[k]-ch[k])-(rl[k]-rh[k])
            effects.append(row)
    paired_summary=[];effect_summary=[]
    for rows,group,target in ((paired,'comparison',paired_summary),(effects,'effect',effect_summary)):
        for name in dict.fromkeys(r[group] for r in rows):
            subset=[r for r in rows if r[group]==name];record={group:name}
            for k in MEASURES:
                record.update({k+'_'+n:v for n,v in stats([r[k] for r in subset]).items()})
                record[k+'_negative_seeds']=sum(r[k] is not None and r[k]<0 for r in subset)
            target.append(record)
    roots=read_csv(EVAL/'metrics/root_residuals.csv');matching=read_csv(EVAL/'metrics/root_matching.csv')
    matched={(r['run_id'],int(r['predicted_index'])) for r in matching}
    extras=[r for r in roots if (r['run_id'],int(r['predicted_index'])) not in matched]
    per_seed=[{**r,**{k:lookup[r['arm'],r['seed']][k] for k in MEASURES},
        'extra_prediction_count':lookup[r['arm'],r['seed']]['extra_prediction_count']} for r in training]
    for name,rows in [('aggregate',aggregates),('per_seed',per_seed),('training_curves',curves),('checkpoints',checkpoints),
        ('paired_differences',paired),('paired_summary',paired_summary),('factorial_effects',effects),('factorial_summary',effect_summary)]:write_csv(OUT/f'stage6_{name}.csv',rows)
    write_csv(OUT/'stage6_extra_roots.csv',extras,list(roots[0]))
    preflight=json.loads((ROOT/'research/experiments/E038P_restart_preflight/runs/E038P-20261201-001/metrics/summary.json').read_text())
    write_csv(OUT/'stage6_first_steps.csv',preflight['one_step_checks'])
    aggregate={r['arm']:r for r in aggregates};selected=selection['selected_arm']
    colors={'initial':'#999999','reset_high':'#526d82','reset_low':'#007f73','carry_high':'#b26542','carry_low':'#8063a4','pod':'#646464'}
    fig,axes=plt.subplots(2,3,figsize=(15,8.6),layout='constrained')
    for arm in opt.ARMS:
        values=np.array([[r['objective'] for r in curves if r['arm']==arm and r['seed']==seed] for seed in range(101,106)])
        normalized=values/values[:,0,None]
        for values_seed in normalized:axes[0,0].plot(range(501),values_seed,color=colors[arm],alpha=.18,lw=.7)
        axes[0,0].plot(range(501),normalized.mean(0),color=colors[arm],label=LABEL[arm],lw=1.8)
    axes[0,0].set(yscale='log',xlabel='Additional updates',ylabel='Common objective / initial',title='Same physical objective; mean and seeds');axes[0,0].legend(fontsize=8)
    ax=axes[0,1]
    for i,arm in enumerate(opt.ARMS):
        vals=[r['parameter_update_norm'] for r in preflight['one_step_checks'] if r['arm']==arm]
        ax.bar(i,np.mean(vals),yerr=np.std(vals,ddof=1),capsize=3,color=colors[arm],alpha=.85);ax.scatter(i+np.linspace(-.14,.14,5),vals,color='black',s=12,zorder=3)
    ax.set_xticks(range(4),[LABEL[a] for a in opt.ARMS]);ax.set(yscale='log',ylabel='Parameter update norm',title='First update: paired starting weights')
    for ax,key,title in ((axes[0,2],MEASURES[0],'Fresh source: relative X error'),(axes[1,0],MEASURES[1],'Fresh boundary-difference error'),
        (axes[1,1],MEASURES[2],'Fresh pointwise inverse perturbation'),(axes[1,2],MEASURES[3],'Persistent spectrum: matched eta error')):
        for i,arm in enumerate(ORDER):
            vals=[r[key] for r in models if r['arm']==arm and r[key] is not None]
            if vals:
                ax.bar(i,np.mean(vals),yerr=np.std(vals,ddof=1) if len(vals)>1 else 0.,capsize=3,color=colors[arm],alpha=.85)
                offsets=np.linspace(-.14,.14,len(vals)) if len(vals)>1 else np.zeros(1);ax.scatter(i+offsets,vals,color='black',s=12,zorder=3)
        ax.set_xticks(range(6),[LABEL[a] for a in ORDER],fontsize=8);ax.set(title=title,ylabel='Per-model maximum',ylim=(0,None));ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    axes[1,1].axhline(1.,color='#a23d3d',ls='--',lw=1)
    axes[1,2].axhline(.001,color='#a23d3d',ls='--',lw=1,label='0.1% target');axes[1,2].legend(fontsize=8)
    extra_models=sum(r['extra_prediction_count']>0 for r in models if r['arm'] in opt.ARMS)
    axes[1,2].text(.02,.85,f'Extra roots: {extra_models}/20 candidates',transform=axes[1,2].transAxes,fontsize=8,color='#713c3c')
    figures=OUT/'figures';figures.mkdir(exist_ok=True);fig.savefig(figures/'stage6_comparison.png',dpi=170);fig.savefig(figures/'stage6_comparison.svg');plt.close(fig)
    summary=dict(new_runs=18,total_runs=96,new_training_runs=15,reused_training_models=5,evaluated_spaces=26,selected_arm=selected,
        aggregate=aggregates,paired=paired_summary,factorial=effect_summary,
        final_own_loss_worse_than_initial_by_arm={arm:sum(r['final_objective']>r['initial_objective']+1e-12 for r in training if r['arm']==arm) for arm in opt.ARMS},
        all_five_strict_roots_success_count=sum(r['all_five_strict_roots_without_extras_count'] for r in aggregates if r['arm'] in opt.ARMS),
        extra_prediction_models=extra_models,extra_prediction_roots=len(extras),all_internal_full_rank=all(r['internal_rank']==128 for r in training),
        all_primary_step_500=all(r['primary_step']==500 for r in training),all_residual_bounds_cover=evaluation['all_residual_bounds_cover'],
        max_reciprocity_defect=max(r['max_reciprocity_defect'] for r in models),max_divergence_defect=max(r['weighted_divergence_relative_defect'] for r in training),
        max_internal_trace_defect=max(r['orthogonal_internal_trace_defect'] for r in training),max_edge_quadrature_4_8_difference=max(r['edge_quadrature_4_8_relative_difference_X'] for r in training),
        training_seconds_by_arm={a:sum(r['training_seconds'] for r in training if r['arm']==a) for a in opt.ARMS},
        preflight_seconds=preflight['total_seconds'],validation_seconds=sum(r['seconds'] for r in selection['models']),
        test_source_seconds=sum(r['source_evaluation_seconds'] for r in models),new_spectrum_seconds=sum(r['spectrum_or_copy_seconds'] for r in models if not r['spectrum_reused_from_stage5']),
        cached_spectrum_copy_seconds=sum(r['spectrum_or_copy_seconds'] for r in models if r['spectrum_reused_from_stage5']),full_source_poles_in_rectangle=evaluation['full_source_poles_in_rectangle'])
    dump(OUT/'stage6_summary.json',summary)
    def value(arm,key):return aggregate[arm][key+'_mean']
    initial_eta_worse={a:sum(lookup[a,seed][MEASURES[3]] is not None and lookup['initial',seed][MEASURES[3]] is not None and
        lookup[a,seed][MEASURES[3]]>lookup['initial',seed][MEASURES[3]] for seed in range(101,106)) for a in opt.ARMS}
    table=[];spectral=[];train_table=[];pairs_table=[];effects_table=[]
    for arm in ORDER:
        r=aggregate[arm]
        table.append(f"| {ZH[arm]} | {fmt(value(arm,MEASURES[0]),100,2)} ± {fmt(r[MEASURES[0]+'_sample_std'],100,2)} | {fmt(value(arm,MEASURES[1]),100,2)} ± {fmt(r[MEASURES[1]+'_sample_std'],100,2)} | {fmt(value(arm,MEASURES[2]))} | {fmt(value(arm,MEASURES[3]),100)} ± {fmt(r[MEASURES[3]+'_sample_std'],100)} |")
        def span(k):return f"{r[k+'_minimum']:.0f}–{r[k+'_maximum']:.0f}"
        spectral.append(f"| {ZH[arm]} | {span('root_count')} | {span('missed_reference_count')} | {span('extra_prediction_count')} | {span('strict_1e_minus_3_count')} | {span('source_0_poles_in_rectangle')}/{span('source_1_poles_in_rectangle')} |")
    for arm in opt.ARMS:
        rows=[r for r in training if r['arm']==arm]
        train_table.append(f"| {LABEL[arm]} | {np.mean([r['initial_objective'] for r in rows]):.6g} → {np.mean([r['final_objective'] for r in rows]):.6g} | {summary['final_own_loss_worse_than_initial_by_arm'][arm]}/5 | {min(r['maximum_first_ten_over_initial'] for r in rows):.2f}–{max(r['maximum_first_ten_over_initial'] for r in rows):.2f} | {np.mean([r['final_stability'] for r in rows]):.3e} | {summary['training_seconds_by_arm'][arm]:.2f} |")
    for r in paired_summary:pairs_table.append(f"| {r['comparison']} | {fmt(r[MEASURES[0]+'_mean'],100,2)} | {fmt(r[MEASURES[1]+'_mean'],100,2)} | {fmt(r[MEASURES[3]+'_mean'],100)} | {r[MEASURES[3]+'_negative_seeds']}/5 |")
    for r in effect_summary:effects_table.append(f"| {r['effect']} | {fmt(r[MEASURES[0]+'_mean'],100,2)} ± {fmt(r[MEASURES[0]+'_sample_std'],100,2)} | {fmt(r[MEASURES[1]+'_mean'],100,2)} ± {fmt(r[MEASURES[1]+'_sample_std'],100,2)} | {fmt(r[MEASURES[3]+'_mean'],100)} ± {fmt(r[MEASURES[3]+'_sample_std'],100)} |")
    report=fr'''# 第六轮研究报告：优化器状态与学习率幅度

版本v0.7，2026-12-01（Asia/Shanghai）。新增E038P预检1次、E038训练15次、E038V验证1次、E039测试1次，共18次；累计96次。20候选包含5个历史RH对照，最终统一评价26空间；前78次运行及前五轮报告不变。

## 1. 主要结果与回答范围

预设验证规则选择 **{ZH[selected]}**。其三个新源点最大X算子相对误差的五种子均值为 **{fmt(value(selected,MEASURES[0]),100,2)}%**，边界相对二范数误差 **{fmt(value(selected,MEASURES[1]),100,2)}%**，已知持续谱的最大匹配η误差 **{fmt(value(selected,MEASURES[3]),100)}%**。同点重新评价的第四轮初始模型对应为 {fmt(value('initial',MEASURES[0]),100,2)}%、{fmt(value('initial',MEASURES[1]),100,2)}%、{fmt(value('initial',MEASURES[3]),100)}%。全部20候选中“五根全部≤0.1%且无额外根”为 **{summary['all_five_strict_roots_success_count']}/20**，有额外根的候选为 **{extra_models}/20**。

这次固定物理残差、谱点、空间和初始权重，仅改变完整AdamW状态与学习率曲线幅度。低学习率同时改变首步和后续500步幅度；保留状态同时保留两阶矩及偏差修正计数，不能把结果单独归因于一个动量数组。RH是已知历史结果，三组新增模型的比较为本轮冻结协议；不把整个实验称为完全盲测。逆加权边界目标本轮尚未训练。

本轮回答了三个具体问题：

- **降低学习率幅度能缓解当前训练退化。** 两个低学习率组共10个模型的末态共同目标均低于初始；RH有3/5、CH有5/5个变差。降低学习率时，reset和carry两种状态下的五个配对源误差均下降。保留状态本身没有这种作用：CH全部退化，CL也比RL的五个配对源误差都大。该判断限于当前两个幅度及500步预算。
- **改善训练和源误差仍不保证改善特征值。** RL相对初始的源误差均值减少{100*(value('initial',MEASURES[0])-value('reset_low',MEASURES[0])):.3f}个百分点，但最大匹配η误差增加{100*(value('reset_low',MEASURES[3])-value('initial',MEASURES[3])):.3f}个百分点，{initial_eta_worse['reset_low']}/5种子都变差。CL也有{initial_eta_worse['carry_low']}/5种子的最大匹配η误差略变差。两组都没有末态损失退化或额外根，因而不能再仅以“训练没有下降”解释这项指标未改善。
- **用于下一轮的优化协议与本轮谱误差最小的组是不同选择问题。** 验证按预设规则选RL；RH的平均匹配谱误差更小，但源误差大且有训练退化。没有根据已知谱测试改选RH或最优诊断状态。本轮支持在固定RL协议下继续独立比较目标，不证明逆加权目标必然有效，也不从这组残差实验直接归因第五轮TV的额外根。

## 2. 完整模型、固定目标与理论

完整预注册及OR1–OR11、N12/N13假设/结论/证明见 [理论与方案](../13_optimizer_restart_experiment.md)。每次新运行都有当时的不可变全文附件及SHA-256，N1–N11和源/谱指标的全部证明与定义亦随附。

Ω=(0,1)³，A=2I、N=16I、η=k²取主值平方根。求2curl curl u−16ηu=0、curl curl v−ηv=0，边界(u−v)×n=0、(2curl u−curl v)×n=0。独立源L₀=K−ηM−iB、L₁=2K−16ηM−iB，不对一般源强加传输条件。固定604维Nédélec参考、316内部边、288边界边、27内部梯度；G=K+M+B=RᵀR、H=JᵀBJ=R_bᵀR_b、C=Jᵀ。T=C(S₁−S₀)、S_j=L_j⁻¹JH、T_w=R_bTR_b⁻¹。

网络h'=tanh(Wh+U(h⊙h)+b)，两个109宽隐藏层、66874实参数，四点Gauss有向边积分和内部梯度投影Q，128内部方向及全部288边界提升，总维数416。源S̃=P(PᵀLP)⁻¹PᵀJH。固定U={{1.25+0.2i,1.8+0.2i,2.35+0.2i}}、两源、完整288边界输入，F=JHR_b⁻¹、d=∥R⁻ᵀF∥²_F：

$$J(\theta)=\frac16\sum_{{\eta\in U,j}}\|R^{{-T}}(F-L_j\widetilde S_jR_b^{{-1}})\|_F^2/d
+\frac16\sum_{{\ell=1}}^6[1-\sigma_{{min}}(W_\theta^TE_{{s,\ell}}W_\theta)/\tau_\ell]_+^2.$$

稳定性节点{{1.35,1.8,2.25}}+i{{−0.2,−0.5}}、τ为同维POD材料源Schur最小奇异值的80%。精确Schur消元和残差QR余项按N4/N8保留。训练复用第五轮缓存，没有新教师求解；历史POD、教师、初始模型与先前训练成本仍存在。软罚项和结构保持不能替代源稳定性、全轮廓或连续谱认证。

N12令q=γg、γ=min(1,5/(∥g∥₂+10⁻⁶))，β₁=.9、β₂=.999、ε=10⁻⁸、λ=10⁻⁶。t=t₀+1，m⁺=β₁m+(1−β₁)q，v⁺=β₂v+(1−β₂)q²，p=[m⁺/(1−β₁ᵗ)]/[√(v⁺/(1−β₂ᵗ))+ε]，θ⁺=(1−αλ)θ−αp。重置状态时约分得p_i=q_i/(|q_i|+ε)，所以裁剪小梯度仍可产生近似符号向量的更新。一般一维反例J=θ²/2、λ=0、未激活裁剪时，损失比为[1−α/(θ+ε)]²，α>2(θ+ε)即增长。这是一般算法反例，不是当前Maxwell可实现性定理。

N13假设整个更新线段上∇J为L-Lipschitz，令d=λθ+p，则沿线积分并用Cauchy–Schwarz得到

$$J(\theta-\alpha d)\le J(\theta)-\alpha\nabla J(\theta)^Td+
\tfrac L2\alpha^2\|d\|^2.$$

gᵀd>0且α<2gᵀd/(L∥d∥²)时严格下降。本轮未可靠核验L、整段可逆区域或重复奇异值处的光滑性，所以只记录方向与实际损失，不使用这条充分条件给出训练收敛证书。两条结果均为标准有限维代数/条件式推导，不宣称原创。

## 3. 二因素协议、初始状态和成本

五种子101–105从第四轮E034-006…010的第500步权重出发。RH清零状态、高学习率3×10⁻⁴余弦降至3×10⁻⁵，复用第五轮E036-001…005；RL清零、整条曲线缩小十倍；CH保留完整m/v/step500、高学习率；CL保留完整状态、低学习率3×10⁻⁵→3×10⁻⁶。额外500次更新，reset计数最终500、carry最终1000；权重起点相同。均为AdamW、weight_decay=10⁻⁶、梯度裁剪5、float64/complex128、Torch两线程、BLAS一线程。

主模型全部最后500步，自身最低目标模型只作诊断。没有用新验证或谱标签选择训练检查点。501点曲线、11次秩/稳定性、优化器、最终与诊断最优权重全部归档。RH已有日志不包含参数方向指标，表中缺项不补造；E038P对四组重新核验第一步。

| 组 | 共同目标均值，初始→最后 | 最后差于初始 | 前十步峰值/初始范围 | 最后稳定罚项均值 | 五种子训练时间s |
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(train_table)+fr'''

差于初始按差>10⁻¹²；“前十步峰值/初始”为既有曲线的事后描述，不参与模型选择。逐种子表另列全程峰值、峰值步数和相邻两步目标增长次数（差>10⁻¹²），避免漏掉中后期退化。RH时间是第五轮实际历史训练时间，新三组为本轮实际训练时间；不能把复用RH计作零训练，也不声称墙钟环境严格一致。全部 [逐种子记录](stage6_per_seed.csv)、[501点完整曲线](stage6_training_curves.csv)、[检查点](stage6_checkpoints.csv)保留。

E038P耗时{summary['preflight_seconds']:.2f}s，手工与Torch一步参数最大差{max(r['manual_parameter_max_absolute_error'] for r in preflight['one_step_checks']):.3e}；历史RH首步损失最大差{max(r['historical_first_step_loss_error'] for r in preflight['one_step_checks'] if r['arm']=='reset_high'):.3e}。N12标量反例实际损失比{preflight['quadratic_counterexample']['loss_ratio']:.6f}>1，全部五种子×四组的梯度/增量及 [首步指标](stage6_first_steps.csv)保存。单步不作为候选。

## 4. 冻结验证和新源结果

E038V统一新验证η=1.39−0.27i、2.19+0.17i。四组平均最大ρ_point为 {selection['validation_scores']}，按预注册选择{ZH[selected]}。模型和空间哈希、完整验证输出哈希、冻结时间见 [选择记录](stage6_selection.json)，冻结早于E039启动。

新测试η=1.29−0.23i、1.88−0.41i、2.32+0.11i。源指标是每模型3点×2源的最大X算子相对误差；边界指标是3点最大∥ΔT_w∥₂/∥T_w∥₂；ρ为最大∥T_w⁻¹ΔT_w∥₂。误差列为百分比，±为五种子样本标准差；POD单一确定性模型不具备种子变异。

| 方法 | 源X误差% | 边界误差% | 最大ρ均值 | 最大匹配η误差% |
|---|---:|---:|---:|---:|
'''+ '\n'.join(table)+fr'''

[完整源指标](../experiments/E039_restart_evaluation/runs/E039-20261201-001/metrics/sources.csv)包含绝对/相对X、L²、curl、trace、分母、β_h/β_r、完整残差界及互易。分母过小保留null和绝对量，不填0。[汇总表](stage6_aggregate.csv)包含均值/标准差/范围及有效、缺失数。五种子均值ρ<1不意味着所有种子或整条轮廓满足ρ<1。

## 5. 持续谱与二因素配对效应

五个参考根是已知持续基准，矩形为(1.2,2.4)+i(−0.6,0.6)，不是盲测。15个新空间重新分解，RH五个、初始五个、POD共11个谱文件逐字节复用E037，所有新源量重算。Hungarian相对η匹配阈值0.1，严格阈值0.001，重根按代数数目处理。匹配误差仅覆盖已匹配根，必须结合额外/漏根。

| 方法 | 预测根数范围 | 漏根范围 | 额外根范围 | 0.1%达标根数/5 | 源0/源1极点范围 |
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(spectral)+fr'''

当前全阶源矩形内浮点极点数为{summary['full_source_poles_in_rectangle']}，额外预测根共{len(extras)}个，全部保留在 [额外根表](stage6_extra_roots.csv)（若无额外根，仍保留列头）。所有谱、源极点、场、全阶/降阶归一化铅笔残差、第一迹和第二项离散弱边界平衡见 [E039报告](../experiments/E039_restart_evaluation/runs/E039-20261201-001/report.md)。后者不称连续磁迹，浮点无极点不称区间排除。

同种子左减右差值如下，误差单位为百分点，负差为改善；前四行分别隔离学习率幅度或优化器状态，后四行比较初始权重。

| 配对差 | 源差 | 边界差 | 谱差 | 谱改善种子 |
|---|---:|---:|---:|---:|
'''+ '\n'.join(pairs_table)+r'''

平均学习率效应½[(RL−RH)+(CL−CH)]；平均状态效应½[(CH−RH)+(CL−RL)]；交互(CL−CH)−(RL−RH)。它们描述当前四协议和五种子，不能据此声称总体显著性、全局最优或其他目标的结果。

| 效应 | 源百分点，均值±标准差 | 边界百分点，均值±标准差 | 谱百分点，均值±标准差 |
|---|---:|---:|---:|
'''+ '\n'.join(effects_table)+fr'''

[逐种子配对差](stage6_paired_differences.csv)、[配对汇总](stage6_paired_summary.csv)、[逐种子二因素效应](stage6_factorial_effects.csv)、[效应汇总](stage6_factorial_summary.csv)均保存。完整平均主效应不能代替不同状态/学习率条件下的简单效应。

![第六轮比较](figures/stage6_comparison.png)

左上粗线为共同目标/各自初始值的算术均值、细线为各个种子，纵轴对数；其余图误差棒为样本标准差、黑点为个体，非负坐标范围内显示。首步图使用20个预检结果；全部图量无量纲。[SVG](figures/stage6_comparison.svg)及原始CSV保留，生成脚本scripts/build_stage6_report.py。

## 6. 实现验证、复现与下一步

全部候选内部满秩：{summary['all_internal_full_rank']}；主模型固定500步：{summary['all_primary_step_500']}；全部完整残差界覆盖新源误差：{summary['all_residual_bounds_cover']}。最大互易、散度、内部迹缺陷分别{summary['max_reciprocity_defect']:.3e}、{summary['max_divergence_defect']:.3e}、{summary['max_internal_trace_defect']:.3e}。四点/八点边积分最大相对X差{summary['max_edge_quadrature_4_8_difference']:.3e}，只作诊断，未重训或实施八点谱消融。

统一验证模型评价{summary['validation_seconds']:.2f}s，新源测试{summary['test_source_seconds']:.2f}s，15次新谱分解{summary['new_spectrum_seconds']:.2f}s，11个谱文件拷贝{summary['cached_spectrum_copy_seconds']:.4f}s。共享准备时间在原始运行中单列。归档复核包括96次哈希、15新模型/诊断最优损失重载、完整优化器初始/最终计数、五种子配对起点、RH不变、冻结先于测试、11个谱缓存字节和全部统计。

在仅保留前五轮输入的全新副本中复现；已有run_id不可覆盖：

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
/workspace/.venvs/maxwell-neural/bin/python scripts/run_restart_preflight.py --run-id E038P-20261201-001
# reset_low、carry_high、carry_low，各seed=101..105，编号001..015；实际命令见每次provenance.json。
/workspace/.venvs/maxwell-neural/bin/python scripts/run_restart_training.py --run-id E038-20261201-001 --arm reset_low --seed 101
/workspace/.venvs/maxwell-neural/bin/python scripts/run_restart_validation.py --run-id E038V-20261201-001
/workspace/.venvs/maxwell-neural/bin/python scripts/run_restart_evaluation.py --run-id E039-20261201-001
/workspace/.venvs/maxwell-neural/bin/python scripts/build_stage6_report.py
/workspace/.venvs/maxwell-neural/bin/python scripts/update_stage6_metadata.py
/workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage6_archive.py
```

本轮只隔离当前残差目标下的重启协议。后续逆加权边界目标需要在明确固定的优化协议下与相同信息预算的边界Frobenius目标比较，并保留初始、额外根和所有失败。不可据本轮结果直接把第五轮TV的额外根全部归因于优化器。若使用本次测试调参，须改作开发点并另留新测试。连续理论O1–O4、全轮廓可靠认证、网格/材料泛化、完整VSR及FiLM/FNO/PENN比较均未完成。
'''
    (OUT/'stage6_report.md').write_text(report)
    names=('report.md','summary.json','aggregate.csv','per_seed.csv','training_curves.csv','checkpoints.csv','paired_differences.csv',
        'paired_summary.csv','factorial_effects.csv','factorial_summary.csv','extra_roots.csv','first_steps.csv')
    paths=[OUT/('stage6_'+n) for n in names]+[figures/'stage6_comparison.png',figures/'stage6_comparison.svg']
    dump(OUT/'stage6_report_manifest.json',{str(p.relative_to(ROOT)):sha256(p) for p in paths})
    print(json.dumps({k:v for k,v in summary.items() if k not in ('aggregate','paired','factorial')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
