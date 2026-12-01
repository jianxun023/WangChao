"""E036P: verify exact boundary goals, adjoint identity and four gradients."""
import argparse
import json
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values
from maxwell_research import spectral_goal as sg

ROOT=Path(__file__).resolve().parents[1]


def preregistration(title,config):
    names=("12_spectral_coverage_goal_experiment.md","11_boundary_coverage_experiment.md","09_physics_training_experiment.md",
        "08_neural_spectral_evaluation.md","07_neural_basis_experiment.md","06_reciprocity_and_dual_error.md",
        "04_discrete_reference_theory.md","02_theory_ledger.md")
    links="\n".join(f"- [{n}](theory_snapshot/{n})，SHA-256 `{sha256(ROOT/'research'/n)}`。" for n in names)
    return f"""# {title}

按实验报告模板记录。完整方程、材料、边界、空间、范数、损失、算法及定理/引理的假设和证明以下列不可变全文附件为准，是本报告组成部分：

{links}

Ω=(0,1)³，A=2I、N=16I、η=k²（主值平方根）。最终为2curl curl u−16ηu=0、curl curl v−ηv=0，两场切向迹及2curl u/curl v的切向迹分别匹配。独立源L₀=K−ηM−iB、L₁=2K−16ηM−iB满足SG2阻抗弱式，一般源不强加传输条件。G=K+M+B、H=JᵀBJ为场/边界Gram矩阵。

固定604维边元参考、288个边界提升、128个实值神经内部基，总维数416。二次聚合网络两个109宽隐藏层、66874参数，四点有向边积分与加权梯度投影，八点仅诊断。全部使用float64/complex128；源S̃=P(PᵀLP)⁻¹PᵀJH。完整可逆/正定/实基假设及检查范围在附件中逐项给出。

SG1–SG14定义本轮二因素设计：旧三个上半平面谱点或等数量的分散谱点，完整物理残差或全阶教师辅助的边界源差目标。全边界288输入不变。四组从同一逐种子第四轮full权重出发，500更新，统一取第500步主模型。最小自身损失状态仅诊断，不参与主评价。六节点稳定罚项不变。全阶训练教师成本单列，不能把boundary目标称为无教师物理训练。

N10给出全对偶残差恒等式与同空间对偶残差为零的退化；N11给出目标误差到点态ρ及条件式逆扰动界。SG8是完整边界目标的精确Schur表达。证明在12中完整给出，N8残差压缩证明在11中完整给出，均为有限矩阵的条件式推导，不宣称原创、连续谱或全轮廓认证。

E036P不优化、不读取新验证/测试；等价阈值10⁻⁹、中心差分最低相对误差10⁻⁴，实际目标非零和同空间退化均保留。E036固定500更新，E037在全部模型和验证选择冻结后评价26空间；完整源/边界误差、参考五根匹配、漏根/额外根、极点、残差、时间与失败均保留。持续参考谱不是未知谱测试。

本次配置：

```json
{json.dumps(config,ensure_ascii=False,indent=2)}
```
"""


def work(run,config):
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True);torch.manual_seed(20261205)
    start=time.perf_counter()
    with np.load(ROOT/sg.DATA_REL) as f:data=dict(f)
    with np.load(ROOT/sg.CACHE_REL) as f:old=dict(f)
    cases=[];cache_checks=[]
    for er,ei in sg.ETAS:
        cache,checks=sg.prepare_case(data,old,complex(er,ei));cases.append(cache);cache_checks.append(checks)
    prep_seconds=time.perf_counter()-start
    tc={d:sg.tensor_cache(data,old,cases,d) for d in sg.DOMAINS}
    model=SpatialBasis("quadratic",109);model.load_state_dict(torch.load(ROOT/sg.initial_model_rel(101),weights_only=True)["model"])
    tensors=edge_tensors(data);Fedge=edge_values(model,tensors)
    values,details=sg.losses(Fedge,tc["upper"])
    W=details["W"].detach().numpy();V=np.column_stack((data["Pb"],old["Z"]@W))
    F=data["load"]@la.solve_triangular(data["Rb"],np.eye(288));equivalence=[]
    for i,(er,ei) in enumerate(sg.ETAS):
        cache=cases[i];coords=[];direct_traces=[];dual_errors=[];residual_losses=[];checks=[]
        for j,(a,c) in enumerate(((1.,1.),(2.,16.))):
            L=a*data["K"]-c*complex(er,ei)*data["M"]-1j*data["B"]
            direct=V@la.solve(V.T@L@V,V.T@F);r=F-L@direct
            Cb=data["Pb"].T@L@data["Pb"];D=data["Pb"].T@L@old["Z"]
            b0=la.solve(Cb,data["Pb"].T@F);correction=old["Z"]-data["Pb"]@la.solve(Cb,D)
            X=W@la.solve(W.T@cache["Es"][j]@W,W.T@cache["forcing"][j]);coords.append(X)
            schur=data["Pb"]@b0+correction@X
            trace=data["Rb"]@direct[data["boundary"]];direct_traces.append(trace)
            exact=la.solve(L,F);Zdual=la.solve(L.conj().T,F)
            Zreduced=V@la.solve(V.T@L.conj().T@V,V.T@F)
            true_error=data["Rb"]@(exact-direct)[data["boundary"]]
            dual_error=Zdual.conj().T@r;dual_errors.append(dual_error)
            white_r=la.solve_triangular(data["R"].T,r,lower=True)
            direct_loss=la.norm(white_r)**2/float(cache["denominator"]);residual_losses.append(direct_loss)
            compact=cache["C"][j]-cache["B"][j]@X
            compact_loss=(la.norm(compact)**2+float(cache["perp_energy"][j]))/float(cache["denominator"])
            checks.append(dict(source=j,field_relative_error=float(la.norm(data["R"]@(direct-schur))/la.norm(data["R"]@direct)),
                residual_loss_relative_error=float(abs(compact_loss-direct_loss)/direct_loss),
                adjoint_identity_relative_error=float(la.norm(dual_error-true_error)/la.norm(true_error)),
                reduced_dual_zero_relative_defect=float(la.norm(Zreduced.conj().T@r)/max(la.norm(Zreduced)*la.norm(r),1e-30)),
                true_boundary_error_frobenius=float(la.norm(true_error))))
        direct_delta=direct_traces[1]-direct_traces[0]-cache["T"]
        compact_delta=cache["delta0"]+cache["O"][1]@coords[1]-cache["O"][0]@coords[0]
        dual_delta=-dual_errors[1]+dual_errors[0]
        rho=float(la.svdvals(la.solve(cache["T"],direct_delta))[0])
        bound=float(la.norm(direct_delta)/float(cache["T_sigma_min"]))
        equivalence.append(dict(eta_real=er,eta_imag=ei,sources=checks,
            compact_T_relative_defect=float(la.norm(direct_delta-compact_delta)/la.norm(direct_delta)),
            adjoint_T_relative_defect=float(la.norm(direct_delta-dual_delta)/la.norm(direct_delta)),
            boundary_relative_frobenius=float(la.norm(direct_delta)/np.sqrt(cache["T_frobenius_squared"])),
            rho_point=rho,N11_bound=bound,bound_holds=bool(rho<=bound*(1+1e-9))))
    parameters=tuple(model.parameters());base=[p.detach().clone() for p in parameters]
    direction=[torch.randn_like(p) for p in parameters];scale=torch.sqrt(sum(d.square().sum() for d in direction));direction=[d/scale for d in direction]
    derivatives=[]
    for arm in sg.ARMS:
        objective,domain=arm.split('_')
        def value():
            vals,_=sg.losses(edge_values(model,tensors),tc[domain],objective)
            return vals[objective]+vals["stability"]
        v=value();grads=torch.autograd.grad(v,parameters)
        analytic=float(sum((g*d).sum() for g,d in zip(grads,direction)));errors=[];absolute=[]
        for h in (1e-4,1e-5,1e-6):
            vals=[]
            for sign in (1,-1):
                with torch.no_grad():
                    for p,b,d in zip(parameters,base,direction):p.copy_(b+sign*h*d)
                    vals.append(float(value()))
            numeric=(vals[0]-vals[1])/(2*h);absolute.append(abs(numeric-analytic));errors.append(abs(numeric-analytic)/max(abs(numeric),abs(analytic),1e-10))
        with torch.no_grad():
            for p,b in zip(parameters,base):p.copy_(b)
        derivatives.append(dict(arm=arm,objective=float(v.detach()),analytic=analytic,relative_errors=errors,absolute_errors=absolute,
            passed=bool(min(errors)<1e-4 or (abs(analytic)<1e-10 and min(absolute)<1e-10))))
    passed=bool(all(r["passed"] for r in derivatives) and all(r["compact_T_relative_defect"]<1e-9 and r["adjoint_T_relative_defect"]<1e-9 and r["bound_holds"]
        and all(max(x["field_relative_error"],x["residual_loss_relative_error"],x["adjoint_identity_relative_error"],x["reduced_dual_zero_relative_defect"])<1e-9 and x["true_boundary_error_frobenius"]>0 for x in r["sources"]) for r in equivalence)
        and all(float(c["T_frobenius_squared"])>1e-14 and float(c["T_sigma_min"])>0 for c in cases)
        and all(min(c["boundary_sigma_min"],c["full_L_sigma_min"],c["residual_map_sigma_min"])>0 and max(c["qr_defect"],c["perpendicular_defect"],c["teacher_solve_relative_residual"])<1e-9 for rows in cache_checks for c in rows))
    summary=dict(passed=passed,cache_preparation_seconds=prep_seconds,total_seconds=time.perf_counter()-start,
        source_and_goal_equivalence=equivalence,derivatives=derivatives,cache_checks=cache_checks,
        initial_upper_losses={k:float(v.detach()) for k,v in values.items()},full_teacher_unique_etas=5,full_teacher_sources=10)
    dump(run/"metrics/preflight_checks.json",summary)
    if not passed:raise AssertionError("Goal preflight failed; preserve this run")
    for i,cache in enumerate(cases):np.savez_compressed(run/f"artifacts/case_{i}.npz",**cache)
    print(summary,flush=True)
    return summary,f"## 实际结果\n\n全部预检通过：{passed}。五个唯一η的Schur场、完整残差、边界目标与全对偶恒等式通过预设10⁻⁹相对阈值；同空间对偶残差近零而真实输出误差非零。四个自动微分方向导数通过中心差分，数值见metrics/preflight_checks.json。N11界覆盖全部五点。\n\n全阶教师与缓存准备 {prep_seconds:.3f} 秒，总预检 {summary['total_seconds']:.3f} 秒。没有更新模型或读取新验证/测试。缓存按η分五文件并记录哈希。结论仅为浮点实现核验及条件式有限矩阵公式。\n"


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args()
    cfg=dict(seed=20261205,etas=sg.ETAS,dtype="float64/complex128",torch_threads=2,
        input_artifacts=[sg.DATA_REL,sg.CACHE_REL,sg.initial_model_rel(101)])
    execute_run(ROOT,"E036P_goal_preflight",args.run_id,cfg,preregistration("E036P 谱覆盖与边界目标预检",cfg),work)
