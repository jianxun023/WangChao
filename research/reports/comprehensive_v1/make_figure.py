"""Recreate the report's synthesis figure from frozen stage-six data."""
from pathlib import Path
import csv
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':9,'pdf.fonttype':3})
data=json.loads((ROOT/'research/results/stage6_summary.json').read_text())
aggregate={row['arm']:row for row in data['aggregate']}
arms=['initial','reset_high','reset_low','carry_high','carry_low','pod']
names=['起点','RH','RL','CH','CL','POD']
colors=['#8a949c','#d9784c','#256d85','#b64d59','#72996a','#8f7aad']
fig,axs=plt.subplots(1,3,figsize=(10.7,3.6),layout='constrained')
keys=['max_relative_source_error_X','max_matched_relative_eta_error']
titles=['新源：平均最大相对误差','持续谱：平均最大匹配误差']
for ax,key,title in zip(axs[:2],keys,titles):
    means=[100*aggregate[a][key+'_mean'] for a in arms]
    stdev=[100*aggregate[a][key+'_sample_std'] for a in arms]
    ax.bar(names,means,yerr=stdev,color=colors,capsize=3,linewidth=0)
    ax.set_title(title,fontsize=10);ax.set_ylabel('误差（%）')
    ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
    for i,v in enumerate(means):
        offset=2 if key.endswith('_X') else .035
        ax.text(i,v+stdev[i]+offset,f'{v:.2f}',ha='center',fontsize=8)
    if key.endswith('_X'):ax.set_ylim(0,165)
    else:
        ax.axhline(.1,color='#555',linestyle='--',lw=.8)
        ax.text(0,.15,'严格目标 0.1%',fontsize=8);ax.set_ylim(0,1.7)
rows=list(csv.DictReader((ROOT/'research/results/stage6_per_seed.csv').open()))
for i,a in enumerate(arms[1:5]):
    values=[float(r['final_over_initial']) for r in rows if r['arm']==a]
    axs[2].scatter([i+(j-2)*.035 for j in range(5)],values,color=colors[i+1],s=22)
    axs[2].plot([i-.2,i+.2],[sum(values)/len(values)]*2,color='black',lw=1.4)
axs[2].axhline(1,color='#555',ls='--',lw=.8)
axs[2].set_xticks(range(4),names[1:5]);axs[2].set_title('共同目标：末步 / 起点',fontsize=10)
axs[2].set_ylabel('比值（小于 1 表示下降）');axs[2].grid(axis='y',alpha=.18)
fig.suptitle('第六轮：改善源算子与改善谱位置并不等价',fontsize=13)
for ext in ['pdf','png']:fig.savefig(HERE/f'latest_synthesis.{ext}',dpi=180,bbox_inches='tight')
(HERE/'latest_synthesis_data.json').write_text(json.dumps({'source':'research/results/stage6_summary.json','aggregate':data['aggregate'],'objective_ratios':rows},ensure_ascii=False,indent=2))
