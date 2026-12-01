"""E033: fresh source tests and persistent spectral benchmark after freezing."""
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
from maxwell_research.physics_training import DATA_REL,CACHE_REL,TEST_ETAS,initial_model_rel
import run_neural_evaluation as common

ROOT=Path(__file__).resolve().parents[1]
TRAINING=ROOT/"research/experiments/E032_physics_training/runs"
PREVIOUS=ROOT/"research/experiments/E031_neural_evaluation/runs/E031-20261201-001"


def freeze():
    path=ROOT/"research/results/stage3_selection.json"
    if path.exists():return path,json.loads(path.read_text())
    models=[];index=0
    for arm in ("fit","residual","stable"):
        for seed in range(101,106):
            index+=1;run=TRAINING/f"E032-20261201-{index:03d}"
            assert json.loads((run/"status.json").read_text())["state"]=="completed"
            summary=json.loads((run/"metrics/summary.json").read_text())
            assert summary["arm"]==arm and summary["seed"]==seed
            artifact=str((run/"artifacts/learned_basis.npz").relative_to(ROOT))
            models.append(dict(run_id=run.name,arm=arm,seed=seed,artifact=artifact,sha256=sha256(ROOT/artifact),
                               validation_max_rho_point=summary["validation_max_rho_point"]))
    scores={arm:float(np.mean([r["validation_max_rho_point"] for r in models if r["arm"]==arm]))
            for arm in ("residual","stable")}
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
    links="\n".join(f"- [{name}](theory_snapshot/{name})，SHA-256 `{sha256(ROOT/'research'/name)}`。"
        for name in ("09_physics_training_experiment.md","10_probe_coverage_theory.md","08_neural_spectral_evaluation.md",
                     "07_neural_basis_experiment.md","04_discrete_reference_theory.md"))
    return r"""# E033 第三轮冻结模型的完整源与谱评价

## 身份、模型、假设和完整证明

本报告按实验模板保存完整理论附件、算法、数据、指标及证据。下列固定快照含全部 Maxwell 方程、材料/区域/边界、空间与范数、实际神经公式、训练损失、N1–N6 的假设结论与完整证明；它们是本报告的不可变组成部分。

"""+links+r"""

Ω=(0,1)³，A=2I、N=16I、η=k²、主值平方根，604 个最低阶 Nédélec 边自由度，288 个边界自由度。最终方程为 2curl curl u−16ηu=0、curl curl v−ηv=0，传输条件为两场切向迹相同及 2curl u 与 curl v 的切向迹相同。源矩阵 L₀=K−ηM−iB、L₁=2K−16ηM−iB，完整载荷 JHg；G=K+M+B、H=JᵀBJ 定义 X 和边界范数，具体阻抗弱式与积分公式随附。

模型为二次神经元的实值兼容空间，保留全部边界提升，内部 128、总维数 416。fit/residual/stable 共 15 个模型和五个对应初始模型、同维 POD，共 21 个空间。训练和验证选择在测试前冻结，不重选种子或检查点。

## 新源测试、持续谱基准与复用

新源测试点为 1.28+0.07i、1.74−0.09i、2.34−0.27i，全部使用完整 288 维边界算子。三个点不用于训练、罚项或验证选择。第二轮同网格参考谱及矩形 (1.2,2.4)+i(−0.6,0.6) 已被查看，属于持续基准而非未知谱测试。

对新训练的 15 个模型，使用 08 的完整直接广义分解，逐个保存全部根、两个源谱及预测场。匹配相对 η 距离≤0.1，严格目标≤10⁻³，重复根按代数数目计数；保留漏根、额外根、全阶与降阶残差、两个迹诊断、源差/直接矩阵等价性。第一迹采用 H 范数，第二项仅是离散弱边界平衡，不冒充连续 L² 磁迹。个体重根特征场误差与几何重数未评估。

五个初始模型与 POD 的空间未变，因此其全部谱、源极点、根匹配与谱残差逐字节复用 E031 保存数据，并记录输入哈希及 reused 标记；它们在新源测试点的误差重新计算。全阶源极点和五个参考根同样复用固定矩阵的已有分解。复用成本不冒充重新计算，也不重新验证已经通过且未改变的代数系统。

## 指标、探测子空间与证明适用性

完整源指标 e_Q,j=∥(S_j−S̃_j)R_b⁻¹∥_{Q,2}/∥S_jR_b⁻¹∥_{Q,2}，Q∈{G,M,K,B}，∥Z∥_{Q,2}=sqrt(λ_max(Z*QZ))。保存绝对误差与分母，分母≤10⁻¹⁴时相对值为 null。边界扰动为 ρ_point=∥T_w⁻¹(T̃_w−T_w)∥₂，T_w=R_bJᵀ(S₁−S₀)R_b⁻¹。

额外区分 PH8 的固定探测空间与正交补。令 E_X=R(S−S̃)R_b⁻¹、S_X=RSR_b⁻¹，Π=ΩΩᵀ，则

$$e_{probe}=\|E_X\Omega\|_2/\|S_X\Omega\|_2,\qquad
e_{complement}=\|E_X(I-\Pi)\|_2/\|S_X(I-\Pi)\|_2.$$

两项在新 η 点求值，均不是训练损失；后者检验未训练的 256 维边界方向。分母处理同上。该诊断在查看新测试结果前设定，不改变原训练/选择规则。

保存全部 β_h/β_r、完整残差界、互易性、G Gram 条件数。N4/N5/N6 仅在相应可逆/正定假设成立的点适用；有限节点罚项不能排除整个矩形的极点。源矩形极点数量用完整浮点广义分解诊断，不能称区间认证。连续谱、全轮廓认证、材料/网格泛化均未执行。

## 冻结配置和归档

均值、样本标准差、最差值以及五种子配对差在阶段报告汇总。全部输入/输出、理论/源码 SHA-256、时间、日志、权重来源与选择规则保留。分项时间区分新源评价、新谱评价和缓存复用。

```json
"""+json.dumps(config,ensure_ascii=False,indent=2)+"\n```\n"


def work(run,config):
    t0=time.perf_counter()
    selection=json.loads((ROOT/config["selection_artifact"]).read_text())
    with np.load(ROOT/DATA_REL) as f:data={k:f[k] for k in f.files}
    with np.load(ROOT/CACHE_REL) as f:probes=f["probes"]
    with np.load(PREVIOUS/"artifacts/full_reference.npz") as f:
        reference=f["target_eigenvalues"]
        full_poles=[f["source_0_poles"],f["source_1_poles"]]
    shutil.copy2(PREVIOUS/"artifacts/full_reference.npz",run/"artifacts/full_reference.npz")
    Rbi,factors,caches=common.prepare_full_sources(data,etas=TEST_ETAS)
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
        sources=common.evaluate_sources_cached(P,data,Rbi,factors,caches,probes=probes)
        source_seconds=time.perf_counter()-start
        start=time.perf_counter()
        reused="previous_id" in model
        if reused:
            previous_id=model["previous_id"]
            spectral={key:previous_stats[previous_id][key] for key in spectral_keys}
            def old_rows(name):
                return [{k:v for k,v in r.items() if k not in ("run_id","family","seed")}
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
            "max_probe_source_error_X":max(r[f"source_{j}_probe_relative_error"] for r in sources for j in (0,1)),
            "max_probe_complement_source_error_X":max(r[f"source_{j}_probe_complement_relative_error"] for r in sources for j in (0,1)),
            "max_rho_point":max(r["rho_point"] for r in sources),
            "max_reciprocity_defect":max(r["reciprocity_defect"] for r in sources),
            "minimum_beta_reduced":min(r["minimum_beta_reduced"] for r in sources),
            "residual_bounds_cover":all(r["residual_bounds_cover"] for r in sources),
            "gram_condition":float(np.linalg.cond(P.T@data["G"]@P)),**spectral,
            "spectrum_reused_from_stage2":reused,"source_evaluation_seconds":source_seconds,
            "spectrum_or_copy_seconds":spectrum_seconds}
        summaries.append(summary);dump(run/"metrics/partial_models.json",summaries)
        for name,rows in (("models",summaries),("sources",source_rows),("root_matching",match_rows),("root_residuals",root_rows)):
            common.csv_write(run/f"metrics/{name}.csv",rows)
        print(summary,flush=True)
    result=dict(selected_physics_arm=selection["selected_physics_arm"],model_count=len(all_models),
        setup_seconds=setup_seconds,models=summaries,
        full_source_poles_in_rectangle=[int(np.sum(common.in_rectangle(z,common.RECTANGLE))) for z in full_poles],
        all_residual_bounds_cover=all(r["residual_bounds_cover"] for r in summaries),
        cached_spectra_count=sum(r["spectrum_reused_from_stage2"] for r in summaries))
    narrative="""## 实际结果和原始证据

全部 21 个冻结空间已在新源测试点评价；15 个新模型完成新的全矩阵谱/极点诊断，6 个未变基线复用原谱文件。指标为 metrics/models.csv、sources.csv、root_matching.csv、root_residuals.csv；全部广义根、源极点与归一化预测场在 artifacts/。

选择文件在测试前冻结，后续没有更换胜者或检查点。完整五种子均值、样本标准差、最差值与配对差在第三轮总报告由原始数据生成。无论测试是否改善，均不将 PH9 的探测空间误差界扩展到未训练方向，也不将六个节点的罚项当作全域证书。所有额外根、漏根和剩余源极点均需保留。
"""
    return result,narrative


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    path,selection=freeze();baseline=initial_models();rel=str(path.relative_to(ROOT))
    inputs=[DATA_REL,CACHE_REL,rel,str((PREVIOUS/"artifacts/full_reference.npz").relative_to(ROOT)),
            str((PREVIOUS/"metrics/summary.json").relative_to(ROOT))]
    inputs.extend(str((PREVIOUS/f"metrics/{name}.csv").relative_to(ROOT)) for name in ("root_matching","root_residuals"))
    inputs.extend(r["artifact"] for r in selection["models"])
    inputs.extend(r["artifact"] for r in baseline if r["artifact"] is not None)
    inputs.extend(str((PREVIOUS/f"artifacts/{r['previous_id']}_spectrum.npz").relative_to(ROOT)) for r in baseline)
    config=dict(selection_artifact=rel,selected_physics_arm=selection["selected_physics_arm"],
        baseline_models=baseline,test_etas=TEST_ETAS,rectangle=common.RECTANGLE,
        match_relative_eta_cutoff=.1,strict_relative_eta_threshold=1e-3,
        dtype="float64/complex128",input_artifacts=inputs)
    execute_run(ROOT,"E033_physics_evaluation",args.run_id,config,preregistration(config),work)
