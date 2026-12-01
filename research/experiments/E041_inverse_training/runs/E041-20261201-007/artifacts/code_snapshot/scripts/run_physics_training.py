"""E032: paired fine-tuning with basis fitting or differentiable physics."""
import argparse
import copy
import csv
import json
import math
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values,physical_basis,evaluate_sources
from maxwell_research.physics_training import (
    DATA_REL,CACHE_REL,TRAIN_ETAS,STABILITY_ETAS,VALIDATION_ETAS,PROBE_SEED,
    initial_model_rel,tensor_cache,physical_losses,fitting_loss_from_edges)

ROOT=Path(__file__).resolve().parents[1]


def preregistration(config):
    links="\n".join(f"- [{name}](theory_snapshot/{name})，SHA-256 `{sha256(ROOT/'research'/name)}`。"
        for name in ("09_physics_training_experiment.md","07_neural_basis_experiment.md",
                     "08_neural_spectral_evaluation.md","04_discrete_reference_theory.md"))
    return r"""# E032 配对神经物理训练与验证

## 身份、完整数学模型和证明

本次按实验报告模板归档。完整问题、空间/范数、假设、算法、指标及证明作为本报告不可变附件，版本和哈希如下：

"""+links+r"""

Ω=(0,1)³，A=2I、N=16I，η=k²、主值平方根。最终模型为 2curl curl u−16ηu=0、curl curl v−ηv=0，(u−v)×n=0、(2curl u−curl v)×n=0。全部量无量纲化，复内积对第一变量线性。最低阶 Nédélec 空间 604 维，边界 288 维，内部神经基目标 128，总维数 416；有向边按顶点编号递增。

K/M/B 分别是旋度/体质量/切向边界质量，G=K+M+B=RᵀR、H=JᵀBJ=R_bᵀR_b。源方程 L₀=K−ηM−iB、L₁=2K−16ηM−iB，右端 JHg。其阻抗弱式见附件 PH2；一般源不强加传输特征条件。

本次仅使用二次网络 h'=tanh(Wh+U(h⊙h)+b)，两个 109 宽隐藏层、输入 2x−1、线性输出 3×128，共 66874 参数。四点 Gauss 边积分给 Fθ，Q=I−D₀(D₀ᵀMD₀)⁻¹D₀ᵀM，Yθ=QE_IFθ，P_b=QJ。Z 是内部约束空间的固定 G 正交基，W=qr(\mathcal C Fθ)，Uθ=ZW。实空间 span[P_b,Yθ] 与 span[P_b,Uθ] 相同。N1 的假设与完整证明随附，结构保持不保证统一稳定性。

N4 在边界块 C_b=P_bᵀLP_b 及 Schur 矩阵 Wᵀ(E−DᵀC_b⁻¹D)W 可逆时，证明固定边界消元与完整 Galerkin 解等价。N5 在 G/H 正定及源可逆假设下给出 ∥R(S−S̃)R_b⁻¹Ω∥_F≤β_h⁻¹∥R⁻ᵀ(JHR_b⁻¹Ω−LS̃R_b⁻¹Ω)∥_F，并证明求解层微分公式。N6 在正定 Gram 与正 Schur 最小奇异值假设下，给出 PH12 的完整降阶逐点稳定性下界。三条完整证明均在 09 的固定快照。

## 本次算法、目标及公平性

对应种子从第二轮相同二次权重出发，AdamW 重新初始化，500 次更新，学习率 3×10⁻⁴ 余弦降到 3×10⁻⁵，weight_decay=10⁻⁶，裁剪 5，float64/complex128，CPU 两个 Torch 线程。三个组的步骤预算相同而计算成本不同，不声称相同算力。

fit 组优化 L_fit=∥R(Yθ−Φ*)∥²_F/128；residual 组优化

$$\mathcal L_{res}=\frac16\sum_{\eta,j}
\frac{\|R^{-T}(JHR_b^{-1}\Omega-L_j\widetilde S_jR_b^{-1}\Omega)\|_F^2}
{\|R^{-T}JHR_b^{-1}\Omega\|_F^2};$$

stable 组优化 L_res+L_stab，L_stab=(1/6)Σ[max(0,1−σ_min(WᵀE_sW)/τ)]²，τ=0.8×同节点同维实 POD Schur 最小奇异值。没有搜索罚权或读取测试结果调参。Ω 为种子 20261203 的固定 288×32 实高斯薄 QR，训练只覆盖 32 个边界方向；完整有限元测试残差不等于完整边界输入覆盖。

训练三个 η 为 1.25+0.2i、1.8+0.2i、2.35+0.2i，两个源均训练；稳定惩罚只用材料源在 {1.35,1.8,2.25}+i{−0.2,−0.5} 六点。初始化和 POD 阈值含教师成本，不声称从零或无教师学习。

只按本组最低训练目标选择检查点，包括初始权重，保留最佳与最终模型/优化器。每 50 步保存 QR/SVD 数值秩诊断；异常、中断或秩不足保留记录。五个种子 101–105 完整报告，不挑最佳种子。

## 验证与指标

本次只评价新的验证点 1.52+0.12i、2.02−0.22i，完整 288 维边界输入；三个新测试点与传输谱由之后 E033 统一评价。验证选择 residual/stable 的五种子平均最大 ρ_point，先冻结再测试。

源误差 e_X,j=∥R(S_j−S̃_j)R_b⁻¹∥₂/∥RS_jR_b⁻¹∥₂；T=Jᵀ(S₁−S₀)、T_w=R_bTR_b⁻¹，ρ_point=∥T_w⁻¹(T̃_w−T_w)∥₂。记录完整源残差界、全阶/降阶 β、互易缺陷 ∥T̃_w−T̃_wᵀ∥_F/∥T̃_w∥_F、数值秩、G Gram、内部迹/散度及四点/八点积分差。额外边界输出范数及特征场/极点由 E033 检查。

材料正定解析成立，固定矩阵和实基给出条件式结构；可逆性只在所列点做浮点诊断。节点惩罚不证明节点间或全矩形无极点；未知连续误差、材料/几何泛化、FiLM、VSR 均不推断。本次未计算新测试值或最终特征值。

## 固定配置与归档

权重、优化器、逐步曲线、空间基、验证表、日志、理论/源码与输入输出 SHA-256 均保留。provenance.json 保存时间、依赖、硬件、完整命令及代码版本。配置为

```json
"""+json.dumps(config,ensure_ascii=False,indent=2)+"\n```\n"


def objective_diagnostics(model,tensors,tc):
    with torch.no_grad():
        F=edge_values(model,tensors)
        r,s,d=physical_losses(F,tc)
        return {"fit":float(fitting_loss_from_edges(F,tc)),"residual":float(r),"stability":float(s),
                "minimum_stability_ratio":float(d["ratios"].min()),
                "stability_violating_nodes":int((d["ratios"]<1).sum()),
                "schur_sigmas":d["sigma"].numpy().tolist(),"ratios":d["ratios"].numpy().tolist()}


def work(run,config):
    t0=time.perf_counter()
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True);torch.manual_seed(config["seed"]);np.random.seed(config["seed"])
    with np.load(ROOT/DATA_REL) as f:data={k:f[k] for k in f.files}
    with np.load(ROOT/CACHE_REL) as f:cache={k:f[k] for k in f.files}
    tc=tensor_cache(data,cache);tensors=edge_tensors(data)
    model=SpatialBasis("quadratic",109)
    model.load_state_dict(torch.load(ROOT/config["warm_start"],weights_only=True,map_location="cpu")["model"])
    initial=objective_diagnostics(model,tensors,tc);dump(run/"metrics/initial_objectives.json",initial)
    optimizer=torch.optim.AdamW(model.parameters(),lr=3e-4,weight_decay=1e-6)
    prep_seconds=time.perf_counter()-t0
    best_loss=float("inf");best_step=-1;best_state=None;best_opt=None
    rank_rows=[];step=-1;start=time.perf_counter()
    try:
        with (run/"metrics/training_curve.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=["step","objective","fit_loss","residual_loss","stability_loss",
                "learning_rate","gradient_norm","seconds"]);writer.writeheader()
            for step in range(config["steps"]+1):
                optimizer.zero_grad(set_to_none=True)
                F=edge_values(model,tensors)
                fit=fitting_loss_from_edges(F,tc)
                if config["arm"]=="fit":
                    loss=fit;residual=stable=None
                else:
                    residual,stable,_=physical_losses(F,tc,include_stability=config["arm"]=="stable")
                    loss=residual+stable
                value=float(loss.detach())
                if not math.isfinite(value):raise FloatingPointError(f"Nonfinite objective at step {step}")
                if step%50==0:
                    with torch.no_grad():
                        coefficients=tc["mapping"]@F
                        _,qr=torch.linalg.qr(coefficients,mode="reduced")
                        sv=torch.linalg.svdvals(coefficients)
                        rank=int((sv>sv[0]*1e-10).sum())
                        rank_rows.append(dict(step=step,rank=rank,smallest_singular_value=float(sv[-1]),
                            largest_singular_value=float(sv[0]),minimum_qr_diagonal=float(torch.abs(torch.diag(qr)).min())))
                    dump(run/"metrics/rank_checks.json",rank_rows)
                    if rank<128:raise RuntimeError(f"Rank deficiency {rank}/128 at step {step}")
                if value<best_loss:
                    best_loss=value;best_step=step;best_state=copy.deepcopy(model.state_dict());best_opt=copy.deepcopy(optimizer.state_dict())
                lr=3e-5+.5*(3e-4-3e-5)*(1+math.cos(math.pi*min(step,499)/499))
                if step<config["steps"]:
                    for group in optimizer.param_groups:group["lr"]=lr
                    loss.backward()
                    grad=float(torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True))
                    optimizer.step()
                else:grad=None
                writer.writerow(dict(step=step,objective=value,fit_loss=float(fit.detach()),
                    residual_loss=float(residual.detach()) if residual is not None else None,
                    stability_loss=float(stable.detach()) if stable is not None else None,
                    learning_rate=lr,gradient_norm=grad,seconds=time.perf_counter()-start))
                if step%50==0:
                    f.flush();print(f"{config['arm']} seed={config['seed']} step={step} objective={value:.8g} best={best_loss:.8g}",flush=True)
    finally:
        if best_state is not None:
            torch.save({"model":best_state,"optimizer":best_opt,"step":best_step,"loss":best_loss},run/"artifacts/model.pt")
        torch.save({"model":model.state_dict(),"optimizer":optimizer.state_dict(),"step":step},run/"artifacts/final_state.pt")
    training_seconds=time.perf_counter()-start
    model.load_state_dict(best_state)
    start=time.perf_counter()
    final=objective_diagnostics(model,tensors,tc)
    dump(run/"metrics/final_objectives.json",final)
    with torch.no_grad():
        F4=edge_values(model,tensors).numpy();F8=edge_values(model,edge_tensors(data,order=8)).numpy()
    Y=data["QE"]@F4;P,internal,singular,rank=physical_basis(Y,data)
    diag=dict(internal_rank=rank,total_dimension=P.shape[1],smallest_internal_singular_value=float(singular[-1]),
        raw_internal_gram_condition=float((singular[0]/singular[-1])**2),
        orthogonal_basis_gram_condition=float(np.linalg.cond(P.T@data["G"]@P)),
        orthogonal_basis_gram_defect=float(la.norm(P.T@data["G"]@P-np.eye(P.shape[1]))),
        orthogonal_internal_trace_defect=float(la.norm(internal[data["boundary"]])),
        weighted_divergence_relative_defect=float(la.norm(data["D"].T@data["M"]@P)/la.norm(data["M"]@P)),
        edge_quadrature_4_8_relative_difference_X=float(la.norm(data["R"]@data["QE"]@(F4-F8))/la.norm(data["R"]@Y)),
        teacher_to_learned_subspace_gap=float(la.svdvals((np.eye(604)-(data["R"]@internal)@(data["R"]@internal).T)@data["R"]@data["teacher"])[0]))
    np.savez_compressed(run/"artifacts/learned_basis.npz",P=P,internal=internal,Y=Y,F4=F4,F8=F8,singular_values=singular)
    basis_seconds=time.perf_counter()-start
    start=time.perf_counter()
    rows=evaluate_sources(P,data,VALIDATION_ETAS)
    with (run/"metrics/validation.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summary=dict(arm=config["arm"],family="quadratic",seed=config["seed"],parameters=sum(p.numel() for p in model.parameters()),
        best_training_objective=best_loss,best_step=best_step,initial_objectives=initial,final_objectives=final,**diag,
        validation_max_relative_source_error_X=max(r["max_relative_source_error_X"] for r in rows),
        validation_max_rho_point=max(r["rho_point"] for r in rows),
        validation_max_reciprocity_defect=max(r["reciprocity_defect"] for r in rows),
        residual_bounds_cover=all(r["residual_bounds_cover"] for r in rows),
        timing_seconds=dict(preparation=prep_seconds,training=training_seconds,basis_diagnostics=basis_seconds,
                            validation=time.perf_counter()-start),outcome="trained_full_rank" if rank==128 else "trained_rank_deficient")
    print({k:v for k,v in summary.items() if k not in ("initial_objectives","final_objectives")},flush=True)
    narrative=f"""## 实际结果与适用性

本次 {config['arm']}，种子 {config['seed']}，完成 500 次更新。最低自身训练目标 {best_loss:.9g}，最佳步 {best_step}。模型内部秩 {rank}，总维数 {P.shape[1]}。

共同诊断下，采样物理残差损失由 {initial['residual']:.9g} 变为 {final['residual']:.9g}，稳定性罚项由 {initial['stability']:.9g} 变为 {final['stability']:.9g}，最终违反 80% POD Schur 阈值的节点为 {final['stability_violating_nodes']}/6。实际奇异值与阈值比见 metrics/final_objectives.json。

两个完整边界验证点的最大源 X 算子相对误差为 {summary['validation_max_relative_source_error_X']:.9g}，最大 ρ_point={summary['validation_max_rho_point']:.9g}。逐点 β、互易性和完整残差界见 metrics/validation.csv；全部曲线、秩诊断、空间、检查点和优化器均已保存。

本次没有计算新测试谱点或最终传输特征值。需要等待全部五种子、三个组冻结后统一评价；单次源误差或罚项下降不能替代全区域极点排除、谱计数或连续误差结论。采样残差只训练 32 个边界方向，完整边界泛化仍是待检验项。前置教师与第二轮训练成本未消失。
"""
    return summary,narrative


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True)
    p.add_argument("--arm",choices=["fit","residual","stable"],required=True)
    p.add_argument("--seed",type=int,choices=range(101,106),required=True);args=p.parse_args()
    warm=initial_model_rel(args.seed)
    config=dict(arm=args.arm,family="quadratic",width=109,p=128,seed=args.seed,steps=500,
        optimizer="AdamW",lr_initial=3e-4,lr_final=3e-5,weight_decay=1e-6,gradient_clip=5,
        dtype="float64/complex128",torch_threads=2,probe_seed=PROBE_SEED,probe_count=32,
        stability_weight=1. if args.arm=="stable" else 0.,stability_pod_fraction=.8,
        training_etas=TRAIN_ETAS,stability_etas=STABILITY_ETAS,validation_etas=VALIDATION_ETAS,
        warm_start=warm,input_artifacts=[DATA_REL,CACHE_REL,warm],checkpoint="minimum_own_training_objective")
    execute_run(ROOT,"E032_physics_training",args.run_id,config,preregistration(config),work)
