"""E037: fresh source tests and persistent spectral benchmark after freezing."""
import argparse
import csv
from datetime import datetime,timezone
import json
import shutil
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.neural_basis import physical_basis
from maxwell_research.spectral_goal import DATA_REL,CACHE_REL,TEST_ETAS,initial_model_rel,ARMS
import run_neural_evaluation as common

ROOT=Path(__file__).resolve().parents[1]
TRAINING=ROOT/"research/experiments/E036_goal_training/runs"
PREVIOUS=ROOT/"research/experiments/E035_coverage_evaluation/runs/E035-20261201-001"


def freeze():
    path=ROOT/"research/results/stage5_selection.json"
    if path.exists():return path,json.loads(path.read_text())
    models=[];index=0
    for arm in ARMS:
        for seed in range(101,106):
            index+=1;run=TRAINING/f"E036-20261201-{index:03d}"
            assert json.loads((run/"status.json").read_text())["state"]=="completed"
            summary=json.loads((run/"metrics/summary.json").read_text())
            assert summary["arm"]==arm and summary["seed"]==seed
            artifact=str((run/"artifacts/learned_basis.npz").relative_to(ROOT))
            models.append(dict(run_id=run.name,arm=arm,seed=seed,artifact=artifact,sha256=sha256(ROOT/artifact),
                               validation_max_rho_point=summary["validation_max_rho_point"],
                model_artifact=str((run/"artifacts/model.pt").relative_to(ROOT)),model_sha256=sha256(run/"artifacts/model.pt"),primary_step=summary["primary_step"]))
    scores={arm:float(np.mean([r["validation_max_rho_point"] for r in models if r["arm"]==arm]))
            for arm in ARMS}
    selection=dict(frozen_at_utc=datetime.now(timezone.utc).isoformat(),
        rule="minimum five-seed mean maximum validation rho_point; ties alphabetical",
        selected_physics_arm=min(scores,key=lambda arm:(scores[arm],arm)),validation_scores=scores,
        models=models,test_evaluated_at_freeze=False)
    dump(path,selection)
    return path,selection


def initial_models():
    models=[dict(run_id="pod128",arm="pod",seed=None,artifact=None,previous_id="pod128")]
    for seed in range(101,106):
        run=(ROOT/initial_model_rel(seed)).parents[1]
        artifact=str((run/"artifacts/learned_basis.npz").relative_to(ROOT))
        models.append(dict(run_id=f"initial-{seed}",arm="initial",seed=seed,artifact=artifact,
                           sha256=sha256(ROOT/artifact),previous_id=run.name))
    return models


def preregistration(config):
    from run_goal_preflight import preregistration as shared
    return shared("E037 冻结谱覆盖/边界目标模型的统一评价",config)+"\n本次26空间：20个第500步新模型、5个第四轮初始模型和POD。新源点评价完整288维输入；六个未变空间的谱文件精确复用E035，其余新分解。边界目标额外报告相对二范数；其训练Frobenius目标与点态逆放大rho分别解释。全部根、极点、场、匹配和残差保留。\n"


def work(run,config):
    t0=time.perf_counter()
    selection=json.loads((ROOT/config["selection_artifact"]).read_text())
    with np.load(ROOT/DATA_REL) as f:data={k:f[k] for k in f.files}
    with np.load(PREVIOUS/"artifacts/full_reference.npz") as f:
        reference=f["target_eigenvalues"]
        full_poles=[f["source_0_poles"],f["source_1_poles"]]
    shutil.copy2(PREVIOUS/"artifacts/full_reference.npz",run/"artifacts/full_reference.npz")
    Rbi,factors,caches=common.prepare_full_sources(data,etas=TEST_ETAS)
    for c in caches:c["boundary_norm_2"]=common.norm2(c["T"])
    Af,Bf=common.full_pencil(data)
    previous=json.loads((PREVIOUS/"metrics/summary.json").read_text())
    previous_stats={r["run_id"]:r for r in previous["models"]}
    previous_rows={}
    for name in ("root_matching","root_residuals"):
        with (PREVIOUS/f"metrics/{name}.csv").open() as f:previous_rows[name]=list(csv.DictReader(f))
    setup_seconds=time.perf_counter()-t0
    all_models=config["baseline_models"]+selection["models"]
    summaries=[];source_rows=[];root_rows=[];match_rows=[]
    spectral_keys=["root_count","reference_root_count","matched_count","strict_1e_minus_3_count",
        "missed_reference_count","extra_prediction_count","max_matched_relative_eta_error",
        "source_0_poles_in_rectangle","source_1_poles_in_rectangle","max_reduced_pencil_residual",
        "max_full_pencil_residual","max_pencil_boundary_equivalence_defect"]
    for model in all_models:
        if model["arm"]=="pod":P,internal,_,_=physical_basis(data["teacher"],data)
        else:
            assert sha256(ROOT/model["artifact"])==model["sha256"]
            with np.load(ROOT/model["artifact"]) as f:P=f["P"];internal=f["internal"]
        start=time.perf_counter()
        sources=common.evaluate_sources_cached(P,data,Rbi,factors,caches)
        for row,c in zip(sources,caches):
            row["boundary_operator_denominator"]=c["boundary_norm_2"]
            row["relative_boundary_operator_error"]=row["boundary_operator_error"]/c["boundary_norm_2"] if c["boundary_norm_2"]>1e-14 else None
        source_seconds=time.perf_counter()-start
        start=time.perf_counter()
        reused="previous_id" in model
        if reused:
            previous_id=model["previous_id"]
            spectral={key:previous_stats[previous_id][key] for key in spectral_keys}
            def old_rows(name):
                return [{k:v for k,v in r.items() if k not in ("run_id","family","seed","arm")}
                        for r in previous_rows[name] if r["run_id"]==previous_id]
            matching=old_rows("root_matching");roots=old_rows("root_residuals")
            shutil.copy2(PREVIOUS/f"artifacts/{previous_id}_spectrum.npz",run/f"artifacts/{model['run_id']}_spectrum.npz")
        else:
            matching,spectral,roots,arrays=common.spectral_evaluation(internal,P,data,reference,Af,Bf)
            np.savez_compressed(run/f"artifacts/{model['run_id']}_spectrum.npz",**arrays)
        spectrum_seconds=time.perf_counter()-start
        identity={key:model[key] for key in ("run_id","arm","seed")}
        for collection,target in ((sources,source_rows),(matching,match_rows),(roots,root_rows)):
            target.extend({**identity,**r} for r in collection)
        summary={**identity,"internal_rank":internal.shape[1],"total_dimension":P.shape[1],
            "max_relative_source_error_X":max(r["max_relative_source_error_X"] for r in sources),
            "max_relative_boundary_operator_error":max(r["relative_boundary_operator_error"] for r in sources) if all(r["relative_boundary_operator_error"] is not None for r in sources) else None,
            "max_rho_point":max(r["rho_point"] for r in sources),
            "max_reciprocity_defect":max(r["reciprocity_defect"] for r in sources),
            "minimum_beta_reduced":min(r["minimum_beta_reduced"] for r in sources),
            "residual_bounds_cover":all(r["residual_bounds_cover"] for r in sources),
            "gram_condition":float(np.linalg.cond(P.T@data["G"]@P)),**spectral,
            "spectrum_reused_from_stage4":reused,"source_evaluation_seconds":source_seconds,
            "spectrum_or_copy_seconds":spectrum_seconds}
        summaries.append(summary);dump(run/"metrics/partial_models.json",summaries)
        for name,rows in (("models",summaries),("sources",source_rows),("root_matching",match_rows),("root_residuals",root_rows)):
            common.csv_write(run/f"metrics/{name}.csv",rows)
        print(summary,flush=True)
    result=dict(selected_physics_arm=selection["selected_physics_arm"],model_count=len(all_models),
        setup_seconds=setup_seconds,models=summaries,
        full_source_poles_in_rectangle=[int(np.sum(common.in_rectangle(z,common.RECTANGLE))) for z in full_poles],
        all_residual_bounds_cover=all(r["residual_bounds_cover"] for r in summaries),
        cached_spectra_count=sum(r["spectrum_reused_from_stage4"] for r in summaries))
    narrative="""## 实际结果与范围

全部26个冻结空间完成新源评价，20个新模型完成全矩阵谱/极点诊断，六个不变空间精确复用第四轮谱文件。所有神经主模型均为第500步；没有按测试改选检查点或候选。

原始完整源/边界误差、rho、稳定常数、残差界、互易性、根匹配、额外/漏根、两源极点、完整/降阶谱残差和场均保存。二因素配对差及交互由第五轮报告统一汇总。持续五根是已知基准；点态逆扰动、浮点无极点均不等于连续谱或全轮廓认证。边界教师、缓存及不同计算成本明确保留。
"""
    return result,narrative


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    path,selection=freeze();baseline=initial_models();rel=str(path.relative_to(ROOT))
    inputs=[DATA_REL,CACHE_REL,rel,str((PREVIOUS/"artifacts/full_reference.npz").relative_to(ROOT)),
            str((PREVIOUS/"metrics/summary.json").relative_to(ROOT))]
    inputs.extend(str((PREVIOUS/f"metrics/{name}.csv").relative_to(ROOT)) for name in ("root_matching","root_residuals"))
    inputs.extend(r["artifact"] for r in selection["models"])
    inputs.extend(r["model_artifact"] for r in selection["models"])
    inputs.extend(r["artifact"] for r in baseline if r["artifact"] is not None)
    inputs.extend(str((PREVIOUS/f"artifacts/{r['previous_id']}_spectrum.npz").relative_to(ROOT)) for r in baseline)
    config=dict(selection_artifact=rel,selected_physics_arm=selection["selected_physics_arm"],
        baseline_models=baseline,test_etas=TEST_ETAS,rectangle=common.RECTANGLE,
        match_relative_eta_cutoff=.1,strict_relative_eta_threshold=1e-3,
        dtype="float64/complex128",input_artifacts=inputs)
    execute_run(ROOT,"E037_goal_evaluation",args.run_id,config,preregistration(config),work)
