"""Deterministic constrained local POD dictionaries for the U1 pilot."""
from itertools import product
import numpy as np
import scipy.linalg as la
from scipy.sparse.linalg import splu


def right_inverse_cholesky(gram):
    R = la.cholesky(gram, lower=False)
    return la.solve_triangular(R, np.eye(len(R)), lower=False)


def metric_basis(raw, gram, tolerance=1e-10):
    """Rank-revealing weighted QR; a stable reference construction, not local."""
    if raw.shape[1] == 0:
        return raw.copy(), np.empty(0)
    R = la.cholesky(gram, lower=False)
    Q, triangular, piv = la.qr(R@raw, mode="economic", pivoting=True)
    diagonal = abs(np.diag(triangular))
    rank = int(np.sum(diagonal > tolerance*diagonal[0])) if diagonal.size and diagonal[0]>1e-13 else 0
    return la.solve_triangular(R,Q[:,:rank],lower=False),diagonal


def constrained_basis(active, data):
    A = data["D"].T@data["M"][:,active]
    null = la.null_space(A,rcond=1e-11)
    small = null.T@(data["K"]+data["M"])[np.ix_(active,active)]@null
    local = null@right_inverse_cholesky(small) if null.shape[1] else null
    result = np.zeros((len(data["K"]),local.shape[1]))
    result[active] = local
    return result


def pod_in_space(space, snapshots, metric):
    coeff = space.T@metric@snapshots
    U,s,_ = la.svd(coeff,full_matrices=False)
    # Keep the complete feasible space, including zero-energy directions if any.
    if U.shape[1] < space.shape[1]:
        U = np.column_stack((U,la.null_space(U.T)))
        s = np.r_[s,np.zeros(U.shape[1]-len(s))]
    return space@U,s


def reference_lift(data):
    i,b = data["interior"],data["boundary"]
    G = data["K"]+data["M"]
    W = data["J"].copy()
    W[i] = -la.solve(G[np.ix_(i,i)],G[np.ix_(i,b)],assume_a="pos")
    return W


def patch_indices(system, overlap=.25):
    bary = system.points[system.cells].mean(axis=1)
    adjacent = [[] for _ in system.edges]
    lookup = {tuple(e):i for i,e in enumerate(system.edges)}
    from itertools import combinations
    for ti,cell in enumerate(system.cells):
        for a,b in combinations(sorted(cell),2):
            adjacent[lookup[(a,b)]].append(ti)
    mid = system.points[system.edges].mean(axis=1)
    owners = (mid>=.5-1e-12).astype(int)
    result=[]
    for key in product((0,1),repeat=3):
        lo=np.asarray(key)*.5-overlap
        hi=np.asarray(key)*.5+.5+overlap
        cells=np.all((bary>=lo-1e-12)&(bary<=hi+1e-12),axis=1)
        active=np.asarray([e for e in system.interior_edges if np.all(cells[adjacent[e]])],dtype=int)
        boundary_local=np.flatnonzero(np.all(owners[system.boundary_edges]==np.asarray(key),axis=1))
        result.append(dict(key=key,active=active,boundary_local=boundary_local,cells=np.flatnonzero(cells)))
    assert sum(len(p["boundary_local"]) for p in result)==len(system.boundary_edges)
    return result


def source_teachers(system,data,etas):
    Rbi=la.solve_triangular(data["Rb"],np.eye(len(data["Rb"])),lower=False)
    load=data["load"]@Rbi
    teachers={0:[],1:[]}
    checks=[]
    for real,imag in etas:
        eta=real+1j*imag
        for material,a,c in ((1,2.,16.),(0,1.,1.)):
            L=(a*system.K-c*eta*system.M-1j*system.B).tocsc()
            X=splu(L).solve(load.astype(complex))
            teachers[material].append(X)
            checks.append(dict(material=material,eta_real=real,eta_imag=imag,
                               relative_residual=float(la.norm(L@X-load)/la.norm(load))))
    return teachers,checks


def build_dictionary(system,data,teachers):
    G=data["K"]+data["M"]
    W=reference_lift(data)
    Gt=2*W.T@G@W
    real={j:np.column_stack([part for X in teachers[j] for part in (X.real,X.imag)]) for j in (1,0)}
    Y0={j:real[j]-W@real[j][data["boundary"]] for j in (1,0)}
    Yt=np.column_stack([real[j][data["boundary"]] for j in (1,0)])
    direction=system.points[system.edges[:,1]]-system.points[system.edges[:,0]]
    coarse,_=metric_basis(direction[data["boundary"]],Gt)
    full_i=constrained_basis(data["interior"],data)
    global_i={j:pod_in_space(full_i,Y0[j],G) for j in (1,0)}
    Rt=la.cholesky(Gt,lower=False)
    complement=la.null_space((Rt@coarse).T)
    trace_space=la.solve_triangular(Rt,complement,lower=False)
    global_tail,global_trace_s=pod_in_space(trace_space,Yt,Gt)
    global_trace=np.column_stack((coarse,global_tail))
    patches=patch_indices(system)
    local=[]
    for patch in patches:
        Q=constrained_basis(patch["active"],data)
        modes={j:pod_in_space(Q,Y0[j],G) for j in (1,0)}
        b=patch["boundary_local"]
        raw=np.zeros((len(Gt),len(b)))
        raw[b]=right_inverse_cholesky(Gt[np.ix_(b,b)])
        trace,ts=pod_in_space(raw,Yt,Gt)
        local.append(dict(**patch,feasible=Q,interior=modes,trace=trace,trace_singular=ts))
    return dict(W=W,G=G,Gt=Gt,coarse=coarse,global_interior=global_i,
                global_trace=global_trace,global_trace_singular=global_trace_s,
                full_interior=full_i,local=local,real_snapshots=real)


def local_space(dictionary,p,q,full_trace=False,all_feasible=False):
    d=dictionary
    parts={}
    raw_counts={}
    for j in (1,0):
        blocks=[x["feasible"] if all_feasible else x["interior"][j][0][:,:p] for x in d["local"]]
        raw=np.column_stack(blocks)
        parts[j],_=metric_basis(raw,d["G"])
        raw_counts[j]=raw.shape[1]
    if full_trace:
        trace=right_inverse_cholesky(d["Gt"])
        raw_trace=len(trace)
    else:
        raw=np.column_stack([x["trace"][:,:q] for x in d["local"]])
        raw_trace=raw.shape[1]+d["coarse"].shape[1]
        remainder=raw-d["coarse"]@(d["coarse"].T@d["Gt"]@raw)
        tail,_=metric_basis(remainder,d["Gt"])
        trace=np.column_stack((d["coarse"],tail))
    return parts[1],parts[0],trace,dict(raw_p1=raw_counts[1],raw_p0=raw_counts[0],raw_q=raw_trace)
