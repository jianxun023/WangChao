"""E020: boundary-preserving weighted POD versus the full constrained space."""
import argparse
import csv
from pathlib import Path
import time
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run,dump
from maxwell_research.nedelec import assemble,load_mesh,source_matrix,whitened

ROOT=Path(__file__).resolve().parents[1]
PREREG=r"""# E020 保留边界的加权 POD 基线

## 完整数学问题

Ω=(0,1)³，A=2I，N=16I，η=k²。计算两套阻抗源问题

$$
(A_j\operatorname{curl}u,\operatorname{curl}z)-\eta(N_ju,z)
-i\langle\gamma u,\gamma z\rangle=\langle g,\gamma z\rangle,
\quad (A_1,N_1)=(2I,16I),\ (A_0,N_0)=(I,I).
$$

采用上游第 2 层网格，384 个四面体、604 条边，其中 288 条边界边。空间为最低阶 Nédélec 空间，G=K+M+B、H=JᵀBJ，复内积对第一变量线性。全部量无量纲化，k 使用主值平方根。本次是源算子和点态边界算子比较，不进行特征值求解。

## 算法、定理和证明附件

本次所有公式、边界提升、POD 最优性、完整残差界和空间对照的假设与证明见固定附件 [POD 理论全文](theory_snapshot/05_boundary_pod_theory.md)，原始边基及源矩阵见 [离散理论全文](theory_snapshot/04_discrete_reference_theory.md)，Galerkin 准最优性及谱结论的使用限制见 [理论台账](theory_snapshot/02_theory_ledger.md)。文件哈希保存在 snapshot_manifest.json。

$$
Q=I-D_0(D_0^*MD_0)^{-1}D_0^*M,\quad P_b=QJ,\quad
L_1=2K-16\eta M-iB,\quad L_0=K-\eta M-iB.
$$

以完整 H 正交边界输入训练，取训练源快照的内部剩余 (I−P_bC)S_jg。对 G 加权快照做 SVD，保留 p 个内部 POD 向量，再与全部 288 个边界提升向量一起 G 正交化。两套物理场共享同一个空间 P，该空间对 η 固定。

$$\widetilde S_j=P(P^*L_jP)^{-1}P^*JH,\quad
T=C(S_1-S_0),\quad\widetilde T=C(\widetilde S_1-\widetilde S_0).$$

引理 P1 保证内部剩余为零切向迹、散度兼容场。定理 P2 证明训练快照正交投影的尾部奇异值最优误差。T1 在 inf-sup 正下界下给出 Galerkin 准最优误差。POD8/T2 给出完整源残差界，L4 给出边界误差界。以上完整假设与逐步证明均随本次固定归档，未把训练最佳性当作测试最优性。

## 冻结实验设计

训练谱点为 1.25+0.2i、1.8+0.2i、2.35+0.2i，完整边界输入均参与训练。独立测试谱点为 1.4+0.13i、1.7+0.05i、2.15−0.12i。没有测试点参与 POD 选择。

内部维数 p∈{0,8,16,32,64,128,256}，仅使用不超过快照数值秩的 p。总维数必须报告为 288+p。另加入完整散度约束空间 ker(D₀*M) 作为实现对照，其维数预期为 577。SVD 数值秩阈值为 10⁻¹² 倍最大奇异值。全部计算使用 float64/complex128，确定性，无随机种子。

误差采用完整边界输入的算子 2 范数

$$e_j=\frac{\|R(S_j-\widetilde S_j)R_b^{-1}\|_2}{\|RS_jR_b^{-1}\|_2},
\quad G=R^*R,\quad H=R_b^*R_b.$$

记录 β_j、β_{j,p}、完整残差后验界、边界算子误差及 ρ_point。后验界须覆盖实际误差，允许相对 10⁻⁸ 和绝对 10⁻¹⁰ 的浮点裕量。满约束空间相对源误差目标≤10⁻⁸。低维 POD 误差过大属于有效负结果，不删除。

记录样本生成、SVD、各设置验证时间。当前小矩阵验证时间包含完整 SVD 和全阶对照，不能作为在线加速结果。三个点的 ρ_point<1 也不等于完整轮廓认证。神经网络、FiLM、VSR 尚不属于本次实验。
"""


def work(run,config):
    start=time.perf_counter()
    s=assemble(*load_mesh(ROOT/"reference/matlab_3d",config["level"]))
    n,m=len(s.edges),len(s.boundary_edges)
    M,G=s.M.toarray(),s.G.toarray()
    R=la.cholesky(G,lower=False);Rb=la.cholesky(s.Hb,lower=False)
    Rbi=la.solve_triangular(Rb,np.eye(m))
    interior_vertices=np.setdiff1d(np.arange(len(s.points)),s.boundary_vertices)
    D=s.D[:,interior_vertices].toarray()
    Q=np.eye(n)-D@la.solve(D.T@M@D,D.T@M,assume_a="pos")
    J=np.eye(n)[:,s.boundary_edges]
    Pb=Q@J
    columns=[]
    for er,ei in config["training_eta"]:
        eta=complex(er,ei)
        for material in (0,1):
            full=la.solve(source_matrix(s,eta,material).toarray(),s.load@Rbi)
            columns.append(R@(full-Pb@full[s.boundary_edges]))
    snapshots=np.concatenate(columns,axis=1)
    if config["basis_mode"]=="real_primal_dual":
        snapshots=np.concatenate((snapshots.real,snapshots.imag),axis=1)
    sample_seconds=time.perf_counter()-start
    ts=time.perf_counter()
    U,singular,Vh=la.svd(snapshots,full_matrices=False)
    rank=int(np.sum(singular>config["svd_rank_tolerance"]*singular[0]))
    svd_seconds=time.perf_counter()-ts
    internal=la.solve_triangular(R,U[:,:rank])
    np.savez_compressed(run/"artifacts/pod_training.npz",
                        singular_values=singular,internal_basis=internal,
                        boundary_lifting=Pb,training_snapshots=snapshots)
    print({"snapshot_rank":rank,"sample_seconds":sample_seconds,"svd_seconds":svd_seconds},flush=True)
    bases=[]
    for p in config["interior_dimensions"]:
        if p<=rank:
            raw=np.column_stack((Pb,internal[:,:p]))
            white,_=la.qr(R@raw,mode="economic")
            bases.append((f"pod_{p}",p,la.solve_triangular(R,white)))
    constraint=la.null_space(D.T@M)
    white,_=la.qr(R@constraint,mode="economic")
    bases.append(("full_constrained",n-len(interior_vertices)-m,la.solve_triangular(R,white)))
    reference=[]
    for er,ei in config["test_eta"]:
        eta=complex(er,ei)
        Ls=[source_matrix(s,eta,j).toarray() for j in (0,1)]
        Ss=[la.solve(L,s.load) for L in Ls]
        betas=[float(la.svdvals(whitened(L,G))[-1]) for L in Ls]
        norms=[float(la.svdvals(R@S@Rbi)[0]) for S in Ss]
        Tw=Rb@((Ss[1]-Ss[0])[s.boundary_edges])@Rbi
        reference.append((eta,Ls,Ss,betas,norms,Tw))
    rows,source_rows=[],[]
    for label,p,P in bases:
        tb=time.perf_counter()
        gp=float(la.norm(P.conj().T@G@P-np.eye(P.shape[1])))
        conjugation_defect=float(la.norm(R@(P.conj()-P@(P.conj().T@G@P.conj())))/np.sqrt(P.shape[1]))
        for eta,Ls,Ss,betas,norms,Tw in reference:
            approx=[];errors=[];rel=[];beta_reduced=[];bound_checks=[]
            for j in (0,1):
                Lr=P.conj().T@Ls[j]@P
                Sr=P@la.solve(Lr,P.conj().T@s.load)
                approx.append(Sr)
                error=float(la.svdvals(R@(Ss[j]-Sr)@Rbi)[0])
                residual=s.load-Ls[j]@Sr
                dual=la.solve_triangular(R.conj().T,residual@Rbi,lower=True)
                bound=float(la.svdvals(dual)[0]/betas[j])
                errors.append(error);rel.append(error/norms[j])
                br=float(la.svdvals(Lr)[-1]);beta_reduced.append(br)
                bound_checks.append(error<=bound*(1+1e-8)+1e-10)
                source_rows.append({"basis":label,"total_dimension":P.shape[1],"material":j,
                    "eta_real":eta.real,"eta_imag":eta.imag,
                    "relative_source_error_X":error/norms[j],"absolute_source_error_X":error,
                    "residual_bound_X":bound,"beta_full":betas[j],"beta_reduced":br,
                    "bound_covers_error":bool(bound_checks[-1])})
            Tred=Rb@((approx[1]-approx[0])[s.boundary_edges])@Rbi
            E=Tred-Tw
            et=float(la.svdvals(E)[0])
            rho=float(la.svdvals(la.solve(Tw,E))[0])
            rows.append({"basis":label,"interior_dimension":p,"total_dimension":P.shape[1],
                         "eta_real":eta.real,"eta_imag":eta.imag,
                         "max_relative_source_error_X":max(rel),
                         "boundary_operator_error":et,
                         "sum_source_error_bound":sum(errors),
                         "rho_point":rho,"minimum_beta_reduced":min(beta_reduced),
                         "gram_defect":gp,
                         "conjugation_defect":conjugation_defect,
                         "reciprocity_defect":float(la.norm(Tred-Tred.T)/la.norm(Tred)),
                         "bounds_pass":all(bound_checks) and et<=sum(errors)+1e-10})
        print({"basis":label,"dimension":P.shape[1],
               "max_relative_error":max(r["max_relative_source_error_X"] for r in rows if r["basis"]==label),
               "max_rho_point":max(r["rho_point"] for r in rows if r["basis"]==label),
               "validation_seconds":time.perf_counter()-tb},flush=True)
        dump(run/"metrics/partial_results.json",rows)
    for filename,data in (("per_case.csv",rows),("source_errors.csv",source_rows)):
        with (run/"metrics"/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    np.savetxt(run/"metrics/singular_values.csv",np.column_stack((np.arange(len(singular))+1,singular)),
               delimiter=",",header="index,singular_value",comments="")
    full_error=max(r["max_relative_source_error_X"] for r in rows if r["basis"]=="full_constrained")
    passed=bool(all(r["bounds_pass"] for r in rows) and full_error<1e-8)
    result={"implementation_checks_passed":passed,"snapshot_numerical_rank":rank,
            "sample_generation_seconds":sample_seconds,"svd_seconds":svd_seconds,
            "elapsed_seconds":time.perf_counter()-start,"cases":rows,
            "full_constrained_relative_error":full_error,
            "scope":"fixed mesh source/operator diagnostics at three test points"}
    table=[]
    for label,p,P in bases:
        selected=[r for r in rows if r["basis"]==label]
        table.append(f"| {label} | {P.shape[1]} | "
                     f"{max(r['max_relative_source_error_X'] for r in selected):.3e} | "
                     f"{max(r['rho_point'] for r in selected):.3e} |")
    narrative="""## 实际结果

| 基空间 | 总维数 | 三个测试点中最坏相对源算子误差 | 最大点态相对边界扰动 |
|---|---|---|---|
"""+ "\n".join(table)+f"""

实现检查通过为 {passed}，满约束空间对照误差为 {full_error:.3e}。
完整原始记录见 metrics/per_case.csv、source_errors.csv、singular_values.csv。

## 理论解释与限制

每个固定谱点使用完整 288 维边界输入来计算算子范数，能够量化所有离散边界源的最坏误差。此处未建立 η 上的连续域上界。

POD 最优性只针对训练快照投影。低维设置的误差、稳定性下降或 ρ_point≥1 都如实保留，供后续神经方法比较。满约束空间对照仅消除 27 个内部梯度维数，其精度不能归因于学习收益。

本次没有神经网络训练或 VSR，没有计算整体算法加速，也没有完成特征值计数认证。
"""
    if not passed:
        raise AssertionError("POD algebraic/control checks failed; inspect archived metrics")
    return result,narrative


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run-id",required=True)
    parser.add_argument("--basis-mode",choices=["complex","real_primal_dual"],default="complex")
    args=parser.parse_args()
    config={"level":2,"training_eta":[[1.25,.2],[1.8,.2],[2.35,.2]],
            "test_eta":[[1.4,.13],[1.7,.05],[2.15,-.12]],
            "interior_dimensions":[0,8,16,32,64,128,256],"svd_rank_tolerance":1e-12,
            "dtype":"float64/complex128","seed":None,"basis_mode":args.basis_mode}
    extra=r"""

## 本次补充预注册，互易性对照

本次的 basis_mode 由 config.json 指定。complex 使用原始复快照做 SVD，real_primal_dual 使用 [Re Z, Im Z] 的实 SVD。两者使用相同的原始源解和验证点，后者等价于原/对偶共同快照目标，SVD 成本单独记录。

完整假设、互易性证明、共轭关系与对偶误差推导见本次固定附件 [互易性与对偶误差](theory_snapshot/06_reciprocity_and_dual_error.md)。

新增指标为 ||Tw−Twᵀ||F/||Tw||F 和 ||R(bar(P)−PP*Gbar(P))||F/√r。理论保证实值空间的互易性结构，误差改善属于待比较现象，不预设必须提高。
"""
    execute_run(ROOT,"E020_source_reduction",args.run_id,config,PREREG+extra,work)
