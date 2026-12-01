"""Frozen sixth-round restart policies; physical objective remains unchanged."""
import copy
import math
from pathlib import Path
import numpy as np
import torch
from . import spectral_goal as sg
from .neural_basis import SpatialBasis,edge_tensors,edge_values

ARMS=('reset_high','reset_low','carry_high','carry_low')
NEW_ARMS=ARMS[1:]
VALIDATION_ETAS=[(1.39,-.27),(2.19,.17)]
TEST_ETAS=[(1.29,-.23),(1.88,-.41),(2.32,.11)]
PREVIOUS='research/experiments/E037_goal_evaluation/runs/E037-20261201-001'
BASE='72c3fdc7e5853c449f9b60c38f08f5f9917e3add'


def warm_path(seed):return sg.initial_model_rel(seed)


def historical_path(seed):
    return f'research/experiments/E036_goal_training/runs/E036-20261201-{seed-100:03d}'


def inputs():return [sg.DATA_REL,sg.CACHE_REL,*sg.cache_paths()[:3]]


def load_problem(root):
    with np.load(Path(root)/sg.DATA_REL) as f:data=dict(f)
    with np.load(Path(root)/sg.CACHE_REL) as f:old=dict(f)
    cases=[]
    for path in sg.cache_paths()[:3]:
        with np.load(Path(root)/path) as f:cases.append(dict(f))
    return data,sg.tensor_cache(data,old,cases,'upper'),edge_tensors(data)


def learning_rate(arm,step):
    rate=3e-5+.5*(3e-4-3e-5)*(1+math.cos(math.pi*min(step,499)/499))
    return rate*(.1 if arm.endswith('low') else 1.)


def initialize(root,seed,arm):
    state=torch.load(Path(root)/warm_path(seed),map_location='cpu',weights_only=True)
    assert state['step']==500
    model=SpatialBasis('quadratic',109);model.load_state_dict(state['model'])
    optimizer=torch.optim.AdamW(model.parameters(),lr=learning_rate(arm,0),weight_decay=1e-6)
    if arm.startswith('carry'):
        optimizer.load_state_dict(copy.deepcopy(state['optimizer']))
        assert {int(v['step']) for v in optimizer.state.values()}=={500}
    for group in optimizer.param_groups:group['lr']=learning_rate(arm,0)
    return model,optimizer


def objective(model,tensors,cache):
    vals,d=sg.losses(edge_values(model,tensors),cache,'residual')
    return vals['residual']+vals['stability'],vals,d


def diagnostics(model,tensors,cache):
    with torch.no_grad():
        loss,vals,d=objective(model,tensors,cache)
        sv=torch.linalg.svdvals(cache['mapping']@edge_values(model,tensors))
    return dict(objective=float(loss),residual=float(vals['residual']),stability=float(vals['stability']),
        rank=int((sv>sv[0]*1e-10).sum()),smallest_singular_value=float(sv[-1]),largest_singular_value=float(sv[0]),
        minimum_stability_ratio=float(d['ratios'].min()),stability_violating_nodes=int((d['ratios']<1).sum()),
        schur_sigmas=d['sigma'].numpy().tolist(),ratios=d['ratios'].numpy().tolist())


def manual_step(model,optimizer,raw_gradients,alpha):
    norm=torch.sqrt(sum(g.square().sum() for g in raw_gradients));scale=torch.clamp(5./(norm+1e-6),max=1.)
    group=optimizer.param_groups[0];b1,b2=group['betas'];eps=group['eps'];decay=group['weight_decay']
    updated=[];directions=[]
    for p,g in zip(model.parameters(),raw_gradients):
        state=optimizer.state.get(p,{})
        t=int(state.get('step',0))+1;q=scale*g
        m=b1*state.get('exp_avg',torch.zeros_like(p))+(1-b1)*q
        v=b2*state.get('exp_avg_sq',torch.zeros_like(p))+(1-b2)*q.square()
        direction=decay*p.detach()+(m/(1-b1**t))/(torch.sqrt(v/(1-b2**t))+eps)
        directions.append(direction);updated.append((1-alpha*decay)*p.detach()-alpha*(direction-decay*p.detach()))
    return updated,directions,float(norm),float(scale)


def flatten(values):return torch.cat([v.detach().reshape(-1) for v in values])


def candidate_records(root):
    root=Path(root);records=[]
    for arm in ARMS:
        for seed in range(101,106):
            if arm=='reset_high':run=root/historical_path(seed)
            else:
                index=NEW_ARMS.index(arm)*5+seed-100
                run=root/f'research/experiments/E038_restart_training/runs/E038-20261201-{index:03d}'
            records.append(dict(run_id=run.name,arm=arm,seed=seed,run_path=str(run.relative_to(root)),
                artifact=str((run/'artifacts/learned_basis.npz').relative_to(root)),
                model_artifact=str((run/'artifacts/model.pt').relative_to(root)),historical_training=arm=='reset_high',primary_step=500))
    return records
