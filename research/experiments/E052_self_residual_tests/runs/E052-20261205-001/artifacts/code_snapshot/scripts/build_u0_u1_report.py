"""Postprocess existing E043--E045 outputs; no new PDE solve or training."""
from datetime import datetime,timezone,timedelta
from pathlib import Path
import csv,json,hashlib
import numpy as np
import scipy.linalg as la
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u0_20261204"
RUNS={
 "E043":ROOT/"research/experiments/E043_root_sensitivity/runs/E043-20261204-001",
 "E044":ROOT/"research/experiments/E044_local_space_pilot/runs/E044-20261204-001",
 "E045":ROOT/"research/experiments/E045_trace_data_diagnostic/runs/E045-20261204-001",
}


def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def csv_rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def write_csv(p,rows):
    with Path(p).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n")
def pct(x):return "未匹配完整" if x is None else f"{100*x:.4f}%"


def field_postprocess():
    """Complete per-field and common-phase diagnostics from saved fields only."""
    data_path=ROOT/"research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
    ref_path=ROOT/"research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz"
    with np.load(data_path) as f:M=f["M"];G=f["K"]+f["M"]
    with np.load(ref_path) as f:reference=f["target_fields"]
    R=la.cholesky(G);clusters=[[0],[1,2],[3,4]];rows=[]
    for eid in ("E044","E045"):
        run=RUNS[eid]
        for case in read(run/"metrics/summary.json")["cases"]:
            name=case["case_id"]
            with np.load(run/f"artifacts/{name}.npz") as f:predicted=f["target_fields"]
            mapping={int(r["reference_index"]):int(r["predicted_index"])
                     for r in csv_rows(run/f"metrics/{name}_root_matching.csv")}
            for cid,indices in enumerate(clusters):
                valid=all(i in mapping for i in indices)
                common_phase=None
                if valid and len(indices)==1:
                    a=reference[indices[0]].copy();b=predicted[mapping[indices[0]]].copy()
                    a/=np.sqrt(sum(np.vdot(x,M@x).real for x in a))
                    b/=np.sqrt(sum(np.vdot(x,M@x).real for x in b))
                    inner=sum(np.vdot(y,G@x) for x,y in zip(a,b))
                    phase=inner/abs(inner) if abs(inner)>1e-30 else 1.
                    numerator=sum(np.vdot(x-phase*y,G@(x-phase*y)).real for x,y in zip(a,b))
                    denominator=sum(np.vdot(x,G@x).real for x in a)
                    common_phase=float(np.sqrt(max(numerator,0)/denominator))
                for field in (0,1):
                    gap=None
                    if valid:
                        qa=la.qr(R@reference[indices,field,:].T,mode="economic")[0]
                        qb=la.qr(R@predicted[[mapping[i] for i in indices],field,:].T,mode="economic")[0]
                        gap=float(la.svdvals(qa-qb@(qb.conj().T@qa))[0])
                    rows.append(dict(experiment=eid,case_id=name,cluster_id=cid,field="E1" if field==0 else "E0",
                                     valid=valid,individual_field_subspace_gap=gap,
                                     single_root_joint_L2_normalized_Hcurl_common_phase_error=common_phase))
    write_csv(OUT/"per_field_postprocess.csv",rows)
    dump(OUT/"postprocess_provenance.json",dict(
        type="postprocessing saved fields; no new numerical experiment",
        script="scripts/build_u0_u1_report.py",script_sha256=sha(__file__),
        reference_sha256=sha(ref_path),data_sha256=sha(data_path),
        source_run_manifests={k:sha(v/"output_manifest.json") for k,v in RUNS.items()},
        metric="per-field Hcurl subspace; simple root uses joint L2 normalization and one shared phase",
        purpose="supplement per-field metrics promised in the frozen protocol; original runs remain unchanged"))
    return rows


def main():
    OUT.mkdir(exist_ok=True);(OUT/"figures").mkdir(exist_ok=True);(OUT/"reports").mkdir(exist_ok=True)
    summaries={k:read(v/"metrics/summary.json") for k,v in RUNS.items()}
    fields=csv_rows(RUNS["E043"]/"metrics/field_error_split.csv")
    aggregate=[]
    arms=["pod","initial","residual","boundary","inverse"]
    for arm in arms:
        for cid in range(3):
            group=[x for x in fields if x["arm"]==arm and int(x["cluster_id"])==cid]
            row=dict(arm=arm,cluster_id=cid,count=len(group))
            for key in ("best_gap","actual_gap","representation_fraction"):
                values=np.asarray([float(x[key]) for x in group])
                row[key+"_mean"]=float(values.mean())
                row[key+"_min"]=float(values.min());row[key+"_max"]=float(values.max())
            aggregate.append(row)
    write_csv(OUT/"u0_arm_cluster.csv",aggregate)
    copies=[]
    for eid in ("E044","E045"):
        for row in summaries[eid]["cases"]:
            copies.append(dict(experiment=eid,case_id=row["case_id"],arm=row["arm"],r=row["final_dofs"],
                p1=row["p1"],p0=row["p0"],q=row["q"],roots=row["root_count"],matched=row["matched_count"],
                extra=row["extra_prediction_count"],max_eta_error=row["max_matched_relative_eta_error"],
                best_joint_field_gap=row["maximum_best_field_gap"],actual_joint_field_gap=row["maximum_field_gap"],
                meets_accuracy=row["meets_accuracy"],compressed_accuracy=row["compressed_accuracy"]))
    write_csv(OUT/"all_space_cases.csv",copies)
    field_postprocess()
    plt.rcParams.update({"font.size":10,"axes.grid":True,"grid.alpha":.2,"svg.fonttype":"none"})
    fig,ax=plt.subplots(figsize=(8,4.2))
    hard=[r for r in aggregate if r["cluster_id"]==1]
    x=np.arange(len(hard));w=.35
    ax.bar(x-w/2,[100*r["best_gap_mean"] for r in hard],w,label="Best representation")
    ax.bar(x+w/2,[100*r["actual_gap_mean"] for r in hard],w,label="Computed eigenspace")
    ax.axhline(1,color="black",ls="--",lw=1,label="1% target")
    ax.set_xticks(x,["POD","Initial","Residual","Boundary","Inverse"])
    ax.set_ylabel("Joint H(curl) subspace gap (%)")
    ax.set_title("Historical spaces: the difficult double root")
    ax.legend(ncol=2,fontsize=8);fig.tight_layout()
    for ext in ("svg","png"):fig.savefig(OUT/f"figures/u0_representation.{ext}",dpi=170)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10.8,4.2))
    s=summaries["E044"]["cases"]
    for arm,label,marker in (("local","Local + compressed trace","o"),
                             ("global_same_dimensions","Global, same dimensions","s"),
                             ("local_full_trace","Local + full trace","^")):
        group=[r for r in s if r["arm"]==arm]
        xs=[r["final_dofs"] for r in group]
        for ax,key in zip(axes,("max_matched_relative_eta_error","maximum_field_gap")):
            ys=[r[key] if r[key] is not None else np.nan for r in group]
            line=ax.plot(xs,ys,marker=marker,label=label,ms=5)[0]
            bad=[r for r in group if r["missed_reference_count"] or r["extra_prediction_count"]]
            ax.scatter([r["final_dofs"] for r in bad],[1.2]*len(bad),marker="x",color=line.get_color())
    for ax,target,ylabel in zip(axes,(1e-3,1e-2),("Maximum matched eta error","Maximum joint field gap")):
        ax.axhline(target,color="black",ls="--",lw=1);ax.set_yscale("log")
        ax.set_xlabel("Final coupled unknowns r");ax.set_ylabel(ylabel)
        ax.set_ylim(1e-5,2)
    axes[0].legend(fontsize=8);fig.suptitle("U1 pilot: crosses at the top mark missing or extra roots")
    fig.tight_layout()
    for ext in ("svg","png"):fig.savefig(OUT/f"figures/u1_capacity.{ext}",dpi=170)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.5,4.3))
    group=[x for x in summaries["E045"]["cases"] if x["arm"]=="coupled_source_trace"]
    ax.plot([r["q"] for r in group],[r["maximum_best_field_gap"] for r in group],"o-",label="Best representation")
    ax.plot([r["q"] for r in group],[r["maximum_field_gap"] for r in group],"s-",label="Computed eigenspace")
    for r in group:ax.annotate(f'+{r["extra_prediction_count"]} extra roots',(r["q"],r["maximum_field_gap"]),xytext=(4,6),textcoords="offset points",fontsize=8)
    ax.axhline(.01,color="black",ls="--",label="1% target")
    ax.set_yscale("log");ax.set_xlabel("Common trace modes q");ax.set_ylabel("Joint H(curl) subspace gap")
    ax.set_title("Coupled-source trace: representation does not ensure spectral accuracy")
    ax.legend(fontsize=8);fig.tight_layout()
    for ext in ("svg","png"):fig.savefig(OUT/f"figures/u1_trace_gap.{ext}",dpi=170)
    plt.close(fig)
    r0=summaries["E043"];r1=summaries["E044"];r2=summaries["E045"]
    all_cases={r["case_id"]:r for r in r1["cases"]+r2["cases"]}
    selected=["local_p16_full_trace","local_p32_full_trace","local_p32_q32",
              "coupled_q64","oracle_p256","oracle_p289"]
    labels={"local_p16_full_trace":"局部内部基，完整边界",
            "local_p32_full_trace":"更多局部内部基，完整边界",
            "local_p32_q32":"相同内部基，局部边界POD",
            "coupled_q64":"相同内部基，耦合源边界POD",
            "oracle_p256":"精确场辅助的理想边界对照",
            "oracle_p289":"完整内部空间＋理想边界"}
    table="\n".join(f'| {labels[k]} | {all_cases[k]["final_dofs"]} | {all_cases[k]["q"]} | {pct(all_cases[k]["max_matched_relative_eta_error"])} | {pct(all_cases[k]["maximum_field_gap"])} | {all_cases[k]["extra_prediction_count"]} |' for k in selected)
    notes="""# 这一轮先弄清楚：问题卡在空间，还是卡在求解？

我们按完整方案先完成了U0，又做了U1的局部空间试验和一次边界数据补充诊断。新增3次实际运行，包含63个历史模型—根簇诊断和33个预设空间案例；累计112次实际运行。这一轮没有训练网络。

最重要的结论是：需要同时解决“基能不能表示电场”和“小系统能不能正确求谱”。现在已经有证据说明两者不能混为一谈。共同压缩边界和内部的可部署候选，尚未同时通过预设验收；因此仍留在U1，不启动U2选组学习或大规模训练。

## 先看最直观的结果

以下均相对同一细网格的有限元参考。单场有604个边自由度，双场共享边界后的完整系统为920阶；先剔除54个内部梯度方向，可得到866阶的结构对照。后者的缩减不是神经方法收益。

| 方案 | 最终未知量 | 公共边界模式 | 最大匹配η误差 | 最大双场子空间距离 | 额外根 |
| --- | ---: | ---: | ---: | ---: | ---: |
"""+table+"""

η=k²，不能把η误差直接当作k误差。双场指标是在H(curl)内积下比较根簇子空间的最大主角正弦，百分数不是逐点电场相对误差。全部未匹配根、其他失败容量和原始数值见[33个案例表](all_space_cases.csv)。

## U0说明了什么

三层网格的直接耦合矩阵与独立共享迹映射逐项一致，积分、旋度—梯度和稀疏/稠密源解交叉检查通过。当前一个单根和两个双重根的数值核维数为1、2、2；解析导数经差分核验。小扰动修正残差的210个可解释相邻阶次约为2，支持公式和实现的一致性，不是全轮廓或连续谱认证。

最难的双重根上，旧21个空间的最佳表示误差约9%—12%。这个数是在空间里选择最佳表示得到的下限，因此只重新求系数不能达到1%目标；改变基空间仍有改善可能。五个残差模型的该簇最佳距离平均约9.929%，实际距离约11.423%。Frobenius误差平方分解中，表示部分平均占约77.39%；该比例与最大主角距离是不同指标。

![旧空间的表示下限与实际误差](figures/u0_representation.png)

图的纵轴是联合H(curl)子空间距离百分数，神经组为五种子均值，POD为一个空间；绘图数据见[u0_arm_cluster.csv](u0_arm_cluster.csv)。

## U1首先排除了哪些误解

使用所有局部约束方向时，8个补丁确实能张成当前网格的全部289维零迹、加权散度约束内部空间。完整局部/全局对照均恢复五个参考根。这说明本次局部拼接在当前网格上具备完整覆盖能力；它仍不是跨网格稳定分解证明。

真正压缩时，局部模式排序和公共边界压缩出现问题。相同的256＋256个内部方向，完整288维边界给出800阶系统并达标；只保留257个局部边界模式时，769阶系统的场距离升至约13.12%。这个对照固定了内部空间，说明这套边界删减会明显损害结果。

![局部空间容量扫描](figures/u1_capacity.png)

图中顶部叉号表示该案例有漏根或额外根；不能因为已匹配的某几个根误差小就算通过。两个完整约束对照未画入容量曲线，原表全部保留。

## 边界数据补充实验得到了什么

我们固定内部空间，改用耦合传输方程的受控响应生成全局边界候选。64个边界模式时，空间的最佳场表示距离约0.795%，已经接近预定目标；实际求出的场距离却约7.493%，并出现4个额外根。五个匹配根的最大η误差虽约0.0296%，仍不能称为求解成功。

![候选空间够好，不代表实际求谱已经可靠](figures/u1_trace_gap.png)

这一现象要求下一步分析投影后的谱稳定性、被舍弃空间与保留空间的耦合，以及根匹配附近的额外模态。当前证据尚不能唯一确定是哪一个因素造成失败。

另外，精确参考场的边界迹加三个粗方向，只需8个边界模式。配合当前256＋256个内部方向时，520阶理想对照达到约0.0219%的η误差和0.7894%的场子空间距离，且没有额外根。这说明针对当前答案的小边界空间确实存在。但它使用了目标精确场，只是上限诊断，不能作为已经实现的学习算法成绩。

耦合源和独立源两组同时存在源方程、采样频率、输入方向数及教师成本差异；本次用来筛选研究方向，不能将差异全部归因于“耦合”一个因素。后续必须匹配这些因素做对照。

## 目前哪些事情还没有完成

本轮没有证明细网格越来越密时保持固定维数，没有验证新几何，没有训练新的神经基或实现可靠选组。当前所有误差相对固定细网格，连续有限元误差尚未包含。当前构造还使用全局提升和正交化，不具备已经验证的大规模局部成本。

800阶通过案例只相对866阶约束对照减少7.62%的系数；不应把这解释成显著降阶。520阶结果属于使用精确场的理想对照。小矩阵求谱耗时、教师和构基成本已单列，本轮不宣称全流程加速。

## 下一步继续做什么

保持在U1，先做补空间及测试空间的诊断：在同一候选空间上比较普通Galerkin投影与有稳定性依据的处理，检查额外根从哪里来，并保持完整细空间残差核验。同时用相同频率、相同载荷数比较独立源和耦合源数据，分离数据覆盖与方程形式的影响。

这些诊断通过后，才冻结U2的组选择协议；再进入U3训练候选生成器。不能用oracle成功代替这个进入条件。

## 证据与复现

- [E043按模板整理的完整报告](reports/E043_report_r1.md)
- [E044按模板整理的完整报告](reports/E044_report_r1.md)
- [E045按模板整理的完整报告](reports/E045_report_r1.md)
- [每个电场及单根共同相位的补充指标](per_field_postprocess.csv)
- [补充指标的公式与证明](postprocess_metrics.md)
- [理论原件的排版校勘](theory_errata.md)
- [后处理来源和原运行哈希](postprocess_provenance.json)
- [完整性与数值复核](validation.json)
- [本汇总文件哈希](manifest.sha256)

每个报告包含完整数学附件、参数、证明、原始运行位置和来源哈希。一次启动曾误用系统Python、在导入torch前退出，未进入数值实验；已在[启动记录](launch_attempts.json)保留，并改用已有虚拟环境，没有修改云配置或安装依赖。
"""
    (OUT/"README.md").write_text(notes)
    # Complete report-template revisions live outside the immutable raw runs.
    proof_names={
        "E043":["15_u0_structure_and_sensitivity.md","04_discrete_reference_theory.md"],
        "E044":["16_u1_local_space_pilot.md","15_u0_structure_and_sensitivity.md","04_discrete_reference_theory.md"],
        "E045":["17_u1_trace_data_diagnostic.md","16_u1_local_space_pilot.md","15_u0_structure_and_sensitivity.md","04_discrete_reference_theory.md"],
    }
    scripts={"E043":"run_u0_diagnostics.py","E044":"run_u1_local_pilot.py","E045":"run_u1_trace_diagnostic.py"}
    for eid,run in RUNS.items():
        status=read(run/"status.json");provenance=read(run/"provenance.json");cfg=read(run/"config.json")
        times={k:datetime.fromisoformat(status[k]).astimezone(timezone(timedelta(hours=8))).isoformat()
               for k in ("started_at_utc","ended_at_utc")}
        rel="../../../"+str(run.relative_to(ROOT/"research"))
        text=f"""# {eid} 完整实验报告，整理版r1

本文件按[实验报告模板](../../../templates/experiment_report.md)补齐统一结构。
它是对已完成运行的整理，不修改原报告、配置、源码快照和输出清单。
模板SHA-256：{sha(ROOT/'research/templates/experiment_report.md')}。
原件中U0-C余项前漏写的加号，已在[校勘记录](../theory_errata.md)说明，
下方原快照保留原字节；正确公式和补充指标全文另附于本报告末尾。

## 0. 身份与版本

| 字段 | 内容 |
| --- | --- |
| 实验/运行 | {eid} / {run.name} |
| 状态/结果 | completed / {summaries[eid]['outcome']} |
| 北京时间开始 | {times['started_at_utc']} |
| 北京时间结束 | {times['ended_at_utc']} |
| 代码基线 | {provenance['code_commit']}，加运行前完整源码快照 |
| 依赖 | {json.dumps(provenance['dependencies'],ensure_ascii=False)} |
| 硬件/线程 | {provenance['cpu_count']}个可见CPU，BLAS/OMP/MKL均1线程 |
| 精度/峰值内存 | float64/complex128；{provenance['peak_rss_kib']} KiB |
| 原输出清单SHA-256 | {sha(run/'output_manifest.json')} |
| 配置SHA-256 | {sha(run/'config.json')} |

原命令、输入/网格哈希、时刻、源码快照与状态见[provenance]({rel}/provenance.json)、
[config]({rel}/config.json)、[snapshot manifest]({rel}/snapshot_manifest.json)、
[output manifest]({rel}/output_manifest.json)。代码基线之后尚未提交的新增源码已逐字节复制，不能只用基线提交复现。

## 1. 问题、主张与反驳条件

本轮阶段为{summaries[eid]['phase']}，目的和冻结反驳条件见下文完整理论原件及原配置。
所有计算属于开发诊断；没有独立材料/几何测试，没有新训练。
E043检查结构、左右核和误差分解；E044检查参考空间压缩；
E045区分边界数据配方及明确使用精确场的oracle。每次运行的全部负结果保留。
资源范围是冻结的网格、模型数、频率/容量矩阵和单线程精度；没有未经记录的大规模搜索。

## 2. 完整数学模型

Ω=(0,1)³，A=2I、N=16I，η=k²，k取主值平方根。

$$2\\operatorname{{curl}}\\operatorname{{curl}}u-16\\eta u=0,\\qquad
\\operatorname{{curl}}\\operatorname{{curl}}v-\\eta v=0,$$
$$ (u-v)\\times n=0,\\qquad
(2\\operatorname{{curl}}u-\\operatorname{{curl}}v)\\times n=0.$$

目标为开矩形(1.2,2.4)+i(-0.6,0.6)。有限元使用测试行/试探列的复线性代数约定。
完整空间、源方程、积分、归一化和可逆性范围均在本文件末尾的冻结原件中。

## 3. 假设及证据

| 假设 | 本次证据 | 不能推出什么 |
| --- | --- | --- |
| 相容边元、正定物理度量 | U0独立装配及本案Gram/梯度检查 | 跨网格稳定常数 |
| 所用源点可解 | 源残差、局部奇异值；独立源上半平面另有直接证明 | 全搜索区无极点 |
| 一次求谱空间固定 | 实际基文件和直接线性矩阵 | 无谱污染 |
| 核/簇条件 | E043数值核及导数矩阵检查 | 连续谱或区间认证 |
| 目标精度 | 固定细网格参考、逐根及逐簇表 | 连续真实场精度 |

## 4. 定理、引理和完整证明

本报告末尾逐字纳入本次实际依赖的理论快照。每份均包含完整假设、
陈述、证明、适用范围和未证内容；它们是标准条件式推导，不作为原创结果。
以下SHA-256指向原快照字节，排版标题另列不改变原件。
"""
        for name in proof_names[eid]:
            text+=f"\n- [{name}]({rel}/theory_snapshot/{name})，SHA-256 {sha(run/'theory_snapshot'/name)}。\n"
        text+=f"""
## 5. 离散方法

单场N=604、边界m=288、完整共享迹双场n=920。零迹梯度约束后是866维。
最终保留r=p₁+p₀+q个独立系数，公共迹只计一次。
主算例用直接矩阵S*F_h(η)S求广义谱。E043另核对原阻抗边界算子。
所有实际构基/空间/范数/损失定义在末尾原件：本轮没有网络训练，
因此新神经元、FiLM、优化器和训练损失不适用。E043只读取旧模型的固定基矩阵。

## 6. 数据、配置与算法

完整冻结配置：[config.json]({rel}/config.json)。
E043读取21个历史空间；E044使用独立源完整边界教师；
E045的耦合源用种子8045的32个输入。oracle单独使用已知目标场，不能算部署方法。
没有通过隐藏的测试场选择在线基。E045数据配方的多因素差异已在结论中说明。

计算命令（需使用新编号，原运行目录不可覆盖）：

~~~bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=src:scripts \\
  /workspace/.venvs/maxwell-neural/bin/python scripts/{scripts[eid]} --run-id NEW_UNIQUE_ID
~~~

本轮直接求有限矩阵广义谱，没有Beyn积分节点、轮廓采样计数或随机残差过滤。

## 7. 指标

eta误差为|eta_r−eta_h|/max(1,|eta_h|)，本目标区域|eta_h|>1，与旧相对公式一致。
场子空间距离为联合H(curl)内积下的根簇最大主角正弦，重根比较整个空间。
最佳表示、实际距离、Frobenius分解、源稳定性、残差和费用完整公式在末尾原件。
每场和单根共同相位指标由保存的场补充后处理，见[补充表](../per_field_postprocess.csv)；
后处理未新增PDE求解或训练。

## 8. 实际结果与证据

运行结果：{summaries[eid]['outcome']}。
总运行时间：{summaries[eid]['total_seconds']:.6f}秒。
全部原始表与数组见[metrics]({rel}/metrics)、[artifacts]({rel}/artifacts)。
数值失败案例与额外根保持原样。
原汇总SHA-256：{sha(run/'metrics/summary.json')}。
用户可读解释与图表见[本轮总结](../README.md)。

## 9. 理论解释与限制

E043数值结果表明当前固定空间存在明显表示误差，但不证明所有神经架构无效。
E044局部空间完整覆盖控制通过，压缩边界的实用候选未达标。
E045耦合数据能给出较好的最佳表示，但实际投影谱仍有额外根；
oracle成功只说明针对已知答案的空间可能存在。
本轮未完成无漏根认证、连续谱收敛、几何泛化或总成本加速，仍留在U1。

## 10. 复现、归档与后续

原运行档案保持不可变。本r1是统一模板和补充每场后处理入口的整理，不改变原结论。
后续先诊断舍弃空间、投影稳定性及源数据配方，不因oracle达标启动大规模训练。
本轮汇总和原运行清单的完整性由validation.json记录。

## 附录：本次完整理论原件
"""
        for name in proof_names[eid]:
            text+="\n\n---\n\n原件："+name+"\n\n"+(run/"theory_snapshot"/name).read_text()
        for name in ("theory_errata.md","postprocess_metrics.md"):
            text+="\n\n---\n\n整理补充："+name+"\n\n"+(OUT/name).read_text()
        (OUT/"reports"/f"{eid}_report_r1.md").write_text(text)
    dump(OUT/"summary.json",dict(date_beijing="2026-12-04",new_actual_runs=3,total_actual_runs=112,
        new_training_runs=0,U0="completed",U1="pilot_and_trace_diagnostic_completed_targets_not_met",
        U2="not_started",U3="not_started",old_model_cluster_cases=63,space_cases=33,
        outcomes={k:v["outcome"] for k,v in summaries.items()},
        source_runs={k:str(v.relative_to(ROOT)) for k,v in RUNS.items()},
        figure_sources={"u0_representation":"u0_arm_cluster.csv","u1_capacity":"all_space_cases.csv, E044",
                        "u1_trace_gap":"all_space_cases.csv, E045 coupled_source_trace"},
        plotting_command="OPENBLAS_NUM_THREADS=1 /workspace/.venvs/maxwell-neural/bin/python scripts/build_u0_u1_report.py",
        scientific_scope="fixed-grid developmental evidence; no neural, generalization or total-speedup claim"))
    print("Built human summary, three complete report revisions, postprocessed fields and six plot files.")


if __name__=="__main__":main()
