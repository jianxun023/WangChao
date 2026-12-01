"""Verify immutable runs, frozen neural models, and reporting consistency."""
import ast
import csv
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import torch
from maxwell_research.archive import dump,sha256
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values

ROOT=Path(__file__).resolve().parents[1]


def main():
    runs=[];checks=0
    for manifest in sorted((ROOT/"research/experiments").glob("*/runs/*/output_manifest.json")):
        run=manifest.parent;count=0
        for name in ("snapshot_manifest.json","output_manifest.json"):
            for relative,expected in json.loads((run/name).read_text()).items():
                path=run/relative
                assert path.is_file(),f"Missing {path}"
                assert sha256(path)==expected,f"Changed immutable artifact {path}"
                count+=1
        for relative,expected in json.loads((run/"provenance.json").read_text()).get("input_artifacts",{}).items():
            assert sha256(ROOT/relative)==expected,f"Input artifact changed: {relative}"
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        runs.append(dict(run_id=run.name,checked_hash_entries=count,status="passed"));checks+=count
    assert len(runs)==22
    with (ROOT/"research/experiment_register.csv").open() as f:register=list(csv.DictReader(f))
    assert {r["run_id"] for r in register if r["status"]=="completed"}=={r["run_id"] for r in runs}
    source_files=list((ROOT/"src").rglob("*.py"))+list((ROOT/"scripts").glob("*.py"))
    for path in source_files:ast.parse(path.read_text(),filename=str(path))
    selection=json.loads((ROOT/"research/results/stage2_selection.json").read_text())
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    with np.load(ROOT/"research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz") as f:
        data={key:f[key] for key in f.files}
    tensors=edge_tensors(data)
    reproduction=[];training_code_hashes=set();module_hashes=set()
    for record in selection["models"]:
        run=(ROOT/record["artifact"]).parents[1]
        config=json.loads((run/"config.json").read_text())
        state=torch.load(run/"artifacts/model.pt",map_location="cpu",weights_only=True)
        model=SpatialBasis(config["family"],config["width"],config["p"])
        model.load_state_dict(state["model"])
        with torch.no_grad():F=edge_values(model,tensors).numpy()
        with np.load(ROOT/record["artifact"]) as f:
            error=float(np.linalg.norm(F-f["F4"])/np.linalg.norm(f["F4"]))
        assert error<1e-13
        assert sha256(ROOT/record["artifact"])==record["sha256"]
        with (run/"metrics/training_curve.csv").open() as f:curve=list(csv.DictReader(f))
        assert len(curve)==1001 and [int(r["step"]) for r in curve]==list(range(1001))
        assert abs(min(float(r["loss"]) for r in curve)-state["loss"])<1e-14
        training_code_hashes.add(sha256(run/"artifacts/code_snapshot/scripts/run_neural_training.py"))
        module_hashes.add(sha256(run/"artifacts/code_snapshot/src/maxwell_research/neural_basis.py"))
        reproduction.append(dict(run_id=run.name,edge_coefficients_relative_difference=error,status="passed"))
    assert len(training_code_hashes)==len(module_hashes)==1
    for relative,expected in json.loads((ROOT/"research/results/stage2_report_manifest.json").read_text()).items():
        assert sha256(ROOT/relative)==expected
    report=json.loads((ROOT/"research/results/stage2_summary.json").read_text())
    assert report["all_full_rank"] and report["all_residual_bounds_cover"]
    assert report["max_boundary_equivalence_defect"]<1e-10
    assert report["max_reciprocity_defect"]<1e-10
    historical=subprocess.check_output(["git","diff","--name-only","8cd4fac","--",
        "research/experiments/E000_reference_audit","research/experiments/E010_structure_checks",
        "research/experiments/E020_source_reduction"],cwd=ROOT,text=True)
    assert not historical.strip(),"First-round runs changed"
    links_checked=0
    maintained=[ROOT/"README.md",ROOT/"research/README.md",ROOT/"research/results/stage2_report.md"]
    for path in maintained:
        for target in re.findall(r"\]\(([^)]+)\)",path.read_text()):
            if target.startswith(("http:","https:","#")):continue
            target=target.split("#",1)[0]
            assert (path.parent/target).exists(),f"Broken link {path}: {target}"
            links_checked+=1
    result={"status":"passed","date":"2026-12-01","timezone":"Asia/Shanghai",
            "base_commit":"8cd4facdb82e5ce3f8804244da7d1d2c1a5ef23f",
            "target_branch":"research/maxwell-stage2","runs":runs,
            "hash_entries_checked":checks,"model_reproductions":reproduction,
            "identical_training_code_across_seeds":True,"identical_neural_module_across_seeds":True,
            "original_run_files_modified":False,"maintained_python_files_parsed":len(source_files),
            "maintained_links_checked":links_checked,
            "scope":"Artifact integrity and implementation checks; not continuous-spectrum certification"}
    dump(ROOT/"research/results/stage2_validation.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('runs','model_reproductions')},ensure_ascii=False,indent=2))


if __name__=="__main__":main()
