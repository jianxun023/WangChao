"""Write a readable seventh-round report from archived data; never retrain."""
import csv,json,os
from pathlib import Path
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
    assert json.loads((EVAL/'status.json').read_text())['state']=='completed'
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
    write_csv(OUT/'stage7_field_subspaces.csv',read_csv(EVAL/'metrics/field_subspaces.csv'))
    summary=dict(new_runs=13,total_runs=109,new_training_runs=10,reused_training_models=5,evaluated_spaces=21,
        selected_arm=selection['selected_arm'],aggregate=aggregates,paired=paired_summary,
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
    lead=(f"我们完成了两种边界目标的配对比较，每组五个种子。按事先规定的新验证规则，选择的是“{LABEL[selected]}”。"
          f"直接拟合组的平均最大源误差为{val('boundary',KEYS[0],100)}%，最大匹配特征值误差为{val('boundary',KEYS[3],100)}%；"
          f"逆加权组分别为{val('inverse',KEYS[0],100)}%和{val('inverse',KEYS[3],100)}%。"
          f"五个种子逐一比较，逆加权组的源误差有{improved(KEYS[0])}/5更小，特征值误差有{improved(KEYS[3])}/5更小。")
    text=rf'''# 第七轮研究总结：换一种训练目标，特征值和电场会不会更准

版本v0.8，2026-12-01，北京时间。新增13次运行，累计109次；其中新增神经训练10次。前96次运行与前六轮报告保持原样。

## 这次得到了什么

{lead}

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

N14给出有限点上的ρ_l≤√(m j_l)以及maxρ_l≤√(nmJ_W)，并写出实参数方向导数。只有足够小的损失才推出这些点的可逆性；有限点零损失仍可能产生区域内额外根。N15用正交投影/主角证明场子空间距离d=√(1−σ_min²)，对相位和簇内基变换不变。两者都是明确假设下的标准有限维推导，不宣称原创。

完整方程、全部符号、假设、N14/N15证明、反例和冻结规则见[本轮方案与完整理论](../14_inverse_weighted_goal_experiment.md)。每次运行另保存该文件及历史全部理论的不可变副本与SHA-256。连续谱收敛、源极点可靠排除和全轮廓认证仍未完成。

## 相同测试条件下的结果

训练点固定为1.25+0.2i、1.8+0.2i、2.35+0.2i。新验证点为1.43−0.24i、2.16+0.13i，先按每模型最大逆扰动、再五种子平均选组。选定并冻结哈希以后，才评价新测试点1.34−0.21i、1.93−0.36i、2.29+0.16i。五个谱根是历轮已知的持续基准，不能称盲测。其他轮次源测试点不同，不把跨轮均值直接相减当改进。

下表先对每个模型取最坏测试点/源/根/簇，再跨种子平均。源、边界和谱误差为百分数；ρ和场子空间距离为无量纲。

| 方法 | 源误差% | 边界误差% | 点态ρ | 特征值η误差% | 场空间距离L² | 场空间距离H(curl) |
|---|---:|---:|---:|---:|---:|---:|
'''
    for arm in ORDER:
        text+='| '+LABEL[arm]+' | '+' | '.join(val(arm,key,100 if i in (0,1,3) else 1) for i,key in enumerate(KEYS))+' |\n'
    text+='\n均值、样本标准差、最小/最大值与缺失数量均保存在 [汇总CSV](stage7_aggregate.csv)。POD是一个确定性空间，不是五个独立样本。\n\n| 方法 | 模型数 | 五根严格达标模型 | 有额外根模型 | 漏根总数 | 有源极点模型 | 场比较不可用模型 |\n|---|---:|---:|---:|---:|---:|---:|\n'
    for a in aggregates:text+='| '+LABEL[a['arm']]+' | '+' | '.join(str(a[k]) for k in ('count','strict_success_count','extra_root_models','missed_roots','pole_models','field_invalid_models'))+' |\n'
    text+='''
两个参考双根簇分别位于η≈1.45905613、2.10672729，单根η≈1.43248542。场比较使用重新求解的全阶920维铅笔特征向量，对联合M和K+M度量分别白化正交化。它补充了谱场质量证据，不是新网格上的收敛实验。单根还保存最小联合相位距离，重根不随意逐向量比较。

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

## 原始资料和复现

- [逐种子CSV](stage7_per_seed.csv)、[配对差值](stage7_paired_differences.csv)、[配对汇总](stage7_paired_summary.csv)。
- [全部场簇距离](stage7_field_subspaces.csv)、[额外根](stage7_extra_roots.csv)、[501步曲线](stage7_training_curves.csv)。
- [预检报告](../experiments/E041P_inverse_preflight/runs/E041P-20261201-001/report.md)、[统一验证](../experiments/E041V_inverse_validation/runs/E041V-20261201-001/report.md)、[冻结测试](../experiments/E042_inverse_evaluation/runs/E042-20261201-001/report.md)。
- 10次训练在E041_inverse_training/runs目录内，各有完整理论附件、代码、配置、日志、模型/优化器和输出清单。

在独立仓库副本中，设置PYTHONPATH=src、OPENBLAS_NUM_THREADS=1、OMP_NUM_THREADS=2，依次运行run_inverse_preflight.py、run_inverse_batch.py、run_inverse_validation.py、run_inverse_evaluation.py，再运行build_stage7_report.py和validate_stage7_archive.py。现有run_id不可覆盖；重新实验必须更换编号并同步配置引用。
'''
    (OUT/'stage7_report.md').write_text(text)
    (OUT/'stage7_plain_summary.md').write_text('# 第七轮，先看这几句话\n\n'+lead+f'\n\n严格五根目标：{summary["all_five_strict_roots_success_count"]}/10。出现额外根的模型：{summary["extra_prediction_models"]}/10。\n\n两个电场已按单根/重根簇做同网格比较，详细数值和限制见[完整本轮报告](stage7_report.md)。源误差、特征值误差和场空间距离是三种不同指标，不能相互替代。\n')
    files=list(OUT.glob('stage7_*.csv'))+[OUT/'stage7_summary.json',OUT/'stage7_report.md',OUT/'stage7_plain_summary.md',figures/'stage7_comparison.png',figures/'stage7_comparison.svg']
    dump(OUT/'stage7_report_manifest.json',{str(p.relative_to(ROOT)):sha256(p) for p in files})
    print(lead,flush=True)


if __name__=='__main__':main()
