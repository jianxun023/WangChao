"""E032P: verify differentiable physics and freeze training caches."""
import argparse
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run,sha256
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values
from maxwell_research.nedelec import whitened
from maxwell_research.physics_training import (
    DATA_REL,TRAIN_ETAS,STABILITY_ETAS,PROBE_SEED,initial_model_rel,
    prepare_physics_cache,tensor_cache,physical_losses)

ROOT=Path(__file__).resolve().parents[1]


def preregistration():
    name="09_physics_training_experiment.md"
    return f"""# E032P 可微物理求解预检与缓存冻结

本次按实验报告模板的模型、假设、算法、指标、证明和复现要求，采用完整固定附件 [{name}](theory_snapshot/{name})，版本 v0.1，SHA-256 `{sha256(ROOT/'research'/name)}`。附件 PH1–PH12 包含全部方程、材料、边界、空间、范数、实际网络和损失、N4/N5/N6 完整假设与证明、三组消融规则及固定划分，是本报告不可变组成部分。04/07/08 的完整背景与证明亦归档。

Ω=(0,1)³，A=2I、N=16I，604 个边元自由度，完整边界维数 288，内部神经基 128，两个复对称阻抗源 L₀=K−ηM−iB、L₁=2K−16ηM−iB。预检使用第二轮种子 101 的二次权重，不更新权重，不评价新的验证/测试谱点。

随机边界探测为固定种子 {PROBE_SEED} 的 288×32 实高斯薄 QR。目标是核验边界 Schur 消元及完整有限元残差、反向传播、逐点 Schur 下界，而不是检验求解性能。预设等价容差 10⁻⁹，方向导数相对容差 10⁻⁴；全部导数小于 10⁻¹⁰ 时用绝对差。依次检查 residual、stability 和平均 Schur 最小奇异值，以覆盖即使罚项为零时的 SVD 求导路径。中心差分 h=10⁻⁴、10⁻⁵、10⁻⁶。

所有训练/稳定节点的边界块最小奇异值须为正；归一化表示误差及 Z 的 G 正交误差须小于 10⁻⁹。每个训练源的 Schur 场与完整 416 维 Galerkin 解比较，全部稳定节点核查 PH12 下界不超过直接 β_r（数值容差 10⁻⁸）。此检查不提供区间认证。

本次会计时一次实际目标及梯度计算，但不优化、不据此修改已冻结 500 步预算。通过后保存 physics_cache.npz，后续每次运行记录 SHA-256。失败时保留全部异常、配置与快照，使用新编号修复。
"""


def work(run,config):
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True);torch.manual_seed(PROBE_SEED)
    started=time.perf_counter()
    with np.load(ROOT/DATA_REL) as f:data={key:f[key] for key in f.files}
    cache=prepare_physics_cache(data)
    preparation_seconds=time.perf_counter()-started
    tc=tensor_cache(data,cache)
    model=SpatialBasis("quadratic",109)
    model.load_state_dict(torch.load(ROOT/initial_model_rel(101),weights_only=True)["model"])
    tensors=edge_tensors(data)
    F=edge_values(model,tensors)
    lr,ls,details=physical_losses(F,tc)
    W=details["W"].detach().numpy();U=cache["Z"]@W
    V=np.column_stack((data["Pb"],U));Rbi=la.solve_triangular(data["Rb"],np.eye(288))
    load=data["load"]@Rbi@cache["probes"]
    equivalence=[]
    index=0
    for er,ei in TRAIN_ETAS:
        for a,c in ((1.,1.),(2.,16.)):
            L=a*data["K"]-c*complex(er,ei)*data["M"]-1j*data["B"]
            exact=V@la.solve(V.T@L@V,V.T@load)
            coords=details["coordinates"][index].detach().numpy()
            schur=data["Pb"]@cache["train_c0"][index]+(cache["Z"]-data["Pb"]@cache["train_CinvD"][index])@coords
            exact_res=la.solve_triangular(data["R"].T,load-L@exact,lower=True)
            schur_res=details["residual"][index].detach().numpy()
            row=dict(eta_real=er,eta_imag=ei,material_c=c,
                     solution_relative_error=float(la.norm(data["R"]@(schur-exact))/la.norm(data["R"]@exact)),
                     residual_relative_error=float(la.norm(schur_res-exact_res)/la.norm(exact_res)))
            equivalence.append(row);index+=1
    stability=[]
    Gr=V.T@data["G"]@V
    for index,(er,ei) in enumerate(STABILITY_ETAS):
        L=2*data["K"]-16*complex(er,ei)*data["M"]-1j*data["B"]
        beta=float(la.svdvals(whitened(V.T@L@V,Gr))[-1])
        s=float(la.svdvals(W.T@cache["stable_Es"][index]@W)[-1])
        d=float(la.svdvals(cache["stable_CinvD"][index]@W)[0])
        cinv=1/float(la.svdvals(cache["stable_Cb"][index])[-1])
        bound=1/(la.eigvalsh(Gr)[-1]*(1+d)**2*max(cinv,1/s))
        stability.append(dict(eta_real=er,eta_imag=ei,schur_sigma=s,tau=float(cache["stable_tau"][index]),
                              beta_direct=beta,beta_conditional_lower_bound=float(bound),bound_holds=bool(bound<=beta*(1+1e-8))))
    parameters=tuple(model.parameters())
    base=[p.detach().clone() for p in parameters]
    direction=[torch.randn_like(p) for p in parameters]
    scale=torch.sqrt(sum(d.square().sum() for d in direction));direction=[d/scale for d in direction]
    derivative_rows=[]
    for name in ("residual","stability","mean_schur_sigma"):
        def value():
            r,s,d=physical_losses(edge_values(model,tensors),tc)
            return {"residual":r,"stability":s,"mean_schur_sigma":d["sigma"].mean()}[name]
        objective=value()
        grad=torch.autograd.grad(objective,parameters)
        analytic=float(sum((g*d).sum() for g,d in zip(grad,direction)))
        errors=[];absolute=[]
        for h in (1e-4,1e-5,1e-6):
            values=[]
            for sign in (1,-1):
                with torch.no_grad():
                    for p,b,d in zip(parameters,base,direction):p.copy_(b+sign*h*d)
                    values.append(float(value()))
            numerical=(values[0]-values[1])/(2*h)
            errors.append(abs(numerical-analytic)/max(abs(numerical),abs(analytic),1e-10))
            absolute.append(abs(numerical-analytic))
        with torch.no_grad():
            for p,b in zip(parameters,base):p.copy_(b)
        derivative_rows.append(dict(objective=name,value=float(objective.detach()),analytic_directional_derivative=analytic,
                                    relative_errors=errors,absolute_errors=absolute,
                                    passed=bool(min(errors)<1e-4 or (abs(analytic)<1e-10 and min(absolute)<1e-10))))
        print(derivative_rows[-1],flush=True)
    timer=time.perf_counter()
    r,s,_=physical_losses(edge_values(model,tensors),tc)
    (r+s).backward()
    backward_seconds=time.perf_counter()-timer
    representation=float(cache["representation_relative_defect"])
    gram=float(la.norm(cache["Z"].T@data["G"]@cache["Z"]-np.eye(289)))
    passed=(representation<1e-9 and gram<1e-9 and
        min(cache["train_boundary_minimum_singular_value"])>0 and min(cache["stable_boundary_minimum_singular_value"])>0 and
        all(r["solution_relative_error"]<1e-9 and r["residual_relative_error"]<1e-9 for r in equivalence) and
        all(r["bound_holds"] for r in stability) and all(r["passed"] for r in derivative_rows))
    from maxwell_research.archive import dump
    summary=dict(passed=bool(passed),representation_relative_defect=representation,Z_gram_defect=gram,
                 source_equivalence=equivalence,stability_bound_checks=stability,derivative_checks=derivative_rows,
                 preparation_seconds=preparation_seconds,one_forward_backward_seconds=backward_seconds,
                 initial_physical_residual_loss=float(lr.detach()),initial_stability_loss=float(ls.detach()))
    dump(run/"metrics/preflight_checks.json",summary)
    if not passed:raise AssertionError("Physics preflight failed; preserve this run")
    np.savez_compressed(run/"artifacts/physics_cache.npz",**cache)
    print(summary,flush=True)
    narrative=f"""## 实际结果及适用性

全部预检通过：{passed}。Z 表示映射缺陷 {representation:.3e}，G 正交缺陷 {gram:.3e}。完整求解与 Schur 解、完整残差、PH12 逐点界、三个目标的自动微分均通过预注册容差，数值见 metrics/preflight_checks.json。

缓存准备耗时 {preparation_seconds:.3f} 秒，一次实际 residual+stable 前向反向耗时 {backward_seconds:.3f} 秒。初始采样残差损失 {float(lr.detach()):.8g}，稳定性罚项 {float(ls.detach()):.8g}。未更新任何网络权重，未计算新验证/测试数据或传输特征值。

N4/N5/N6 的逐点代数实现得到数值支持；不存在全边界训练覆盖、节点间极点排除、全轮廓或连续谱认证结论。冻结缓存为 artifacts/physics_cache.npz，输入、代码、配置、证明和输出哈希均保留。
"""
    return summary,narrative


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args()
    execute_run(ROOT,"E032P_physics_preflight",args.run_id,
        {"seed":PROBE_SEED,"probes":32,"warm_start_seed":101,"input_artifacts":[DATA_REL,initial_model_rel(101)],
         "dtype":"float64/complex128","torch_threads":2},preregistration(),work)
