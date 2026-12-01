"""Exact full-boundary Maxwell residuals and supervised boundary-difference loss."""
from pathlib import Path
import numpy as np
import scipy.linalg as la
import torch
from .physics_training import DATA_REL,CACHE_REL,STABILITY_ETAS

ETAS=[(1.25,.2),(1.8,.2),(2.35,.2),(1.8,-.2),(2.35,-.45)]
DOMAINS={"upper":[0,1,2],"spread":[0,3,4]}
ARMS=("residual_upper","residual_spread","boundary_upper","boundary_spread")
VALIDATION_ETAS=[(1.47,-.31),(2.11,.14)]
TEST_ETAS=[(1.31,-.18),(1.97,-.38),(2.27,.09)]
CACHE_ROOT="research/experiments/E036P_goal_preflight/runs/E036P-20261201-001/artifacts"


def initial_model_rel(seed):
    return f"research/experiments/E034_coverage_training/runs/E034-20261201-{seed-95:03d}/artifacts/model.pt"


def cache_paths():
    return [f"{CACHE_ROOT}/case_{i}.npz" for i in range(len(ETAS))]


def prepare_case(data,old,eta):
    R,Rb,Pb,Z=data["R"],data["Rb"],data["Pb"],old["Z"]
    F=data["load"]@la.solve_triangular(Rb,np.eye(288))
    white=la.solve_triangular(R.T,F,lower=True);denominator=float(la.norm(white)**2)
    rows=[];full_traces=[];bases=[];checks=[]
    for a,c in ((1.,1.),(2.,16.)):
        L=a*data["K"]-c*eta*data["M"]-1j*data["B"]
        Cb=Pb.T@L@Pb;D=Pb.T@L@Z;CinvD=la.solve(Cb,D)
        Es=Z.T@L@Z-D.T@CinvD
        b0=la.solve(Cb,Pb.T@F);forcing=-D.T@b0
        correction=Z-Pb@CinvD
        R0=la.solve_triangular(R.T,F-L@Pb@b0,lower=True)
        A=la.solve_triangular(R.T,L@correction,lower=True)
        Q,B=la.qr(A,mode="economic");C=Q.conj().T@R0;perp=R0-Q@C
        O=Rb@correction[data["boundary"]]
        base=Rb@(Pb@b0)[data["boundary"]]
        U=la.solve(L,F);full=Rb@U[data["boundary"]]
        rows.append(dict(Es=Es,forcing=forcing,B=B,C=C,perp_energy=float(la.norm(perp)**2),O=O))
        bases.append(base);full_traces.append(full)
        checks.append(dict(boundary_sigma_min=float(la.svdvals(Cb)[-1]),full_L_sigma_min=float(la.svdvals(L)[-1]),
            residual_map_sigma_min=float(la.svdvals(B)[-1]),qr_defect=float(la.norm(A-Q@B)/la.norm(A)),
            perpendicular_defect=float(la.norm(Q.conj().T@perp)/la.norm(R0)),
            teacher_solve_relative_residual=float(la.norm(F-L@U)/la.norm(F))))
    T=full_traces[1]-full_traces[0]
    result={key:np.stack([r[key] for r in rows]) for key in rows[0]}
    result.update(denominator=np.array(denominator),T=T,delta0=bases[1]-bases[0]-T,
        T_frobenius_squared=np.array(la.norm(T)**2),T_sigma_min=np.array(la.svdvals(T)[-1]),eta=np.array(eta))
    return result,checks


def load_cases(root):
    result=[]
    for path in cache_paths():
        with np.load(Path(root)/path) as f:result.append(dict(f))
    return result


def tensor_cache(data,old,cases,domain):
    selected=[cases[i] for i in DOMAINS[domain]]
    result={key:torch.as_tensor(np.concatenate([r[key] for r in selected],axis=0))
        for key in ("Es","forcing","B","C","O","perp_energy")}
    for key in ("delta0","T_frobenius_squared"):
        result[key]=torch.as_tensor(np.stack([r[key] for r in selected]))
    result["denominator"]=torch.as_tensor(selected[0]["denominator"])
    for key in ("stable_Es","stable_tau"):result[key]=torch.as_tensor(old[key])
    result["mapping"]=torch.as_tensor(data["compressed_map"])
    return result


def losses(F,cache,objective="both"):
    W,qr=torch.linalg.qr(cache["mapping"]@F,mode="reduced");Wc=W.to(torch.complex128)
    reduced=Wc.T@(cache["Es"]@Wc)
    X=Wc@torch.linalg.solve(reduced,Wc.T@cache["forcing"])
    values={};details=dict(W=W,qr=qr,coordinates=X)
    if objective in ("both","residual"):
        residual=cache["C"]-cache["B"]@X
        per_case=(residual.abs().square().sum((-2,-1))+cache["perp_energy"])/cache["denominator"]
        values["residual"]=per_case.mean();details["per_case_residual"]=per_case
    if objective in ("both","boundary"):
        correction=cache["O"]@X
        delta=cache["delta0"]+correction[1::2]-correction[::2]
        per_eta=delta.abs().square().sum((-2,-1))/cache["T_frobenius_squared"]
        values["boundary"]=per_eta.mean();details.update(delta=delta,per_eta_boundary=per_eta)
    sigma=torch.linalg.svdvals(Wc.T@(cache["stable_Es"]@Wc))[...,-1]
    ratios=sigma/cache["stable_tau"]
    values["stability"]=torch.relu(1-ratios).square().mean();details.update(sigma=sigma,ratios=ratios)
    return values,details
