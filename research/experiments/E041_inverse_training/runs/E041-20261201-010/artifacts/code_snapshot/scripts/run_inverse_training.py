"""E041: paired boundary objectives under the same low-learning-rate protocol."""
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
from maxwell_research import inverse_goal as opt
from maxwell_research.neural_basis import edge_tensors,edge_values,physical_basis
from run_inverse_preflight import preregistration

ROOT=Path(__file__).resolve().parents[1]


def work(run,config):
    start=time.perf_counter();torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    torch.manual_seed(config['seed']);np.random.seed(config['seed'])
    data,cache,tensors=opt.load_problem(ROOT);model,optimizer=opt.initialize(ROOT,config['seed'],config['arm'])
    torch.save(optimizer.state_dict(),run/'artifacts/initial_optimizer.pt')
    initial=opt.diagnostics(model,tensors,cache);dump(run/'metrics/initial_objectives.json',initial)
    prep=time.perf_counter()-start;start=time.perf_counter();checks=[];best_loss=float('inf');best_step=-1;best_state=best_opt=None;step=-1
    try:
        with (run/'metrics/training_curve.csv').open('w',newline='') as stream:
            fields=['step','objective','boundary','inverse','residual','stability','learning_rate','gradient_norm','clip_scale','parameter_update_norm','relative_parameter_update','gradient_dot_direction','seconds']
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
            for step in range(501):
                optimizer.zero_grad(set_to_none=True);loss,vals,d=opt.objective(model,tensors,cache);value=float(loss.detach())
                if not math.isfinite(value):raise FloatingPointError(f'Nonfinite loss at {step}')
                if value<best_loss:best_loss=value;best_step=step;best_state=copy.deepcopy(model.state_dict());best_opt=copy.deepcopy(optimizer.state_dict())
                if step%50==0:
                    diag=opt.diagnostics(model,tensors,cache);checks.append(dict(step=step,**diag));dump(run/'metrics/checkpoints.json',checks)
                    if diag['rank']<128:raise RuntimeError(f"Rank {diag['rank']}/128")
                lr=opt.learning_rate(config['arm'],step);grad=scale=update_norm=relative_update=gdot=None
                if step<500:
                    for group in optimizer.param_groups:group['lr']=lr
                    loss.backward();raw=opt.flatten([p.grad for p in model.parameters()]);before=opt.flatten(model.parameters())
                    grad=float(torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True));scale=min(1.,5./(grad+1e-6))
                    optimizer.step();delta=opt.flatten(model.parameters())-before
                    update_norm=float(torch.linalg.vector_norm(delta));relative_update=update_norm/float(torch.linalg.vector_norm(before));gdot=float(raw@(-delta/lr))
                writer.writerow(dict(step=step,objective=value,boundary=float(vals['boundary'].detach()),inverse=float(vals['inverse'].detach()),residual=float(vals['residual'].detach()),stability=float(vals['stability'].detach()),learning_rate=lr,
                    gradient_norm=grad,clip_scale=scale,parameter_update_norm=update_norm,relative_parameter_update=relative_update,gradient_dot_direction=gdot,seconds=time.perf_counter()-start))
                if step%50==0:stream.flush();print(f"{config['arm']} seed={config['seed']} step={step} J={value:.9g} stability={float(vals['stability'].detach()):.3g}",flush=True)
    finally:
        if best_state is not None:torch.save(dict(model=best_state,optimizer=best_opt,step=best_step,loss=best_loss),run/'artifacts/best_own_objective.pt')
        torch.save(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),step=step),run/'artifacts/final_state.pt')
    training=time.perf_counter()-start;torch.save(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),step=step,loss=value),run/'artifacts/model.pt')
    start=time.perf_counter();final=opt.diagnostics(model,tensors,cache);dump(run/'metrics/final_objectives.json',final)
    with torch.no_grad():F4=edge_values(model,tensors).numpy();F8=edge_values(model,edge_tensors(data,order=8)).numpy()
    Y=data['QE']@F4;P,internal,singular,rank=physical_basis(Y,data)
    diag=dict(internal_rank=rank,total_dimension=P.shape[1],smallest_internal_singular_value=float(singular[-1]),
        raw_internal_gram_condition=float((singular[0]/singular[-1])**2),orthogonal_basis_gram_condition=float(np.linalg.cond(P.T@data['G']@P)),
        orthogonal_basis_gram_defect=float(la.norm(P.T@data['G']@P-np.eye(P.shape[1]))),orthogonal_internal_trace_defect=float(la.norm(internal[data['boundary']])),
        weighted_divergence_relative_defect=float(la.norm(data['D'].T@data['M']@P)/la.norm(data['M']@P)),
        edge_quadrature_4_8_relative_difference_X=float(la.norm(data['R']@data['QE']@(F4-F8))/la.norm(data['R']@Y)))
    np.savez_compressed(run/'artifacts/learned_basis.npz',P=P,internal=internal,Y=Y,F4=F4,F8=F8,singular_values=singular)
    summary=dict(arm=config['arm'],seed=config['seed'],primary_step=500,parameters=sum(p.numel() for p in model.parameters()),
        initial_objectives=initial,final_objectives=final,primary_training_objective=value,best_diagnostic_step=best_step,best_diagnostic_objective=best_loss,
        final_optimizer_steps=sorted({int(s['step']) for s in optimizer.state.values()}),**diag,
        timing_seconds=dict(preparation=prep,training=training,basis_diagnostics=time.perf_counter()-start),outcome='trained_full_rank' if rank==128 else 'trained_rank_deficient')
    print({k:v for k,v in summary.items() if k not in ('initial_objectives','final_objectives')},flush=True)
    return summary,f"## 实际结果\n\n{config['arm']}种子{config['seed']}完成500更新，主模型固定最后步。J从{initial['objective']:.9g}到{value:.9g}，诊断最优{best_loss:.9g}在第{best_step}步。内部秩{rank}、最终优化器计数{summary['final_optimizer_steps']}；稳定罚项{final['stability']:.3e}，{final['stability_violating_nodes']}/6节点未达阈值。\n\n保存501点曲线、11次秩/稳定性检查、每步梯度/参数更新/方向内积、初始优化器、主/最后/诊断最优状态、空间基与4/8点积分诊断、完整理论证明及输入输出/代码哈希。没有读取新验证、测试或特征值标签。时间分项见metrics/summary.json。是否改善源/谱须等待统一冻结评价；N13条件未认证。\n"


if __name__=='__main__':
    import json
    preflight=ROOT/'research/experiments/E041P_inverse_preflight/runs/E041P-20261201-001'
    assert json.loads((preflight/'metrics/summary.json').read_text())['passed']
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);p.add_argument('--arm',choices=opt.NEW_ARMS,required=True);p.add_argument('--seed',type=int,choices=range(101,106),required=True);a=p.parse_args()
    cfg=dict(arm=a.arm,seed=a.seed,family='quadratic',width=109,p=128,steps=500,objective=a.arm+'+stability',optimizer='AdamW',
        optimizer_state='reset m/v/step0',
        lr_initial=opt.learning_rate(a.arm,0),lr_final=opt.learning_rate(a.arm,499),betas=[.9,.999],eps=1e-8,weight_decay=1e-6,gradient_clip=5.,
        training_etas=[list(opt.sg.ETAS[i]) for i in range(3)],stability_etas=opt.sg.STABILITY_ETAS,dtype='float64/complex128',torch_threads=2,
        warm_start=opt.warm_path(a.seed),checkpoint='fixed final step 500; own-best diagnostic only; no validation read',stability_weight=1.,teacher_information='same complete 3-point T_w; inverse from same matrices; no regularization',input_artifacts=opt.inputs()+[opt.warm_path(a.seed),str((preflight/'output_manifest.json').relative_to(ROOT))])
    execute_run(ROOT,'E041_inverse_training',a.run_id,cfg,preregistration('E041：比较两种边界误差目标',cfg),work)
