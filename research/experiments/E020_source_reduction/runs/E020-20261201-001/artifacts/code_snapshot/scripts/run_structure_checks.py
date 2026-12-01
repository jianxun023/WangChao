"""E010: projection, complex linearity, analytic derivatives and residual bounds."""
import argparse
import csv
from pathlib import Path
import time
import numpy as np
import scipy.linalg as la

from maxwell_research.archive import execute_run
from maxwell_research.nedelec import assemble,load_mesh,source_matrix,source_derivative,whitened

ROOT=Path(__file__).resolve().parents[1]
PREREG=r"""# E010 结构、解析导数与完整残差验证

## 完整数学设置

Ω=(0,1)³，使用上游层号 1、2 的最低阶 Nédélec 空间 V_h，所有量无量纲化。谱变量 η=k²，主值平方根。材料为 A=2I、N=16(1+δη)I，其中 δ=0 和 0.1。真空场材料 A₀=N₀=I。本次只计算阻抗源问题，不将两套源解强制视为特征对。

$$
(A_j\operatorname{curl}u_j,\operatorname{curl}z)
-\eta(N_ju_j,z)-i\langle\gamma u_j,\gamma z\rangle
=\langle g,\gamma z\rangle,\qquad z\in V_h.
$$

复内积对第一变量线性。K、M、B、G=K+M+B、J、H、边方向和局部基的完整定义及证明见本次固定附件 [离散理论](theory_snapshot/04_discrete_reference_theory.md)。Y_h 的范数矩阵为 H，X 的范数矩阵为 G。

$$
L_1=2K-16(\eta+\delta\eta^2)M-iB,\quad L_0=K-\eta M-iB,
\quad S_j=L_j^{-1}JH.
$$

取内部顶点梯度矩阵 D₀，构造

$$Q=I-D_0(D_0^*MD_0)^{-1}D_0^*M.$$

## 所依赖的定理与证明

完整假设、结论、证明随本次归档保存于 [基础理论](theory_snapshot/02_theory_ledger.md) 的 L1、L2、T2，以及离散理论 D2、D6。

- L1 在 M 正定、D₀ 满列秩且 CD₀=0 下给出 Q²=Q、D₀*MQ=0、CQ=C，以及 M 正交性。证明通过 R=D₀(D₀*MD₀)⁻¹D₀*M 满足 R²=R 得到，其余恒等式直接相乘并使用正交分解。
- L2 在 η 无关空间基和源矩阵可逆处给出源输入复线性、谱参数全纯以及 S_j'=−L_j⁻¹L_j'S_j。证明由解析逆矩阵公式及求导 L_jS_j=JH 得到。
- T2 对完整 V_h 的 inf-sup 常数 β>0 给出 ||u−w||G≤β⁻¹||R^{-*}(JHg−Lw)||₂，其中 G=R*R。证明用完整残差等于 a(u−w,·)，再用 inf-sup 定义。

此处的数值试验检验实现，数学结论依赖附件中的完整假设。没有声称有限差分或随机向量本身证明这些定理。

## 冻结配置、指标与停止条件

谱点固定 η=1.7+0.2i，随机种子 20261201，仅 NumPy default_rng。每层生成两组复边界向量并归一化到 H 范数 1。线性系数 a=0.7+0.4i、b=−0.2+0.3i。

相对叠加缺陷为 ||S(ag₁+bg₂)−aSg₁−bSg₂||G/||aSg₁+bSg₂||G。投影检查记录 ||Q²−Q||F/||Q||F、||D₀*MQ||F、||CQ−C||F。

解析导数与两方向中心差分比较

$$
d_{\mathbb R}(h)=\frac{S(\eta+h)g-S(\eta-h)g}{2h},\quad
d_{i\mathbb R}(h)=\frac{S(\eta+ih)g-S(\eta-ih)g}{2ih}.
$$

h∈{10⁻²,10⁻³,10⁻⁴,10⁻⁵,10⁻⁶,10⁻⁷}，相对误差在 G 范数中计算。预注册要求各方向最小误差低于 10⁻⁶，不要求进入舍入误差区后仍单调。

源解加上 G 范数为 10⁻³ 的扰动，计算完整残差界并核验实际误差≤界×(1+10⁻⁹)。记录 β、源解加权散度缺陷及所有曲线。线性与投影阈值为 10⁻¹⁰。

本次没有网络训练、公式搜索、模型选择或特征值计数。只使用单个复谱点，不能将稳定性观测扩展为整个区域的可靠下界。
"""


def work(run,config):
    rng=np.random.default_rng(config["seed"])
    rows,derivative_rows,projection_rows=[],[],[]
    t0=time.perf_counter()
    for level in config["levels"]:
        s=assemble(*load_mesh(ROOT/"reference/matlab_3d",level))
        M,G=s.M.toarray(),s.G.toarray()
        R=la.cholesky(G,lower=False)
        interior_vertices=np.setdiff1d(np.arange(len(s.points)),s.boundary_vertices)
        D=s.D[:,interior_vertices].toarray()
        Q=np.eye(len(s.edges))-D@la.solve(D.T@M@D,D.T@M,assume_a="pos")
        C=np.eye(len(s.edges))[s.boundary_edges]
        projection_rows.append({"level":level,
            "idempotence":float(la.norm(Q@Q-Q)/la.norm(Q)),
            "weighted_divergence":float(la.norm(D.T@M@Q)),
            "trace_preservation":float(la.norm(C@Q-C))})
        def norm(x):
            return la.norm(R@x)
        vectors=rng.normal(size=(len(s.boundary_edges),2))+1j*rng.normal(size=(len(s.boundary_edges),2))
        for col in range(2):
            vectors[:,col]/=np.sqrt(np.real(np.vdot(vectors[:,col],s.Hb@vectors[:,col])))
        g1,g2=vectors.T
        a,b=.7+.4j,-.2+.3j
        eta=complex(*config["eta"])
        for delta in config["delta_values"]:
            for material in (0,1):
                L=source_matrix(s,eta,material,delta).toarray()
                factor=la.lu_factor(L)
                U=la.lu_solve(factor,s.load@vectors)
                combined=la.lu_solve(factor,s.load@(a*g1+b*g2))
                expected=a*U[:,0]+b*U[:,1]
                d_analytic=la.lu_solve(factor,-source_derivative(s,eta,material,delta)@U[:,0])
                errors=[]
                for h in config["difference_steps"]:
                    for direction in (1.,1j):
                        plus=la.solve(source_matrix(s,eta+direction*h,material,delta).toarray(),s.load@g1)
                        minus=la.solve(source_matrix(s,eta-direction*h,material,delta).toarray(),s.load@g1)
                        estimate=(plus-minus)/(2*direction*h)
                        error=float(norm(estimate-d_analytic)/norm(d_analytic))
                        derivative_rows.append({"level":level,"delta":delta,"material":material,
                                                "step":h,"direction":"real" if direction==1 else "imag",
                                                "relative_X_error":error})
                        errors.append(error)
                beta=float(la.svdvals(whitened(L,G))[-1])
                perturb=rng.normal(size=len(s.edges))+1j*rng.normal(size=len(s.edges))
                perturb*=1e-3/norm(perturb)
                approximate=U[:,0]+perturb
                residual=s.load@g1-L@approximate
                dual=la.norm(la.solve_triangular(R.conj().T,residual,lower=True))
                bound=float(dual/beta)
                row={"level":level,"delta":delta,"material":material,
                     "linearity_defect":float(norm(combined-expected)/norm(expected)),
                     "source_divergence_defect":float(la.norm(D.T@M@U[:,0])/(la.norm(D.T@M)*la.norm(U[:,0]))),
                     "beta_X":beta,"actual_error_X":float(norm(perturb)),
                     "residual_bound_X":bound,"effectivity":bound/norm(perturb),
                     "minimum_derivative_error":min(errors)}
                rows.append(row)
                print(row,flush=True)
    for name,data in (("per_case.csv",rows),("derivative_errors.csv",derivative_rows),
                      ("projection_checks.csv",projection_rows)):
        with (run/"metrics"/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    passed=all(r["linearity_defect"]<1e-10 and
               r["actual_error_X"]<=r["residual_bound_X"]*(1+1e-9) for r in rows)
    for level in config["levels"]:
        for delta in config["delta_values"]:
            for material in (0,1):
                for direction in ("real","imag"):
                    vals=[r["relative_X_error"] for r in derivative_rows if
                          (r["level"],r["delta"],r["material"],r["direction"])==
                          (level,delta,material,direction)]
                    passed=passed and min(vals)<1e-6
    passed=passed and all(max(r[k] for k in ("idempotence","weighted_divergence","trace_preservation"))<1e-10
                          for r in projection_rows)
    result={"passed":bool(passed),"cases":rows,"projections":projection_rows,
            "elapsed_seconds":time.perf_counter()-t0}
    narrative=f"""## 实际结果

预注册检查通过为 {passed}。最大叠加缺陷为 {max(r['linearity_defect'] for r in rows):.3e}。
所有实际扰动误差均由完整残差界覆盖为 {all(r['actual_error_X']<=r['residual_bound_X']*(1+1e-9) for r in rows)}。

每个方向、每个步长的误差见 metrics/derivative_errors.csv。投影和各源问题的稳定常数见其余 CSV。浮点最小奇异值作为数值估计，没有区间认证。

## 理论解释

本次结果支持离散实现与 L1、L2、T2、D6 的公式一致。完整测试空间残差的界可能保守，effectivity 已保存。单点数值 β 不代表整个谱区域的统一稳定下界。尚未测试神经基或参数训练。
"""
    if not passed:
        raise AssertionError("Structural checks failed; see metrics")
    return result,narrative


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-id",required=True);args=p.parse_args()
    config={"levels":[1,2],"delta_values":[0.,.1],"eta":[1.7,.2],
            "seed":20261201,"difference_steps":[1e-2,1e-3,1e-4,1e-5,1e-6,1e-7],
            "dtype":"float64/complex128"}
    execute_run(ROOT,"E010_structure_checks",args.run_id,config,PREREG,work)
