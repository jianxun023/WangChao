"""E045: controlled trace-data diagnostic after the first local-space pilot."""
import argparse,json,time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu
from maxwell_research.archive import execute_run,sha256,dump
from maxwell_research.nedelec import assemble,load_mesh,whitened
from maxwell_research.u0_diagnostics import shared_maps,coupled_pencil
from maxwell_research.local_reference import metric_basis,pod_in_space
from run_neural_evaluation import csv_write
from run_u1_local_pilot import evaluate_case,DATA,REF

ROOT=Path(__file__).resolve().parents[1]
PREVIOUS="research/experiments/E044_local_space_pilot/runs/E044-20261204-001"


def config():
    assert json.loads((ROOT/PREVIOUS/"metrics/summary.json").read_text())["passed_structure_and_control"]
    paths=[DATA,REF,PREVIOUS+"/metrics/summary.json",PREVIOUS+"/artifacts/dictionary.npz"]
    paths += [PREVIOUS+f"/artifacts/local_p{p}_full_trace.npz" for p in (16,24,32)]
    paths += [PREVIOUS+"/artifacts/control_global.npz"]
    return dict(phase="U1_trace_diagnostic",input_artifacts=paths,
        probe_seed=8045,probe_count=32,source_etas=[[1.25,.08],[1.55,.08],[1.85,.08],[2.15,.08],[2.35,.08]],
        trace_capacities=[8,16,32,64],oracle_internal_dimensions=[128,192,256,289],
        rectangle=[1.2,2.4,-.6,.6],eta_target=1e-3,field_subspace_target=1e-2,
        structural_tolerance=1e-9,compression_reference_dimension=866,maximum_cases=13,
        source_relative_sigma_floor=1e-12,source_residual_tolerance=1e-9,
        new_training=False,dtype="float64/complex128",oracle_is_deployable=False,
        scope="fixed development instance; global trace candidates and local interior spaces")


def prereg(cfg):
    names=["17_u1_trace_data_diagnostic.md","16_u1_local_space_pilot.md","15_u0_structure_and_sensitivity.md"]
    refs="\n".join(f"- [{n}](theory_snapshot/{n})，SHA-256 {sha256(ROOT/'research'/n)}。" for n in names)
    return """# E045：边界模式的数据来源诊断

单位立方体，A=2I、N=16I、η=k²，共享迹的三维Maxwell传输特征值问题。
本轮依照实验模板，完整公式、U1-C/D及此前所用证明在以下固定附件。
在E044之后冻结13个对照；oracle明确使用精确目标场，只作上限诊断。
没有训练、独立泛化测试或加速声明。

""" +refs+"\n\n~~~json\n"+json.dumps(cfg,ensure_ascii=False,indent=2)+"\n~~~\n"


def work(run,cfg):
    began=time.perf_counter()
    with np.load(ROOT/DATA) as f:data=dict(f)
    with np.load(ROOT/PREVIOUS/"artifacts/dictionary.npz") as f:old=dict(f)
    with np.load(ROOT/REF) as f:reference,fields=f["target_eigenvalues"],f["target_fields"]
    with np.load(ROOT/PREVIOUS/"artifacts/local_p32_full_trace.npz") as f:
        Z1,Z0,fullR=f["Z1"],f["Z0"],f["R"]
    system=assemble(*load_mesh(ROOT/"reference/matlab_3d",2))
    J1,J0=shared_maps(system.interior_edges,system.boundary_edges,len(system.edges))
    A,B=coupled_pencil(system.K,system.M,J1,J0)
    GH=data["K"]+data["M"]
    coupled_metric=np.asarray(J1.T@GH@J1+J0.T@GH@J0)
    dictionary=dict(W=old["W"],G=GH,Gt=old["G_trace"],
                    R_H=la.cholesky(GH),R_coupled=la.cholesky(coupled_metric))
    trace_offset=2*len(data["interior"])
    rng=np.random.default_rng(cfg["probe_seed"])
    probes=rng.standard_normal((len(data["boundary"]),cfg["probe_count"]))
    probes/=la.norm(probes,axis=0)
    load=np.zeros((A.shape[0],cfg["probe_count"]),complex)
    load[trace_offset:]=data["Rb"].T@probes
    source_rows=[];solutions=[];tick=time.perf_counter()
    Aw,Bw=whitened(A.toarray(),coupled_metric),whitened(B.toarray(),coupled_metric)
    for re,im in cfg["source_etas"]:
        eta=re+1j*im
        F=(A-eta*B).tocsc()
        X=splu(F).solve(load)
        sigma=la.svdvals(Aw-eta*Bw)
        row=dict(eta_real=re,eta_imag=im,relative_residual=float(la.norm(F@X-load)/la.norm(load)),
                 beta=float(sigma[-1]),relative_sigma=float(sigma[-1]/sigma[0]))
        source_rows.append(row);solutions.append(X)
        assert row["relative_residual"]<cfg["source_residual_tolerance"]
        assert row["relative_sigma"]>cfg["source_relative_sigma_floor"]
    source_seconds=time.perf_counter()-tick
    csv_write(run/"metrics/coupled_source_checks.csv",source_rows)
    np.savez_compressed(run/"artifacts/coupled_sources.npz",probes=probes,load=load,
                        solutions=np.stack(solutions),etas=np.asarray(cfg["source_etas"]))
    tick=time.perf_counter()
    Y=np.column_stack([part for X in solutions for part in (X[trace_offset:].real,X[trace_offset:].imag)])
    coarse=old["coarse_trace"];Gt=old["G_trace"];Rt=la.cholesky(Gt)
    complement=la.null_space((Rt@coarse).T)
    space=la.solve_triangular(Rt,complement)
    tail,singular=pod_in_space(space,Y,Gt)
    coupled_R=np.column_stack((coarse,tail))
    exact_trace=fields[:,0,:][:,data["boundary"]].T
    oracle,_=metric_basis(np.column_stack((coarse,exact_trace.real,exact_trace.imag)),Gt)
    trace_basis_seconds=time.perf_counter()-tick
    np.savez_compressed(run/"artifacts/trace_candidates.npz",coupled_R=coupled_R,
                        coupled_singular=singular,oracle_R=oracle,independent_R=old["global_R"])
    clusters=[]
    for i,e in enumerate(reference):
        hit=next((x for x in clusters if abs(e-reference[x[0]])/abs(reference[x[0]])<1e-8),None)
        if hit is None:clusters.append([i])
        else:hit.append(i)
    rows=[];field_rows=[]
    def run_one(a,b,r,name,arm):
        row,fs=evaluate_case(run,cfg,data,system,dictionary,reference,fields,clusters,a,b,r,name,arm,None,r.shape[1],
                            dict(raw_p1=a.shape[1],raw_p0=b.shape[1],raw_q=r.shape[1]))
        rows.append(row);field_rows.extend(fs)
        csv_write(run/"metrics/cases.csv",rows);csv_write(run/"metrics/field_clusters.csv",field_rows)
        return row
    control=run_one(Z1,Z0,fullR,"replay_full_trace","replay_control")
    original=json.loads((ROOT/PREVIOUS/"metrics/summary.json").read_text())
    old_control=next(r for r in original["cases"] if r["case_id"]=="local_p32_full_trace")
    assert abs(control["max_matched_relative_eta_error"]-old_control["max_matched_relative_eta_error"])<1e-10
    assert abs(control["maximum_field_gap"]-old_control["maximum_field_gap"])<1e-8
    for q in cfg["trace_capacities"]:
        run_one(Z1,Z0,old["global_R"][:,:q],f"independent_q{q}","independent_source_trace")
        run_one(Z1,Z0,coupled_R[:,:q],f"coupled_q{q}","coupled_source_trace")
    for p in cfg["oracle_internal_dimensions"]:
        label={128:"local_p16_full_trace",192:"local_p24_full_trace",256:"local_p32_full_trace",289:"control_global"}[p]
        with np.load(ROOT/PREVIOUS/f"artifacts/{label}.npz") as f:a,b=f["Z1"],f["Z0"]
        run_one(a,b,oracle,f"oracle_p{p}","oracle_exact_target_trace")
    assert len(rows)==cfg["maximum_cases"]
    source_success=[x for x in rows if x["arm"]=="coupled_source_trace" and x["compressed_accuracy"]]
    oracle_success=[x for x in rows if x["arm"]=="oracle_exact_target_trace" and x["compressed_accuracy"]]
    summary=dict(phase="U1_trace_diagnostic",case_count=len(rows),new_training=False,
        source_generation_and_stability_seconds=source_seconds,trace_basis_seconds=trace_basis_seconds,
        total_seconds=time.perf_counter()-began,coupled_source_success_cases=[x["case_id"] for x in source_success],
        minimum_coupled_source_successful_dofs=min((x["final_dofs"] for x in source_success),default=None),
        oracle_success_cases=[x["case_id"] for x in oracle_success],
        oracle_trace_dimension=oracle.shape[1],cases=rows,
        outcome="coupled_trace_data_potential_observed" if source_success else "coupled_trace_targets_not_met",
        scope="global trace source-data diagnostic; does not validate a local trace network")
    return summary,f"""## 实际完成

完成13个冻结案例。由耦合源数据构成的边界方案达标{len(source_success)}个；
使用精确目标场的oracle达标{len(oracle_success)}个，二者分开统计。
全部谱、场、源响应、候选基和费用记录已保存。
本次只检验当前离散开发问题的边界数据来源，没有训练或泛化结论。
"""


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args()
    c=config()
    execute_run(ROOT,"E045_trace_data_diagnostic",args.run_id,c,prereg(c),work)
