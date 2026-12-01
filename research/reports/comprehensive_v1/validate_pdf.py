"""Check delivered PDF content and physical page bounds; no scientific reruns."""
from pathlib import Path
import csv
import json
import re
import fitz

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
pdf=HERE/'report.pdf'
doc=fitz.open(pdf)
pages=[page.get_text() for page in doc]
text='\n'.join(pages)
def canonical(s):
    # Noto CJK shares the visual hyphen glyph across these Unicode entries.
    return re.sub(r'\s+','',s).replace('\u2011','-').replace('\u2010','-')
compact=canonical(text)
runs=sorted(p.parent.name for p in (ROOT/'research/experiments').glob('*/runs/*/status.json'))
missing_runs=[r for r in runs if r not in compact]
theorems=[f'L{i}' for i in range(1,7)]+[f'T{i}' for i in range(1,8)]+['C1']+[f'D{i}' for i in range(1,7)]+['P1','P2']+[f'RCP{i}' for i in range(1,4)]+[f'N{i}' for i in range(1,14)]
missing_theorems=[t for t in theorems if t not in text]
log=(HERE/'report.log').read_text(errors='replace')
glyphs=sorted(set(re.findall(r'Missing character:.*',log)))
page_edge=[]
for i,page in enumerate(doc):
    for block in page.get_text('dict')['blocks']:
        if block.get('type')!=0:continue
        for line in block['lines']:
            x0,y0,x1,y1=line['bbox']
            if x0<20 or x1>page.rect.width-15 or y0<10 or y1>page.rect.height-10:
                page_edge.append({'page':i+1,'bbox':list(line['bbox']),'text':''.join(s['text'] for s in line['spans'])})
toc=doc.get_toc()
run_bookmarks=[r for r in runs if any(r in canonical(item[1]) for item in toc)]
bookmark_terms=['报告范围','计算目的','数学问题','六轮结果','逐种子主要指标','完整报告与结果','来源、文件覆盖']
missing_bookmark_terms=[term for term in bookmark_terms if not any(term in canonical(item[1]) for item in toc)]
required=['研究目标','Galerkin','57.617','1.093','0.1%','P-conditional','R-unverified','O1','O6','AdamW','9094']
missing_terms=[s for s in required if s not in compact]
over=[float(s) for s in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide\)',log)]
result={'pdf_pages':len(doc),'pdf_bytes':pdf.stat().st_size,'bookmarks':len(toc),'run_bookmarks':len(run_bookmarks),'missing_bookmark_terms':missing_bookmark_terms,'required_runs':len(runs),'missing_runs':missing_runs,'named_theorems':len(theorems),'missing_theorems':missing_theorems,'missing_key_terms':missing_terms,'missing_glyph_warnings':glyphs,'page_edge_issues':page_edge,'overfull_box_count':len(over),'maximum_overfull_points':max(over,default=0),'text_characters':len(text),'scientific_baseline':'a937f99f7ed312e5914d46ac4b75c2dff6f18017'}
(HERE/'pdf_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
(HERE/'report_extracted.txt').write_text(text)
print(json.dumps({k:v for k,v in result.items() if k!='page_edge_issues'},ensure_ascii=False))
print('page_edge_issues',len(page_edge))
assert not missing_runs and not missing_theorems and not missing_terms
assert len(run_bookmarks)==96
assert not missing_bookmark_terms
assert not glyphs
assert not page_edge
