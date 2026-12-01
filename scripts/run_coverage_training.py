"""E034: paired boundary-coverage training with a common full objective."""
import argparse
import copy
import csv
import math
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run,dump
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values,physical_basis,evaluate_sources
from maxwell_research import boundary_coverage as bc
from run_coverage_preflight import preregistration

ROOT=Path(__file__).resolve().parents[1]


def diagnostics(model,tensors,tc,active):
    with torch.no_grad():
        F=edge_values(model,tensors)
        r,s,d=bc.losses(F,tc,bc.full_projection(tc))
        active_r,_,_=bc.losses(F,tc,active)
    return dict(full_residual=float(r),active_residual=float(active_r),stability=float(s),common_objective=float(r+s),
        minimum_stability_ratio=float(d["ratios"].min()),stability_violating_nodes=int((d["ratios"]<1).sum()),
        schur_sigmas=d["sigma"].numpy().tolist(),ratios=d["ratios"].numpy().tolist())


def work(run,config):
    t0=time.perf_counter()
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    torch.manual_seed(config["seed"]);np.random.seed(config["seed"])
    with np.load(ROOT/bc.DATA_REL) as f:data=dict(f)
    with np.load(ROOT/bc.CACHE_REL) as f:old=dict(f)
    with np.load(ROOT/bc.COVERAGE_REL) as f:cache=dict(f)
    tc=bc.tensor_cache(data,old,cache);tensors=edge_tensors(data);full=bc.full_projection(tc)
    U=np.eye(288,dtype=complex) if config["arm"]=="full" else old["probes"].astype(complex)
    active=full if config["arm"]=="full" else bc.projected_cache(tc,U)
    model=SpatialBasis("quadratic",109)
    model.load_state_dict(torch.load(ROOT/config["warm_start"],weights_only=True)["model"])
    initial=diagnostics(model,tensors,tc,active);dump(run/"metrics/initial_objectives.json",initial)
    optimizer=torch.optim.AdamW(model.parameters(),lr=3e-4,weight_decay=1e-6)
    prep=time.perf_counter()-t0;best_loss=float("inf");best_step=-1;best_state=best_opt=best_U=None
    rank_rows=[];checks=[];updates=[];step=-1;start=time.perf_counter();score_seconds=0.;adaptive_seconds=0.
    try:
        with (run/"metrics/training_curve.csv").open("w",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=["step","objective","active_residual","stability","active_count",
                "learning_rate","gradient_norm","seconds"]);writer.writeheader()
            for step in range(config["steps"]+1):
                if config["arm"]=="adaptive" and step in range(50,401,50):
                    ta=time.perf_counter()
                    H=bc.full_residual_gram(edge_values(model,tensors),tc)
                    U,eigs,diag=bc.augment(U,H,8);diag["step"]=step;updates.append(diag)
                    if max(diag["orthogonality_defect"],diag["nesting_defect"])>=1e-10 or diag["gain_relative_defect"]>=1e-9:
                        raise AssertionError("Greedy direction diagnostics failed")
                    active=bc.projected_cache(tc,U)
                    np.savez_compressed(run/f"artifacts/directions_step_{step:03d}.npz",probes=U,eigenvalues=eigs,H=H)
                    dump(run/"metrics/direction_updates.json",updates);adaptive_seconds+=time.perf_counter()-ta
                optimizer.zero_grad(set_to_none=True)
                F=edge_values(model,tensors);res,stable,_=bc.losses(F,tc,active);loss=res+stable
                value=float(loss.detach())
                if not math.isfinite(value):raise FloatingPointError(f"Nonfinite loss at {step}")
                if step%50==0:
                    ts=time.perf_counter()
                    with torch.no_grad():
                        rf,sf,_=bc.losses(F,tc,full);common=float(rf+sf)
                        sv=torch.linalg.svdvals(tc["mapping"]@F);rank=int((sv>sv[0]*1e-10).sum())
                    rank_rows.append(dict(step=step,rank=rank,smallest_singular_value=float(sv[-1]),largest_singular_value=float(sv[0])))
                    checks.append(dict(step=step,common_objective=common,full_residual=float(rf),stability=float(sf),active_count=U.shape[1]))
                    dump(run/"metrics/common_checkpoints.json",checks);dump(run/"metrics/rank_checks.json",rank_rows)
                    if rank<128:raise RuntimeError(f"Rank deficiency {rank}/128")
                    if not math.isfinite(common):raise FloatingPointError("Nonfinite common objective")
                    if common<best_loss:
                        best_loss=common;best_step=step;best_state=copy.deepcopy(model.state_dict());best_opt=copy.deepcopy(optimizer.state_dict());best_U=U.copy()
                    score_seconds+=time.perf_counter()-ts
                lr=3e-5+.5*(3e-4-3e-5)*(1+math.cos(math.pi*min(step,499)/499))
                if step<config["steps"]:
                    for group in optimizer.param_groups:group["lr"]=lr
                    loss.backward();grad=float(torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True));optimizer.step()
                else:grad=None
                writer.writerow(dict(step=step,objective=value,active_residual=float(res.detach()),stability=float(stable.detach()),
                    active_count=U.shape[1],learning_rate=lr,gradient_norm=grad,seconds=time.perf_counter()-start))
                if step%50==0:
                    stream.flush();print(f"{config['arm']} seed={config['seed']} step={step} q={U.shape[1]} loss={value:.7g} common={common:.7g} best_step={best_step}",flush=True)
    finally:
        if best_state is not None:
            torch.save(dict(model=best_state,optimizer=best_opt,step=best_step,loss=best_loss),run/"artifacts/model.pt")
            np.savez_compressed(run/"artifacts/best_directions.npz",probes=best_U)
        torch.save(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),step=step),run/"artifacts/final_state.pt")
        np.savez_compressed(run/"artifacts/final_directions.npz",probes=U)
        dump(run/"metrics/direction_updates.json",updates)
    training=time.perf_counter()-start;final_count=U.shape[1]
    model.load_state_dict(best_state);active=full if config["arm"]=="full" else bc.projected_cache(tc,best_U)
    start=time.perf_counter();final=diagnostics(model,tensors,tc,active);dump(run/"metrics/final_objectives.json",final)
    with torch.no_grad():
        F4=edge_values(model,tensors).numpy();F8=edge_values(model,edge_tensors(data,order=8)).numpy()
    Y=data["QE"]@F4;P,internal,singular,rank=physical_basis(Y,data)
    diag=dict(internal_rank=rank,total_dimension=P.shape[1],smallest_internal_singular_value=float(singular[-1]),
        raw_internal_gram_condition=float((singular[0]/singular[-1])**2),orthogonal_basis_gram_condition=float(np.linalg.cond(P.T@data["G"]@P)),
        orthogonal_basis_gram_defect=float(la.norm(P.T@data["G"]@P-np.eye(P.shape[1]))),
        orthogonal_internal_trace_defect=float(la.norm(internal[data["boundary"]])),
        weighted_divergence_relative_defect=float(la.norm(data["D"].T@data["M"]@P)/la.norm(data["M"]@P)),
        edge_quadrature_4_8_relative_difference_X=float(la.norm(data["R"]@data["QE"]@(F4-F8))/la.norm(data["R"]@Y)),
        teacher_to_learned_subspace_gap=float(la.svdvals((np.eye(604)-(data["R"]@internal)@(data["R"]@internal).T)@data["R"]@data["teacher"])[0]))
    np.savez_compressed(run/"artifacts/learned_basis.npz",P=P,internal=internal,Y=Y,F4=F4,F8=F8,singular_values=singular)
    basis_seconds=time.perf_counter()-start;start=time.perf_counter();rows=evaluate_sources(P,data,bc.VALIDATION_ETAS)
    with (run/"metrics/validation.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summary=dict(arm=config["arm"],family="quadratic",seed=config["seed"],parameters=sum(p.numel() for p in model.parameters()),
        best_training_objective=best_loss,best_step=best_step,initial_objectives=initial,final_objectives=final,**diag,
        best_active_count=best_U.shape[1],final_active_count=final_count,direction_updates=updates,
        validation_max_relative_source_error_X=max(r["max_relative_source_error_X"] for r in rows),
        validation_max_rho_point=max(r["rho_point"] for r in rows),
        validation_max_reciprocity_defect=max(r["reciprocity_defect"] for r in rows),
        residual_bounds_cover=all(r["residual_bounds_cover"] for r in rows),
        timing_seconds=dict(preparation=prep,training=training,common_scoring=score_seconds,direction_selection=adaptive_seconds,
            optimization_and_loop=training-score_seconds-adaptive_seconds,basis_diagnostics=basis_seconds,validation=time.perf_counter()-start),
        outcome="trained_full_rank" if rank==128 else "trained_rank_deficient")
    print({k:v for k,v in summary.items() if k not in ("initial_objectives","final_objectives","direction_updates")},flush=True)
    narrative=f"""## 实际结果与适用性

{config['arm']}，种子 {config['seed']}：完成500更新，11个公共检查点中最低完整指标 J={best_loss:.9g}，最佳步 {best_step}，保存活动方向 {best_U.shape[1]}，最后方向 {final_count}。内部秩 {rank}，总维数 {P.shape[1]}。

保存模型的完整训练残差由 {initial['full_residual']:.9g} 降/变为 {final['full_residual']:.9g}；稳定性罚项 {final['stability']:.3e}，阈值未达节点 {final['stability_violating_nodes']}/6。原始值与全部公共评分、方向增益和曲线均随附。最优检查点不等同于最后步。

两个完整边界验证点最大源 X 相对误差 {summary['validation_max_relative_source_error_X']:.9g}，最大 ρ_point={summary['validation_max_rho_point']:.9g}。本次尚未评价新测试或持续谱，结果不外推至复区域/连续谱。源覆盖与最终谱精度须分别检验。

所有组公共评分、adaptive方向搜索访问完整训练边界信息；时间分项见 summary.json。共享POD教师与前三轮训练成本仍存在。完整模型、优化器、当前/最佳探测、理论与源码/输入/输出哈希均归档。
"""
    return summary,narrative


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--arm",choices=bc.ARMS,required=True);parser.add_argument("--seed",type=int,choices=range(101,106),required=True)
    args=parser.parse_args();warm=bc.initial_model_rel(args.seed)
    config=dict(arm=args.arm,seed=args.seed,family="quadratic",width=109,p=128,steps=500,optimizer="AdamW",
        lr_initial=3e-4,lr_final=3e-5,weight_decay=1e-6,gradient_clip=5,dtype="float64/complex128",torch_threads=2,
        stability_weight=1.,stability_pod_fraction=.8,training_etas=bc.TRAIN_ETAS,stability_etas=bc.STABILITY_ETAS,
        validation_etas=bc.VALIDATION_ETAS,adaptive_update_steps=list(range(50,401,50)),adaptive_add_count=8,
        checkpoint="minimum full residual plus stability among steps 0,50,...,500",warm_start=warm,
        input_artifacts=[bc.DATA_REL,bc.CACHE_REL,bc.COVERAGE_REL,warm])
    execute_run(ROOT,"E034_coverage_training",args.run_id,config,preregistration("E034 边界覆盖配对训练",config),work)
