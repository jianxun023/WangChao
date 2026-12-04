"""E053: eight fixed structural trial spaces with costly exact test controls."""
import argparse,json,time
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.structured_trial_spaces import structural_blocks,enrich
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
PREV="research/experiments/E052_self_residual_tests/runs/E052-20261205-001"
OUT=ROOT/"research/results/u1_structured_spaces_20261205"
SWITCHES=[(0,0,0),(1,0,0),(0,1,0),(1,1,0),(0,0,1),(1,0,1),(0,1,1),(1,1,1)]
GEN_INPUTS=[DATA,E044+"/artifacts/dictionary.npz",OLD+"/artifacts/coordinate_system.npz"]


def config():
    return dict(phase="U1_structured_spaces",switches=SWITCHES,planned_cases=8,mesh_level=2,
                axis_spacing_h=.25,shift=[1.8,.08],rectangle=[1.2,2.4,-.6,.6],
                constraint_rank_floor=1e-11,space_rank_floor=1e-10,space_absolute_floor=1e-12,
                inverse_rank_floor=1e-12,test_rank_floor=1e-12,representation_rank_floor=1e-10,
                structural_tolerance=1e-9,eta_target=.001,field_subspace_target=.01,
                individual_field_target=.01,representation_margin=.005,matching_cutoff=.1,
                control_eta_tolerance=1e-8,control_field_tolerance=1e-6,timing_repeats=3,
                new_training=False,deterministic=True,dtype="float64/complex128",
                primary_gate="eta + joint field + both individual fields + five roots without extras",
                generation_inputs=GEN_INPUTS,uses_exact_global_test=True,uses_reference_fields_to_choose_space=False,
                input_artifacts=[*GEN_INPUTS,REF,E044+"/artifacts/control_global.npz",E045+"/artifacts/coupled_q64.npz",
                                 PREV+"/metrics/summary.json",PREV+"/output_manifest.json",
                                 "research/results/u1_structured_spaces_20261205/baseline_runs.json"])


def space_name(switches):return "space_"+"".join(str(x) for x in switches)


def reconstruct_space(run,base,name):
    with np.load(run/f"artifacts/spaces/{name}.npz") as f:return np.column_stack((base,f["added"]))


def generate_spaces(run,cfg):
    folder=run/"artifacts/spaces";folder.mkdir();started=time.perf_counter()
    with np.load(ROOT/DATA) as f:data={k:f[k] for k in ("K","M","D","interior","boundary")}
    with np.load(ROOT/GEN_INPUTS[1]) as f:W=f["W"]
    with np.load(ROOT/GEN_INPUTS[2]) as f:mat={k:f[k] for k in ("A","B","Q","C1","C0")}
    blocks,primitive,checks=structural_blocks(data,mat,W,cfg)
    common_seconds=time.perf_counter()-started
    np.savez_compressed(folder/"primitive_bases.npz",**primitive);dump(folder/"primitive_checks.json",checks)
    specs=[];spaces={};G=data["K"]+data["M"];grad=data["D"].T@data["M"]
    for switches in cfg["switches"]:
        name=space_name(switches);a,b,t=switches;tick=time.perf_counter()
        Q,artifact,check=enrich(mat["Q"],blocks,switches,cfg);build_seconds=time.perf_counter()-tick
        tick=time.perf_counter();S1,S0=mat["C1"]@Q,mat["C0"]@Q
        check.update(trace_defect=float(la.norm(S1[data["boundary"]]-S0[data["boundary"]])),
                     first_gradient_defect=float(la.norm(grad@S1)),second_gradient_defect=float(la.norm(grad@S0)),
                     physical_gram_defect=float(la.norm(S1.T@G@S1+S0.T@G@S0-np.eye(Q.shape[1]))))
        assert max(check[k] for k in ("trace_defect","first_gradient_defect","second_gradient_defect","physical_gram_defect"))<cfg["structural_tolerance"]
        diagnostic=time.perf_counter()-tick;spaces[name]=Q
        specs.append(dict(case_id=name,first_internal_full=bool(a),second_internal_full=bool(b),trace_full=bool(t),
                          p1=256+33*a,p0=256+33*b,q=64+224*t,**check,
                          space_build_seconds=build_seconds,space_diagnostic_seconds=diagnostic))
        np.savez_compressed(folder/f"{name}.npz",**artifact)
        print("space generated",name,"dimension",Q.shape[1],flush=True)
    tick=time.perf_counter();inclusions=[]
    for smaller in cfg["switches"]:
        for larger in cfg["switches"]:
            if smaller!=larger and all(a<=b for a,b in zip(smaller,larger)):
                S,T=spaces[space_name(smaller)],spaces[space_name(larger)]
                defect=float(la.norm(S-T@(T.T@S))/np.sqrt(S.shape[1]));assert defect<cfg["structural_tolerance"]
                inclusions.append(dict(smaller=space_name(smaller),larger=space_name(larger),relative_inclusion_defect=defect))
    full=spaces["space_111"];full_defect=float(la.norm(full@full.T-np.eye(866)))
    assert full_defect<cfg["structural_tolerance"] and len(inclusions)==19
    inclusion_seconds=time.perf_counter()-tick
    csv_write(folder/"inclusions.csv",inclusions);union_csv(folder/"space_checks.csv",specs)
    dump(folder/"specifications.json",specs)
    seal=dict(sealed_at_utc=datetime.now(timezone.utc).isoformat(),candidate_count=8,
              generation_inputs={p:sha256(ROOT/p) for p in GEN_INPUTS},
              generation_input_arrays={GEN_INPUTS[0]:["K","M","D","interior","boundary"],GEN_INPUTS[1]:["W"],GEN_INPUTS[2]:["A","B","Q","C1","C0"]},
              reference_fields_decoded=False,common_seconds=common_seconds,inclusion_check_seconds=inclusion_seconds,
              complete_space_defect=full_defect,
              files={str(p.relative_to(run)):sha256(p) for p in sorted(folder.rglob("*")) if p.is_file()})
    dump(run/"space_manifest.json",seal)
    return data,mat,specs,seal


def exact_predictions(run,cfg,data,mat,specs):
    folder=run/"artifacts/predictions";folder.mkdir();started=time.perf_counter()
    A,B,base=mat["A"],mat["B"],mat["Q"];G=data["K"]+data["M"]
    z=complex(*cfg["shift"]);L=(A-z*B).conj().T
    tick=time.perf_counter();system=assemble(*load_mesh(ROOT/"reference/matlab_3d",cfg["mesh_level"]))
    assert la.norm(system.K.toarray()-data["K"])/max(la.norm(data["K"]),1.)<1e-12
    assert la.norm(system.M.toarray()-data["M"])/max(la.norm(data["M"]),1.)<1e-12
    native=native_context(dict(data=data,G=G,C1=mat["C1"],C0=mat["C0"]))
    Af,Bf=coupled_pencil(system.K,system.M,native["J1"],native["J0"])
    assert la.norm(native["C"].T@Af@native["C"]-A)/max(la.norm(A),1.)<1e-12
    assert la.norm(native["C"].T@Bf@native["C"]-B)/max(la.norm(B),1.)<1e-12
    Ln=(Af-z*Bf).conj().T.tocsc();native_seconds=time.perf_counter()-tick
    tick=time.perf_counter();factor=splu(Ln);factor_seconds=time.perf_counter()-tick
    tick=time.perf_counter();full_sv=la.svdvals(L);beta_seconds=time.perf_counter()-tick
    assert full_sv[-1]/full_sv[0]>cfg["inverse_rank_floor"]
    np.savez_compressed(folder/"full_shift_singular_values.npz",singular_values=full_sv)
    common=dict(native_assembly_seconds=native_seconds,shared_factor_seconds=factor_seconds,
                full_beta_check_seconds=beta_seconds,full_beta=float(full_sv[-1]))
    rows=[];timings=[];checks=[]
    for spec in specs:
        name=spec["case_id"];Q=reconstruct_space(run,base,name);r=Q.shape[1];first=None;elapsed=[]
        for repeat in range(cfg["timing_repeats"]):
            tick=time.perf_counter();rhs=native["Gc"]@native["C"]@Q;rhs_seconds=time.perf_counter()-tick
            tick=time.perf_counter();Yh=factor.solve(rhs.astype(complex));solve_seconds=time.perf_counter()-tick
            tick=time.perf_counter();Y=native["dual_map"]@Yh;convert_seconds=time.perf_counter()-tick
            tick=time.perf_counter();P=la.qr(Y,mode="economic")[0];qr_seconds=time.perf_counter()-tick
            if first is None:first=(Y,P,Yh,rhs)
            diff=float(la.norm(Y-first[0])/max(la.norm(first[0]),1.));assert diff<1e-10
            total=rhs_seconds+solve_seconds+convert_seconds+qr_seconds;elapsed.append(total)
            timings.append(dict(case_id=name,repeat=repeat,rhs_seconds=rhs_seconds,solve_seconds=solve_seconds,
                                convert_seconds=convert_seconds,qr_seconds=qr_seconds,total_seconds=total,repeat_relative_difference=diff))
        Y,P,Yh,rhs=first;median=float(np.median(elapsed));tick=time.perf_counter()
        sy=la.svdvals(Y);rank=int(np.sum(sy>cfg["test_rank_floor"]*sy[0]))
        anchor=la.svdvals(P.conj().T@L.conj().T@Q)
        check=dict(case_id=name,test_rank=rank,test_relative_sigma=float(sy[-1]/sy[0]),
                   normalized_adjoint_residual=float(la.norm(L@Y-Q)/la.norm(Q)),
                   native_solve_residual=float(la.norm(Ln@Yh-rhs)/la.norm(rhs)),
                   shift_identity_defect=float(la.norm(Y.conj().T@L.conj().T@Q-np.eye(r))/np.sqrt(r)),
                   test_gram_defect=float(la.norm(P.conj().T@P-np.eye(r))),
                   anchor_beta=float(anchor[-1]),anchor_relative_sigma=float(anchor[-1]/anchor[0]))
        assert rank==r
        assert max(check[k] for k in ("normalized_adjoint_residual","native_solve_residual","shift_identity_defect","test_gram_defect"))<cfg["structural_tolerance"]
        diagnostic=time.perf_counter()-tick;checks.append(check)
        tick=time.perf_counter();Ap=P.conj().T@A@Q;Bp=P.conj().T@B@Q;assembly=time.perf_counter()-tick
        tick=time.perf_counter();all_values,vectors=la.eig(Ap,Bp);eigensolve=time.perf_counter()-tick
        values,coefficients=select(all_values,vectors,cfg["rectangle"])
        tick=time.perf_counter();np.savez_compressed(folder/f"{name}_test.npz",Y=Y,singular_values=sy)
        np.savez_compressed(folder/f"{name}_spectrum.npz",all_eigenvalues=all_values,target_eigenvalues=values,coefficients=coefficients)
        archive_seconds=time.perf_counter()-tick
        row=dict(**spec,status="completed",test_build_seconds=median,test_diagnostic_seconds=diagnostic,
                 assembly_seconds=assembly,eigensolve_seconds=eigensolve,refinement_seconds=0.,prediction_archive_seconds=archive_seconds)
        rows.append(row);print("exact reference spectrum generated",name,"dimension",r,"in-region roots",len(values),flush=True)
        union_csv(folder/"case_specs.csv",rows)
        csv_write(folder/"test_checks.csv",checks);csv_write(folder/"construction_timings.csv",timings)
    dump(folder/"case_specs.json",rows);dump(folder/"common_costs.json",common)
    seal=dict(sealed_at_utc=datetime.now(timezone.utc).isoformat(),candidate_count=8,reference_fields_decoded=False,
              uses_global_exact_test=True,total_seconds=time.perf_counter()-started,
              files={str(p.relative_to(run)):sha256(p) for p in sorted(folder.rglob("*")) if p.is_file()})
    dump(run/"prediction_manifest.json",seal)
    return rows,common,seal


def representation_bounds(run,cfg,ctx,name):
    rows=[];spectra={};RH,Q=ctx["RH"],ctx["Q"]
    for field,key,index in (("E1","C1",0),("E0","C0",1)):
        W=RH@ctx[key]@Q;U,s,_=la.svd(W,full_matrices=False)
        rank=int(np.sum(s>cfg["representation_rank_floor"]*s[0]));V=U[:,:rank];spectra[field+"_singular_values"]=s
        for cid,ids in enumerate(ctx["clusters"]):
            ref=RH@ctx["reference"]["target_fields"][ids,index,:].T;Ur=la.qr(ref,mode="economic")[0]
            projection=V@(V.conj().T@Ur);sp=la.svdvals(projection)
            rows.append(dict(case_id=name,field=field,cluster_id=cid,cluster_dimension=len(ids),field_range_rank=rank,
                             best_gap=float(la.norm(Ur-projection,2)),projection_rank=int(np.sum(sp>cfg["representation_rank_floor"]*sp[0])),
                             last_retained_sigma=float(s[rank-1]),first_discarded_sigma=float(s[rank]) if rank<len(s) else None))
    joint=np.vstack((RH@ctx["C1"]@Q,RH@ctx["C0"]@Q))
    for cid,ids in enumerate(ctx["clusters"]):
        ff=ctx["reference"]["target_fields"][ids];U=la.qr(np.vstack((RH@ff[:,0,:].T,RH@ff[:,1,:].T)),mode="economic")[0]
        rows.append(dict(case_id=name,field="joint",cluster_id=cid,cluster_dimension=len(ids),field_range_rank=Q.shape[1],
                         best_gap=float(la.norm(U-joint@(joint.conj().T@U),2))))
    np.savez_compressed(run/f"artifacts/{name}_representation_singular_values.npz",**spectra)
    return rows


def work(run,cfg):
    started=time.perf_counter();data,mat,specs,space_seal=generate_spaces(run,cfg)
    predictions,common,prediction_seal=exact_predictions(run,cfg,data,mat,specs)
    reference_time=datetime.now(timezone.utc).isoformat();tick=time.perf_counter();ctx=context(ROOT);evaluation_context_seconds=time.perf_counter()-tick
    assert all(la.norm(ctx[k]-mat[k])/max(la.norm(mat[k]),1.)<1e-12 for k in ("A","B","Q","C1","C0"))
    cases=[];bounds=[]
    for spec in predictions:
        name=spec["case_id"];Q=reconstruct_space(run,mat["Q"],name)
        local={**ctx,"Q":Q,"trial_dimensions":(spec["p1"],spec["p0"],spec["q"])}
        with np.load(run/f"artifacts/predictions/{name}_spectrum.npz") as f:saved=dict(f)
        tick=time.perf_counter();bb=representation_bounds(run,cfg,local,name);representation_seconds=time.perf_counter()-tick;bounds.extend(bb)
        row=score_saved_spectrum(run,cfg,local,name,"global_exact_test",saved["all_eigenvalues"],saved["target_eigenvalues"],saved["coefficients"],
                                {k:spec[k] for k in ("test_build_seconds","assembly_seconds","eigensolve_seconds","refinement_seconds")},match_roots,csv_write)
        import csv
        with (run/f"metrics/{name}_individual_fields.csv").open() as f:rr=list(csv.DictReader(f))
        valid=len(rr)==6 and all(r["valid"]=="True" for r in rr)
        individual={field:max(float(r["individual_field_gap"]) for r in rr if r["field"]==field) if valid else None for field in ("E1","E0")}
        best={field:max(r["best_gap"] for r in bb if r["field"]==field) for field in ("E1","E0","joint")}
        row.update(spec,maximum_E1_gap=individual["E1"],maximum_E0_gap=individual["E0"],
                   maximum_best_E1_gap=best["E1"],maximum_best_E0_gap=best["E0"],representation_seconds=representation_seconds,
                   meets_legacy_accuracy=row["meets_accuracy"],
                   meets_two_field_accuracy=bool(row["meets_accuracy"] and valid and max(individual.values())<=cfg["individual_field_target"]),
                   representation_margin_met=max(best.values())<=cfg["representation_margin"])
        row["reference_pipeline_seconds"]=space_seal["common_seconds"]+spec["space_build_seconds"]+spec["space_diagnostic_seconds"]+sum(common[k] for k in ("native_assembly_seconds","shared_factor_seconds","full_beta_check_seconds"))+sum(row[k] for k in ("test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","validation_seconds","representation_seconds"))+evaluation_context_seconds
        assert abs(best["joint"]-row["maximum_best_field_gap"])<1e-10
        cases.append(row)
        union_csv(run/"metrics/cases.csv",cases);union_csv(run/"metrics/representation_bounds.csv",bounds)
    previous=json.loads((ROOT/PREV/"metrics/summary.json").read_text())
    old=next(c for c in previous["cases"] if c["case_id"]=="exact_sparse_control");base=cases[0];full=cases[-1]
    for k in ("root_count","matched_count","extra_prediction_count"):assert base[k]==old[k]
    assert abs(base["maximum_field_gap"]-old["maximum_field_gap"])<1e-7
    assert abs(base["max_matched_relative_eta_error"]-old["max_matched_relative_eta_error"])<1e-8
    assert full["matched_count"]==5 and full["extra_prediction_count"]==0
    assert full["max_matched_relative_eta_error"]<cfg["control_eta_tolerance"]
    assert max(full["maximum_field_gap"],full["maximum_E1_gap"],full["maximum_E0_gap"])<cfg["control_field_tolerance"]
    for seal in (space_seal,prediction_seal):
        for p,digest in seal["files"].items():assert sha256(run/p)==digest
    # Best-representation monotonicity only; no monotonic actual-eigenfield claim.
    monotonic=[]
    with (run/"artifacts/spaces/inclusions.csv").open() as f:inclusions=list(csv.DictReader(f))
    for pair in inclusions:
        for field in ("E1","E0","joint"):
            for cid in range(3):
                a=next(r["best_gap"] for r in bounds if r["case_id"]==pair["smaller"] and r["field"]==field and r["cluster_id"]==cid)
                b=next(r["best_gap"] for r in bounds if r["case_id"]==pair["larger"] and r["field"]==field and r["cluster_id"]==cid)
                assert b<=a+1e-9
                monotonic.append(dict(**pair,field=field,cluster_id=cid,smaller_gap=a,larger_gap=b))
    csv_write(run/"metrics/representation_monotonicity.csv",monotonic)
    success=[c["case_id"] for c in cases if c["meets_two_field_accuracy"]]
    compressed=[c["case_id"] for c in cases if c["meets_two_field_accuracy"] and c["final_dofs"]<866]
    summary=dict(phase=cfg["phase"],cases=cases,candidate_count=8,scored_cases=8,failed_candidates=[],
                 two_field_success_cases=success,compressed_two_field_success_cases=compressed,
                 legacy_success_cases=[c["case_id"] for c in cases if c["meets_legacy_accuracy"]],
                 representation_margin_cases=[c["case_id"] for c in cases if c["representation_margin_met"]],
                 common_reference_costs=common,space_common_seconds=space_seal["common_seconds"],
                 space_inclusion_seconds=space_seal["inclusion_check_seconds"],evaluation_context_seconds=evaluation_context_seconds,
                 space_sealed_at_utc=space_seal["sealed_at_utc"],predictions_sealed_at_utc=prediction_seal["sealed_at_utc"],
                 reference_decoded_at_utc=reference_time,total_seconds=time.perf_counter()-started,
                 space_manifest_sha256=sha256(run/"space_manifest.json"),prediction_manifest_sha256=sha256(run/"prediction_manifest.json"),
                 new_training=False,passed_for_U2=False,uses_exact_global_test=True,uses_reference_fields_to_choose_space=False,
                 outcome="structured_space_accuracy_observed" if compressed else "only_full_control_or_targets_not_met",
                 scope="fixed-grid structural diagnostic with global exact tests; no speedup or independent-instance claim")
    return summary,f"""## 实际执行结果

八个预设结构空间全部完成；新双场门槛通过{success}，其中压缩空间为{compressed}。
旧联合门槛通过{summary['legacy_success_cases']}，最佳表示0.5%余量通过{summary['representation_margin_cases']}。
全部空间于{space_seal['sealed_at_utc']}封存，全部预测于{prediction_seal['sealed_at_utc']}封存，参考场数值解码于{reference_time}开始。
原576维精确测试回归一致，866维完整控制与同网格参考一致；171项嵌套最佳距离单调性检查通过。
所有求谱均使用昂贵全局精确测试；没有网络训练、独立实例验证或加速结论。
工作计时{summary['total_seconds']:.6f}秒。全部八案和旧118运行保持完整。
"""


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args();cfg=config()
    names=["25_u1_structured_space_diagnostic.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md",
           "18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]
    report=preregister(ROOT,"E053",cfg,"两个内部空间与公共迹的八组合定位",names).replace("112次历史运行","118次历史运行")
    report=report.replace("精度目标η≤0.001、双场簇距离≤0.01，","新主要精度目标η≤0.001、联合场簇距离≤0.01且每个单场距离≤0.01；旧联合门槛另列，")
    execute_run(ROOT,"E053_structured_trial_spaces",args.run_id,cfg,report,work)
