"""E048: one-pass local adjoint test construction, with sparse exact control."""
import argparse,json,time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu
from maxwell_research.archive import execute_run,dump
from maxwell_research.nedelec import assemble,load_mesh
from maxwell_research.u0_diagnostics import coupled_pencil
from maxwell_research.projection_diagnostics import context,score_saved_spectrum,DATA,REF,E044,E045
from maxwell_research.local_test_spaces import native_context,local_spaces,coarse_space,factor_spaces,apply_local,balanced_action
from run_neural_evaluation import csv_write,match_roots
from run_u1_projection_diagnostic import select
from u1_run_documentation import preregister

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_local_test_20261204"
E046="research/experiments/E046_projection_diagnostic/runs/E046-20261204-001"


def config():
    return dict(phase="U1_local_test",shift=[1.8,.08],overlaps=[0.,.25],coarse_levels=[0,1],timing_repeats=3,
                rectangle=[1.2,2.4,-.6,.6],eta_target=.001,field_subspace_target=.01,matching_cutoff=.1,
                relative_inverse_floor=1e-12,basis_rank_floor=1e-12,structural_tolerance=1e-9,
                planned_cases=9,new_training=False,dtype="float64/complex128",local_sweeps=1,
                cached_factors_allowed_for_all_methods=True,
                input_artifacts=[DATA,REF,E044+"/artifacts/dictionary.npz",E044+"/artifacts/control_global.npz",
                                 E045+"/artifacts/coupled_q64.npz",E046+"/metrics/summary.json",
                                 E046+"/artifacts/inverse_test_1_test_basis.npz",
                                 "research/results/u1_local_test_20261204/baseline_runs.json"])


def union_csv(path,rs):
    import csv
    fields=list(dict.fromkeys(k for r in rs for k in r))
    with Path(path).open("w",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)


def work(run,cfg):
    began=time.perf_counter();tick=time.perf_counter();ctx=context(ROOT);context_seconds=time.perf_counter()-tick
    tick=time.perf_counter();system=assemble(*load_mesh(ROOT/"reference/matlab_3d",2));native=native_context(ctx)
    Af,Bf=coupled_pencil(system.K,system.M,native["J1"],native["J0"])
    native_seconds=time.perf_counter()-tick
    Q,A,B=ctx["Q"],ctx["A"],ctx["B"];z=complex(*cfg["shift"]);L=(A-z*B).conj().T
    Ln=(Af-z*Bf).conj().T.tocsc();r=Q.shape[1]
    tick=time.perf_counter();native_rhs=native["Gc"]@native["C"]@Q;sparse_rhs_seconds=time.perf_counter()-tick
    tick=time.perf_counter();dense_factor=la.lu_factor(L);dense_factor_seconds=time.perf_counter()-tick
    tick=time.perf_counter();sparse_factor=splu(Ln);sparse_factor_seconds=time.perf_counter()-tick
    tick=time.perf_counter();sv=la.svdvals(L);full_beta=float(sv[-1]);reference_check_seconds=time.perf_counter()-tick
    assert sv[-1]/sv[0]>cfg["relative_inverse_floor"]
    np.savez_compressed(run/"artifacts/coordinate_system.npz",A=A,B=B,Q=Q,C1=ctx["C1"],C0=ctx["C0"])
    local={};coarse={};patch_rows=[];block_checks=[];setup={}
    for overlap in cfg["overlaps"]:
        key=f"o{round(overlap*100):02d}"
        spaces,archive,records,rank,seconds=local_spaces(system,ctx,native,overlap)
        factors,checks,cost=factor_spaces(spaces,L,cfg["relative_inverse_floor"])
        local[key]=factors;patch_rows.extend(records)
        for check in checks:block_checks.append(dict(family=key,**check))
        setup[key]=dict(geometry_seconds=seconds,union_dimension=rank,raw_columns=sum(v.shape[1] for v in spaces),**cost)
        np.savez_compressed(run/f"artifacts/patches_{key}.npz",**archive)
    coarse_checks=[]
    for level in cfg["coarse_levels"]:
        V,archive,checks,seconds=coarse_space(ROOT,level,system,ctx,native)
        factors,block,cost=factor_spaces([V],L,cfg["relative_inverse_floor"])
        key=f"c{level}";coarse[key]=factors;setup[key]=dict(geometry_seconds=seconds,dimension=V.shape[1],**cost)
        coarse_checks.append(checks)
        for check in block:block_checks.append(dict(family=key,**check))
        np.savez_compressed(run/f"artifacts/coarse_{key}.npz",**archive)
    csv_write(run/"metrics/patches.csv",patch_rows);csv_write(run/"metrics/coarse_checks.csv",coarse_checks)
    csv_write(run/"metrics/block_checks.csv",block_checks);dump(run/"metrics/setup_costs.json",setup)
    candidate_specs=[dict(case_id="galerkin",arm="control",local=None,coarse=None),
                     dict(case_id="exact_dense",arm="exact_dense",local=None,coarse=None),
                     dict(case_id="exact_sparse",arm="exact_sparse",local=None,coarse=None)]
    for key in local:candidate_specs.append(dict(case_id=f"local_{key}",arm="one_level",local=key,coarse=None))
    for key in local:
        for ck in coarse:candidate_specs.append(dict(case_id=f"balanced_{key}_{ck}",arm="balanced",local=key,coarse=ck))
    assert len(candidate_specs)==cfg["planned_cases"]
    rows=[];timings=[];test_checks=[];exactP=None;exactY=None
    old_summary=json.loads((ROOT/E046/"metrics/summary.json").read_text())
    old_exact=next(c for c in old_summary["cases"] if c["case_id"]=="inverse_test_1")
    for spec in candidate_specs:
        name=spec["case_id"];families=[k for k in (spec["local"],spec["coarse"]) if k is not None]
        pre=sum(setup[k]["geometry_seconds"]+sum(setup[k][a] for a in ("matrix_seconds","factor_seconds","check_seconds")) for k in families)
        if name=="exact_dense":pre=dense_factor_seconds
        if name=="exact_sparse":pre=sparse_rhs_seconds+sparse_factor_seconds
        invalid=[x for x in block_checks if x["family"] in families and not x["valid"]]
        if invalid:
            row=dict(**spec,status="failed_local_inverse",basis_rank=None,final_dofs=r,meets_accuracy=False,preparation_seconds=pre)
            rows.append(row);print("failed case",row,flush=True);continue
        repetitions=[];firstY=None;firstP=None
        for repeat in range(cfg["timing_repeats"]):
            tick=time.perf_counter()
            if name=="galerkin":Y=Q.astype(complex)
            elif name=="exact_dense":Y=la.lu_solve(dense_factor,Q)
            elif name=="exact_sparse":Y=native["dual_map"]@sparse_factor.solve(native_rhs)
            elif spec["coarse"] is None:Y=apply_local(local[spec["local"]],Q)
            else:Y=balanced_action(local[spec["local"]],coarse[spec["coarse"]],L,Q)
            action=time.perf_counter()-tick;tick=time.perf_counter();P=la.qr(Y,mode="economic")[0];qr=time.perf_counter()-tick
            if firstY is None:firstY,firstP=Y,P
            diff=float(la.norm(Y-firstY)/max(la.norm(firstY),1.));assert diff<1e-10
            t=dict(case_id=name,repeat=repeat,action_seconds=action,qr_seconds=qr,total_seconds=action+qr,repeat_relative_difference=diff)
            timings.append(t);repetitions.append(t["total_seconds"])
        Y,P=firstY,firstP;tick=time.perf_counter();s=la.svdvals(Y)
        rank=int(np.sum(s>cfg["basis_rank_floor"]*s[0])) if s[0]>0 else 0
        save_tick=time.perf_counter()
        np.savez_compressed(run/f"artifacts/{name}_test.npz",Y=Y,singular_values=s)
        test_archive_seconds=time.perf_counter()-save_tick
        median=float(np.median(repetitions));check=dict(case_id=name,basis_rank=rank,raw_relative_sigma=float(s[-1]/s[0]) if s[0]>0 else 0.,
             raw_adjoint_relative_residual=float(la.norm(L@Y-Q)/la.norm(Q)),anchor_beta=None,anchor_relative_sigma=None,
             normalized_adjoint_residual_norm=None,normalized_projected_residual_defect=None,test_space_gap=None,
             coarse_balance_relative_defect=None,dense_sparse_relative_difference=None,gram_defect=None)
        if rank<r:
            row=dict(**spec,status="failed_test_rank",basis_rank=rank,final_dofs=r,meets_accuracy=False,preparation_seconds=pre,
                     test_build_seconds=median,test_diagnostic_seconds=time.perf_counter()-tick-test_archive_seconds,
                     test_archive_seconds=test_archive_seconds)
            rows.append(row);test_checks.append(check);print("failed case",row,flush=True);continue
        check["gram_defect"]=float(la.norm(P.conj().T@P-np.eye(r)));assert check["gram_defect"]<1e-9
        if name=="exact_dense":exactY=Y;exactP=P
        if name=="exact_sparse":
            check["dense_sparse_relative_difference"]=float(la.norm(Y-exactY)/la.norm(exactY));assert check["dense_sparse_relative_difference"]<1e-9
        if exactP is not None:check["test_space_gap"]=float(la.svdvals(exactP-P@(P.conj().T@exactP))[0])
        anchor=P.conj().T@L.conj().T@Q;sa=la.svdvals(anchor);check["anchor_beta"]=float(sa[-1]);check["anchor_relative_sigma"]=float(sa[-1]/sa[0])
        if sa[-1]/sa[0]>cfg["relative_inverse_floor"]:
            normalized=la.solve(anchor.conj(),P.T).T
            residual=L@normalized-Q
            check["normalized_adjoint_residual_norm"]=float(la.svdvals(residual)[0])
            check["normalized_projected_residual_defect"]=float(la.norm(Q.T@residual)/max(la.norm(L)*la.norm(normalized),1.))
            assert check["normalized_projected_residual_defect"]<1e-9
        if spec["coarse"]:
            V0=coarse[spec["coarse"]][0][0]
            check["coarse_balance_relative_defect"]=float(la.norm(V0.T@(Q-L@Y))/max(la.norm(L)*la.norm(Y),1.))
            assert check["coarse_balance_relative_defect"]<1e-9
        diagnostics=time.perf_counter()-tick-test_archive_seconds;test_checks.append(check)
        tick=time.perf_counter();Ap=P.conj().T@A@Q;Bp=P.conj().T@B@Q;assembly=time.perf_counter()-tick
        tick=time.perf_counter();values,vectors=la.eig(Ap,Bp);eig_seconds=time.perf_counter()-tick
        target,coefficients=select(values,vectors,cfg["rectangle"])
        row=score_saved_spectrum(run,cfg,ctx,name,spec["arm"],values,target,coefficients,
              dict(test_build_seconds=median,assembly_seconds=assembly,eigensolve_seconds=eig_seconds,refinement_seconds=0.),match_roots,csv_write)
        row.update(status="completed",basis_rank=rank,local=spec["local"],coarse=spec["coarse"],preparation_seconds=pre,
                   test_diagnostic_seconds=diagnostics,test_archive_seconds=test_archive_seconds)
        row["measured_stage_fresh_seconds"]=context_seconds+native_seconds+pre+median+diagnostics+assembly+eig_seconds+row["validation_seconds"]+reference_check_seconds
        row["measured_stage_cached_seconds"]=median+diagnostics+assembly+eig_seconds+row["validation_seconds"]
        rows.append(row)
        if name in ("exact_dense","exact_sparse"):
            assert abs(row["max_matched_relative_eta_error"]-old_exact["max_matched_relative_eta_error"])<1e-10
            assert abs(row["maximum_field_gap"]-old_exact["maximum_field_gap"])<1e-8
        union_csv(run/"metrics/cases.csv",rows)
        csv_write(run/"metrics/test_checks.csv",test_checks);csv_write(run/"metrics/construction_timings.csv",timings)
    # Fill the Galerkin test-space diagnostic after the exact reference exists.
    original=next(x for x in test_checks if x["case_id"]=="galerkin")
    original["test_space_gap"]=float(la.svdvals(exactP-Q@(Q.T@exactP))[0])
    sparse=next(x for x in rows if x["case_id"]=="exact_sparse")
    for row in rows:
        row["cost_potential_vs_sparse"]=bool(row["arm"] in ("one_level","balanced") and row["meets_accuracy"] and
                   row.get("measured_stage_fresh_seconds",float("inf"))<sparse["measured_stage_fresh_seconds"])
    union_csv(run/"metrics/cases.csv",rows);csv_write(run/"metrics/test_checks.csv",test_checks);csv_write(run/"metrics/construction_timings.csv",timings)
    success=[x["case_id"] for x in rows if x["arm"] in ("one_level","balanced") and x["meets_accuracy"]]
    potential=[x["case_id"] for x in rows if x["cost_potential_vs_sparse"]]
    summary=dict(phase=cfg["phase"],new_training=False,cases=rows,planned_cases=9,candidate_count=len(rows),
                 scored_cases=sum(x["status"]=="completed" for x in rows),failed_candidates=[x["case_id"] for x in rows if x["status"]!="completed"],
                 local_accuracy_success_cases=success,cost_potential_cases=potential,context_seconds=context_seconds,
                 native_assembly_seconds=native_seconds,reference_beta_check_seconds=reference_check_seconds,
                 full_beta=full_beta,dense_factor_seconds=dense_factor_seconds,sparse_factor_seconds=sparse_factor_seconds,
                 sparse_rhs_seconds=sparse_rhs_seconds,total_seconds=time.perf_counter()-began,
                 outcome="one_pass_local_accuracy_observed" if success else "one_pass_local_targets_not_met",passed_for_U2=False,
                 scope="fixed development mesh; reused historical trial basis; one-pass local test construction only")
    return summary,f"""## 实际执行结果

完成9个预设候选：{summary['scored_cases']}个进入求谱，{len(summary['failed_candidates'])}个因局部逆或测试列秩条件失败，失败原件均保留。
局部候选精度通过：{success}；当前阶段含准备与验证的成本潜力候选：{potential}。
稠密866阶与稀疏920阶精确测试交叉核验通过。所有恢复场均留在固定576维试探空间。
全部局部块、粗延拓、三次计时、逐根/簇与每场指标、输入/代码快照均已保存。
本次未训练，不把复用历史候选后的阶段计时称为从零开始的全流程加速。
总运行{summary['total_seconds']:.6f}秒。
"""


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args();cfg=config()
    names=["21_u1_local_test_spaces.md","20_u1_field_metrics.md","18_u1_projection_stability.md",
           "15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]
    text=preregister(ROOT,"E048",cfg,"一次局部测试构造与稀疏精确参考的精度/成本对照",names).replace("112次历史运行","114次历史运行")
    execute_run(ROOT,"E048_local_test_spaces",args.run_id,cfg,text,work)
