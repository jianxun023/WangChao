"""E038P: exact AdamW-step checks for frozen restart protocols."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
import torch
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research import optimizer_restart as opt

ROOT=Path(__file__).resolve().parents[1]


def preregistration(title,config):
    names=('13_optimizer_restart_experiment.md','12_spectral_coverage_goal_experiment.md','11_boundary_coverage_experiment.md',
        '09_physics_training_experiment.md','08_neural_spectral_evaluation.md','07_neural_basis_experiment.md',
        '06_reciprocity_and_dual_error.md','04_discrete_reference_theory.md','02_theory_ledger.md')
    links='\n'.join(f'- [{n}](theory_snapshot/{n})，SHA-256 `{sha256(ROOT/"research"/n)}`。' for n in names)
    return f'''# {title}

按实验报告模板记录。以下不可变全文附件是本报告组成部分，包含全部方程、空间、材料、边界、损失、算法、假设、定理/引理陈述与完整证明：

{links}

Ω=(0,1)³，A=2I、N=16I、η=k²取主值平方根。2curl curl u−16ηu=0、curl curl v−ηv=0，两场切向迹和2curl u/curl v切向迹匹配。独立阻抗源L₀=K−ηM−iB、L₁=2K−16ηM−iB，一般源不强加传输条件。固定604边元、G=K+M+B、H=JᵀBJ；保留288边界提升与128内部实基，总维数416。二次网络两个109宽隐藏层，66874参数，四点有向边积分及内部梯度投影，八点仅诊断；不使用FiLM或VSR。

源为P(PᵀLP)⁻¹PᵀJH。目标固定为三个上半平面训练谱点、两源、完整288维输入的白化物理残差，另加原六点Schur稳定罚项，见OR1–OR7；使用N4/N8精确Schur消元与保留余项的残差QR压缩。dtype为float64/complex128。N12给出AdamW完整状态与首步代数/裁剪反例，N13给出带明确Lipschitz假设的局部下降充分条件，完整证明见附件13；本轮不核验实际L，不宣称全局训练或连续谱定理。

本轮固定目标、谱点、架构、初始权重、步数、裁剪和衰减，仅比较reset/carry完整优化器状态及high/low学习率幅度。五个RH模型逐字节复用第五轮第500步，其历史训练成本保留；新增RL/CH/CL各五种子，全部500更新，仅最后步进入主评价，最优自身目标仅诊断。E038P的单步是实现诊断，不作为候选；E038V在训练完成后统一新验证并冻结，E039才评价新测试与已知五根持续基准。先取每模型最大误差再五种子统计，全部漏根、额外根、极点、残差和失败保留。

本次配置：

```json
{json.dumps(config,ensure_ascii=False,indent=2)}
```
'''


def work(run,config):
    start=time.perf_counter();torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    data,cache,tensors=opt.load_problem(ROOT);rows=[]
    for seed in range(101,106):
        arrays={}
        oldrun=ROOT/opt.historical_path(seed)
        oldcfg=json.loads((oldrun/'config.json').read_text())
        assert oldcfg['arm']=='residual_upper' and oldcfg['steps']==500 and oldcfg['seed']==seed
        assert oldcfg['warm_start']==opt.warm_path(seed)
        assert oldcfg['lr_initial']==3e-4 and oldcfg['lr_final']==3e-5
        with (oldrun/'metrics/training_curve.csv').open() as f:oldcurve=list(csv.DictReader(f))
        for arm in opt.ARMS:
            model,optimizer=opt.initialize(ROOT,seed,arm);initial=opt.flatten(model.parameters())
            loss,_,_=opt.objective(model,tensors,cache);loss.backward();grads=[p.grad.detach().clone() for p in model.parameters()]
            alpha=opt.learning_rate(arm,0);expected,directions,norm,scale=opt.manual_step(model,optimizer,grads,alpha)
            ages=sorted({int(s['step']) for s in optimizer.state.values()}) or [0]
            torch.nn.utils.clip_grad_norm_(model.parameters(),5.,error_if_nonfinite=True);optimizer.step()
            actual=opt.flatten(model.parameters());manual=opt.flatten(expected)
            error=float((actual-manual).abs().max())
            with torch.no_grad():after=float(opt.objective(model,tensors,cache)[0])
            delta=actual-initial;direction=opt.flatten(directions);g=opt.flatten(grads)
            row=dict(arm=arm,seed=seed,initial_loss=float(loss.detach()),after_one_step_loss=after,
                initial_state_steps=ages,after_state_steps=sorted({int(s['step']) for s in optimizer.state.values()}),
                manual_parameter_max_absolute_error=error,learning_rate=alpha,raw_gradient_norm=norm,clip_scale=scale,
                parameter_update_norm=float(torch.linalg.vector_norm(delta)),gradient_dot_direction=float(g@direction),
                first_step_loss_ratio=after/float(loss.detach()))
            row['historical_initial_loss_error']=abs(row['initial_loss']-float(oldcurve[0]['objective']))
            row['historical_first_step_loss_error']=abs(after-float(oldcurve[1]['objective'])) if arm=='reset_high' else None
            assert error<1e-12 and row['historical_initial_loss_error']<1e-11
            if arm=='reset_high':assert row['historical_first_step_loss_error']<1e-9
            assert ages==([500] if arm.startswith('carry') else [0])
            arrays[arm+'_actual_delta']=delta.numpy();arrays[arm+'_manual_delta']=(manual-initial).numpy()
            arrays['initial_parameters']=initial.numpy();arrays['raw_gradient']=g.numpy();rows.append(row)
        np.savez_compressed(run/f'artifacts/first_step_seed_{seed}.npz',**arrays)
    theta=torch.nn.Parameter(torch.tensor(1e-4));toy=torch.optim.AdamW([theta],lr=3e-4,weight_decay=0.)
    toy0=float(theta.detach());(.5*theta.square()).backward();torch.nn.utils.clip_grad_norm_([theta],5.);toy.step()
    expected=toy0*(1-3e-4/(toy0+1e-8));toycheck=dict(initial_theta=toy0,alpha=3e-4,epsilon=1e-8,lambda_decay=0.,
        expected_theta=expected,actual_theta=float(theta.detach()),loss_ratio=float(theta.detach()**2/toy0**2))
    assert abs(toycheck['actual_theta']-expected)<1e-15 and toycheck['loss_ratio']>1.
    summary=dict(passed=True,one_step_checks=rows,quadratic_counterexample=toycheck,total_seconds=time.perf_counter()-start)
    dump(run/'metrics/one_step_checks.json',rows);dump(run/'metrics/quadratic_counterexample.json',toycheck)
    print({'passed':True,'checks':len(rows),'max_parameter_difference':max(r['manual_parameter_max_absolute_error'] for r in rows),'total_seconds':summary['total_seconds']},flush=True)
    return summary,f"## 实际结果\n\n20个单步核验通过，最大参数差{max(r['manual_parameter_max_absolute_error'] for r in rows):.3e}。五个RH首步复现第五轮，所有组初始目标一致。N12一维反例损失比{toycheck['loss_ratio']:.6f}>1，完整梯度/增量、配置、理论证明与哈希归档。单步仅诊断，没有生成选择候选或读取新验证/测试。N13的L未认证，不把方向内积当作实际下降证书。总耗时{summary['total_seconds']:.2f}秒。\n"


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);a=p.parse_args()
    inputs=opt.inputs()+[opt.warm_path(s) for s in range(101,106)]
    for s in range(101,106):inputs.extend(opt.historical_path(s)+'/'+n for n in ('config.json','metrics/training_curve.csv'))
    cfg=dict(seeds=list(range(101,106)),arms=opt.ARMS,dtype='float64/complex128',torch_threads=2,input_artifacts=inputs)
    execute_run(ROOT,'E038P_restart_preflight',a.run_id,cfg,preregistration('E038P AdamW状态/步长单步预检',cfg),work)
