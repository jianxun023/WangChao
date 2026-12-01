"""E031: freeze validation selection, then evaluate all fixed models once."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from scipy.optimize import linear_sum_assignment
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.neural_basis import physical_basis,reduced_transmission_pencil
from maxwell_research.nedelec import in_rectangle,whitened

ROOT=Path(__file__).resolve().parents[1]
DATA_REL="research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
REF_REL="research/experiments/E000_reference_audit/runs/E000-20261201-001/artifacts/mesh_level_2.npz"
TRAINING=ROOT/"research/experiments/E030_neural_basis/runs"
TEST=[(1.33,.11),(1.95,.09),(2.28,-.16)]
RECTANGLE=[1.2,2.4,-.6,.6]


def csv_write(path,rows):
    if not rows:
        Path(path).write_text("")
        return
    with Path(path).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def norm2(A):
    return float(la.svdvals(A)[0])


def freeze_selection():
    destination=ROOT/"research/results/stage2_selection.json"
    if destination.exists():
        return destination,json.loads(destination.read_text())
    models=[]
    index=0
    for family in ("mlp","quadratic","trigonometric"):
        for seed in range(101,106):
            index+=1
            run=TRAINING/f"E030-20261201-{index:03d}"
            assert json.loads((run/"status.json").read_text())["state"]=="completed"
            summary=json.loads((run/"metrics/summary.json").read_text())
            assert summary["family"]==family and summary["seed"]==seed
            rel=str((run/"artifacts/learned_basis.npz").relative_to(ROOT))
            models.append(dict(run_id=run.name,family=family,seed=seed,artifact=rel,
                               sha256=sha256(ROOT/rel),validation_max_rho_point=summary["validation_max_rho_point"]))
    scores={family:float(np.mean([m["validation_max_rho_point"] for m in models if m["family"]==family]))
            for family in ("quadratic","trigonometric")}
    selected=min(scores,key=lambda key:(scores[key],key))
    selection={"rule":"minimum five-seed mean of maximum validation rho_point; ties alphabetical",
               "selected_task_formula":selected,"validation_scores":scores,"models":models,
               "test_has_been_evaluated":False}
    dump(destination,selection)
    return destination,selection


def prepare_full_sources(data,etas=None):
    R,Rb=data["R"],data["Rb"]
    Rbi=la.solve_triangular(Rb,np.eye(len(Rb)))
    eigen,vec=la.eigh(data["K"])
    factors={"X":R,"L2":la.cholesky(data["M"]),
             "curl":np.sqrt(np.maximum(eigen,0.))[:,None]*vec.T,
             "trace":Rb@data["J"].T}
    caches=[]
    for er,ei in (TEST if etas is None else etas):
        eta=complex(er,ei);items=[]
        for a,c in ((1.,1.),(2.,16.)):
            L=a*data["K"]-c*eta*data["M"]-1j*data["B"]
            S=la.solve(L,data["load"])
            items.append(dict(L=L,S=S,beta=float(la.svdvals(whitened(L,data["G"]))[-1]),
                denominators={name:norm2(F@S@Rbi) for name,F in factors.items()}))
        T=Rb@(items[1]["S"]-items[0]["S"])[data["boundary"]]@Rbi
        caches.append(dict(er=er,ei=ei,sources=items,T=T,T_inverse_norm=1/float(la.svdvals(T)[-1])))
    return Rbi,factors,caches


def evaluate_sources_cached(P,data,Rbi,factors,caches,probes=None):
    rows=[]
    R,Rb=data["R"],data["Rb"]
    for cache in caches:
        row=dict(eta_real=cache["er"],eta_imag=cache["ei"],dimension=P.shape[1],
                 full_boundary_inverse_norm=cache["T_inverse_norm"])
        reduced=[];relative=[];betar=[];betah=[];covered=[]
        for j,item in enumerate(cache["sources"]):
            Lr=P.T@item["L"]@P
            Sr=P@la.solve(Lr,P.T@data["load"])
            reduced.append(Sr)
            error=(item["S"]-Sr)@Rbi
            for name,F in factors.items():
                absolute=norm2(F@error)
                denom=item["denominators"][name]
                row[f"source_{j}_{name}_absolute_error"]=absolute
                row[f"source_{j}_{name}_denominator"]=denom
                row[f"source_{j}_{name}_relative_error"]=absolute/denom if denom>1e-14 else None
                if name=="X":relative.append(absolute/denom)
            if probes is not None:
                EX=R@error;SX=R@item["S"]@Rbi
                EP=EX@probes;SP=SX@probes
                EC=EX-EP@probes.T;SC=SX-SP@probes.T
                for name,numerator,denominator in (("probe",norm2(EP),norm2(SP)),
                                                     ("probe_complement",norm2(EC),norm2(SC))):
                    row[f"source_{j}_{name}_absolute_error"]=numerator
                    row[f"source_{j}_{name}_denominator"]=denominator
                    row[f"source_{j}_{name}_relative_error"]=numerator/denominator if denominator>1e-14 else None
            beta_r=float(la.svdvals(Lr)[-1]);betar.append(beta_r);betah.append(item["beta"])
            residual=la.solve_triangular(R.T,(data["load"]-item["L"]@Sr)@Rbi,lower=True)
            bound=norm2(residual)/item["beta"]
            row[f"source_{j}_beta_full"]=item["beta"]
            row[f"source_{j}_beta_reduced"]=beta_r
            row[f"source_{j}_residual_bound"]=bound
            covered.append(row[f"source_{j}_X_absolute_error"]<=bound*(1+1e-8)+1e-10)
        Tr=Rb@(reduced[1]-reduced[0])[data["boundary"]]@Rbi
        delta=Tr-cache["T"]
        row.update(max_relative_source_error_X=max(relative),minimum_beta_full=min(betah),
                   minimum_beta_reduced=min(betar),rho_point=norm2(la.solve(cache["T"],delta)),
                   boundary_operator_error=norm2(delta),
                   reciprocity_defect=float(la.norm(Tr-Tr.T)/la.norm(Tr)),residual_bounds_cover=all(covered))
        rows.append(row)
    return rows


def poles(P,data):
    K=P.T@data["K"]@P;M=P.T@data["M"]@P;B=P.T@data["B"]@P
    return [la.eigvals(a*K-1j*B,c*M) for a,c in ((1.,1.),(2.,16.))]


def full_pencil(data):
    I,b=data["interior"],data["boundary"]
    def block(X,a,c):
        ii=X[np.ix_(I,I)];ib=X[np.ix_(I,b)];bi=ib.T;bb=X[np.ix_(b,b)]
        return np.block([[a*ii,np.zeros_like(ii),a*ib],[np.zeros_like(ii),-c*ii,-c*ib],
                         [a*bi,-c*bi,(a-c)*bb]])
    return block(data["K"],2.,1.),block(data["M"],16.,1.)


def match_roots(reference,predicted):
    n,m=len(reference),len(predicted)
    distance=np.abs(reference[:,None]-predicted[None,:])/np.abs(reference[:,None])
    cost=np.zeros((n+m,n+m));cost[:n,:m]=np.where(distance<=.1,distance,1e6)
    cost[:n,m:]=1.;cost[n:,:m]=1.
    ri,ci=linear_sum_assignment(cost)
    pairs=[(i,j) for i,j in zip(ri,ci) if i<n and j<m and distance[i,j]<=.1]
    records=[]
    for i,j in pairs:
        a,b=reference[i],predicted[j]
        records.append(dict(reference_index=int(i),predicted_index=int(j),reference_eta_real=float(a.real),
                            reference_eta_imag=float(a.imag),predicted_eta_real=float(b.real),predicted_eta_imag=float(b.imag),
                            relative_eta_error=float(distance[i,j]),
                            relative_k_error=float(abs(np.sqrt(a)-np.sqrt(b))/abs(np.sqrt(a))),
                            meets_1e_minus_3=bool(distance[i,j]<=1e-3)))
    return records,dict(root_count=m,reference_root_count=n,matched_count=len(pairs),
                        strict_1e_minus_3_count=sum(r["meets_1e_minus_3"] for r in records),
                        missed_reference_count=n-len(pairs),extra_prediction_count=m-len(pairs),
                        max_matched_relative_eta_error=max((r["relative_eta_error"] for r in records),default=None))


def spectral_evaluation(internal,P,data,reference,Af,Bf):
    A,B=reduced_transmission_pencil(internal,data)
    values,vectors=la.eig(A,B)
    ids=np.flatnonzero(in_rectangle(values,RECTANGLE))
    order=np.lexsort((values[ids].imag,values[ids].real));ids=ids[order]
    selected=values[ids]
    matching,stats=match_roots(reference,selected)
    source_poles=poles(P,data)
    counts=[int(np.sum(in_rectangle(z,RECTANGLE))) for z in source_poles]
    pole_union=np.concatenate(source_poles)
    residuals=[];fields=[]
    p=internal.shape[1]
    normA,normB,normAf,normBf=map(la.norm,(A,B,Af,Bf))
    projected_load=P.T@data["load"]
    Rbi=la.solve_triangular(data["Rb"],np.eye(len(data["Rb"])))
    for local,j in enumerate(ids):
        eta=values[j];x=vectors[:,j]
        u=internal@x[:p]+data["Pb"]@x[2*p:]
        v=internal@x[p:2*p]+data["Pb"]@x[2*p:]
        scaling=np.sqrt(float(np.real(np.vdot(u,data["G"]@u)+np.vdot(v,data["G"]@v))))
        u=u/scaling;v=v/scaling
        xf=np.concatenate((u[data["interior"]],v[data["interior"]],u[data["boundary"]]))
        flux=((2*data["K"]-16*eta*data["M"])@u-(data["K"]-eta*data["M"])@v)[data["boundary"]]
        traces=[]
        for a,c in ((1.,1.),(2.,16.)):
            L=a*data["K"]-c*eta*data["M"]-1j*data["B"]
            traces.append(P[data["boundary"]]@la.solve(P.T@L@P,projected_load))
        Tw=data["Rb"]@(traces[1]-traces[0])@Rbi
        boundary_singular=la.svdvals(Tw)
        residuals.append(dict(predicted_index=local,eta_real=float(eta.real),eta_imag=float(eta.imag),
            k_real=float(np.sqrt(eta).real),k_imag=float(np.sqrt(eta).imag),
            reduced_pencil_residual=float(la.norm(A@x-eta*(B@x))/((normA+abs(eta)*normB)*la.norm(x))),
            full_pencil_residual=float(la.norm(Af@xf-eta*(Bf@xf))/((normAf+abs(eta)*normBf)*la.norm(xf))),
            first_trace_residual=float(la.norm(data["Rb"]@(u-v)[data["boundary"]])),
            discrete_weak_boundary_flux_residual=float(la.norm(la.solve_triangular(data["Rb"].T,flux,lower=True))),
            reduced_boundary_relative_smallest_singular_value=float(boundary_singular[-1]/boundary_singular[0]),
            nearest_reduced_source_pole_distance=float(np.min(np.abs(pole_union-eta)))))
        fields.append(np.stack((u,v)))
    stats.update(source_0_poles_in_rectangle=counts[0],source_1_poles_in_rectangle=counts[1],
                 max_reduced_pencil_residual=max((r["reduced_pencil_residual"] for r in residuals),default=None),
                 max_full_pencil_residual=max((r["full_pencil_residual"] for r in residuals),default=None),
                 max_pencil_boundary_equivalence_defect=max((r["reduced_boundary_relative_smallest_singular_value"] for r in residuals),default=None))
    arrays=dict(all_eigenvalues=values,target_eigenvalues=selected,
                target_fields=np.asarray(fields),source_0_poles=source_poles[0],source_1_poles=source_poles[1])
    return matching,stats,residuals,arrays


def preregistration(config):
    lines=[]
    for name in ("08_neural_spectral_evaluation.md","07_neural_basis_experiment.md",
                 "04_discrete_reference_theory.md","02_theory_ledger.md"):
        lines.append(f"- [{name}](theory_snapshot/{name})，SHA-256 `{sha256(ROOT/'research'/name)}`。")
    return """# E031 冻结模型的统一源问题与离散谱测试

## 实验身份与研究问题

本次按照第二轮已冻结方案，对 15 个神经模型和同维数实值 POD 统一评价。验证选择先冻结，之后不训练、不选择种子、不改变测试谱点。状态、时刻、代码版本、硬件依赖与完整命令见 provenance.json/config.json。

## 完整数学模型、定理与假设

下列不可变附件是本报告组成部分，含完整 Maxwell 方程、区域、全部材料元素、边界与阻抗条件、复内积与平方根、有限元空间、三类神经元及损失、N1/N2/N3 的假设结论和完整证明、全部源/谱指标、残差界证明、匹配规则及未核验项。此报告以这些固定版本及 SHA-256 为依据：

"""+"\n".join(lines)+"""

核心条件：Ω=(0,1)³、A=2I、N=16I、η=k²；K、M、B 为最低阶 Nédélec 矩阵，604 个边自由度，288 个边界自由度。G=K+M+B，实空间 P 保留全部边界提升。内部目标维数 128，总维数 416。源矩阵 L₀=K−ηM−iB、L₁=2K−16ηM−iB；全部源问题可逆性用浮点广义谱和点态最小奇异值诊断。N1/N3 为固定离散矩阵的条件式结论，不保证谱精度。未给出全轮廓或连续谱证书。

## 算法和冻结规则

测试点为 1.33+0.11i、1.95+0.09i、2.28−0.16i，完整边界输入算子。直接广义矩阵分解在 η∈(1.2,2.4)+i(−0.6,0.6) 提取根，和 E000 同网格 5 个参考根按相对 η 距离≤0.1 做匹配，另报告≤10⁻³ 达标数、漏根和额外根。重复根按代数重复数匹配，个体特征场误差不评价。每个模型的全阶/降阶残差、两个迹诊断、源极点及全部原始根保存。矩形根数来自全矩阵浮点分解，不采用轮廓采样计数。

记录 X/L²/curl/trace 的完整源算子误差、β_h/β_r、互易性、点态 ρ、残差界、基 Gram 条件数与分项时间。单个种子的失败必须保留，不能按测试结果改模型。文件布局遵循实验报告模板：附录承担模型及证明全文，metrics 保存逐项证据，artifacts 保存原始根/场/极点，日志、代码、输入输出与理论 SHA-256 完整归档。

## 本次配置及预定未执行项

不执行 FiLM、VSR、跨网格学习、连续误差估计、全轮廓区间认证或端到端物理损失训练。配置如下。

```json
"""+json.dumps(config,ensure_ascii=False,indent=2)+"\n```\n"


def work(run,config):
    t0=time.perf_counter()
    selection=json.loads((ROOT/config["selection_artifact"]).read_text())
    with np.load(ROOT/DATA_REL) as f:data={key:f[key] for key in f.files}
    with np.load(ROOT/REF_REL) as f:
        ref=f["transmission_eigenvalues"]
        ref=ref[in_rectangle(ref,RECTANGLE)]
        ref=ref[np.lexsort((ref.imag,ref.real))]
    assert len(ref)==5
    Rbi,factors,caches=prepare_full_sources(data)
    Af,Bf=full_pencil(data)
    full_poles=poles(np.eye(len(data["R"])),data)
    np.savez_compressed(run/"artifacts/full_reference.npz",target_eigenvalues=ref,
                        source_0_poles=full_poles[0],source_1_poles=full_poles[1])
    setup_seconds=time.perf_counter()-t0
    models=[dict(run_id="pod128",family="pod",seed=None,artifact=None)]+selection["models"]
    summaries=[];source_rows=[];match_rows=[];root_rows=[]
    for model in models:
        if model["family"]=="pod":
            P,internal,_,rank=physical_basis(data["teacher"],data)
        else:
            assert sha256(ROOT/model["artifact"])==model["sha256"]
            with np.load(ROOT/model["artifact"]) as f:P=f["P"];internal=f["internal"]
            rank=internal.shape[1]
        start=time.perf_counter()
        source=evaluate_sources_cached(P,data,Rbi,factors,caches)
        source_seconds=time.perf_counter()-start
        start=time.perf_counter()
        matching,spectral,roots,arrays=spectral_evaluation(internal,P,data,ref,Af,Bf)
        spectrum_seconds=time.perf_counter()-start
        identity={key:model[key] for key in ("run_id","family","seed")}
        for collection,target in ((source,source_rows),(matching,match_rows),(roots,root_rows)):
            target.extend({**identity,**row} for row in collection)
        np.savez_compressed(run/f"artifacts/{model['run_id']}_spectrum.npz",**arrays)
        summary={**identity,"internal_rank":rank,"total_dimension":P.shape[1],
                 "max_relative_source_error_X":max(r["max_relative_source_error_X"] for r in source),
                 "max_rho_point":max(r["rho_point"] for r in source),
                 "max_reciprocity_defect":max(r["reciprocity_defect"] for r in source),
                 "minimum_beta_reduced":min(r["minimum_beta_reduced"] for r in source),
                 "residual_bounds_cover":all(r["residual_bounds_cover"] for r in source),
                 "gram_condition":float(np.linalg.cond(P.T@data["G"]@P)),
                 **spectral,"source_evaluation_seconds":source_seconds,"spectral_evaluation_seconds":spectrum_seconds}
        summaries.append(summary)
        dump(run/"metrics/partial_models.json",summaries)
        print(summary,flush=True)
    for name,rows in (("models",summaries),("sources",source_rows),("root_matching",match_rows),("root_residuals",root_rows)):
        csv_write(run/f"metrics/{name}.csv",rows)
    result={"selected_task_formula":selection["selected_task_formula"],"model_count":len(models),
            "full_source_poles_in_rectangle":[int(np.sum(in_rectangle(z,RECTANGLE))) for z in full_poles],
            "setup_seconds":setup_seconds,"models":summaries,
            "all_residual_bounds_cover":all(s["residual_bounds_cover"] for s in summaries)}
    narrative="""## 实际结果、证据与限制

全部冻结模型已按预设规则评价。逐模型主要结果见 metrics/models.csv，三个谱点的完整源误差见 metrics/sources.csv；根匹配、未匹配计数与全阶/降阶残差分别见 metrics/root_matching.csv、models.csv、root_residuals.csv。所有广义根、两个源谱及归一化场保存在 artifacts/*_spectrum.npz；完整参照与全阶极点见 full_reference.npz。

选择结果已经在输入的 stage2_selection.json 中冻结；本次不因测试结果更换胜者。五种子汇总在第二轮总报告完成，任何大源误差、漏根、额外根和未达标均须保留。具体数值不支持跨材料、跨网格、连续谱或全轮廓认证推断。N1 的结构保持与 N3 的有限矩阵等价性不等于足够逼近能力。
"""
    return result,narrative


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True)
    args=p.parse_args()
    selection_path,selection=freeze_selection()
    selection_rel=str(selection_path.relative_to(ROOT))
    config={"selection_artifact":selection_rel,"selected_task_formula":selection["selected_task_formula"],
            "test_etas":TEST,"rectangle":RECTANGLE,"match_relative_eta_cutoff":.1,
            "strict_relative_eta_threshold":1e-3,"dtype":"complex128/float64",
            "input_artifacts":[selection_rel,DATA_REL,REF_REL]+[m["artifact"] for m in selection["models"]]}
    execute_run(ROOT,"E031_neural_evaluation",args.run_id,config,preregistration(config),work)
