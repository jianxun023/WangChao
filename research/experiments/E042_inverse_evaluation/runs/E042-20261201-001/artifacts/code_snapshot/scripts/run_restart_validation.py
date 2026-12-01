"""E038V: common fresh validation for new and historical candidates, then freeze."""
import argparse
from datetime import datetime,timezone
import json
import time
from pathlib import Path
import numpy as np
import torch
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research import optimizer_restart as opt
from run_restart_preflight import preregistration
import run_neural_evaluation as common

ROOT=Path(__file__).resolve().parents[1]


def checked_candidates():
    records=opt.candidate_records(ROOT)
    for r in records:
        run=ROOT/r['run_path'];s=json.loads((run/'metrics/summary.json').read_text())
        assert json.loads((run/'status.json').read_text())['state']=='completed'
        assert s['primary_step']==r['primary_step']==500 and s['seed']==r['seed']
        assert s['arm']==('residual_upper' if r['historical_training'] else r['arm'])
        state=torch.load(ROOT/r['model_artifact'],weights_only=True,map_location='cpu');assert state['step']==500
        r.update(sha256=sha256(ROOT/r['artifact']),model_sha256=sha256(ROOT/r['model_artifact']))
        if r['historical_training']:r['previous_id']=r['run_id']
    return records


def work(run,config):
    start=time.perf_counter()
    with np.load(ROOT/opt.sg.DATA_REL) as f:data=dict(f)
    Rbi,factors,caches=common.prepare_full_sources(data,etas=opt.VALIDATION_ETAS)
    for c in caches:c['boundary_norm_2']=common.norm2(c['T'])
    setup=time.perf_counter()-start;rows=[];models=[]
    for r in config['models']:
        assert sha256(ROOT/r['artifact'])==r['sha256']
        with np.load(ROOT/r['artifact']) as f:P=f['P']
        start=time.perf_counter();sources=common.evaluate_sources_cached(P,data,Rbi,factors,caches)
        for q,c in zip(sources,caches):
            q['boundary_operator_denominator']=c['boundary_norm_2']
            q['relative_boundary_operator_error']=q['boundary_operator_error']/c['boundary_norm_2'] if c['boundary_norm_2']>1e-14 else None
        rows.extend({**{k:r[k] for k in ('run_id','arm','seed')},**q} for q in sources)
        models.append({**r,'validation_max_rho_point':max(q['rho_point'] for q in sources),
            'validation_max_relative_source_error_X':max(q['max_relative_source_error_X'] for q in sources),'seconds':time.perf_counter()-start})
        common.csv_write(run/'metrics/sources.csv',rows);dump(run/'metrics/partial_models.json',models)
        print(r['arm'],r['seed'],'validation rho',models[-1]['validation_max_rho_point'],flush=True)
    scores={arm:float(np.mean([r['validation_max_rho_point'] for r in models if r['arm']==arm])) for arm in opt.ARMS}
    selected=min(scores,key=lambda arm:(scores[arm],arm))
    result=dict(models=models,validation_scores=scores,selected_arm=selected,setup_seconds=setup,model_count=len(models),
        all_residual_bounds_cover=all(r['residual_bounds_cover'] for r in rows),test_evaluated=False)
    return result,f"## 实际结果\n\n20个最后500步候选完成全边界新验证，四组分数为{scores}，预设规则选择{selected}。源/边界误差、ρ与残差界原值保留。没有读取新测试或重新计算谱标签；运行完成后才生成引用本运行哈希的外部冻结文件。历史RH五个模型按相同新验证点重新评价。\n"


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);a=p.parse_args();records=checked_candidates()
    path=ROOT/'research/results/stage6_selection.json';assert not path.exists(),'Selection already exists; do not replace'
    inputs=[opt.sg.DATA_REL]
    for r in records:inputs.extend([r['artifact'],r['model_artifact'],r['run_path']+'/metrics/summary.json',r['run_path']+'/status.json'])
    cfg=dict(models=records,validation_etas=opt.VALIDATION_ETAS,rule='minimum five-seed mean maximum validation rho_point; ties alphabetical',input_artifacts=inputs)
    run=execute_run(ROOT,'E038V_restart_validation',a.run_id,cfg,preregistration('E038V 四组候选统一新验证',cfg),work)
    result=json.loads((run/'metrics/summary.json').read_text())
    freeze=dict(frozen_at_utc=datetime.now(timezone.utc).isoformat(),rule=cfg['rule'],selected_arm=result['selected_arm'],validation_scores=result['validation_scores'],models=result['models'],
        validation_run=str(run.relative_to(ROOT)),validation_summary_sha256=sha256(run/'metrics/summary.json'),validation_manifest_sha256=sha256(run/'output_manifest.json'),test_evaluated_at_freeze=False)
    dump(path,freeze);print('Frozen selection:',result['selected_arm'],flush=True)
