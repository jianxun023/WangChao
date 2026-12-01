"""Exact full-boundary residual compression and nested greedy probes (N8/N9)."""
import numpy as np
import scipy.linalg as la
import torch
from .physics_training import DATA_REL,CACHE_REL,TRAIN_ETAS,STABILITY_ETAS

COVERAGE_REL="research/experiments/E034P_coverage_preflight/runs/E034P-20261201-001/artifacts/coverage_cache.npz"
VALIDATION_ETAS=[(1.61,.15),(2.18,-.24)]
TEST_ETAS=[(1.37,.08),(1.89,-.14),(2.31,.26)]
ARMS=("fixed32","full","adaptive")


def initial_model_rel(seed):
    return f"research/experiments/E032_physics_training/runs/E032-20261201-{seed-90:03d}/artifacts/model.pt"


def prepare_coverage_cache(data,old):
    R,Pb=data["R"],data["Pb"]
    F=data["load"]@la.solve_triangular(data["Rb"],np.eye(288))
    white=la.solve_triangular(R.T,F,lower=True)
    result={"load_gram":white.conj().T@white,"denominator":np.array(la.norm(white)**2)}
    rows=[];checks=[]
    for i,(er,ei,a,c) in enumerate((er,ei,a,c) for er,ei in TRAIN_ETAS for a,c in ((1.,1.),(2.,16.))):
        L=a*data["K"]-c*complex(er,ei)*data["M"]-1j*data["B"]
        b0=la.solve(old["train_Cb"][i],Pb.T@F)
        forcing=-old["train_D"][i].T@b0
        R0=la.solve_triangular(R.T,F-L@Pb@b0,lower=True)
        A=old["train_residual_map"][i]
        Q,B=la.qr(A,mode="economic")
        C=Q.conj().T@R0;perp=R0-Q@C
        rows.append(dict(forcing=forcing,B=B,C=C,perp_gram=perp.conj().T@perp))
        checks.append([la.norm(A-Q@B)/la.norm(A),la.norm(Q.conj().T@perp)/max(la.norm(R0),1e-30),
                       la.svdvals(B)[-1]])
    for key in rows[0]:result[key]=np.stack([r[key] for r in rows])
    result["compression_checks"]=np.array(checks)
    return result


def tensor_cache(data,old,cache):
    result={k:torch.as_tensor(cache[k]) for k in ("forcing","B","C","perp_gram","load_gram","denominator")}
    for k in ("train_Es","stable_Es","stable_tau"):result[k]=torch.as_tensor(old[k])
    result["mapping"]=torch.as_tensor(data["compressed_map"])
    return result


def projected_cache(cache,probes):
    U=torch.as_tensor(probes,dtype=torch.complex128)
    return dict(forcing=cache["forcing"]@U,C=cache["C"]@U,
        perp_energy=torch.einsum("mq,cmn,nq->c",U.conj(),cache["perp_gram"],U).real,
        denominator=torch.einsum("mq,mn,nq->",U.conj(),cache["load_gram"].to(torch.complex128),U).real)


def full_projection(cache):
    return dict(forcing=cache["forcing"],C=cache["C"],
        perp_energy=cache["perp_gram"].diagonal(dim1=-2,dim2=-1).sum(-1).real,
        denominator=cache["denominator"])


def losses(F,cache,projected):
    W,qr=torch.linalg.qr(cache["mapping"]@F,mode="reduced")
    Wc=W.to(torch.complex128)
    S=Wc.T@(cache["train_Es"]@Wc)
    coords=Wc@torch.linalg.solve(S,Wc.T@projected["forcing"])
    residual=projected["C"]-cache["B"]@coords
    per_case=(residual.abs().square().sum((-2,-1))+projected["perp_energy"])/projected["denominator"]
    sigma=torch.linalg.svdvals(Wc.T@(cache["stable_Es"]@Wc))[...,-1]
    ratios=sigma/cache["stable_tau"]
    stable=torch.relu(1-ratios).square().mean()
    return per_case.mean(),stable,dict(W=W,qr=qr,coordinates=coords,residual=residual,
        per_case=per_case,sigma=sigma,ratios=ratios)


def full_residual_gram(F,cache):
    with torch.no_grad():
        _,_,d=losses(F,cache,full_projection(cache))
        E=d["residual"]
        H=(E.mH@E+cache["perp_gram"]).mean(0)/cache["denominator"]
    H=H.numpy()
    return (H+H.conj().T)/2


def augment(probes,H,count=8):
    U=np.asarray(probes,dtype=np.complex128)
    Iminus=np.eye(U.shape[0])-U@U.conj().T
    restricted=Iminus@H@Iminus
    restricted=(restricted+restricted.conj().T)/2
    eigenvalues,eigenvectors=la.eigh(restricted)
    threshold=1e-12*max(float(la.norm(H,2)),1e-30)
    chosen=np.flatnonzero(eigenvalues>threshold)[::-1][:min(count,U.shape[0]-U.shape[1])]
    V=eigenvectors[:,chosen]
    if len(chosen):
        V-=U@(U.conj().T@V);V-=U@(U.conj().T@V)
        V,_=la.qr(V,mode="economic")
    new=np.column_stack((U,V))
    gain=float(np.trace(V.conj().T@H@V).real)
    expected=float(eigenvalues[chosen].sum())
    diag=dict(previous_count=U.shape[1],added_count=len(chosen),active_count=new.shape[1],threshold=threshold,
        selected_eigenvalues=eigenvalues[chosen].tolist(),captured_gain=gain,expected_gain=expected,
        gain_relative_defect=abs(gain-expected)/max(abs(expected),1e-30),
        orthogonality_defect=float(la.norm(new.conj().T@new-np.eye(new.shape[1]))),
        nesting_defect=float(la.norm(U-new@(new.conj().T@U))),
        skipped_near_zero=count-len(chosen))
    return new,eigenvalues,diag
