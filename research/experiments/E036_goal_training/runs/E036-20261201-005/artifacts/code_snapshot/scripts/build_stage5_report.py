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
    train_rows=[]
    for r in training:
        test=next(m for m in models if m['run_id']==r['run_id'])
        train_rows.append(dict(run_id=r['run_id'],arm=r['arm'],seed=r['seed'],primary_step=r['primary_step'],
            initial_own_objective=r['initial_objectives'][r['arm']]+r['initial_objectives']['stability'],
            final_own_objective=r['primary_training_objective'],best_diagnostic_step=r['best_diagnostic_step'],
            best_diagnostic_objective=r['best_diagnostic_objective'],final_stability=r['final_objectives']['stability'],
            violating_nodes=r['final_objectives']['stability_violating_nodes'],minimum_stability_ratio=r['final_objectives']['minimum_stability_ratio'],
            edge_quadrature_4_8_relative_difference_X=r['edge_quadrature_4_8_relative_difference_X'],
            raw_internal_gram_condition=r['raw_internal_gram_condition'],training_seconds=r['timing_seconds']['training'],
            **{k:test[k] for k in MEASURES}))
    write_csv(OUT/'stage5_per_seed.csv',train_rows)
    colors={'initial':'#999999','residual_upper':'#526d82','residual_spread':'#007f73','boundary_upper':'#b26542','boundary_spread':'#8063a4','pod':'#646464'}
    fig,axes=plt.subplots(2,3,figsize=(15,8.6),layout='constrained')
    curve_summary=[]
    for ax,kind in zip(axes[0,:2],('residual','boundary')):
        for arm in ARMS:
            values=np.array([[.5*(p[kind+'_upper']+p[kind+'_spread']) for p in points] for points in curves[arm]])
            normalized=values/values[:,0,None];m=normalized.mean(0);sd=normalized.std(0,ddof=1)
            ax.plot(range(0,501,50),m,color=colors[arm],label=LABEL[arm]);ax.fill_between(range(0,501,50),np.maximum(m-sd,1e-9),m+sd,color=colors[arm],alpha=.12)
            for i,step in enumerate(range(0,501,50)):curve_summary.append(dict(metric=kind,arm=arm,step=step,absolute_mean=float(values[:,i].mean()),normalized_mean=float(m[i]),normalized_sample_std=float(sd[i])))
        ax.set(yscale='log',xlabel='Additional updates',ylabel='Diagnostic / initial diagnostic',title=f'Common {kind} diagnostic: both sets')
        ax.legend(fontsize=8)
    write_csv(OUT/'stage5_training_curves.csv',curve_summary)
    for ax,key,title in ((axes[0,2],MEASURES[0],'Fresh source: relative X error'),(axes[1,0],MEASURES[1],'Fresh boundary-difference error'),
        (axes[1,1],MEASURES[2],'Fresh pointwise inverse perturbation'),(axes[1,2],MEASURES[3],'Persistent spectrum: relative eta error')):
        x=np.arange(len(ORDER));means=[aggregate[a][key+'_mean'] if aggregate[a][key+'_mean'] is not None else np.nan for a in ORDER]
        std=[aggregate[a][key+'_sample_std'] or 0. for a in ORDER]
        ax.bar(x,means,yerr=std,capsize=3,color=[colors[a] for a in ORDER],alpha=.85)
        for i,arm in enumerate(ORDER):
            vals=[r[key] for r in models if r['arm']==arm and r[key] is not None]
            ax.scatter(i+np.linspace(-.14,.14,len(vals)),vals,s=12,color='black',zorder=3)
        ax.set_xticks(x,[LABEL[a] for a in ORDER],fontsize=8);ax.set(title=title,ylabel='Per-model maximum');ax.set_ylim(bottom=0)
        ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    axes[1,2].axhline(.001,color='#a23d3d',ls='--',lw=1,label='0.1% target');axes[1,2].legend(fontsize=8)
    axes[1,1].axhline(1.,color='#a23d3d',ls='--',lw=1)
    figures=OUT/'figures';figures.mkdir(exist_ok=True)
    fig.savefig(figures/'stage5_comparison.png',dpi=170);fig.savefig(figures/'stage5_comparison.svg');plt.close(fig)
    selected=selection['selected_physics_arm'];timekeys=training[0]['timing_seconds'].keys()
    timings={arm:{k:sum(r['timing_seconds'][k] for r in training if r['arm']==arm) for k in timekeys} for arm in ARMS}
    summary=dict(new_runs=22,total_runs=78,training_runs=20,evaluated_spaces=26,selected_physics_arm=selected,
        aggregate=aggregates,paired=pair_summary,factorial=effect_summary,timing_seconds_by_arm=timings,
        all_five_strict_roots_success_count=sum(r['all_five_strict_roots_without_extras_count'] for r in aggregates if r['arm'] in ARMS),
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
