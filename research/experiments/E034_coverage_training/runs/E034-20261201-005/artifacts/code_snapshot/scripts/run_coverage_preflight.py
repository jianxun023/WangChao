"""E034P: verify exact residual compression, derivatives and greedy directions."""
import argparse
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.neural_basis import SpatialBasis,edge_tensors,edge_values
from maxwell_research import boundary_coverage as bc
from maxwell_research import physics_training as old_impl

ROOT=Path(__file__).resolve().parents[1]


def preregistration(title,config):
    names=("11_boundary_coverage_experiment.md","10_probe_coverage_theory.md","09_physics_training_experiment.md",
           "08_neural_spectral_evaluation.md","07_neural_basis_experiment.md","04_discrete_reference_theory.md")
    links="\n".join(f"- [{n}](theory_snapshot/{n})，SHA-256 `{sha256(ROOT/'research'/n)}`。" for n in names)
    import json
    return f"""# {title}

按实验报告模板归档。下面是本次不可变的完整理论附件，包含区域 Ω=(0,1)³、A=2I、N=16I、η=k² 的 Maxwell 传输方程、阻抗弱式、边界条件、空间/范数、全部算法和指标定义，以及 N1–N9 的完整假设、结论与证明：

{links}

本次 604 维边元参考空间、288 个边界提升、128 个二次网络内部基（66874 实参数），保持实值、散度兼容与互易结构。L₀=K−ηM−iB，L₁=2K−16ηM−iB，S̃=P(PᵀLP)⁻¹PᵀJH；G=K+M+B、H=JᵀBJ，G/H 白化确定所有误差范数。最终传输条件为 (u−v)×n=0、(2curl u−curl v)×n=0。

11 的 BC1–BC11、N8/N9 和三组公共检查点规则是本轮的预注册设计；09 的 N4–N6 定义 Schur 消元、求解微分与逐点稳定性。N8 精确保留正交剩余 Gram 项；N9 只保证固定权重下新增子空间捕获能量最优，不保证训练收敛。全边界信息用于所有组的公共检查点及 adaptive 方向选择，不能宣称仅使用 32/96 方向数据。点态罚项不是全域证书，持续参考谱不是未知测试；全部结论限于当前有限矩阵。

E034P 不更新模型、不计算新验证/测试或特征根。按预注册阈值检查未压缩与压缩全残差、原32方向等价、全边界/冻结复方向中心差分，以及新增方向的正交/嵌套/能量增益。E034 执行固定500更新并保存所有11次公共评分，E035 在冻结后统一评价。

配置、模型/数据哈希、源码/理论快照、日志、原始结果和失败记录均保留。本次配置：

```json
{json.dumps(config,ensure_ascii=False,indent=2)}
```
"""


def work(run,config):
    start=time.perf_counter()
    torch.set_default_dtype(torch.float64);torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True);torch.manual_seed(20261204)
    with np.load(ROOT/bc.DATA_REL) as f:data=dict(f)
    with np.load(ROOT/bc.CACHE_REL) as f:old=dict(f)
    cache=bc.prepare_coverage_cache(data,old);tc=bc.tensor_cache(data,old,cache)
    model=SpatialBasis("quadratic",109)
    model.load_state_dict(torch.load(ROOT/bc.initial_model_rel(101),weights_only=True)["model"])
    tensors=edge_tensors(data);F=edge_values(model,tensors)
    full=bc.full_projection(tc);small=bc.projected_cache(tc,old["probes"])
    lr,ls,details=bc.losses(F,tc,full)
    rsmall,ssmall,_=bc.losses(F,tc,small)
    rold,sold,_=old_impl.physical_losses(F,old_impl.tensor_cache(data,old))
    old_error=abs(float(rsmall.detach()-rold.detach()))/abs(float(rold.detach()))
    white_load=data["load"]@la.solve_triangular(data["Rb"],np.eye(288))
    direct=[]
    coords=details["coordinates"].detach().numpy()
    for i,(er,ei,a,c) in enumerate((er,ei,a,c) for er,ei in bc.TRAIN_ETAS for a,c in ((1.,1.),(2.,16.))):
        L=a*data["K"]-c*complex(er,ei)*data["M"]-1j*data["B"]
        b0=la.solve(old["train_Cb"][i],data["Pb"].T@white_load)
        R0=la.solve_triangular(data["R"].T,white_load-L@data["Pb"]@b0,lower=True)
        residual=R0-old["train_residual_map"][i]@coords[i]
        gram=residual.conj().T@residual
        compressed=details["residual"][i].detach().numpy()
        compact_gram=compressed.conj().T@compressed+cache["perp_gram"][i]
        direct.append(dict(case=i,gram_relative_defect=float(la.norm(gram-compact_gram)/la.norm(gram)),
            loss_relative_defect=float(abs(la.norm(residual)**2/cache["denominator"]-float(details["per_case"][i].detach()))/(la.norm(residual)**2/cache["denominator"]))))
    H=bc.full_residual_gram(F,tc)
    U,eigs,greedy=bc.augment(old["probes"],H)
    projected=bc.projected_cache(tc,U)
    parameters=tuple(model.parameters());base=[p.detach().clone() for p in parameters]
    direction=[torch.randn_like(p) for p in parameters]
    scale=torch.sqrt(sum(d.square().sum() for d in direction));direction=[d/scale for d in direction]
    derivatives=[]
    for name,active in (("full",full),("frozen_complex_augmented",projected)):
        def value():
            r,s,_=bc.losses(edge_values(model,tensors),tc,active)
            return r+s
        v=value();grad=torch.autograd.grad(v,parameters)
        analytic=float(sum((g*d).sum() for g,d in zip(grad,direction)))
        errors=[];absolute=[]
        for h in (1e-4,1e-5,1e-6):
            vals=[]
            for sign in (1,-1):
                with torch.no_grad():
                    for p,b,d in zip(parameters,base,direction):p.copy_(b+sign*h*d)
                    vals.append(float(value()))
            numeric=(vals[0]-vals[1])/(2*h)
            errors.append(abs(numeric-analytic)/max(abs(numeric),abs(analytic),1e-10));absolute.append(abs(numeric-analytic))
        with torch.no_grad():
            for p,b in zip(parameters,base):p.copy_(b)
        derivatives.append(dict(objective=name,analytic=analytic,relative_errors=errors,absolute_errors=absolute,
            passed=bool(min(errors)<1e-4 or (abs(analytic)<1e-10 and min(absolute)<1e-10))))
    passed=bool(old_error<1e-9 and all(max(r["gram_relative_defect"],r["loss_relative_defect"])<1e-9 for r in direct)
        and all(r["passed"] for r in derivatives) and greedy["orthogonality_defect"]<1e-10
        and greedy["nesting_defect"]<1e-10 and greedy["gain_relative_defect"]<1e-9
        and np.all(cache["compression_checks"][:,:2]<1e-9) and np.all(cache["compression_checks"][:,2]>0))
    summary=dict(passed=passed,old32_loss_relative_defect=old_error,full_equivalence=direct,derivatives=derivatives,
        greedy=greedy,compression_checks=cache["compression_checks"].tolist(),initial_full_loss=float(lr.detach()),
        initial_stability_loss=float(ls.detach()),seconds=time.perf_counter()-start)
    dump(run/"metrics/preflight_checks.json",summary)
    np.savez_compressed(run/"artifacts/preflight_directions.npz",probes=U,eigenvalues=eigs,H=H)
    if not passed:raise AssertionError("Coverage preflight failed; retain this run")
    np.savez_compressed(run/"artifacts/coverage_cache.npz",**cache)
    print(summary,flush=True)
    return summary,f"## 结果\n\n全部预检通过：{passed}。原32方向损失相对差 {old_error:.3e}；完整残差 Gram 的六例相对差与两个梯度检查见 metrics/preflight_checks.json。方向增益、正交及嵌套性均通过。保存完整缓存与复探测向量；没有更新权重或评价新测试。耗时 {summary['seconds']:.3f} 秒。证明适用范围为上述固定有限矩阵。\n"


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True);args=parser.parse_args()
    config=dict(seed=20261204,warm_start_seed=101,dtype="float64/complex128",torch_threads=2,
        input_artifacts=[bc.DATA_REL,bc.CACHE_REL,bc.initial_model_rel(101)])
    execute_run(ROOT,"E034P_coverage_preflight",args.run_id,config,preregistration("E034P 完整边界预检",config),work)
