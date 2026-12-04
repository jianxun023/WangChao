"""Build E046/E047 reports from immutable outputs, without new PDE solves."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import ast,csv,json,hashlib
import numpy as np
import scipy.linalg as la
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_projection_20261204"
RUNS={eid:ROOT/f"research/experiments/{eid}_{folder}/runs/{eid}-20261204-001"
      for eid,folder in (("E046","projection_diagnostic"),("E047","matched_source_data"))}


def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
def csv_write(p,rs):
    with Path(p).open("w",newline="") as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def pct(v):return "未完整匹配" if v is None else f"{100*v:.4f}%"


def mode_overlap():
    run=RUNS["E046"]
    with np.load(run/"artifacts/coordinate_system.npz") as f:reference=f["reference_coordinates"]
    with np.load(run/"artifacts/block_refined.npz") as f:pred=f["target_coordinates"]
    rs=[]
    for group in rows(run/"metrics/refinement_groups.csv"):
        ids=ast.literal_eval(group["indices"]);P=la.qr(pred[:,ids],mode="economic")[0]
        for cid,indices in enumerate(([0],[1,2],[3,4])):
            Q=la.qr(reference[:,indices],mode="economic")[0];sv=la.svdvals(Q.conj().T@P)
            rs.append(dict(predicted_group=int(group["group_id"]),predicted_indices=group["indices"],
                           center_real=float(group["center_real"]),reference_cluster=cid,
                           maximum_overlap=float(sv[0]),minimum_overlap=float(sv[-1]),
                           overlap_fro_squared=float(np.sum(sv**2))))
    csv_write(OUT/"refinement_mode_overlap.csv",rs)
    return rs


def main():
    OUT.mkdir(exist_ok=True);(OUT/"figures").mkdir(exist_ok=True);(OUT/"reports").mkdir(exist_ok=True)
    summaries={k:read(v/"metrics/summary.json") for k,v in RUNS.items()}
    cases=[]
    for eid,summary in summaries.items():
        for r in summary["cases"]:
            cases.append({"experiment":eid,**{k:r[k] for k in ("case_id","final_dofs","q","matched_count",
                         "missed_reference_count","extra_prediction_count","max_matched_relative_eta_error",
                         "maximum_best_field_gap","maximum_field_gap","maximum_full_dual_residual","meets_accuracy")}})
    csv_write(OUT/"all_cases.csv",cases);overlaps=mode_overlap()
    r=summaries["E046"]["cases"]; labels=["Galerkin","Residual\nrefinement","Inverse test\n1.8","Inverse test\n1.8+0.08i","Inverse test\n1.8+0.25i"]
    fig,axes=plt.subplots(1,2,figsize=(11,4.5))
    x=np.arange(len(r));axes[0].bar(x,[100*c["maximum_field_gap"] for c in r])
    axes[0].axhline(1,color="black",ls="--",label="1% target");axes[0].set_yscale("log")
    axes[0].set_ylabel("Maximum joint H(curl) gap (%)");axes[0].legend(fontsize=8)
    axes[1].bar(x,[c["extra_prediction_count"] for c in r]);axes[1].set_ylabel("Extra roots in the search rectangle")
    axes[1].set_yticks(range(5))
    for ax in axes:ax.set_xticks(x,labels,fontsize=8);ax.grid(axis="y",alpha=.25)
    fig.suptitle("The same 576-dimensional trial space, five fixed extraction methods")
    fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/same_space.{ext}",dpi=170)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.2,4.4))
    for arm,label in (("independent","Independent responses"),("coupled","Coupled responses")):
        rs=[x for x in summaries["E047"]["cases"] if x["arm"]==arm]
        ax.plot([x["q"] for x in rs],[100*x["maximum_best_field_gap"] for x in rs],"o-",label=label)
    ax.axhline(1,color="black",ls="--",label="1% target");ax.set_yscale("log")
    ax.set_xlabel("Common trace modes q");ax.set_ylabel("Best possible joint field gap (%)")
    ax.set_title("Same five frequencies and 32 boundary excitations")
    ax.legend();ax.grid(alpha=.25);fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/matched_sources.{ext}",dpi=170)
    plt.close(fig)
    table="\n".join(f'| {label} | {pct(c["max_matched_relative_eta_error"])} | {pct(c["maximum_field_gap"])} | {c["extra_prediction_count"]} |'
                    for label,c in zip(("原Galerkin投影","同根最小残差场提取","固定逆测试，ζ=1.8","固定逆测试，ζ=1.8+0.08i","固定逆测试，ζ=1.8+0.25i"),r))
    independent=next(x for x in summaries["E047"]["cases"] if x["case_id"]=="independent_q64")
    coupled=next(x for x in summaries["E047"]["cases"] if x["case_id"]=="coupled_q64")
    text="""# 这一轮：基空间不变，换一种检查方程的方式，结果明显改善

已完成E046和E047两次运行，14个冻结案例，累计114次实际运行；没有新神经训练。原112次运行和上一轮报告保持原样。

最重要的结果是：同一个576维试探空间，原来的投影方式得到约7.49%的双场空间误差和4个额外根；三个预设的逆移位测试空间都将场误差降到约0.795%，五根全部恢复，没有额外根。因此，当前这个空间已经有希望；下一步应研究如何便宜地构造合适的测试空间。

## 先把“试探基”和“测试基”说清楚

试探基决定用哪些方向组合电场，所以决定了多少个待求系数。测试基决定用哪些方向检查Maxwell方程，从而形成求这组系数的小矩阵。之前两者使用同一个空间。这一轮保留试探基和576个系数，只改变测试方式；电场仍在原576维空间里恢复，没有把补空间修正后的全阶场当成降阶结果。

## 同一空间的五个实际结果

| 方法 | 最大η误差 | 最大双场空间误差 | 额外根 |
| --- | ---: | ---: | ---: |
"""+table+r"""

η=k²；误差相对同一细网格有限元参考。双场指标是H(curl)根簇子空间的最大主角正弦，不是逐点或幅值相对误差。三个逆测试移位全部在运行前固定，未只报最优一个。

![相同试探空间下的五个对照](figures/same_space.png)

精确测试空间参考由866阶约束系统的伴随逆作用于576列试探基得到。这需要完整参考求解，而且本实现的三个测试方案求谱分别约3.35—3.62秒，原Galerkin约1.19秒；测试构造还分别约0.96—1.24秒。当前不能宣称整体加速。这些费用不含复用历史候选/教师的原生成成本；其来源和历史成本档案已保留。

## 为什么不能只把残差降下来

同根最小残差提取没有改变原来的9个预测根。虽然最大完整弱残差从约2.50降到约0.0645，最难双根簇的空间距离却接近1，未通过场精度目标。这是本次冻结方法的负结果，不能删去。

原因诊断应区分目标模态和其他可能的小残差方向。本轮附加后处理计算参考簇与重提取空间的重叠，见[模式重叠表](refinement_mode_overlap.csv)。该表只辅助解释，不用于选基或删根，也不证明唯一机制。残差极小不自动保证选中了所需的整个根簇。

具体地，中心约1.45919的重提取二维空间，与1.43249单根空间的重叠余弦为0.999932；与预期二维簇的最小重叠余弦却只有0.008546。这说明该次提取偏向了另一模态的方向。[后处理定义与证明](postprocess_metrics.md)说明这些量的含义，以及不同簇的投影能量不能直接当作概率相加。

## 舍弃方向的影响有没有被看见

我们将866维约束空间分成保留的576维和舍弃的290维。完整消元的小矩阵为

$$\mathcal S(\eta)=F_{11}(\eta)-F_{12}(\eta)F_{22}(\eta)^{-1}F_{21}(\eta).$$

普通投影只使用F₁₁，后面这一项描述舍弃方向对保留方向的影响。在已检查的15个节点上，补空间块可逆，分块残差/行列式恒等式通过数值核对。三个参考簇中心的精确Schur最小奇异值约为10⁻¹⁴；四个额外根处它并不接近同样的零值。

这与投影后产生错误根的现象相符。但精确补空间逆是昂贵诊断，不是新的廉价降阶算法；15个点也不是全轮廓认证。

## 数据对照补上了什么证据

E047固定同样的五个频率、同样32个边界激励和同样内部基，再比较独立源与耦合源生成的边界模式。在q=64时，独立源空间的最佳场表示距离为REPLACE_INDEP，耦合源为REPLACE_COUPLED。这支持继续采用耦合响应生成当前任务的边界候选。

![相同输入配方下的最佳表示距离](figures/matched_sources.png)

不过，两组仍具有不同的源方程和响应协方差，独立源有640个实数据列，耦合源有320列；每个场的权重已经匹配，不能说信息量和计算预算完全相同。E047沿用原Galerkin以单独观察数据因素，8个压缩边界案例仍没有整体达标；q=64独立源只匹配2/5个参考根、另有3个额外根，耦合源匹配5/5但仍有4个额外根。数据配方和投影方式必须一起研究，不能只优化一个指标。

## 对研究方案的实际影响

主线可以更具体：从耦合物理响应中构造两场试探基，同时研究局部或可学习的测试基，让小系统可靠地检查Maxwell方程。Petrov–Galerkin、逆移位和残差最小化都已有标准理论，本轮不把这些名字或其简单组合称为原创。

下一步仍在U1，先验证测试基的廉价近似是否保持这次的精度，再进入候选组选择和训练。[下一项工作的数学目标](next_step.md)给出伴随残差如何控制测试矩阵误差的完整条件式推导；下一实验参数尚未冻结，未执行训练。

没有完成新几何/材料、跨网格维数规律或连续谱验证。576维只代表小系统未知量；当前测试构造仍使用866维参考计算，不把两者混为全流程成本。

## 文档、原始数据与复现

- [E046完整整理报告及全部证明](reports/E046_report_r1.md)
- [E047完整整理报告及全部证明](reports/E047_report_r1.md)
- [14个案例的统一数据表](all_cases.csv)
- [完整性与独立数值复核](validation.json)
- [后处理来源与哈希](postprocess_provenance.json)
- [本汇总目录的文件哈希](manifest.sha256)

每份运行保存配置、理论/源码快照、输入哈希、全部谱和场、负结果、逐项耗时与日志。新增的整理报告不覆盖运行原件。
"""
    text=text.replace("REPLACE_INDEP",pct(independent["maximum_best_field_gap"])).replace("REPLACE_COUPLED",pct(coupled["maximum_best_field_gap"]))
    (OUT/"README.md").write_text(text)
    proof_names={"E046":["18_u1_projection_stability.md","20_u1_field_metrics.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","17_u1_trace_data_diagnostic.md","04_discrete_reference_theory.md"],
                 "E047":["19_u1_matched_source_data.md","20_u1_field_metrics.md","18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","17_u1_trace_data_diagnostic.md","04_discrete_reference_theory.md"]}
    for eid,run in RUNS.items():
        prefix="../../../"+str(run.relative_to(ROOT/"research"));status=read(run/"status.json");provenance=read(run/"provenance.json")
        begin=datetime.fromisoformat(status["started_at_utc"]).astimezone(timezone(timedelta(hours=8))).isoformat()
        end=datetime.fromisoformat(status["ended_at_utc"]).astimezone(timezone(timedelta(hours=8))).isoformat()
        report=f"""# {eid}完整报告，整理版r1

本次整理把运行模板、结果表及全部依赖证明放入一个文件。原运行保持不变。
实际状态completed；outcome={summaries[eid]['outcome']}。
北京时间{begin}至{end}；基线提交{provenance['code_commit']}，加逐字源码快照。
{provenance['cpu_count']}个可见CPU，BLAS/OMP/MKL单线程，float64/complex128，峰值内存{provenance['peak_rss_kib']} KiB。
依赖：{json.dumps(provenance['dependencies'],ensure_ascii=False)}。

[配置]({prefix}/config.json)、[完整来源]({prefix}/provenance.json)、
[状态]({prefix}/status.json)、[代码和理论哈希]({prefix}/snapshot_manifest.json)、
[全部原始输出哈希]({prefix}/output_manifest.json)。
原输出清单SHA-256：{sha(run/'output_manifest.json')}。
原报告SHA-256：{sha(run/'report.md')}。

## 冻结报告正文与实际执行记录

"""+(run/"report.md").read_text()
        report+="\n\n## 本次所有案例\n\n| 案例 | 维数 | 最大η误差 | 双场距离 | 匹配数 | 额外根 |\n| --- | ---: | ---: | ---: | ---: | ---: |\n"
        for c in summaries[eid]["cases"]:
            report+=f'| {c["case_id"]} | {c["final_dofs"]} | {pct(c["max_matched_relative_eta_error"])} | {pct(c["maximum_field_gap"])} | {c["matched_count"]}/5 | {c["extra_prediction_count"]} |\n'
        report+=f"\n总运行时间{summaries[eid]['total_seconds']:.6f}秒。完整逐案数据在[metrics]({prefix}/metrics)与[artifacts]({prefix}/artifacts)。\n"
        report+="\n[本轮解释](../README.md)区分精度改善与昂贵参考成本。仍在U1，不将本轮结果称为已完成神经学习或整体加速。\n"
        report+="\n## 完整理论原件\n"
        for name in proof_names[eid]:
            report+=f"\n原件{name}，SHA-256 {sha(run/'theory_snapshot'/name)}。\n\n"+(run/"theory_snapshot"/name).read_text()
        # Original relative theory links must resolve to the immutable run snapshot.
        report=report.replace("](theory_snapshot/",f"]({prefix}/theory_snapshot/")
        (OUT/f"reports/{eid}_report_r1.md").write_text(report)
    (OUT/"postprocess_metrics.md").write_text("""# 模式重叠后处理

只读取E046保存的866维物理正交坐标，没有新PDE求解。对每个已冻结预测分组的场作QR得P，对各个参考簇作QR得Q，计算Q*P的奇异值和Frobenius范数平方。前者是两个空间主角的余弦，后者等于参考空间对P各列的投影能量之和，因为||Q*P||F²=tr(P*QQ*P)。不同参考簇在非自伴问题中不必正交，所以这些投影能量不能相加后解释为概率。

此后处理只解释负结果，不改变根、基、匹配规则或实验通过条件。数据来源、脚本与原运行清单哈希见postprocess_provenance.json。
""")
    dump(OUT/"postprocess_provenance.json",dict(script="scripts/build_u1_projection_report.py",script_sha256=sha(__file__),
         source_run_manifests={eid:sha(run/"output_manifest.json") for eid,run in RUNS.items()},
         type="saved-output postprocessing only; no new PDE or training",overlap_formula="singular values of Q_reference^* P_predicted in physical orthonormal coordinates"))
    dump(OUT/"summary.json",dict(new_runs=2,cumulative_runs=114,new_training=False,case_count=14,
         E046_outcome=summaries["E046"]["outcome"],E047_outcome=summaries["E047"]["outcome"],
         accurate_global_reference_test_cases=summaries["E046"]["accuracy_success_cases"],
         stage="U1: inexpensive test-space approximation remains",U2_started=False,U3_started=False))
    print("Built two complete reports, 14-case table and two figures in PNG/SVG.")


if __name__=="__main__":main()
