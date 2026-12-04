"""Report all eight frozen E053 structural comparisons and their costs."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import csv,hashlib,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"research/experiments/E053_structured_trial_spaces/runs/E053-20261205-001"
OUT=ROOT/"research/results/u1_structured_spaces_20261205"
LABELS={"space_000":"原空间","space_100":"补E₁内部","space_010":"补E₀内部","space_110":"补两个内部",
        "space_001":"补公共迹","space_101":"补E₁内部和公共迹","space_011":"补E₀内部和公共迹","space_111":"完整空间"}
PROOFS=("25_u1_structured_space_diagnostic.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md",
        "18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md","16_u1_local_space_pilot.md","04_discrete_reference_theory.md")
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
def pct(x):
    if x is None:return "未完整匹配"
    return f"{100*x:.2e}%" if 0<abs(100*x)<.00001 else f"{100*x:.5f}%"
def yn(x):return "是" if x else "否"


def main():
    assert read(RUN/"status.json")["state"]=="completed"
    s=read(RUN/"metrics/summary.json");cs=s["cases"];by={c["case_id"]:c for c in cs}
    for n in ("figures","reports"):(OUT/n).mkdir(exist_ok=True)
    for name in ("cases.csv","representation_bounds.csv","representation_monotonicity.csv"):
        (OUT/("all_cases.csv" if name=="cases.csv" else name)).write_bytes((RUN/"metrics"/name).read_bytes())
    actual="| 空间 | 系数数 | η最大误差 | 联合场距离 | E₁距离 | E₀距离 | 额外根 | 旧联合门槛 | 新双场门槛 |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |\n"
    best="| 空间 | 系数数 | 联合最佳距离 | E₁最佳距离 | E₀最佳距离 | 最佳表示均≤0.5% |\n| --- | ---: | ---: | ---: | ---: | --- |\n"
    for c in cs:
        actual+=f"| {LABELS[c['case_id']]} | {c['final_dofs']} | {pct(c['max_matched_relative_eta_error'])} | {pct(c['maximum_field_gap'])} | {pct(c['maximum_E1_gap'])} | {pct(c['maximum_E0_gap'])} | {c['extra_prediction_count']} | {yn(c['meets_legacy_accuracy'])} | {yn(c['meets_two_field_accuracy'])} |\n"
        best+=f"| {LABELS[c['case_id']]} | {c['final_dofs']} | {pct(c['maximum_best_field_gap'])} | {pct(c['maximum_best_E1_gap'])} | {pct(c['maximum_best_E0_gap'])} | {yn(c['representation_margin_met'])} |\n"
    compressed=[c for c in cs if c["meets_two_field_accuracy"] and c["final_dofs"]<866]
    minimal=min((c["final_dofs"] for c in compressed),default=None)
    least=[c["case_id"] for c in compressed if c["final_dofs"]==minimal]
    outcome=(f"本轮{len(s['two_field_success_cases'])}/8个空间通过新双场门槛，其中{len(compressed)}个少于完整866个系数。已测八组合中最小通过维数为{minimal}，对应{'、'.join(LABELS[n] for n in least)}。"
             if compressed else f"本轮{len(s['two_field_success_cases'])}/8个空间通过新双场门槛；没有少于866个系数的通过案例。")
    for name,keys,title in (
        ("representation_limits",("maximum_best_field_gap","maximum_best_E1_gap","maximum_best_E0_gap"),"Best representation in each fixed trial space"),
        ("actual_fields",("maximum_field_gap","maximum_E1_gap","maximum_E0_gap"),"Computed fields with costly global exact tests")):
        fig,ax=plt.subplots(figsize=(12,4.8));x=np.arange(len(cs));width=.25
        for offset,key,label in zip((-width,0,width),keys,("Joint fields","E1 only","E0 only")):
            ax.bar(x+offset,[100*c[key] if c.get(key) is not None else np.nan for c in cs],width,label=label)
        ax.axhline(1,color="black",ls="--",label="1% accuracy threshold")
        if name=="representation_limits":ax.axhline(.5,color="gray",ls=":",label="0.5% representation margin")
        ax.set_xticks(x,[c["case_id"].split("_")[1]+f"\nr={c['final_dofs']}" for c in cs]);ax.set_xlabel("Switches: E1 interior / E0 interior / shared trace; r = field unknowns")
        ax.set_ylabel("Maximum H(curl) subspace gap (%)");ax.set_title(title);ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True)
        ax.set_ylim(0,1.3)
        ax.legend(fontsize=8,ncol=3,loc="upper right");fig.tight_layout()
        for ext in ("png","svg"):fig.savefig(OUT/f"figures/{name}.{ext}",dpi=170)
        plt.close(fig)
    effects=[]
    metrics=("maximum_best_E1_gap","maximum_best_E0_gap","maximum_best_field_gap","maximum_E1_gap","maximum_E0_gap","maximum_field_gap","max_matched_relative_eta_error")
    for c in cs:
        bits=[int(v) for v in c["case_id"].split("_")[1]]
        for index,label in enumerate(("E1_internal","E0_internal","shared_trace")):
            if bits[index]:continue
            larger=bits.copy();larger[index]=1;d=by["space_"+"".join(map(str,larger))]
            for metric in metrics:effects.append(dict(smaller=c["case_id"],larger=d["case_id"],added_block=label,metric=metric,
                                                    before=c[metric],after=d[metric],change=d[metric]-c[metric]))
    with (OUT/"paired_effects.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(effects[0]));w.writeheader();w.writerows(effects)
    zone=timezone(timedelta(hours=8))
    times={k:datetime.fromisoformat(s[k]).astimezone(zone).isoformat() for k in ("space_sealed_at_utc","predictions_sealed_at_utc","reference_decoded_at_utc")}
    text=f"""# 这一轮：缺的是哪个电场的内部方向，还是公共边界方向

E053完成1次运行、8个预设组合，累计119次实际运行；没有训练网络。{outcome}

全部结果都使用昂贵的全局精确测试求谱。因此本轮回答的是哪些空间具备足够精度，尚未解决便宜地生成测试基和稳定求谱的问题。误差相对同一h=1/4有限元参考，不包含连续问题的网格误差。

## 八个组合全部列出

原空间有256个E₁内部系数、256个E₀内部系数和64个公共边界系数。补齐一个内部空间增加33个系数；补齐公共迹增加224个系数。没有改变网格，也没有用精确特征场挑选新增方向。

{actual}
旧门槛仍为η误差≤0.1%、联合场距离≤1%、五根全匹配且无额外根。新门槛在此基础上要求E₁和E₀各自距离都≤1%。旧轮次的指标与结果没有更改。“距离”指H(curl)根簇空间距离，不是逐点幅值误差。

![精确测试下实际电场精度](figures/actual_fields.png)

## 将表示能力与求谱误差分开

下表把参考场投影到每个空间可以表达的全部方向，表示即使系数最理想时还会留下多少误差。两个单场分别取最佳值允许分别选系数；联合值另行检查同一组耦合系数。

{best}
0.5%用于预留表示余量，是运行前固定的诊断阈值，不是对未来神经网络误差的保证。数值为浮点同网格诊断，没有严格舍入或连续误差证书。

![各空间最佳表示下限](figures/representation_limits.png)

从原空间分别只打开一个开关：补E₁内部后，E₁最佳距离由{pct(by['space_000']['maximum_best_E1_gap'])}变为{pct(by['space_100']['maximum_best_E1_gap'])}；补公共迹后变为{pct(by['space_001']['maximum_best_E1_gap'])}；补E₀内部后为{pct(by['space_010']['maximum_best_E1_gap'])}。其他开关状态下的全部12组成对比较也保存在[配对变化表](paired_effects.csv)，避免只看有利组合。

## 数学依据和数据隔离

新增内部方向来自零迹、离散无散约束核；新增公共迹使用同一个固定物理提升。因此共享切向迹和两场梯度约束一直保持。嵌套空间的最佳投影距离不增，实际特征值和电场误差仍单独核验，不由此保证单调。

八个空间于{times['space_sealed_at_utc']}封存；全部预测谱于{times['predictions_sealed_at_utc']}封存；参考场从{times['reference_decoded_at_utc']}开始数值解码，以上为北京时间。归档器此前可对参考文件计算哈希，但参考数组没有用于选基或求谱。

旧Q、固定提升与完整坐标来自历史构造，仍有离线成本；固定算例也是开发实例。完整866维控制恢复的是同网格参考，不代表连续精确解。

## 成本和后续

八个案例分别记录空间生成、检查、稀疏全局测试构造、求谱、场评分及写盘成本；每次测试构造重复3次。公共LU费用在每条参考管线中完整计入，没有除以8来宣称加速。所有求谱仍依赖920/866阶全局参考操作；小矩阵的系数数量减少不能直接换算成时间收益。

下一项决策见[后续研究安排](next_step.md)，尚未执行。U2选组、U3训练与E050 FiLM计划仍未开始。

- [完整报告：全部数据、费用与公式证明](reports/E053_report_r1.md)
- [全部案例CSV](all_cases.csv)、[逐簇最佳表示](representation_bounds.csv)、[嵌套检查](representation_monotonicity.csv)
- [独立复核](validation.json)、[后处理来源](postprocess_provenance.json)、[哈希清单](manifest.sha256)
- [冻结原始运行](../../experiments/E053_structured_trial_spaces/runs/E053-20261205-001/)
"""
    (OUT/"README.md").write_text(text)
    status=read(RUN/"status.json");prov=read(RUN/"provenance.json")
    begin,end=[datetime.fromisoformat(status[k]).astimezone(zone).isoformat() for k in ("started_at_utc","ended_at_utc")]
    pre="../../../experiments/E053_structured_trial_spaces/runs/E053-20261205-001"
    report=f"""# E053完整技术报告，整理版r1

原始运行保持冻结，状态completed，outcome={s['outcome']}。北京时间{begin}至{end}。
基线提交{prov['code_commit']}与当时源码快照；可见CPU {prov['cpu_count']}个，BLAS/OMP/MKL单线程，float64/complex128，峰值RSS {prov['peak_rss_kib']} KiB。
依赖：{json.dumps(prov['dependencies'],ensure_ascii=False)}。

[配置]({pre}/config.json)、[来源]({pre}/provenance.json)、[源码/理论哈希]({pre}/snapshot_manifest.json)、[空间封存]({pre}/space_manifest.json)、[谱封存]({pre}/prediction_manifest.json)、[输出清单]({pre}/output_manifest.json)。输出清单SHA-256：{sha(RUN/'output_manifest.json')}；原报告SHA-256：{sha(RUN/'report.md')}。

{outcome}

## 原冻结报告与实际记录

"""+(RUN/"report.md").read_text()+"\n\n## 全部八案实际结果\n\n"+actual+"\n## 最佳表示能力\n\n"+best
    report+="\n## 算法伪代码\n\n~~~text\n只加载物理矩阵、约束、旧Q、固定提升与完整坐标\n构造两个完整零迹内部块和完整公共迹块\n对八组固定开关：去掉旧Q分量，补齐全部非零缺失方向\n验证约束、秩、全部嵌套包含关系；封存空间\n装配并分解完整共享迹稀疏移位矩阵，供八案使用\n逐案求全局精确测试，QR后装配r阶小矩阵并求全部广义谱\n封存八案测试基、谱和系数，不读取参考场反馈选基\n此后加载参考场：计算每场/联合最佳距离、实际场误差、谱/根数和完整残差\n新双场门槛与旧联合门槛分别报告，保留全部案例\n~~~\n"
    report+="\n## 每条参考管线费用\n\n单位秒；没有训练。管线计入公共物理准备、原生装配、完整LU和固定移位β检查，不将公共费用除以8；空间包含关系的跨案例检查和归档写盘另记，总工作时间包含全部重复与归档。\n\n| 案例 | 空间构造 | 空间检查 | 测试构造中位数 | 测试诊断 | 小矩阵装配 | 求谱 | 表示诊断 | 场评分 | 参考管线合计 |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n"
    for c in cs:report+="| "+c["case_id"]+" | "+" | ".join(f"{c[k]:.4f}" for k in ("space_build_seconds","space_diagnostic_seconds","test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","representation_seconds","validation_seconds","reference_pipeline_seconds"))+" |\n"
    report+=f"\n总工作{s['total_seconds']:.6f}秒；物理块准备{s['space_common_seconds']:.6f}秒；空间间包含检查{s['space_inclusion_seconds']:.6f}秒；评价上下文{s['evaluation_context_seconds']:.6f}秒。公共精确测试费用：{json.dumps(s['common_reference_costs'],ensure_ascii=False)}。全部逐簇误差、原生/投影残差、24次计时和完整谱见[原始指标]({pre}/metrics)及[预测档案]({pre}/artifacts/predictions)。\n"
    report+="\n## 完整理论附件\n\n所有证明为标准条件式推导，不主张原创；旧U0-C排版校勘见20号。新增双场门槛只用于本轮，未回写历史结果。\n"
    for name in PROOFS:report+=f"\n原件{name}，SHA-256 {sha(RUN/'theory_snapshot'/name)}。\n\n"+(RUN/"theory_snapshot"/name).read_text()
    report=report.replace("](theory_snapshot/",f"]({pre}/theory_snapshot/")
    (OUT/"reports/E053_report_r1.md").write_text(report)
    dump(OUT/"summary.json",dict(new_runs=1,cumulative_runs=119,candidate_count=8,new_training=False,
         two_field_success_cases=s["two_field_success_cases"],compressed_success_cases=s["compressed_two_field_success_cases"],
         smallest_tested_passing_dimension=minimal,smallest_tested_passing_cases=least,
         representation_margin_cases=s["representation_margin_cases"],uses_exact_global_test=True,outcome=s["outcome"],U2_started=False,U3_started=False))
    dump(OUT/"postprocess_provenance.json",dict(script="scripts/build_u1_structured_space_report.py",script_sha256=sha(__file__),
         source_run_manifest_sha256=sha(RUN/"output_manifest.json"),type="postprocessing frozen outputs, not a new run",
         figures={"representation_limits":"all 8 spaces, maximum over 3 reference clusters, percent",
                  "actual_fields":"all 8 computed fields with global exact tests, maximum cluster gaps, percent"}))
    print("Built E053 complete report, all eight cases, paired effects and two PNG/SVG figures.")


if __name__=="__main__":main()
