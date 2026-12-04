"""Report every E051 candidate; no numerical selection or new solver run."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import csv,hashlib,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_goal_weighted_20261205"
RUN=ROOT/"research/experiments/E051_goal_weighted_tests/runs/E051-20261205-001"
SOURCES={"local_o25":"重叠局部", "balanced_o25_c0":"重叠＋20维粗修正", "balanced_o25_c1":"重叠＋122维粗修正"}
ARMS={"global":"全空间选择", "left":"左谱目标选择", "joint":"谱与电场残差联合选择", "exact":"精确教师控制"}
EN={"global":"Whole test space", "left":"Left spectral goals", "joint":"Joint spectral / field goals"}
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
def pct(v):return "未完整匹配" if v is None else f"{100*v:.4f}%"
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))


def main():
    assert read(RUN/"status.json")["state"]=="completed"
    s=read(RUN/"metrics/summary.json");cfg=read(RUN/"config.json");cs=s["cases"]
    (OUT/"figures").mkdir(exist_ok=True);(OUT/"reports").mkdir(exist_ok=True)
    (OUT/"all_cases.csv").write_bytes((RUN/"metrics/cases.csv").read_bytes())
    individual={}
    for c in cs:
        rr=rows(RUN/f"metrics/{c['case_id']}_individual_fields.csv")
        individual[c["case_id"]]={f:max(float(r["individual_field_gap"]) for r in rr if r["field"]==f and r["valid"]=="True") for f in ("E1","E0")}
    with (OUT/"field_error_summary.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["case_id","joint_gap","E1_gap","E0_gap"]);writer.writeheader()
        for c in cs:
            d=individual[c["case_id"]]
            writer.writerow(dict(case_id=c["case_id"],joint_gap=c["maximum_field_gap"],E1_gap=d["E1"],E0_gap=d["E0"]))
    first="| 起点 | 全空间选择≤10 | 左谱目标≤5 | 联合目标≤10 |\n| --- | ---: | ---: | ---: |\n"
    for source in cfg["sources"]:
        first+="| "+SOURCES[source]+" | "+" | ".join(str(s["first_tested_success_budget"][source][a]) if s["first_tested_success_budget"][source][a] is not None else "未达标" for a in cfg["arms"])+" |\n"
    joint_table="| 联合选择的起点 | 首个已测达标预算 | 最大η误差 | 联合场距离 | E₁单独距离 | E₀单独距离 | 额外根 |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: |\n"
    for source in cfg["sources"]:
        budget=s["first_tested_success_budget"][source]["joint"]
        c=next((c for c in cs if c["source"]==source and c["method"]=="joint" and c["requested_added"]==budget),None)
        if c:
            d=individual[c["case_id"]]
            joint_table+=f"| {SOURCES[source]} | {budget} | {pct(c['max_matched_relative_eta_error'])} | {pct(c['maximum_field_gap'])} | {pct(d['E1'])} | {pct(d['E0'])} | {c['extra_prediction_count']} |\n"
    detail="| 起点/方法 | 补充方向（请求/实际） | 最大η误差 | 双场空间误差 | 匹配/额外根 | 达标 |\n| --- | ---: | ---: | ---: | ---: | --- |\n"
    for c in cs:
        valid=c["status"]=="completed"
        detail+=f"| {SOURCES.get(c['source'],'参考')} / {ARMS[c['method']]} | {c['requested_added']}/{c['actual_added']} | {pct(c.get('max_matched_relative_eta_error'))} | {pct(c.get('maximum_field_gap'))} | {str(c['matched_count'])+'/5；'+str(c['extra_prediction_count']) if valid else '秩失败'} | {'是' if c['meets_accuracy'] else '否'} |\n"
    successes=[c for c in cs if c["source"] and c["method"] in ("left","joint") and c["meets_accuracy"]]
    outcome=(f"本轮有{len(successes)}个目标选择候选通过全部门槛。它们使用了已知谱，因此结果说明重要方向的离线压缩潜力。"
             if successes else "本轮没有目标选择候选通过全部门槛；所有失败与负结果保留，不放宽阈值。")
    fig,axes=plt.subplots(1,3,figsize=(13,4.7),sharey=True)
    for ax,source in zip(axes,cfg["sources"]):
        for arm in cfg["arms"]:
            cc=[c for c in cs if c["source"]==source and c["method"]==arm]
            ax.plot([c["requested_added"] for c in cc],[100*c["maximum_field_gap"] if c.get("maximum_field_gap") is not None else np.nan for c in cc],"o-",label=EN[arm])
        ax.axhline(1,color="black",ls="--",label="1% field target");ax.set_yscale("log")
        ax.set_xticks([0,2,4,5,8,10]);ax.set_xlabel("Added directions (requested)");ax.grid(alpha=.2)
        ax.set_title({"local_o25":"Overlap local","balanced_o25_c0":"Overlap + coarse 20","balanced_o25_c1":"Overlap + coarse 122"}[source])
    axes[0].set_ylabel("Joint H(curl) subspace gap (%)");axes[1].legend(fontsize=8)
    fig.suptitle("Known-spectrum offline comparison; field unknowns remain 576")
    fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/field_accuracy.{ext}",dpi=170)
    plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(13,4.5),sharey=True)
    for ax,source in zip(axes,cfg["sources"]):
        for arm in cfg["arms"]:
            cc=[c for c in cs if c["source"]==source and c["method"]==arm and c["status"]=="completed"]
            ax.plot([c["requested_added"] for c in cc],[c["extra_prediction_count"] for c in cc],"o-",label=EN[arm])
        ax.set_xticks([0,2,4,5,8,10]);ax.set_xlabel("Added directions (requested)");ax.grid(alpha=.2)
        ax.set_title({"local_o25":"Overlap local","balanced_o25_c0":"Overlap + coarse 20","balanced_o25_c1":"Overlap + coarse 122"}[source])
    axes[0].set_ylabel("Extra roots in the search rectangle");axes[1].legend(fontsize=8)
    maximum=max(c.get("extra_prediction_count",0) for c in cs)
    axes[0].set_yticks(range(maximum+1));fig.suptitle("All predicted in-region roots retained, including additional roots")
    fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/extra_roots.{ext}",dpi=170)
    plt.close(fig)
    text="""# 这一轮：把目标特征值和电场残差加入方向选择

E051完成1次运行、49个冻结案例，累计117次实际运行；没有训练网络。E050原本是FiLM参数泛化计划，仍保留该编号和未执行状态。原116次运行、文献与旧方案均保持不变。

"""+outcome+"\n\n## 三种方式各需要多少方向\n\n"+first+"\n联合方案首次通过时的实际结果如下。\n\n"+joint_table+r"""

表中为本次预算列表中首个同时通过η误差≤0.1%、双场空间距离≤1%、五根全匹配且无额外根的数量，不是所有整数中的数学最小值。全空间和联合方案预算为0、2、4、5、8、10；左目标预算为0、2、4、5。

这里的1%门槛是两个电场合起来的联合H(curl)空间距离，不能解释成两个场各自都低于1%。补5方向方案单独看E₁最大距离为1.0903%、E₀为0.4178%；三个首次达标方案的E₁均略高于1%。精确测试控制的E₁也为1.0850%。这些数据一直保存在原始记录中，本表将其明确列出；原预注册联合门槛不作事后更改。若研究要求两个场分别低于1%，还须另查各自最佳表示误差和空间设计，不能说当前已满足该更强要求。

三个起点的联合选择分别在8、10、5方向时通过。全空间对照18个、左目标12个候选均未通过；联合目标18个候选中6个通过。原先E049三个起点首个已测预算是290、64、128，但本轮加入了已知谱和场残差信息，不能把这个差异当成同信息条件下的部署加速。

## 用普通话解释三种选择

第一种延续上一轮，尽量补齐整个精确测试空间漏掉最多的方向。第二种优先保留与目标特征值有关的左侧测试组合。第三种再加入目标电场在完整方程中的残差方向，希望特征值和两个电场一起准确。

这里“左侧组合”是决定小矩阵如何检查方程的组合，不是第三个电场。两个电场仍由原576个系数表示。即使只增加几个测试方向，中间构造仍需要已有576维局部测试空间，以及866/920阶参考教师；不能说只用几个未知量就求解了三维问题。

![三个起点下的电场空间误差](figures/field_accuracy.png)

## 为什么既要看电场，又要保留额外根

保留一个教师的左根方向，可以在代数上保留相应特征值，但不能直接保证右电场不变。23号理论给出一个2×2反例：同一左核和同一根，可以对应不同右核。本轮因此另检查右场簇残差，不只看特征值数字。

具体地，补5个左谱方向时，三个起点的最大η误差都约0.00327%，但场距离仍为1.8092%、1.7334%、1.7204%，全部超过1%。这直接说明本次“根准确”和“两场达标”需要分别判断。

联合方法把每个目标簇的右残差也放入增广空间。若完全保留这些方向，原右场簇的矩阵关系会随之保留。这是用已知答案构造后的插值性质，不能作为新实例预测精度的证明。额外根和更大重数仍可能出现，必须对全部预测谱另行验收。

20维粗修正起点加8个联合方向时，η误差0.02132%、双场距离0.8754%均已达标，却出现1个额外根，所以仍记失败；加到本次的10方向才整体通过。这个失败案例没有从图表或根集合中删除。

![全部额外根](figures/extra_roots.png)

## 已知答案用了多少，结论就限定到哪里

本轮使用了精确测试小矩阵的已知目标根、左右谱向量。三个簇维数为1、2、2，使用整簇归一化与矩阵频率，避免任意相位或重根基旋转改变权重。没有用全阶有限元场直接替换预测场，但已知谱教师的参与仍意味着这是一项离线理想对照。

误差仍相对同一h=1/4细网格有限元参考；双场指标是联合H(curl)根簇子空间的最大主角正弦，不是逐点幅值误差。没有完成新材料、细网格、复杂区域或未知实例验证，也没有整体加速结论。

## 完整数据与研究决策

全部49个案例的η误差、两个场与联合根簇距离、共同相位、完整弱残差、左右块保护误差和分项时间均保存。每个构造/QR重复3次；谱教师生成费用单列，历史全局伴随求解/局部空间费用有来源，不把读取教师算成免费生成。

本次结果的具体解释与后续安排见[下一步决策](next_step.md)。U1参考方法阶段继续，U2/U3尚未开始。

- [完整技术报告，含49案例、费用和所有数学证明](reports/E051_report_r1.md)
- [所有案例CSV](all_cases.csv)、[分别与联合电场误差CSV](field_error_summary.csv)、[摘要](summary.json)
- [独立复核](validation.json)、[后处理来源](postprocess_provenance.json)、[文件哈希](manifest.sha256)
- [冻结运行原件](../../experiments/E051_goal_weighted_tests/runs/E051-20261205-001/)
"""
    (OUT/"README.md").write_text(text)
    prov=read(RUN/"provenance.json");status=read(RUN/"status.json");zone=timezone(timedelta(hours=8))
    begin,end=[datetime.fromisoformat(status[k]).astimezone(zone).isoformat() for k in ("started_at_utc","ended_at_utc")]
    pre="../../../experiments/E051_goal_weighted_tests/runs/E051-20261205-001"
    report=f"""# E051完整技术报告，整理版r1

原运行保持冻结。状态completed；outcome={s['outcome']}。北京时间{begin}至{end}。
基线提交{prov['code_commit']}加运行前实际代码快照。可见CPU {prov['cpu_count']}个，BLAS/OMP/MKL单线程，float64/complex128，峰值内存{prov['peak_rss_kib']} KiB。
依赖{json.dumps(prov['dependencies'],ensure_ascii=False)}。

[配置]({pre}/config.json)、[完整来源]({pre}/provenance.json)、[快照哈希]({pre}/snapshot_manifest.json)、[输出清单]({pre}/output_manifest.json)。输出清单SHA-256：{sha(RUN/'output_manifest.json')}；原报告SHA-256：{sha(RUN/'report.md')}。

## 冻结报告与执行记录

"""+(RUN/"report.md").read_text()+"\n\n## 全部49个案例\n\n"+detail
    report+="\n## 算法过程\n\n~~~text\n读取固定Q、精确测试Y_*、三个局部正交基P和旧全空间方向\n对Y_*^*F(η)Q求全部左右谱；固定矩形选目标，按冻结阈值形成1/2/2三个簇\n整簇QR，构造左测试组合和右残差；按固定等簇能量形成H_left和H_joint\n对每个起点和选择方式，在P的正交补中做目标SVD\n对每个预设预算m：构造Y_m，检查秩，QR得到576列测试基\n  求全部576阶广义谱；保留矩形内全部根；在原Q内恢复两个场\n  记录谱/场/额外根/块关系/全部费用，失败也保留\n~~~\n"
    report+="\n## 分项费用\n\n单位秒；阶段合计包括公共读取和左右谱教师生成，历史全局伴随/局部教师费用不在阶段合计内。\n\n| 案例 | 方向准备 | 构造/QR中位数 | 测试诊断 | 装配 | 求谱 | 场验证 | 阶段合计 |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n"
    for c in cs:
        if c["status"]=="completed":
            report+="| "+c["case_id"]+" | "+" | ".join(f"{c[k]:.4f}" for k in ("goal_build_seconds","test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","validation_seconds","measured_reused_teacher_stage_seconds"))+" |\n"
    report+=f"\n公共读取/坐标{ s['base_seconds']:.6f}秒，左右谱教师构造{s['teacher_seconds']:.6f}秒；教师写盘{s['teacher_archive_seconds']:.6f}秒单列；总工作计时{s['total_seconds']:.6f}秒包含全部候选、重复与运行内写盘。[全部原始指标]({pre}/metrics)和[教师/方向/场]({pre}/artifacts)保留全部负结果。冻结的完整约束移位β引用E048原值{s['full_beta_reference']:.12g}，不是新的全轮廓证书。\n"
    report+="\n## 理论解释与限制\n\n"+outcome+"\n目标根和场方向已参与构造，满预算下的保留是条件式代数性质；未证明未知实例可生成这些方向、可泛化或加速。所有场留在固定Q，未以完整全阶恢复替代小空间输出。\n"
    report+="\n## 联合指标与单个电场指标分开列出\n\n预注册1%场门槛只用于联合H(curl)根簇空间距离。以下每列均取三个目标簇的最大距离；不代表逐点幅值误差。通过联合门槛不保证两场分别低于1%，本轮三个首个通过候选的E₁仍约1.09%。精确测试控制的E₁约1.0850%，这也不直接证明当前试探空间不可能达到更强单场目标；该问题须另查最佳表示误差。\n\n| 案例 | 联合距离 | E₁单独距离 | E₀单独距离 |\n| --- | ---: | ---: | ---: |\n"
    for c in cs:
        d=individual[c["case_id"]]
        report+=f"| {c['case_id']} | {pct(c['maximum_field_gap'])} | {pct(d['E1'])} | {pct(d['E0'])} |\n"
    report+="\n## 完整理论附件原文\n\n以下命题是标准条件式推导，不主张理论原创；U0-C旧排版漏加号以20号校勘为准。\n"
    for name in ("23_u1_goal_weighted_tests.md","22_u1_missing_test_directions.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md","18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md"):
        report+=f"\n原件{name}，SHA-256 {sha(RUN/'theory_snapshot'/name)}。\n\n"+(RUN/"theory_snapshot"/name).read_text()
    report=report.replace("](theory_snapshot/",f"]({pre}/theory_snapshot/")
    (OUT/"reports/E051_report_r1.md").write_text(report)
    dump(OUT/"summary.json",dict(new_runs=1,cumulative_runs=117,candidate_count=49,new_training=False,uses_known_target_spectrum=True,
         accuracy_success_cases=s["accuracy_success_cases"],first_tested_success_budget=s["first_tested_success_budget"],
         outcome=s["outcome"],U2_started=False,U3_started=False))
    dump(OUT/"postprocess_provenance.json",dict(script="scripts/build_u1_goal_weighted_report.py",script_sha256=sha(__file__),
         source_run_manifest_sha256=sha(RUN/"output_manifest.json"),type="reporting frozen outputs only; no new candidate",
         figures={"field_accuracy":"all 48 enrichment candidates: 100 times joint gap; missing complete matches left blank",
                  "extra_roots":"all scored enrichment candidates: full in-region count minus matched roots"}))
    print("Built E051 complete report, all-case table and two figures in PNG/SVG.")


if __name__=="__main__":main()
