"""Fourth-round archive integrity and deterministic numerical reproduction."""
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
from maxwell_research import boundary_coverage as bc

ROOT=Path(__file__).resolve().parents[1]
BASE="0ef7d9dcea1073129370f87e6cc52e29206c0112"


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
    assert len(runs)==56
    with (ROOT/"research/experiment_register.csv").open() as f:register=list(csv.DictReader(f))
    assert {r["run_id"] for r in register if r["status"]=="completed"}=={r["run_id"] for r in runs}
    selection=json.loads((ROOT/"research/results/stage4_selection.json").read_text())
    frozen=datetime.fromisoformat(selection["frozen_at_utc"])
    evaluation=ROOT/"research/experiments/E035_coverage_evaluation/runs/E035-20261201-001"
    assert frozen<datetime.fromisoformat(json.loads((evaluation/"status.json").read_text())["started_at_utc"])
    scores={arm:float(np.mean([r["validation_max_rho_point"] for r in selection["models"] if r["arm"]==arm])) for arm in ("full","adaptive")}
    assert scores==selection["validation_scores"]
    assert min(scores,key=lambda x:(scores[x],x))==selection["selected_physics_arm"]
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    with np.load(ROOT/bc.DATA_REL) as f:data=dict(f)
    with np.load(ROOT/bc.CACHE_REL) as f:old=dict(f)
    with np.load(ROOT/bc.COVERAGE_REL) as f:cache=dict(f)
    tc=bc.tensor_cache(data,old,cache);tensors=edge_tensors(data)
    reproduced=[];code_hashes=set();module_hashes=set();warms={};greedy_rows=[]
    for record in selection["models"]:
        run=(ROOT/record["artifact"]).parents[1]
        cfg=json.loads((run/"config.json").read_text());final=json.loads((run/"metrics/final_objectives.json").read_text())
        assert datetime.fromisoformat(json.loads((run/"status.json").read_text())["ended_at_utc"])<=frozen
        for key,h in (("artifact","sha256"),("model_artifact","model_sha256"),("directions_artifact","directions_sha256")):
            assert sha256(ROOT/record[key])==record[h]
        state=torch.load(run/"artifacts/model.pt",weights_only=True,map_location="cpu")
        model=SpatialBasis("quadratic",109);model.load_state_dict(state["model"])
        with np.load(run/"artifacts/best_directions.npz") as f:U=f["probes"]
        with torch.no_grad():
            F=edge_values(model,tensors);rf,st,_=bc.losses(F,tc,bc.full_projection(tc))
            ra,_,_=bc.losses(F,tc,bc.projected_cache(tc,U))
        calculated=dict(full_residual=float(rf),stability=float(st),active_residual=float(ra),common_objective=float(rf+st))
        error=max(abs(calculated[k]-final[k]) for k in calculated)
        assert error<1e-10 and abs(float(rf+st)-state["loss"])<1e-10
        with np.load(ROOT/record["artifact"]) as f:edge_error=float(la.norm(F.numpy()-f["F4"])/la.norm(f["F4"]))
        assert edge_error<1e-13
        points=json.loads((run/"metrics/common_checkpoints.json").read_text())
        assert [r["step"] for r in points]==list(range(0,501,50))
        best=min(points,key=lambda r:r["common_objective"])
        assert best["step"]==state["step"] and abs(best["common_objective"]-state["loss"])<1e-14
        with (run/"metrics/training_curve.csv").open() as f:curve=list(csv.DictReader(f))
        assert [int(r["step"]) for r in curve]==list(range(501))
        ranks=json.loads((run/"metrics/rank_checks.json").read_text())
        assert [r["step"] for r in ranks]==list(range(0,501,50)) and all(r["rank"]==128 for r in ranks)
        updates=json.loads((run/"metrics/direction_updates.json").read_text())
        if cfg["arm"]=="adaptive":
            assert [r["step"] for r in updates]==list(range(50,401,50))
            previous=old["probes"].astype(complex)
            for r in updates:
                with np.load(run/f"artifacts/directions_step_{r['step']:03d}.npz") as f:new=f["probes"];H=f["H"]
                assert la.norm(new[:,:previous.shape[1]]-previous)==0
                assert la.norm(new.conj().T@new-np.eye(new.shape[1]))<1e-10
                V=new[:,previous.shape[1]:];Iminus=np.eye(288)-previous@previous.conj().T
                lam=la.eigvalsh(Iminus@H@Iminus)
                expected=float(lam[-V.shape[1]:].sum()) if V.shape[1] else 0.
                measured=float(np.trace(V.conj().T@H@V).real)
                relative=abs(measured-expected)/max(abs(expected),1e-30)
                assert relative<1e-9 and la.eigvalsh(H)[0]>-1e-12
                greedy_rows.append(dict(run_id=run.name,step=r["step"],gain_relative_defect=relative))
                previous=new
            with np.load(run/"artifacts/final_directions.npz") as f:assert np.array_equal(previous,f["probes"])
        else:assert not updates
        code_hashes.add(sha256(run/"artifacts/code_snapshot/scripts/run_coverage_training.py"))
        module_hashes.add(sha256(run/"artifacts/code_snapshot/src/maxwell_research/boundary_coverage.py"))
        warms.setdefault(cfg["seed"],set()).add(sha256(ROOT/cfg["warm_start"]))
        reproduced.append(dict(run_id=run.name,edge_relative_error=edge_error,objective_absolute_error=error,best_step=state["step"]))
    assert len(code_hashes)==len(module_hashes)==1 and len(warms)==5 and all(len(v)==1 for v in warms.values())
    previous=ROOT/"research/experiments/E033_physics_evaluation/runs/E033-20261201-001"
    cfg=json.loads((evaluation/"config.json").read_text())
    for m in cfg["baseline_models"]:
        assert sha256(previous/f"artifacts/{m['previous_id']}_spectrum.npz")==sha256(evaluation/f"artifacts/{m['run_id']}_spectrum.npz")
    assert sha256(previous/"artifacts/full_reference.npz")==sha256(evaluation/"artifacts/full_reference.npz")
    for stage in (2,3,4):
        for rel,expected in json.loads((ROOT/f"research/results/stage{stage}_report_manifest.json").read_text()).items():assert sha256(ROOT/rel)==expected
    tracked=subprocess.check_output(["git","ls-tree","-r","--name-only",BASE,"research/experiments"],cwd=ROOT,text=True).splitlines()
    changed=subprocess.check_output(["git","diff","--name-only",BASE,"--","research/experiments"],cwd=ROOT,text=True).splitlines()
    assert not set(tracked).intersection(changed)
    parsed=0
    for p in list((ROOT/"src").rglob("*.py"))+list((ROOT/"scripts").glob("*.py")):
        ast.parse(p.read_text(),filename=str(p));parsed+=1
    links=0
    for name in ("README.md","research/README.md","research/results/stage4_report.md"):
        path=ROOT/name;content=path.read_text()
        assert not any(ord(c)<32 and c not in '\n\r\t' for c in content)
        for target in re.findall(r"\]\(([^)]+)\)",content):
            if target.startswith(("http:","https:","#")):continue
            assert (path.parent/target.split('#',1)[0]).exists(),target
            links+=1
    result=dict(status="passed",date="2026-12-01",timezone="Asia/Shanghai",target_branch="research/maxwell-stage4",base_commit=BASE,
        runs=runs,hash_entries_checked=hashes,model_reproductions=reproduced,greedy_reproductions=greedy_rows,
        identical_training_code=True,identical_coverage_module=True,paired_initial_weights_identical=True,
        common_checkpoint_selection_verified=True,selection_frozen_before_test=True,reused_spectra_bytes_identical=True,
        previous_39_runs_modified=False,maintained_python_files_parsed=parsed,maintained_links_checked=links,
        scope="Archive integrity, deterministic numerical reproduction and greedy optimality diagnostics; no interval or continuous-spectrum certificate")
    dump(ROOT/"research/results/stage4_validation.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('runs','model_reproductions','greedy_reproductions')},indent=2))


if __name__=="__main__":main()
