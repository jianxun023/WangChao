"""Verify archive integrity, frozen selection and reconstructed seventh-round values."""
import ast,csv,json,re,subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import torch
from maxwell_research.archive import dump,sha256
from maxwell_research import inverse_goal as opt
from maxwell_research.neural_basis import edge_values

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'research/results'
BASE='8751b310f119d97b503a3e428efd9844728703c3'
read=lambda p:json.loads(Path(p).read_text())


def csv_rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))


def main():
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    runs=[];hashes=0
    for status in sorted((ROOT/'research/experiments').glob('*/runs/*/status.json')):
        run=status.parent;assert read(status)['state']=='completed',str(run)
        manifest=read(run/'output_manifest.json')
        for path,h in manifest.items():assert sha256(run/path)==h,(run.name,path)
        hashes+=len(manifest);runs.append(run.name)
    assert len(runs)==109 and len(set(runs))==109
    old=read(OUT/'stage7_previous_runs_manifest.json');assert len(old)==96
    assert all(sha256(ROOT/p)==h for p,h in old.items())
    tracked=set(subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'research/experiments'],cwd=ROOT,text=True).splitlines())
    changed=set(subprocess.check_output(['git','diff','--name-only',BASE,'--','research/experiments'],cwd=ROOT,text=True).splitlines())
    assert not tracked.intersection(changed)
    for stage in range(2,7):
        for path,h in read(OUT/f'stage{stage}_report_manifest.json').items():assert sha256(ROOT/path)==h
    for path,h in read(OUT/'stage7_report_manifest.json').items():assert sha256(ROOT/path)==h
    selection=read(OUT/'stage7_selection.json');evaluation=ROOT/'research/experiments/E042_inverse_evaluation/runs/E042-20261201-001'
    validation=ROOT/selection['validation_run']
    assert sha256(validation/'metrics/summary.json')==selection['validation_summary_sha256']
    assert sha256(validation/'output_manifest.json')==selection['validation_manifest_sha256']
    assert datetime.fromisoformat(read(validation/'status.json')['ended_at_utc'])<=datetime.fromisoformat(selection['frozen_at_utc'])
    assert datetime.fromisoformat(selection['frozen_at_utc'])<datetime.fromisoformat(read(evaluation/'status.json')['started_at_utc'])
    data,cache,tensors=opt.load_problem(ROOT);reproduced=[];training_hashes=set();module_hashes=set()
    for r in selection['models']:
        run=ROOT/r['run_path'];cfg=read(run/'config.json');summary=read(run/'metrics/summary.json')
        assert sha256(ROOT/r['artifact'])==r['sha256'] and sha256(ROOT/r['model_artifact'])==r['model_sha256']
        state=torch.load(ROOT/r['model_artifact'],weights_only=True,map_location='cpu')
        last=torch.load(run/'artifacts/final_state.pt',weights_only=True,map_location='cpu')
        initial=torch.load(run/'artifacts/initial_optimizer.pt',weights_only=True,map_location='cpu')
        assert state['step']==last['step']==summary['primary_step']==500 and not initial['state']
        assert {int(s['step']) for s in state['optimizer']['state'].values()}=={500}
        assert all(torch.equal(v,last['model'][k]) for k,v in state['model'].items())
        model,_=opt.initialize(ROOT,r['seed'],r['arm']);model.load_state_dict(state['model'])
        with torch.no_grad():value=float(opt.objective(model,tensors,cache)[0]);F=edge_values(model,tensors).numpy()
        assert abs(value-state['loss'])<1e-10
        with np.load(ROOT/r['artifact']) as f:edge_error=float(np.linalg.norm(F-f['F4'])/np.linalg.norm(f['F4']))
        assert edge_error<1e-13
        curve=csv_rows(run/'metrics/training_curve.csv');assert [int(p['step']) for p in curve]==list(range(501))
        assert abs(float(curve[-1]['objective'])-value)<1e-10
        assert all(abs(float(p['learning_rate'])-opt.learning_rate(r['arm'],int(p['step'])))<1e-15 for p in curve)
        best=torch.load(run/'artifacts/best_own_objective.pt',weights_only=True,map_location='cpu');minimum=min(curve,key=lambda p:float(p['objective']))
        assert best['step']==int(minimum['step']) and abs(best['loss']-float(minimum['objective']))<1e-14
        model.load_state_dict(best['model'])
        with torch.no_grad():best_value=float(opt.objective(model,tensors,cache)[0])
        assert abs(best_value-best['loss'])<1e-10
        assert cfg['warm_start']==opt.warm_path(r['seed']) and cfg['arm']==r['arm']
        checks=read(run/'metrics/checkpoints.json');assert [p['step'] for p in checks]==list(range(0,501,50))
        assert all(p['rank']==128 for p in checks)
        training_hashes.add(sha256(run/'artifacts/code_snapshot/scripts/run_inverse_training.py'))
        module_hashes.add(sha256(run/'artifacts/code_snapshot/src/maxwell_research/inverse_goal.py'))
        reproduced.append(dict(run_id=r['run_id'],loss_error=abs(value-state['loss']),best_loss_error=abs(best_value-best['loss']),edge_relative_error=edge_error))
    assert len(training_hashes)==len(module_hashes)==1
    records=opt.candidate_records(ROOT)
    for seed in range(101,106):
        initial=[]
        for arm in opt.ARMS:
            run=ROOT/next(r['run_path'] for r in records if r['arm']==arm and r['seed']==seed)
            initial.append(read(run/'metrics/initial_objectives.json'))
        for key in ('boundary','inverse','residual','stability'):assert abs(initial[0][key]-initial[1][key])<1e-12
    cfg=read(evaluation/'config.json');previous=ROOT/opt.PREVIOUS
    for model in cfg['baseline_models']:
        assert sha256(previous/f'artifacts/{model["previous_id"]}_spectrum.npz')==sha256(evaluation/f'artifacts/{model["run_id"]}_spectrum.npz')
    assert len(cfg['baseline_models'])==11
    new_runs=[p.parent for p in (ROOT/'research/experiments').glob('E04[12]*/runs/*/status.json')]
    assert len(new_runs)==13
    assert all(sha256(p/'theory_snapshot/14_inverse_weighted_goal_experiment.md')==sha256(ROOT/'research/14_inverse_weighted_goal_experiment.md') for p in new_runs)
    models=read(evaluation/'metrics/summary.json')['models'];lookup={(r['arm'],r['seed']):r for r in models}
    keys=('max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point','max_matched_relative_eta_error','max_field_subspace_gap_L2','max_field_subspace_gap_Hcurl')
    for row in csv_rows(OUT/'stage7_aggregate.csv'):
        group=[r for r in models if r['arm']==row['arm']]
        for key in keys:
            x=[r[key] for r in group if r[key] is not None]
            assert len(x)==int(row[key+'_available_count'])
            if x:
                assert abs(float(row[key+'_mean'])-np.mean(x))<1e-12
                assert abs(float(row[key+'_sample_std'])-(np.std(x,ddof=1) if len(x)>1 else 0.))<1e-12
    for row in csv_rows(OUT/'stage7_paired_differences.csv'):
        left,right=row['comparison'].split('_minus_');seed=int(row['seed'])
        for key in keys:
            a,b=lookup[left,seed][key],lookup[right,seed][key]
            if a is None or b is None:assert not row[key]
            else:assert abs(float(row[key])-(a-b))<1e-12
    field_rows=csv_rows(evaluation/'metrics/field_subspaces.csv');assert len(field_rows)==21*3*2
    for m in models:
        group=[r for r in field_rows if r['run_id']==m['run_id']]
        assert len(group)==6
        for name,key in [('L2','max_field_subspace_gap_L2'),('Hcurl','max_field_subspace_gap_Hcurl')]:
            values=[float(r['gap']) for r in group if r['metric']==name and r['valid']=='True']
            if len(values)==3:assert abs(max(values)-m[key])<1e-12
            else:assert m[key] is None
    from run_inverse_evaluation import reference_fields,field_comparison
    import run_neural_evaluation as common
    with np.load(evaluation/'artifacts/full_reference_fields.npz') as f:ref=f['target_eigenvalues'];full_fields=f['target_fields']
    clusters=read(evaluation/'metrics/summary.json')['reference_clusters']
    matching=csv_rows(evaluation/'metrics/root_matching.csv')
    for row in csv_rows(OUT/'stage7_cluster_summary.csv'):
        arm=row['arm'];cluster=int(row['cluster_id']);indices=clusters[cluster]
        group=[m for m in models if m['arm']==arm];values=[]
        for m in group:
            errors=[float(r['relative_eta_error']) for r in matching if r['run_id']==m['run_id'] and int(r['reference_index']) in indices]
            if len(errors)==len(indices):values.append(max(errors))
        assert len(values)==int(row['max_relative_eta_error_available_count'])
        if values:assert abs(np.mean(values)-float(row['max_relative_eta_error_mean']))<1e-12
        for metric in ('L2','Hcurl'):
            values=[float(r['gap']) for r in field_rows if r['arm']==arm and int(r['cluster_id'])==cluster and r['metric']==metric and r['valid']=='True']
            assert len(values)==int(row[f'field_gap_{metric}_available_count'])
            if values:assert abs(np.mean(values)-float(row[f'field_gap_{metric}_mean']))<1e-12
    for m in models:
        with np.load(evaluation/f'artifacts/{m["run_id"]}_spectrum.npz') as f:arrays=dict(f)
        recomputed=field_comparison(arrays,[r for r in matching if r['run_id']==m['run_id']],full_fields,clusters,data)
        oldrows=[r for r in field_rows if r['run_id']==m['run_id']]
        for a,b in zip(recomputed,oldrows):
            assert str(a['valid'])==b['valid']
            if a['valid']:assert abs(a['gap']-float(b['gap']))<1e-12
    register=csv_rows(ROOT/'research/experiment_register.csv');completed=[r for r in register if r['status']=='completed']
    assert {r['run_id'] for r in completed}==set(runs) and len(completed)==109
    links=0
    for name in ('README.md','research/README.md','research/results/stage7_report.md','research/results/stage7_plain_summary.md','research/14_inverse_weighted_goal_experiment.md','research/experiments/E043_root_sensitivity/plan.md'):
        path=ROOT/name;text=path.read_text();assert not any(ord(c)<32 and c not in '\n\r\t' for c in text),name
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if target.startswith(('http:','https:','#')):continue
            assert (path.parent/target.split('#',1)[0]).exists(),target;links+=1
    parsed=0
    for p in list((ROOT/'src').rglob('*.py'))+list((ROOT/'scripts').glob('*.py')):ast.parse(p.read_text(),filename=str(p));parsed+=1
    result=dict(status='passed',date=datetime.now(ZoneInfo('Asia/Shanghai')).date().isoformat(),timezone='Asia/Shanghai',branch='research/maxwell-stage7',base_commit=BASE,
        total_runs=len(runs),new_runs=len(new_runs),hash_entries_checked=hashes,previous_96_runs_unchanged=True,
        model_reproductions=reproduced,training_code_identical=True,initial_weights_paired=True,
        fixed_final_step_verified=True,selection_frozen_before_test=True,unchanged_cached_spectra=11,
        field_rows_recomputed=len(field_rows),statistics_verified=True,theory_unchanged_after_preregistration=True,
        maintained_links_checked=links,python_files_parsed=parsed,
        scope='Archive and numerical reproduction; no continuous-spectrum or full-contour certification.')
    dump(OUT/'stage7_validation.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='model_reproductions'},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
