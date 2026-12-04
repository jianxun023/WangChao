"""Update current entry points while preserving historical experiments and reports."""
import csv,json,shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    result=json.loads((ROOT/'research/results/stage7_summary.json').read_text())
    date=result['completed_date_local']
    agg={r['arm']:r for r in result['aggregate']}
    def value(arm,key,scale=100):
        x=agg[arm][key+'_mean'];return '不可用' if x is None else f'{scale*x:.3f}'
    conclusion=(f"本轮没有得到整体更好的方案。新验证按原定规则选择逆加权组。直接边界拟合：平均最大源误差{value('boundary','max_relative_source_error_X')}%，"
        f"最大匹配η误差{value('boundary','max_matched_relative_eta_error')}%；逆加权边界拟合：分别为"
        f"{value('inverse','max_relative_source_error_X')}%和{value('inverse','max_matched_relative_eta_error')}%。"
        f"五根全部达到0.1%且无额外根的模型为{result['all_five_strict_roots_success_count']}/10；"
        f"有额外根的模型为{result['extra_prediction_models']}/10。逆加权虽在五个种子上都减小有限点逆扰动，"
        f"但相对历史残差模型，五个种子的源误差和两场H(curl)空间距离都更大。")
    next_step='下一步E043先诊断单根/双根簇的左右核方向和局部敏感性，再决定如何改训练目标；尚未执行，不能宣称已经找到误差原因。'
    p=ROOT/'research/experiment_register.csv'
    with p.open() as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
    if not any(r['run_id'].startswith('E041P-') for r in rows):
        previous=[r for r in rows if r['status']=='completed'];planned=[r for r in rows if r['status']!='completed' and r['experiment_id']!='E041']
        assert len(previous)==96
        groups=[('E041P_inverse_preflight','E041P','核对逆加权损失、梯度与场比较'),
                ('E041_inverse_training','E041','固定低学习率比较两种边界目标'),
                ('E041V_inverse_validation','E041V','新验证点选组并冻结'),
                ('E042_inverse_evaluation','E042','新源、持续谱和两场子空间评价')]
        for folder,eid,title in groups:
            for run in sorted((ROOT/'research/experiments'/folder/'runs').glob('*')):
                status=json.loads((run/'status.json').read_text());assert status['state']=='completed'
                cfg=json.loads((run/'config.json').read_text());summary=json.loads((run/'metrics/summary.json').read_text())
                note=f"{cfg['arm']};seed={cfg['seed']};同一起点;低学习率;最后500步" if eid=='E041' else '完整数学附件、原始结果和哈希；同网格场簇比较'
                previous.append(dict(experiment_id=eid,run_id=run.name,title=title,status='completed',
                    outcome=summary.get('outcome','completed_all_results_retained'),theory_ids='N14;N15;N3;N5;N8;N12;N13',
                    report_path=str((run/'report.md').relative_to(ROOT/'research')),notes=note))
        assert len(previous)==109
        if not any(r['experiment_id']=='E043' for r in planned):
            planned.append(dict(experiment_id='E043',run_id='',title='检查根簇的误差方向与局部敏感性',status='planned',
                outcome='not_executed',theory_ids='T6;N15;待补簇扰动假设与证明',
                report_path='experiments/E043_root_sensitivity/plan.md',notes='仅后续方向；执行前冻结完整理论和数值协议；已知根作开发数据'))
        with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(previous+planned)
    (ROOT/'README.md').write_text(f'''# 三维 Maxwell 传输特征值研究

我们用神经网络学习低维空间，再通过Maxwell方程计算传输特征值和两组向量场。最终目标包括谱精度、漏根/额外根、场质量和完整计算成本。

当前先看[第七轮通俗总结](research/results/stage7_plain_summary.md)，完整数据与解释见[第七轮报告](research/results/stage7_report.md)。{conclusion}

本轮固定已经选好的低学习率、相同五个起点和500步预算，比较直接边界拟合与逆加权边界拟合。新增13次运行，其中10次训练；累计109次运行。新增两个电场的单根/重根簇子空间比较，结果以同网格全阶场为参考，不冒充连续精确解。

{next_step} 具体理由见[下一轮准备说明](research/experiments/E043_root_sensitivity/plan.md)。

[研究档案](research/README.md)保存全部方程、证明、方案、运行记录与原始文件；[本轮完整方案](research/14_inverse_weighted_goal_experiment.md)包含N14/N15的假设、证明和有限点反例。普通线性代数结果不宣称原创。

前六轮报告和96次原始运行不改动。完整复现及发布范围见[发布说明](research/PUBLICATION.md)。当前分支research/maxwell-stage7，起点提交8751b31；不把历史教师、POD和暖启动训练计为零成本，也未宣称整体加速或全轮廓认证。
''')
    p=ROOT/'research/README.md';s=p.read_text().replace('版本 v0.7','版本 v0.8')
    s=s.replace('更新日期 2026-12-01',f'更新日期 {date}')
    start=s.index('本档案保存');end=s.index('\n\n建议按以下顺序',start)
    s=s[:start]+f'本档案保存全部研究目标、数学证明和实验记录。累计109次运行，先读[第七轮通俗总结](results/stage7_plain_summary.md)，再读[完整报告](results/stage7_report.md)。{conclusion} 本轮首次加入同网格两场子空间比较；前六轮报告与96次运行保持原样。'+s[end:]
    if '14. [逆加权' not in s:s=s.replace('研究暂定题目为','14. [逆加权边界目标与两场比较](14_inverse_weighted_goal_experiment.md)保存冻结方案、N14/N15完整证明、反例及解释范围。\n\n研究暂定题目为')
    s=s.replace('分支 research/maxwell-stage6，基线为第五轮提交 72c3fdc','分支 research/maxwell-stage7，起点为精编报告提交 8751b31')
    p.write_text(s)
    p=ROOT/'research/01_research_plan.md';s=p.read_text().replace('研究方案 v0.7','研究方案 v0.8')
    if '\nv0.8' not in s:
        i=s.index('\n## ');s=s[:i]+f'\nv0.8（{date}，北京时间）第七轮完成E041P/E041/E041V/E042共13次运行。'+conclusion+' 两场子空间距离与谱指标一起检查；详细数据见results/stage7_report.md。完整方案与N14/N15证明见14_inverse_weighted_goal_experiment.md。'+next_step+'\n\n'+s[i:]
    s=s.replace('当前完成六轮共96次实际运行','当前完成七轮共109次实际运行')
    s=s.replace('| E041 | 固定优化协议的边界Frobenius/逆加权目标，计划 | N10、N11、T6 | 独立控制目标与信息预算，另留新测试 |',
        '| E041 | 固定低学习率的两种边界目标，已完成 | N14、N10、N11、T6 | 同起点、相同教师、两组五种子 |\n| E042 | 新源/持续谱及两场子空间评价，已完成 | N15、N3、N5 | 21空间；10新谱、11复用；参考场和全部根簇距离 |')
    if '| E043 |' not in s:s=s.replace('| E040 |','| E043 | 单根/双根簇的误差方向与敏感性，计划 | T6、N15；簇扰动理论待补 | 先核对核维数、导数和条件数；不训练、不用单根公式处理双根 |\n| E040 |',1)
    p.write_text(s)
    p=ROOT/'research/02_theory_ledger.md';s=p.read_text().replace('台账 v0.7','台账 v0.8')
    if 'v0.8 新增' not in s:
        i=s.index('## 0.');s=s[:i]+'v0.8 新增[N14/N15完整公式与证明](14_inverse_weighted_goal_experiment.md)：逆加权Frobenius损失的有限点界、参数方向导数和有限节点反例；联合L²/H(curl)场子空间投影差公式及相位不变性。状态P-conditional，标准有限维推导。第七轮实际结果：'+conclusion+' 这些结果不补足连续谱或全轮廓认证条件。\n\n'+s[i:]
    p.write_text(s)
    p=ROOT/'AGENTS.md';lines=p.read_text().splitlines()
    for i,line in enumerate(lines):
        if line.startswith('- 当前结果见'):
            lines[i]='- 当前结果见 research/results/stage7_report.md，简要说明见 stage7_plain_summary.md。第七轮固定同一低学习率/起点/预算，对比两种边界目标；新增13次、累计109次。'+conclusion+' 同时比较两个电场的同网格联合L²/H(curl)单根/重根簇子空间，不能把源误差当场误差。'+next_step+' 主模型固定最后500步；前96次归档不变。新一轮若使用本次测试调参，须改作开发点并另留新测试。有限点和浮点证据不是全轮廓或连续谱认证。'
    p.write_text('\n'.join(lines)+'\n')
    p=ROOT/'research/CHANGELOG.md';s=p.read_text()
    if '## v0.8，' not in s:s=s.replace('# 研究档案变更\n\n',f'# 研究档案变更\n\n## v0.8，{date}，北京时间\n\n- 新增13次运行，累计109次：预检1、训练10、验证1、评价1。\n- {conclusion}\n- 新增N14/N15完整证明、两场子空间比较、全部原始记录与便于阅读的总结。\n- {next_step}\n- 前96次原始运行及前六轮报告不变；11套不变谱/场逐字节复用。\n\n',1)
    p.write_text(s)
    p=ROOT/'research/PUBLICATION.md';backup=ROOT/'research/releases/stage6_PUBLICATION.md'
    if not backup.exists():shutil.copy2(p,backup)
    p.write_text(f'''# 第七轮实验结果发布说明

{date}，北京时间；实验编号中的20261201为UTC日期。仓库jianxun023/WangChao，分支research/maxwell-stage7，基于8751b31。

本轮新增13次实际运行，累计109次。上传本轮方案、完整公式与证明、原始日志、配置、代码快照、理论快照、10组模型和优化器、501步曲线、验证冻结记录、源/谱/场指标、原始谱场及SHA-256。没有覆盖前96次运行或前六轮报告。

结果先看[通俗总结](results/stage7_plain_summary.md)，再看[完整报告](results/stage7_report.md)。[校验记录](results/stage7_validation.json)核对全部归档、模型重载、配对统计、场距离重算及冻结时序。实验完成不等于已达到最终精度要求，具体结论按报告数据解释。

复现使用Python、NumPy、SciPy、PyTorch float64/complex128，依赖见现有requirements文件；Torch两线程、BLAS一线程。两个训练同时运行以适应四CPU额度，时间不作为独占机器速度对照。按报告执行脚本，重新实验使用新编号，禁止覆盖已有run_id。

第五、六轮缓存和训练成本保留；5个历史残差模型、5个共同起点和POD的不变谱/场复用，新源点全部重新计算。完整源码与每次运行引用的输入哈希使历史来源可追溯。本轮没有新增跨网格、色散或几何泛化实验。
''')
    print(conclusion)


if __name__=='__main__':main()
