"""E036: two-factor spectrum coverage / boundary objective experiment."""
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
from maxwell_research import spectral_goal as sg
from run_goal_preflight import preregistration

ROOT=Path(__file__).resolve().parents[1]


def diagnostics(F,tcs):
    result={}
    with torch.no_grad():
        for domain,tc in tcs.items():
            values,d=sg.losses(F,tc)
            for name in ("residual","boundary"):result[name+"_"+domain]=float(values[name])
        result.update(stability=float(values["stability"]),minimum_stability_ratio=float(d["ratios"].min()),
            stability_violating_nodes=int((d["ratios"]<1).sum()),schur_sigmas=d["sigma"].numpy().tolist(),ratios=d["ratios"].numpy().tolist())
    return result


def work(run,config):
    start=time.perf_counter()
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    torch.manual_seed(config["seed"]);np.random.seed(config["seed"])
    with np.load(ROOT/sg.DATA_REL) as f:data=dict(f)
    with np.load(ROOT/sg.CACHE_REL) as f:old=dict(f)
    cases=sg.load_cases(ROOT);tcs={d:sg.tensor_cache(data,old,cases,d) for d in sg.DOMAINS}
    objective,domain=config["arm"].split('_');tc=tcs[domain];tensors=edge_tensors(data)
    model=SpatialBasis("quadratic",109);model.load_state_dict(torch.load(ROOT/config["warm_start"],weights_only=True)["model"])
    initial=diagnostics(edge_values(model,tensors),tcs);dump(run/"metrics/initial_objectives.json",initial)
    optimizer=torch.optim.AdamW(model.parameters(),lr=3e-4,weight_decay=1e-6)
    prep=time.perf_counter()-start;best_loss=float('inf');best_step=-1;best_state=best_opt=None
    rank_rows=[];cross=[];step=-1;cross_seconds=0.;start=time.perf_counter()
    try:
        with (run/"metrics/training_curve.csv").open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=['step','objective','primary_loss','stability','learning_rate','gradient_norm','seconds']);writer.writeheader()
            for step in range(config["steps"]+1):
                optimizer.zero_grad(set_to_none=True);F=edge_values(model,tensors)
                vals,d=sg.losses(F,tc,objective);loss=vals[objective]+vals["stability"];value=float(loss.detach())
                if not math.isfinite(value):raise FloatingPointError(f'Nonfinite objective at {step}')
                if value<best_loss:
                    best_loss=value;best_step=step;best_state=copy.deepcopy(model.state_dict());best_opt=copy.deepcopy(optimizer.state_dict())
                if step%50==0:
                    ts=time.perf_counter();cross.append(dict(step=step,**diagnostics(F,tcs)))
                    with torch.no_grad():sv=torch.linalg.svdvals(tc['mapping']@F)
                    rank=int((sv>sv[0]*1e-10).sum());rank_rows.append(dict(step=step,rank=rank,smallest_singular_value=float(sv[-1]),largest_singular_value=float(sv[0])))
                    dump(run/'metrics/cross_objectives.json',cross);dump(run/'metrics/rank_checks.json',rank_rows)
                    if rank<128:raise RuntimeError(f'Rank deficiency {rank}/128')
                    cross_seconds+=time.perf_counter()-ts
                lr=3e-5+.5*(3e-4-3e-5)*(1+math.cos(math.pi*min(step,499)/499))
                if step<config['steps']:
                    for group in optimizer.param_groups:group['lr']=lr
                    loss.backward();grad=float(torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True));optimizer.step()
                else:grad=None
                writer.writerow(dict(step=step,objective=value,primary_loss=float(vals[objective].detach()),stability=float(vals['stability'].detach()),
                    learning_rate=lr,gradient_norm=grad,seconds=time.perf_counter()-start))
                if step%50==0:
                    stream.flush();print(f"{config['arm']} seed={config['seed']} step={step} own={value:.8g} R_U={cross[-1]['residual_upper']:.6g} T_U={cross[-1]['boundary_upper']:.6g} T_V={cross[-1]['boundary_spread']:.6g}",flush=True)
    finally:
        if best_state is not None:torch.save(dict(model=best_state,optimizer=best_opt,step=best_step,loss=best_loss),run/'artifacts/best_own_objective.pt')
        torch.save(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),step=step),run/'artifacts/final_state.pt')
    training=time.perf_counter()-start
    torch.save(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),step=step,loss=value),run/'artifacts/model.pt')
    start=time.perf_counter();final=diagnostics(edge_values(model,tensors),tcs);dump(run/'metrics/final_objectives.json',final)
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
    basis_seconds=time.perf_counter()-start;start=time.perf_counter();rows=evaluate_sources(P,data,sg.VALIDATION_ETAS)
    with (run/"metrics/validation.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summary=dict(arm=config['arm'],objective=objective,domain=domain,family='quadratic',seed=config['seed'],parameters=sum(p.numel() for p in model.parameters()),
        primary_step=step,primary_training_objective=value,best_diagnostic_step=best_step,best_diagnostic_objective=best_loss,
        initial_objectives=initial,final_objectives=final,**diag,
        validation_max_relative_source_error_X=max(r['max_relative_source_error_X'] for r in rows),
        validation_max_rho_point=max(r['rho_point'] for r in rows),validation_max_boundary_operator_error=max(r['boundary_operator_error'] for r in rows),
        validation_max_reciprocity_defect=max(r['reciprocity_defect'] for r in rows),residual_bounds_cover=all(r['residual_bounds_cover'] for r in rows),
        timing_seconds=dict(preparation=prep,training=training,cross_diagnostics=cross_seconds,optimization_and_loop=training-cross_seconds,
            basis_diagnostics=basis_seconds,validation=time.perf_counter()-start),outcome='trained_full_rank' if rank==128 else 'trained_rank_deficient')
    print({k:v for k,v in summary.items() if k not in ('initial_objectives','final_objectives')},flush=True)
    narrative=f"""## 实际结果与范围

{config['arm']}、种子{config['seed']}完成500更新，主模型固定第{step}步，实际自身目标{value:.9g}。最低自身目标{best_loss:.9g}在第{best_step}步，仅作诊断，不替换主模型。内部秩{rank}、总维数{P.shape[1]}。

两个谱点集合的完整残差与边界目标的初始/最后值及11次交叉诊断保存在metrics/，稳定性罚项为{final['stability']:.3e}、未达阈值节点{final['stability_violating_nodes']}/6。交叉损失不用于梯度、早停或主检查点选择。

新验证最大源X相对误差{summary['validation_max_relative_source_error_X']:.9g}、最大ρ_point={summary['validation_max_rho_point']:.9g}。尚未评价新测试或持续特征根。不能用该单次结果决定全区域或连续谱结论。

保存主/最后/自身最优权重与优化器、全部曲线、空间基、积分/秩/结构诊断、理论证明全文快照、代码及输入输出哈希。全部组访问全阶训练目标作交叉诊断，boundary组用其优化，residual组不以教师误差求梯度。缓存教师、POD和前四轮训练成本均不抹去。
"""
    return summary,narrative


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--run-id',required=True)
    parser.add_argument('--arm',choices=sg.ARMS,required=True);parser.add_argument('--seed',type=int,choices=range(101,106),required=True)
    args=parser.parse_args();warm=sg.initial_model_rel(args.seed);objective,domain=args.arm.split('_')
    cfg=dict(arm=args.arm,objective=objective,domain=domain,seed=args.seed,family='quadratic',width=109,p=128,steps=500,
        optimizer='AdamW',lr_initial=3e-4,lr_final=3e-5,weight_decay=1e-6,gradient_clip=5,dtype='float64/complex128',torch_threads=2,
        stability_weight=1.,stability_pod_fraction=.8,training_etas=[sg.ETAS[i] for i in sg.DOMAINS[domain]],stability_etas=sg.STABILITY_ETAS,
        validation_etas=sg.VALIDATION_ETAS,checkpoint='fixed final step 500; best own objective diagnostic only',warm_start=warm,
        input_artifacts=[sg.DATA_REL,sg.CACHE_REL,*sg.cache_paths(),warm])
    execute_run(ROOT,'E036_goal_training',args.run_id,cfg,preregistration('E036 谱覆盖与边界目标二因素训练',cfg),work)
