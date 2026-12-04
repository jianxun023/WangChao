"""Explain every frozen E052 result, including individual-field limitations."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import csv,hashlib,json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"research/experiments/E052_self_residual_tests/runs/E052-20261205-001"
OUT=ROOT/"research/results/u1_self_residual_20261205"
SOURCES={"local_o25":"重叠局部","balanced_o25_c0":"重叠＋20维粗修正","balanced_o25_c1":"重叠＋122维粗修正"}
METHODS={"initial":"初始方案","field":"预测电场残差","adjoint":"普通伴随残差","exact_sparse":"精确稀疏测试"}
PROOFS=("24_u1_self_residual_correction.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md",
        "18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md")
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def dump(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
def pct(x):return "未完整匹配" if x is None else f"{100*x:.4f}%"


def main():
    assert read(RUN/"status.json")["state"]=="completed"
    s=read(RUN/"metrics/summary.json");cfg=read(RUN/"config.json");cs=s["cases"]
    zone=timezone(timedelta(hours=8))
    seal_local=datetime.fromisoformat(s["generation_sealed_at_utc"]).astimezone(zone).isoformat()
    reference_local=datetime.fromisoformat(s["reference_loaded_at_utc"]).astimezone(zone).isoformat()
    correction_times=[c["measured_cached_pipeline_with_evaluation_seconds"] for c in cs if c["method"] in cfg["arms"] and c["status"]=="completed"]
    exact_time=next(c["measured_cached_pipeline_with_evaluation_seconds"] for c in cs if c["method"]=="exact_sparse")
    gen=RUN/"artifacts/generation";costs=read(gen/"source_costs.json")
    for name in ("figures","reports"):(OUT/name).mkdir(exist_ok=True)
    (OUT/"all_cases.csv").write_bytes((RUN/"metrics/cases.csv").read_bytes())
    (OUT/"individual_representation_bounds.csv").write_bytes((RUN/"metrics/individual_representation_bounds.csv").read_bytes())
    individual={}
    for c in cs:
        rr=rows(RUN/f"metrics/{c['case_id']}_individual_fields.csv") if c["status"]=="completed" else []
        valid=len(rr)==6 and all(r["valid"]=="True" for r in rr)
        individual[c["case_id"]]={f:max(float(r["individual_field_gap"]) for r in rr if r["field"]==f) if valid else None for f in ("E1","E0")}
    with (OUT/"field_error_summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["case_id","joint_gap","E1_gap","E0_gap"]);w.writeheader()
        for c in cs:
            d=individual[c["case_id"]];w.writerow(dict(case_id=c["case_id"],joint_gap=c.get("maximum_field_gap"),E1_gap=d["E1"],E0_gap=d["E0"]))
    passed=s["correction_success_cases"]
    statement=(f"预测电场残差方法有{len(passed['field'])}/9个修正案例通过原联合门槛。"
               if passed["field"] else "预测电场残差方法的9个修正案例均未通过原联合门槛。")
    statement+=f"普通伴随残差对照通过{len(passed['adjoint'])}/9个。没有按结果修改阈值或删去额外根。"
    table="| 起点 | 方法 | 修正方向 | 最大η误差 | 联合场距离 | E₁距离 | E₀距离 | 额外根 | 通过原门槛 |\n| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |\n"
    compact=table;detail=table
    for c in cs:
        d=individual[c["case_id"]]
        line=f"| {SOURCES.get(c['source'],'参考控制')} | {METHODS[c['method']]} | {c['actual_directions']} | {pct(c.get('max_matched_relative_eta_error'))} | {pct(c.get('maximum_field_gap'))} | {pct(d['E1'])} | {pct(d['E0'])} | {c.get('extra_prediction_count','未求谱')} | {'是' if c['meets_accuracy'] else '否'} |\n"
        detail+=line
        if c["method"] in ("initial","exact_sparse") or c["requested_directions"]=="all":compact+=line
    bounds=s["individual_representation_bounds"]
    floor={f:max(r["best_gap"] for r in bounds if r["field"]==f) for f in ("E1","E0")}
    bound_table="| 参考根簇 | E₁最佳空间距离 | E₀最佳空间距离 |\n| --- | ---: | ---: |\n"
    for cid in range(3):
        vals={f:next(r["best_gap"] for r in bounds if r["field"]==f and r["cluster_id"]==cid) for f in ("E1","E0")}
        bound_table+=f"| {cid+1} | {pct(vals['E1'])} | {pct(vals['E0'])} |\n"
    floor_note=("至少一个场的数值表示下限已经高于1%。在这个同网格空间诊断中，单靠更换测试方向不能达到两个场各自都低于1%的更强目标；需要另查或扩大电场试探空间。"
                if max(floor.values())>.01 else "两个场各自的数值表示下限都不超过1%。这只说明分别表示有潜力，并不保证同一组耦合系数能同时达到，也不保证投影求谱能找到它们。")
    checks={r["case_id"]:r for r in rows(gen/"test_checks.csv")}
    residual_table="| 起点 | 方向来源（all） | 修正后/修正前伴随残差 |\n| --- | --- | ---: |\n"
    for c in cs:
        if c["requested_directions"]=="all" and c["status"]=="completed":
            residual_table+=f"| {SOURCES[c['source']]} | {METHODS[c['method']]} | {c['residual_ratio']:.4f} |\n"
    labels={"local_o25":"Overlap local","balanced_o25_c0":"Overlap + coarse 20","balanced_o25_c1":"Overlap + coarse 122"}
    for name in ("field_accuracy","adjoint_residual"):
        fig,axes=plt.subplots(1,3,figsize=(13,4.4),sharey=True)
        for ax,source in zip(axes,cfg["sources"]):
            base=next(c for c in cs if c["source"]==source and c["method"]=="initial")
            for arm,title in (("field","Own predicted fields"),("adjoint","Generic adjoint residual")):
                cc=[base]+[c for c in cs if c["source"]==source and c["method"]==arm and c["status"]=="completed"]
                xx=[c["actual_directions"] for c in cc]
                yy=[(100*c["maximum_field_gap"] if c.get("maximum_field_gap") is not None else float('nan')) if name=="field_accuracy" else (1. if c["method"]=="initial" else c["residual_ratio"]) for c in cc]
                ax.plot(xx,yy,"o-",label=title)
            if name=="field_accuracy":ax.axhline(1,color="black",ls="--",label="1% joint-field target");ax.set_yscale("log")
            ax.set_title(labels[source]);ax.set_xlabel("Actual correction directions");ax.grid(alpha=.2)
        axes[0].set_ylabel("Joint H(curl) subspace gap (%)" if name=="field_accuracy" else "Adjoint residual / initial residual")
        axes[1].legend(fontsize=8);fig.suptitle("One correction using own predictions; field unknowns remain 576")
        fig.tight_layout()
        for ext in ("png","svg"):fig.savefig(OUT/f"figures/{name}.{ext}",dpi=170)
        plt.close(fig)
    text=f"""# 这一轮：让局部方法用自己的计算结果选择修正方向

E052完成1次运行、22个冻结案例，累计118次实际运行；没有训练网络。{statement}

这次在固定立方体、A=2I、N=16I、h=1/4上，先用三个局部方案各算一次，再用它们自己预测的电场残差挑选少量方向，作一次保持移位约束的修正，最后重新求谱。另设普通伴随残差选方向的对照。所有场仍由原576个系数表示。

## 修正前后实际怎样变化

下面列出初始结果及预设all预算，不按事后最优预算挑选；2和4方向的全部结果保存在完整表中。all表示该起点预测场残差的有效方向总数，不是增加到完整空间。

{compact}
原门槛为η误差≤0.1%、联合场空间距离≤1%、五根全部匹配且没有额外根。E₁、E₀单独列出；联合达标不等于两个场分别低于1%。以上均相对同网格有限元参考，不是逐点幅值或连续精确解误差。

![联合电场距离](figures/field_accuracy.png)

## 保证残差下降，能保证电场更准吗

这次的条件式证明保证固定移位处的伴随残差不增，同时保持小矩阵在该移位可逆。它没有保证目标电场或特征值误差下降。两者需要按表中实际结果分别判断，不能用残差曲线代替电场和额外根验收。

{residual_table}
![伴随残差变化](figures/adjoint_residual.png)

## 当前空间对两个场分别能表示多好

我们还将每个参考场投影到现有空间能够表达的全部单场方向中，估计即使选系数最理想时仍会留下多少误差。这项检查只在所有候选封存后进行，不参与修正选择。

{bound_table}
{floor_note} 此处允许两个场分别选系数，因此下限比实际耦合要求更宽松。SVD截断与浮点计算的误差仍须考虑，不将其称作连续问题的严格认证。

## 参考答案在什么时候使用

21个初始/修正候选于{seal_local}（北京时间）封存全部方向、系数和谱；参考电场的数值读取始于{reference_local}（北京时间）。之后重新计算精确稀疏测试控制并评分，候选文件的哈希再次核对未改。归档器在运行开始计算参考文件SHA-256，不将参考数组传给生成函数；上述时间指开始解码参考场用于数值评价。初次预测中的全部区内根都参与处理，包括最终可能判为额外根的模态。

这一步不读取精确目标谱或全局逆测试教师来选方向，但Q和三个局部起点仍复用历史离线构造；固定算例也已参与此前开发。因此不能称为完整流程无教师或独立实例泛化。

## 成本与下一项研究

每条修正管线计入初次求谱、方向生成、归一化、一次最小二乘、第二次求谱和验证。每次修正构造重复3次，报告中位值；没有重复求谱后选优。精确稀疏控制本轮重新装配和求解；历史局部起点准备费用单独追溯，缓存条件不同，不直接据此宣称端到端加速。

本次缓存修正管线为{min(correction_times):.2f}—{max(correction_times):.2f}秒，精确稀疏测试控制为{exact_time:.2f}秒，当前已测阶段没有成本收益。

后续决策见[下一步分析](next_step.md)。本轮不进入U2选组或U3训练，原117次运行、旧结果、文献及方案不修改。

- [完整报告：全部22案例、分项时间、完整公式与证明](reports/E052_report_r1.md)
- [全部案例CSV](all_cases.csv)、[单场与联合误差](field_error_summary.csv)、[最佳表示下限](individual_representation_bounds.csv)
- [独立复核](validation.json)、[后处理来源](postprocess_provenance.json)、[文件哈希](manifest.sha256)
- [冻结原始运行](../../experiments/E052_self_residual_tests/runs/E052-20261205-001/)
"""
    (OUT/"README.md").write_text(text)
    status=read(RUN/"status.json");prov=read(RUN/"provenance.json");zone=timezone(timedelta(hours=8))
    begin,end=[datetime.fromisoformat(status[k]).astimezone(zone).isoformat() for k in ("started_at_utc","ended_at_utc")]
    pre="../../../experiments/E052_self_residual_tests/runs/E052-20261205-001"
    report=f"""# E052完整技术报告，整理版r1

运行原件冻结。状态completed，outcome={s['outcome']}；北京时间{begin}至{end}。
基线提交{prov['code_commit']}加当时源码快照。CPU可见{prov['cpu_count']}个，BLAS/OMP/MKL单线程，float64/complex128，峰值RSS={prov['peak_rss_kib']} KiB。
依赖：{json.dumps(prov['dependencies'],ensure_ascii=False)}。

[配置]({pre}/config.json)、[来源]({pre}/provenance.json)、[源码/理论哈希]({pre}/snapshot_manifest.json)、[生成阶段封存]({pre}/generation_manifest.json)、[输出清单]({pre}/output_manifest.json)。
输出清单SHA-256：{sha(RUN/'output_manifest.json')}；原报告SHA-256：{sha(RUN/'report.md')}。

{statement}

## 冻结报告与执行记录

"""+(RUN/"report.md").read_text()+"\n\n## 全部22个案例\n\n"+detail
    report+="\n## 两个电场的独立表示下限\n\n"+bound_table+"\n"+floor_note+"\n"
    report+="\n## 算法伪代码\n\n~~~text\n读取固定A、B、Q及三个原局部测试Y，禁止读取精确谱/场/逆测试教师\n对每个起点：QR，求初始全部广义谱；保留搜索区内全部预测\n  归一化Y0，使Q*L*Y0=I；构造R0=L*Y0-Q\n  从自己的预测根簇构造完整物理残差Hf\n  对斜投影后的Hf和R0分别做SVD，冻结方向与相同上限预算\n  每个预设预算仅作一次小型最小二乘修正，再求一次全部谱\n封存所有21个候选的谱、方向、系数、参数和文件哈希\n此后读取参考场：评价所有候选及单场最佳表示下限\n重新计算精确稀疏测试控制，不反馈修改任何候选\n复核封存文件未改，保留全部失败及分项费用\n~~~\n"
    report+="\n## 每条管线的时间\n\n单位秒；当前复用Q/P0，包含初始与最终两次求谱。普通残差对照也承担用于匹配上限预算的初算/field方向准备费用。评价上下文准备共同计入各管线；原P0离线构造成本不在此表内，来源另列。计时不构成新实例加速证明。\n\n| 案例 | 初次求谱 | 方向准备 | 修正构造中位数 | 最后求谱 | 场评价 | 当前缓存管线合计 |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: |\n"
    for c in cs:
        if c["status"]!="completed":continue
        first=costs[c["source"]]["initial_eigensolve_seconds"] if c["method"] in cfg["arms"] else 0.
        report+=f"| {c['case_id']} | {first:.4f} | {c.get('direction_prepare_seconds',0.):.4f} | {c['test_build_seconds']:.4f} | {c['eigensolve_seconds']:.4f} | {c['validation_seconds']:.4f} | {c['measured_cached_pipeline_with_evaluation_seconds']:.4f} |\n"
    report+=f"\n完整工作计时{s['total_seconds']:.6f}秒；生成阶段{s['generation_wall_seconds']:.6f}秒；评价上下文{s['context_evaluation_seconds']:.6f}秒；单场表示诊断{s['representation_diagnostic_seconds']:.6f}秒。全部重复、写盘与诊断并不全等于单条管线成本。[源准备和归一化分项]({pre}/artifacts/generation/source_costs.json)、[精确控制分项]({pre}/metrics/exact_control_costs.json)、[历史局部构造成本](../../../experiments/E048_local_test_spaces/runs/E048-20261204-001/metrics/summary.json)。\n"
    report+="\n## 完整理论附件原文\n\n所有命题为标准条件式推导；数值下界不是可靠舍入或连续谱认证。U0-C历史排版以20号校勘为准。\n"
    for name in PROOFS:report+=f"\n原件{name}，SHA-256 {sha(RUN/'theory_snapshot'/name)}。\n\n"+(RUN/"theory_snapshot"/name).read_text()
    report=report.replace("](theory_snapshot/",f"]({pre}/theory_snapshot/")
    (OUT/"reports/E052_report_r1.md").write_text(report)
    dump(OUT/"summary.json",dict(new_runs=1,cumulative_runs=118,candidate_count=22,correction_success_cases=passed,
         individual_best_gap_maximum=floor,outcome=s["outcome"],new_training=False,U2_started=False,U3_started=False,
         exact_target_spectrum_used_for_generation=False,exact_inverse_teacher_used_for_generation=False))
    dump(OUT/"postprocess_provenance.json",dict(script="scripts/build_u1_self_residual_report.py",script_sha256=sha(__file__),
         source_run_manifest_sha256=sha(RUN/"output_manifest.json"),type="reporting frozen outputs; no new candidates",
         figures={"field_accuracy":"all sources and budgets; 100 times joint H(curl) gap, missing matches blank",
                  "adjoint_residual":"all corrections: normalized adjoint residual after / before; initial=1"}))
    print("Built E052 report, tables and two figures in PNG/SVG.")


if __name__=="__main__":main()
