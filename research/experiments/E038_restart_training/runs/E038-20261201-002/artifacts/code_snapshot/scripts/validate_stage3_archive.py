"""Integrity and reproducibility checks for the third research round."""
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
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values
from maxwell_research.physics_training import DATA_REL,CACHE_REL,tensor_cache,physical_losses,fitting_loss_from_edges

ROOT=Path(__file__).resolve().parents[1]


def main():
    checks=0;runs=[]
    for manifest in sorted((ROOT/"research/experiments").glob("*/runs/*/output_manifest.json")):
        run=manifest.parent;count=0
        for name in ("snapshot_manifest.json","output_manifest.json"):
            for relative,expected in json.loads((run/name).read_text()).items():
                assert sha256(run/relative)==expected,f"Immutable artifact changed: {run/relative}"
                count+=1
        provenance=json.loads((run/"provenance.json").read_text())
        for relative,expected in provenance.get("input_artifacts",{}).items():
            assert sha256(ROOT/relative)==expected,f"Input changed: {relative}"
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        runs.append(dict(run_id=run.name,checked_hash_entries=count,status="passed"));checks+=count
    assert len(runs)==39
    with (ROOT/"research/experiment_register.csv").open() as f:register=list(csv.DictReader(f))
    assert {r["run_id"] for r in register if r["status"]=="completed"}=={r["run_id"] for r in runs}
    selection=json.loads((ROOT/"research/results/stage3_selection.json").read_text())
    frozen=datetime.fromisoformat(selection["frozen_at_utc"])
    evaluation=ROOT/"research/experiments/E033_physics_evaluation/runs/E033-20261201-001"
    started=datetime.fromisoformat(json.loads((evaluation/"status.json").read_text())["started_at_utc"])
    assert frozen<started
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    with np.load(ROOT/DATA_REL) as f:data={k:f[k] for k in f.files}
    with np.load(ROOT/CACHE_REL) as f:cache={k:f[k] for k in f.files}
    tc=tensor_cache(data,cache);tensors=edge_tensors(data)
    reproductions=[];code_hashes=set();module_hashes=set();warm_hashes={}
    for record in selection["models"]:
        run=(ROOT/record["artifact"]).parents[1]
        config=json.loads((run/"config.json").read_text())
        status=json.loads((run/"status.json").read_text())
        assert datetime.fromisoformat(status["ended_at_utc"])<=frozen
        assert sha256(ROOT/record["artifact"])==record["sha256"]
        state=torch.load(run/"artifacts/model.pt",weights_only=True,map_location="cpu")
        model=SpatialBasis("quadratic",109);model.load_state_dict(state["model"])
        with torch.no_grad():
            F=edge_values(model,tensors);res,stab,_=physical_losses(F,tc)
            calculated=dict(fit=float(fitting_loss_from_edges(F,tc)),residual=float(res),stability=float(stab))
        with np.load(ROOT/record["artifact"]) as f:
            edge_error=float(np.linalg.norm(F.numpy()-f["F4"])/np.linalg.norm(f["F4"]))
        assert edge_error<1e-13
        final=json.loads((run/"metrics/final_objectives.json").read_text())
        max_error=max(abs(calculated[k]-final[k]) for k in calculated)
        assert max_error<1e-10
        expected=calculated["fit"] if config["arm"]=="fit" else calculated["residual"]+(calculated["stability"] if config["arm"]=="stable" else 0)
        assert abs(expected-state["loss"])<1e-10
        with (run/"metrics/training_curve.csv").open() as f:curve=list(csv.DictReader(f))
        assert len(curve)==501 and [int(r["step"]) for r in curve]==list(range(501))
        assert abs(min(float(r["objective"]) for r in curve)-state["loss"])<1e-14
        ranks=json.loads((run/"metrics/rank_checks.json").read_text())
        assert [r["step"] for r in ranks]==list(range(0,501,50)) and all(r["rank"]==128 for r in ranks)
        code_hashes.add(sha256(run/"artifacts/code_snapshot/scripts/run_physics_training.py"))
        module_hashes.add(sha256(run/"artifacts/code_snapshot/src/maxwell_research/physics_training.py"))
        warm_hashes.setdefault(config["seed"],set()).add(sha256(ROOT/config["warm_start"]))
        reproductions.append(dict(run_id=run.name,edge_relative_error=edge_error,maximum_objective_absolute_error=max_error,status="passed"))
    assert len(code_hashes)==len(module_hashes)==1
    assert len(warm_hashes)==5 and all(len(s)==1 for s in warm_hashes.values())
    eval_config=json.loads((evaluation/"config.json").read_text())
    previous=ROOT/"research/experiments/E031_neural_evaluation/runs/E031-20261201-001"
    for model in eval_config["baseline_models"]:
        assert sha256(previous/f"artifacts/{model['previous_id']}_spectrum.npz")==sha256(evaluation/f"artifacts/{model['run_id']}_spectrum.npz")
    assert sha256(previous/"artifacts/full_reference.npz")==sha256(evaluation/"artifacts/full_reference.npz")
    for name in ("stage2_report_manifest.json","stage3_report_manifest.json"):
        for relative,expected in json.loads((ROOT/"research/results"/name).read_text()).items():
            assert sha256(ROOT/relative)==expected
    groups=("E000_reference_audit","E010_structure_checks","E020_source_reduction","E029_neural_preflight","E030_neural_basis","E031_neural_evaluation")
    old_changes=subprocess.check_output(["git","diff","--name-only","3865c69","--"]+
        [f"research/experiments/{g}" for g in groups],cwd=ROOT,text=True)
    assert not old_changes.strip()
    parsed=0
    for path in list((ROOT/"src").rglob("*.py"))+list((ROOT/"scripts").glob("*.py")):
        ast.parse(path.read_text(),filename=str(path));parsed+=1
    links=0
    for name in ("README.md","research/README.md","research/results/stage3_report.md"):
        path=ROOT/name;contents=path.read_text()
        assert not any(ord(c)<32 and c not in '\n\r\t' for c in contents)
        for target in re.findall(r"\]\(([^)]+)\)",contents):
            if target.startswith(("http:","https:","#")):continue
            assert (path.parent/target.split('#',1)[0]).exists(),f"Broken link in {name}: {target}"
            links+=1
    result=dict(status="passed",date="2026-12-01",timezone="Asia/Shanghai",target_branch="research/maxwell-stage3",
        base_commit="3865c69225efe11ae4ee1ab50e79fd8f591dd097",runs=runs,hash_entries_checked=checks,
        model_reproductions=reproductions,identical_training_code=True,identical_physics_module=True,
        paired_initial_weights_identical=True,selection_frozen_before_test=True,
        reused_spectra_bytes_identical=True,previous_22_runs_modified=False,
        maintained_python_files_parsed=parsed,maintained_links_checked=links,
        scope="Integrity, deterministic model/loss reproduction, and implementation; no continuous-spectrum certification")
    dump(ROOT/"research/results/stage3_validation.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('runs','model_reproductions')},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
