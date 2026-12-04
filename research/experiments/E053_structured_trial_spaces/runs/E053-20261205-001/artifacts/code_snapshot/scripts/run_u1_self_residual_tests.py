"""E052: seal self-generated candidates before loading any reference field."""
import argparse,json,time
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.self_residual_tests import normalize_test,predicted_residuals,constrained_directions,correct_once
from maxwell_research.projection_diagnostics import context,score_saved_spectrum,DATA,REF,E044,E045
from maxwell_research.nedelec import assemble,load_mesh
from maxwell_research.local_test_spaces import native_context
from maxwell_research.u0_diagnostics import coupled_pencil
from run_u1_projection_diagnostic import select
from run_u1_local_tests import union_csv
from run_neural_evaluation import csv_write,match_roots
from u1_run_documentation import preregister

ROOT=Path(__file__).resolve().parents[1]
OLD="research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
OUT=ROOT/"research/results/u1_self_residual_20261205"
SOURCES=["local_o25","balanced_o25_c0","balanced_o25_c1"]
GEN_INPUTS=[OLD+"/artifacts/coordinate_system.npz",*[OLD+f"/artifacts/{s}_test.npz" for s in SOURCES]]


def config():
    return dict(phase="U1_self_residual",sources=SOURCES,arms=["field","adjoint"],budgets=[2,4,"all"],
                planned_cases=22,shift=[1.8,.08],rectangle=[1.2,2.4,-.6,.6],
                eta_target=.001,field_subspace_target=.01,matching_cutoff=.1,
                cluster_tolerance=.001,cluster_rank_floor=1e-10,zero_residual_floor=1e-12,
                direction_rank_floor=1e-10,direction_absolute_floor=1e-12,
                inverse_rank_floor=1e-12,basis_rank_floor=1e-12,structural_tolerance=1e-9,
                representation_rank_floor=1e-10,timing_repeats=3,correction_sweeps=1,
                new_training=False,dtype="float64/complex128",deterministic=True,
                exact_target_spectrum_used_for_generation=False,exact_inverse_teacher_used_for_generation=False,
                generation_inputs=GEN_INPUTS,
                input_artifacts=[*GEN_INPUTS,DATA,REF,E044+"/artifacts/dictionary.npz",
                                 E044+"/artifacts/control_global.npz",E045+"/artifacts/coupled_q64.npz",
                                 OLD+"/metrics/summary.json",OLD+"/output_manifest.json",
                                 "research/results/u1_self_residual_20261205/baseline_runs.json"])


def spectrum(P,AQ,BQ,rectangle):
    tick=time.perf_counter();Ap=P.conj().T@AQ;Bp=P.conj().T@BQ;assembly=time.perf_counter()-tick
    tick=time.perf_counter();values,vectors=la.eig(Ap,Bp);solve=time.perf_counter()-tick
    target,coefficients=select(values,vectors,rectangle)
    return dict(all_eigenvalues=values,target_eigenvalues=target,coefficients=coefficients),dict(assembly_seconds=assembly,eigensolve_seconds=solve)


def basis_checks(Y,P,L,Q,cfg):
    singular=la.svdvals(Y);anchor=la.svdvals(P.conj().T@L.conj().T@Q)
    rank=int(np.sum(singular>cfg["basis_rank_floor"]*singular[0]))
    return dict(basis_rank=rank,relative_basis_sigma=float(singular[-1]/singular[0]),
                anchor_beta=float(anchor[-1]),anchor_relative_sigma=float(anchor[-1]/anchor[0]),
                anchor_identity_defect=float(la.norm(Q.conj().T@L@Y-np.eye(Q.shape[1]))/np.sqrt(Q.shape[1])),
                adjoint_relative_residual=float(la.norm(L@Y-Q)/la.norm(Q))),singular


def generate_candidates(run,cfg):
    """Only the four declared cached geometry/trial/local-test files are loaded."""
    began=time.perf_counter();gen=run/"artifacts/generation";gen.mkdir()
    events=[];loaded=[];costs={};specs=[];check_rows=[];timings=[];clusters=[]
    tick=time.perf_counter()
    with np.load(ROOT/GEN_INPUTS[0]) as f:A,B,Q=(f[k] for k in ("A","B","Q"))
    loaded.append(GEN_INPUTS[0]);z=complex(*cfg["shift"]);L=(A-z*B).conj().T;AQ,BQ=A@Q,B@Q
    common_seconds=time.perf_counter()-tick
    for source in cfg["sources"]:
        tick=time.perf_counter()
        path=OLD+f"/artifacts/{source}_test.npz"
        with np.load(ROOT/path) as f:P=la.qr(f["Y"],mode="economic")[0]
        loaded.append(path);load_seconds=time.perf_counter()-tick
        initial,initial_timing=spectrum(P,AQ,BQ,cfg["rectangle"])
        base_name=source+"_initial";np.savez_compressed(gen/f"{base_name}_spectrum.npz",**initial)
        base=dict(case_id=base_name,source=source,method="initial",requested_directions=0,actual_directions=0,
                  status="completed",initial_root_count=len(initial["target_eigenvalues"]),**initial_timing,
                  test_build_seconds=load_seconds,refinement_seconds=0.)
        tick=time.perf_counter()
        Y0,R0,normalization=normalize_test(P,A,B,Q,z,cfg["inverse_rank_floor"])
        normalization_seconds=time.perf_counter()-tick
        np.savez_compressed(gen/f"{source}_normalization.npz",**normalization)
        tick=time.perf_counter();base_checks,sy=basis_checks(Y0,P,L,Q,cfg);base_diagnostic=time.perf_counter()-tick
        np.savez_compressed(gen/f"{base_name}_test_checks.npz",singular_values=sy)
        assert base_checks["basis_rank"]==Q.shape[1]
        initial_stage=common_seconds+load_seconds+sum(initial_timing.values())
        base.update(test_diagnostic_seconds=base_diagnostic,generation_pipeline_seconds=initial_stage+normalization_seconds+base_diagnostic,
                    basis_rank=base_checks["basis_rank"])
        specs.append(base);check_rows.append(dict(case_id=base_name,**base_checks))
        events.append(dict(event="initial_spectrum_generated",source=source,at_utc=datetime.now(timezone.utc).isoformat()))
        try:
            tick=time.perf_counter()
            Hf,groups,blocks=predicted_residuals(AQ,BQ,initial["target_eigenvalues"],initial["coefficients"],P,cfg)
            field_residual_seconds=time.perf_counter()-tick
            np.savez_compressed(gen/f"{source}_predicted_blocks.npz",H_field=Hf,**blocks)
            clusters.extend(dict(source=source,**g) for g in groups)
            tick=time.perf_counter();field,field_checks=constrained_directions(Hf,Y0,Q,L,cfg);field_svd_seconds=time.perf_counter()-tick
            cap=field["Z"].shape[1]
            tick=time.perf_counter();adjoint,adjoint_checks=constrained_directions(R0,Y0,Q,L,cfg,limit=cap);adjoint_svd_seconds=time.perf_counter()-tick
            for arm,d in (("field",field),("adjoint",adjoint)):np.savez_compressed(gen/f"{source}_{arm}_directions.npz",**d)
            costs[source]=dict(load_local_qr_seconds=load_seconds,initial_assembly_seconds=initial_timing["assembly_seconds"],
                initial_eigensolve_seconds=initial_timing["eigensolve_seconds"],normalization_seconds=normalization_seconds,
                initial_diagnostic_seconds=base_diagnostic,field_residual_seconds=field_residual_seconds,
                field_direction_svd_seconds=field_svd_seconds,adjoint_direction_svd_seconds=adjoint_svd_seconds,
                field=field_checks,adjoint=adjoint_checks,budget_cap=cap,
                initial_adjoint_residual=float(la.norm(R0)),initial_adjoint_relative_residual=float(la.norm(R0)/la.norm(Q)))
            for arm,direction in (("field",field),("adjoint",adjoint)):
                preparation=field_residual_seconds+field_svd_seconds+(adjoint_svd_seconds if arm=="adjoint" else 0.)
                for request in cfg["budgets"]:
                    m=min(cap if request=="all" else request,direction["Z"].shape[1])
                    Z=direction["Z"][:,:m];name=f"{source}_{arm}_m{request}"
                    first=None;durations=[]
                    for repeat in range(cfg["timing_repeats"]):
                        tick=time.perf_counter();Y1,P1,artifact,check=correct_once(Y0,R0,Z,L,Q,cfg);seconds=time.perf_counter()-tick
                        if first is None:first=(Y1,P1,artifact,check)
                        diff=float(la.norm(Y1-first[0])/max(la.norm(first[0]),1.));assert diff<1e-10
                        timings.append(dict(case_id=name,repeat=repeat,construction_seconds=seconds,repeat_relative_difference=diff));durations.append(seconds)
                    Y1,P1,artifact,correction=first;median=float(np.median(durations))
                    np.savez_compressed(gen/f"{name}_correction.npz",**artifact)
                    tick=time.perf_counter();check,sy=basis_checks(Y1,P1,L,Q,cfg);diagnostic=time.perf_counter()-tick
                    np.savez_compressed(gen/f"{name}_test_checks.npz",singular_values=sy)
                    row=dict(case_id=name,source=source,method=arm,requested_directions=request,actual_directions=m,
                             initial_root_count=base["initial_root_count"],basis_rank=check["basis_rank"],
                             test_build_seconds=median,test_diagnostic_seconds=diagnostic,refinement_seconds=median,
                             direction_prepare_seconds=preparation,residual_ratio=correction["residual_ratio"])
                    check_rows.append({"case_id":name,**check,**correction})
                    if check["basis_rank"]<Q.shape[1]:
                        row.update(status="failed_test_rank",meets_accuracy=False)
                    else:
                        output,tt=spectrum(P1,AQ,BQ,cfg["rectangle"])
                        np.savez_compressed(gen/f"{name}_spectrum.npz",**output)
                        row.update(status="completed",**tt)
                        row["generation_pipeline_seconds"]=initial_stage+normalization_seconds+base_diagnostic+preparation+median+diagnostic+sum(tt.values())
                    specs.append(row);print("generated",name,"directions",m,"initial roots",base["initial_root_count"],"residual ratio",row["residual_ratio"],flush=True)
        except ValueError as error:
            costs.setdefault(source,{}).update(status="failed_direction_generation",error=str(error))
            existing={c["case_id"] for c in specs}
            for arm in cfg["arms"]:
                for request in cfg["budgets"]:
                    if f"{source}_{arm}_m{request}" in existing:continue
                    specs.append(dict(case_id=f"{source}_{arm}_m{request}",source=source,method=arm,
                                      requested_directions=request,actual_directions=0,status="failed_direction_generation",
                                      error=str(error),meets_accuracy=False))
        dump(gen/"candidate_specs.json",specs);dump(gen/"source_costs.json",costs)
        union_csv(gen/"test_checks.csv",check_rows);union_csv(gen/"construction_timings.csv",timings)
        union_csv(gen/"initial_clusters.csv",clusters)
    assert len(specs)==21 and loaded==GEN_INPUTS
    seal=dict(generation_inputs={p:sha256(ROOT/p) for p in loaded},
              generation_input_arrays={GEN_INPUTS[0]:["A","B","Q"],**{p:["Y"] for p in GEN_INPUTS[1:]}},
              sealed_at_utc=datetime.now(timezone.utc).isoformat(),events=events,
              candidate_count=len(specs),reference_fields_loaded=False,exact_teacher_loaded=False,
              common_seconds=common_seconds,generation_wall_seconds=time.perf_counter()-began,
              files={str(p.relative_to(run)):sha256(p) for p in sorted(gen.rglob("*")) if p.is_file()})
    dump(run/"generation_manifest.json",seal)
    print("SEALED all 21 candidates before loading reference fields",flush=True)
    return specs,costs,seal


def representation_bounds(run,cfg,ctx):
    rows=[];spectra={}
    for label,key in (("E1","C1"),("E0","C0")):
        white=ctx["RH"]@ctx[key]@ctx["Q"]
        U,s,_=la.svd(white,full_matrices=False);rank=int(np.sum(s>cfg["representation_rank_floor"]*s[0]));V=U[:,:rank]
        spectra[label+"_singular_values"]=s
        for cid,indices in enumerate(ctx["clusters"]):
            index=0 if label=="E1" else 1
            ref=ctx["RH"]@ctx["reference"]["target_fields"][indices,index,:].T
            Ur=la.qr(ref,mode="economic")[0];projection=V@(V.conj().T@Ur)
            gap=float(la.svdvals(Ur-projection)[0]);sp=la.svdvals(projection)
            rows.append(dict(field=label,cluster_id=cid,cluster_dimension=len(indices),field_range_rank=rank,
                             best_gap=gap,projection_rank=int(np.sum(sp>cfg["representation_rank_floor"]*sp[0])),
                             projection_sigma_min=float(sp[-1]),last_retained_sigma=float(s[rank-1]),
                             first_discarded_sigma=float(s[rank]) if rank<len(s) else None))
    csv_write(run/"metrics/individual_representation_bounds.csv",rows)
    np.savez_compressed(run/"artifacts/individual_range_singular_values.npz",**spectra)
    return rows


def exact_sparse_control(run,cfg,ctx):
    tick=time.perf_counter();system=assemble(*load_mesh(ROOT/"reference/matlab_3d",2));native=native_context(ctx)
    Af,Bf=coupled_pencil(system.K,system.M,native["J1"],native["J0"]);native_seconds=time.perf_counter()-tick
    Q,A,B=ctx["Q"],ctx["A"],ctx["B"];z=complex(*cfg["shift"]);L=(A-z*B).conj().T
    tick=time.perf_counter();rhs=native["Gc"]@native["C"]@Q;rhs_seconds=time.perf_counter()-tick
    tick=time.perf_counter();factor=splu((Af-z*Bf).conj().T.tocsc());factor_seconds=time.perf_counter()-tick
    repeats=[];first=None
    for repeat in range(cfg["timing_repeats"]):
        tick=time.perf_counter();Y=native["dual_map"]@factor.solve(rhs);P=la.qr(Y,mode="economic")[0];seconds=time.perf_counter()-tick
        if first is None:first=(Y,P)
        repeats.append(dict(case_id="exact_sparse_control",repeat=repeat,construction_seconds=seconds,
                            repeat_relative_difference=float(la.norm(Y-first[0])/max(la.norm(first[0]),1.))))
    Y,P=first;assert la.norm(L@Y-Q)/la.norm(Q)<1e-9
    tick=time.perf_counter();check,sy=basis_checks(Y,P,L,Q,cfg);full_sv=la.svdvals(L);diagnostic=time.perf_counter()-tick
    assert check["basis_rank"]==576 and full_sv[-1]/full_sv[0]>cfg["inverse_rank_floor"]
    np.savez_compressed(run/"artifacts/exact_sparse_control_test.npz",Y=Y,singular_values=sy,full_shift_singular_values=full_sv)
    output,tt=spectrum(P,A@Q,B@Q,cfg["rectangle"])
    median=float(np.median([t["construction_seconds"] for t in repeats]))
    costs=dict(native_assembly_seconds=native_seconds,rhs_seconds=rhs_seconds,factor_seconds=factor_seconds,
               test_build_seconds=median,test_diagnostic_seconds=diagnostic,full_beta=float(full_sv[-1]),**tt)
    row=score_saved_spectrum(run,cfg,ctx,"exact_sparse_control","exact_sparse",output["all_eigenvalues"],
                            output["target_eigenvalues"],output["coefficients"],
                            dict(test_build_seconds=median,refinement_seconds=0.,**tt),match_roots,csv_write)
    row.update(source=None,method="exact_sparse",requested_directions=0,actual_directions=0,status="completed",
               basis_rank=576,test_diagnostic_seconds=diagnostic,
               generation_pipeline_seconds=native_seconds+rhs_seconds+factor_seconds+median+diagnostic+sum(tt.values()))
    return row,costs,check,repeats


def work(run,cfg):
    started=time.perf_counter();specs,costs,seal=generate_candidates(run,cfg)
    reference_opened=datetime.now(timezone.utc).isoformat();tick=time.perf_counter();ctx=context(ROOT);context_seconds=time.perf_counter()-tick
    print("REFERENCE EVALUATION begins after candidate seal",reference_opened,flush=True)
    with np.load(ROOT/GEN_INPUTS[0]) as f:
        assert all(la.norm(ctx[k]-f[k])/max(la.norm(f[k]),1.)<1e-12 for k in ("A","B","Q","C1","C0"))
    cases=[]
    for spec in specs:
        if spec["status"]!="completed":cases.append(spec);continue
        name=spec["case_id"]
        with np.load(run/f"artifacts/generation/{name}_spectrum.npz") as f:saved=dict(f)
        row=score_saved_spectrum(run,cfg,ctx,name,spec["method"],saved["all_eigenvalues"],saved["target_eigenvalues"],saved["coefficients"],
                                {k:spec[k] for k in ("test_build_seconds","assembly_seconds","eigensolve_seconds","refinement_seconds")},match_roots,csv_write)
        row.update(spec);row["measured_cached_pipeline_with_evaluation_seconds"]=spec["generation_pipeline_seconds"]+row["validation_seconds"]+context_seconds
        cases.append(row);union_csv(run/"metrics/cases.csv",cases)
    tick=time.perf_counter();bounds=representation_bounds(run,cfg,ctx);bound_seconds=time.perf_counter()-tick
    exact,exact_costs,exact_checks,exact_timings=exact_sparse_control(run,cfg,ctx)
    exact["measured_cached_pipeline_with_evaluation_seconds"]=exact["generation_pipeline_seconds"]+exact["validation_seconds"]+context_seconds
    cases.append(exact);union_csv(run/"metrics/cases.csv",cases)
    dump(run/"metrics/exact_control_costs.json",exact_costs);dump(run/"metrics/exact_control_checks.json",exact_checks)
    csv_write(run/"metrics/exact_control_timings.csv",exact_timings)
    # Historical accuracy checks happen only after every candidate has been sealed.
    old=json.loads((ROOT/OLD/"metrics/summary.json").read_text());previous={c["case_id"]:c for c in old["cases"]}
    for c in cases:
        comparator=previous[c["source"]] if c["method"]=="initial" else previous["exact_sparse"] if c["method"]=="exact_sparse" else None
        if comparator:
            for k in ("root_count","matched_count","extra_prediction_count"):assert c[k]==comparator[k]
            assert abs(c["maximum_field_gap"]-comparator["maximum_field_gap"])<1e-7
            assert abs(c["max_matched_relative_eta_error"]-comparator["max_matched_relative_eta_error"])<1e-8
    for p,digest in seal["files"].items():assert sha256(run/p)==digest
    success={a:[c["case_id"] for c in cases if c["method"]==a and c["meets_accuracy"]] for a in cfg["arms"]}
    summary=dict(phase=cfg["phase"],candidate_count=len(cases),cases=cases,
                 scored_cases=sum(c["status"]=="completed" for c in cases),
                 failed_candidates=[c["case_id"] for c in cases if c["status"]!="completed"],
                 correction_success_cases=success,individual_representation_bounds=bounds,
                 exact_control_costs=exact_costs,context_evaluation_seconds=context_seconds,
                 representation_diagnostic_seconds=bound_seconds,generation_wall_seconds=seal["generation_wall_seconds"],
                 total_seconds=time.perf_counter()-started,reference_loaded_at_utc=reference_opened,
                 generation_sealed_at_utc=seal["sealed_at_utc"],generation_manifest_sha256=sha256(run/"generation_manifest.json"),
                 old_local_cost_source=OLD+"/metrics/summary.json",new_training=False,passed_for_U2=False,
                 exact_target_spectrum_used_for_generation=False,exact_inverse_teacher_used_for_generation=False,
                 cached_Q_and_local_tests=True,outcome="self_residual_accuracy_observed" if success["field"] else "self_residual_targets_not_met",
                 scope="fixed-grid one-pass self-generated correction; no independent-instance or end-to-end speedup claim")
    assert len(cases)==cfg["planned_cases"]
    return summary,f"""## 实际执行结果

22个冻结案例，进入求谱{summary['scored_cases']}个，构造失败{summary['failed_candidates']}。
预测场残差方向通过：{success['field']}；普通伴随残差对照通过：{success['adjoint']}。
21个候选在{seal['sealed_at_utc']}封存；参考场于{reference_opened}之后读取，封存文件复核未改。
每条修正管线计入初次预测和第二次求谱；只作一次修正，电场一直留在原576维空间。
分别保存单场、联合场、额外根、最佳表示下限和全部费用；没有网络训练或泛化结论。
总工作计时{summary['total_seconds']:.6f}秒，原117次运行不修改。
"""


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args();cfg=config()
    names=["24_u1_self_residual_correction.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md",
           "18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]
    report=preregister(ROOT,"E052",cfg,"自身预测场残差驱动的一次约束修正",names).replace("112次历史运行","117次历史运行")
    execute_run(ROOT,"E052_self_residual_tests",args.run_id,cfg,report,work)
