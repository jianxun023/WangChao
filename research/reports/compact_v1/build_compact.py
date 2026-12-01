#!/usr/bin/env python3
"""Build the 30–40 page narrative edition from frozen six-round research."""
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FULL=HERE.parent/'comprehensive_v1'
BASE='a937f99f7ed312e5914d46ac4b75c2dff6f18017'
INPUTS={}

def read(p):
    INPUTS[p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    return p.read_text()

def figure():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':11,'pdf.fonttype':3})
    data=json.loads(read(ROOT/'research/results/stage6_summary.json'))
    agg={x['arm']:x for x in data['aggregate']}
    arms=['initial','reset_high','reset_low','carry_high','carry_low','pod']
    names=['起点','RH','RL','CH','CL','POD']
    colors=['#8a949c','#d9784c','#256d85','#b64d59','#72996a','#8f7aad']
    fig,axs=plt.subplots(1,2,figsize=(7.1,3.5),layout='constrained')
    for ax,key,title in zip(axs,['max_relative_source_error_X','max_matched_relative_eta_error'],['完整源算子误差','最大匹配谱误差']):
        y=[100*agg[a][key+'_mean'] for a in arms]
        std=[100*agg[a][key+'_sample_std'] for a in arms]
        ax.bar(names,y,yerr=std,color=colors,capsize=3)
        ax.set_title(title,fontsize=12);ax.set_ylabel('相对误差（%）');ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
        offset=3 if key.endswith('_X') else .04
        for i,v in enumerate(y):ax.text(i,v+std[i]+offset,f'{v:.2f}',ha='center',fontsize=9)
        if key.endswith('_X'):ax.set_ylim(0,165)
        else:
            ax.set_ylim(0,1.7);ax.axhline(.1,color='#555',ls='--',lw=.8)
            ax.text(.1,.15,'严格目标 0.1%',fontsize=9)
    for ext in ['pdf','png']:fig.savefig(HERE/f'latest_comparison.{ext}',dpi=220,bbox_inches='tight')
    (HERE/'figure_data.json').write_text(json.dumps(data['aggregate'],ensure_ascii=False,indent=2))

def latest_table():
    rows=list(csv.DictReader(read(ROOT/'research/results/stage6_per_seed.csv').splitlines()))
    names={'reset_high':'RH','reset_low':'RL','carry_high':'CH','carry_low':'CL'}
    s='''\n# 关键数据补充与理论索引 {#key-data}

## 第六轮全部候选的逐种子结果

下表保留 20 个候选的主要数据，RH 的五个模型为历史复用，其余 15 个为本轮新增。源与谱列均为百分数；目标比值为末步共同目标除以起点目标，小于 1 表示下降。所有主模型均取第 500 步。新源测试使用同一组三个点；谱使用已知五根持续基准。

| 组 | 种子 | 最大源误差（%） | 最大匹配谱误差（%） | 末步/起点目标 |
|---|---:|---:|---:|---:|
'''
    for r in rows:
        s+=f'| {names[r["arm"]]} | {r["seed"]} | {100*float(r["max_relative_source_error_X"]):.3f} | {100*float(r["max_matched_relative_eta_error"]):.4f} | {float(r["final_over_initial"]):.4f} |\n'
    s+='''
全部候选的预测根数均为 5，漏根和额外根均为 0；浮点检测的区域内源极点均为 0。但五根全部达到 0.1% 的候选仍为 0/20。RL 的源指标优于 RH 的现象在五个配对种子中一致，最大匹配谱误差的方向则相反。较大的种子差异说明不能只报告均值或最好种子。

## 精编命题与原始理论对应

| 本文命题 | 原编号 | 所解决的问题 |
|---|---|---|
| K1 | L1、L2、N1、RCP1 | 约束、源线性、全纯性、互易性 |
| K2 | T1–T3、L4、N5 | 空间/残差误差与稳定性 |
| K3 | L3、N7 | 边界维数和有限探测限制 |
| K4 | N4、N6、N8 | 精确求解加速与逐点稳定性 |
| K5 | RCP3、N10 | 输出目标与同空间对偶退化 |
| K6 | T4、T5、L5、N11 | 点态逆扰动到轮廓计数 |
| K7 | D3、D5、N3、T6 | 直接谱、源极点与根敏感度 |
| K8 | N12、N13 | 优化器状态与条件式下降 |

总体误差链还对应原推论 C1。边元积分、梯度恒等式、POD 最佳性、实值快照关系、教师拟合空间距离、贪心方向最优性和字典逼近等辅助证明，在完整版的 D1、D2、D4、D6、P1、P2、RCP2、N2、N9、L6、T7 中保存。本版保留它们对方法选择的影响，不重复展开全部附件。

## 后续研究的最低验收条件

下一轮 E041 应固定优化协议再比较目标，明确全阶教师与对偶信息预算，先冻结新验证与新测试。评价必须同时保留源误差、边界误差、点态逆扰动、全部根/极点、严格达标数和完整残差。若获得更小损失但额外根增加，应如实记为谱目标未达成。

连续收敛、可靠轮廓认证与整体加速分别需要新的理论和成本证据。当前结果支持继续研究结构保持与谱敏感训练目标，尚不支持把这一原型作为完成的高精度求解器。
'''
    return s

def main():
    os.chdir(ROOT)
    figure()
    source=read(FULL/'main.md')
    chapters=[x for x in re.split(r'(?m)(?=^# )',source) if x.strip()]
    assert len(chapters)==9
    chapters[0]=read(HERE/'overview.md')
    chapters[4]=read(HERE/'core_theory.md')
    chapters[8]=read(HERE/'evidence.md')
    # This certification paragraph repeats K6 and the closing acceptance criteria.
    chapters[7]=re.sub(r'(?m)^若要进一步声称认证，应首先.*(?:\n|$)','',chapters[7])
    chapters[6]=re.sub(r'!\[第六轮统一测试.*?\]\(.*?\)',
        '![第六轮共同测试上的源误差与持续谱误差：五种子均值与一个样本标准差；POD 为确定性基线。源指标改善不保证谱位置同时改善。数据来自 stage6_summary.json。](latest_comparison.pdf)',chapters[6])
    text=('\n\n'.join(chapters)+latest_table()).rstrip()+'\n'
    # Split long displays for the readable 12 pt edition, without changing formulas.
    def reflow(match):
        s=match.group(1).strip()
        if s.startswith('X=') or s.startswith('G=K+') or s.startswith('F_{\\theta,ej}='):
            s=r'\begin{gathered}'+s.replace(r'\qquad',r'\\',1)+r'\end{gathered}'
        elif s.startswith('a_j('):
            s=r'\begin{gathered}'+s.replace(r'\qquad',r'\\',1)+r'\end{gathered}'
        elif s.startswith('C_b=P_b^TLP_b'):
            s=r'\begin{gathered}'+s.replace(r'\quad'+'\n',r'\\'+'\n',1)+r'\end{gathered}'
        return '$$'+s+'$$'
    text=re.sub(r'\$\$(.*?)\$\$',reflow,text,flags=re.S)
    # Keep short data tables intact and section headings with their first rows.
    for heading in ['## DeepONet、FiLM、物理嵌入、PENN 与 FNO 的定位',
                    '## 精编命题与原始理论对应']:
        text=text.replace(heading,r'\Needspace{7\baselineskip}'+'\n\n'+heading)
    text=text.replace('\n| 组 | 新源误差均值',
                      '\n'+r'\Needspace{12\baselineskip}'+'\n\n| 组 | 新源误差均值')
    (HERE/'report.md').write_text(text)
    # Include all referenced numerical reports and theoretical source versions.
    for p in sorted((ROOT/'research/results').glob('stage*_report.md')):read(p)
    for p in sorted((ROOT/'research').glob('[0-9][0-9]_*.md')):read(p)
    for p in [ROOT/'research/experiment_register.csv',ROOT/'research/references/source_manifest.json']:read(p)
    for p in [HERE/'build_compact.py',HERE/'metadata.yaml',HERE/'header.tex',
              FULL/'layout.lua',FULL/'unicode_fallback.tex']:read(p)
    (HERE/'source_manifest.json').write_text(json.dumps({'scientific_baseline':BASE,'full_report_commit':'11e6924207af6a41040e50d9a8d94c7974135011','inputs':INPUTS},ensure_ascii=False,indent=2))
    # The established renderer fixes line breaking, CJK fallback and bookmarks.
    shutil.copyfile(FULL/'layout.lua',HERE/'layout.lua')
    shutil.copyfile(FULL/'unicode_fallback.tex',HERE/'unicode_fallback.tex')
    cmd=['pandoc',str(HERE/'report.md'),'--standalone','--from=markdown+tex_math_dollars+raw_tex-smart-subscript-superscript',
         '--resource-path='+str(HERE)+os.pathsep+str(ROOT),
         '--metadata-file='+str(HERE/'metadata.yaml'),'--top-level-division=chapter','--no-highlight',
         '--lua-filter='+str(HERE/'layout.lua'),'--include-in-header='+str(HERE/'header.tex'),
         '--include-in-header='+str(HERE/'unicode_fallback.tex'),'--output='+str(HERE/'report.tex')]
    subprocess.run(cmd,check=True,cwd=ROOT)
    for n in range(1,4):
        r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','report.tex'],cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (HERE/f'build-pass-{n}.txt').write_text(r.stdout)
        if r.returncode:
            print(r.stdout[-4500:]);return r.returncode
    import fitz
    d=fitz.open(HERE/'report.pdf')
    print(json.dumps({'pages':len(d),'characters':len(text),'inputs':len(INPUTS),'bookmarks':len(d.get_toc())},ensure_ascii=False))
    return 0

if __name__=='__main__':sys.exit(main())
