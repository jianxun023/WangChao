#!/usr/bin/env python3
"""Read-only scientific archive assembly; write only this new document release.

Requires Python 3.12, pandoc, XeLaTeX, fontTools, matplotlib, PyMuPDF.
Run from any directory. Does not execute research experiments.
"""
from __future__ import annotations
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import quote

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RESEARCH=ROOT/'research'
BASE='a937f99f7ed312e5914d46ac4b75c2dff6f18017'
URL=f'https://github.com/jianxun023/WangChao/blob/{BASE}/'
INPUTS={}

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    INPUTS[str(p.relative_to(ROOT))]=digest(p)
    return p.read_text(encoding='utf-8')
def js(p): return json.loads(read(p))
def link(p,label=None):
    rel=p.relative_to(ROOT).as_posix()
    return f'[{label or p.name}]({URL+quote(rel)})'
def code(s): return '`'+str(s).replace('`','')+'`'
def dump(d): return json.dumps(d,ensure_ascii=False,indent=2)
def fenced(s,lang='json'): return '\n\n```'+lang+'\n'+s+'\n```\n\n'
def short_json(d):
    # All scalar values and nested fields retained; numeric arrays kept on one line.
    def rec(x,indent=0):
        compact=json.dumps(x,ensure_ascii=False,separators=(', ',': '))
        if len(compact)<135 or not isinstance(x,(list,dict)): return compact
        pad='  '*indent; ip='  '*(indent+1)
        if isinstance(x,dict):
            return '{\n'+',\n'.join(ip+json.dumps(k,ensure_ascii=False)+': '+rec(v,indent+1) for k,v in x.items())+'\n'+pad+'}'
        return '[\n'+',\n'.join(ip+rec(v,indent+1) for v in x)+'\n'+pad+']'
    return rec(d)

def normalize_md(text,source,baselevel=1,drop_title=True):
    lines=text.splitlines(); out=[]; fence=False; first=True
    display_math=False
    for line in lines:
        if line.startswith(('```','~~~')): fence=not fence
        if not fence and line.count('$$')%2: display_math=not display_math
        if not fence and re.match(r'^#{1,6} ',line):
            n=len(line)-len(line.lstrip('#'))
            if first and n==1 and drop_title:
                first=False; continue
            first=False
            line='#'*min(6,n+baselevel-1)+line[n:]
        if not fence and not display_math and '$$' not in line:
            # Literal conjugate-transpose stars in historical prose must not
            # accidentally turn a long proof fragment into Markdown emphasis.
            pieces=re.split(r'(!?\[[^\]]*\]\([^)]+\)|\$[^$]*\$|`[^`]*`)',line)
            def prose(piece):
                piece=re.sub(r'(?<![\\*])\*(?!\*)',r'\\*',piece)
                return re.sub(r'(?<!\\)_',r'\\_',piece)
            line=''.join(piece if k%2 else prose(piece) for k,piece in enumerate(pieces))
        out.append(line)
    text='\n'.join(out)
    def fix(m):
        bang,label,target=m.groups()
        if target.startswith(('http:','https:','#','mailto:')):return m.group(0)
        if target.startswith('<'):target=target[1:-1]
        dest=(source.parent/target.split('#')[0]).resolve()
        if bang and dest.exists():
            if dest.suffix=='.svg' and dest.with_suffix('.png').exists(): dest=dest.with_suffix('.png')
            INPUTS[str(dest.relative_to(ROOT))]=digest(dest)
            return f'![{label}]({dest.as_posix()})'
        if dest.exists() and dest.is_relative_to(ROOT):
            return f'[{label}]({URL+quote(dest.relative_to(ROOT).as_posix())})'
        return m.group(0)
    text=re.sub(r'(!?)\[([^\]]*)\]\(([^)]+)\)',fix,text)
    return text+'\n'

def table(headers,rows):
    def fmt(x):return str(x).replace('|',' / ').replace('\n',' ')
    return '\n| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(fmt(x) for x in row)+' |\n' for row in rows)+'\n'

def main():
    os.chdir(ROOT)
    runs=sorted(RESEARCH.glob('experiments/*/runs/*/status.json'))
    assert len(runs)==96
    register=list(csv.DictReader(read(RESEARCH/'experiment_register.csv').splitlines()))
    reg={r['run_id']:r for r in register if r['run_id']}
    validation={'scientific_baseline_commit':BASE,'actual_runs':96,'checked_hash_entries':0,'errors':[]}
    inventory=[]
    for status_path in runs:
        run=status_path.parent
        assert js(status_path)['state']=='completed'
        assert reg[run.name]['status']=='completed'
        for manifest in ['output_manifest.json','snapshot_manifest.json']:
            for rel,expected in js(run/manifest).items():
                p=run/rel
                if not p.exists() or digest(p)!=expected:validation['errors'].append(str(p))
                validation['checked_hash_entries']+=1
        for p in sorted(run.rglob('*')):
            if p.is_file():inventory.append({'run_id':run.name,'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
    assert not validation['errors'],validation['errors']
    with (HERE/'artifact_inventory.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=['run_id','path','bytes','sha256']);w.writeheader();w.writerows(inventory)
    validation['inventory_files']=len(inventory)
    validation['inventory_bytes']=sum(x['bytes'] for x in inventory)
    fig=HERE/'latest_synthesis.pdf'
    INPUTS[str(fig.relative_to(ROOT))]=digest(fig)
    chunks=[read(HERE/'main.md').replace('research/reports/comprehensive_v1/latest_synthesis.pdf',fig.as_posix())]
    chunks.append('\n\\part{六轮阶段报告全文}\n\n历史材料按形成时的阶段状态阅读；以下保留所有结论、负结果、成本和原始证据链接。\n')
    for n in range(1,7):
        p=RESEARCH/f'results/stage{n}_report.md'; text=read(p)
        title=text.splitlines()[0].lstrip('# ')
        chunks.append(f'\n# {title} {{#stage{n}}}\n\n来源：{link(p)}。原文件 SHA-256：{code(digest(p))}。\n\n')
        chunks.append(normalize_md(text,p))
    chunks.append('\n\\part{完整数学理论与研究规范}\n\n保留每项假设、陈述、证明和适用边界。编号 P1/P2 在问题公式与 POD 引理中重用时，以所在文档及命题标题区分。\n')
    theory=[]
    for p in sorted(RESEARCH.glob('[0-9][0-9]_*.md')):
        text=read(p); title=text.splitlines()[0].lstrip('# ')
        chunks.append(f'\n# {title} {{#theory-{p.name[:2]}}}\n\n来源：{link(p)}。原文件 SHA-256：{code(digest(p))}。\n\n')
        chunks.append(normalize_md(text,p))
        for line in text.splitlines():
            if re.match(r'^#{2,4} ',line) and re.search(r'\b(?:L[1-6]|T[1-7]|C1|D[1-6]|P[12]|RCP[1-3]|N(?:[1-9]|1[0-3]))\b',line):
                theory.append((p.name,line.lstrip('# ')))
    chunks.append('\n\\part{逐种子数据与逐次实验档案}\n\n# 逐种子主要指标与理论检索 {#data-index}\n\n本节列出每轮全部训练候选。相对误差在这里保留原始比值，不乘 100；例如 0.01 表示 1%。源测试点跨轮不同，不将各轮绝对源误差直接作为收敛曲线。更完整指标保留于后续每次运行 summary 全文。\n')
    for n in range(2,7):
        p=RESEARCH/f'results/stage{n}_per_seed.csv'; rows=list(csv.DictReader(read(p).splitlines()))
        chunks.append(f'\n## 第 {n} 轮：{len(rows)} 个训练候选\n\n来源：{link(p)}。\n')
        if n==2:cols=['run_id','family','seed','training_loss','test_source_error','test_rho_point','extra_roots']
        elif n==3:cols=['run_id','arm','seed','final_residual_loss','final_stability_loss','source_error','material_poles']
        elif n==4:cols=['run_id','arm','seed','best_step','source_error','spectral_error']
        else:cols=['run_id','arm','seed','max_relative_source_error_X','max_relative_boundary_operator_error','max_rho_point','max_matched_relative_eta_error']
        # Short labels preserve exact column key mapping below.
        labels=['运行尾号','组','种子']+['指标 '+str(k) for k in range(1,len(cols)-2)]
        for i,c in enumerate(cols[3:],1):chunks.append(f'指标 {i}：{code(c)}。\n\n')
        def val(x):
            try:return f'{float(x):.8g}'
            except (ValueError,TypeError):return x
        chunks.append(table(labels,[[r[cols[0]].replace('-20261201-',' / ')]+[val(r[c]) for c in cols[1:]] for r in rows]))
    chunks.append('\n## 完整命题标题检索\n\n以下来自原文标题自动提取；同一命题的复述可能出现多次。正文统计的 38 个命名结果不重复计数。\n')
    chunks.append(table(['来源文档','命题或论证位置'],[(code(p),t) for p,t in theory]))
    chunks.append('\n# 96 次实际运行的完整报告与结果 {#all-runs}\n\n每个条目包含原始报告、完整配置、完整结果摘要、时间/命令及档案清单。原始报告中已经内嵌的配置在阅读上保留；随后再次给出权威 config.json，便于逐字段核对。所有原始 summary 数字保持精度。长行折行只影响显示，不改写来源文件。\n')
    for i,sp in enumerate(runs,1):
        run=sp.parent; rp=run/'report.md'; cp=run/'config.json'; sm=run/'metrics/summary.json'
        prov=js(run/'provenance.json'); status=js(sp); row=reg[run.name]
        chunks.append(f'\n\\clearpage\n\n## {i:02d} · {run.name} {{#run-{run.name.lower()}}}\n\n')
        chunks.append(f'登记题目：{row["title"]}。状态：{row["status"]}。结果标签：{code(row["outcome"])}。\n\n')
        chunks.append(f'理论编号：{row["theory_ids"]}。登记备注：{row["notes"]}。\n\n')
        for key,label in [('started_at_utc','开始'),('ended_at_utc','结束')]:
            s=status.get(key)
            if s:
                local=datetime.fromisoformat(s).astimezone(ZoneInfo('Asia/Shanghai')).isoformat()
                chunks.append(f'{label}（北京时间）：{code(local)}；原始 UTC：{code(s)}。\n\n')
        chunks.append('原始命令（参数数组顺序保留）：'+fenced(short_json(prov.get('command'))))
        chunks.append(f'运行代码基线：{code(prov.get("code_commit"))}；实际代码依据：{prov.get("code_provenance","见 provenance")}。\n\n')
        chunks.append('### 原始实验说明全文\n\n'+normalize_md(read(rp),rp,baselevel=3))
        chunks.append('\n### 权威配置全文\n'+fenced(short_json(js(cp))))
        if sm.exists():chunks.append('\n### 结果摘要全部字段\n'+fenced(short_json(js(sm))))
        chunks.append('\n### 环境、输入及输出追溯\n\n')
        # Complete provenance is kept in the companion package; all fields shown here.
        chunks.append(fenced(short_json(prov)))
        items=[]
        for name in ['report.md','config.json','preregistration.md','provenance.json','status.json','metrics/summary.json','snapshot_manifest.json','output_manifest.json']:
            p=run/name
            if p.exists(): items.append((link(p),code(digest(p))))
        chunks.append(table(['固定版本文件','SHA-256'],items))
        metric_files=sorted((run/'metrics').glob('*'))
        chunks.append('机器指标文件：'+', '.join(link(p) for p in metric_files if p.is_file())+'。\n\n')
        chunks.append(f'该运行及其理论/代码/模型附件的逐文件大小和哈希，完整列在附属 {code("artifact_inventory.csv")}（run_id={code(run.name)}）中。\n')
    chunks.append('\n# 来源、文件覆盖与报告构建说明 {#audit}\n\n')
    chunks.append(normalize_md(read(RESEARCH/'references/README.md'),RESEARCH/'references/README.md',baselevel=1))
    chunks.append('\n## 汇编前的归档核对\n'+fenced(dump(validation)))
    chunks.append('\n## 原始阶段总汇数据\n\n以下逐轮保留原始阶段汇总 JSON 全部字段，包含样本标准差、极值、配对比较和二因素效应；字段较长时按原文折行。\n')
    for n in range(2,7):
        p=RESEARCH/f'results/stage{n}_summary.json'
        chunks.append(f'\n### 第 {n} 轮完整汇总\n'+fenced(short_json(js(p))))
    text='\n'.join(chunks).rstrip()+'\n'
    (HERE/'report.md').write_text(text)
    (HERE/'source_manifest.json').write_text(dump({'baseline_commit':BASE,'inputs':INPUTS}))
    (HERE/'archive_validation.json').write_text(dump(validation))
    # Missing CJK-font Latin/math symbols use an installed comprehensive fallback.
    from fontTools.ttLib import TTFont
    font=TTFont('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',fontNumber=2)
    cmap=set().union(*(set(t.cmap) for t in font['cmap'].tables))
    missing=sorted({c for c in text if ord(c)>127 and ord(c) not in cmap and c not in '\u200b\ufe0f'})
    fallback='\n'.join('\\newunicodechar{'+c+'}{{\\fallbackfont '+c+'}}' for c in missing)
    # Combining marks are retained; those in math are handled by unicode-math.
    (HERE/'unicode_fallback.tex').write_text(fallback+'\n')
    cmd=['pandoc',str(HERE/'report.md'),'--standalone','--from=markdown+tex_math_dollars+raw_tex-smart-subscript-superscript',
         '--metadata-file='+str(HERE/'metadata.yaml'),'--top-level-division=chapter','--no-highlight',
         '--lua-filter='+str(HERE/'layout.lua'),'--include-in-header='+str(HERE/'header.tex'),
         '--include-in-header='+str(HERE/'unicode_fallback.tex'),'--output='+str(HERE/'report.tex')]
    subprocess.run(cmd,check=True,cwd=ROOT,capture_output=True,text=True)
    # The yaml title uses a plain line separator rather than an accidental TeX command.
    tex=(HERE/'report.tex').read_text().replace('Maxwell 传输特征值\\textbackslash n神经','Maxwell 传输特征值\\\\神经')
    # Two historical prose paragraphs use a bare TeX math alphabet command.
    # Enter math mode for that symbol; the source document is unchanged.
    tex=tex.replace('\\mathcal C','\\ensuremath{\\mathcal{C}}')
    (HERE/'report.tex').write_text(tex)
    print(json.dumps({'assembled_chars':len(text),'runs':96,'input_files':len(INPUTS),'hash_checks':validation['checked_hash_entries'],'inventory_files':len(inventory)},ensure_ascii=False),flush=True)
    env=os.environ.copy()
    for passno in range(1,4):
        p=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','report.tex'],cwd=HERE,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (HERE/f'build-pass-{passno}.txt').write_text(p.stdout)
        print('XeLaTeX pass',passno,'exit',p.returncode,flush=True)
        if p.returncode:
            print(p.stdout[-5000:]);return p.returncode
    return 0

if __name__=='__main__':sys.exit(main())
