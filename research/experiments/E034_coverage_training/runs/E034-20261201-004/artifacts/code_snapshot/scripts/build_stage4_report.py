"""Build fourth-round statistics, paired comparisons, figures, and report."""
import csv
import json
import os
from pathlib import Path
import numpy as np
os.environ.setdefault("MPLCONFIGDIR","/tmp/maxwell-stage4-matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from maxwell_research.archive import dump,sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results"
TRAIN=ROOT/"research/experiments/E034_coverage_training/runs"
EVAL=ROOT/"research/experiments/E035_coverage_evaluation/runs/E035-20261201-001"
ARMS=("fixed32","full","adaptive")
ZH={"initial":"第三轮初始模型","fixed32":"固定32方向","full":"完整288方向","adaptive":"自适应32→96方向","pod":"实值POD"}
LABELS={"initial":"Initial","fixed32":"Fixed 32","full":"Full 288","adaptive":"Adaptive","pod":"POD"}


def write_csv(path,rows):
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def main():
    assert json.loads((EVAL/"status.json").read_text())["state"]=="completed"
    evaluation=json.loads((EVAL/"metrics/summary.json").read_text())
    models=evaluation["models"]
    selection=json.loads((OUT/"stage4_selection.json").read_text())
    training=[];curves={arm:[] for arm in ARMS}
    for run in sorted(TRAIN.glob("E034-*")):
        assert json.loads((run/"status.json").read_text())["state"]=="completed"
        row=json.loads((run/"metrics/summary.json").read_text());row["run_id"]=run.name;training.append(row)
        curves[row["arm"]].append([r["common_objective"] for r in json.loads((run/"metrics/common_checkpoints.json").read_text())])
    assert len(training)==15 and len(models)==21
    aggregates=[]
    keys=("max_relative_source_error_X","max_probe_source_error_X","max_probe_complement_source_error_X",
          "max_rho_point","minimum_beta_reduced","root_count","strict_1e_minus_3_count",
          "missed_reference_count","extra_prediction_count","source_1_poles_in_rectangle",
          "max_matched_relative_eta_error","max_full_pencil_residual")
    for arm in ("initial",)+ARMS+("pod",):
        rows=[r for r in models if r["arm"]==arm]
        result={"arm":arm,"count":len(rows)}
        for key in keys:
            values=np.array([r[key] for r in rows],dtype=float)
            result.update({key+"_mean":float(values.mean()),key+"_sample_std":float(values.std(ddof=1)) if len(values)>1 else 0.,
                key+"_minimum":float(values.min()),key+"_maximum":float(values.max())})
        result["all_five_strict_roots_without_extras_count"]=sum(r["strict_1e_minus_3_count"]==5 and r["extra_prediction_count"]==0 for r in rows)
        result["pole_free_count"]=sum(r["source_0_poles_in_rectangle"]+r["source_1_poles_in_rectangle"]==0 for r in rows)
        aggregates.append(result)
    write_csv(OUT/"stage4_aggregate.csv",aggregates)
    aggregate={r["arm"]:r for r in aggregates}
    paired=[]
    for left,right in (("fixed32","initial"),("full","fixed32"),("adaptive","fixed32"),("adaptive","full")):
        for seed in range(101,106):
            a=next(r for r in models if r["arm"]==left and r["seed"]==seed)
            b=next(r for r in models if r["arm"]==right and r["seed"]==seed)
            paired.append(dict(comparison=f"{left}_minus_{right}",seed=seed,
                source_error_difference=a["max_relative_source_error_X"]-b["max_relative_source_error_X"],
                rho_difference=a["max_rho_point"]-b["max_rho_point"],
                material_pole_count_difference=a["source_1_poles_in_rectangle"]-b["source_1_poles_in_rectangle"],
                max_spectral_error_difference=a["max_matched_relative_eta_error"]-b["max_matched_relative_eta_error"]))
    write_csv(OUT/"stage4_paired_differences.csv",paired)
    paired_summary=[]
    for comparison in dict.fromkeys(r["comparison"] for r in paired):
        rows=[r for r in paired if r["comparison"]==comparison]
        result={"comparison":comparison}
        for key in ("source_error_difference","rho_difference","material_pole_count_difference","max_spectral_error_difference"):
            values=np.array([r[key] for r in rows]);result.update({key+"_mean":float(values.mean()),
                key+"_sample_std":float(values.std(ddof=1)),key+"_maximum":float(values.max()),
                key+"_improved_seeds":int(np.sum(values<0))})
        paired_summary.append(result)
    write_csv(OUT/"stage4_paired_summary.csv",paired_summary)
