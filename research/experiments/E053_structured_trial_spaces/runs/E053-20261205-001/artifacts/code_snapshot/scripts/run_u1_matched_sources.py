"""E047: same five source frequencies and same 32 boundary excitations."""
import argparse
import json
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu
from maxwell_research.archive import execute_run
from maxwell_research.nedelec import assemble, load_mesh, whitened
from maxwell_research.u0_diagnostics import shared_maps, coupled_pencil
from maxwell_research.local_reference import pod_in_space
from maxwell_research.projection_diagnostics import load_npz, DATA, REF, E044, E045
from run_neural_evaluation import csv_write
from run_u1_local_pilot import evaluate_case
from u1_run_documentation import preregister

ROOT=Path(__file__).resolve().parents[1]


def config():
    return dict(phase="U1_matched_source_data",probe_seed=8045,probe_count=32,
                source_etas=[[1.25,.08],[1.55,.08],[1.85,.08],[2.15,.08],[2.35,.08]],
                trace_capacities=[8,16,32,64],independent_field_weight=2**-.5,
                rectangle=[1.2,2.4,-.6,.6],eta_target=.001,field_subspace_target=.01,
                structural_tolerance=1e-9,compression_reference_dimension=866,maximum_cases=9,
                relative_inverse_floor=1e-12,new_training=False,dtype="float64/complex128",
                input_artifacts=[DATA,REF,E044+"/artifacts/dictionary.npz",E044+"/artifacts/local_p32_full_trace.npz",
                                 E045+"/artifacts/coupled_sources.npz",E045+"/metrics/summary.json",
                                 "research/results/u1_projection_20261204/baseline_runs.json"])


def individual_metrics(run,case_id,fields,reference,data):
    # Saved eigenvectors already use joint L2 normalization.
    import csv
    matching=list(csv.DictReader((run/f"metrics/{case_id}_root_matching.csv").open()))
    mapping={int(x["reference_index"]):int(x["predicted_index"]) for x in matching}
    G=data["K"]+data["M"];RH=la.cholesky(G);rows=[]
    for cid,indices in enumerate(([0],[1,2],[3,4])):
        valid=all(i in mapping for i in indices);phase_error=None
        if valid and len(indices)==1:
            a=reference[indices[0]].copy();b=fields[mapping[indices[0]]]
            a/=np.sqrt(sum(np.vdot(x,data["M"]@x).real for x in a))
            c=sum(np.vdot(y,G@x) for x,y in zip(a,b));phase=c/abs(c) if abs(c)>1e-30 else 1.
            phase_error=float(np.sqrt(sum(np.vdot(x-phase*y,G@(x-phase*y)).real for x,y in zip(a,b))/
                                      sum(np.vdot(x,G@x).real for x in a)))
        for j,label in ((0,"E1"),(1,"E0")):
            gap=None
            if valid:
                qa=la.qr(RH@reference[indices,j,:].T,mode="economic")[0]
                qb=la.qr(RH@fields[[mapping[i] for i in indices],j,:].T,mode="economic")[0]
                gap=float(la.svdvals(qa-qb@(qb.conj().T@qa))[0])
            rows.append(dict(case_id=case_id,cluster_id=cid,field=label,valid=valid,
                             individual_field_gap=gap,single_root_common_phase_error=phase_error))
    return rows


def work(run,cfg):
    began=time.perf_counter();data=load_npz(ROOT/DATA);old=load_npz(ROOT/E044/"artifacts/dictionary.npz")
    reference=load_npz(ROOT/REF);base=load_npz(ROOT/E044/"artifacts/local_p32_full_trace.npz")
    system=assemble(*load_mesh(ROOT/"reference/matlab_3d",2))
    J1,J0=shared_maps(data["interior"],data["boundary"],len(data["K"]))
    A,B=coupled_pencil(system.K,system.M,J1,J0);G=data["K"]+data["M"]
    Gc=np.asarray(J1.T@G@J1+J0.T@G@J0)
    Aw,Bw=whitened(A.toarray(),Gc),whitened(B.toarray(),Gc)
    kw,mw,bw=[whitened(data[k],data["G"]) for k in ("K","M","B")]
    dictionary=dict(W=old["W"],G=G,Gt=old["G_trace"],R_H=la.cholesky(G),R_coupled=la.cholesky(Gc))
    rng=np.random.default_rng(cfg["probe_seed"]);probes=rng.standard_normal((len(data["boundary"]),cfg["probe_count"]))
    probes/=la.norm(probes,axis=0);boundary_load=data["Rb"].T@probes
    previous=load_npz(ROOT/E045/"artifacts/coupled_sources.npz")
    assert np.array_equal(probes,previous["probes"])
    load_i=np.asarray(data["J"]@boundary_load,dtype=complex)
    load_c=np.zeros((A.shape[0],cfg["probe_count"]),complex);offset=2*len(data["interior"]);load_c[offset:]=boundary_load
    assert np.array_equal(load_c,previous["load"])
    sources={"independent_1":[],"independent_0":[],"coupled":[]};checks=[]
    for idx,(real,imag) in enumerate(cfg["source_etas"]):
        eta=real+1j*imag
        for label,a,c in (("independent_1",2.,16.),("independent_0",1.,1.),("coupled",None,None)):
            tick=time.perf_counter()
            matrix=(A-eta*B).tocsc() if label=="coupled" else (a*system.K-c*eta*system.M-1j*system.B).tocsc()
            load=load_c if label=="coupled" else load_i
            X=splu(matrix).solve(load);solve_seconds=time.perf_counter()-tick
            tick=time.perf_counter();sigma=la.svdvals(Aw-eta*Bw if label=="coupled" else a*kw-c*eta*mw-1j*bw)
            residual=float(la.norm(matrix@X-load)/la.norm(load))
            row=dict(source=label,eta_real=real,eta_imag=imag,relative_residual=residual,
                     beta=float(sigma[-1]),relative_sigma=float(sigma[-1]/sigma[0]),
                     solve_seconds=solve_seconds,stability_check_seconds=time.perf_counter()-tick,
                     replay_relative_difference=None)
            assert residual<cfg["structural_tolerance"] and row["relative_sigma"]>cfg["relative_inverse_floor"]
            if label=="coupled":
                row["replay_relative_difference"]=float(la.norm(X-previous["solutions"][idx])/la.norm(X))
                assert row["replay_relative_difference"]<1e-10
            sources[label].append(X);checks.append(row)
    csv_write(run/"metrics/source_checks.csv",checks)
    np.savez_compressed(run/"artifacts/matched_sources.npz",probes=probes,load_independent=load_i,load_coupled=load_c,
                        etas=np.asarray(cfg["source_etas"]),**{k:np.stack(v) for k,v in sources.items()})
    tick=time.perf_counter();Y={}
    Y["independent"]=np.column_stack([part[data["boundary"]]*cfg["independent_field_weight"]
                  for label in ("independent_1","independent_0") for X in sources[label] for part in (X.real,X.imag)])
    Y["coupled"]=np.column_stack([part[offset:] for X in sources["coupled"] for part in (X.real,X.imag)])
    coarse=old["coarse_trace"];Gt=old["G_trace"];Rt=la.cholesky(Gt)
    complement=la.null_space((Rt@coarse).T);space=la.solve_triangular(Rt,complement,lower=False)
    candidates={};archive={};basis_rows=[]
    for label,snapshots in Y.items():
        t=time.perf_counter();tail,singular=pod_in_space(space,snapshots,Gt)
        candidates[label]=np.column_stack((coarse,tail))
        archive[label+"_R"]=candidates[label];archive[label+"_singular"]=singular
        basis_rows.append(dict(source=label,real_snapshot_columns=snapshots.shape[1],basis_dimension=candidates[label].shape[1],
                               pod_seconds=time.perf_counter()-t))
    trace_seconds=time.perf_counter()-tick
    csv_write(run/"metrics/trace_basis_costs.csv",basis_rows);np.savez_compressed(run/"artifacts/trace_candidates.npz",**archive)
    rows=[];clusters=[];individual=[];stability=[]
    def evaluate(name,arm,R):
        row,fields=evaluate_case(run,cfg,data,system,dictionary,reference["target_eigenvalues"],reference["target_fields"],
                                 [[0],[1,2],[3,4]],base["Z1"],base["Z0"],R,name,arm,None,R.shape[1],
                                 dict(raw_p1=256,raw_p0=256,raw_q=R.shape[1]))
        saved=load_npz(run/f"artifacts/{name}.npz")
        individual.extend(individual_metrics(run,name,saved["target_fields"],reference["target_fields"],data))
        np.savez_compressed(run/f"artifacts/{name}_k.npz",target_k=np.sqrt(saved["target_eigenvalues"].astype(complex)))
        # Reduced direct pencil in the joint Hcurl-orthonormal trial coordinates.
        lift=old["W"]@R;n=len(G);S1=np.column_stack((base["Z1"],np.zeros((n,256)),lift));S0=np.column_stack((np.zeros((n,256)),base["Z0"],lift))
        Ar=2*S1.T@data["K"]@S1-S0.T@data["K"]@S0;Br=16*S1.T@data["M"]@S1-S0.T@data["M"]@S0
        tick=time.perf_counter()
        for real,imag in cfg["source_etas"]:
            sv=la.svdvals(Ar-(real+1j*imag)*Br)
            stability.append(dict(case_id=name,eta_real=real,eta_imag=imag,beta_reduced_direct=float(sv[-1]),relative_sigma=float(sv[-1]/sv[0])))
        row["additional_direct_stability_seconds"]=time.perf_counter()-tick
        rows.append(row);clusters.extend(fields)
        csv_write(run/"metrics/cases.csv",rows);csv_write(run/"metrics/field_clusters.csv",clusters)
        csv_write(run/"metrics/individual_fields.csv",individual);csv_write(run/"metrics/reduced_direct_stability.csv",stability)
        return row
    control=evaluate("full_trace_control","full_trace_control",base["R"])
    for q in cfg["trace_capacities"]:
        for label in ("independent","coupled"):
            evaluate(f"{label}_q{q}",label,candidates[label][:,:q])
    old_cases=json.loads((ROOT/E045/"metrics/summary.json").read_text())["cases"]
    for new_name,old_name in (("full_trace_control","replay_full_trace"),("coupled_q64","coupled_q64")):
        new=next(x for x in rows if x["case_id"]==new_name);old_row=next(x for x in old_cases if x["case_id"]==old_name)
        assert abs(new["max_matched_relative_eta_error"]-old_row["max_matched_relative_eta_error"])<1e-10
        assert abs(new["maximum_field_gap"]-old_row["maximum_field_gap"])<1e-8
    assert len(rows)==cfg["maximum_cases"]
    success=[x["case_id"] for x in rows if x["q"]<288 and x["meets_accuracy"]]
    summary=dict(phase=cfg["phase"],case_count=len(rows),new_training=False,cases=rows,
                 teacher_solve_seconds=sum(x["solve_seconds"] for x in checks),
                 teacher_stability_seconds=sum(x["stability_check_seconds"] for x in checks),trace_basis_seconds=trace_seconds,
                 total_seconds=time.perf_counter()-began,source_compressed_success_cases=success,
                 outcome="matched_source_candidate_accuracy_observed" if success else "matched_source_targets_not_met",
                 passed_for_U2=False,scope="same frequencies/excitations, different equations and observation covariance; fixed development instance")
    return summary,f"""## 实际执行结果

完成9个冻结空间案例，实际压缩边界方案的精度通过列表为{success}。
两组频率、32个输入方向逐项一致；独立源640个实列、耦合源320个实列，场权重一致。
全部字段、根、额外根、每场和共同相位、教师与稳定性分项均已保存。
本次没有改变测试空间或训练网络；不宣称信息量或计算成本相等。
总运行时间{summary['total_seconds']:.6f}秒。
"""


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args();cfg=config()
    names=["19_u1_matched_source_data.md","20_u1_field_metrics.md","18_u1_projection_stability.md",
           "15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","17_u1_trace_data_diagnostic.md","04_discrete_reference_theory.md"]
    execute_run(ROOT,"E047_matched_source_data",args.run_id,cfg,
                preregister(ROOT,"E047",cfg,"同频率、同载荷下比较独立源与耦合源边界模式",names),work)
