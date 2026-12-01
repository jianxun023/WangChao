#!/usr/bin/env python3
"""Check the compact document against archived inputs, without rerunning research."""
from pathlib import Path
import csv
import hashlib
import json
import math
import re
import shutil
import statistics
import subprocess
import fitz

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PDF=HERE/'report.pdf'
FINAL=HERE/'Maxwell_Research_Concise_Report_v1.pdf'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

manifest=json.loads((HERE/'source_manifest.json').read_text())
hash_errors=[p for p,h in manifest['inputs'].items() if sha(ROOT/p)!=h]
assert not hash_errors,hash_errors
frozen_errors=[]
for p,h in manifest['inputs'].items():
    if p.startswith('research/reports/compact_v1/'):continue
    blob=subprocess.check_output(['git','show',manifest['full_report_commit']+':'+p],cwd=ROOT)
    if hashlib.sha256(blob).hexdigest()!=h:frozen_errors.append(p)
assert not frozen_errors,frozen_errors

summary=json.loads((ROOT/'research/results/stage6_summary.json').read_text())
rows=list(csv.DictReader((ROOT/'research/results/stage6_per_seed.csv').open()))
agg={r['arm']:r for r in summary['aggregate']}
assert len(rows)==20 and len({(r['arm'],r['seed']) for r in rows})==20
assert summary['total_runs']==96 and summary['new_training_runs']==15
assert summary['selected_arm']=='reset_low'
assert summary['all_five_strict_roots_success_count']==0
assert summary['extra_prediction_models']==0
assert sum(r['historical_training']=='True' for r in rows)==5
errors=[]
numeric_checks=0
for arm in ['reset_high','reset_low','carry_high','carry_low']:
    group=[r for r in rows if r['arm']==arm]
    assert len(group)==5
    for key in ['max_relative_source_error_X','max_relative_boundary_operator_error',
                'max_rho_point','max_matched_relative_eta_error']:
        values=[float(r[key]) for r in group]
        for suffix,value in [('mean',statistics.mean(values)),('sample_std',statistics.stdev(values))]:
            numeric_checks+=1
            if not math.isclose(value,agg[arm][key+'_'+suffix],rel_tol=1e-12,abs_tol=1e-14):
                errors.append([arm,key,suffix,value])
    worse=sum(float(r['final_over_initial'])>1 for r in group)
    assert worse==summary['final_own_loss_worse_than_initial_by_arm'][arm]
assert not errors,errors
assert json.loads((HERE/'figure_data.json').read_text())==summary['aggregate']

doc=fitz.open(PDF)
assert 30<=len(doc)<=40,len(doc)
pages=[p.get_text() for p in doc]
text='\n'.join(pages)
compact=re.sub(r'\s+','',text).replace('\u2010','-').replace('\u2011','-')
toc=doc.get_toc()
assert len([r for r in toc if r[0]==1])==10
assert all(any(f'K{i}：' in r[1] for r in toc) for i in range(1,9))
terms=['研究目标','Galerkin','57.617','1.093','0.1%','96次','80次','0/20',
       'E041','尚未执行','全轮廓','持续谱基准','R01','R02','O1','O6']
missing=[s for s in terms if s not in compact]
assert not missing,missing
for r in rows:
    for key,scale,digits in [('max_relative_source_error_X',100,3),
                            ('max_matched_relative_eta_error',100,4),
                            ('final_over_initial',1,4)]:
        value=f'{scale*float(r[key]):.{digits}f}'
        assert value in compact,(r['arm'],r['seed'],key,value)

log=(HERE/'report.log').read_text(errors='replace')
glyphs=re.findall(r'Missing character:.*',log)
over=[float(x) for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide\)',log)]
assert not glyphs,glyphs
assert not over,over
edge=[]
for page in doc:
    for block in page.get_text('dict')['blocks']:
        if block.get('type')!=0:continue
        for line in block['lines']:
            x0,y0,x1,y1=line['bbox']
            if x0<20 or x1>page.rect.width-15 or y0<10 or y1>page.rect.height-10:
                edge.append({'page':page.number+1,'bbox':line['bbox']})
assert not edge,edge
shutil.copyfile(PDF,FINAL)
result={'pdf_pages':len(doc),'pdf_bytes':FINAL.stat().st_size,'pdf_sha256':sha(FINAL),
        'direct_input_hashes_checked':len(manifest['inputs']),
        'input_hash_errors':hash_errors,'frozen_source_errors':frozen_errors,
        'stage6_mean_and_std_checks':numeric_checks,'stage6_candidate_rows_checked':len(rows),
        'chapters':10,'bookmarks':len(toc),'theory_groups':8,
        'missing_key_terms':missing,'missing_glyph_warnings':glyphs,
        'overfull_box_count':len(over),'page_edge_issues':edge,
        'text_characters':len(text),'scientific_baseline':manifest['scientific_baseline'],
        'new_scientific_experiments':0,
        'validation_scope':'Document, data transcription and file integrity; no spectral certification.'}
(HERE/'pdf_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(HERE/'report_extracted.txt').write_text(text)
files=[FINAL,HERE/'README.md',HERE/'build_compact.py',HERE/'validate_compact.py',
       HERE/'report.md',HERE/'report.tex',HERE/'overview.md',HERE/'core_theory.md',
       HERE/'evidence.md',HERE/'metadata.yaml',HERE/'header.tex',HERE/'layout.lua',
       HERE/'unicode_fallback.tex',HERE/'latest_comparison.pdf',HERE/'latest_comparison.png',
       HERE/'figure_data.json',HERE/'source_manifest.json',HERE/'pdf_validation.json']
(HERE/'document_manifest.sha256').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files))
print(json.dumps(result,ensure_ascii=False))
