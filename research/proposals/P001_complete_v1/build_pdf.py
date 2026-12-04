from pathlib import Path
import subprocess,re,json
ROOT=Path(__file__).resolve().parent
parts=[(ROOT/'plan.md',None),(ROOT/'appendices/P001_theory.md','附录A：公共迹、局部空间误差与传输谱的完整证明'),(ROOT/'appendices/CS_theory.md','附录B：组稀疏与随机残差观测的完整证明')]
chunks=[]
for f,title in parts:
 s=f.read_text()
 # Typesetting-only normalization; the archived proof snapshots stay byte-identical.
 s=s.replace(r'\Pi_\mathcal N',r'\Pi_{\mathcal N}')
 s=s.replace('max_{q\\ {\nm on\\ net}}',r'max_{q\ \text{on net}}')
 s=s.replace(r'$T^{-1}(Y^*GY)^{-1}T^{-*}$', '\n\n$$T^{-1}(Y^*GY)^{-1}T^{-*}$$\n\n')
 if f.name=='P001_theory.md':
  s=s.replace('## 11. 待证的Maxwell', '\\clearpage\n\n## 11. 待证的Maxwell')
 if title:
  s=re.sub(r'^# .*$', '# '+title,s,count=1,flags=re.M)
  s=re.sub(r'^(##+ )\d+(?:\.\d+)*[.、]?\s+',r'\1',s,flags=re.M)
  s='\n\\clearpage\n\n'+s
 chunks.append(s)
compiled='\\clearpage\n\n'+'\n\n'.join(chunks)
(ROOT/'report.md').write_text('\n'.join(line.rstrip() for line in compiled.splitlines())+'\n')
cmd=['pandoc','report.md','--from=markdown+tex_math_dollars+raw_tex','--standalone','--metadata-file=metadata.yaml','--include-in-header=header.tex','--include-in-header=unicode_fallback.tex','--lua-filter=layout.lua','--to=latex','--output=report.tex']
r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True)
(ROOT/'pandoc.log').write_text(r.stdout+r.stderr)
r.check_returncode()
tex=ROOT/'report.tex'
tex.write_text('\n'.join(line.rstrip() for line in tex.read_text().splitlines())+'\n')
for i in range(2):
 r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-jobname=Maxwell_Unified_Research_Plan_v1','report.tex'],cwd=ROOT,text=True,capture_output=True)
 (ROOT/f'xelatex_pass_{i+1}.log').write_text(r.stdout+r.stderr)
 if r.returncode:
  print(r.stdout[-3500:]);r.check_returncode()
info=subprocess.check_output(['pdfinfo','Maxwell_Unified_Research_Plan_v1.pdf'],cwd=ROOT,text=True)
(ROOT/'pdfinfo.txt').write_text(info)
print(info)
