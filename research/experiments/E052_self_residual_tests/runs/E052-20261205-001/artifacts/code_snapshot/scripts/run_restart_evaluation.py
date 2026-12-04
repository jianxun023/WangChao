"""E039: frozen optimizer-restart candidates on fresh sources and persistent spectrum."""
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
from maxwell_research.optimizer_restart import TEST_ETAS,PREVIOUS as PREVIOUS_REL,warm_path
from maxwell_research.spectral_goal import DATA_REL,CACHE_REL
import run_neural_evaluation as common

ROOT=Path(__file__).resolve().parents[1]
PREVIOUS=ROOT/PREVIOUS_REL


def freeze():
    path=ROOT/'research/results/stage6_selection.json'
    selection=json.loads(path.read_text())
    validation=ROOT/selection['validation_run']
    assert sha256(validation/'metrics/summary.json')==selection['validation_summary_sha256']
    assert sha256(validation/'output_manifest.json')==selection['validation_manifest_sha256']
    return path,selection


def initial_models():
    models=[dict(run_id="pod128",arm="pod",seed=None,artifact=None,previous_id="pod128")]
    for seed in range(101,106):
        run=(ROOT/warm_path(seed)).parents[1]
        artifact=str((run/"artifacts/learned_basis.npz").relative_to(ROOT))
        models.append(dict(run_id=f"initial-{seed}",arm="initial",seed=seed,artifact=artifact,
                           sha256=sha256(ROOT/artifact),previous_id=f"initial-{seed}"))
    return models


def preregistration(config):
    from run_restart_preflight import preregistration as shared
    return shared("E039 冻结优化重启模型的统一评价",config)+"\n26空间：20候选（5个历史RH、15个新增）、5初始和POD。15新空间分解，11不变谱逐字节复用E037。全部新源重算，额外根/漏根与误差一起保留。\n"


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
            "spectrum_reused_from_stage5":reused,"source_evaluation_seconds":source_seconds,
            "spectrum_or_copy_seconds":spectrum_seconds}
        summaries.append(summary);dump(run/"metrics/partial_models.json",summaries)
        for name,rows in (("models",summaries),("sources",source_rows),("root_matching",match_rows),("root_residuals",root_rows)):
            common.csv_write(run/f"metrics/{name}.csv",rows)
        print(summary,flush=True)
    result=dict(selected_arm=selection["selected_arm"],model_count=len(all_models),
        setup_seconds=setup_seconds,models=summaries,
        full_source_poles_in_rectangle=[int(np.sum(common.in_rectangle(z,common.RECTANGLE))) for z in full_poles],
        all_residual_bounds_cover=all(r["residual_bounds_cover"] for r in summaries),
        cached_spectra_count=sum(r["spectrum_reused_from_stage5"] for r in summaries))
    narrative="""## 实际结果与范围

全部26空间完成三个新源点评价；15个新增模型完成全矩阵谱/极点分解，11个不变空间逐字节复用E037。候选均为固定500步，未按测试改选状态。所有根、极点、场、原始源/边界误差、rho、残差界、匹配和额外/漏根及耗时保留。历史RH是已知对照，参考五根是已知持续基准，不是盲测。点态量和浮点无极点不等于全轮廓或连续谱认证。二因素配对统计由第六轮报告生成。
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
    inputs.extend(str((PREVIOUS/f"artifacts/{r['previous_id']}_spectrum.npz").relative_to(ROOT)) for r in baseline+selection["models"] if "previous_id" in r)
    inputs.extend([selection["validation_run"]+"/metrics/summary.json",selection["validation_run"]+"/output_manifest.json"])
    config=dict(selection_artifact=rel,selected_arm=selection["selected_arm"],
        baseline_models=baseline,test_etas=TEST_ETAS,rectangle=common.RECTANGLE,
        match_relative_eta_cutoff=.1,strict_relative_eta_threshold=1e-3,
        dtype="float64/complex128",input_artifacts=inputs)
    execute_run(ROOT,"E039_restart_evaluation",args.run_id,config,preregistration(config),work)
