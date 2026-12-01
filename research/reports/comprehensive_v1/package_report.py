"""Publish local deliverables after PDF validation, without changing old runs."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
subprocess.run([sys.executable,str(HERE/'validate_pdf.py')],check=True,cwd=ROOT)
final=HERE/'Maxwell_Research_Complete_Report_v1.pdf'
shutil.copyfile(HERE/'report.pdf',final)
archive=HERE/'Maxwell_Report_Editable_and_Evidence_v1.zip'
included=set()
def add(z,p):
    arc=p.relative_to(ROOT).as_posix()
    if arc not in included:
        z.write(p,arc);included.add(arc)

with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in ['README.md','main.md','report.md','report.tex','metadata.yaml','header.tex','unicode_fallback.tex','layout.lua','build_report.py','make_figure.py','validate_pdf.py','package_report.py','archive_validation.json','pdf_validation.json','source_manifest.json','artifact_inventory.csv','latest_synthesis.pdf','latest_synthesis.png','latest_synthesis_data.json']:
        add(z,HERE/name)
    for p in (ROOT/'research').glob('[0-9][0-9]_*.md'):add(z,p)
    add(z,ROOT/'research/experiment_register.csv')
    for p in (ROOT/'research/results').rglob('*'):
        if p.is_file() and p.suffix in ['.md','.csv','.json','.png','.svg']:add(z,p)
    for p in (ROOT/'research/references').glob('*'):
        if p.is_file():add(z,p)
    for folder in ['src/maxwell_research','scripts']:
        for p in (ROOT/folder).glob('*.py'):add(z,p)
    # Include every text/metric record. Deduplicate historical full theory/code
    # snapshots by content hash, with an exact original-path reconstruction map.
    mapping={};unique=set()
    for run in sorted((ROOT/'research/experiments').glob('*/runs/*')):
        for p in run.glob('*'):
            if p.is_file() and p.suffix in ['.md','.json','.yaml','.yml','.txt']:add(z,p)
        for folder in ['metrics','logs','formulas']:
            for p in (run/folder).rglob('*'):
                if p.is_file() and p.suffix in ['.json','.csv','.log','.txt','.md','.tex']:add(z,p)
        for folder in ['theory_snapshot','artifacts/code_snapshot']:
            for p in (run/folder).rglob('*'):
                if not p.is_file() or p.suffix not in ['.md','.py','.json','.yaml','.yml','.txt','.sha256']:continue
                sha=hashlib.sha256(p.read_bytes()).hexdigest()
                member='historical_text_snapshots/'+sha+p.suffix
                mapping[p.relative_to(ROOT).as_posix()]={'sha256':sha,'member':member}
                if member not in unique:z.write(p,member);unique.add(member)
    z.writestr('historical_snapshot_mapping.json',json.dumps(mapping,ensure_ascii=False,indent=2))
    z.writestr('PACKAGE_README.txt','本资料包包含报告可编辑稿、原始文档、完整文本和逐步指标。大型二进制权重/缓存留在科学基线仓库。historical_snapshot_mapping.json 将每个历史理论/代码路径映射到去重后的全文，SHA-256 可核对。\n固定仓库提交：a937f99f7ed312e5914d46ac4b75c2dff6f18017\n')
files=[]
for p in sorted(HERE.iterdir()):
    if not p.is_file():continue
    if p.name in ['document_manifest.sha256','report.pdf','report.log','report.aux','report.toc','report.out','report_extracted.txt','quick-build.txt'] or p.name.startswith(('build-pass-','preview_')):continue
    if p.suffix not in ['.md','.tex','.lua','.yaml','.py','.json','.csv','.pdf','.png','.zip']:continue
    files.append(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}')
(HERE/'document_manifest.sha256').write_text('\n'.join(files)+'\n')
print(json.dumps({'pdf':str(final),'pdf_bytes':final.stat().st_size,'companion_zip':str(archive),'zip_bytes':archive.stat().st_size,'zip_regular_files':len(included),'unique_snapshot_files':len(unique)},ensure_ascii=False))
