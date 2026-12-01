"""Validate immutable sixth-round evidence and reproduce frozen model quantities."""
import ast
import csv
from datetime import datetime
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import torch
from maxwell_research.archive import dump,sha256
from maxwell_research import optimizer_restart as opt
from maxwell_research.neural_basis import SpatialBasis,edge_values

ROOT=Path(__file__).resolve().parents[1]


def read(path):return json.loads(path.read_text())


def csv_rows(path):
    with path.open() as f:return list(csv.DictReader(f))


def main():
    runs=[];hashes=0
    for manifest in sorted((ROOT/'research/experiments').glob('*/runs/*/output_manifest.json')):
        run=manifest.parent;count=0
        for name in ('snapshot_manifest.json','output_manifest.json'):
            for rel,expected in read(run/name).items():assert sha256(run/rel)==expected,f'Changed archive: {run/rel}';count+=1
        for rel,expected in read(run/'provenance.json').get('input_artifacts',{}).items():assert sha256(ROOT/rel)==expected,f'Changed input: {rel}'
        assert read(run/'status.json')['state']=='completed';runs.append(dict(run_id=run.name,checked_hash_entries=count));hashes+=count
    assert len(runs)==96
    register=csv_rows(ROOT/'research/experiment_register.csv')
    assert {r['run_id'] for r in register if r['status']=='completed'}=={r['run_id'] for r in runs}
    selection=read(ROOT/'research/results/stage6_selection.json');validation=ROOT/selection['validation_run']
    evaluation=ROOT/'research/experiments/E039_restart_evaluation/runs/E039-20261201-001'
    frozen=datetime.fromisoformat(selection['frozen_at_utc']);vstatus=read(validation/'status.json');estatus=read(evaluation/'status.json')
    assert datetime.fromisoformat(vstatus['ended_at_utc'])<frozen<datetime.fromisoformat(estatus['started_at_utc'])
    assert sha256(validation/'metrics/summary.json')==selection['validation_summary_sha256']
    assert sha256(validation/'output_manifest.json')==selection['validation_manifest_sha256']
    scores={arm:float(np.mean([r['validation_max_rho_point'] for r in selection['models'] if r['arm']==arm])) for arm in opt.ARMS}
    assert scores==selection['validation_scores'] and min(scores,key=lambda a:(scores[a],a))==selection['selected_arm']
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    data,cache,tensors=opt.load_problem(ROOT);reproduced=[];code_hashes=set();module_hashes=set()
    for r in selection['models']:
        run=ROOT/r['run_path'];cfg=read(run/'config.json');s=read(run/'metrics/summary.json')
        assert datetime.fromisoformat(read(run/'status.json')['ended_at_utc'])<datetime.fromisoformat(vstatus['started_at_utc'])
        assert sha256(ROOT/r['artifact'])==r['sha256'] and sha256(ROOT/r['model_artifact'])==r['model_sha256']
        state=torch.load(ROOT/r['model_artifact'],weights_only=True,map_location='cpu');last=torch.load(run/'artifacts/final_state.pt',weights_only=True,map_location='cpu')
        assert state['step']==last['step']==r['primary_step']==s['primary_step']==500
        assert all(torch.equal(v,last['model'][k]) for k,v in state['model'].items())
        model=SpatialBasis('quadratic',109);model.load_state_dict(state['model'])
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
        if not r['historical_training']:
            assert cfg['arm']==r['arm'] and cfg['warm_start']==opt.warm_path(r['seed'])
            init=torch.load(run/'artifacts/initial_optimizer.pt',weights_only=True,map_location='cpu')
            warm=torch.load(ROOT/opt.warm_path(r['seed']),weights_only=True,map_location='cpu')
            if r['arm'].startswith('carry'):
                assert init['state'].keys()==warm['optimizer']['state'].keys()
                for key,state0 in init['state'].items():
                    assert int(state0['step'])==500
                    for k in ('step','exp_avg','exp_avg_sq'):assert torch.equal(state0[k],warm['optimizer']['state'][key][k])
                assert {int(p['step']) for p in last['optimizer']['state'].values()}=={1000}
            else:
                assert not init['state'] and {int(p['step']) for p in last['optimizer']['state'].values()}=={500}
            assert init['param_groups'][0]['lr']==opt.learning_rate(r['arm'],0)
            points=read(run/'metrics/checkpoints.json')
            assert [p['step'] for p in points]==list(range(0,501,50)) and all(p['rank']==128 for p in points)
            code_hashes.add(sha256(run/'artifacts/code_snapshot/scripts/run_restart_training.py'))
            module_hashes.add(sha256(run/'artifacts/code_snapshot/src/maxwell_research/optimizer_restart.py'))
            preflight=read(ROOT/'research/experiments/E038P_restart_preflight/runs/E038P-20261201-001/metrics/one_step_checks.json')
            one=next(q for q in preflight if q['seed']==r['seed'] and q['arm']==r['arm'])
            assert abs(float(curve[1]['objective'])-one['after_one_step_loss'])<1e-10
            assert abs(float(curve[0]['parameter_update_norm'])-one['parameter_update_norm'])<1e-12
            assert abs(float(curve[0]['gradient_dot_direction'])-one['gradient_dot_direction'])<1e-9
        reproduced.append(dict(run_id=r['run_id'],arm=r['arm'],edge_relative_error=edge_error,loss_absolute_error=abs(value-state['loss']),
            best_loss_absolute_error=abs(best_value-best['loss']),primary_step=500))
    assert len(code_hashes)==len(module_hashes)==1
    theory=ROOT/'research/13_optimizer_restart_experiment.md'
    new_runs=[p.parent for p in (ROOT/'research/experiments').glob('E03[89]*/runs/*/status.json')]
    assert len(new_runs)==18 and all(sha256(p/'theory_snapshot'/theory.name)==sha256(theory) for p in new_runs)
    cfg=read(evaluation/'config.json');previous=ROOT/opt.PREVIOUS;cached=0
    for r in cfg['baseline_models']+selection['models']:
        if 'previous_id' in r:
            assert sha256(previous/f"artifacts/{r['previous_id']}_spectrum.npz")==sha256(evaluation/f"artifacts/{r['run_id']}_spectrum.npz");cached+=1
    assert cached==11 and sha256(previous/'artifacts/full_reference.npz')==sha256(evaluation/'artifacts/full_reference.npz')
    verify_statistics(evaluation)
    for stage in (2,3,4,5,6):
        for rel,expected in read(ROOT/f'research/results/stage{stage}_report_manifest.json').items():assert sha256(ROOT/rel)==expected
    tracked=subprocess.check_output(['git','ls-tree','-r','--name-only',opt.BASE,'research/experiments'],cwd=ROOT,text=True).splitlines()
    changed=subprocess.check_output(['git','diff','--name-only',opt.BASE,'--','research/experiments'],cwd=ROOT,text=True).splitlines()
    assert not set(tracked).intersection(changed)
    parsed=0
    for p in list((ROOT/'src').rglob('*.py'))+list((ROOT/'scripts').glob('*.py')):ast.parse(p.read_text(),filename=str(p));parsed+=1
    links=0
    for name in ('README.md','research/README.md','research/results/stage6_report.md','research/13_optimizer_restart_experiment.md'):
        path=ROOT/name;text=path.read_text();assert not any(ord(c)<32 and c not in '\n\r\t' for c in text)
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if target.startswith(('http:','https:','#')):continue
            assert (path.parent/target.split('#',1)[0]).exists(),target;links+=1
    result=dict(status='passed',date='2026-12-01',timezone='Asia/Shanghai',target_branch='research/maxwell-stage6',base_commit=opt.BASE,
        runs=runs,hash_entries_checked=hashes,model_reproductions=reproduced,identical_new_training_code=True,identical_restart_module=True,
        initial_and_final_optimizer_states_verified=True,fixed_step_500_models_verified=True,selection_frozen_before_test=True,
        reused_spectra_bytes_identical=True,cached_spectra_count=cached,paired_and_factorial_statistics_verified=True,
        theory_preregistration_unchanged=True,previous_78_runs_modified=False,maintained_python_files_parsed=parsed,maintained_links_checked=links,
        scope='Archive integrity and numerical reproduction; conditional optimizer formulas, no certified Lipschitz constant or continuous/contour spectrum certificate')
    dump(ROOT/'research/results/stage6_validation.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('runs','model_reproductions')},indent=2))


def verify_statistics(evaluation):
    models=read(evaluation/'metrics/summary.json')['models'];lookup={(r['arm'],r['seed']):r for r in models}
    keys=('max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point','max_matched_relative_eta_error');out=ROOT/'research/results'
    record_lookup={r['run_id']:r for r in opt.candidate_records(ROOT)}
    for row in csv_rows(out/'stage6_per_seed.csv'):
        run=ROOT/record_lookup[row['run_id']]['run_path'];curve=csv_rows(run/'metrics/training_curve.csv');loss0=float(curve[0]['objective'])
        values=dict(initial_objective=loss0,final_objective=float(curve[-1]['objective']),final_over_initial=float(curve[-1]['objective'])/loss0,
            maximum_first_ten_over_initial=max(float(p['objective']) for p in curve[1:11])/loss0,
            maximum_all_steps_over_initial=max(float(p['objective']) for p in curve)/loss0,
            maximum_objective_step=int(max(curve,key=lambda p:float(p['objective']))['step']),
            objective_increase_count=sum(float(b['objective'])>float(a['objective'])+1e-12 for a,b in zip(curve,curve[1:])))
        assert all(abs(float(row[k])-v)<1e-12 for k,v in values.items())
    for row in csv_rows(out/'stage6_aggregate.csv'):
        values=[r for r in models if r['arm']==row['arm']]
        for key in keys:
            x=[r[key] for r in values if r[key] is not None];assert int(row[key+'_available_count'])==len(x)
            if x:
                assert abs(float(row[key+'_mean'])-np.mean(x))<1e-12
                assert abs(float(row[key+'_sample_std'])-(np.std(x,ddof=1) if len(x)>1 else 0.))<1e-12
    pairs=csv_rows(out/'stage6_paired_differences.csv');assert len(pairs)==40
    for row in pairs:
        left,right=row['comparison'].split('_minus_');seed=int(row['seed'])
        for key in keys:
            a,b=lookup[left,seed][key],lookup[right,seed][key]
            if a is None or b is None:assert row[key]==''
            else:assert abs(float(row[key])-(a-b))<1e-12
    effects=csv_rows(out/'stage6_factorial_effects.csv');assert len(effects)==15
    for row in effects:
        seed=int(row['seed']);rh,rl,ch,cl=[lookup[a,seed] for a in opt.ARMS]
        for key in keys:
            if any(r[key] is None for r in (rh,rl,ch,cl)):assert row[key]=='';continue
            expected={'learning_rate_main':.5*((rl[key]-rh[key])+(cl[key]-ch[key])),
                'optimizer_state_main':.5*((ch[key]-rh[key])+(cl[key]-rl[key])),
                'interaction':(cl[key]-ch[key])-(rl[key]-rh[key])}[row['effect']]
            assert abs(float(row[key])-expected)<1e-12
    matched={(r['run_id'],int(r['predicted_index'])) for r in csv_rows(evaluation/'metrics/root_matching.csv')}
    extras=[r for r in csv_rows(evaluation/'metrics/root_residuals.csv') if (r['run_id'],int(r['predicted_index'])) not in matched]
    assert csv_rows(out/'stage6_extra_roots.csv')==extras and len(extras)==sum(r['extra_prediction_count'] for r in models)


if __name__=='__main__':main()
