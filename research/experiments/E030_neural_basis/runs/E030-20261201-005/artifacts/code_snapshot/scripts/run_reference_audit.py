"""E000: independent assembly, direct transmission spectrum and pole audit."""
import argparse
import csv
from pathlib import Path
import time

import numpy as np
import scipy.linalg as la
from scipy.io import loadmat
import scipy.sparse as sp

from maxwell_research.archive import execute_run
from maxwell_research.nedelec import (
    assemble, load_mesh, source_matrix, transmission_pencil,
    reconstruct_fields, boundary_operator, rectangle_nodes, in_rectangle)

ROOT = Path(__file__).resolve().parents[1]

PREREG = r"""# E000 三维参考装配、直接谱与源极点审计

## 目的与预注册

本次建立单位立方体、A=2I、N=16I 的独立三维参考离散。研究问题是装配是否满足精确结构，以及原文 η 搜索矩形是否含源问题极点。没有神经网络、训练、数据划分或随机种子，本次全部操作确定性。

数值精度 float64/complex128。使用上游前三层网格，层号从 0 开始，四面体数为 6、48、384。目标区域为 Re η∈(1.2,2.4)、Im η∈(−0.6,0.6)，k 使用主值平方根。材料是常数标量乘单位阵，所有量按单位立方体无量纲化。

完整模型为

$$2\operatorname{curl}\operatorname{curl}u-16\eta u=0,\quad
\operatorname{curl}\operatorname{curl}v-\eta v=0,$$
$$
(u-v)\times n=0,\quad
(2\operatorname{curl}u-\operatorname{curl}v)\times n=0,\quad
\|u\|_{L^2}^2+\|v\|_{L^2}^2=1.
$$

空间为最低阶第一类 Nédélec V_h⊂H(curl,Ω)，所有离散场有 L² 切向迹，X 范数由 G=K+M+B 表示。边界系数空间的 L² Gram 矩阵为 H=JᵀBJ。复内积对第一变量线性。有向边线积分、局部基、所有矩阵、弱式对应关系、直接传输矩阵与证明完整写在本次固定附件 [离散理论全文](theory_snapshot/04_discrete_reference_theory.md)。

## 方程、算法与命题

$$
\psi_{ab}=\lambda_a\nabla\lambda_b-\lambda_b\nabla\lambda_a,\quad
K_{ij}=(\operatorname{curl}\psi_j,\operatorname{curl}\psi_i),\quad
M_{ij}=(\psi_j,\psi_i),\quad
B_{ij}=\langle\gamma\psi_j,\gamma\psi_i\rangle.
$$

$$L_1=2K-16\eta M-iB,\quad L_0=K-\eta M-iB,\quad
T_h=C(L_1^{-1}-L_0^{-1})JH.$$

直接传输矩阵为

$$
P_h=
\begin{pmatrix}
A_{1,II}&0&A_{1,Ib}\\
0&-A_{0,II}&-A_{0,Ib}\\
A_{1,bI}&-A_{0,bI}&A_{1,bb}-A_{0,bb}
\end{pmatrix},\quad
A_1=2K-16\eta M,\ A_0=K-\eta M.
$$

各结果的完整假设、陈述与证明在上述固定附件 D1–D6 中，附件哈希见 snapshot_manifest.json。

- D1 证明边自由度 Kronecker 性和二次矩公式。体/面质量矩阵分别使用四点/三点独立积分核验。
- D2 证明 KD=0 和内部梯度 BD₀=0。
- D3 在源矩阵和边界 Gram 矩阵可逆时证明 P_h 与 T_h 的核等价。
- D4 证明常系数源极点满足 Re ζ≥0、Im ζ≤0。
- D5 给出 det T_h=c₀ det H det P_h/(det L₁ det L₀)，以及绕数等于传输根数减去两套源极点数。

以上为标准离散代数推导，均有完整证明。连续问题的 Fredholm 性、连续谱收敛未在本次假设中使用。

## 冻结指标与流程

1. 从原始 MAT 文件读取网格，独立枚举边界面，核对上游边和边界面集合。
2. 解析单纯形矩组装 K、M、B；独立二次积分误差、边自由度误差、KD 缺陷以 10⁻¹¹ 为实现检查阈值。
3. 直接使用 SciPy 广义特征值分解求 P_h 的全部离散根，保存全部特征值。使用 float64 QZ，源极点使用 complex128 广义特征值分解。
4. 在目标区域内按代数重数记录根。重根只列原始根及计数，不把排序后的场误差当作模态对应。用直接谱向量构造边界输入，独立解两套源问题核验同一特征场。
5. 以每边 16、32 个节点计算边界行列式的相位增量绕数。它是采样诊断，不是严格计数证书。
6. 参考残差为 ||Ax−ηBx||₂/[(||A||F+|η|||B||F)||x||₂]。源解交叉误差用联合 G 范数。设实现核验阈值 10⁻⁸，超出时记录并调查，不能直接进入训练。

参数已在 config.json 冻结。程序的完整运行命令、版本、源码快照、网格哈希、日志与数据均随本目录保存。当前 Python 环境无 MATLAB/Octave，因此不宣称执行了 MATLAB 原程序。使用其网格及相同边基公式，借助独立积分与两套离散谱表示交叉核验。
"""


def write_csv(path, rows, fields):
    with path.open("w", newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def work(run, config):
    start=time.perf_counter()
    records, eigen_rows, pole_rows, cross_rows, contour_rows = [],[],[],[],[]
    root = ROOT/"reference/matlab_3d"
    for level in config["levels"]:
        t0=time.perf_counter()
        print(f"Starting mesh level {level}", flush=True)
        system=assemble(*load_mesh(root,level))
        K,M,B=system.K.toarray(),system.M.toarray(),system.B.toarray()
        G=K+M+B
        D=system.D.toarray()
        interior_vertices=np.setdiff1d(np.arange(len(system.points)),system.boundary_vertices)
        upstream_edges=np.asarray(loadmat(root/"Edge.mat")["Edge"].flat[level],int)-1
        upstream_faces=np.asarray(loadmat(root/"Fb.mat")["Fb"].flat[level],int)[:,:3]-1
        legacy_nodes=np.unique(upstream_faces.flatten(order="F")[:3])
        missed=np.setdiff1d(np.unique(upstream_faces),legacy_nodes)
        row={
            "level":level,"vertices":len(system.points),"tetrahedra":len(system.cells),
            "edges":len(system.edges),"boundary_edges":len(system.boundary_edges),
            "interior_vertices":len(interior_vertices),"volume":system.volume,
            "surface_area":system.surface_area,
            "mass_quadrature_error":system.quadrature_error_mass,
            "boundary_quadrature_error":system.quadrature_error_boundary,
            "edge_dof_error":system.edge_dof_error,
            "curl_gradient_defect":la.norm(K@D)/(la.norm(K)*la.norm(D)),
            "boundary_gradient_defect":float(la.norm(B@D[:,interior_vertices])),
            "minimum_mass_eigenvalue":float(la.eigvalsh(M,subset_by_index=[0,0])[0]),
            "minimum_boundary_mass_eigenvalue":float(la.eigvalsh(system.Hb,subset_by_index=[0,0])[0]),
            "edge_set_matches":set(map(tuple,system.edges))==set(map(tuple,np.sort(upstream_edges,axis=1))),
            "face_set_matches":set(map(tuple,system.boundary_faces))==set(map(tuple,np.sort(upstream_faces,axis=1))),
            "boundary_vertices_missed_by_legacy_indexing":len(missed),
        }
        A,Cmass=transmission_pencil(system)
        Ad,Cd=A.toarray(),Cmass.toarray()
        eigvals,eigvecs=la.eig(Ad,Cd)
        mask=in_rectangle(eigvals,config["rectangle"])
        selected=np.flatnonzero(mask)
        row["target_transmission_root_count"]=int(mask.sum())
        row["target_k_real"]=sorted(float(np.sqrt(z).real) for z in eigvals[mask])
        denomA,denomB=la.norm(Ad),la.norm(Cd)
        for j,z in enumerate(eigvals):
            eigen_rows.append({"level":level,"index":j,"eta_real":float(z.real),
                               "eta_imag":float(z.imag),"in_target":bool(mask[j])})
        max_res=0.
        for index in selected:
            eta=eigvals[index]
            x=eigvecs[:,index]
            residual=la.norm(Ad@x-eta*(Cd@x))/((denomA+abs(eta)*denomB)*la.norm(x))
            u,v=reconstruct_fields(system,x)
            boundary=system.boundary_edges
            flux=(2*system.K-16*eta*system.M)@u
            g=la.solve(system.Hb,flux[boundary],assume_a="pos")-1j*u[boundary]
            source_u=la.solve(source_matrix(system,eta,1).toarray(),system.load@g)
            source_v=la.solve(source_matrix(system,eta,0).toarray(),system.load@g)
            diff=source_u-u
            diffv=source_v-v
            error=np.sqrt(abs(np.vdot(diff,G@diff)+np.vdot(diffv,G@diffv))/
                          abs(np.vdot(u,G@u)+np.vdot(v,G@v)))
            cross_rows.append({"level":level,"eta_real":float(eta.real),"eta_imag":float(eta.imag),
                               "pencil_residual":float(residual),"source_field_error_X":float(error),
                               "trace_difference":float(la.norm(source_u[boundary]-source_v[boundary]))})
            max_res=max(max_res,residual)
        row["max_target_pencil_residual"]=float(max_res)
        row["source_poles_in_target"]={}
        for j,(a,c) in enumerate(((1.,1.),(2.,16.))):
            poles=la.eigvals(a*K-1j*B,c*M)
            inside=in_rectangle(poles,config["rectangle"])
            row["source_poles_in_target"][str(j)]=int(inside.sum())
            row[f"source_{j}_max_imag_pole"]=float(poles.imag.max())
            for n,z in enumerate(poles):
                pole_rows.append({"level":level,"material":j,"index":n,
                                  "eta_real":float(z.real),"eta_imag":float(z.imag),
                                  "in_target":bool(inside[n])})
        pole_count=sum(row["source_poles_in_target"].values())
        for n in config["contour_nodes_per_side"]:
            nodes=rectangle_nodes(config["rectangle"],n)
            signs=[]
            for eta in nodes:
                T=boundary_operator(system,eta)
                # slogdet avoids underflow for refined boundary matrices.
                sign,logabs=np.linalg.slogdet(T)
                signs.append(sign)
            signs=np.asarray(signs)
            winding=float(np.angle(np.roll(signs,-1)/signs).sum()/(2*np.pi))
            contour_rows.append({"level":level,"nodes":len(nodes),
                "sampled_winding":winding,"direct_roots":int(mask.sum()),
                "source_poles":pole_count,"predicted_winding":int(mask.sum())-pole_count})
        row["elapsed_seconds"]=time.perf_counter()-t0
        records.append(row)
        np.savez_compressed(run/f"artifacts/mesh_level_{level}.npz",
                            points=system.points,cells=system.cells,edges=system.edges,
                            boundary_edges=system.boundary_edges,K=K,M=M,B=B,
                            transmission_eigenvalues=eigvals,
                            target_fields=eigvecs[:,selected])
        print(row,flush=True)
        # Preserve intermediate data even if a later mesh fails.
        from maxwell_research.archive import dump
        dump(run/"metrics/partial_mesh_metrics.json",records)
    write_csv(run/"metrics/transmission_eigenvalues.csv",eigen_rows,
              ["level","index","eta_real","eta_imag","in_target"])
    write_csv(run/"metrics/source_poles.csv",pole_rows,
              ["level","material","index","eta_real","eta_imag","in_target"])
    write_csv(run/"metrics/source_crosscheck.csv",cross_rows,
              ["level","eta_real","eta_imag","pencil_residual","source_field_error_X","trace_difference"])
    write_csv(run/"metrics/contour_winding.csv",contour_rows,
              ["level","nodes","sampled_winding","direct_roots","source_poles","predicted_winding"])
    all_checks=all(r["mass_quadrature_error"]<1e-11 and
                   r["boundary_quadrature_error"]<1e-11 and
                   r["edge_dof_error"]<1e-11 and r["curl_gradient_defect"]<1e-11 and
                   r["edge_set_matches"] and r["face_set_matches"] for r in records)
    all_cross=all(r["pencil_residual"]<1e-8 and r["source_field_error_X"]<1e-8 for r in cross_rows)
    result={"assembly_checks_passed":all_checks,"spectral_crosschecks_passed":all_cross,
            "meshes":records,"contours":contour_rows,
            "total_seconds":time.perf_counter()-start,
            "certification":"floating-point diagnostics only"}
    table="\n".join(f"| {r['level']} | {r['tetrahedra']} | {r['edges']} | "
                    f"{r['target_transmission_root_count']} | {sum(r['source_poles_in_target'].values())} |"
                    for r in records)
    narrative=f"""## 实际结果

装配检查通过为 {all_checks}，直接谱与源场交叉检查通过为 {all_cross}。

| 层号 | 四面体数 | 边自由度 | 目标区域内传输根数，计重数 | 两套源极点总数，计重数 |
|---|---|---|---|---|
{table}

完整根、极点、源场交叉误差和轮廓绕数分别保存在 metrics/ 下的 CSV。原始矩阵、网格与目标特征向量保存在 artifacts/。结果在固定离散和浮点精度下成立，未完成连续谱收敛或区间认证。

## 理论解释与下一步

源极点是否存在必须依据每层实际结果判断。若目标矩形中存在源极点，边界算子在该区域只按亚纯函数处理，轮廓绕数按 D5 校正；不能使用要求域内全纯的 T4 直接解释该全域计数。

内部梯度导致的 η≈0 根不在本次目标区域内。多个接近的根按原始代数计数保存，尚未建立跨网格特征子空间匹配，因此不从排序结果推断连续收敛阶。

上游边界顶点索引缺陷的遗漏数量已经保存，但旧混合程序与本次阻抗源问题不同。原程序的完整输出影响尚待 MATLAB/Octave 或独立移植复核。

本次模型未训练神经网络。下一阶段 E010 检查源线性、解析导数、加权投影与物理范数残差界，再进入降阶空间实验。
"""
    if not all_checks or not all_cross:
        raise AssertionError("Reference validation failed; inspect preserved metrics")
    return result,narrative


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",required=True)
    args=parser.parse_args()
    config={"levels":[0,1,2],"rectangle":[1.2,2.4,-0.6,0.6],
            "contour_nodes_per_side":[16,32],"seed":None,
            "dtype":"float64/complex128","implementation_tolerance":1e-11,
            "spectral_crosscheck_tolerance":1e-8}
    execute_run(ROOT,"E000_reference_audit",args.run_id,config,PREREG,work)
