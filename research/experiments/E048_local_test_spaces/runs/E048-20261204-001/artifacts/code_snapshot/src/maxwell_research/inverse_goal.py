"""Seventh-round boundary and inverse-weighted objectives, frozen before training."""
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from . import spectral_goal as sg
from . import optimizer_restart as restart
from .neural_basis import edge_values,edge_tensors

ARMS=NEW_ARMS=('boundary','inverse')
VALIDATION_ETAS=[(1.43,-.24),(2.16,.13)]
TEST_ETAS=[(1.34,-.21),(1.93,-.36),(2.29,.16)]
PREVIOUS='research/experiments/E039_restart_evaluation/runs/E039-20261201-001'
warm_path=restart.warm_path
inputs=restart.inputs
flatten=restart.flatten


def learning_rate(arm,step):
    return restart.learning_rate('reset_low',step)


def initialize(root,seed,arm):
    model,optimizer=restart.initialize(root,seed,'reset_low')
    model.goal_objective=arm
    return model,optimizer


def load_problem(root):
    root=Path(root)
    with np.load(root/sg.DATA_REL) as f:data=dict(f)
    with np.load(root/sg.CACHE_REL) as f:old=dict(f)
    cases=[]
    for path in sg.cache_paths()[:3]:
        with np.load(root/path) as f:cases.append(dict(f))
    cache=sg.tensor_cache(data,old,cases,'upper')
    inverse=[];checks=[]
    for case in cases:
        T=case['T'];B=la.solve(T,np.eye(T.shape[0]))
        inverse.append(B)
        checks.append(dict(eta_real=float(case['eta'].real),eta_imag=float(case['eta'].imag),
            condition_number=float(np.linalg.cond(T)),inverse_norm_2=float(la.svdvals(B)[0]),
            inverse_relative_residual=float(la.norm(T@B-np.eye(len(T)))/np.sqrt(len(T)))))
    cache['teacher_inverse']=torch.as_tensor(np.stack(inverse))
    cache['teacher_inverse_checks']=checks
    return data,cache,edge_tensors(data)


def losses(F,cache):
    vals,d=sg.losses(F,cache,'both')
    weighted=cache['teacher_inverse']@d['delta']
    per_eta=weighted.abs().square().sum((-2,-1))/weighted.shape[-1]
    vals['inverse']=per_eta.mean()
    d.update(weighted_delta=weighted,per_eta_inverse=per_eta)
    return vals,d


def objective(model,tensors,cache):
    vals,d=losses(edge_values(model,tensors),cache)
    return vals[model.goal_objective]+vals['stability'],vals,d


def diagnostics(model,tensors,cache):
    with torch.no_grad():
        F=edge_values(model,tensors);vals,d=losses(F,cache)
        sv=torch.linalg.svdvals(cache['mapping']@F)
    return dict(objective=float(vals[model.goal_objective]+vals['stability']),
        **{k:float(vals[k]) for k in ('boundary','inverse','residual','stability')},
        per_eta_boundary=d['per_eta_boundary'].numpy().tolist(),per_eta_inverse=d['per_eta_inverse'].numpy().tolist(),
        rank=int((sv>sv[0]*1e-10).sum()),smallest_singular_value=float(sv[-1]),largest_singular_value=float(sv[0]),
        minimum_stability_ratio=float(d['ratios'].min()),stability_violating_nodes=int((d['ratios']<1).sum()),
        schur_sigmas=d['sigma'].numpy().tolist(),ratios=d['ratios'].numpy().tolist())


def candidate_records(root):
    records=[]
    for arm in ARMS:
        for seed in range(101,106):
            index=ARMS.index(arm)*5+seed-100
            run=Path(root)/f'research/experiments/E041_inverse_training/runs/E041-20261201-{index:03d}'
            records.append(dict(run_id=run.name,arm=arm,seed=seed,run_path=str(run.relative_to(root)),
                artifact=str((run/'artifacts/learned_basis.npz').relative_to(root)),
                model_artifact=str((run/'artifacts/model.pt').relative_to(root)),historical_training=False,primary_step=500))
    return records


def subspace_gap(reference,predicted,metric):
    """Compare equal-dimensional paired-field spaces in a declared positive metric."""
    if reference.shape[1]!=predicted.shape[1]:
        return dict(valid=False,reason='dimension mismatch',gap=None)
    R=la.cholesky(metric,lower=False)
    n=len(metric)
    def whiten(A):return np.vstack((R@A[:n],R@A[n:]))
    A,B=whiten(reference),whiten(predicted)
    sa,sb=la.svdvals(A),la.svdvals(B);q=A.shape[1]
    ranks=[int(np.sum(s>s[0]*1e-10)) for s in (sa,sb)]
    if ranks!=[q,q]:return dict(valid=False,reason='rank deficient',gap=None,ranks=ranks)
    Qa=la.qr(A,mode='economic')[0];Qb=la.qr(B,mode='economic')[0]
    cross=Qa.conj().T@Qb;s=la.svdvals(cross)
    assert s[0]<1+1e-10
    s=np.clip(s,0.,1.)
    result=dict(valid=True,reason=None,gap=float(np.sqrt(max(0.,1-s[-1]**2))),
        singular_values=s.tolist(),ranks=ranks)
    if q==1:result['phase_aligned_pair_distance']=float(np.sqrt(max(0.,2-2*s[0])))
    return result
