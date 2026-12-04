"""Generate E049 summaries from frozen data, without creating new candidates."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv, hashlib, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_missing_directions_20261205"
RUN=ROOT/"research/experiments/E049_missing_test_directions/runs/E049-20261205-001"
LABELS={"local_o25":"重叠局部", "balanced_o25_c0":"重叠＋20维粗修正", "balanced_o25_c1":"重叠＋122维粗修正"}
ENGLISH={"local_o25":"Overlap local", "balanced_o25_c0":"Overlap + coarse 20", "balanced_o25_c1":"Overlap + coarse 122"}
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
def pct(x):return "未完整匹配" if x is None else f"{100*x:.4f}%"
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))


def main():
    assert read(RUN/"status.json")["state"]=="completed"
    summary=read(RUN/"metrics/summary.json");cfg=read(RUN/"config.json");cases=summary["cases"]
    lookup={(c["source"],c["requested_added"]):c for c in cases};checks=rows(RUN/"metrics/test_checks.csv")
    (OUT/"figures").mkdir(exist_ok=True);(OUT/"reports").mkdir(exist_ok=True)
    (OUT/"all_cases.csv").write_bytes((RUN/"metrics/cases.csv").read_bytes())
    detail="| 起点 | 请求/实际补充 | 中间维数 | 最大η误差 | 双场空间误差 | 匹配/额外根 | 达标 |\n| --- | ---: | ---: | ---: | ---: | ---: | --- |\n"
    for c in cases:
        scored=c["status"]=="completed"
        detail+=f"| {LABELS.get(c['source'],'精确教师控制')} | {c['requested_added']}/{c['actual_added']} | {576+c['actual_added']} | {pct(c.get('max_matched_relative_eta_error'))} | {pct(c.get('maximum_field_gap'))} | {str(c['matched_count'])+'/5；'+str(c['extra_prediction_count']) if scored else '秩失败'} | {'是' if c['meets_accuracy'] else '否'} |\n"
    compact="| 补充方向数 | 重叠局部 | ＋20维粗修正 | ＋122维粗修正 |\n| ---: | ---: | ---: | ---: |\n"
    for m in cfg["added_budgets"]:
        cells=[]
        for source in cfg["sources"]:
            c=lookup[source,m];cells.append(pct(c.get("maximum_field_gap"))+(" ✓" if c["meets_accuracy"] else ""))
        compact+=f"| {m} | "+" | ".join(cells)+" |\n"
    first_table="| 局部起点 | 首个已测达标预算 | 最大η误差 | 双场空间误差 | 32个以内是否达标 |\n| --- | ---: | ---: | ---: | --- |\n"
    for source in cfg["sources"]:
        first=summary["first_tested_success_budget"][source]
        c=lookup[source,first] if first is not None else {}
        first_table+=f"| {LABELS[source]} | {first if first is not None else '未达标'} | {pct(c.get('max_matched_relative_eta_error'))} | {pct(c.get('maximum_field_gap'))} | {'是' if first is not None and first<=32 else '否'} |\n"
    small=summary["small_budget_success_cases"]
    conclusion=(f"小预算≤32的候选中有{len(small)}个通过全部门槛，说明本例存在小预算离线修正的潜力。"
                if small else "三个起点在补充不超过32个方向时，都没有通过全部门槛。因此，这套按整个测试空间误差选方向的方法，尚未显示小预算修正的效果。")
    srows=rows(RUN/"metrics/singular_curves.csv")
    fig,axes=plt.subplots(1,2,figsize=(11.5,4.8))
    for source in cfg["sources"]:
        cs=[lookup[source,m] for m in cfg["added_budgets"]]
        for ax,key in zip(axes,("maximum_field_gap","max_matched_relative_eta_error")):
            ys=[100*c[key] if c.get(key) is not None else np.nan for c in cs]
            ax.plot(range(len(cs)),ys,"o-",label=ENGLISH[source])
    for ax,threshold,label in zip(axes,(1.,.1),("Joint H(curl) subspace gap (%)","Maximum matched eta error (%)")):
        ax.axhline(threshold,color="black",ls="--",label=f"{threshold:g}% target");ax.set_yscale("log")
        ax.set_xticks(range(len(cfg["added_budgets"])),cfg["added_budgets"]);ax.set_xlabel("Added directions m (listed budgets)")
        ax.set_ylabel(label);ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle("Offline exact-teacher enrichment; electric-field coefficients remain 576")
    fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/accuracy.{ext}",dpi=170)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.8))
    for source in cfg["sources"]:
        rs=[r for r in srows if r["source"]==source and r["structural_zero"]=="False"]
        ax.semilogy([int(r["index"]) for r in rs],[max(float(r["singular_value"]),1e-17) for r in rs],label=ENGLISH[source])
    ax.axvline(32,color="black",ls="--",label="Frozen small budget: 32")
    ax.set_xlabel("Missing-direction index (at most 290)");ax.set_ylabel("Singular value of missing test-space component")
    ax.set_title("All three local starting spaces; spectral tail is a global space metric")
    ax.grid(alpha=.2);ax.legend(fontsize=8);fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/singular_values.{ext}",dpi=170)
    plt.close(fig)
    text="""# 这一轮：补多少个方向，才能修复局部测试空间

E049完成1次运行、25个冻结案例，累计116次实际运行。原115次运行不变，没有新网络训练。电场始终使用原576个未知系数，这次只补充检查方程的方向。

"""+conclusion+"\n\n"+first_table+r"""

这里的“首个”只针对0、4、8、16、32、64、128、290这一组预算，不是所有整数中的数学最小值。通过要求仍为η误差≤0.1%、双场空间误差≤1%、5个参考根全部匹配且无额外根。

## 这次究竟怎样补方向

我们拿上一轮已经保存的全局精确测试空间，检查每种局部空间漏掉了哪些方向。用奇异值分解给这些遗漏排序，依次补上4、8、16等数量的方向，再把精确教师投影到增广空间，生成576列测试基。

这一步使用了完整问题的精确测试教师。因此，它测的是“这种修正可能做到什么”，尚不能说明新问题上网络能够便宜地生成这些方向。没有用精确特征场选方向，但使用精确伴随测试教师同样具有全局计算成本。

## 双电场结果随预算怎样变化

"""+compact+r"""

表内为最大联合H(curl)根簇空间距离；✓表示该案例同时通过所有谱、场和根数门槛。没有✓不一定只因场误差，完整25案例表另有η误差、漏根和额外根。未完整匹配的场误差留空，不能拿部分匹配代替整簇。

本轮122维粗修正起点补32个方向时，场空间距离为1.1057%，接近但仍超过1%的目标；补64个反而变为1.2450%，直到本次列表中的128才达标。20维粗修正起点则在64时达标：η误差0.07126%、场距离0.9357%，五根无额外根。普通重叠起点只在290上限对照达标。这里完整列出非单调现象，不能把曲线只截取为持续改善的一段。

![预算与场、谱误差](figures/accuracy.png)

所有误差相对同一细网格有限元参考，不是连续精确解误差。空间距离衡量整组电场模式的偏离，不是逐点或幅值相对误差。补0个方向复现E048各局部结果，补齐遗漏方向复现约0.7954%的精确测试参考；这两个控制均通过。

## 从数学上能说到哪一步

若P是局部测试正交基，P_*是精确测试正交基，遗漏矩阵为

$$\Delta=(I-PP^*)P_*.$$

它的奇异值s₁≥s₂≥…描述遗漏程度。补充前m个方向后，精确测试空间到增广空间的最小投影距离是s_{m+1}。若投影后的教师仍满列秩，最终576列测试空间也具有同样距离。完整假设与证明在报告中的U1-O/P，不是仅凭数值曲线得出的结论。

![遗漏方向奇异值](figures/singular_values.png)

这套方向选择优化的是整个精确测试空间的距离，并没有直接优化搜索区域内五个根和两个电场。因此，空间距离减小不保证η和场误差单调，也不保证没有额外根；这些指标在每个预算都单独计算。不能把本次某些预算的失败解释为所有神经或局部方法都不可行。

例如20维粗修正加64个方向时，与整个精确测试空间的距离仍有52.80%，双场距离却已是0.9357%。这是两个不同空间的指标，不相互矛盾：最终关心的是目标五根和两个电场，逼近全部576列精确测试空间可能施加了更强的要求。这个观察支持下一步试验按目标谱区加权选方向，但尚未证明该方法有效。

## 计算量和下一阶段

中间工作空间是576+m维，最终求谱仍为576阶。上限290对应最多866维工作空间，不能称为“小修正”。精确教师来自此前920阶稀疏求解，本轮没有把读取教师的耗时当成从零生成它的成本。

每个候选的构造/QR重复3次，分解、诊断、装配、求谱、两场验证另列。当前阶段时间保留在完整数据表；该计时以复用教师、局部起点和试探基为条件，没有部署加速结论。

下一项安排见[后续研究决策](next_step.md)。仍在U1参考方法阶段；U2选组、U3训练、新几何和跨网格验证未开始。

## 原件、完整证明与复现

- [完整技术报告：25个案例、费用、全部公式和证明](reports/E049_report_r1.md)
- [所有案例数据](all_cases.csv)、[摘要](summary.json)
- [独立复核](validation.json)、[来源与哈希](postprocess_provenance.json)、[汇总文件哈希](manifest.sha256)
- [冻结运行原件](../../experiments/E049_missing_test_directions/runs/E049-20261205-001/)
"""
    (OUT/"README.md").write_text(text)
    status=read(RUN/"status.json");prov=read(RUN/"provenance.json");zone=timezone(timedelta(hours=8))
    begin,end=[datetime.fromisoformat(status[k]).astimezone(zone).isoformat() for k in ("started_at_utc","ended_at_utc")]
    pre="../../../experiments/E049_missing_test_directions/runs/E049-20261205-001"
    report=f"""# E049完整技术报告，整理版r1

原运行保持不变。本报告将冻结记录、全部结果与完整证明整理在一个文件内。
状态completed；结论{summary['outcome']}。北京时间{begin}至{end}。
基线提交{prov['code_commit']}加实际源码快照；可见CPU {prov['cpu_count']}个，BLAS/OMP/MKL单线程，float64/complex128，峰值内存{prov['peak_rss_kib']} KiB。
依赖版本{json.dumps(prov['dependencies'],ensure_ascii=False)}。

[配置]({pre}/config.json)、[完整来源]({pre}/provenance.json)、[代码与理论快照]({pre}/snapshot_manifest.json)、[输出清单]({pre}/output_manifest.json)。
输出清单SHA-256：{sha(RUN/'output_manifest.json')}；原报告SHA-256：{sha(RUN/'report.md')}。

## 冻结正文与执行记录

"""+(RUN/"report.md").read_text()+"\n\n## 全部案例\n\n"+detail
    report+="\n## 分项阶段费用\n\n单位为秒；所有教师与原局部构造成本只引用历史，不称完整新实例费用。\n\n| 案例 | 分解 | 构造/QR中位数 | 测试诊断 | 装配 | 求谱 | 场验证 | 复用教师后的阶段合计 |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n"
    for c in cases:
        if c["status"]=="completed":
            report+="| "+c["case_id"]+" | "+" | ".join(f"{c[k]:.4f}" for k in ("decomposition_seconds","test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","validation_seconds","measured_reused_teacher_stage_seconds"))+" |\n"
    report+=f"\n公共读取/坐标构造{summary['common_load_seconds']:.6f}秒，公共参考检查{summary['reference_checks_seconds']:.6f}秒，已计入各阶段合计；总工作计时{summary['total_seconds']:.6f}秒包含全部候选、重复与运行内写盘。原始教师成本详细来源保存在[summary.json]({pre}/metrics/summary.json)的reused_teacher_costs；实际全部数据位于[metrics]({pre}/metrics)与[artifacts]({pre}/artifacts)。\n"
    report+="\n## 解释与适用边界\n\n"+conclusion+"\n精确测试参与所有增广，只允许离线潜力结论。实际方程始终求576个场系数；未以完整场恢复代替降阶场。每场/联合根簇、相位和完整弱残差均保存；只在已知立方体和固定材料上评分。\n"
    report+="\n## 全部理论原文与证明\n\n以下标准条件式证明不等于创新性声明；连续谱、全轮廓、新实例生成和整体加速仍待研究。U0-C旧排版漏加号按20号附件校勘，旧原件保持冻结。\n"
    for name in ("22_u1_missing_test_directions.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md","18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"):
        report+=f"\n原件{name}，SHA-256 {sha(RUN/'theory_snapshot'/name)}。\n\n"+(RUN/"theory_snapshot"/name).read_text()
    report=report.replace("](theory_snapshot/",f"]({pre}/theory_snapshot/")
    (OUT/"reports/E049_report_r1.md").write_text(report)
    dump(OUT/"summary.json",dict(new_runs=1,cumulative_runs=116,candidate_count=25,new_training=False,
         small_budget_success_cases=small,first_tested_success_budget=summary["first_tested_success_budget"],
         uses_exact_global_test_teacher=True,U2_started=False,U3_started=False,outcome=summary["outcome"]))
    dump(OUT/"postprocess_provenance.json",dict(script="scripts/build_u1_missing_directions_report.py",script_sha256=sha(__file__),
         source_run_manifest_sha256=sha(RUN/"output_manifest.json"),type="frozen-output reporting only; no additional candidate or training",
         figures={"accuracy":"metrics/cases.csv; field and eta errors times 100; x positions are listed categorical budgets",
                  "singular_values":"metrics/singular_curves.csv; all 290 potentially nonzero singular values per starting space"}))
    print("Built E049 complete report, 25-case table and two PNG/SVG figures.")


if __name__=="__main__":main()
