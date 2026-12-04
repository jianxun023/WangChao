"""E049: 24 frozen offline enrichments and one saved-exact control."""
import argparse, json, time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run, dump
from maxwell_research.projection_diagnostics import context, score_saved_spectrum, DATA, REF, E044, E045
from maxwell_research.missing_test_directions import decompose, project_teacher
from run_u1_projection_diagnostic import select
from run_neural_evaluation import csv_write, match_roots
from run_u1_local_tests import union_csv
from u1_run_documentation import preregister

ROOT = Path(__file__).resolve().parents[1]
E048 = "research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
OUT = ROOT / "research/results/u1_missing_directions_20261205"
SOURCES = ["local_o25", "balanced_o25_c0", "balanced_o25_c1"]


def config():
    return dict(phase="U1_missing_test_directions", sources=SOURCES, added_budgets=[0,4,8,16,32,64,128,290],
                small_budget_limit=32, planned_cases=25, shift=[1.8,.08], rectangle=[1.2,2.4,-.6,.6],
                eta_target=.001, field_subspace_target=.01, matching_cutoff=.1, timing_repeats=3,
                missing_rank_floor=1e-10, basis_rank_floor=1e-12, structural_tolerance=1e-9,
                cutoff_gap_flag=1e-8, dtype="float64/complex128", svd_driver="gesdd", new_training=False,
                uses_exact_global_test_teacher=True, intended_scope="offline potential only, known development instance",
                input_artifacts=[DATA,REF,E044+"/artifacts/dictionary.npz",E044+"/artifacts/control_global.npz",
                                 E045+"/artifacts/coupled_q64.npz",E048+"/output_manifest.json",
                                 E048+"/metrics/summary.json",E048+"/artifacts/coordinate_system.npz",
                                 E048+"/artifacts/exact_sparse_test.npz",
                                 *[E048+f"/artifacts/{s}_test.npz" for s in SOURCES],
                                 "research/results/u1_missing_directions_20261205/baseline_runs.json"])


def work(run, cfg):
    started = time.perf_counter(); tick = time.perf_counter(); ctx = context(ROOT)
    with np.load(ROOT/E048/"artifacts/coordinate_system.npz") as f:
        assert all(la.norm(ctx[k]-f[k])/max(la.norm(f[k]),1.) < 1e-12 for k in ("A","B","Q","C1","C0"))
    with np.load(ROOT/E048/"artifacts/exact_sparse_test.npz") as f: exact = f["Y"]
    common_load_seconds = time.perf_counter()-tick
    Q,A,B = ctx["Q"],ctx["A"],ctx["B"]; n,r = Q.shape; z=complex(*cfg["shift"]); L=(A-z*B).conj().T
    tick=time.perf_counter(); exactP=la.qr(exact,mode="economic")[0]; exact_s=la.svdvals(exact)
    beta=float(la.svdvals(L)[-1]); assert la.norm(L@exact-Q)/la.norm(Q)<1e-9
    reference_checks_seconds=time.perf_counter()-tick
    old=json.loads((ROOT/E048/"metrics/summary.json").read_text()); old_cases={c["case_id"]:c for c in old["cases"]}
    decompositions={}; setups={}; curves=[]; structural=[]
    for source in cfg["sources"]:
        tick=time.perf_counter()
        with np.load(ROOT/E048/f"artifacts/{source}_test.npz") as f: local=f["Y"]
        assert old_cases[source]["basis_rank"]==r
        decomposition,checks=decompose(local,exactP,cfg["missing_rank_floor"])
        seconds=time.perf_counter()-tick; decompositions[source]=decomposition
        save=time.perf_counter(); np.savez_compressed(run/f"artifacts/{source}_decomposition.npz",**decomposition)
        setups[source]=dict(decomposition_seconds=seconds,archive_seconds=time.perf_counter()-save,**checks)
        structural.append(dict(source=source,**checks))
        all_s=np.r_[decomposition["singular_values"],np.zeros(r-(n-r))]
        for j,s in enumerate(all_s): curves.append(dict(source=source,index=j+1,singular_value=float(s),structural_zero=j>=n-r))
    csv_write(run/"metrics/singular_curves.csv",curves); csv_write(run/"metrics/decomposition_checks.csv",structural)
    dump(run/"metrics/setup_costs.json",setups)
    cases=[]; test_rows=[]; times=[]
    specs=[dict(case_id="exact_teacher_control",source=None,requested_added=0,actual_added=0)]
    for source in cfg["sources"]:
        for m in cfg["added_budgets"]:
            specs.append(dict(case_id=f"{source}_m{m:03d}",source=source,requested_added=m,
                              actual_added=min(m,setups[source]["numerical_rank"])))
    for spec in specs:
        name,source,m=spec["case_id"],spec["source"],spec["actual_added"]
        if source:
            decomposition=decompositions[source]; s=decomposition["singular_values"]
            tail=float(s[m]) if m<len(s) else 0.
            fro=float(np.sqrt(np.sum(s[m:]**2))); energy=float(1-np.sum(s[m:]**2)/np.sum(s**2)) if np.any(s) else 1.
            cutoff=float((s[m-1]-s[m])/s[m-1]) if 0<m<len(s) and s[m-1]>0 else None
        else: tail=fro=0.; energy=1.; cutoff=None
        firstY=None; firstP=None; repetitions=[]
        for repeat in range(cfg["timing_repeats"]):
            tick=time.perf_counter(); Y=exact.copy() if source is None else project_teacher(decomposition,exact,m)
            action=time.perf_counter()-tick; tick=time.perf_counter(); P=la.qr(Y,mode="economic")[0]; qr=time.perf_counter()-tick
            if firstY is None: firstY,firstP=Y,P
            diff=float(la.norm(Y-firstY)/max(la.norm(firstY),1.)); assert diff<1e-10
            times.append(dict(case_id=name,repeat=repeat,projection_seconds=action,qr_seconds=qr,total_seconds=action+qr,repeat_difference=diff))
            repetitions.append(action+qr)
        Y,P=firstY,firstP; median=float(np.median(repetitions)); tick=time.perf_counter()
        sy=la.svdvals(Y); rank=int(np.sum(sy>cfg["basis_rank_floor"]*sy[0])) if sy[0] else 0
        check=dict(**spec,basis_rank=rank,relative_sigma=float(sy[-1]/sy[0]),intermediate_dofs=r+m,
                   missing_tail=tail,missing_fro_tail=fro,captured_squared_fraction=energy,cutoff_relative_gap=cutoff,
                   near_degenerate_cutoff=cutoff is not None and cutoff<=cfg["cutoff_gap_flag"],
                   exact_Y_relative_error=float(la.norm(Y-exact,2)/exact_s[0]),
                   adjoint_relative_residual=float(la.norm(L@Y-Q)/la.norm(Q)),
                   sufficient_rank_lower_bound=float(np.sqrt(max(0.,1-tail**2))*exact_s[-1]),
                   actual_sigma_min=float(sy[-1]),test_space_gap=None,anchor_beta=None,anchor_relative_sigma=None)
        assert check["exact_Y_relative_error"]<=tail+1e-9
        assert check["actual_sigma_min"]+1e-9>=check["sufficient_rank_lower_bound"]
        if rank==r:
            gap=float(la.norm(exactP-P@(P.conj().T@exactP),2));check["test_space_gap"]=gap
            assert abs(gap-tail)<1e-9
            anchor=P.conj().T@(A-z*B)@Q; sa=la.svdvals(anchor)
            check.update(anchor_beta=float(sa[-1]),anchor_relative_sigma=float(sa[-1]/sa[0]))
            assert la.norm(P.conj().T@P-np.eye(r))<1e-9
        diag_seconds=time.perf_counter()-tick
        save=time.perf_counter();np.savez_compressed(run/f"artifacts/{name}_test_singular_values.npz",singular_values=sy)
        archive_seconds=time.perf_counter()-save;test_rows.append(check)
        if rank<r:
            row=dict(**spec,status="failed_test_rank",basis_rank=rank,final_dofs=r,meets_accuracy=False,
                     test_build_seconds=median,test_diagnostic_seconds=diag_seconds,test_archive_seconds=archive_seconds)
        else:
            tick=time.perf_counter();Ap=P.conj().T@A@Q;Bp=P.conj().T@B@Q;assembly=time.perf_counter()-tick
            tick=time.perf_counter();values,vectors=la.eig(Ap,Bp);eig_seconds=time.perf_counter()-tick
            target,coefficients=select(values,vectors,cfg["rectangle"])
            row=score_saved_spectrum(run,cfg,ctx,name,"exact_teacher_control" if source is None else "offline_enrichment",
                   values,target,coefficients,dict(test_build_seconds=median,assembly_seconds=assembly,
                   eigensolve_seconds=eig_seconds,refinement_seconds=0.),match_roots,csv_write)
            row.update(**spec,status="completed",basis_rank=rank,test_diagnostic_seconds=diag_seconds,test_archive_seconds=archive_seconds,
                       intermediate_dofs=r+m,missing_tail=tail,captured_squared_fraction=energy)
            row["decomposition_seconds"]=setups[source]["decomposition_seconds"] if source else 0.
            row["measured_reused_teacher_stage_seconds"]=common_load_seconds+reference_checks_seconds+row["decomposition_seconds"]+median+diag_seconds+assembly+eig_seconds+row["validation_seconds"]
            if source is None or spec["requested_added"] in (0,290):
                old_control=old_cases[source if source and spec["requested_added"]==0 else "exact_sparse"]
                assert row["root_count"]==old_control["root_count"] and row["matched_count"]==old_control["matched_count"]
                assert abs(row["max_matched_relative_eta_error"]-old_control["max_matched_relative_eta_error"])<1e-8
                assert abs(row["maximum_field_gap"]-old_control["maximum_field_gap"])<1e-7
        cases.append(row)
        union_csv(run/"metrics/cases.csv",cases);union_csv(run/"metrics/test_checks.csv",test_rows);csv_write(run/"metrics/construction_timings.csv",times)
    assert len(cases)==cfg["planned_cases"]
    success=[c["case_id"] for c in cases if c["source"] is not None and c["meets_accuracy"]]
    small=[c["case_id"] for c in cases if c["source"] is not None and c["requested_added"]<=cfg["small_budget_limit"] and c["meets_accuracy"]]
    first={s:next((c["requested_added"] for c in cases if c["source"]==s and c["meets_accuracy"]),None) for s in cfg["sources"]}
    summary=dict(phase=cfg["phase"],new_training=False,uses_exact_global_test_teacher=True,planned_cases=25,candidate_count=len(cases),
                 cases=cases,scored_cases=sum(c["status"]=="completed" for c in cases),
                 failed_candidates=[c["case_id"] for c in cases if c["status"]!="completed"],
                 accuracy_success_cases=success,small_budget_success_cases=small,first_tested_success_budget=first,
                 common_load_seconds=common_load_seconds,reference_checks_seconds=reference_checks_seconds,full_beta=beta,
                 reused_teacher_source=E048,reused_teacher_costs={s:old_cases[s] for s in ["exact_sparse",*cfg["sources"]]},
                 total_seconds=time.perf_counter()-started,passed_for_U2=False,
                 outcome="small_budget_offline_potential_observed" if small else "small_budget_offline_targets_not_met",
                 scope="one fixed known mesh; no deployment or speedup claim; exact global test teacher used")
    return summary,f"""## 实际执行结果

25个冻结案例中{summary['scored_cases']}个进入求谱，失败候选{summary['failed_candidates']}。
小预算≤32的达标候选：{small}；各起点首个已测达标预算：{first}。
所有候选都使用保存的全局精确测试教师，只是离线潜力结果，不是新网络或廉价在线方法。
原局部m=0和完整补充上限均通过与E048的交叉控制；电场仍在固定576维空间内。
完整奇异值、全部根/两场/簇、源哈希和3次构造计时均保存。总工作计时{summary['total_seconds']:.6f}秒。
"""


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args();cfg=config()
    names=["22_u1_missing_test_directions.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md",
           "18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]
    report=preregister(ROOT,"E049",cfg,"补充少量全局方向能否修复局部测试空间",names).replace("112次历史运行","115次历史运行")
    report+="\n特别说明：精确测试教师参与全部增广构造，精确特征场仅事后评价；本实验不宣称在线学习或加速。\n"
    execute_run(ROOT,"E049_missing_test_directions",args.run_id,cfg,report,work)
