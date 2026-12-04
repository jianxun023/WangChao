"""Summarize immutable E048 outputs; do not rerun candidates or change raw files."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv, hashlib, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/results/u1_local_test_20261204"
RUN = ROOT / "research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
LABELS = {
    "galerkin": "原Galerkin投影", "exact_dense": "全局精确测试（稠密参考）",
    "exact_sparse": "全局精确测试（稀疏参考）", "local_o00": "无重叠局部计算",
    "local_o25": "重叠局部计算", "balanced_o00_c0": "无重叠＋20维粗修正",
    "balanced_o00_c1": "无重叠＋122维粗修正", "balanced_o25_c0": "重叠＋20维粗修正",
    "balanced_o25_c1": "重叠＋122维粗修正",
}


def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p, x): Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
def pct(x): return "未求谱" if x is None else f"{100*x:.4f}%"


def table(cases):
    s = "| 方法 | 测试列秩/576 | 最大η误差 | 双场空间误差 | 匹配/额外根 |\n| --- | ---: | ---: | ---: | ---: |\n"
    for c in cases:
        roots = f"{c['matched_count']}/5；{c['extra_prediction_count']}" if c["status"] == "completed" else "未求谱"
        s += f"| {LABELS[c['case_id']]} | {c['basis_rank']} | {pct(c.get('max_matched_relative_eta_error'))} | {pct(c.get('maximum_field_gap'))} | {roots} |\n"
    return s


def main():
    (OUT / "figures").mkdir(exist_ok=True)
    (OUT / "reports").mkdir(exist_ok=True)
    summary = read(RUN / "metrics/summary.json")
    cases = summary["cases"]
    (OUT / "all_cases.csv").write_bytes((RUN / "metrics/cases.csv").read_bytes())
    scored = [c for c in cases if c["status"] == "completed"]
    labels = ["Galerkin", "Exact\ndense", "Exact\nsparse", "Overlap\nlocal", "Overlap\n+ coarse 20", "Overlap\n+ coarse 122"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    for ax, field, threshold, ylabel in (
        (axes[0], "maximum_field_gap", 1., "Maximum joint H(curl) subspace gap (%)"),
        (axes[1], "max_matched_relative_eta_error", .1, "Maximum matched eta error (%)"),
    ):
        values = [100*c[field] for c in scored]
        bars = ax.bar(range(len(scored)), values, color=["#929ba6", "#4582a9", "#4582a9", "#c27847", "#c27847", "#c27847"])
        ax.set_yscale("log"); ax.axhline(threshold, color="black", ls="--", label=f"{threshold:g}% target")
        ax.set_ylabel(ylabel); ax.set_xticks(range(len(scored)), labels, fontsize=8)
        ax.bar_label(bars, labels=[f"{v:.3g}" for v in values], padding=3, fontsize=8)
        ax.set_ylim(min(values)/1.6, max(values)*2.8); ax.legend(fontsize=8); ax.grid(axis="y", alpha=.2)
    fig.suptitle("Fixed 576 trial coefficients: six scored cases; three rank failures reported separately")
    fig.tight_layout()
    for ext in ("png", "svg"): fig.savefig(OUT / f"figures/accuracy.{ext}", dpi=170)
    plt.close(fig)
    stages = [("preparation_seconds", "Geometry / matrices / factors"), ("test_build_seconds", "Apply + QR (median of 3)"),
              ("test_diagnostic_seconds", "Test diagnostics"), ("assembly_seconds", "Reduced assembly"),
              ("eigensolve_seconds", "Eigensolve"), ("validation_seconds", "Field validation")]
    costs = [c for c in scored if c["case_id"] != "galerkin"]
    common = sum(summary[k] for k in ("context_seconds", "native_assembly_seconds", "reference_beta_check_seconds"))
    fig, ax = plt.subplots(figsize=(10, 4.8)); x = np.arange(len(costs)); bottom = np.full(len(costs), common)
    ax.bar(x, bottom, label="Shared setup + reference beta")
    for key, label in stages:
        values = [c[key] for c in costs]; ax.bar(x, values, bottom=bottom, label=label); bottom += values
    ax.set_xticks(x, labels[1:], fontsize=9); ax.set_ylabel("Measured current-stage time (seconds)")
    ax.set_ylim(0, max(bottom)*1.2); ax.set_title("Includes first preparation and validation; historical trial data reused")
    for i, v in enumerate(bottom): ax.text(i, v+.12, f"{v:.2f}", ha="center")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8); ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    for ext in ("png", "svg"): fig.savefig(OUT / f"figures/cost.{ext}", dpi=170)
    plt.close(fig)
    costs_table = "| 方法 | 准备 | 作用＋QR | 求谱 | 阶段合计 | 复用准备后合计 |\n| --- | ---: | ---: | ---: | ---: | ---: |\n"
    for c in scored:
        costs_table += f"| {LABELS[c['case_id']]} | {c['preparation_seconds']:.3f} | {c['test_build_seconds']:.3f} | {c['eigensolve_seconds']:.3f} | {c['measured_stage_fresh_seconds']:.3f} | {c['measured_stage_cached_seconds']:.3f} |\n"
    text = """# 这一轮：局部计算还不能替代精确测试空间

E048完成1次运行、9个预设候选，累计115次实际运行；没有训练新网络。原114次运行、文献和P001方案保持原样。实验从北京时间2026-12-04 23:59:43运行到2026-12-05 00:00:33，编号保留启动时的日期。

这次检查的是：上一轮有效、但需要全局求解的测试空间，能否改用几个小区域的计算来构造。结论是，本轮六个局部候选没有一个同时满足精度和根数要求，也没有得到计算加速。失败结果已经全部保存。

## 用一句话理解这次改了什么

电场仍由原来的576个系数组合出来，这部分没有变。我们只改变“用哪些方向检查Maxwell方程”，从而改变求这些系数的小矩阵。测试方向本身不是新的电场未知量。

将立方体分成8块，各块求一次局部伴随方程；分别试了无重叠、向外扩展1/4两种补丁。再各自加入20维或122维的粗网格修正，帮助不同区域交换信息。不是反复迭代到全局方程精确收敛。

## 所有候选的结果

""" + table(cases) + r"""

η=k²。目标是最大η误差≤0.1%、双场空间误差≤1%，5个参考根全部匹配且没有额外根。误差相对于同一细网格有限元解；双场指标是H(curl)根簇子空间的最大主角正弦，衡量整个电场模式空间的偏离，不是逐点或幅值相对误差。

![场与特征值误差](figures/accuracy.png)

“重叠＋122维粗修正”找到了5个对应根，也没有额外根，但最大η误差为0.1199%，场空间误差为6.6139%，都未达到目标。它比原投影的7.4927%场误差略好，并消除了本例的4个额外根；距离精确测试的0.7954%还有明显差距。

## 三个无重叠方案为什么没有继续求谱

576个待求系数需要576个独立测试方向。无重叠方案实际只有495个；增加20维、122维粗空间后分别为498个、521个。这三个方案在求谱前就按预定规则判失败，没有随机补方向凑到576维。

无重叠局部空间的联合维数只有528，即使允许其中任意组合也不足576；再加20维粗空间，最多548维，仍不够。这是可直接证明的维数障碍。加122维后，上界虽不再排除成功，本次一次局部作用仍没有生成足够独立方向。

有重叠时，所有局部空间合起来能覆盖866维完整约束空间，生成的测试矩阵也有576列独立方向，却仍有明显场误差。因此本例同时暴露了“方向不足”和“方向足够但组合不准确”两类问题，不能统一归因于网络不够大。

## 粗网格修正满足一个条件，不代表整个谱就正确

我们独立核对局部基的支撑、共享切向迹、梯度约束、粗细网格延拓，以及粗空间残差为零的恒等式。原运行中两个有重叠粗修正方案的粗空间相对残差约为8.3×10⁻¹⁸、3.5×10⁻¹⁷，但场误差仍为12.24%、6.61%；20维粗修正还出现了1个额外根。

所以粗修正的代数恒等式本身正确，但不足以保证整个区域的特征值和电场准确。[完整理论](reports/E048_report_r1.md)分别写出成立的条件式命题与尚未证明的谱保证。

## 这次有没有更快

没有。以下单位为秒，均为本机小规模开发试验。

""" + costs_table + r"""

阶段合计还包括公共坐标/稀疏装配、β参考检查、测试诊断、小矩阵装配和完整场验证；不能把准备、作用和求谱三列直接相加当成合计。后一个合计复用公共准备、几何和因子，但保留测试诊断与场验证。所有构造都重复3次，取“作用＋QR”的中位数；求谱/准备只测一次，未作计时显著性检验。

稀疏精确参考约7.19秒，三个进入求谱的局部候选约8.46—8.57秒，且都没有通过精度。稀疏与稠密精确测试得到的Y相对差约1.62×10⁻¹⁴，场与谱结果一致；保留两者避免仅与慢的稠密实现比较。

![分项阶段成本](figures/cost.png)

这里比较的是复用已有576维试探空间后的这一阶段，教师生成、历史基构造和训练费用不在这些时间里。原始费用来源见E044/E045档案；本轮总工作计时49.15秒，包含构造重复、全部候选和运行内写盘，不等于单个候选的部署时间。大矩阵写盘另列，不放入算法分项。当前以稠密866维坐标验证数学构造，局部块虽小，坐标转换、局部基及求谱仍有成本；未实现大规模稀疏局部部署。也没有证明相对完整有限元求谱的加速。

## 研究下一步怎样调整

保持576个电场系数不变，先检查局部测试空间还缺多少个关键的全局方向。如果只差少量方向，再研究用局部物理计算加少量可学习的全局修正来构造测试基；如果需要大量方向，就应调整空间设计，不急着训练。

这一步先用已有精确测试参考作离线诊断，回答“是否有小规模修正的可能”，不能作为在线算法成绩。[下一步的定义、证明和停止条件](next_step.md)已写清，尚未执行。U1继续，U2选组和U3训练未开始；复杂几何、细网格扩展和连续谱理论也仍待验证。

## 完整资料与复现

- [E048自包含技术报告，含全部公式、假设和证明](reports/E048_report_r1.md)
- [九个候选完整数据](all_cases.csv)、[本轮摘要](summary.json)
- [独立复核结果](validation.json)、[后处理来源](postprocess_provenance.json)、[文件哈希](manifest.sha256)
- [冻结配置和全部原始结果](../../experiments/E048_local_test_spaces/runs/E048-20261204-001/)

报告中把本次反例与未来假设分开。局部方法、粗空间和平衡修正都是已有方法思想，本次还没有形成可宣称原创且有效的新算法。
"""
    (OUT / "README.md").write_text(text)
    status = read(RUN / "status.json"); prov = read(RUN / "provenance.json")
    zone = timezone(timedelta(hours=8))
    begin, end = [datetime.fromisoformat(status[k]).astimezone(zone).isoformat() for k in ("started_at_utc", "ended_at_utc")]
    prefix = "../../../experiments/E048_local_test_spaces/runs/E048-20261204-001"
    report = f"""# E048完整技术报告，整理版r1

这是原始运行结束后的自包含整理，保留原始运行不变。状态completed；结论{summary['outcome']}。三个候选的秩失败是按规则记录的实验负结果，不是被删除的运行。

北京时间{begin}至{end}。基线提交{prov['code_commit']}加运行前逐字代码快照；{prov['cpu_count']}个可见CPU，BLAS/OMP/MKL单线程，float64/complex128，进程峰值内存{prov['peak_rss_kib']} KiB。依赖版本：{json.dumps(prov['dependencies'], ensure_ascii=False)}。

[配置]({prefix}/config.json)、[输入与环境]({prefix}/provenance.json)、[状态]({prefix}/status.json)、[全部输入输出清单]({prefix}/output_manifest.json)、[代码与理论快照哈希]({prefix}/snapshot_manifest.json)。原输出清单SHA-256：{sha(RUN/'output_manifest.json')}。原运行报告SHA-256：{sha(RUN/'report.md')}。

## 问题、冻结协议和原始执行记录

""" + (RUN / "report.md").read_text()
    report += "\n\n## 全部结果与成本\n\n" + table(cases) + "\n单位为秒。\n\n" + costs_table
    report += f"\n总工作计时{summary['total_seconds']:.6f}秒；不把复用历史教师和基的费用当作零。三个秩失败保留完整Y、奇异值与计时，不计算无定义的场/根误差。完整逐项数值在[metrics]({prefix}/metrics)和[保存的谱、场、局部与粗空间]({prefix}/artifacts)。两场指标、公共相位和完整弱残差均未省略。\n"
    report += "\n解释：固定Q表示上限约0.7954%，精确测试达到该量级；所有6个局部候选未达联合门槛。粗空间残差恒等式与局部全空间覆盖均不足以保证目标场准确。不把本次固定开发点结论扩展到所有局部方法。下一步是离线检查缺失测试方向的可压缩性，尚未运行，不训练。\n"
    report += "\n## 完整理论附件原文\n\n所有命题是标准条件式代数证明，状态P-conditional；局部统一稳定分解、低秩可压缩性、谱完整性、连续极限和加速仍为O-open。原U0-C排版漏加号以20号附件校勘为准，冻结原件不回写。\n"
    names = ["21_u1_local_test_spaces.md", "20_u1_field_metrics.md", "18_u1_projection_stability.md",
             "15_u0_structure_and_sensitivity.md", "16_u1_local_space_pilot.md", "04_discrete_reference_theory.md"]
    for name in names:
        report += f"\n原件{name}，SHA-256 {sha(RUN/'theory_snapshot'/name)}。\n\n" + (RUN / "theory_snapshot" / name).read_text()
    report = report.replace("](theory_snapshot/", f"]({prefix}/theory_snapshot/")
    (OUT / "reports/E048_report_r1.md").write_text(report)
    dump(OUT / "postprocess_provenance.json", dict(script="scripts/build_u1_local_test_report.py", script_sha256=sha(__file__),
         source_run_manifest_sha256=sha(RUN / "output_manifest.json"), type="saved-output tables and figures; no new numerical candidate",
         figures={"accuracy": "metrics/cases.csv: 100 times gap and relative eta error; rank failures omitted from bars, retained in table",
                  "cost": "metrics/cases.csv and summary.json: frozen per-stage components including common setup"}))
    dump(OUT / "summary.json", dict(new_runs=1, cumulative_runs=115, candidate_count=9, scored_cases=6,
         rank_failure_cases=summary["failed_candidates"], local_accuracy_success_cases=[], cost_potential_cases=[],
         new_training=False, U2_started=False, U3_started=False, stage="U1: missing test directions and economical coupling remain"))
    print("Built E048 tables, self-contained report and two PNG/SVG figures.")


if __name__ == "__main__": main()
