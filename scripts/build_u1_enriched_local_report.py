"""Build readable tables and complete proof attachments from frozen E054 data."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import csv,hashlib,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"research/experiments/E054_enriched_local_tests/runs/E054-20261205-001"
OUT=ROOT/"research/results/u1_enriched_local_20261205"
METHODS=["galerkin","local_o25","balanced_o25_c0","balanced_o25_c1","exact_sparse"]
LABELS=dict(zip(METHODS,["普通投影","重叠局部","局部＋20维粗修正","局部＋122维粗修正","全局精确参考"]))
PROOFS=["26_u1_enriched_local_tests.md","25_u1_structured_space_diagnostic.md","21_u1_local_test_spaces.md",
        "20_u1_field_metrics.md","18_u1_projection_stability.md","15_u0_structure_and_sensitivity.md",
        "16_u1_local_space_pilot.md","04_discrete_reference_theory.md"]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def dump(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
def pct(x):return "未完整匹配" if x is None else f"{100*x:.6f}%"
def number(x):return "未完成" if x is None else f"{x:.3f}"
def yes(x):return "是" if x else "否"


def main():
    assert read(RUN/"status.json")["state"]=="completed"
    s=read(RUN/"metrics/summary.json");cases=s["cases"];by={c["case_id"]:c for c in cases}
    for folder in ("figures","reports"):(OUT/folder).mkdir(exist_ok=True)
    for source,target in (("cases.csv","all_cases.csv"),("representation_bounds.csv","representation_bounds.csv"),
                          ("prefix_checks.csv","prefix_checks.csv"),("regression.csv","regression.csv"),
                          ("reference_test_comparison.csv","reference_test_comparison.csv")):
        (OUT/target).write_bytes((RUN/"metrics"/source).read_bytes())
    tests={};timings=[]
    for folder in ("local_predictions","exact_predictions"):
        for p in sorted((RUN/"artifacts"/folder).glob("*_check.json")):
            d=read(p);tests[d["case_id"]]=d
        for p in sorted((RUN/"artifacts"/folder).glob("*_timings.csv")):timings.extend(rows(p))
    fields=list(dict.fromkeys(k for d in tests.values() for k in d))
    with (OUT/"test_diagnostics.csv").open("w",newline="") as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(tests.values())
    with (OUT/"construction_timings.csv").open("w",newline="") as f:w=csv.DictWriter(f,fieldnames=list(timings[0]));w.writeheader();w.writerows(timings)
    table="| 方法 | 系数数 | η最大误差 | 联合场距离 | E₁距离 | E₀距离 | 根数/匹配/额外 | 新双场门槛 |\n| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |\n"
    costs="| 方法 | 系数数 | 缓存核心/s | 含准备阶段/s | 含验证阶段/s | 精度通过且费用低于同空间精确参考 |\n| --- | ---: | ---: | ---: | ---: | --- |\n"
    ordered=[by[f"r{r}_{m}"] for m in METHODS for r in (576,609)]
    for c in ordered:
        root_text="/".join(str(c.get(k,"未执行")) for k in ("root_count","matched_count","extra_prediction_count"))
        table+=f"| {LABELS[c['method']]} | {c['final_dofs']} | {pct(c.get('max_matched_relative_eta_error'))} | {pct(c.get('maximum_field_gap'))} | {pct(c.get('maximum_E1_gap'))} | {pct(c.get('maximum_E0_gap'))} | {root_text} | {yes(c['meets_two_field_accuracy'])} |\n"
        costs+=f"| {LABELS[c['method']]} | {c['final_dofs']} | {number(c.get('cached_core_seconds'))} | {number(c.get('prepared_stage_seconds'))} | {number(c.get('validated_stage_seconds'))} | {yes(c.get('cost_potential_vs_exact',False))} |\n"
    pair_rows=[]
    metrics=["max_matched_relative_eta_error","maximum_field_gap","maximum_E1_gap","maximum_E0_gap",
             "maximum_full_dual_residual","extra_prediction_count","cached_core_seconds","prepared_stage_seconds","validated_stage_seconds"]
    for method in METHODS:
        a,b=(by[f"r{r}_{method}"] for r in (576,609))
        for metric in metrics:
            x,y=a.get(metric),b.get(metric)
            pair_rows.append(dict(method=method,metric=metric,value_576=x,value_609=y,change=None if x is None or y is None else y-x))
    with (OUT/"paired_changes.csv").open("w",newline="") as f:w=csv.DictWriter(f,fieldnames=list(pair_rows[0]));w.writeheader();w.writerows(pair_rows)
    x=np.arange(5);tick_labels=["Galerkin","Local","Local + coarse 20","Local + coarse 122","Global exact"]
    fig,axes=plt.subplots(1,2,figsize=(13,4.7),sharey=True)
    for ax,field in zip(axes,("E1","E0")):
        for r,mark in ((576,"o"),(609,"s")):
            values=[by[f"r{r}_{m}"].get(f"maximum_{field}_gap") for m in METHODS]
            ax.plot(x,[100*v if v is not None else np.nan for v in values],marker=mark,label=f"{r} coefficients")
            for j,v in enumerate(values):
                if v is None:ax.annotate(f"{r}: unmatched",(j,70),fontsize=7,rotation=90)
        ax.axhline(1,color="black",linestyle="--",label="1% requirement");ax.set_yscale("log");ax.set_ylim(.05,110)
        ax.set_xticks(x,tick_labels,rotation=22,ha="right");ax.set_title(field+" field subspace gap");ax.grid(axis="y",alpha=.2)
        ax.legend(fontsize=8,loc="upper right")
    axes[0].set_ylabel("Maximum H(curl) subspace gap (%; log scale)");fig.suptitle("Same methods, two trial spaces; fixed h = 1/4");fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/field_comparison.{ext}",dpi=170)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,4.4))
    for r,offset in ((576,-.19),(609,.19)):
        ax.bar(x+offset,[by[f"r{r}_{m}"].get("validated_stage_seconds",np.nan) for m in METHODS],.38,label=f"{r} coefficients")
    ax.set_xticks(x,tick_labels);ax.set_ylabel("Measured stage time including validation (s)");ax.set_title("Cached historical input spaces; not end-to-end solver speed")
    ax.legend();ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True);fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(OUT/f"figures/stage_costs.{ext}",dpi=170)
    plt.close(fig)
    local=[c for c in cases if c["method"] in METHODS[1:4]];counts={r:sum(c["meets_two_field_accuracy"] for c in local if c["final_dofs"]==r) for r in (576,609)}
    passed_text="、".join(f"{by[n]['final_dofs']}维的{LABELS[by[n]['method']]}" for n in s["two_field_success_cases"]) or "没有案例"
    cost_text=("有局部方法同时满足精度和当前阶段成本要求，具体见下表。" if s["cost_potential_cases"] else "未发现同时满足精度要求且比同空间精确参考更快的局部方法。")
    count=len(list((ROOT/"research/experiments").glob("*/runs/*/status.json")))
    zone=timezone(timedelta(hours=8));times={k:datetime.fromisoformat(s[k]).astimezone(zone).isoformat() for k in ("local_sealed_at_utc","predictions_sealed_at_utc","reference_decoded_at_utc")}
    text=f"""# 这一轮：补足表示能力后，局部方法能否算准

E054完成1次运行、10组配对案例，累计{count}次运行，没有新训练。576维的3种局部方法有{counts[576]}种通过新双场门槛，609维有{counts[609]}种通过。达到全部精度要求的是：{passed_text}。{cost_text}

本轮只把E₁内部空间增加33维，公共边界64维和E₀内部256维不变；同一方法使用同一移位、补丁、粗空间和作用次数。最终场从各自试探空间输出。全部结果相对同一h=1/4有限元参考，不含连续问题的网格误差。

## 十组结果全部列出

{table}
“根数/匹配/额外”依次是搜索区内所有预测根数、与五个参考根匹配数、额外根数。没有按参考误差删除根。新门槛要求η≤0.1%、联合及两个单场各≤1%、五根全匹配且无额外根。旧联合门槛在CSV另列，旧运行不修改。

电场距离是H(curl)根簇空间距离，同时考虑场及旋度；单根比较方向，重根比较整个对应空间，不是逐点幅值误差。漏根时整体指标缺失，不以零代替。

![两套空间下两个电场的实际误差](figures/field_comparison.png)

## 怎样判断改善来自哪里

五种方法在同一试探空间中的最佳表示下限完全相同。576维E₁的下限约1.085%，609维约0.224%；E₀均约0.265%。实际误差还取决于测试空间和耦合求谱。所有方法的609列原始测试中，前576列与576案例一致，说明对照没有同时更换测试算子。

完整逐簇下限见[表示能力数据](representation_bounds.csv)，同方法前后变化见[配对比较](paired_changes.csv)。本轮数值含义与下一步判断见[研究结论及后续安排](next_step.md)。

## 计时范围

{costs}
缓存核心包括测试作用及QR中位时间、投影装配和一次求谱；含准备阶段加共同输入/原生准备及本方法全部几何、块装配、检查和分解费用；含验证阶段再加测试诊断、场评分、表示下限、参考上下文和全局β检查。两个空间共用的准备费按单案例完整计入，不除以案例数。精确作用计时包含原生方程残差检查，已在原始费用中标注。

历史Q、完整坐标与物理矩阵来自旧离线结果，未重做其生成；输入空间阶段还含两套基的归档。这里的时间是固定缓存输入下的研究阶段计时，不是新实例端到端在线时间；不能据此宣布神经网络加速。三次重复仅覆盖作用和QR，不代表整条管线重复三次。

![阶段费用](figures/stage_costs.png)

## 数据隔离与复核

八个非精确预测在北京时间{times['local_sealed_at_utc']}封存；随后才生成全局精确控制；全部十个预测在{times['predictions_sealed_at_utc']}封存。参考谱/场数值从{times['reference_decoded_at_utc']}解码，之前仅可做文件哈希。参考场未用于本轮局部构造，但历史空间和固定开发实例仍复用。

公式、完整条件式证明、失败规则、所有局部/粗空间、测试基、全谱、电场与计时均已保存。没有训练、跨材料/几何泛化、全轮廓或连续谱认证。

- [完整技术报告及证明](reports/E054_report_r1.md)
- [全部案例](all_cases.csv)、[测试诊断](test_diagnostics.csv)、[30次作用计时](construction_timings.csv)
- [独立复核](validation.json)、[后处理来源](postprocess_provenance.json)、[哈希](manifest.sha256)
- [冻结原始运行](../../experiments/E054_enriched_local_tests/runs/E054-20261205-001/)
"""
    (OUT/"README.md").write_text(text)
    pre="../../../experiments/E054_enriched_local_tests/runs/E054-20261205-001";prov=read(RUN/"provenance.json");status=read(RUN/"status.json")
    report=f"""# E054完整技术报告，整理版r1

本整理版由冻结的原始结果生成，原件不覆盖。状态completed，outcome={s['outcome']}。
北京时间{datetime.fromisoformat(status['started_at_utc']).astimezone(zone).isoformat()}至{datetime.fromisoformat(status['ended_at_utc']).astimezone(zone).isoformat()}。
代码基线{prov['code_commit']}；实际源码见运行前快照；float64/complex128、BLAS/OMP/MKL单线程，峰值RSS {prov['peak_rss_kib']} KiB。
依赖：{json.dumps(prov['dependencies'],ensure_ascii=False)}。

[配置]({pre}/config.json)、[来源]({pre}/provenance.json)、[输出清单]({pre}/output_manifest.json)、[局部封存]({pre}/local_prediction_manifest.json)、[全部谱封存]({pre}/prediction_manifest.json)。原报告SHA-256 {sha(RUN/'report.md')}；输出清单SHA-256 {sha(RUN/'output_manifest.json')}。

## 原冻结报告与实际记录

"""
    report+=(RUN/"report.md").read_text().replace("](theory_snapshot/",f"]({pre}/theory_snapshot/")
    report+="\n\n## 全部结果\n\n"+table+"\n## 全部阶段费用\n\n"+costs
    report+="\n费用定义、数据隔离和限制与[通俗总结](../README.md)一致。实际决策及后续条件式推导见[下一步](../next_step.md)。\n"
    for name in PROOFS:
        p=RUN/"theory_snapshot"/name
        report+=f"\n\n---\n\n## 完整证明附件：{name}\n\nSHA-256 {sha(p)}。以下逐字收录运行前固定文本；其中旧实验编号/状态保留原语境，本轮配置以26号及config.json为准。\n\n"+p.read_text()
    (OUT/"reports/E054_report_r1.md").write_text(report)
    dump(OUT/"summary.json",dict(completed_runs=count,experiment="E054",cases=10,local_passes_by_dimension=counts,
                                 two_field_success_cases=s["two_field_success_cases"],cost_potential_cases=s["cost_potential_cases"],new_training=False))
    dump(OUT/"postprocess_provenance.json",dict(script=str(Path(__file__).relative_to(ROOT)),script_sha256=sha(__file__),
          source_run_manifest_sha256=sha(RUN/"output_manifest.json"),type="postprocessing frozen outputs; not a new experiment",
          figure_sources={"field_comparison":"all 10 cases; maximum E1 and E0 cluster gap in percent; log y axis",
                          "stage_costs":"all 10 validated_stage_seconds; reused historical spaces"}))
    print("Built E054 report, all ten cases, paired changes and two figures.")


if __name__=="__main__":main()
