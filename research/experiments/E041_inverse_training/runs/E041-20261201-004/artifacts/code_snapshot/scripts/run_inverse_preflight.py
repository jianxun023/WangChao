"""E041P: audit inverse-weighted loss values, gradients and field comparisons."""
import argparse,json,time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research import inverse_goal as opt
from maxwell_research.neural_basis import edge_values,physical_basis

ROOT=Path(__file__).resolve().parents[1]


def preregistration(title,config):
    names=['14_inverse_weighted_goal_experiment.md','13_optimizer_restart_experiment.md',
           '12_spectral_coverage_goal_experiment.md','11_boundary_coverage_experiment.md',
           '09_physics_training_experiment.md','08_neural_spectral_evaluation.md',
           '07_neural_basis_experiment.md','06_reciprocity_and_dual_error.md',
           '04_discrete_reference_theory.md','02_theory_ledger.md']
    links='\n'.join(f'- [{n}](theory_snapshot/{n})，SHA-256 `{sha256(ROOT/"research"/n)}`。' for n in names)
    return f'''# {title}

按实验报告模板记录。本报告的完整数学附件如下：包括Maxwell方程、材料/边界、空间与范数、网络公式、损失、算法、N14/N15及所用历史定理引理的完整假设和证明。附件在本次启动时冻结。

{links}

本轮要检查：固定低学习率以后，直接拟合边界响应和逆加权边界误差，哪一种更能改善特征值及两场子空间。Ω=(0,1)³，A=2I、N=16I，η=k²。两场满足2curl curl u−16ηu=0、curl curl v−ηv=0和传输边界；一般独立源只满足各自阻抗条件。全阶604边元、288完整边界、128内部神经方向，总空间416。实基、四点边积分、精确Galerkin/Schur层；三个上半平面训练点与六个稳定点固定。

五配对种子从第四轮相同起点开始，AdamW清零，学习率3×10⁻⁵到3×10⁻⁶，500更新；最后步为主模型。两个目标都使用同样的完整边界教师，不声称无教师。新验证冻结后才做新源测试与已知持续谱。新增两场比较按根簇子空间进行，不任意比较双重根的单个向量。有限点、浮点残差和无极点记录不是全轮廓或连续问题的证明。

本次完整配置：

```json
{json.dumps(config,ensure_ascii=False,indent=2)}
```
'''


def work(run,config):
    start=time.perf_counter();torch.set_default_dtype(torch.float64);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    data,cache,tensors=opt.load_problem(ROOT);rows=[];gradient_checks=[]
    dump(run/'metrics/teacher_inverse_checks.json',cache['teacher_inverse_checks'])
    assert all(r['inverse_relative_residual']<1e-10 for r in cache['teacher_inverse_checks'])
    Rbi=la.solve_triangular(data['Rb'],np.eye(288));Fload=data['load']@Rbi
    for seed in range(101,106):
        model,optimizer=opt.initialize(ROOT,seed,'boundary')
        F=edge_values(model,tensors)
        vals,d=opt.losses(F,cache)
        P,_,_,rank=physical_basis(data['QE']@F.detach().numpy(),data)
        assert rank==128
        for index,pair in enumerate(opt.sg.ETAS[:3]):
            eta=complex(*pair);full=[];reduced=[]
            for a,c in ((1.,1.),(2.,16.)):
                L=a*data['K']-c*eta*data['M']-1j*data['B']
                full.append(data['Rb']@la.solve(L,Fload)[data['boundary']])
                reduced.append(data['Rb']@(P@la.solve(P.T@L@P,P.T@Fload))[data['boundary']])
            delta=reduced[1]-reduced[0]-(full[1]-full[0])
            error=float(la.norm(delta-d['delta'][index].detach().numpy())/max(la.norm(delta),1e-14))
            rows.append(dict(seed=seed,eta_real=eta.real,eta_imag=eta.imag,relative_delta_difference=error))
            assert error<1e-9,error
        historical=ROOT/f'research/experiments/E038_restart_training/runs/E038-20261201-{seed-100:03d}'
        cfg=json.loads((historical/'config.json').read_text());initial=json.loads((historical/'metrics/initial_objectives.json').read_text())
        assert cfg['warm_start']==opt.warm_path(seed) and cfg['steps']==500
        assert np.isclose(cfg['lr_initial'],opt.learning_rate('boundary',0),rtol=1e-14,atol=0.)
        assert np.isclose(cfg['lr_final'],opt.learning_rate('boundary',499),rtol=1e-14,atol=0.)
        assert abs(float(vals['residual'].detach())-initial['residual'])<1e-10
        assert not optimizer.state
    # Directional derivatives use a fixed independent direction at seed 101.
    model,_=opt.initialize(ROOT,101,'boundary');torch.manual_seed(7041)
    directions=[torch.randn_like(p) for p in model.parameters()]
    norm=torch.sqrt(sum(x.square().sum() for x in directions));directions=[x/norm for x in directions]
    original=[p.detach().clone() for p in model.parameters()]
    for arm in opt.ARMS:
        model.goal_objective=arm;model.zero_grad(set_to_none=True)
        loss,_,_=opt.objective(model,tensors,cache);loss.backward()
        derivative=float(sum((p.grad*q).sum() for p,q in zip(model.parameters(),directions)))
        errors=[]
        for eps in (1e-5,3e-6,1e-6):
            values=[]
            for sign in (1,-1):
                with torch.no_grad():
                    for p,base,q in zip(model.parameters(),original,directions):p.copy_(base+sign*eps*q)
                    values.append(float(opt.objective(model,tensors,cache)[0]))
            fd=(values[0]-values[1])/(2*eps);err=abs(fd-derivative)/max(abs(fd),abs(derivative),1e-10)
            errors.append(err);gradient_checks.append(dict(arm=arm,epsilon=eps,autograd=derivative,finite_difference=fd,relative_error=err))
        with torch.no_grad():
            for p,base in zip(model.parameters(),original):p.copy_(base)
        assert min(errors)<2e-4,(arm,errors)
    rng=np.random.default_rng(7042);A=rng.standard_normal((12,2))+1j*rng.standard_normal((12,2))
    metric=np.diag(np.arange(1.,7.));change=np.array([[1+1j,.3],[-.2j,2.]])
    invariant=opt.subspace_gap(A,A@change,metric)
    e=np.eye(12);orthogonal=opt.subspace_gap(e[:,:2],e[:,2:4],np.eye(6))
    phase=opt.subspace_gap(A[:,:1],A[:,:1]*np.exp(.7j),metric)
    assert invariant['gap']<1e-7 and phase['gap']<1e-7 and abs(orthogonal['gap']-1)<1e-12
    # N14's finite-node scalar counterexample.
    nodes=np.array([complex(*e) for e in opt.sg.ETAS[:3]]);a=1.7-.3j
    scalar=lambda z:1-np.prod(z-nodes)/np.prod(a-nodes)
    assert max(abs(scalar(z)-1) for z in nodes)==0 and abs(scalar(a))<1e-14
    summary=dict(passed=True,cache_checks=rows,gradient_checks=gradient_checks,
        teacher_inverse_checks=cache['teacher_inverse_checks'],field_checks=dict(invariant=invariant,phase=phase,orthogonal=orthogonal),
        finite_node_counterexample=dict(training_loss=0.,extra_root_real=a.real,extra_root_imag=a.imag),total_seconds=time.perf_counter()-start)
    dump(run/'metrics/cache_checks.json',rows);dump(run/'metrics/gradient_checks.json',gradient_checks)
    print(dict(passed=True,cache_checks=len(rows),max_cache_difference=max(r['relative_delta_difference'] for r in rows),seconds=summary['total_seconds']),flush=True)
    return summary,'## 实际结果\n\n三个训练教师的逆作用、五个起点的完整Galerkin对照、两种损失的方向导数、场子空间比较均通过预定检查。全部原始误差见metrics。本次没有训练候选、没有读取新验证或测试；检查通过只说明实现与所写公式一致，不代表新目标一定改善谱。\n'


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);a=p.parse_args()
    inputs=opt.inputs()+[opt.warm_path(s) for s in range(101,106)]
    for seed in range(101,106):
        prefix=f'research/experiments/E038_restart_training/runs/E038-20261201-{seed-100:03d}'
        inputs.extend(prefix+'/'+n for n in ('config.json','metrics/initial_objectives.json'))
    cfg=dict(seeds=list(range(101,106)),arms=opt.ARMS,gradient_steps=[1e-5,3e-6,1e-6],input_artifacts=inputs)
    execute_run(ROOT,'E041P_inverse_preflight',a.run_id,cfg,preregistration('E041P：先核对公式和程序是否一致',cfg),work)
