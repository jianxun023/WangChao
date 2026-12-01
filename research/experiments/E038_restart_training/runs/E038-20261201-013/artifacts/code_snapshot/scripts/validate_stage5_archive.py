"""Fifth-round archive integrity and deterministic numerical reproduction."""
import ast
import csv
from datetime import datetime
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import dump,sha256
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values
from maxwell_research import spectral_goal as sg

ROOT=Path(__file__).resolve().parents[1]
BASE="60b5944dbf59c890a2a03e726c55a00685555b2f"


def main():
    runs=[];hashes=0
    for manifest in sorted((ROOT/"research/experiments").glob("*/runs/*/output_manifest.json")):
        run=manifest.parent;count=0
        for name in ("snapshot_manifest.json","output_manifest.json"):
            for rel,expected in json.loads((run/name).read_text()).items():
                assert sha256(run/rel)==expected,f"Changed archive {run/rel}"
                count+=1
        for rel,expected in json.loads((run/"provenance.json").read_text()).get("input_artifacts",{}).items():
            assert sha256(ROOT/rel)==expected,f"Changed input {rel}"
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        runs.append(dict(run_id=run.name,checked_hash_entries=count,status="passed"));hashes+=count
    assert len(runs)==78
    with (ROOT/"research/experiment_register.csv").open() as f:register=list(csv.DictReader(f))
    assert {r["run_id"] for r in register if r["status"]=="completed"}=={r["run_id"] for r in runs}
    selection=json.loads((ROOT/"research/results/stage5_selection.json").read_text())
    frozen=datetime.fromisoformat(selection["frozen_at_utc"])
    evaluation=ROOT/"research/experiments/E037_goal_evaluation/runs/E037-20261201-001"
    assert frozen<datetime.fromisoformat(json.loads((evaluation/"status.json").read_text())["started_at_utc"])
    scores={arm:float(np.mean([r["validation_max_rho_point"] for r in selection["models"] if r["arm"]==arm])) for arm in sg.ARMS}
    assert scores==selection["validation_scores"]
    assert min(scores,key=lambda x:(scores[x],x))==selection["selected_physics_arm"]
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    with np.load(ROOT/sg.DATA_REL) as f:data=dict(f)
    with np.load(ROOT/sg.CACHE_REL) as f:old=dict(f)
    cases=sg.load_cases(ROOT);tcs={d:sg.tensor_cache(data,old,cases,d) for d in sg.DOMAINS};tensors=edge_tensors(data)
    reproduced=[];code_hashes=set();module_hashes=set();warms={}
    for record in selection["models"]:
        run=(ROOT/record["artifact"]).parents[1]
        cfg=json.loads((run/"config.json").read_text());final=json.loads((run/"metrics/final_objectives.json").read_text())
        assert datetime.fromisoformat(json.loads((run/"status.json").read_text())["ended_at_utc"])<=frozen
        for key,h in (("artifact","sha256"),("model_artifact","model_sha256")):
            assert sha256(ROOT/record[key])==record[h]
        state=torch.load(run/"artifacts/model.pt",weights_only=True,map_location="cpu")
        last=torch.load(run/"artifacts/final_state.pt",weights_only=True,map_location="cpu")
        assert state["step"]==last["step"]==record["primary_step"]==500
        assert all(torch.equal(state["model"][k],last["model"][k]) for k in state["model"])
        model=SpatialBasis("quadratic",109);model.load_state_dict(state["model"])
        calculated={}
        with torch.no_grad():
            F=edge_values(model,tensors)
            for domain,tc in tcs.items():
                vals,d=sg.losses(F,tc)
                for name in ("residual","boundary"):calculated[name+"_"+domain]=float(vals[name])
            calculated["stability"]=float(vals["stability"])
        error=max(abs(calculated[k]-final[k]) for k in calculated)
        assert error<1e-10 and abs(calculated[cfg["arm"]]+calculated["stability"]-state["loss"])<1e-10
        with np.load(ROOT/record["artifact"]) as f:edge_error=float(la.norm(F.numpy()-f["F4"])/la.norm(f["F4"]))
        assert edge_error<1e-13
        points=json.loads((run/"metrics/cross_objectives.json").read_text())
        assert [r["step"] for r in points]==list(range(0,501,50))
        assert all(abs(points[-1][k]-final[k])<1e-12 for k in calculated)
        with (run/"metrics/training_curve.csv").open() as f:curve=list(csv.DictReader(f))
        assert [int(r["step"]) for r in curve]==list(range(501))
        assert abs(float(curve[-1]["objective"])-state["loss"])<1e-14
        best=torch.load(run/"artifacts/best_own_objective.pt",weights_only=True,map_location="cpu")
        point=min(curve,key=lambda r:float(r["objective"]))
        assert int(point["step"])==best["step"] and abs(float(point["objective"])-best["loss"])<1e-14
        model.load_state_dict(best["model"])
        with torch.no_grad():
            bv,_=sg.losses(edge_values(model,tensors),tcs[cfg["domain"]],cfg["objective"])
            best_reproduced=float(bv[cfg["objective"]]+bv["stability"])
        assert abs(best_reproduced-best["loss"])<1e-10
        ranks=json.loads((run/"metrics/rank_checks.json").read_text())
        assert [r["step"] for r in ranks]==list(range(0,501,50)) and all(r["rank"]==128 for r in ranks)
        assert cfg["training_etas"]==[list(sg.ETAS[i]) for i in sg.DOMAINS[cfg["domain"]]]
        code_hashes.add(sha256(run/"artifacts/code_snapshot/scripts/run_goal_training.py"))
        module_hashes.add(sha256(run/"artifacts/code_snapshot/src/maxwell_research/spectral_goal.py"))
        warms.setdefault(cfg["seed"],set()).add(sha256(ROOT/cfg["warm_start"]))
        reproduced.append(dict(run_id=run.name,edge_relative_error=edge_error,objective_absolute_error=error,primary_step=500,
            diagnostic_best_step=best["step"],diagnostic_best_loss_error=abs(best_reproduced-best["loss"])))
    assert len(code_hashes)==len(module_hashes)==1 and len(warms)==5 and all(len(v)==1 for v in warms.values())
    previous=ROOT/"research/experiments/E035_coverage_evaluation/runs/E035-20261201-001"
    cfg=json.loads((evaluation/"config.json").read_text())
    for m in cfg["baseline_models"]:
        assert sha256(previous/f"artifacts/{m['previous_id']}_spectrum.npz")==sha256(evaluation/f"artifacts/{m['run_id']}_spectrum.npz")
    assert sha256(previous/"artifacts/full_reference.npz")==sha256(evaluation/"artifacts/full_reference.npz")
    evaluated=json.loads((evaluation/'metrics/summary.json').read_text())['models']
    lookup={(r['arm'],r['seed']):r for r in evaluated}
    measure_names=('max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point','max_matched_relative_eta_error')
    with (ROOT/'research/results/stage5_factorial_effects.csv').open() as f:effects=list(csv.DictReader(f))
    assert len(effects)==15
    for row in effects:
        seed=int(row['seed']);ru,rv,tu,tv=[lookup[a,seed] for a in sg.ARMS]
        for k in measure_names:
            if any(r[k] is None for r in (ru,rv,tu,tv)):
                assert row[k]=='';continue
            expected={'coverage_main':.5*((rv[k]-ru[k])+(tv[k]-tu[k])),
                'objective_main':.5*((tu[k]-ru[k])+(tv[k]-rv[k])),
                'interaction':(tv[k]-tu[k])-(rv[k]-ru[k])}[row['effect']]
            assert abs(float(row[k])-expected)<1e-12
    with (ROOT/'research/results/stage5_paired_differences.csv').open() as f:pairs=list(csv.DictReader(f))
    assert len(pairs)==40
    for row in pairs:
        left,right=row['comparison'].split('_minus_');seed=int(row['seed'])
        for k in measure_names:
            a,b=lookup[left,seed][k],lookup[right,seed][k]
            if a is None or b is None:assert row[k]==''
            else:assert abs(float(row[k])-(a-b))<1e-12
    with (ROOT/'research/results/stage5_aggregate.csv').open() as f:agg=list(csv.DictReader(f))
    for row in agg:
        values=[r for r in evaluated if r['arm']==row['arm']]
        for k in measure_names:
            data_values=[r[k] for r in values if r[k] is not None]
            assert int(row[k+'_available_count'])==len(data_values)
            if data_values:
                assert abs(float(row[k+'_mean'])-np.mean(data_values))<1e-12
                assert abs(float(row[k+'_sample_std'])-(np.std(data_values,ddof=1) if len(data_values)>1 else 0.))<1e-12
    with (ROOT/'research/results/stage5_optimization_diagnostics.csv').open() as f:optimization=list(csv.DictReader(f))
    assert len(optimization)==20
    for row in optimization:
        run=ROOT/'research/experiments/E036_goal_training/runs'/row['run_id']
        with (run/'metrics/training_curve.csv').open() as f:curve=list(csv.DictReader(f))
        loss0=float(curve[0]['objective'])
        expected=dict(initial_own_objective=loss0,step_1_own_objective=float(curve[1]['objective']),
            step_1_over_initial=float(curve[1]['objective'])/loss0,
            max_steps_1_to_10_over_initial=max(float(p['objective']) for p in curve[1:11])/loss0,
            maximum_stability_penalty=max(float(p['stability']) for p in curve),
            maximum_unclipped_gradient_norm=max(float(p['gradient_norm']) for p in curve if p['gradient_norm']),
            best_diagnostic_step=int(min(curve,key=lambda p:float(p['objective']))['step']),
            final_over_initial=float(curve[-1]['objective'])/loss0)
        assert all(abs(float(row[k])-v)<1e-12 for k,v in expected.items())
    with (evaluation/'metrics/root_matching.csv').open() as f:matched={(r['run_id'],int(r['predicted_index'])) for r in csv.DictReader(f)}
    with (evaluation/'metrics/root_residuals.csv').open() as f:raw_roots=list(csv.DictReader(f))
    with (ROOT/'research/results/stage5_extra_roots.csv').open() as f:extra_roots=list(csv.DictReader(f))
    expected_extra=[r for r in raw_roots if (r['run_id'],int(r['predicted_index'])) not in matched]
    assert extra_roots==expected_extra
    assert len(extra_roots)==sum(r['extra_prediction_count'] for r in evaluated)
    for stage in (2,3,4,5):
        for rel,expected in json.loads((ROOT/f"research/results/stage{stage}_report_manifest.json").read_text()).items():assert sha256(ROOT/rel)==expected
    tracked=subprocess.check_output(["git","ls-tree","-r","--name-only",BASE,"research/experiments"],cwd=ROOT,text=True).splitlines()
    changed=subprocess.check_output(["git","diff","--name-only",BASE,"--","research/experiments"],cwd=ROOT,text=True).splitlines()
    assert not set(tracked).intersection(changed)
    parsed=0
    for p in list((ROOT/"src").rglob("*.py"))+list((ROOT/"scripts").glob("*.py")):
        ast.parse(p.read_text(),filename=str(p));parsed+=1
    links=0
    for name in ("README.md","research/README.md","research/results/stage5_report.md"):
        path=ROOT/name;content=path.read_text()
        assert not any(ord(c)<32 and c not in '\n\r\t' for c in content)
        for target in re.findall(r"\]\(([^)]+)\)",content):
            if target.startswith(("http:","https:","#")):continue
            assert (path.parent/target.split('#',1)[0]).exists(),target
            links+=1
    result=dict(status="passed",date="2026-12-01",timezone="Asia/Shanghai",target_branch="research/maxwell-stage5",base_commit=BASE,
        runs=runs,hash_entries_checked=hashes,model_reproductions=reproduced,
        identical_training_code=True,identical_goal_module=True,paired_initial_weights_identical=True,
        fixed_step_500_primary_models_verified=True,selection_frozen_before_test=True,reused_spectra_bytes_identical=True,
        paired_and_factorial_statistics_verified=True,
        posthoc_optimization_diagnostics_verified=True,
        extra_roots_explicitly_retained=True,
        previous_56_runs_modified=False,maintained_python_files_parsed=parsed,maintained_links_checked=links,
        scope="Archive integrity, final and diagnostic-best model/loss reproduction, frozen factorial design; no interval or continuous-spectrum certificate")
    dump(ROOT/"research/results/stage5_validation.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('runs','model_reproductions')},indent=2))


if __name__=="__main__":main()
