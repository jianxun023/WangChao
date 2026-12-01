"""Publish current sixth-round documentation without changing historical runs."""
import csv
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def main():
    s=json.loads((ROOT/'research/results/stage6_summary.json').read_text());agg={r['arm']:r for r in s['aggregate']}
    arms=('reset_high','reset_low','carry_high','carry_low');labels=('RH','RL','CH','CL')
    def value(arm,key):
        x=agg[arm][key+'_mean'];return 'NA' if x is None else f'{100*x:.3f}%'
    metrics='；'.join(f'{label}：源{value(arm,"max_relative_source_error_X")}、η{value(arm,"max_matched_relative_eta_error")}' for arm,label in zip(arms,labels))
    conclusion=f"验证选择{s['selected_arm']}。新源与持续谱的五种子平均最大相对误差为{metrics}。五根全部≤0.1%且无额外根为{s['all_five_strict_roots_success_count']}/20候选；额外根模型{s['extra_prediction_models']}/20。"
    loss_note=f"最后共同目标高于初始的数量：{s['final_own_loss_worse_than_initial_by_arm']}。"
    (ROOT/'README.md').write_text(f'''# 三维 Maxwell 传输特征值研究

研究结构保持的神经降阶方法。当前见 [第六轮研究报告](research/results/stage6_report.md)：固定物理残差和谱点，独立比较清零/保留AdamW完整状态与高/低学习率幅度。{conclusion}

第六轮新增18次实际运行：预检1、训练15、统一新验证1、冻结测试1；另复用5个第五轮RH历史模型，20候选及5初始/POD共26空间统一评价。累计96次运行。{loss_note} 全部主模型固定最后500步，最优自身目标仅诊断；保留全部负结果、额外根和原始数据。

[完整研究档案](research/README.md) 包含方程、理论台账、实验登记和每次不可变证明附件。新增N12的AdamW一步代数及裁剪反例、N13带Lipschitz假设的局部下降充分条件；不宣称全局优化或连续谱认证。历史 [第五轮](research/results/stage5_report.md)、[第四轮](research/results/stage4_report.md)、[第三轮](research/results/stage3_report.md)、[第二轮](research/results/stage2_report.md)、[第一轮](research/results/stage1_report.md) 保持原样。

代码、权重/优化器、501点曲线、配对/二因素统计、谱/极点/场及SHA-256均上传，见 [发布说明](research/PUBLICATION.md)。RH历史训练成本和11个不变谱文件复用明确标注；所有新源量重算。逆加权边界目标留为E041独立实验，尚未运行；完整VSR、FiLM/FNO/PENN比较与跨网格泛化未完成。

依赖见requirements-reference.txt、requirements-neural.txt，复现入口见报告。reference/保留原MATLAB资料，上游提交2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支research/maxwell-stage6，基于第五轮72c3fdc；前78次归档不变。
''')
    p=ROOT/'research/README.md';text=p.read_text().replace('版本 v0.6','版本 v0.7')
    a=text.index('本档案保存');b=text.index('\n\n建议按以下顺序',a)
    text=text[:a]+f"本档案保存研究目标、条件式理论、开放问题与实验记录。累计96次，首先阅读 [第六轮报告](results/stage6_report.md)。第六轮新增18次实际运行，另复用5个历史RH候选，26空间统一评价。{conclusion} {loss_note} 历史 [第五轮](results/stage5_report.md)、[第四轮](results/stage4_report.md)、[第三轮](results/stage3_report.md)、[第二轮](results/stage2_report.md)、[第一轮](results/stage1_report.md) 保持原样。当前结论限于固定离散问题与训练协议。"+text[b:]
    text=text.replace('研究暂定题目为','13. [优化器状态/学习率二因素与N12/N13](13_optimizer_restart_experiment.md) 包含固定目标协议、完整AdamW公式、裁剪反例、局部下降条件及证明。\n\n研究暂定题目为')
    text=text.replace('分支 research/maxwell-stage5，基线为第四轮提交 60b5944','分支 research/maxwell-stage6，基线为第五轮提交 72c3fdc');p.write_text(text)
    p=ROOT/'research/01_research_plan.md';text=p.read_text().replace('研究方案 v0.6','研究方案 v0.7');i=text.index('\n## ')
    text=text[:i]+'\nv0.7 依据第六轮E038P/E038/E038V/E039的18次新增运行。'+conclusion+' '+loss_note+' 本轮完成优化协议消融；原E038中的逆加权边界目标拆分为后续E041独立研究，尚未执行。详见results/stage6_report.md。\n\n'+text[i:]
    text=text.replace('实际状态以 experiment_register.csv 为准。当前完成 E000/E010/E020、E029/E030/E031 和 E032P/E032/E033，共 39 次运行。','实际状态以 experiment_register.csv 为准。当前完成六轮共96次实际运行，复用历史模型不重复登记为新增运行。')
    text=text.replace('| E038 | 优化重启与逆加权边界目标，计划 | N10、N11、T6 | 分离优化协议和目标的作用 |','| E038 | 固定残差目标的优化器状态/学习率二因素，已完成 | N12、N13、N5 | 15新增训练、5历史RH；500步主模型，新验证后冻结 |\n| E039 | 新源/持续谱评价，已完成 | N3、N5、N12、N13 | 26空间；15新谱、11复用；配对差、额外根与完整残差 |\n| E041 | 固定优化协议的边界Frobenius/逆加权目标，计划 | N10、N11、T6 | 独立控制目标与信息预算，另留新测试 |');p.write_text(text)
    p=ROOT/'research/02_theory_ledger.md';text=p.read_text().replace('台账 v0.6','台账 v0.7');i=text.index('## 0.')
    text=text[:i]+'v0.7 新增 [N12/N13完整公式与证明](13_optimizer_restart_experiment.md)：AdamW完整状态的一步代数、梯度裁剪不保证下降的一维反例、带明确Lipschitz假设的局部下降充分条件。状态P-conditional，标准有限维推导，不宣称原创；实际L与完整更新线段的光滑域未认证。\n\n第六轮数值状态：'+conclusion+' '+loss_note+' 这些不构成连续谱或全局优化定理。\n\n'+text[i:];p.write_text(text)
    p=ROOT/'AGENTS.md';lines=p.read_text().splitlines()
    for i,line in enumerate(lines):
        if line.startswith('- 当前结果见'):
            lines[i]='- 当前结果见 research/results/stage6_report.md。第六轮固定残差/谱点，比较完整AdamW状态与学习率幅度；新增18次、累计96次。'+conclusion+' '+loss_note+' RH5个模型复用第五轮，历史训练成本保留；15新训练，主模型全部最后500步，最优仅诊断。下一步E041在明确固定的优化协议下比较边界Frobenius与逆加权目标，保持信息预算；不要从本轮直接归因第五轮TV额外根。新一轮若用本轮测试调参需改为开发点并另留新测试；已知谱仍为持续基准。前78次归档不变，有限点/浮点证据不是全轮廓或连续谱认证。'
    p.write_text('\n'.join(lines)+'\n')
    p=ROOT/'research/CHANGELOG.md';text=p.read_text();entry=f'''## v0.7，2026-12-01

- E038P预检、E038的15次新训练、E038V统一验证、E039冻结评价，共新增18次，累计96次。
- 固定残差目标/谱点/权重起点，比较清零或保留完整AdamW状态与十倍学习率幅度；RH5个历史模型不重训、不重复计次。
- {conclusion} {loss_note}
- 新增N12/N13完整公式/假设/证明；保留全部曲线、优化器计数、原始梯度/更新、二因素统计、根/极点/场。
- 前78次及前五轮报告字节不变，11个不变谱精确复用；新源全部重算。第五轮发布材料保存为releases/stage5_*。
- E041将独立比较边界Frobenius和逆加权目标，本轮未执行。

''';p.write_text(text.replace('# 研究档案变更\n\n','# 研究档案变更\n\n'+entry,1))
    p=ROOT/'research/experiment_register.csv'
    with p.open() as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
    completed=[r for r in rows if r['status']=='completed'];planned=[r for r in rows if r['status']!='completed' and r['experiment_id']!='E038']
    groups=[('E038P_restart_preflight','E038P','优化器状态与学习率单步预检'),('E038_restart_training','E038','固定物理目标的优化重启二因素训练'),
        ('E038V_restart_validation','E038V','二因素候选统一新验证'),('E039_restart_evaluation','E039','冻结源/边界/持续谱评价')]
    for group,eid,title in groups:
        for run in sorted((ROOT/'research/experiments'/group/'runs').glob('*')):
            assert json.loads((run/'status.json').read_text())['state']=='completed';cfg=json.loads((run/'config.json').read_text())
            note=f"{cfg['arm']};seed={cfg['seed']};最后500步;最优仅诊断" if eid=='E038' else '完整公式证明、原始结果与哈希保留'
            completed.append(dict(experiment_id=eid,run_id=run.name,title=title,status='completed',outcome='trained_full_rank' if eid=='E038' else 'completed_all_results_retained',
                theory_ids='N3;N5;N8;N12;N13',report_path=str((run/'report.md').relative_to(ROOT/'research')),notes=note))
    planned.insert(0,dict(experiment_id='E041',run_id='',title='固定优化协议下边界Frobenius与逆加权目标独立消融',status='planned',outcome='not_evaluated',theory_ids='N10;N11;T6',report_path='',notes='相同信息预算；新预注册及新测试；尚未执行'))
    with p.open('w',newline='') as f:writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(completed+planned)
    (ROOT/'research/PUBLICATION.md').write_text(f'''# 第六轮实验结果发布说明

2026-12-01（Asia/Shanghai）。仓库jianxun023/WangChao，分支research/maxwell-stage6，基于第五轮提交72c3fdc7e5853c449f9b60c38f08f5f9917e3add。

新增第六轮报告、PNG/SVG、逐种子/曲线/配对/二因素/首步/额外根CSV；E038P预检、E038的15次训练、E038V新验证、E039的26空间评价，共18次，累计96次。RH5个历史模型不重复计为新运行。前78次及旧报告字节不变。

{conclusion} {loss_note} 主模型全部最后500步，诊断最优不替换主评价。RH历史成本、POD与前轮训练保留，11个不变谱文件逐字节复用E037；所有新源量重算。N12/N13的完整公式、假设和证明随每次新运行归档。

主/最优/最后权重、优化器初始/最终状态、501点曲线、11点秩/稳定性、单步梯度/增量、完整谱/极点/场、配置、日志及输入输出哈希均入库。逆加权目标留为E041，未执行。

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage6_archive.py
```

校验覆盖96次归档、20主/诊断最优损失与边积分重载、15新模型优化器初始/最终状态、冻结先于测试、11个谱字节复用、配对/二因素统计、链接和登记。见results/stage6_validation.json及publication_validation.json。这些不是Lipschitz常数、全轮廓或连续谱证书。

历史发布说明/验证/清单保存在releases/stage1_*至stage5_*，应在各自历史提交中复核。不上传虚拟环境、字节码、字体缓存、重复ZIP。当前入口为 [第六轮报告](results/stage6_report.md)。
''')
    print(conclusion);print(loss_note)


if __name__=='__main__':main()
