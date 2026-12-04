"""E054: paired 576/609 spaces; seal local predictions before global controls."""
import argparse,json,time
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.projection_diagnostics import context,score_saved_spectrum,DATA,REF,E044,E045
from maxwell_research.nedelec import assemble,load_mesh
from maxwell_research.local_test_spaces import native_context,local_spaces,coarse_space,factor_spaces,apply_local,balanced_action
from maxwell_research.u0_diagnostics import coupled_pencil
from run_u1_projection_diagnostic import select
from run_u1_local_tests import union_csv
from run_u1_structured_spaces import representation_bounds
from run_neural_evaluation import csv_write,match_roots
from u1_run_documentation import preregister

ROOT=Path(__file__).resolve().parents[1]
E048="research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
E053="research/experiments/E053_structured_trial_spaces/runs/E053-20261205-001"
OUT=ROOT/"research/results/u1_enriched_local_20261205"
METHODS=["galerkin","local_o25","balanced_o25_c0","balanced_o25_c1","exact_sparse"]
GEN_INPUTS=[DATA,E048+"/artifacts/coordinate_system.npz",E053+"/artifacts/spaces/space_100.npz"]
PROOFS=["26_u1_enriched_local_tests.md","25_u1_structured_space_diagnostic.md","21_u1_local_test_spaces.md",
        "20_u1_field_metrics.md","18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md",
        "16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]


def config():
    return dict(phase="U1_enriched_local",dimensions=[576,609],methods=METHODS,planned_cases=10,
                mesh_level=2,axis_spacing_h=.25,overlap=.25,coarse_levels=[0,1],shift=[1.8,.08],
                rectangle=[1.2,2.4,-.6,.6],eta_target=.001,field_subspace_target=.01,individual_field_target=.01,
                matching_cutoff=.1,relative_inverse_floor=1e-12,basis_rank_floor=1e-12,
                representation_rank_floor=1e-10,structural_tolerance=1e-9,timing_repeats=3,local_sweeps=1,
                regression_eta_tolerance=1e-8,regression_field_tolerance=1e-6,
                new_training=False,deterministic=True,dtype="float64/complex128",
                local_generation_uses_reference=False,exact_controls_after_local_seal=True,
                generation_inputs=GEN_INPUTS,
                input_artifacts=[*GEN_INPUTS,REF,E044+"/artifacts/dictionary.npz",E044+"/artifacts/control_global.npz",
                                 E045+"/artifacts/coupled_q64.npz",E048+"/metrics/summary.json",E053+"/metrics/summary.json",
                                 E053+"/output_manifest.json","research/results/u1_enriched_local_20261205/baseline_runs.json"])


def seal(run,name,folders,extra):
    d=dict(sealed_at_utc=datetime.now(timezone.utc).isoformat(),reference_fields_decoded=False,
           files={str(p.relative_to(run)):sha256(p) for folder in folders for p in sorted(folder.rglob("*")) if p.is_file()},**extra)
    dump(run/name,d);return d


def setup_without_reference(run,cfg):
    folder=run/"artifacts/setup";folder.mkdir();tick=time.perf_counter()
    with np.load(ROOT/DATA) as f:data={k:f[k] for k in ("K","M","D","interior","boundary")}
    with np.load(ROOT/GEN_INPUTS[1]) as f:mat={k:f[k] for k in ("A","B","Q","C1","C0")}
    with np.load(ROOT/GEN_INPUTS[2]) as f:added=f["added"]
    spaces={576:mat["Q"],609:np.column_stack((mat["Q"],added))}
    G=data["K"]+data["M"];ctx=dict(data=data,G=G,C1=mat["C1"],C0=mat["C0"])
    for r,Q in spaces.items():
        assert Q.shape==(866,r) and la.norm(Q.T@Q-np.eye(r))<1e-9
        assert la.norm((mat["C1"]@Q)[data["boundary"]]-(mat["C0"]@Q)[data["boundary"]])<1e-9
        assert max(la.norm(data["D"].T@data["M"]@mat[k]@Q) for k in ("C1","C0"))<1e-9
        np.savez_compressed(folder/f"trial_{r}.npz",Q=Q)
    input_seconds=time.perf_counter()-tick;tick=time.perf_counter()
    system=assemble(*load_mesh(ROOT/"reference/matlab_3d",cfg["mesh_level"]));native=native_context(ctx)
    Af,Bf=coupled_pencil(system.K,system.M,native["J1"],native["J0"])
    assert la.norm(system.K.toarray()-data["K"])/max(la.norm(data["K"]),1.)<1e-12
    assert la.norm(system.M.toarray()-data["M"])/max(la.norm(data["M"]),1.)<1e-12
    assert la.norm(native["C"].T@Af@native["C"]-mat["A"])/max(la.norm(mat["A"]),1.)<1e-12
    assert la.norm(native["C"].T@Bf@native["C"]-mat["B"])/max(la.norm(mat["B"]),1.)<1e-12
    L=(mat["A"]-complex(*cfg["shift"])*mat["B"]).conj().T
    Ln=(Af-complex(*cfg["shift"])*Bf).conj().T.tocsc();native_seconds=time.perf_counter()-tick
    patches,artifact,patch_rows,rank,seconds=local_spaces(system,ctx,native,cfg["overlap"])
    local,checks,cost=factor_spaces(patches,L,cfg["relative_inverse_floor"])
    factors={"local":local};setup={"local":dict(geometry_seconds=seconds,union_dimension=rank,**cost)}
    block_checks=[dict(family="local",**c) for c in checks];coarse_checks=[]
    np.savez_compressed(folder/"patches.npz",**artifact);csv_write(folder/"patches.csv",patch_rows)
    for level in cfg["coarse_levels"]:
        V,artifact,checks,seconds=coarse_space(ROOT,level,system,ctx,native)
        assert V.shape[1]==(20 if level==0 else 122)
        fac,bc,cost=factor_spaces([V],L,cfg["relative_inverse_floor"]);key=f"c{level}"
        factors[key]=fac;setup[key]=dict(geometry_seconds=seconds,dimension=V.shape[1],**cost)
        block_checks.extend(dict(family=key,**c) for c in bc);coarse_checks.append(checks)
        np.savez_compressed(folder/f"coarse_{key}.npz",**artifact)
    csv_write(folder/"coarse_checks.csv",coarse_checks);csv_write(folder/"block_checks.csv",block_checks)
    common=dict(input_space_seconds=input_seconds,native_assembly_seconds=native_seconds)
    dump(folder/"costs.json",dict(common=common,setup=setup))
    return data,mat,spaces,native,L,Ln,factors,setup,block_checks,common


def make_prediction(run,cfg,mat,Q,method,action,preparation,folder,V0=None,invalid=False):
    r=Q.shape[1];name=f"r{r}_{method}";L=(mat["A"]-complex(*cfg["shift"])*mat["B"]).conj().T
    spec=dict(case_id=name,method=method,final_dofs=r,p1=256+(r-576),p0=256,q=64,
              preparation_seconds=preparation,status="completed",meets_accuracy=False,meets_two_field_accuracy=False)
    if invalid:
        spec["status"]="failed_local_inverse";dump(folder/f"{name}_spec.json",spec);return spec
    timings=[];first=None
    for repeat in range(cfg["timing_repeats"]):
        tick=time.perf_counter();Y=action(Q);action_seconds=time.perf_counter()-tick
        tick=time.perf_counter();P=la.qr(Y,mode="economic")[0];qr_seconds=time.perf_counter()-tick
        if first is None:first=Y,P
        diff=float(la.norm(Y-first[0])/max(la.norm(first[0]),1.));assert diff<1e-10
        timings.append(dict(case_id=name,repeat=repeat,action_seconds=action_seconds,qr_seconds=qr_seconds,
                            total_seconds=action_seconds+qr_seconds,repeat_relative_difference=diff))
    Y,P=first;tick=time.perf_counter();sv=la.svdvals(Y);rank=int(np.sum(sv>cfg["basis_rank_floor"]*sv[0])) if sv[0]>0 else 0
    check=dict(case_id=name,basis_rank=rank,raw_relative_sigma=float(sv[-1]/sv[0]) if sv[0]>0 else 0.,
               raw_adjoint_relative_residual=float(la.norm(L@Y-Q)/la.norm(Q)),anchor_beta=None,anchor_relative_sigma=None,
               normalized_adjoint_residual_norm=None,normalized_projected_residual_defect=None,
               gram_defect=None,coarse_balance_relative_defect=None)
    if rank==r:
        check["gram_defect"]=float(la.norm(P.conj().T@P-np.eye(r)));assert check["gram_defect"]<1e-9
        anchor=P.conj().T@L.conj().T@Q;sa=la.svdvals(anchor)
        check.update(anchor_beta=float(sa[-1]),anchor_relative_sigma=float(sa[-1]/sa[0]))
        if check["anchor_relative_sigma"]>cfg["relative_inverse_floor"]:
            normalized=la.solve(anchor.conj(),P.T).T;res=L@normalized-Q
            check["normalized_adjoint_residual_norm"]=float(la.svdvals(res)[0])
            check["normalized_projected_residual_defect"]=float(la.norm(Q.T@res)/max(la.norm(L)*la.norm(normalized),1.))
            assert check["normalized_projected_residual_defect"]<1e-9
        if V0 is not None:
            check["coarse_balance_relative_defect"]=float(la.norm(V0.conj().T@(Q-L@Y))/max(la.norm(L)*la.norm(Y),1.))
            assert check["coarse_balance_relative_defect"]<1e-9
        if method=="exact_sparse":assert check["raw_adjoint_relative_residual"]<1e-9
    diagnostic=time.perf_counter()-tick;spec.update(basis_rank=rank,test_build_seconds=float(np.median([t["total_seconds"] for t in timings])),test_diagnostic_seconds=diagnostic)
    tick=time.perf_counter();np.savez_compressed(folder/f"{name}_test.npz",Y=Y,singular_values=sv)
    dump(folder/f"{name}_check.json",check);csv_write(folder/f"{name}_timings.csv",timings)
    archive_seconds=time.perf_counter()-tick
    if rank<r:spec["status"]="failed_test_rank"
    else:
        tick=time.perf_counter();Ap=P.conj().T@mat["A"]@Q;Bp=P.conj().T@mat["B"]@Q;assembly=time.perf_counter()-tick
        tick=time.perf_counter();values,vectors=la.eig(Ap,Bp);eigensolve=time.perf_counter()-tick
        target,coefficients=select(values,vectors,cfg["rectangle"])
        tick=time.perf_counter();np.savez_compressed(folder/f"{name}_spectrum.npz",all_eigenvalues=values,target_eigenvalues=target,coefficients=coefficients)
        archive_seconds+=time.perf_counter()-tick
        spec.update(assembly_seconds=assembly,eigensolve_seconds=eigensolve,refinement_seconds=0.,predicted_root_count=len(target))
    spec["prediction_archive_seconds"]=archive_seconds;dump(folder/f"{name}_spec.json",spec)
    print("prediction sealed file",name,spec["status"],"rank",rank,"roots",spec.get("predicted_root_count"),flush=True)
    return spec


def generate_local(run,cfg,mat,spaces,L,factors,setup,block_checks):
    folder=run/"artifacts/local_predictions";folder.mkdir();specs=[]
    for r in cfg["dimensions"]:
        for method in METHODS[:-1]:
            families=[] if method=="galerkin" else ["local"]+([method[-2:]] if method.startswith("balanced") else [])
            preparation=sum(sum(setup[k][p] for p in ("geometry_seconds","matrix_seconds","factor_seconds","check_seconds")) for k in families)
            invalid=any(not c["valid"] for c in block_checks if c["family"] in families)
            if method=="galerkin":action=lambda Q:Q.astype(complex);V0=None
            elif method=="local_o25":action=lambda Q:apply_local(factors["local"],Q);V0=None
            else:
                coarse=factors[method[-2:]];V0=coarse[0][0]
                action=lambda Q:balanced_action(factors["local"],coarse,L,Q)
            specs.append(make_prediction(run,cfg,mat,spaces[r],method,action,preparation,folder,V0,invalid))
    local_seal=seal(run,"local_prediction_manifest.json",[run/"artifacts/setup",folder],
                    dict(candidate_count=8,global_factor_created=False,
                         generation_inputs={p:sha256(ROOT/p) for p in GEN_INPUTS},
                         generation_input_arrays={GEN_INPUTS[0]:["K","M","D","interior","boundary"],GEN_INPUTS[1]:["A","B","Q","C1","C0"],GEN_INPUTS[2]:["added"]}))
    return specs,local_seal


def generate_controls(run,cfg,mat,spaces,native,L,Ln):
    folder=run/"artifacts/exact_predictions";folder.mkdir();tick=time.perf_counter()
    factor=splu(Ln);factor_seconds=time.perf_counter()-tick;tick=time.perf_counter()
    sv=la.svdvals(L);beta_seconds=time.perf_counter()-tick
    assert sv[-1]/sv[0]>cfg["relative_inverse_floor"]
    np.savez_compressed(folder/"full_shift_singular_values.npz",singular_values=sv)
    residuals=[]
    def action(Q):
        rhs=native["Gc"]@native["C"]@Q;Yh=factor.solve(rhs.astype(complex))
        residuals.append(float(la.norm(Ln@Yh-rhs)/la.norm(rhs)))
        return native["dual_map"]@Yh
    specs=[make_prediction(run,cfg,mat,spaces[r],"exact_sparse",action,factor_seconds,folder) for r in cfg["dimensions"]]
    assert max(residuals)<1e-9
    common=dict(sparse_factor_seconds=factor_seconds,full_beta_check_seconds=beta_seconds,full_beta=float(sv[-1]),
                native_residuals=residuals,action_cost_includes_native_residual_check=True)
    dump(folder/"reference_costs.json",common)
    prediction_seal=seal(run,"prediction_manifest.json",[run/"artifacts/local_predictions",folder],dict(candidate_count=10))
    return specs,common,prediction_seal


def work(run,cfg):
    started=time.perf_counter();data,mat,spaces,native,L,Ln,factors,setup,bc,common=setup_without_reference(run,cfg)
    local,local_seal=generate_local(run,cfg,mat,spaces,L,factors,setup,bc)
    control,reference_costs,prediction_seal=generate_controls(run,cfg,mat,spaces,native,L,Ln)
    reference_time=datetime.now(timezone.utc).isoformat();tick=time.perf_counter();ctx=context(ROOT);evaluation_seconds=time.perf_counter()-tick
    assert all(la.norm(ctx[k]-mat[k])/max(la.norm(mat[k]),1.)<1e-12 for k in ("A","B","Q","C1","C0"))
    cases=[];bounds=[];bounds_cost={};by_space={};comparison=[];prefix=[]
    for r,Q in spaces.items():
        localctx={**ctx,"Q":Q};tick=time.perf_counter();bb=representation_bounds(run,cfg,localctx,f"r{r}")
        bounds_cost[r]=time.perf_counter()-tick;bounds.extend(bb)
        by_space[r]={f:max(x["best_gap"] for x in bb if x["field"]==f) for f in ("E1","E0","joint")}
    for spec in local+control:
        name=spec["case_id"];r=spec["final_dofs"];method=spec["method"];Q=spaces[r]
        folder=run/("artifacts/exact_predictions" if method=="exact_sparse" else "artifacts/local_predictions")
        if spec["status"]!="completed":cases.append(spec);continue
        with np.load(folder/f"{name}_spectrum.npz") as f:pred=dict(f)
        localctx={**ctx,"Q":Q,"trial_dimensions":(spec["p1"],256,64)}
        row=score_saved_spectrum(run,cfg,localctx,name,method,pred["all_eigenvalues"],pred["target_eigenvalues"],pred["coefficients"],
                                {k:spec[k] for k in ("test_build_seconds","assembly_seconds","eigensolve_seconds","refinement_seconds")},match_roots,csv_write)
        import csv
        with (run/f"metrics/{name}_individual_fields.csv").open() as f:single=list(csv.DictReader(f))
        valid=all(x["valid"]=="True" for x in single)
        mx={f:max(float(x["individual_field_gap"]) for x in single if x["field"]==f) if valid else None for f in ("E1","E0")}
        legacy=row["meets_accuracy"];row.update(spec,meets_accuracy=legacy,meets_legacy_accuracy=legacy,
            maximum_E1_gap=mx["E1"],maximum_E0_gap=mx["E0"],maximum_best_E1_gap=by_space[r]["E1"],maximum_best_E0_gap=by_space[r]["E0"],
            meets_two_field_accuracy=bool(legacy and valid and max(mx.values())<=cfg["individual_field_target"]),
            representation_seconds=bounds_cost[r])
        row["cached_core_seconds"]=sum(row[k] for k in ("test_build_seconds","assembly_seconds","eigensolve_seconds"))
        row["prepared_stage_seconds"]=sum(common.values())+row["preparation_seconds"]+row["cached_core_seconds"]
        row["validated_stage_seconds"]=row["prepared_stage_seconds"]+sum(row[k] for k in ("test_diagnostic_seconds","validation_seconds","representation_seconds"))+evaluation_seconds+reference_costs["full_beta_check_seconds"]
        assert abs(row["maximum_best_field_gap"]-by_space[r]["joint"])<1e-10
        cases.append(row);union_csv(run/"metrics/cases.csv",cases)
    tick=time.perf_counter()
    for method in METHODS:
        folder=run/("artifacts/exact_predictions" if method=="exact_sparse" else "artifacts/local_predictions")
        paths=[folder/f"r{r}_{method}_test.npz" for r in cfg["dimensions"]]
        if all(p.exists() for p in paths):
            ys=[]
            for p in paths:
                with np.load(p) as f:ys.append(f["Y"])
            defect=float(la.norm(ys[1][:,:576]-ys[0])/max(la.norm(ys[0]),1.));assert defect<1e-9
            prefix.append(dict(method=method,prefix_relative_difference=defect))
    for r,Q in spaces.items():
        with np.load(run/f"artifacts/exact_predictions/r{r}_exact_sparse_test.npz") as f:Yexact=f["Y"]
        Pexact=la.qr(Yexact,mode="economic")[0]
        exact=next(c for c in cases if c["case_id"]==f"r{r}_exact_sparse")
        for c in cases:
            if c["final_dofs"]!=r:continue
            c["cost_potential_vs_exact"]=bool(c["method"] in METHODS[1:4] and c["meets_two_field_accuracy"] and c.get("validated_stage_seconds",float("inf"))<exact["validated_stage_seconds"])
            if c["status"]!="completed":continue
            folder=run/("artifacts/exact_predictions" if c["method"]=="exact_sparse" else "artifacts/local_predictions")
            with np.load(folder/f"{c['case_id']}_test.npz") as f:Y=f["Y"]
            P=la.qr(Y,mode="economic")[0]
            comparison.append(dict(case_id=c["case_id"],test_space_gap=float(la.svdvals(Pexact-P@(P.conj().T@Pexact))[0])))
    reference_comparison_seconds=time.perf_counter()-tick
    old48=json.loads((ROOT/E048/"metrics/summary.json").read_text());old53=json.loads((ROOT/E053/"metrics/summary.json").read_text());regression=[]
    for c in cases:
        previous=None
        if c["method"]=="exact_sparse":previous=next(p for p in old53["cases"] if p["case_id"]==("space_000" if c["final_dofs"]==576 else "space_100"))
        elif c["final_dofs"]==576:previous=next(p for p in old48["cases"] if p["case_id"]==c["method"])
        if previous is None:continue
        assert c["status"]==previous["status"]
        for key in ("root_count","matched_count","extra_prediction_count"):assert c[key]==previous[key]
        for key,tol in (("max_matched_relative_eta_error",cfg["regression_eta_tolerance"]),("maximum_field_gap",cfg["regression_field_tolerance"])):
            if c[key] is None or previous[key] is None:assert c[key] is None and previous[key] is None;delta=None
            else:delta=abs(c[key]-previous[key]);assert delta<tol
            regression.append(dict(case_id=c["case_id"],metric=key,current=c[key],previous=previous[key],difference=delta,tolerance=tol))
    union_csv(run/"metrics/cases.csv",cases);csv_write(run/"metrics/representation_bounds.csv",bounds)
    csv_write(run/"metrics/prefix_checks.csv",prefix);csv_write(run/"metrics/reference_test_comparison.csv",comparison);csv_write(run/"metrics/regression.csv",regression)
    for sealed in (local_seal,prediction_seal):
        for p,digest in sealed["files"].items():assert sha256(run/p)==digest
    success=[c["case_id"] for c in cases if c["meets_two_field_accuracy"]]
    local_success=[c["case_id"] for c in cases if c["method"] in METHODS[1:4] and c["meets_two_field_accuracy"]]
    summary=dict(phase=cfg["phase"],cases=cases,candidate_count=10,scored_cases=sum(c["status"]=="completed" for c in cases),
                 failed_candidates=[c["case_id"] for c in cases if c["status"]!="completed"],two_field_success_cases=success,
                 local_two_field_success_cases=local_success,legacy_success_cases=[c["case_id"] for c in cases if c["meets_accuracy"]],
                 cost_potential_cases=[c["case_id"] for c in cases if c["cost_potential_vs_exact"]],
                 common_costs=common,local_setup_costs=setup,reference_costs=reference_costs,evaluation_context_seconds=evaluation_seconds,
                 reference_comparison_seconds=reference_comparison_seconds,local_sealed_at_utc=local_seal["sealed_at_utc"],
                 predictions_sealed_at_utc=prediction_seal["sealed_at_utc"],reference_decoded_at_utc=reference_time,
                 local_manifest_sha256=sha256(run/"local_prediction_manifest.json"),prediction_manifest_sha256=sha256(run/"prediction_manifest.json"),
                 total_seconds=time.perf_counter()-started,new_training=False,passed_for_U2=False,
                 outcome="enriched_local_accuracy_observed" if local_success else "enriched_local_targets_not_met",
                 scope="fixed development grid; inherited trial spaces; local candidates sealed before global controls; no new-instance speedup claim")
    return summary,f"""## 实际执行结果

十个预设案例：{summary['scored_cases']}个完成求谱，失败候选{summary['failed_candidates']}；全部保留。
新双场门槛通过{success}；其中局部方法{local_success}；当前阶段成本潜力{summary['cost_potential_cases']}。
前八个非精确谱于{local_seal['sealed_at_utc']}封存，全部谱于{prediction_seal['sealed_at_utc']}封存，参考数值于{reference_time}开始读取。
576旧方法和两个精确控制回归通过；同一H的前576列一致性通过。最终场仅来自各自Q，不从全阶回填。
全部公式与证明、局部/粗空间、测试基、全谱/场、逐簇指标、30次构造计时和成本保存。
无新训练，无独立材料/几何验证，无全流程加速结论；原119次运行不变。工作耗时{summary['total_seconds']:.6f}秒。
"""


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args();cfg=config()
    report=preregister(ROOT,"E054",cfg,"576与609维空间下局部测试的配对比较",PROOFS).replace("112次历史运行","119次历史运行")
    report=report.replace("精度目标η≤0.001、双场簇距离≤0.01，","主精度目标η≤0.001、联合及两个单场簇距离分别≤0.01；旧联合门槛另列，")
    execute_run(ROOT,"E054_enriched_local_tests",args.run_id,cfg,report,work)
