"""E044: frozen non-neural local-space and common-trace compression scan."""
import argparse,json,time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run,sha256,dump
from maxwell_research.nedelec import assemble,load_mesh,in_rectangle
from maxwell_research.u0_diagnostics import shared_maps,coupled_pencil,whiten_pair,field_error_split
from maxwell_research.local_reference import source_teachers,build_dictionary,local_space,right_inverse_cholesky
from run_neural_evaluation import csv_write,match_roots

ROOT=Path(__file__).resolve().parents[1]
DATA="research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
REF="research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz"
U0="research/experiments/E043_root_sensitivity/runs/E043-20261204-001/metrics/summary.json"


def configuration():
    assert json.loads((ROOT/U0).read_text())["passed_for_U1"]
    return dict(phase="U1",mesh_level=2,axis_spacing_h=.25,coarse_size_H=.5,overlap=.25,
        source_etas=[[1.35,.25],[1.80,.25],[2.25,.25]],rectangle=[1.2,2.4,-.6,.6],
        capacity_pairs=[[2,2],[4,4],[8,8],[12,12],[16,16],[24,24],[32,32]],
        full_trace_capacities=[8,16,24,32],maximum_cases=20,
        input_artifacts=[DATA,REF,U0,"research/results/u0_20261204/baseline_runs.json"],
        new_training=False,deterministic=True,dtype="float64/complex128",
        reference_cluster_relative_tolerance=1e-8,matching_cutoff=.1,
        eta_target=1e-3,field_subspace_target=1e-2,
        structural_tolerance=1e-9,control_root_tolerance=1e-9,control_field_tolerance=1e-6,
        compression_reference_dimension=866,rank_relative_tolerance=1e-10,
        constraint_rank_tolerance=1e-11,
        speedup_claim=False,scope="fixed-mesh development pilot with full-boundary source teachers")


def prereg(config):
    names=["16_u1_local_space_pilot.md","15_u0_structure_and_sensitivity.md","04_discrete_reference_theory.md"]
    refs="\n".join(f"- [{n}](theory_snapshot/{n})，SHA-256 {sha256(ROOT/'research'/n)}。" for n in names)
    return """# E044：局部参考基与公共边界压缩潜力

本次遵循实验模板，在固定单位立方体、A=2I、N=16I、η=k²下，
先构造无神经网络的局部约束空间和边界模式，再求小型直接传输谱。
全部公式、U1-A/B与U0-A至D的假设/证明、数据生成、指标、
对照和失败规则在下列不可变附件中，构成本报告的一部分。
构基不使用精确传输场；精确场只做开发评分。

""" + refs + "\n\n## 冻结配置\n\n~~~json\n"+json.dumps(config,ensure_ascii=False,indent=2)+"\n~~~\n"


def evaluate_case(run,config,data,system,dictionary,reference,fields,clusters,
                  Z1,Z0,R,case_id,arm,p,q,raw_counts):
    start=time.perf_counter()
    n=len(data["K"]);p1=Z1.shape[1];p0=Z0.shape[1];qdim=R.shape[1]
    W=dictionary["W"]@R
    S1=np.column_stack((Z1,np.zeros((n,p0)),W))
    S0=np.column_stack((np.zeros((n,p1)),Z0,W))
    S=np.vstack((S1,S0));G=data["K"]+data["M"]
    gram=S1.T@G@S1+S0.T@G@S0
    gram_defect=float(la.norm(gram-np.eye(len(gram)))/np.sqrt(len(gram)))
    trace_defect=float(la.norm(S1[data["boundary"]]-S0[data["boundary"]]))
    grad=data["D"].T@data["M"]
    gradient_defect=max(float(la.norm(grad@X)/(max(la.norm(grad)*la.norm(X),1.))) for X in (S1,S0))
    assert max(gram_defect,trace_defect,gradient_defect)<config["structural_tolerance"]
    A=2*S1.T@(system.K@S1)-S0.T@(system.K@S0)
    B=16*S1.T@(system.M@S1)-S0.T@(system.M@S0)
    assembly_seconds=time.perf_counter()-start
    start=time.perf_counter()
    all_roots,vectors=la.eig(A,B)
    ids=np.flatnonzero(in_rectangle(all_roots,config["rectangle"]))
    ids=ids[np.lexsort((all_roots[ids].imag,all_roots[ids].real))]
    predicted=all_roots[ids]
    solve_seconds=time.perf_counter()-start
    start=time.perf_counter()
    matching,stats=match_roots(reference,predicted)
    mapping={x["reference_index"]:x["predicted_index"] for x in matching}
    target_fields=[];residuals=[]
    for k in ids:
        u,v=S1@vectors[:,k],S0@vectors[:,k]
        scale=np.sqrt(np.vdot(u,data["M"]@u).real+np.vdot(v,data["M"]@v).real)
        u=u/scale;v=v/scale
        target_fields.append(np.stack((u,v)))
        r1=2*system.K@u-16*all_roots[k]*(system.M@u)
        r0=system.K@v-all_roots[k]*(system.M@v)
        r=np.r_[r1[data["interior"]],-r0[data["interior"]],
                (r1-r0)[data["boundary"]]]
        dual=la.solve_triangular(dictionary["R_coupled"].T,r,lower=True)
        fieldnorm=np.sqrt(np.vdot(u,G@u).real+np.vdot(v,G@v).real)
        residuals.append(float(la.norm(dual)/fieldnorm))
    target_fields=np.asarray(target_fields)
    RH=dictionary["R_H"]
    White=whiten_pair(S,RH)
    field_rows=[]
    for cid,indices in enumerate(clusters):
        ref=fields[indices].reshape(len(indices),-1).T
        if all(i in mapping for i in indices):
            pred=target_fields[[mapping[i] for i in indices]].reshape(len(indices),-1).T
            split=field_error_split(whiten_pair(ref,RH),whiten_pair(pred,RH),White)
            frow=dict(case_id=case_id,cluster_id=cid,dimension=len(indices),valid=True,**split)
        else:
            Qref=la.qr(whiten_pair(ref,RH),mode="economic")[0]
            best=float(la.svdvals(Qref-White@(White.T@Qref))[0])
            frow=dict(case_id=case_id,cluster_id=cid,dimension=len(indices),valid=False,
                best_gap=best,actual_gap=None,best_fro_squared=None,actual_fro_squared=None,
                within_space_fro_squared=None,representation_fraction=None,
                pythagorean_relative_defect=None,predicted_space_inclusion_defect=None)
        field_rows.append(frow)
    maxgap=max(x["actual_gap"] for x in field_rows) if all(x["valid"] for x in field_rows) else None
    etaerr=stats["max_matched_relative_eta_error"]
    meets=bool(stats["matched_count"]==len(reference) and stats["extra_prediction_count"]==0
               and etaerr is not None and etaerr<=config["eta_target"] and maxgap is not None
               and maxgap<=config["field_subspace_target"])
    row=dict(case_id=case_id,arm=arm,p_per_patch=p,q_per_patch=q,p1=p1,p0=p0,q=qdim,
        final_dofs=p1+p0+qdim,**raw_counts,**stats,
        maximum_field_gap=maxgap,maximum_best_field_gap=max(x["best_gap"] for x in field_rows),
        maximum_full_dual_residual=max(residuals,default=None),
        gram_defect=gram_defect,trace_defect=trace_defect,gradient_defect=gradient_defect,
        meets_accuracy=meets,compressed_accuracy=bool(meets and len(gram)<config["compression_reference_dimension"]),
        assembly_seconds=assembly_seconds,eigensolve_seconds=solve_seconds,
        validation_and_reconstruction_seconds=time.perf_counter()-start)
    np.savez_compressed(run/f"artifacts/{case_id}.npz",Z1=Z1,Z0=Z0,R=R,
        all_eigenvalues=all_roots,target_eigenvalues=predicted,target_fields=target_fields,
        full_dual_residuals=np.asarray(residuals))
    csv_write(run/f"metrics/{case_id}_root_matching.csv",matching)
    dump(run/f"metrics/{case_id}_parameters.json",
         dict(case_id=case_id,arm=arm,p=p,q=q,actual_p1=p1,actual_p0=p0,actual_q=qdim,raw_counts=raw_counts))
    print("case",row,flush=True)
    return row,field_rows


def work(run,config):
    start=time.perf_counter()
    with np.load(ROOT/DATA) as f:data=dict(f)
    system=assemble(*load_mesh(ROOT/"reference/matlab_3d",config["mesh_level"]))
    source_start=time.perf_counter()
    teachers,source_checks=source_teachers(system,data,config["source_etas"])
    teacher_seconds=time.perf_counter()-source_start
    assert max(x["relative_residual"] for x in source_checks)<config["structural_tolerance"]
    csv_write(run/"metrics/source_teacher_checks.csv",source_checks)
    np.savez_compressed(run/"artifacts/source_teachers.npz",
        E1=np.stack(teachers[1]),E0=np.stack(teachers[0]),etas=np.asarray(config["source_etas"]))
    basis_start=time.perf_counter()
    dictionary=build_dictionary(system,data,teachers)
    basis_seconds=time.perf_counter()-basis_start
    G=dictionary["G"];J1,J0=shared_maps(system.interior_edges,system.boundary_edges,len(system.edges))
    dictionary["R_coupled"]=la.cholesky(np.asarray(J1.T@G@J1+J0.T@G@J0),lower=False)
    dictionary["R_H"]=la.cholesky(G,lower=False)
    patch_rows=[]
    raw_archive=dict(W=dictionary["W"],G_trace=dictionary["Gt"],coarse_trace=dictionary["coarse"],
                     global_Z1=dictionary["global_interior"][1][0],global_Z0=dictionary["global_interior"][0][0],
                     global_R=dictionary["global_trace"])
    for k,x in enumerate(dictionary["local"]):
        Q=x["feasible"];grad=data["D"].T@data["M"]@Q
        patch_rows.append(dict(patch_id=k,key=str(x["key"]),tetrahedra=len(x["cells"]),
            active_edges=len(x["active"]),feasible_dimension=Q.shape[1],
            boundary_group_edges=len(x["boundary_local"]),gradient_defect=float(la.norm(grad)),
            external_trace_defect=float(la.norm(Q[data["boundary"]]))))
        for name,value in (("active",x["active"]),("cells",x["cells"]),("boundary",x["boundary_local"]),
                           ("Z1",x["interior"][1][0]),("Z0",x["interior"][0][0]),
                           ("sigma1",x["interior"][1][1]),("sigma0",x["interior"][0][1]),
                           ("R",x["trace"]),("sigma_trace",x["trace_singular"])):
            raw_archive[f"patch_{k}_{name}"]=value
    np.savez_compressed(run/"artifacts/dictionary.npz",**raw_archive)
    csv_write(run/"metrics/patches.csv",patch_rows)
    with np.load(ROOT/REF) as f:reference,fields=f["target_eigenvalues"],f["target_fields"]
    clusters=[]
    for i,eta in enumerate(reference):
        hit=next((c for c in clusters if abs(eta-reference[c[0]])/abs(reference[c[0]])<
                  config["reference_cluster_relative_tolerance"]),None)
        if hit is None:clusters.append([i])
        else:hit.append(i)
    rows,field_rows=[],[]
    def run_case(Z1,Z0,R,case_id,arm,p,q,counts,prep_seconds=0.):
        row,fs=evaluate_case(run,config,data,system,dictionary,reference,fields,clusters,
                            Z1,Z0,R,case_id,arm,p,q,counts)
        row["space_preparation_seconds"]=prep_seconds
        rows.append(row);field_rows.extend(fs)
        csv_write(run/"metrics/cases.csv",rows)
        csv_write(run/"metrics/field_clusters.csv",field_rows)
        return row
    full_i=dictionary["full_interior"];full_t=right_inverse_cholesky(dictionary["Gt"])
    control=run_case(full_i,full_i,full_t,"control_global","complete_constrained",None,None,
                    dict(raw_p1=full_i.shape[1],raw_p0=full_i.shape[1],raw_q=len(full_t)))
    assert control["final_dofs"]==866 and control["root_count"]==5
    assert control["max_matched_relative_eta_error"]<config["control_root_tolerance"]
    assert control["maximum_field_gap"]<config["control_field_tolerance"]
    tick=time.perf_counter()
    z1,z0,r,counts=local_space(dictionary,0,0,full_trace=True,all_feasible=True)
    run_case(z1,z0,r,"control_local","all_local_constraints",None,None,counts,time.perf_counter()-tick)
    for p,q in config["capacity_pairs"]:
        tick=time.perf_counter()
        z1,z0,r,counts=local_space(dictionary,p,q)
        local=run_case(z1,z0,r,f"local_p{p}_q{q}","local",p,q,counts,time.perf_counter()-tick)
        p1,p0,qd=local["p1"],local["p0"],local["q"]
        run_case(dictionary["global_interior"][1][0][:,:p1],
                 dictionary["global_interior"][0][0][:,:p0],dictionary["global_trace"][:,:qd],
                 f"global_match_p{p}_q{q}","global_same_dimensions",p,q,
                 dict(raw_p1=p1,raw_p0=p0,raw_q=qd))
    for p in config["full_trace_capacities"]:
        tick=time.perf_counter()
        z1,z0,r,counts=local_space(dictionary,p,0,full_trace=True)
        run_case(z1,z0,r,f"local_p{p}_full_trace","local_full_trace",p,None,counts,time.perf_counter()-tick)
    assert len(rows)==config["maximum_cases"]
    local_success=[r for r in rows if r["arm"]=="local" and r["compressed_accuracy"]]
    summary=dict(phase="U1",outcome="local_compression_potential_observed" if local_success else "local_targets_not_met",
        case_count=len(rows),new_training=False,teacher_seconds=teacher_seconds,
        dictionary_build_seconds=basis_seconds,total_seconds=time.perf_counter()-start,
        nominal_h=.25,maximum_tetrahedron_diameter=float(np.max([
            la.norm(system.points[c[a]]-system.points[c[b]]) for c in system.cells
            for a in range(4) for b in range(a)])),
        full_coupled_dofs=920,constrained_coupled_dofs=866,
        local_success_case_ids=[x["case_id"] for x in local_success],
        minimum_successful_local_dofs=min((x["final_dofs"] for x in local_success),default=None),
        cases=rows,passed_structure_and_control=True,
        passed_for_U2=bool(local_success),scope="fixed-mesh source-informed reference spaces, no neural or speedup claim")
    narrative=f"""## 实际完成与范围

本次生成6个完整边界源响应，构造8个补丁的两场内部参考模式和8组公共边界模式，
完成20个预设案例，包括同维全局POD、完整边界及完整约束空间对照。
局部共同压缩达到冻结精度且维数低于866的案例：{len(local_success)}。
全部逐案维数、根、双场、残差与耗时见metrics/cases.csv，
空间与根/场原件见artifacts。算法为非神经参考构造，
使用全局物理提升与秩揭示正交化，不能据小矩阵求谱时间声称整体加速。

当前结果只相对固定细网格参考；没有材料/几何留出测试、
连续谱认证或训练新模型。失败容量与额外根均完整保留。
"""
    return summary,narrative


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args()
    cfg=configuration()
    execute_run(ROOT,"E044_local_space_pilot",args.run_id,cfg,prereg(cfg),work)
