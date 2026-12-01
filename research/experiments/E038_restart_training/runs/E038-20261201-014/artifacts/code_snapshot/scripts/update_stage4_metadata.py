"""Update current research entry points after completed fourth-round evaluation."""
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    out=ROOT/"research/results";s=json.loads((out/"stage4_summary.json").read_text())
    a={r["arm"]:r for r in s["aggregate"]};chosen=s["selected_physics_arm"]
    def v(arm,key):return a[arm][key+"_mean"]
    source="、".join(f"{arm} {100*v(arm,'max_relative_source_error_X'):.2f}%" for arm in ("initial","fixed32","full","adaptive","pod"))
    spectral="、".join(f"{arm} {100*v(arm,'max_matched_relative_eta_error'):.3f}%" for arm in ("fixed32","full","adaptive","pod"))
    conclusion=f"验证选择为{chosen}。新源测试最大X算子相对误差的五种子均值：{source}；最大匹配η误差均值：{spectral}。新增15模型中，五根全部达到0.1%且无额外根的模型为{s['all_five_strict_roots_success_count']}/15。"
    (ROOT/"README.md").write_text(f"""# 三维 Maxwell 传输特征值研究

基于 Maxwell 数值计算论文与任务型神经元论文，研究结构保持的神经降阶方法。

当前结果见 [第四轮研究报告](research/results/stage4_report.md)：完成固定32方向、完整288方向、自适应32→96方向三个组的15次配对训练和21个空间的统一评价。{conclusion}

完整计划、定理证明、运行记录及后续要求见 [研究档案入口](research/README.md)。历史报告：[第三轮](research/results/stage3_report.md)、[第二轮](research/results/stage2_report.md)、[第一轮](research/results/stage1_report.md)。上传范围与校验见 [发布说明](research/PUBLICATION.md)。

已实现三维Nédélec装配、直接传输谱、阻抗源算子、边界保留POD、实值兼容神经空间、可微Schur求解、完整残差压缩与自适应最差方向。累计56次实际运行保留完整公式/证明、理论与源码快照、配置、权重/优化器、方向、原始指标及哈希。前三轮39次运行字节不变。完整VSR、FiLM/FNO/PENN比较、跨网格泛化和连续谱认证未执行；有限点罚项和浮点极点诊断不是全域证书。

复现依赖见 requirements-reference.txt、requirements-neural.txt，命令见阶段报告。reference/保存原MATLAB网格和源码，上游提交2d379f1c3981e17f0f01eebacc472bf0c9878a31。当前分支research/maxwell-stage4基于第三轮提交0ef7d9d，各运行provenance和快照保持原样。
""")
    path=ROOT/"research/README.md";text=path.read_text().replace('版本 v0.4','版本 v0.5')
    start=text.index('本档案保存');end=text.index('\n\n建议按以下顺序',start)
    text=text[:start]+f"本档案保存研究目标、条件式理论、开放问题和完整实验记录。累计56次独立运行：首轮5次，第二、三、四轮各17次。首先阅读 [第四轮报告](results/stage4_report.md)。{conclusion} 历史 [第三轮](results/stage3_report.md)、[第二轮](results/stage2_report.md) 和 [第一轮](results/stage1_report.md) 报告保持原样。所有源/谱指标针对当前固定网格；完整VSR、FiLM、跨网格学习与连续谱认证未执行。"+text[end:]
    text=text.replace('研究暂定题目为','11. [完整边界与自适应方向N8/N9](11_boundary_coverage_experiment.md) 保存第四轮精确残差压缩、贪心方向最优性的完整证明及公共检查点规则。\n\n研究暂定题目为')
    text=text.replace('分支 research/maxwell-stage3，基线为第二轮提交 3865c69','分支 research/maxwell-stage4，基线为第三轮提交 0ef7d9d')
    path.write_text(text)
    path=ROOT/"research/01_research_plan.md";text=path.read_text().replace('研究方案 v0.4','研究方案 v0.5')
    line="v0.5 依据第四轮E034P/E034/E035的17次新增运行。"+conclusion+" 完整设计与N8/N9证明见11_boundary_coverage_experiment.md，结果见results/stage4_report.md。下一步E036研究面向谱参数覆盖、边界源差的原/对偶残差目标及谱敏感性，仍为计划；本轮测试若用于调参须转为开发集。\n\n"
    marker=text.index('\n## ');text=text[:marker]+'\n'+line+text[marker:]
    text=text.replace('| E034 | 完整边界与自适应探测，计划 | N5、N7、T2 | 保持模型/预算的配对消融；控制完整算子误差 |','| E034 | 完整边界与自适应探测，已完成 | N5、N7、N8、N9 | 15配对模型，共同完整目标选检查点；源与谱分别评价 |\n| E035 | 冻结模型新源与持续谱，已完成 | N3、N5、N8 | 21空间完整边界测试，保留所有根/极点/负结果 |\n| E036 | 谱参数覆盖、边界源差的原/对偶目标与谱敏感性，计划 | RCP3、T6、N5 | 避免把体源残差下降直接当作谱精度保证；新划分、重根按簇处理 |')
    path.write_text(text)
    path=ROOT/"research/02_theory_ledger.md";text=path.read_text().replace('台账 v0.4','台账 v0.5')
    marker=text.index('## 0.')
    text=text[:marker]+"v0.5 新增 [N8/N9完整证明](11_boundary_coverage_experiment.md)：残差QR压缩保留正交剩余Gram项时精确等价；固定权重下，正交补前k特征向量最大化新增残差捕获能量。两者为P-conditional的标准有限矩阵推导。N9不推出归一化损失单调、神经优化全局收敛或谱精度。预检与40次方向更新提供实现核验。\n\n第四轮数值状态："+conclusion+" 这是当前网格/预算下的N-supported观察；不等同于因果唯一性、连续谱或全轮廓认证。\n\n"+text[marker:]
    path.write_text(text)
    path=ROOT/"AGENTS.md";lines=path.read_text().splitlines()
    for i,line in enumerate(lines):
        if line.startswith('- 当前结果见'):
            lines[i]='- 当前结果见 research/results/stage4_report.md。第四轮完成边界覆盖三组15配对模型、21空间评价，共56次运行。'+conclusion+' 后续优先E036的边界源差原/对偶目标与谱敏感性，保留同维POD。所有组公共检查点及自适应方向搜索均使用完整训练边界信息，不据32/96方向数声称数据或计算节约。前四轮测试若用于调参应转为开发集；参考谱为持续基准。点态罚项和浮点无极点诊断不等于全轮廓或连续谱认证。'
    path.write_text('\n'.join(lines)+'\n')
    path=ROOT/"research/CHANGELOG.md";text=path.read_text()
    entry=f"""## v0.5，2026-12-01

- 完成E034P预检、E034三组15次配对训练、E035的21空间评价；新增17次，累计56次。
- 固定32、完整288、自适应32→96方向，全部同一逐种子起点、500更新、稳定罚项，11次公共全边界目标选检查点。
- 新增N8精确残差压缩、N9正交补贪心最优性的完整公式/假设/证明及边界；保存40次方向扩充和模型/方向哈希。
- {conclusion}
- 固定32组{s['step_zero_selected_count_by_arm']['fixed32']}/5选中第0步；没有删除后续训练的负结果。所有组都有完整训练边界信息访问，不宣称仅用32/96数据。
- 前三轮39次归档字节不变，六个未变谱文件复用E033，新源全部重算；发布历史存入releases/stage3_*。
- 下一步E036为边界源差的原/对偶目标和谱敏感性消融，尚未执行。

"""
    text=text.replace('# 研究档案变更\n\n','# 研究档案变更\n\n'+entry,1);path.write_text(text)
    path=ROOT/"research/experiment_register.csv"
    with path.open() as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
    completed=[r for r in rows if r['status']=='completed'];planned=[r for r in rows if r['status']!='completed' and r['experiment_id']!='E034']
    for group,eid,title in [('E034P_coverage_preflight','E034P','完整残差压缩与贪心方向预检'),('E034_coverage_training','E034','完整边界与自适应方向配对训练'),('E035_coverage_evaluation','E035','覆盖模型冻结新源与持续谱评价')]:
        for run in sorted((ROOT/'research/experiments'/group/'runs').glob('*')):
            assert json.loads((run/'status.json').read_text())['state']=='completed'
            cfg=json.loads((run/'config.json').read_text())
            note=f"{cfg['arm']};seed={cfg['seed']};500更新;公共全边界检查点" if eid=='E034' else '原始日志、公式证明、输入输出哈希完整保留'
            completed.append(dict(experiment_id=eid,run_id=run.name,title=title,status='completed',outcome='trained_full_rank' if eid=='E034' else ('implementation_checks_passed' if eid=='E034P' else 'evaluated_all_results_retained'),theory_ids='N3;N5;N7;N8;N9',report_path=str((run/'report.md').relative_to(ROOT/'research')),notes=note))
    planned.insert(0,dict(experiment_id='E036',run_id='',title='边界源差的原对偶残差目标与谱敏感性',status='planned',outcome='not_evaluated',theory_ids='RCP3;T6;N5',report_path='',notes='第四轮后提出；新划分；分别控制谱参数覆盖与目标变化，重根按簇；尚未执行'))
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(completed+planned)
    (ROOT/'research/PUBLICATION.md').write_text(f"""# 第四轮实验结果发布说明

2026-12-01（Asia/Shanghai）。仓库jianxun023/WangChao，分支research/maxwell-stage4，基于第三轮提交0ef7d9dcea1073129370f87e6cc52e29206c0112。

本轮新增完整研究报告、PNG/SVG图、逐种子/汇总/配对CSV；E034P预检、E034的15配对训练、E035的21空间评价，共17次新增运行。累计56次，前三轮39次运行全部字节不变。N8/N9完整公式、假设和证明随每个运行快照保存。原始方向、完整缓存、最佳/最终权重及优化器、501目标观测、11公共评分、谱/极点/场、配置、日志和输入/输出哈希均直接入库。

{conclusion} 负结果与第0步检查点全部保留；所有方法的训练边界信息访问和不同计算成本明确记录。六个未变谱文件逐字节复用E033，新源误差均重新计算。持续谱基准不是未知谱测试。

每次运行记录Git基线和执行源码全文；未提交源文件也在快照中，不能仅靠工作区diff复现。完整VSR、FiLM/FNO/PENN比较、连续谱收敛及全轮廓认证尚未执行。

```sh
sha256sum -c research/archive_manifest.sha256
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/.venvs/maxwell-neural/bin/python scripts/validate_stage4_archive.py
```

第一条验证发布文件；第二条核对56次归档、15模型重载后的边积分和完整/活动损失、11点公共最优选择、40次方向增益、统一训练代码、配对起点、冻结时序、缓存谱、登记表与链接。结果见results/stage4_validation.json和publication_validation.json。均为归档/实现核验，不是谱认证。

不上传重复ZIP、虚拟环境、字节码或字体缓存。前三轮发布说明、验证和上传清单保存于releases/stage1_*、stage2_*、stage3_*；历史清单应在对应历史提交中核对，主文已升级。当前入口为 [第四轮报告](results/stage4_report.md)，包含完整统计定义、复现命令与开放问题。
""")
    print(conclusion)


if __name__=='__main__':main()
