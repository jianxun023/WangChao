"""E046: same-space Galerkin/refinement/Petrov and exact complement diagnostics."""
import argparse
import json
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run, dump
from maxwell_research.nedelec import in_rectangle
from maxwell_research.projection_diagnostics import context, connected_root_groups, score_saved_spectrum, DATA, REF, E044, E045
from run_neural_evaluation import csv_write, match_roots
from u1_run_documentation import preregister

ROOT = Path(__file__).resolve().parents[1]


def config():
    return dict(phase="U1_projection_diagnostic", rectangle=[1.2,2.4,-.6,.6],
                shifts=[[1.8,0.],[1.8,.08],[1.8,.25]], predicted_cluster_tolerance=.005,
                eta_target=.001, field_subspace_target=.01, matching_cutoff=.1,
                relative_inverse_floor=1e-12, structural_tolerance=1e-9, maximum_cases=5,
                new_training=False, dtype="float64/complex128", deterministic=True,
                exact_complement_is_online=False, inverse_test_is_cheap=False,
                input_artifacts=[DATA,REF,E044+"/artifacts/dictionary.npz",E044+"/artifacts/control_global.npz",
                                 E045+"/artifacts/coupled_q64.npz",E045+"/metrics/summary.json",
                                 "research/results/u1_projection_20261204/baseline_runs.json"])


def select(values, vectors, rectangle):
    ids=np.flatnonzero(in_rectangle(values,rectangle))
    ids=ids[np.lexsort((values[ids].imag,values[ids].real))]
    return values[ids],vectors[:,ids]


def work(run,cfg):
    began=time.perf_counter();tick=time.perf_counter();ctx=context(ROOT)
    Q,A,B=ctx["Q"],ctx["A"],ctx["B"]
    Qp=la.null_space(Q.T);U=np.column_stack((Q,Qp));r=Q.shape[1]
    assert la.norm(U.T@U-np.eye(len(U)))<cfg["structural_tolerance"]
    base_seconds=time.perf_counter()-tick
    np.savez_compressed(run/"artifacts/coordinate_system.npz",A=A,B=B,Q=Q,Q_perp=Qp,
                        C1=ctx["C1"],C0=ctx["C0"],reference_coordinates=ctx["reference_coordinates"])
    rows=[];test_checks=[]
    tick=time.perf_counter();Ar=Q.T@A@Q;Br=Q.T@B@Q;assembly=time.perf_counter()-tick
    tick=time.perf_counter();all_values,all_vectors=la.eig(Ar,Br);solve=time.perf_counter()-tick
    values,vectors=select(all_values,all_vectors,cfg["rectangle"])
    row=score_saved_spectrum(run,cfg,ctx,"galerkin","galerkin",all_values,values,vectors,
                             dict(test_build_seconds=0.,assembly_seconds=assembly,eigensolve_seconds=solve,refinement_seconds=0.),
                             match_roots,csv_write);rows.append(row)
    old=next(x for x in json.loads((ROOT/E045/"metrics/summary.json").read_text())["cases"] if x["case_id"]=="coupled_q64")
    assert abs(row["max_matched_relative_eta_error"]-old["max_matched_relative_eta_error"])<1e-10
    assert abs(row["maximum_field_gap"]-old["maximum_field_gap"])<1e-8
    tick=time.perf_counter();refined=np.zeros_like(vectors,dtype=complex);refinement_rows=[]
    for gid,indices in enumerate(connected_root_groups(values,cfg["predicted_cluster_tolerance"])):
        center=complex(np.mean(values[indices]));matrix=(A-center*B)@Q
        _,singular,vh=la.svd(matrix,full_matrices=False)
        refined[:,indices]=vh.conj().T[:,-len(indices):]
        refinement_rows.append(dict(group_id=gid,indices=str(indices),dimension=len(indices),
                                    center_real=center.real,center_imag=center.imag,
                                    minimum_sigma=float(singular[-1]),block_residual_squared=float(np.sum(singular[-len(indices):]**2))))
    refine_seconds=time.perf_counter()-tick
    csv_write(run/"metrics/refinement_groups.csv",refinement_rows)
    rows.append(score_saved_spectrum(run,cfg,ctx,"block_refined","same_roots_refined_fields",all_values,values,refined,
                dict(test_build_seconds=0.,assembly_seconds=0.,eigensolve_seconds=0.,refinement_seconds=refine_seconds),match_roots,csv_write))
    for index,(real,imag) in enumerate(cfg["shifts"]):
        zeta=real+1j*imag;tick=time.perf_counter();F=A-zeta*B;singular=la.svdvals(F)
        check=dict(case_id=f"inverse_test_{index}",shift_real=real,shift_imag=imag,
                   beta=float(singular[-1]),relative_sigma=float(singular[-1]/singular[0]))
        if check["relative_sigma"]<=cfg["relative_inverse_floor"]:
            check.update(status="failed_shift_invertibility",solve_residual=None,test_gram_condition=None,test_trial_sigma_min=None)
            test_checks.append(check);continue
        Y=la.solve(F.conj().T,Q);check["solve_residual"]=float(la.norm(F.conj().T@Y-Q)/la.norm(Q))
        assert check["solve_residual"]<cfg["structural_tolerance"]
        P=la.qr(Y,mode="economic")[0];check["test_gram_condition"]=float(np.linalg.cond(P.conj().T@P))
        check["test_trial_sigma_min"]=float(la.svdvals(P.conj().T@Q)[-1]);check["status"]="completed"
        build=time.perf_counter()-tick;tick=time.perf_counter();Ap=P.conj().T@A@Q;Bp=P.conj().T@B@Q;assembly=time.perf_counter()-tick
        tick=time.perf_counter();av,vc=la.eig(Ap,Bp);solve=time.perf_counter()-tick;v,c=select(av,vc,cfg["rectangle"])
        # Exact inverse-test identity at the frozen shift, before left QR scaling.
        check["shift_identity_defect"]=float(la.norm(Y.conj().T@F@Q-np.eye(r))/np.sqrt(r))
        assert check["shift_identity_defect"]<cfg["structural_tolerance"]
        np.savez_compressed(run/f"artifacts/inverse_test_{index}_test_basis.npz",P=P,shift=zeta)
        test_checks.append(check)
        rows.append(score_saved_spectrum(run,cfg,ctx,f"inverse_test_{index}","inverse_shift_test",av,v,c,
                    dict(test_build_seconds=build,assembly_seconds=assembly,eigensolve_seconds=solve,refinement_seconds=0.),match_roots,csv_write))
    csv_write(run/"metrics/cases.csv",rows);csv_write(run/"metrics/test_space_checks.csv",test_checks)
    # Exact complement feedback is diagnostic only; no recovered field is scored as a reduced solution.
    tick=time.perf_counter();Ab=U.T@A@U;Bb=U.T@B@U
    nodes=[("projected_root",i,complex(z)) for i,z in enumerate(values)]
    nodes += [("reference_cluster",i,complex(np.mean(ctx["reference"]["target_eigenvalues"][ids]))) for i,ids in enumerate(ctx["clusters"])]
    nodes += [("test_shift",i,complex(a,b)) for i,(a,b) in enumerate(cfg["shifts"])]
    diagnostics=[]
    for kind,index,z in nodes:
        blocks=Ab-z*Bb;F11=blocks[:r,:r];F12=blocks[:r,r:];F21=blocks[r:,:r];F22=blocks[r:,r:]
        sd=la.svdvals(F22);sf=la.svdvals(A-z*B);sr=la.svdvals(F11)
        d=dict(node_kind=kind,index=index,eta_real=z.real,eta_imag=z.imag,
               full_beta=float(sf[-1]),reduced_beta=float(sr[-1]),complement_beta=float(sd[-1]),
               complement_relative_sigma=float(sd[-1]/sd[0]),used_inverse=bool(sd[-1]/sd[0]>cfg["relative_inverse_floor"]))
        d.update({k:None for k in ("schur_beta","feedback_norm","feedback_relative_norm","direction_discarded_residual",
                                  "direction_feedback_norm","correction_relative_norm","identity_defect","logdet_defect","phase_det_defect")})
        if d["used_inverse"]:
            X=la.solve(F22,F21);feedback=F12@X;schur=F11-feedback
            d["schur_beta"]=float(la.svdvals(schur)[-1]);d["feedback_norm"]=float(la.svdvals(feedback)[0]);d["feedback_relative_norm"]=d["feedback_norm"]/sr[0]
            if kind=="projected_root":
                c=vectors[:,index];delta=-X@c
                defect=(A-z*B)@(Q@c+Qp@delta)-Q@(schur@c)
                d.update(direction_discarded_residual=float(la.norm(F21@c)/la.norm(c)),
                         direction_feedback_norm=float(la.norm(feedback@c)/la.norm(c)),
                         correction_relative_norm=float(la.norm(delta)/la.norm(c)),
                         identity_defect=float(la.norm(defect)/max(la.norm(A-z*B)*(la.norm(c)+la.norm(delta)),1.)))
                assert d["identity_defect"]<cfg["structural_tolerance"]
            if kind=="test_shift":
                pf,lf=np.linalg.slogdet(A-z*B);pd,ld=np.linalg.slogdet(F22);ps,ls=np.linalg.slogdet(schur)
                d["logdet_defect"]=float(abs(lf-ld-ls));d["phase_det_defect"]=float(abs(pf-pd*ps))
                assert max(d["logdet_defect"],d["phase_det_defect"])<1e-8
        diagnostics.append(d)
        print("complement",kind,index,"beta",d["complement_beta"],"schur",d["schur_beta"],flush=True)
    diagnostic_seconds=time.perf_counter()-tick
    csv_write(run/"metrics/complement_feedback.csv",diagnostics)
    accuracy=[x["case_id"] for x in rows if x["meets_accuracy"]]
    summary=dict(phase=cfg["phase"],new_training=False,case_count=len(rows),planned_case_count=5,
                 trial_dimension=r,constrained_reference_dimension=len(A),discarded_dimension=Qp.shape[1],
                 coordinate_build_seconds=base_seconds,complement_diagnostic_seconds=diagnostic_seconds,
                 total_seconds=time.perf_counter()-began,trial_conversion_defect=ctx["trial_conversion_defect"],
                 accuracy_success_cases=accuracy,cases=rows,test_checks=test_checks,complement_nodes=len(nodes),
                 outcome="reference_projection_accuracy_observed" if accuracy else "projection_accuracy_targets_not_met",
                 passed_for_U2=False,scope="global reference diagnostics only; no inexpensive local implementation or certification")
    return summary,f"""## 实际执行结果

完成{len(rows)}个求解/场提取案例，精度门槛通过列表为{accuracy}。
同一个576维试探空间保持不变；补空间290维，只用作诊断。
所有额外根、相位/每场指标、完整弱残差和有限点反馈均已保存。
未把精确补空间恢复或866维逆测试的成本隐藏为小空间收益；U2尚未启动。
总运行时间{summary['total_seconds']:.6f}秒，其他分项见metrics/summary.json。
"""


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    cfg=config();names=["18_u1_projection_stability.md","20_u1_field_metrics.md","15_u0_structure_and_sensitivity.md",
                        "16_u1_local_space_pilot.md","17_u1_trace_data_diagnostic.md","04_discrete_reference_theory.md"]
    execute_run(ROOT,"E046_projection_diagnostic",args.run_id,cfg,
                preregister(ROOT,"E046",cfg,"相同空间中诊断投影、场提取和补空间反馈",names),work)
