"""Differentiable Schur-complement Maxwell residuals in fixed neural spaces."""
import numpy as np
import scipy.linalg as la
import torch

DATA_REL="research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
CACHE_REL="research/experiments/E032P_physics_preflight/runs/E032P-20261201-001/artifacts/physics_cache.npz"
TRAIN_ETAS=[(1.25,.2),(1.8,.2),(2.35,.2)]
STABILITY_ETAS=[(x,y) for x in (1.35,1.8,2.25) for y in (-.2,-.5)]
VALIDATION_ETAS=[(1.52,.12),(2.02,-.22)]
TEST_ETAS=[(1.28,.07),(1.74,-.09),(2.34,-.27)]
PROBE_SEED=20261203


def initial_model_rel(seed):
    return f"research/experiments/E030_neural_basis/runs/E030-20261201-{seed-95:03d}/artifacts/model.pt"


def prepare_physics_cache(data):
    R,Pb,compressed=data["R"],data["Pb"],data["compressed_map"]
    A=R@data["QE"]
    Ua=la.solve(compressed@compressed.T,compressed@A.T,assume_a="pos").T
    Z=la.solve_triangular(R,Ua)
    probes,_=la.qr(np.random.default_rng(PROBE_SEED).standard_normal((288,32)),mode="economic")
    Rbi=la.solve_triangular(data["Rb"],np.eye(288))
    load=data["load"]@Rbi@probes
    white_load=la.solve_triangular(R.T,load,lower=True)
    denominator=float(la.norm(white_load)**2)
    teacher_coordinates=Z.T@data["G"]@data["teacher"]
    result=dict(Z=Z,probes=probes,teacher_coordinates=teacher_coordinates,
                representation_relative_defect=np.array(la.norm(Z@compressed-data["QE"])/la.norm(data["QE"])))
    def case(eta,a,c):
        L=a*data["K"]-c*eta*data["M"]-1j*data["B"]
        Cb=Pb.T@L@Pb;D=Pb.T@L@Z;E=Z.T@L@Z
        CinvD=la.solve(Cb,D)
        Es=E-D.T@CinvD
        c0=la.solve(Cb,Pb.T@load)
        forcing=-D.T@c0
        residual0=la.solve_triangular(R.T,load-L@Pb@c0,lower=True)
        residual_map=la.solve_triangular(R.T,L@(Z-Pb@CinvD),lower=True)
        return dict(Es=Es,forcing=forcing,residual0=residual0,residual_map=residual_map,
                    denominator=denominator,Cb=Cb,D=D,CinvD=CinvD,c0=c0,L=L)
    training=[case(complex(er,ei),a,c) for er,ei in TRAIN_ETAS for a,c in ((1.,1.),(2.,16.))]
    for name in training[0]:
        # L is reconstructed from fixed K/M/B for independent verification.
        if name!="L":result["train_"+name]=np.stack([v[name] for v in training])
    stable=[case(complex(er,ei),2.,16.) for er,ei in STABILITY_ETAS]
    for name in ("Es","Cb","D","CinvD"):
        result["stable_"+name]=np.stack([v[name] for v in stable])
    sigma=np.array([la.svdvals(teacher_coordinates.T@v["Es"]@teacher_coordinates)[-1] for v in stable])
    result["stable_pod_sigma"]=sigma
    result["stable_tau"]=.8*sigma
    result["train_boundary_minimum_singular_value"]=np.array([la.svdvals(v["Cb"])[-1] for v in training])
    result["stable_boundary_minimum_singular_value"]=np.array([la.svdvals(v["Cb"])[-1] for v in stable])
    return result


def tensor_cache(data,cache):
    names=("train_Es","train_forcing","train_residual0","train_residual_map",
           "train_denominator","stable_Es","stable_tau")
    result={key:torch.as_tensor(cache[key]) for key in names}
    result["mapping"]=torch.as_tensor(data["compressed_map"])
    result["target"]=torch.as_tensor(data["target"])
    return result


def physical_losses(F,cache,include_stability=True):
    coefficients=cache["mapping"]@F
    W,qr_factor=torch.linalg.qr(coefficients,mode="reduced")
    Wc=W.to(torch.complex128)
    reduced=Wc.T@(cache["train_Es"]@Wc)
    rhs=Wc.T@cache["train_forcing"]
    a=torch.linalg.solve(reduced,rhs)
    coordinates=Wc@a
    residual=cache["train_residual0"]-cache["train_residual_map"]@coordinates
    losses=residual.abs().square().sum(dim=(-2,-1))/cache["train_denominator"]
    loss_residual=losses.mean()
    if include_stability:
        stable_reduced=Wc.T@(cache["stable_Es"]@Wc)
        sigma=torch.linalg.svdvals(stable_reduced)[...,-1]
        ratios=sigma/cache["stable_tau"]
        loss_stable=torch.relu(1-ratios).square().mean()
    else:
        sigma=ratios=None
        loss_stable=F.new_zeros(())
    return loss_residual,loss_stable,dict(W=W,qr_factor=qr_factor,
        sigma=sigma,ratios=ratios,per_case_residual=losses,coordinates=coordinates,residual=residual)


def fitting_loss_from_edges(F,cache):
    return (cache["mapping"]@F-cache["target"]).square().sum()/128
