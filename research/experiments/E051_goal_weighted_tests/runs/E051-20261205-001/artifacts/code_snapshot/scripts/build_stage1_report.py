"""Read archived results and produce the first research milestone report."""
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT/"research"
OUT=RESEARCH/"results"
OUT.mkdir(exist_ok=True)


def locate(group,run_id):
    return RESEARCH/"experiments"/group/"runs"/run_id


def read_json(path):
    return json.loads(path.read_text())


def read_csv(path):
    return list(csv.DictReader(path.open()))


def link_run(path):
    return "../"+path.relative_to(RESEARCH).as_posix()+"/report.md"


def main():
    paths=[
        locate("E000_reference_audit","E000-20261201-001"),
        locate("E010_structure_checks","E010-20261201-001"),
        locate("E020_source_reduction","E020-20261201-001"),
        locate("E020_source_reduction","E020-20261201-002"),
        locate("E020_source_reduction","E020-20261201-003"),
    ]
    checks=[]
    for path in paths:
        assert read_json(path/"status.json")["state"]=="completed"
        for manifest_name in ("snapshot_manifest.json","output_manifest.json"):
            manifest=read_json(path/manifest_name)
            for name,sha in manifest.items():
                assert hashlib.sha256((path/name).read_bytes()).hexdigest()==sha,(path,name)
        checks.append({"run":path.name,"hash_validation":"passed",
                       "report_sha256":hashlib.sha256((path/"report.md").read_bytes()).hexdigest()})
    audit=read_json(paths[0]/"metrics/summary.json")
    structure=read_json(paths[1]/"metrics/summary.json")
    normal=read_csv(paths[4]/"metrics/per_case.csv")
    real=read_csv(paths[3]/"metrics/per_case.csv")
    cross=read_csv(paths[0]/"metrics/source_crosscheck.csv")
    derivative=read_csv(paths[1]/"metrics/derivative_errors.csv")
    curves=[]
    for mode,data in (("Complex POD",normal),("Real primal/dual POD",real)):
        for name in sorted({r["basis"] for r in data},key=lambda n: min(int(r["total_dimension"]) for r in data if r["basis"]==n)):
            selected=[r for r in data if r["basis"]==name]
            curves.append({"mode":mode,"basis":name,"dimension":int(selected[0]["total_dimension"]),
                "source_error":max(float(r["max_relative_source_error_X"]) for r in selected),
                "rho_point":max(float(r["rho_point"]) for r in selected),
                "reciprocity_defect":max(float(r["reciprocity_defect"]) for r in selected)})
    with (OUT/"pod_comparison.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(curves[0]));writer.writeheader();writer.writerows(curves)
    fig,axes=plt.subplots(1,3,figsize=(13.5,4.1),layout="constrained")
    for mode in ("Complex POD","Real primal/dual POD"):
        selected=[r for r in curves if r["mode"]==mode and r["basis"]!="full_constrained"]
        x=[r["dimension"] for r in selected]
        for ax,key,label in zip(axes,("source_error","rho_point","reciprocity_defect"),
                                ("Relative source-operator error","Pointwise relative boundary perturbation","Reciprocity defect")):
            ax.semilogy(x,[r[key] for r in selected],"o-",label=mode,markersize=4)
            ax.set(xlabel="Total basis dimension (288 boundary DOFs retained)",ylabel=label)
            ax.grid(True,alpha=.3)
    axes[0].legend(fontsize=8)
    axes[1].axhline(1,color="gray",linestyle="--",linewidth=.8)
    fig.suptitle("Fixed mesh: 604 edge DOFs; maxima over three held-out spectral points",fontsize=11)
    fig.savefig(OUT/"pod_comparison.svg")
    fig.savefig(OUT/"pod_comparison.png",dpi=160)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(6.5,4.1),layout="constrained")
    for direction in ("real","imag"):
        selected=[r for r in derivative if r["level"]=="2" and r["delta"]=="0.1" and
                  r["material"]=="1" and r["direction"]==direction]
        ax.loglog([float(r["step"]) for r in selected],
                  [float(r["relative_X_error"]) for r in selected],"o-",label=direction+" direction")
    ax.set(xlabel="Central-difference step",ylabel="Relative derivative error in X norm",
           title="Analytic source derivative, dispersive case")
    ax.grid(True,which="both",alpha=.3);ax.legend()
    fig.savefig(OUT/"derivative_check.svg")
    fig.savefig(OUT/"derivative_check.png",dpi=160)
    plt.close(fig)
    max_cross=max(float(r["source_field_error_X"]) for r in cross)
    table=[]
    for mesh in audit["meshes"]:
        distinct=[]
        for val in mesh["target_k_real"]:
            if not distinct or abs(val-distinct[-1][0])>1e-7:
                distinct.append([val,1])
            else:
                distinct[-1][1]+=1
        entries="，".join(f"{x:.8f}（{mult}）" for x,mult in distinct)
        table.append(f"| {mesh['tetrahedra']} | {mesh['edges']} | {entries} |")
    pod_table=[]
    for p in (64,128,256):
        a=next(r for r in curves if r["mode"]=="Complex POD" and r["basis"]==f"pod_{p}")
        b=next(r for r in curves if r["mode"]=="Real primal/dual POD" and r["basis"]==f"pod_{p}")
        pod_table.append(f"| {a['dimension']} | {a['source_error']:.6f} | {b['source_error']:.6f} | {a['rho_point']:.6g} | {b['rho_point']:.6g} |")
    maxlin=max(r["linearity_defect"] for r in structure["cases"])
    maxrec_complex=max(r["reciprocity_defect"] for r in curves if r["mode"]=="Complex POD")
    maxrec_real=max(r["reciprocity_defect"] for r in curves if r["mode"]=="Real primal/dual POD")
    report=f"""# 第一阶段研究报告 v0.2

会话日期 2026-12-01。各运行的真实 UTC 起止时间保存在其 provenance.json/status.json。

本阶段完成五次实际运行，覆盖三维参考谱、结构核验及两类 POD 空间对照。已建立可复现 Python 参考模型；神经网络与 VSR 尚未训练。所有结论限于列出的固定网格、材料与谱点。

## 1. 三维参考谱已建立

Ω=(0,1)³，A=2I、N=16I，η 搜索区为 (1.2,2.4)+i(−0.6,0.6)。使用原仓库网格、独立 Whitney 边元装配以及两种离散表示。

| 四面体数 | 边自由度 | 区域内不同 k 值，括号内为数值重数 |
|---|---|---|
{chr(10).join(table)}

原文表格的两组数值，例如第 2 层 1.2260 和 1.3969，与独立计算约 1.22606967 和 1.39692259 接近。另有一个单重离散值；是否属于网格引起的谱簇分裂或其他分支，需要更细网格和子空间匹配，当前不作连续模态判定。

体/面质量矩阵的独立积分误差不超过 {max(max(r['mass_quadrature_error'],r['boundary_quadrature_error']) for r in audit['meshes']):.3e}，直接谱与源问题恢复场的最大相对 X 误差为 {max_cross:.3e}。边、面集合与上游网格一致。

三层浮点源极点分解均未在该目标矩形内检测到极点。此结果不构成区间认证，也不覆盖其他材料、区域或更细网格。

## 2. 粗轮廓采样确实可能误判计数

在 604 边自由度网格上，直接广义谱给出 5 个计重数根。矩形上 64 个节点的行列式相位绕数估计为 1，增加到 128 个节点后为 5。

这是本次“矩形相位绕数诊断”的实际失败案例，不等同于原文圆形轮廓算法的失败。结果说明节点加密与误差控制必须成为后续谱算法的一部分。

已补充定理 D5

$$
\\det T_h(\\eta)=c_0
\\frac{{\\det H\\det P_h(\\eta)}}{{\\det L_1(\\eta)\\det L_0(\\eta)}},
$$

其中 c₀≠0 与 η 无关。相应绕数是直接传输根数减去两套源极点数。完整假设和证明见 [离散参考理论](../04_discrete_reference_theory.md)。它是固定离散的代数结论，不是连续 Maxwell 谱定理。

## 3. 源问题结构核验通过

对两层网格、δ=0 和 0.1 的材料模型 N=16(1+δη)I，在 η=1.7+0.2i 处验证了线性、散度投影、复方向解析导数及完整残差界。

最大复线性叠加缺陷为 {maxlin:.3e}。所有预注册的投影和导数阈值通过，已知大小的扰动均被完整残差界覆盖。β 是该点的浮点估计，不能当作全域下界。

![解析导数验证](derivative_check.svg)

## 4. 完整边界源集合对低维压缩提出了较高要求

POD 训练使用三个谱点及完整 288 维边界输入，测试使用另外三个谱点。下表是测试点中最坏的源算子相对误差和点态边界扰动。

| 总维数 | 复 POD 源误差 | 实值原/对偶 POD 源误差 | 复 POD 最大 ρ_point | 实值原/对偶最大 ρ_point |
|---|---|---|---|---|
{chr(10).join(pod_table)}

总维数包含 288 个保留的边界自由度。使用 256 个内部向量时，总维数为 544，约占全阶 604 的 90.1%，精度已较好但压缩有限。完整散度约束空间维数为 577，复现全阶源解到约 10⁻¹⁴，是实现对照，不是学习成果。

这些数据没有证明所有低维空间都无法达到更好结果。它们说明当前平均快照 POD 目标在完整边界源集合上的压缩收益有限，后续神经方法必须与该真实基线公平比较。

![POD 精度与互易性比较](pod_comparison.svg)

## 5. 新增可明确证明的结构，互易性

本模型的源矩阵是复对称的，L_jᵀ=L_j。实值空间基、或更一般的共轭封闭空间，可以保留白化边界矩阵的复对称性。

复 POD 对照的最大互易性缺陷为 {maxrec_complex:.3e}，实值原/对偶空间为 {maxrec_real:.3e}。相同内部维数下的源精度改善有限，部分设置略差，因此当前只支持结构保持优势，不支持显著降低维数的结论。

已给出 RCP1–RCP3 的完整条件与证明。其中对偶误差恒等式为

$$
q^*HC(u-u_r)=(z-z_r)^*(JHg-Lu_r),\\qquad L^*z=C^*Hq.
$$

它提供下一阶段损失设计的依据，建议同时学习原问题和对偶问题，并关注边界输出误差。完整证明见 [互易性与对偶误差](../06_reciprocity_and_dual_error.md)。

## 6. 首轮研究后调整的神经方案

采用实值空间基 φ_j(x;μ)，复数系数由 Maxwell 求解层给出。FiLM 只依赖固定材料参数 μ，在一次谱搜索中保持基不依赖 η。任务型神经元先在内部空间使用，完整边界提升保留。

第一组神经实验应在同一网格、相同总维数、同样训练数据与预算下，比较普通平滑 MLP、手工字典和任务型神经元。先验证互易性、完整源残差及边界输出，再接入区域特征值搜索。

本阶段不据此宣称整体加速、完整轮廓认证或连续谱收敛。E030、E040 及后续阶段尚未执行。

## 7. 每次实验的原始报告

| 运行 | 内容 | 报告 |
|---|---|---|
| {paths[0].name} | 独立装配、直接谱、极点、轮廓诊断 | [报告]({link_run(paths[0])}) |
| {paths[1].name} | 投影、线性、导数、残差界 | [报告]({link_run(paths[1])}) |
| {paths[2].name} | 首次复 POD 基线 | [报告]({link_run(paths[2])}) |
| {paths[3].name} | 实值原/对偶 POD 与互易性 | [报告]({link_run(paths[3])}) |
| {paths[4].name} | 带同一互易性指标的复 POD 对照 | [报告]({link_run(paths[4])}) |

每次运行都有预注册、完整公式与证明附件、配置、代码快照、网格哈希、日志、原始指标、状态及输出哈希。五次运行的理论和输出清单均通过哈希复核。低维误差过大及粗轮廓计数不正确均已保留。

## 8. 复现

在项目根目录，使用 requirements-reference.txt 中的依赖。下面命令创建新 run_id，避免覆盖历史。

~~~sh
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_reference_audit.py --run-id E000-replay-001
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_structure_checks.py --run-id E010-replay-001
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_pod_baseline.py --run-id E020-replay-real-001 --basis-mode real_primal_dual
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_pod_baseline.py --run-id E020-replay-complex-001 --basis-mode complex
python scripts/build_stage1_report.py
~~~

报告生成命令读取本阶段固定的五个原始运行。若需分析新 replay 编号，应另存新的汇总脚本配置。每次原始运行的代码也保存在 artifacts/code_snapshot；精确历史回放应使用对应快照及配置。

本报告图形由 scripts/build_stage1_report.py 根据归档 CSV 生成。POD 图的数据副本为 pod_comparison.csv，导数图直接读取 E010 的 derivative_errors.csv，绘图未进行筛选性删除。
"""
    (OUT/"stage1_report.md").write_text(report)
    (OUT/"validation.json").write_text(json.dumps({"runs":checks,
       "plot_data":"pod_comparison.csv","report_generator_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
       ensure_ascii=False,indent=2)+"\n")
    print("Created",OUT/"stage1_report.md")


if __name__=="__main__":
    main()
