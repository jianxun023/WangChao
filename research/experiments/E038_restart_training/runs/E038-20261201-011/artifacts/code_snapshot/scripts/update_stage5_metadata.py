"""Update current documentation after the fifth round, preserving historical runs."""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    s=json.loads((ROOT/'research/results/stage5_summary.json').read_text());agg={r['arm']:r for r in s['aggregate']}
    arms=('residual_upper','residual_spread','boundary_upper','boundary_spread');labels=('RU','RV','TU','TV')
    def value(arm,key):
        v=agg[arm][key+'_mean'];return 'NA' if v is None else f'{100*v:.3f}%'
    results='；'.join(f'{label}：源{value(arm,"max_relative_source_error_X")}、边界{value(arm,"max_relative_boundary_operator_error")}、η{value(arm,"max_matched_relative_eta_error")}' for arm,label in zip(arms,labels))
    conclusion=f"验证选择为{s['selected_physics_arm']}。三个新源点与已知持续谱的五种子平均最大相对误差：{results}。新20模型中，五根全部达到0.1%且无额外根为{s['all_five_strict_roots_success_count']}/20。TV有{s['extra_prediction_model_count_by_arm']['boundary_spread']}/5模型出现额外根，种子102/103/105分别多出3/1/1根；匹配误差不包含这些额外根。"
    (ROOT/'README.md').write_text(f"""# 三维 Maxwell 传输特征值研究

研究结构保持的神经降阶方法，基于Maxwell数值计算论文与任务型神经元论文。

当前结果见 [第五轮研究报告](research/results/stage5_report.md)：用等数量谱点分布U/V与物理残差R/边界目标T作二因素对照，20模型全部固定评价第500步，包含26空间统一评价。{conclusion}

完整方案、定理/引理证明和全部记录见 [研究档案](research/README.md)。历史报告：[第四轮](research/results/stage4_report.md)、[第三轮](research/results/stage3_report.md)、[第二轮](research/results/stage2_report.md)、[第一轮](research/results/stage1_report.md)。上传范围与校验见 [发布说明](research/PUBLICATION.md)。

已实现Nédélec参考、直接传输谱、阻抗源算子、边界保留POD、实值兼容神经空间、可微Schur求解、完整残差/自适应方向和全阶训练教师辅助的边界源差目标。N10说明同空间降阶对偶残差退化，N11给出点态逆扰动界；完整公式/假设/证明随运行归档。

累计78次独立运行，前四轮56次字节不变。主/诊断最优/最后权重、优化器、曲线、二因素配对差、原始谱/场/极点和哈希完整保留。有限点或浮点诊断不等于连续谱/全轮廓认证。完整VSR、FiLM/FNO/PENN比较、跨网格泛化未执行。

依赖见requirements-reference.txt与requirements-neural.txt，复现命令见阶段报告。reference/保存原MATLAB网格/源码，上游提交2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支research/maxwell-stage5，基于第四轮60b5944；历史provenance不回写。
""")
    path=ROOT/'research/README.md';text=path.read_text().replace('版本 v0.5','版本 v0.6')
    a=text.index('本档案保存');b=text.index('\n\n建议按以下顺序',a)
    text=text[:a]+f"本档案保存研究目标、条件式理论、开放问题与实验记录。累计78次：首轮5次，第二至四轮各17次，第五轮22次。首先阅读 [第五轮报告](results/stage5_report.md)。{conclusion} 历史 [第四轮](results/stage4_report.md)、[第三轮](results/stage3_report.md)、[第二轮](results/stage2_report.md)、[第一轮](results/stage1_report.md) 保持原样。边界目标使用全阶训练教师，成本与信息用途单列；所有结论限于当前离散矩阵及算法。"+text[b:]
    text=text.replace('研究暂定题目为','12. [谱参数覆盖、边界目标与N10/N11](12_spectral_coverage_goal_experiment.md) 包含二因素方案、全对偶残差恒等式、同空间退化、点态逆扰动界和完整证明。\n\n研究暂定题目为')
    text=text.replace('分支 research/maxwell-stage4，基线为第三轮提交 0ef7d9d','分支 research/maxwell-stage5，基线为第四轮提交 60b5944');path.write_text(text)
    path=ROOT/'research/01_research_plan.md';text=path.read_text().replace('研究方案 v0.5','研究方案 v0.6');i=text.index('\n## ')
    text=text[:i]+'\nv0.6 依据第五轮E036P/E036/E037的22次新增运行。'+conclusion+' 详见results/stage5_report.md。下一步E038独立检查优化重启协议与逆加权边界目标，尚未执行；不把优化未达性当作目标或表达空间无效。\n\n'+text[i:]
    text=text.replace('| E036 | 边界源差的原/对偶目标与谱敏感性，计划 | RCP3、T6、N5 | 避免把体源残差下降直接当作谱精度保证；新划分、重根按簇处理 |','| E036 | 谱点分布与边界目标二因素训练，已完成 | RCP3、N5、N10、N11 | 20配对模型、等节点预算、统一最后步，保留优化退化 |\n| E037 | 冻结源/边界/持续谱评价，已完成 | N3、N10、N11 | 26空间，新源点，谱参数/目标简单效应及交互 |\n| E038 | 优化重启与逆加权边界目标，计划 | N10、N11、T6 | 独立控制优化协议与目标，不从测试重选最好状态 |')
    # The previous plan may include the explicit spectral-coverage prefix.
    text=text.replace('| E036 | 谱参数覆盖、边界源差的原/对偶目标与谱敏感性，计划 | RCP3、T6、N5 | 避免把体源残差下降直接当作谱精度保证；新划分、重根按簇处理 |','| E036 | 谱点分布与边界目标二因素训练，已完成 | RCP3、N5、N10、N11 | 20模型、等节点预算、统一最后步，保留优化退化 |\n| E037 | 冻结源/边界/持续谱评价，已完成 | N3、N10、N11 | 26空间，新源点，简单效应及交互 |\n| E038 | 优化重启与逆加权边界目标，计划 | N10、N11、T6 | 分离优化协议和目标的作用 |')
    path.write_text(text)
    path=ROOT/'research/02_theory_ledger.md';text=path.read_text().replace('台账 v0.5','台账 v0.6');i=text.index('## 0.')
    text=text[:i]+"v0.6 新增 [N10/N11完整证明](12_spectral_coverage_goal_experiment.md)：全对偶矩阵残差恒等式、同Galerkin空间降阶对偶指标退化，以及边界Frobenius误差到点态逆扰动的条件式界。状态P-conditional，标准有限矩阵推导，不宣称原创。轮廓推论仍需T4全部额外前提，平均训练损失不能替代。\n\n第五轮数值状态："+conclusion+" 二因素简单效应、平均主效应与交互都保留，不把当前优化协议下的观察写成全局可达性或连续谱定理。\n\n"+text[i:];path.write_text(text)
    path=ROOT/'AGENTS.md';lines=path.read_text().splitlines()
    for i,line in enumerate(lines):
        if line.startswith('- 当前结果见'):
            lines[i]='- 当前结果见 research/results/stage5_report.md。第五轮完成20模型的谱点分布/目标二因素实验和26空间评价，累计78次运行。'+conclusion+' 主模型固定第500步，自身最优仅诊断；保留退化及初始基线。下一轮E038须独立控制优化重启协议与逆加权边界目标。边界目标使用全阶训练教师，完整成本/信息用途需保留。前五轮测试若用于调参须转开发集，已知谱为持续基准；有限点罚项/浮点极点诊断不是全域或连续谱认证。'
    path.write_text('\n'.join(lines)+'\n')
    path=ROOT/'research/CHANGELOG.md';text=path.read_text();entry=f"""## v0.6，2026-12-01

- E036P预检、E036四组20次训练、E037的26空间评价，共新增22次，累计78次。
- 采用等数量谱点分布与残差/边界目标的二因素设计，统一最后500步；保存全部配对简单效应、平均主效应与交互。
- {conclusion}
- 新增N10全对偶恒等式及同空间退化、N11点态逆扰动界的完整公式/假设/证明。边界目标有全阶教师，不冒称无教师训练。
- 末步自身目标高于初始的数量：{s['final_own_loss_worse_than_initial_by_arm']}；负结果、初始和诊断最优状态全部保留。
- 旧56次归档与旧报告不变，六个不变谱文件逐字节复用E035；新源误差全重算。发布历史保存为releases/stage4_*。
- 下一步E038研究优化重启与逆加权边界目标的受控消融，尚未运行。

""";path.write_text(text.replace('# 研究档案变更\n\n','# 研究档案变更\n\n'+entry,1))
    path=ROOT/'research/experiment_register.csv'
    with path.open() as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
    completed=[r for r in rows if r['status']=='completed'];planned=[r for r in rows if r['status']!='completed' and r['experiment_id']!='E036']
    for group,eid,title in [('E036P_goal_preflight','E036P','谱覆盖和边界目标精确求导预检'),('E036_goal_training','E036','谱点分布与边界目标二因素训练'),('E037_goal_evaluation','E037','冻结源边界与持续谱统一评价')]:
        for run in sorted((ROOT/'research/experiments'/group/'runs').glob('*')):
            assert json.loads((run/'status.json').read_text())['state']=='completed';cfg=json.loads((run/'config.json').read_text())
            note=f"{cfg['arm']};seed={cfg['seed']};主模型固定第500步;最优仅诊断" if eid=='E036' else '完整公式证明、原始结果、失败及哈希保留'
            completed.append(dict(experiment_id=eid,run_id=run.name,title=title,status='completed',outcome='trained_full_rank' if eid=='E036' else ('implementation_checks_passed' if eid=='E036P' else 'evaluated_all_results_retained'),theory_ids='N3;N5;N8;N10;N11;RCP3',report_path=str((run/'report.md').relative_to(ROOT/'research')),notes=note))
    planned.insert(0,dict(experiment_id='E038',run_id='',title='优化重启与逆加权边界目标受控消融',status='planned',outcome='not_evaluated',theory_ids='N10;N11;T6',report_path='',notes='分别控制优化协议与目标；新划分，重根按簇；尚未执行'))
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(completed+planned)
    (ROOT/'research/PUBLICATION.md').write_text(f"""# 第五轮实验结果发布说明

2026-12-01（Asia/Shanghai）。仓库jianxun023/WangChao，分支research/maxwell-stage5，基于第四轮提交60b5944dbf59c890a2a03e726c55a00685555b2f。

新增第五轮报告、PNG/SVG、全部逐种子/汇总/配对/二因素CSV；E036P预检、E036的20次训练、E037的26空间评价，共22次。累计78次，旧56次和旧报告字节不变。N10/N11的完整公式、假设和证明随每次运行不可变归档。

{conclusion} 主模型全部固定第500步，诊断最优状态不偷换主评价；所有负结果保留。教师辅助的边界目标、共享缓存、初始POD及前轮训练的成本和信息用途明确记录。

原始缓存分五文件、主/最优/最后权重与优化器、501训练目标、11交叉诊断、全谱/极点/场、配置、日志及输入输出哈希直接入库。六个不变谱文件逐字节复用E035，新源全部重算。持续参考谱不是未知谱测试。

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage5_archive.py
```

验证核对78次归档、20个主/最优模型重载后的边积分和损失、固定最后步规则、统一代码/配对初始权重、冻结早于测试、缓存谱字节、配对/二因素统计、链接和登记表。见results/stage5_validation.json与publication_validation.json。均为归档和实现验证，不是连续谱或全轮廓认证。

Git基线加执行源码全文/哈希共同记录，不仅依赖未提交diff。不上传重复ZIP、虚拟环境、字节码或字体缓存。历史发布说明/验证/清单在releases/stage1_*至stage4_*，应在各自历史提交中复核。当前入口为 [第五轮报告](results/stage5_report.md)。
""")
    print(conclusion)


if __name__=='__main__':main()
