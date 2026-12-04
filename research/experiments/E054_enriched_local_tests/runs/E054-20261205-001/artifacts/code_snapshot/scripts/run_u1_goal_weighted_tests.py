"""E051: compare global, left-goal and joint-goal offline test enrichment."""
import argparse,json,time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run,dump
from maxwell_research.projection_diagnostics import context,score_saved_spectrum,DATA,REF,E044,E045
from maxwell_research.missing_test_directions import project_teacher
from maxwell_research.goal_weighted_tests import spectral_goals,goal_decomposition
from run_u1_projection_diagnostic import select
from run_u1_local_tests import union_csv
from run_neural_evaluation import csv_write,match_roots
from u1_run_documentation import preregister

ROOT=Path(__file__).resolve().parents[1]
OLD="research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
PREV="research/experiments/E049_missing_test_directions/runs/E049-20261205-001"
OUT=ROOT/"research/results/u1_goal_weighted_20261205"
SOURCES=["local_o25","balanced_o25_c0","balanced_o25_c1"]


def config():
    return dict(phase="U1_goal_weighted",sources=SOURCES,arms={"global":[0,2,4,5,8,10],"left":[0,2,4,5],"joint":[0,2,4,5,8,10]},
                planned_cases=49,shift=[1.8,.08],rectangle=[1.2,2.4,-.6,.6],eta_target=.001,field_subspace_target=.01,
                matching_cutoff=.1,timing_repeats=3,cluster_tolerance=.001,cluster_dimensions=[1,2,2],
                cluster_rank_floor=1e-10,zero_right_residual_floor=1e-12,missing_rank_floor=1e-10,basis_rank_floor=1e-12,
                cutoff_gap_flag=1e-8,structural_tolerance=1e-9,new_training=False,dtype="float64/complex128",
                uses_known_target_spectrum=True,uses_exact_global_test_teacher=True,
                input_artifacts=[DATA,REF,E044+"/artifacts/dictionary.npz",E044+"/artifacts/control_global.npz",
                                 E045+"/artifacts/coupled_q64.npz",OLD+"/artifacts/coordinate_system.npz",OLD+"/artifacts/exact_sparse_test.npz",
                                 OLD+"/metrics/summary.json",PREV+"/metrics/summary.json",PREV+"/output_manifest.json",
                                 *[PREV+f"/artifacts/{s}_decomposition.npz" for s in SOURCES],
                                 "research/results/u1_goal_weighted_20261205/baseline_runs.json"])


def work(run,cfg):
    started=time.perf_counter();tick=time.perf_counter();ctx=context(ROOT)
    A,B,Q=ctx["A"],ctx["B"],ctx["Q"];n,r=Q.shape;z=complex(*cfg["shift"]);L=(A-z*B).conj().T
    with np.load(ROOT/OLD/"artifacts/coordinate_system.npz") as f:
        assert all(la.norm(ctx[k]-f[k])/max(la.norm(f[k]),1.)<1e-12 for k in ("A","B","Q","C1","C0"))
    with np.load(ROOT/OLD/"artifacts/exact_sparse_test.npz") as f:exact=f["Y"]
    exactP=la.qr(exact,mode="economic")[0]
    assert la.norm(L@exact-Q)/la.norm(Q)<1e-9
    base_seconds=time.perf_counter()-tick
    tick=time.perf_counter();goals,groups,AQ,BQ=spectral_goals(A,B,Q,exact,cfg);teacher_seconds=time.perf_counter()-tick
    tick=time.perf_counter();np.savez_compressed(run/"artifacts/spectral_teacher.npz",**goals);teacher_archive_seconds=time.perf_counter()-tick
    csv_write(run/"metrics/teacher_clusters.csv",groups)
    old_summary=json.loads((ROOT/OLD/"metrics/summary.json").read_text())
    old={c["case_id"]:c for c in old_summary["cases"]}
    prev={c["case_id"]:c for c in json.loads((ROOT/PREV/"metrics/summary.json").read_text())["cases"]}
    decompositions={};setups={};curves=[]
    for source in cfg["sources"]:
        tick=time.perf_counter()
        with np.load(ROOT/PREV/f"artifacts/{source}_decomposition.npz") as f:d=dict(f)
        P=d["P"];decompositions[source,"global"]=d
        setups[source+"_global"]=dict(build_seconds=time.perf_counter()-tick,archive_seconds=0.,numerical_rank=int(np.sum(d["singular_values"]>cfg["missing_rank_floor"]*d["singular_values"][0])),reused_E049_decomposition=True)
        for arm in ("left","joint"):
            tick=time.perf_counter();goal=goals["H_"+arm];dd,checks=goal_decomposition(P,goal,cfg["missing_rank_floor"])
            build=time.perf_counter()-tick;decompositions[source,arm]=dict(P=P,**dd)
            tick=time.perf_counter();np.savez_compressed(run/f"artifacts/{source}_{arm}_directions.npz",**dd)
            setups[source+"_"+arm]=dict(build_seconds=build,archive_seconds=time.perf_counter()-tick,**checks,reused_E049_decomposition=False)
        for arm in cfg["arms"]:
            for j,s in enumerate(decompositions[source,arm]["singular_values"]):
                curves.append(dict(source=source,arm=arm,index=j+1,singular_value=float(s)))
    dump(run/"metrics/setup_costs.json",setups);csv_write(run/"metrics/goal_singular_values.csv",curves)
    cases=[];checks=[];timings=[];blocks=[]
    specs=[dict(case_id="exact_teacher_control",source=None,method="exact",requested_added=0,actual_added=0)]
    for source in cfg["sources"]:
        for arm,budgets in cfg["arms"].items():
            for m in budgets:
                specs.append(dict(case_id=f"{source}_{arm}_m{m:03d}",source=source,method=arm,requested_added=m,
                                  actual_added=min(m,setups[source+"_"+arm]["numerical_rank"])))
    assert len(specs)==49
    for spec in specs:
        name,source,arm,m=spec["case_id"],spec["source"],spec["method"],spec["actual_added"]
        d=decompositions[source,arm] if source else None
        repetitions=[];firstY=None;firstP=None
        for repeat in range(cfg["timing_repeats"]):
            tick=time.perf_counter();Y=project_teacher(d,exact,m) if source else exact.copy();action=time.perf_counter()-tick
            tick=time.perf_counter();P=la.qr(Y,mode="economic")[0];qr=time.perf_counter()-tick
            if firstY is None:firstY,firstP=Y,P
            diff=float(la.norm(Y-firstY)/max(la.norm(firstY),1.));assert diff<1e-10
            timings.append(dict(case_id=name,repeat=repeat,projection_seconds=action,qr_seconds=qr,total_seconds=action+qr,repeat_difference=diff));repetitions.append(action+qr)
        Y,P=firstY,firstP;median=float(np.median(repetitions));tick=time.perf_counter();sy=la.svdvals(Y)
        rank=int(np.sum(sy>cfg["basis_rank_floor"]*sy[0]));left_error=float(la.norm((Y-exact)@goals["Z_left"],2))
        right_errors=[]
        for g in groups:
            j=g["cluster_id"];X,theta,S=goals[f"X_{j}"],goals[f"theta_{j}"],goals[f"S_{j}"]
            residual=Y.conj().T@S;denom=max(la.norm(Y.conj().T@AQ@X)+la.norm(Y.conj().T@BQ@X@theta),1.)
            er=float(la.norm(residual)/denom);right_errors.append(er)
            left_cluster=float(la.norm((Y-exact)@goals[f"A_{j}"])/max(la.norm(exact@goals[f"A_{j}"]),1.))
            blocks.append(dict(case_id=name,cluster_id=j,right_block_relative_defect=er,left_lift_relative_defect=left_cluster))
        goal_tail=0.;goal_defect=0.;cutoff=None
        if source:
            H=exactP if arm=="global" else goals["H_"+arm]
            U=d["U"][:,:m];remainder=H-d["P"]@(d["P"].conj().T@H)-U@(U.conj().T@H)
            s=d["singular_values"];goal_tail=float(s[m]) if m<len(s) else 0.;goal_defect=float(la.norm(remainder,2))
            assert abs(goal_defect-goal_tail)<1e-9
            cutoff=float((s[m-1]-s[m])/s[m-1]) if 0<m<len(s) and s[m-1]>0 else None
            if arm in ("left","joint") and m==setups[source+"_"+arm]["numerical_rank"]:
                assert left_error<1e-9
                if arm=="joint":assert max(right_errors)<1e-9
        check=dict(**spec,basis_rank=rank,relative_sigma=float(sy[-1]/sy[0]),left_weighted_error=left_error,
                   maximum_right_block_defect=max(right_errors),goal_projection_residual=goal_defect,goal_tail=goal_tail,
                   cutoff_relative_gap=cutoff,near_degenerate_cutoff=cutoff is not None and cutoff<=cfg["cutoff_gap_flag"],
                   adjoint_relative_residual=float(la.norm(L@Y-Q)/la.norm(Q)),test_space_gap=None,anchor_beta=None,anchor_relative_sigma=None)
        if rank==r:
            check["test_space_gap"]=float(la.norm(exactP-P@(P.conj().T@exactP),2))
            sa=la.svdvals(P.conj().T@(A-z*B)@Q);check.update(anchor_beta=float(sa[-1]),anchor_relative_sigma=float(sa[-1]/sa[0]))
            assert la.norm(P.conj().T@P-np.eye(r))<1e-9
        diagnostic=time.perf_counter()-tick;checks.append(check)
        save=time.perf_counter();np.savez_compressed(run/f"artifacts/{name}_test_singular_values.npz",singular_values=sy);archive=time.perf_counter()-save
        if rank<r:
            row=dict(**spec,status="failed_test_rank",basis_rank=rank,final_dofs=r,meets_accuracy=False,test_build_seconds=median,test_diagnostic_seconds=diagnostic,test_archive_seconds=archive)
        else:
            tick=time.perf_counter();Ap=P.conj().T@AQ;Bp=P.conj().T@BQ;assembly=time.perf_counter()-tick
            tick=time.perf_counter();values,vectors=la.eig(Ap,Bp);eig_seconds=time.perf_counter()-tick
            target,coefficients=select(values,vectors,cfg["rectangle"])
            row=score_saved_spectrum(run,cfg,ctx,name,arm,values,target,coefficients,
                  dict(test_build_seconds=median,assembly_seconds=assembly,eigensolve_seconds=eig_seconds,refinement_seconds=0.),match_roots,csv_write)
            row.update(**spec,status="completed",basis_rank=rank,intermediate_dofs=r+m,test_diagnostic_seconds=diagnostic,test_archive_seconds=archive,
                       goal_build_seconds=setups[source+"_"+arm]["build_seconds"] if source else 0.)
            row["measured_reused_teacher_stage_seconds"]=base_seconds+teacher_seconds+row["goal_build_seconds"]+median+diagnostic+assembly+eig_seconds+row["validation_seconds"]
            control=None
            if source is None:control=old["exact_sparse"]
            elif spec["requested_added"]==0:control=old[source]
            elif arm=="global" and spec["requested_added"] in (4,8):control=prev[f"{source}_m{spec['requested_added']:03d}"]
            if control:
                for k in ("root_count","matched_count","extra_prediction_count"):assert row[k]==control[k]
                assert abs(row["max_matched_relative_eta_error"]-control["max_matched_relative_eta_error"])<1e-8
                assert abs(row["maximum_field_gap"]-control["maximum_field_gap"])<1e-7
        cases.append(row)
        union_csv(run/"metrics/cases.csv",cases);union_csv(run/"metrics/test_checks.csv",checks)
        csv_write(run/"metrics/construction_timings.csv",timings);csv_write(run/"metrics/block_preservation.csv",blocks)
    success={arm:[c["case_id"] for c in cases if c["method"]==arm and c["meets_accuracy"]] for arm in cfg["arms"]}
    first={s:{a:next((c["requested_added"] for c in cases if c["source"]==s and c["method"]==a and c["meets_accuracy"]),None) for a in cfg["arms"]} for s in cfg["sources"]}
    summary=dict(phase=cfg["phase"],cases=cases,candidate_count=len(cases),scored_cases=sum(c["status"]=="completed" for c in cases),
                 failed_candidates=[c["case_id"] for c in cases if c["status"]!="completed"],accuracy_success_cases=success,first_tested_success_budget=first,
                 base_seconds=base_seconds,teacher_seconds=teacher_seconds,teacher_archive_seconds=teacher_archive_seconds,total_seconds=time.perf_counter()-started,
                 uses_known_target_spectrum=True,uses_exact_global_test_teacher=True,new_training=False,passed_for_U2=False,
                 full_beta_reference=old_summary["full_beta"],full_beta_origin=OLD+"/metrics/summary.json",
                 reused_teacher_sources=[OLD,PREV],outcome="targeted_oracle_accuracy_observed" if success["left"] or success["joint"] else "targeted_oracle_targets_not_met",
                 scope="known-spectrum offline diagnostic; no prediction, training, arbitrary-geometry or speedup claim")
    return summary,f"""## 实际执行结果

完成49个冻结案例，其中{summary['scored_cases']}个进入求谱；秩失败{summary['failed_candidates']}。
三个起点/三种选择的首个已测达标预算：{first}。
全部目标方案使用已知精确测试及其谱；满预算保留左根/右场块的代数性质已独立于精度门槛检查。
恢复已知根和场只作离线理想对照，额外根照实保留；场仍在原576维空间内。
总工作计时{summary['total_seconds']:.6f}秒；保存全谱、双场、教师、SVD、块残差及所有负结果。
"""


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args();cfg=config()
    names=["23_u1_goal_weighted_tests.md","22_u1_missing_test_directions.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md",
           "18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]
    report=preregister(ROOT,"E051",cfg,"已知目标谱与右场残差的联合测试方向诊断",names).replace("112次历史运行","116次历史运行")
    report=report.replace("参考根只作开发评分，不用来删根、选移位或在线生成基。","全阶有限元参考场只作评分；精确测试小矩阵的已知目标根、左右谱向量参与构造。属于离线理想对照，不用于宣称未知实例预测。所有根保留，不用教师删根。")
    execute_run(ROOT,"E051_goal_weighted_tests",args.run_id,cfg,report,work)
