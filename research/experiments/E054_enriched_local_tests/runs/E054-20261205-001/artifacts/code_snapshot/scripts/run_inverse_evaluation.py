"""E042: fresh-source evaluation, complete discrete spectra and field subspaces."""
import argparse,csv,json,shutil,time
from pathlib import Path
import numpy as np
import scipy.linalg as la
from maxwell_research.archive import execute_run,dump,sha256
from maxwell_research.neural_basis import physical_basis
from maxwell_research import inverse_goal as opt
from run_inverse_preflight import preregistration
import run_neural_evaluation as common

ROOT=Path(__file__).resolve().parents[1]
PREVIOUS=ROOT/opt.PREVIOUS


def baseline_models():
    models=[dict(run_id='pod128',arm='pod',seed=None,artifact=None,previous_id='pod128')]
    for seed in range(101,106):
        for arm,path,identifier in [
            ('initial',(ROOT/opt.warm_path(seed)).parents[1],f'initial-{seed}'),
            ('residual',ROOT/f'research/experiments/E038_restart_training/runs/E038-20261201-{seed-100:03d}',f'E038-20261201-{seed-100:03d}')]:
            artifact=str((path/'artifacts/learned_basis.npz').relative_to(ROOT))
            models.append(dict(run_id=identifier,arm=arm,seed=seed,artifact=artifact,
                sha256=sha256(ROOT/artifact),previous_id=identifier))
    return models


def reference_fields(data,reference,Af,Bf):
    vals,vecs=la.eig(Af,Bf);ids=np.flatnonzero(common.in_rectangle(vals,common.RECTANGLE))
    ids=ids[np.lexsort((vals[ids].imag,vals[ids].real))]
    assert len(ids)==len(reference)==5
    assert np.max(np.abs(vals[ids]-reference))<1e-9
    fields=[];residual=[];I,b=data['interior'],data['boundary'];p=len(I)
    for index in ids:
        x=vecs[:,index];u=np.zeros(len(data['G']),complex);v=u.copy()
        u[I]=x[:p];v[I]=x[p:2*p];u[b]=x[2*p:];v[b]=x[2*p:]
        scale=np.sqrt(np.vdot(u,data['G']@u).real+np.vdot(v,data['G']@v).real)
        fields.append(np.stack((u/scale,v/scale)))
        residual.append(float(la.norm(Af@x-vals[index]*(Bf@x))/((la.norm(Af)+abs(vals[index])*la.norm(Bf))*la.norm(x))))
    assert max(residual)<1e-12
    clusters=[]
    for i,e in enumerate(reference):
        hit=next((c for c in clusters if abs(e-reference[c[0]])/abs(reference[c[0]])<1e-8),None)
        if hit is None:clusters.append([i])
        else:hit.append(i)
    assert sorted(map(len,clusters))==[1,2,2]
    return np.asarray(fields),clusters,residual


def field_comparison(arrays,matching,full_fields,clusters,data):
    mapping={int(r['reference_index']):int(r['predicted_index']) for r in matching}
    rows=[]
    for cluster_id,indices in enumerate(clusters):
        predicted=[mapping[i] for i in indices if i in mapping]
        for name,metric in [('L2',data['M']),('Hcurl',data['K']+data['M'])]:
            row=dict(cluster_id=cluster_id,reference_indices=';'.join(map(str,indices)),
                dimension=len(indices),metric=name,valid=False,gap=None,phase_aligned_pair_distance=None,reason='missing matched root')
            if len(predicted)==len(indices):
                A=full_fields[indices].reshape(len(indices),-1).T
                B=arrays['target_fields'][predicted].reshape(len(indices),-1).T
                result=opt.subspace_gap(A,B,metric)
                row.update({k:result[k] for k in ('valid','gap','reason')})
                row['phase_aligned_pair_distance']=result.get('phase_aligned_pair_distance')
            rows.append(row)
    return rows


def work(run,config):
    t0=time.perf_counter();selection=json.loads((ROOT/config['selection_artifact']).read_text())
    with np.load(ROOT/opt.sg.DATA_REL) as f:data=dict(f)
    with np.load(PREVIOUS/'artifacts/full_reference.npz') as f:
        reference=f['target_eigenvalues'];full_poles=[f['source_0_poles'],f['source_1_poles']]
    shutil.copy2(PREVIOUS/'artifacts/full_reference.npz',run/'artifacts/full_reference.npz')
    Af,Bf=common.full_pencil(data);start=time.perf_counter()
    full_fields,clusters,ref_residual=reference_fields(data,reference,Af,Bf)
    np.savez_compressed(run/'artifacts/full_reference_fields.npz',target_eigenvalues=reference,target_fields=full_fields,
        normalized_pencil_residuals=np.asarray(ref_residual))
    field_reference_seconds=time.perf_counter()-start
    Rbi,factors,caches=common.prepare_full_sources(data,etas=opt.TEST_ETAS)
    for c in caches:c['boundary_norm_2']=common.norm2(c['T'])
    previous=json.loads((PREVIOUS/'metrics/summary.json').read_text());previous_stats={r['run_id']:r for r in previous['models']}
    previous_rows={}
    for name in ('root_matching','root_residuals'):
        with (PREVIOUS/f'metrics/{name}.csv').open() as f:previous_rows[name]=list(csv.DictReader(f))
    setup=time.perf_counter()-t0;summaries=[];source_rows=[];root_rows=[];match_rows=[];field_rows=[]
    spectral_keys=['root_count','reference_root_count','matched_count','strict_1e_minus_3_count','missed_reference_count',
        'extra_prediction_count','max_matched_relative_eta_error','source_0_poles_in_rectangle','source_1_poles_in_rectangle',
        'max_reduced_pencil_residual','max_full_pencil_residual','max_pencil_boundary_equivalence_defect']
    for model in config['baseline_models']+selection['models']:
        if model['arm']=='pod':P,internal,_,_=physical_basis(data['teacher'],data)
        else:
            assert sha256(ROOT/model['artifact'])==model['sha256']
            with np.load(ROOT/model['artifact']) as f:P=f['P'];internal=f['internal']
        start=time.perf_counter();sources=common.evaluate_sources_cached(P,data,Rbi,factors,caches)
        for row,c in zip(sources,caches):
            row['boundary_operator_denominator']=c['boundary_norm_2']
            row['relative_boundary_operator_error']=row['boundary_operator_error']/c['boundary_norm_2'] if c['boundary_norm_2']>1e-14 else None
        source_seconds=time.perf_counter()-start;start=time.perf_counter();reused='previous_id' in model
        if reused:
            oldid=model['previous_id'];spectral={key:previous_stats[oldid][key] for key in spectral_keys}
            def old_rows(name):
                return [{k:v for k,v in r.items() if k not in ('run_id','family','seed','arm')} for r in previous_rows[name] if r['run_id']==oldid]
            matching=old_rows('root_matching');roots=old_rows('root_residuals')
            src=PREVIOUS/f'artifacts/{oldid}_spectrum.npz';dest=run/f'artifacts/{model["run_id"]}_spectrum.npz'
            shutil.copy2(src,dest);assert sha256(src)==sha256(dest)
            with np.load(dest) as f:arrays=dict(f)
        else:
            matching,spectral,roots,arrays=common.spectral_evaluation(internal,P,data,reference,Af,Bf)
            np.savez_compressed(run/f'artifacts/{model["run_id"]}_spectrum.npz',**arrays)
        spectrum_seconds=time.perf_counter()-start;start=time.perf_counter()
        fields=field_comparison(arrays,matching,full_fields,clusters,data);field_seconds=time.perf_counter()-start
        identity={k:model[k] for k in ('run_id','arm','seed')}
        for collection,target in ((sources,source_rows),(matching,match_rows),(roots,root_rows),(fields,field_rows)):
            target.extend({**identity,**r} for r in collection)
        summary={**identity,'internal_rank':internal.shape[1],'total_dimension':P.shape[1],
            'max_relative_source_error_X':max(r['max_relative_source_error_X'] for r in sources),
            'max_relative_boundary_operator_error':max(r['relative_boundary_operator_error'] for r in sources),
            'max_rho_point':max(r['rho_point'] for r in sources),'max_reciprocity_defect':max(r['reciprocity_defect'] for r in sources),
            'minimum_beta_reduced':min(r['minimum_beta_reduced'] for r in sources),
            'residual_bounds_cover':all(r['residual_bounds_cover'] for r in sources),
            'gram_condition':float(np.linalg.cond(P.T@data['G']@P)),**spectral,
            'field_all_clusters_valid':all(r['valid'] for r in fields),
            'max_field_subspace_gap_L2':max(r['gap'] for r in fields if r['metric']=='L2') if all(r['valid'] for r in fields) else None,
            'max_field_subspace_gap_Hcurl':max(r['gap'] for r in fields if r['metric']=='Hcurl') if all(r['valid'] for r in fields) else None,
            'spectrum_reused':reused,'source_evaluation_seconds':source_seconds,'spectrum_or_copy_seconds':spectrum_seconds,
            'field_comparison_seconds':field_seconds}
        summaries.append(summary);dump(run/'metrics/partial_models.json',summaries)
        for name,rows in [('models',summaries),('sources',source_rows),('root_matching',match_rows),('root_residuals',root_rows),('field_subspaces',field_rows)]:
            common.csv_write(run/f'metrics/{name}.csv',rows)
        print({k:summary[k] for k in ('run_id','arm','max_relative_source_error_X','max_matched_relative_eta_error',
            'extra_prediction_count','max_field_subspace_gap_L2','max_field_subspace_gap_Hcurl')},flush=True)
    result=dict(selected_arm=selection['selected_arm'],model_count=len(summaries),setup_seconds=setup,
        field_reference_seconds=field_reference_seconds,reference_clusters=clusters,reference_max_residual=max(ref_residual),models=summaries,
        full_source_poles_in_rectangle=[int(np.sum(common.in_rectangle(z,common.RECTANGLE))) for z in full_poles],
        all_residual_bounds_cover=all(r['residual_bounds_cover'] for r in summaries),cached_spectra_count=sum(r['spectrum_reused'] for r in summaries))
    return result,'''## 实际结果与范围

本次比较10个新模型、5个历史低学习率残差模型、5个共同起点和1个POD。三个新源点全部重算；10套新谱完整求解，11套不变谱/场从第六轮逐字节复用。全阶参考场重新计算并核对参考根，所有模型按一个单根和两个双根簇比较联合L²、H(curl)场子空间。

全部原始根、源极点、场、残差、匹配与场距离保存在metrics和artifacts。场距离是同一网格上的子空间误差，不是连续精确场误差；源算子误差也不等于特征场误差。所有比较发生在验证选择冻结之后，没有据测试结果改选模型或检查点。数值证据的组间解释见第七轮汇总报告。
'''


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);a=p.parse_args()
    rel='research/results/stage7_selection.json';selection=json.loads((ROOT/rel).read_text());v=ROOT/selection['validation_run']
    assert sha256(v/'metrics/summary.json')==selection['validation_summary_sha256']
    assert sha256(v/'output_manifest.json')==selection['validation_manifest_sha256']
    for model in selection['models']:assert sha256(ROOT/model['model_artifact'])==model['model_sha256']
    baselines=baseline_models();inputs=[opt.sg.DATA_REL,opt.sg.CACHE_REL,rel,selection['validation_run']+'/output_manifest.json']
    inputs.extend(str((PREVIOUS/p).relative_to(ROOT)) for p in ['artifacts/full_reference.npz','metrics/summary.json','metrics/root_matching.csv','metrics/root_residuals.csv'])
    inputs.extend(m['artifact'] for m in baselines+selection['models'] if m['artifact'])
    inputs.extend(m['model_artifact'] for m in selection['models'])
    inputs.extend(str((PREVIOUS/f'artifacts/{m["previous_id"]}_spectrum.npz').relative_to(ROOT)) for m in baselines)
    cfg=dict(selection_artifact=rel,baseline_models=baselines,test_etas=opt.TEST_ETAS,rectangle=common.RECTANGLE,
        match_relative_eta_cutoff=.1,strict_relative_eta_threshold=.001,reference_cluster_relative_tolerance=1e-8,
        field_metrics=['joint L2','joint Hcurl'],input_artifacts=inputs)
    execute_run(ROOT,'E042_inverse_evaluation',a.run_id,cfg,preregistration('E042：检查新源、特征值和两个电场',cfg),work)
