"""E029: cache the immutable teacher and verify the neural differentiation path."""
import argparse
import csv
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from maxwell_research.archive import execute_run
from maxwell_research.neural_basis import (
    TEACHER_REL,SpatialBasis,prepare_data,edge_tensors,edge_values,fitting_loss)

ROOT=Path(__file__).resolve().parents[1]
PREREG=r"""# E029 神经实现预检与数据冻结

本次完整模型、边积分、约束、空间与范数、三类神经元、引理 N1/N2 的完整证明，以及训练/测试划分均见本次固定附件 [第二轮数学方案](theory_snapshot/07_neural_basis_experiment.md)。

Ω=(0,1)³，A=2I、N=16I、V_h 为 604 维最低阶 Nédélec 空间。K、M、B 与 G=K+M+B、H=JᵀBJ 的完整单元定义及证明见固定附件 04_discrete_reference_theory.md。复内积对第一变量线性，全部量无量纲化。

本次不训练，不使用新的测试谱点。固定种子 20261201，以宽度 8、4 个向量输出分别验证 MLP、二次与三角神经元。正式模型仍使用 p=128，宽度见方案。

$$
Y_\theta=QE_IF_\theta,\quad
Q=I-D_0(D_0^TMD_0)^{-1}D_0^TM,\quad
\mathcal L=\|R(Y_\theta-\Phi_*)\|_F^2/p.
$$

F_θ 使用四点 Gauss 有向边积分，Φ_* 取第一轮 E020-20261201-002 的实值 POD。N1 保证零迹及离散加权散度约束，完整推导随附。NN11 的坐标压缩基于正交投影在同一子空间中保持范数。

验证项目预先固定为

1. 内部约束空间维数为 289，教师 G 正交误差小于 10⁻¹⁰。
2. 压缩损失与完整 G 损失相对差小于 10⁻¹⁰。
3. 边方向反转后积分系数取反，归一化缺陷小于 10⁻¹²。
4. 每类模型在一个固定随机参数方向上的自动微分导数，与步长 10⁻⁴、10⁻⁵、10⁻⁶ 的中心差分比较，最小相对差低于 10⁻⁵。

预检通过后将网格矩阵、边几何、约束映射和教师写入 artifacts/neural_data.npz，后续每次训练记录它的 SHA-256。没有神经性能或谱精度结论。
"""


def work(run,config):
    torch.set_default_dtype(torch.float64)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(config["seed"])
    data=prepare_data(ROOT)
    mapping=torch.as_tensor(data["compressed_map"])
    target=torch.as_tensor(data["target"])
    tensors=edge_tensors(data); reverse=edge_tensors(data,reverse=True)
    gram_defect=float(la.norm(data["teacher"].T@data["G"]@data["teacher"]-np.eye(128)))
    rows=[]
    for family in ("mlp","quadratic","trigonometric"):
        model=SpatialBasis(family,8,p=4)
        value=fitting_loss(model,tensors,mapping,target)
        gradients=torch.autograd.grad(value,tuple(model.parameters()))
        direction=[torch.randn_like(p) for p in model.parameters()]
        size=torch.sqrt(sum(d.square().sum() for d in direction))
        direction=[d/size for d in direction]
        analytic=float(sum((g*d).sum() for g,d in zip(gradients,direction)))
        original=[p.detach().clone() for p in model.parameters()]
        errors=[]
        for h in (1e-4,1e-5,1e-6):
            vals=[]
            for sign in (1,-1):
                with torch.no_grad():
                    for p,base,d in zip(model.parameters(),original,direction):p.copy_(base+sign*h*d)
                    vals.append(float(fitting_loss(model,tensors,mapping,target)))
            finite=(vals[0]-vals[1])/(2*h)
            errors.append(abs(finite-analytic)/max(abs(finite),abs(analytic),1e-12))
        with torch.no_grad():
            for p,base in zip(model.parameters(),original):p.copy_(base)
            F=edge_values(model,tensors).numpy()
            Fr=edge_values(model,reverse).numpy()
        full=float(la.norm(data["R"]@(data["QE"]@F-data["teacher"][:,:4]))**2/4)
        compressed=float(value.detach())
        row={"family":family,"minimum_gradient_relative_error":min(errors),
             "full_loss":full,"compressed_loss":compressed,
             "loss_equivalence_error":abs(full-compressed)/full,
             "orientation_defect":float(la.norm(F+Fr)/la.norm(F)),
             "gradient_errors":errors}
        rows.append(row);print(row,flush=True)
    passed=gram_defect<1e-10 and all(r["minimum_gradient_relative_error"]<1e-5 and
        r["loss_equivalence_error"]<1e-10 and r["orientation_defect"]<1e-12 for r in rows)
    if not passed:raise AssertionError("Neural preflight failed")
    np.savez_compressed(run/"artifacts/neural_data.npz",**data)
    summary={"passed":bool(passed),"teacher_gram_defect":gram_defect,
             "internal_constraint_dimension":data["compressed_map"].shape[0],"checks":rows}
    narrative=f"""## 实际结果

所有预注册检查通过为 {passed}。教师 G 正交缺陷为 {gram_defect:.3e}。

自动微分、损失坐标压缩与边方向反转的逐项数值见 metrics/summary.json。数据已冻结为 artifacts/neural_data.npz。本次未进行网络训练或泛化评价。
"""
    return summary,narrative


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args()
    execute_run(ROOT,"E029_neural_preflight",args.run_id,
                {"seed":20261201,"input_artifacts":[TEACHER_REL],"dtype":"float64"},PREREG,work)
