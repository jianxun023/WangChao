"""Write a readable seventh-round report from archived data; never retrain."""
import csv,json,os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
os.environ['MPLCONFIGDIR']='/tmp/maxwell-stage7-matplotlib'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256
from maxwell_research import inverse_goal as opt

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'research/results'
EVAL=ROOT/'research/experiments/E042_inverse_evaluation/runs/E042-20261201-001'
ORDER=('initial','residual','boundary','inverse','pod')
LABEL={'initial':'共同起点','residual':'历史低学习率残差模型','boundary':'直接边界拟合','inverse':'逆加权边界拟合','pod':'同维POD'}
KEYS=('max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point',
      'max_matched_relative_eta_error','max_field_subspace_gap_L2','max_field_subspace_gap_Hcurl')


def read_csv(path):
    with path.open() as f:return list(csv.DictReader(f))


def write_csv(path,rows,fields=None):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields or list(rows[0]));writer.writeheader();writer.writerows(rows)


def stats(values):
    x=np.array([v for v in values if v is not None],float)
    return dict(mean=float(x.mean()) if len(x) else None,sample_std=float(x.std(ddof=1)) if len(x)>1 else (0. if len(x) else None),
        minimum=float(x.min()) if len(x) else None,maximum=float(x.max()) if len(x) else None,available_count=len(x),missing_count=len(values)-len(x))


def fmt(x,scale=1.,digits=3):return '不可用' if x is None else f'{scale*x:.{digits}f}'


def main():
    status=json.loads((EVAL/'status.json').read_text());assert status['state']=='completed'
    completed_date=datetime.fromisoformat(status['ended_at_utc']).astimezone(ZoneInfo('Asia/Shanghai')).date().isoformat()
    evaluation=json.loads((EVAL/'metrics/summary.json').read_text());models=evaluation['models']
    selection=json.loads((OUT/'stage7_selection.json').read_text());lookup={(m['arm'],m['seed']):m for m in models}
    aggregates=[]
    for arm in ORDER:
        group=[m for m in models if m['arm']==arm];row=dict(arm=arm,count=len(group))
        for key in KEYS:row.update({key+'_'+k:v for k,v in stats([m[key] for m in group]).items()})
        row.update(strict_success_count=sum(m['strict_1e_minus_3_count']==5 and m['extra_prediction_count']==0 and m['missed_reference_count']==0 for m in group),
            extra_root_models=sum(m['extra_prediction_count']>0 for m in group),extra_roots=sum(m['extra_prediction_count'] for m in group),
            missed_roots=sum(m['missed_reference_count'] for m in group),pole_models=sum(m['source_0_poles_in_rectangle']+m['source_1_poles_in_rectangle']>0 for m in group),
            field_invalid_models=sum(not m['field_all_clusters_valid'] for m in group))
        aggregates.append(row)
    agg={r['arm']:r for r in aggregates};paired=[]
    for left,right in [('inverse','boundary'),('boundary','residual'),('inverse','residual'),('boundary','initial'),('inverse','initial')]:
        for seed in range(101,106):
            a,b=lookup[left,seed],lookup[right,seed]
            paired.append(dict(comparison=left+'_minus_'+right,seed=seed,
                **{k:a[k]-b[k] if a[k] is not None and b[k] is not None else None for k in KEYS}))
    paired_summary=[]
    for name in dict.fromkeys(r['comparison'] for r in paired):
        group=[r for r in paired if r['comparison']==name];row=dict(comparison=name)
        for key in KEYS:
            row.update({key+'_'+k:v for k,v in stats([r[key] for r in group]).items()})
            row[key+'_improved_seeds']=sum(r[key] is not None and r[key]<0 for r in group)
        paired_summary.append(row)
    training=[];curves=[];checks=[]
    for record in opt.candidate_records(ROOT):
        run=ROOT/record['run_path'];summary=json.loads((run/'metrics/summary.json').read_text());raw=read_csv(run/'metrics/training_curve.csv')
        assert len(raw)==501
        initial=float(raw[0]['objective']);last=float(raw[-1]['objective'])
        training.append(dict(run_id=record['run_id'],arm=record['arm'],seed=record['seed'],primary_step=summary['primary_step'],
            initial_objective=initial,final_objective=last,final_over_initial=last/initial,
            best_diagnostic_step=summary['best_diagnostic_step'],best_diagnostic_objective=summary['best_diagnostic_objective'],
            final_stability=float(raw[-1]['stability']),training_seconds=summary['timing_seconds']['training'],
            **{k:lookup[record['arm'],record['seed']][k] for k in KEYS},
            extra_prediction_count=lookup[record['arm'],record['seed']]['extra_prediction_count'],
            missed_reference_count=lookup[record['arm'],record['seed']]['missed_reference_count']))
        identity={k:record[k] for k in ('run_id','arm','seed')}
        curves.extend({**identity,**r} for r in raw)
        checks.extend({**identity,**r} for r in json.loads((run/'metrics/checkpoints.json').read_text()))
    for name,rows in [('aggregate',aggregates),('per_seed',training),('training_curves',curves),('checkpoints',checks),
                     ('paired_differences',paired),('paired_summary',paired_summary)]:write_csv(OUT/f'stage7_{name}.csv',rows)
    roots=read_csv(EVAL/'metrics/root_residuals.csv');matching=read_csv(EVAL/'metrics/root_matching.csv')
    matched={(r['run_id'],int(r['predicted_index'])) for r in matching}
    extras=[r for r in roots if (r['run_id'],int(r['predicted_index'])) not in matched]
    write_csv(OUT/'stage7_extra_roots.csv',extras,list(roots[0]))
    fields=read_csv(EVAL/'metrics/field_subspaces.csv')
    write_csv(OUT/'stage7_field_subspaces.csv',fields)
    # Keep the two repeated roots together. Taking the worse root within each
    # cluster avoids making a conclusion depend on the order of a repeated pair.
    cluster_summary=[]
    for arm in ORDER:
        group=[m for m in models if m['arm']==arm]
        for cluster_id,indices in enumerate(evaluation['reference_clusters']):
            root_errors=[]
            for model in group:
                values=[float(r['relative_eta_error']) for r in matching
                        if r['run_id']==model['run_id'] and int(r['reference_index']) in indices]
                root_errors.append(max(values) if len(values)==len(indices) else None)
            row=dict(arm=arm,cluster_id=cluster_id,reference_indices=';'.join(map(str,indices)),dimension=len(indices))
            for key,values in [('max_relative_eta_error',root_errors)]+[
                (f'field_gap_{metric}',[float(r['gap']) if r['valid']=='True' else None for r in fields
                                      if r['arm']==arm and int(r['cluster_id'])==cluster_id and r['metric']==metric])
                for metric in ('L2','Hcurl')]:
                row.update({key+'_'+k:v for k,v in stats(values).items()})
            cluster_summary.append(row)
    write_csv(OUT/'stage7_cluster_summary.csv',cluster_summary)
    summary=dict(new_runs=13,total_runs=109,new_training_runs=10,reused_training_models=5,evaluated_spaces=21,
        selected_arm=selection['selected_arm'],completed_date_local=completed_date,timezone='Asia/Shanghai',
        validation_scores=selection['validation_scores'],aggregate=aggregates,paired=paired_summary,
        all_five_strict_roots_success_count=sum(agg[a]['strict_success_count'] for a in opt.ARMS),
        extra_prediction_models=sum(agg[a]['extra_root_models'] for a in opt.ARMS),
        final_own_loss_worse_than_initial_by_arm={a:sum(r['final_objective']>r['initial_objective']+1e-12 for r in training if r['arm']==a) for a in opt.ARMS},
        training_seconds_by_arm={a:sum(r['training_seconds'] for r in training if r['arm']==a) for a in opt.ARMS},
        source_evaluation_seconds=sum(m['source_evaluation_seconds'] for m in models),
        spectrum_or_copy_seconds=sum(m['spectrum_or_copy_seconds'] for m in models),
        field_comparison_seconds=sum(m['field_comparison_seconds'] for m in models),
        full_reference_field_seconds=evaluation['field_reference_seconds'],
        all_residual_bounds_cover=evaluation['all_residual_bounds_cover'])
    dump(OUT/'stage7_summary.json',summary)
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
    colors={'initial':'#999999','residual':'#557e9f','boundary':'#ca7a3c','inverse':'#187c72','pod':'#8666a5'}
    labels={'initial':'Start','residual':'Residual','boundary':'Boundary','inverse':'Inverse','pod':'POD'}
    for arm in opt.ARMS:
        values=np.array([[float(r['objective']) for r in curves if r['arm']==arm and r['seed']==seed] for seed in range(101,106)])
        values=values/values[:,0,None]
        for v in values:axes[0,0].plot(range(501),v,color=colors[arm],alpha=.2,lw=.7)
        axes[0,0].plot(range(501),values.mean(0),color=colors[arm],label=labels[arm])
    axes[0,0].set(title='Each objective / its own starting value',xlabel='Updates',ylabel='Ratio',yscale='log');axes[0,0].legend()
    for ax,key,title,scale in [(axes[0,1],KEYS[0],'Fresh source error (%)',100),
                              (axes[1,0],KEYS[3],'Matched eta error (%)',100),
                              (axes[1,1],KEYS[5],'Paired-field subspace gap: H(curl)',1)]:
        for i,arm in enumerate(ORDER):
            vals=[scale*m[key] for m in models if m['arm']==arm and m[key] is not None]
            if vals:
                ax.bar(i,np.mean(vals),yerr=np.std(vals,ddof=1) if len(vals)>1 else 0.,color=colors[arm],capsize=3)
                ax.scatter(i+np.linspace(-.12,.12,len(vals)),vals,s=12,color='black',zorder=3)
        ax.set_xticks(range(5),[labels[a] for a in ORDER],fontsize=8);ax.set(title=title,ylim=(0,None));ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    axes[1,0].axhline(.1,color='#b22',ls='--',lw=1,label='0.1% target');axes[1,0].legend()
    figures=OUT/'figures';figures.mkdir(exist_ok=True)
    fig.savefig(figures/'stage7_comparison.png',dpi=170);fig.savefig(figures/'stage7_comparison.svg');plt.close(fig)
    selected=selection['selected_arm'];comparison=next(r for r in paired_summary if r['comparison']=='inverse_minus_boundary')
    def val(a,k,scale=1):return fmt(agg[a][k+'_mean'],scale)
    def improved(key):return comparison[key+'_improved_seeds']
    def paired_improved(name,key):return next(r for r in paired_summary if r['comparison']==name)[key+'_improved_seeds']
    lead=(f"这次没有得到比上一轮更好的整体方案。我们完成了两种边界目标的配对比较，每组五个种子。"
          f"按事先规定的新验证规则，选择的是“{LABEL[selected]}”。"
          f"直接拟合组的平均最大源误差为{val('boundary',KEYS[0],100)}%，最大匹配特征值误差为{val('boundary',KEYS[3],100)}%；"
          f"逆加权组分别为{val('inverse',KEYS[0],100)}%和{val('inverse',KEYS[3],100)}%。"
          f"五个种子逐一比较，逆加权组的源误差有{improved(KEYS[0])}/5更小，特征值误差有{improved(KEYS[3])}/5更小。")
    interpretation=(f"逆加权组确实降低了它所针对的逆扰动指标，也就是边界响应误差被逆算子放大后的大小：新测试点的平均最坏ρ从直接拟合的"
        f"{val('boundary',KEYS[2])}降到{val('inverse',KEYS[2])}，五个配对种子全部下降。"
        f"但它相对历史低学习率残差组，源误差在{5-paired_improved('inverse_minus_residual',KEYS[0])}/5个种子上更大，"
        f"两场联合H(curl)子空间距离在{5-paired_improved('inverse_minus_residual',KEYS[5])}/5个种子上更大。"
        f"这说明改善这个替代指标，尚不足以改善我们真正要计算的特征值和两个电场。")
    next_step=("下一轮先检查误差来自哪些特征值和电场方向。对现有五个根按一个单根、两个双根簇分别处理，"
        "计算边界算子的左右核方向及其随频率的变化，再检查降阶误差是否集中在这些方向。"
        "对单根使用简单根条件下的扰动公式；双根须先检查秩和簇条件，不能套用单根公式。"
        "完成诊断后再决定是否增加针对这些方向的训练项。该工作登记为E043计划，尚未执行；"
        "正式运行前仍要冻结完整公式、证明、阈值和失败规则。已知五个根只作开发基准，后续训练若使用它们，必须明确记录所用谱标签。")
    text=rf'''# 第七轮研究总结：换一种训练目标，特征值和电场会不会更准

版本v0.8，{completed_date}，北京时间。运行编号沿用UTC日期20261201。新增13次运行，累计109次；其中新增神经训练10次。前96次运行与前六轮报告保持原样。

## 这次得到了什么

{lead}

{interpretation}

本轮10个新模型中，五根全部达到0.1%且没有漏根或额外根的模型为 **{summary['all_five_strict_roots_success_count']}/10**；出现额外根的模型为 **{summary['extra_prediction_models']}/10**。这些结果以固定网格的五个全阶参考根为准，不代表连续精确谱。

两组电场也做了新的检查。我们把u和v作为一个场对，对单根比较方向，对双重根比较整组场张成的空间。联合H(curl)范数下，直接拟合组的最坏簇距离平均为{val('boundary',KEYS[5])}，逆加权组为{val('inverse',KEYS[5])}；逆加权在{improved(KEYS[5])}/5个种子中更小。这个距离0表示两个空间相同，1表示存在完全错开的方向，不能把它读成电场幅值的百分比误差。缺失或秩不足的簇保留为不可用，不填零。

## 为什么做这个比较

第六轮已经发现：降低学习率可以让训练目标下降，但源误差变小不一定让特征值更准确。这次把学习率、网络、起点、训练点和500步预算都固定，只更换边界损失。直接拟合组减小边界响应差；逆加权组先让误差通过全阶边界算子的逆，重点关注容易被放大的方向。

两组都从第四轮的五个full模型出发，和第六轮低学习率残差组起点一致；没有从第六轮末态继续多训500步。历史残差组只是相同起点/训练协议的参考，不参与本轮两组验证选择。所有主模型都固定为最后第500步，自身最优状态仅诊断。

## 数学模型、损失和理论依据

Ω=(0,1)³，A=2I、N=16I，η=k²。最终求非零场对：2curl curl u−16ηu=0、curl curl v−ηv=0，边界(u−v)×n=0、(2curl u−curl v)×n=0。一般辅助源使用独立阻抗条件，不强加传输匹配。

固定604维Nédélec参考，G=K+M+B=RᵀR、H=JᵀBJ=R_bᵀR_b、C=Jᵀ，L₀=K−ηM−iB、L₁=2K−16ηM−iB，S_j=L_j⁻¹JH、T_w=R_bC(S₁−S₀)R_b⁻¹。实神经空间保留288个边界方向和128个内部方向，总维数416；S̃_j=P(PᵀL_jP)⁻¹PᵀJH。

网络是两个109宽二次聚合隐藏层，h'=tanh(Wh+U(h⊙h)+b)，66874参数；四点有向边积分、内部梯度投影、实QR、精确Schur求解保持原设置。AdamW清零，学习率从3×10⁻⁵余弦降到3×10⁻⁶，裁剪5、衰减10⁻⁶，float64/complex128。

令Δ_l=T̃_w(η_l)−T_w(η_l)，n=3、m=288：

$$J_B=\frac1n\sum_l\frac{{\|\Delta_l\|_F^2}}{{\|T_w(\eta_l)\|_F^2}},\qquad
J_W=\frac1{{nm}}\sum_l\|T_w(\eta_l)^{{-1}}\Delta_l\|_F^2.$$

两组都加相同六点Schur稳定罚项。都使用同样三个训练点的完整全阶边界教师；逆加权不多求教师点，但多了逆作用计算。两损失的尺度和方向权重都不同，本轮没有把所有梯度尺度因素单独消融，不能把差异全部归因于某一个因素。

N14给出有限点上的ρ_l≤√(m j_l)以及maxρ_l≤√(nmJ_W)，其中j_l=∥T_w(η_l)⁻¹Δ_l∥_F²/m，并写出实参数方向导数。只有足够小的损失才推出这些点的可逆性；有限点零损失仍可能产生区域内额外根。N15用正交投影/主角证明场子空间距离d=√(1−σ_min²)，对相位和簇内基变换不变。这里σ_min是两组正交基交叉Gram矩阵的最小奇异值。两者都是明确假设下的标准有限维推导，不宣称原创。

完整方程、全部符号、假设、N14/N15证明、反例和冻结规则见[本轮方案与完整理论](../14_inverse_weighted_goal_experiment.md)。每次运行另保存该文件及历史全部理论的不可变副本与SHA-256。连续谱收敛、源极点可靠排除和全轮廓认证仍未完成。

## 相同测试条件下的结果

训练点固定为1.25+0.2i、1.8+0.2i、2.35+0.2i。新验证点为1.43−0.24i、2.16+0.13i，先按每模型最大逆扰动、再五种子平均选组。选定并冻结哈希以后，才评价新测试点1.34−0.21i、1.93−0.36i、2.29+0.16i。五个谱根是历轮已知的持续基准，不能称盲测。其他轮次源测试点不同，不把跨轮均值直接相减当改进。

验证分数为：直接拟合{selection['validation_scores']['boundary']:.6f}，逆加权{selection['validation_scores']['inverse']:.6f}，越小越好。因此本轮选择记录仍为逆加权；看到谱和场测试以后，没有更换选择结果。“按验证规则被选中”与“已经成为更好的最终求解器”是两件事。

下表先对每个模型取最坏测试点/源/根/簇，再跨种子平均。源、边界和谱误差为百分数；ρ和场子空间距离为无量纲。

| 方法 | 源误差% | 边界误差% | 点态ρ | 特征值η误差% | 场空间距离L² | 场空间距离H(curl) |
|---|---:|---:|---:|---:|---:|---:|
'''
    for arm in ORDER:
        text+='| '+LABEL[arm]+' | '+' | '.join(val(arm,key,100 if i in (0,1,3) else 1) for i,key in enumerate(KEYS))+' |\n'
    text+='\n均值、样本标准差、最小/最大值与缺失数量均保存在 [汇总CSV](stage7_aggregate.csv)。POD指从全阶解快照提取主要方向的降阶基，是一个确定性空间，不是五个独立样本。五种子比较只描述本次结果，不据此宣称总体统计显著。\n\n| 方法 | 模型数 | 五根严格达标模型 | 有额外根模型 | 漏根总数 | 有源极点模型 | 场比较不可用模型 |\n|---|---:|---:|---:|---:|---:|---:|\n'
    for a in aggregates:text+='| '+LABEL[a['arm']]+' | '+' | '.join(str(a[k]) for k in ('count','strict_success_count','extra_root_models','missed_roots','pole_models','field_invalid_models'))+' |\n'
    text+='''
两个参考双根簇分别位于η≈1.45905613、2.10672729，单根η≈1.43248542。场比较使用重新求解的全阶920维铅笔特征向量，对联合M和K+M度量分别白化正交化。它补充了谱场质量证据，不是新网格上的收敛实验。单根还保存最小联合相位距离，重根不随意逐向量比较。

## 哪些电场仍然差得更多

下面把三个根簇分开。每格依次是“簇内最大η误差的均值（%） / 两场联合H(curl)子空间距离的均值”。双根先在各模型内取两个根中较大的误差，再跨种子平均，不把双根的任意编号当成物理身份。

| 方法 | 单根η≈1.432485 | 双根η≈1.459056 | 双根η≈2.106727 |
|---|---:|---:|---:|
'''
    for arm in ORDER:
        group=[r for r in cluster_summary if r['arm']==arm]
        text+='| '+LABEL[arm]+' | '+' | '.join(fmt(r['max_relative_eta_error_mean'],100)+' / '+fmt(r['field_gap_Hcurl_mean']) for r in group)+' |\n'
    worst_cluster_count=sum(max((r for r in fields if r['run_id']==m['run_id'] and r['metric']=='Hcurl'),
                               key=lambda r:float(r['gap']))['cluster_id']=='1' for m in models if m['field_all_clusters_valid'])
    text+=f'''
21个被评价空间中，{worst_cluster_count}个的最大H(curl)场空间距离出现在η≈1.459056的双根簇。这个定位来自本轮结果，尚不能据此断定原因是网络维数不足、损失方向不对还是根簇敏感；下一轮要区分这些原因。逐簇均值、标准差和范围见[根簇汇总CSV](stage7_cluster_summary.csv)。

历史残差组在本轮相同新源点上的误差为{val('residual',KEYS[0],100)}%，并非第六轮旧测试点的57.617%。这里比较的是重新计算后的同一组测试。逆加权相对直接拟合的平均η误差只改善{100*(agg['boundary'][KEYS[3]+'_mean']-agg['inverse'][KEYS[3]+'_mean']):.3f}个百分点，且只在2/5种子中改善；这不足以宣称取得了稳定的谱精度优势。两种新目标的平均η误差和H(curl)场距离均比历史残差组大。

## 每个种子的结果和训练是否下降

| 目标 | 种子 | 最后/起点自身目标 | 源误差% | η误差% | H(curl)场空间距离 | 额外根 | 漏根 |
|---|---:|---:|---:|---:|---:|---:|---:|
'''
    for r in training:text+=f"| {LABEL[r['arm']]} | {r['seed']} | {fmt(r['final_over_initial'])} | {fmt(r[KEYS[0]],100)} | {fmt(r[KEYS[3]],100)} | {fmt(r[KEYS[5]])} | {r['extra_prediction_count']} | {r['missed_reference_count']} |\n"
    text+=f'''
最后自身目标高于起点的数量：直接拟合{summary['final_own_loss_worse_than_initial_by_arm']['boundary']}/5，逆加权{summary['final_own_loss_worse_than_initial_by_arm']['inverse']}/5。不同目标的原始损失不可直接比较大小，图中各自除以自己的起点，只用来观察是否下降。

![第七轮：各自目标变化、源误差、特征值误差和两场空间距离。柱为均值，误差棒为一个样本标准差，黑点保留每个种子；POD只有一个模型。](figures/stage7_comparison.png)

## 做了哪些检查，哪些结论还不能下

预检核对三个教师逆矩阵、15组缓存/完整Galerkin边界差、两种损失的方向导数，以及场空间比较对相位和可逆基变换的不变性。所有检查按运行前标准执行。归档检查还会重载主/最优模型复算损失、检查固定500步、输入和输出哈希、冻结时序以及历史文件未改动。

新模型均记录源X/L²/curl/trace误差、稳定常数、完整残差界、互易性、全阶/降阶谱残差、两项离散边界检查和全部源极点。根匹配门限为相对η误差0.1；严格门限为0.001。0.1匹配门限只是建立对应关系，不代表达到精度要求。

训练耗时（五种子相加）：直接拟合{summary['training_seconds_by_arm']['boundary']:.2f}秒，逆加权{summary['training_seconds_by_arm']['inverse']:.2f}秒。两任务同时运行，每个Torch两线程、BLAS一线程，合计四CPU额度；此计时不能当作独占同一机器的严格速度比。另有旧教师/缓存、POD及暖启动训练成本，本轮不声称整体加速。

本轮固定网格、材料、网络和两个预先选定目标。更细网格、色散材料、几何变化和不同维数尚未比较；当前浮点结果不构成全轮廓证书，也不说明连续电场已经收敛。

## 为什么逆扰动变小，特征值和电场还会变差

逆扰动指标是在少数非特征值点计算的，衡量那些点上边界方程受近似误差影响的程度。特征值却是边界算子出现核的地方，根本身不能直接代入这个逆矩阵指标。根的位置、重根是否分裂和对应场方向还受到局部敏感性影响。N14的有限节点反例已经说明：即使采样点误差为零，也不能推出区域内的根正确。

因此本轮支持的结论是：当前三点训练、128个内部方向和500步预算下，逆加权确实改善了有限点逆扰动，但没有同时改善最终谱场结果。它没有证明逆加权在所有设置下无效，也没有证明神经空间已经达到表达极限。训练目标全部下降，只排除了“本轮所有训练连自身目标都没有降下来”这种说法；不能证明已经达到各目标的全局最优。

## 下一轮先做什么

{next_step}

目前保留历史残差模型作为谱场比较的参考，不把本轮验证选择误写成已完成方法升级。POD仍作为源与场精度的必要对照；它这两项更好，但当前五根的最大η误差更大，没有一种方法在所有指标上占优。

## 原始资料和复现

- [逐种子CSV](stage7_per_seed.csv)、[配对差值](stage7_paired_differences.csv)、[配对汇总](stage7_paired_summary.csv)。
- [全部场簇距离](stage7_field_subspaces.csv)、[额外根](stage7_extra_roots.csv)、[501步曲线](stage7_training_curves.csv)。
- [预检报告](../experiments/E041P_inverse_preflight/runs/E041P-20261201-001/report.md)、[统一验证](../experiments/E041V_inverse_validation/runs/E041V-20261201-001/report.md)、[冻结测试](../experiments/E042_inverse_evaluation/runs/E042-20261201-001/report.md)。
- 10次训练在E041_inverse_training/runs目录内，各有完整理论附件、代码、配置、日志、模型/优化器和输出清单。

在独立仓库副本中，设置PYTHONPATH=src、OPENBLAS_NUM_THREADS=1、OMP_NUM_THREADS=2，依次运行run_inverse_preflight.py、run_inverse_batch.py、run_inverse_validation.py、run_inverse_evaluation.py，再运行build_stage7_report.py和validate_stage7_archive.py。现有run_id不可覆盖；重新实验必须更换编号并同步配置引用。
'''
    (OUT/'stage7_report.md').write_text(text)
    plain='# 第七轮：损失降下来了，最终结果还没有一起变好\n\n'+lead+'\n\n'+interpretation+'\n\n'
    plain+='所有比较都在同一个三维网格上完成。种子是不同随机起点的编号；每个种子下，两种方法从完全相同的权重开始。表中先对每个模型取最坏误差，再对五个种子取平均。源误差衡量给定边界输入后的响应准确度，不能代替最终两个特征电场的误差。最后一列同时考虑电场及其旋度，衡量两场所张成的空间是否接近参考，越小越好，不能读成幅值误差百分比。\n\n| 方法 | 源误差 | 特征值η误差 | 两场空间距离H(curl) |\n|---|---:|---:|---:|\n'
    for arm in ('residual','boundary','inverse'):
        plain+=f'| {LABEL[arm]} | {val(arm,KEYS[0],100)}% | {val(arm,KEYS[3],100)}% | {val(arm,KEYS[5])} |\n'
    plain+=f'\n10个新模型都完成了500步，自身训练目标全部下降，也没有发现漏根或额外根。但五个特征值全部达到0.1%误差要求的模型仍为{summary["all_five_strict_roots_success_count"]}/10。21个被评价空间中，{worst_cluster_count}个的最差场空间比较都落在η≈1.459056的双根簇。\n\n'
    plain+='下一轮先围绕这对重根，查清哪些电场变化会把特征值推偏，并检查现有低维空间能否表示这些电场。先弄清误差来源，再决定改训练目标还是扩大空间。这项诊断已经登记为下一轮计划，还没有执行。使用已知特征值做诊断，也不能当作对未知问题的测试成绩。\n\n本轮新增13次实际运行，累计109次。完整公式、假设、证明、每个种子的结果和原始文件见[完整本轮报告](stage7_report.md)及[运行前冻结方案](../14_inverse_weighted_goal_experiment.md)。目前结论以同网格有限元解为参考，还没有证明连续问题的精度，也没有证明整体计算更快。\n'
    (OUT/'stage7_plain_summary.md').write_text(plain)
    files=list(OUT.glob('stage7_*.csv'))+[OUT/'stage7_summary.json',OUT/'stage7_report.md',OUT/'stage7_plain_summary.md',figures/'stage7_comparison.png',figures/'stage7_comparison.svg']
    dump(OUT/'stage7_report_manifest.json',{str(p.relative_to(ROOT)):sha256(p) for p in files})
    print(lead,flush=True)


if __name__=='__main__':main()
