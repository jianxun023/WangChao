"""Local shared-trace test spaces and coarse edge-integral prolongation."""
from itertools import product
import time
import numpy as np
import scipy.linalg as la
from .nedelec import LOCAL_EDGES, assemble, load_mesh
from .u0_diagnostics import shared_maps
from .local_reference import metric_basis


def native_context(ctx):
    d=ctx["data"];j1,j0=shared_maps(d["interior"],d["boundary"],len(d["K"]))
    C=np.vstack((ctx["C1"][d["interior"]],ctx["C0"][d["interior"]],ctx["C1"][d["boundary"]]))
    Gc=np.asarray(j1.T@ctx["G"]@j1+j0.T@ctx["G"]@j0)
    constraints=np.vstack((d["D"].T@d["M"]@j1,d["D"].T@d["M"]@j0))
    return dict(J1=j1,J0=j0,C=C,Gc=Gc,dual_map=C.T@Gc,constraints=constraints)


def local_spaces(system,ctx,native,overlap):
    tick=time.perf_counter();d=ctx["data"];ni=len(d["interior"])
    interior_position={int(e):i for i,e in enumerate(d["interior"])}
    boundary_position={int(e):i for i,e in enumerate(d["boundary"])}
    lookup={tuple(e):i for i,e in enumerate(system.edges)};adjacent=[[] for _ in system.edges]
    for ti,cell in enumerate(system.cells):
        for a,b in LOCAL_EDGES:adjacent[lookup[tuple(cell[[a,b]])]].append(ti)
    bary=system.points[system.cells].mean(axis=1);spaces=[];archive={};records=[]
    for pid,key in enumerate(product((0,1),repeat=3)):
        low=np.asarray(key)*.5-overlap;high=np.asarray(key)*.5+.5+overlap
        mask=np.all((bary>=low-1e-12)&(bary<=high+1e-12),axis=1)
        active=[e for e in range(len(system.edges)) if np.all(mask[adjacent[e]])]
        ii=[interior_position[e] for e in active if e in interior_position]
        bb=[boundary_position[e] for e in active if e in boundary_position]
        indices=np.asarray(ii+[ni+i for i in ii]+[2*ni+i for i in bb],int)
        null=la.null_space(native["constraints"][:,indices],rcond=1e-11)
        if null.shape[1]:
            gram=null.T@native["Gc"][np.ix_(indices,indices)]@null
            R=la.cholesky(gram);coeff=la.solve_triangular(R.T,null.T,lower=True).T
        else:coeff=null
        V=native["dual_map"][:,indices]@coeff
        physical=np.zeros((920,coeff.shape[1]));physical[indices]=coeff
        constraint=float(la.norm(native["constraints"][:,indices]@coeff))
        conversion=float(la.norm(native["C"]@V-physical)/max(la.norm(physical),1.))
        gram_defect=float(la.norm(V.T@V-np.eye(V.shape[1])))
        assert max(constraint,conversion,gram_defect)<1e-9
        spaces.append(V);archive[f"patch_{pid}_indices"]=indices;archive[f"patch_{pid}_coefficients"]=coeff
        archive[f"patch_{pid}_cells"]=np.flatnonzero(mask);archive[f"patch_{pid}_active_edges"]=np.asarray(active)
        records.append(dict(patch_id=pid,key=str(key),overlap=overlap,cells=int(mask.sum()),raw_coordinates=len(indices),
                            dimension=V.shape[1],constraint_defect=constraint,conversion_defect=conversion,gram_defect=gram_defect))
    raw=np.column_stack(spaces);_,R,_=la.qr(raw,mode="economic",pivoting=True);diagonal=abs(np.diag(R))
    union_rank=int(np.sum(diagonal>1e-10*diagonal[0])) if diagonal.size else 0
    return spaces,archive,records,union_rank,time.perf_counter()-tick


def edge_prolongation(fine,coarse,tolerance=1e-10):
    """Integrate each coarse edge basis along every oriented fine edge."""
    inverses=np.stack([la.inv(np.column_stack((np.ones(4),coarse.points[c]))) for c in coarse.cells])
    gradients=inverses[:,1:,:].transpose(0,2,1)
    edge_lookup={tuple(e):i for i,e in enumerate(coarse.edges)}
    local_edge_indices=np.asarray([[edge_lookup[tuple(c[[a,b]])] for a,b in LOCAL_EDGES] for c in coarse.cells])
    P=np.zeros((len(fine.edges),len(coarse.edges)));coverage=[]
    for fi,(va,vb) in enumerate(fine.edges):
        a,b=fine.points[va],fine.points[vb];direction=b-a
        start=np.einsum("j,tjk->tk",np.r_[1.,a],inverses)
        end=np.einsum("j,tjk->tk",np.r_[1.,b],inverses);slope=end-start
        lo=np.zeros(len(coarse.cells));hi=np.ones(len(coarse.cells));eligible=np.ones(len(coarse.cells),bool)
        for j in range(4):
            positive=slope[:,j]>tolerance;negative=slope[:,j]<-tolerance;flat=~(positive|negative)
            eligible&=~(flat&(start[:,j]<-tolerance))
            lo[positive]=np.maximum(lo[positive],-start[positive,j]/slope[positive,j])
            hi[negative]=np.minimum(hi[negative],-start[negative,j]/slope[negative,j])
        eligible&=(hi-lo>tolerance)
        cuts=np.unique(np.clip(np.r_[0.,1.,lo[eligible],hi[eligible]],0.,1.));covered=0.
        for left,right in zip(cuts[:-1],cuts[1:]):
            if right-left<=tolerance:continue
            middle=(left+right)/2
            owners=np.flatnonzero(eligible&(lo<=middle+tolerance)&(hi>=middle-tolerance))
            if not len(owners):raise ValueError(f"Fine edge {fi} is not covered by the coarse mesh")
            cell=int(owners[0]);lam=start[cell]+middle*slope[cell]
            for ei,(i,j) in enumerate(LOCAL_EDGES):
                value=lam[i]*gradients[cell,j]-lam[j]*gradients[cell,i]
                P[fi,local_edge_indices[cell,ei]]+=(right-left)*np.dot(value,direction)
            covered+=right-left
        coverage.append(abs(covered-1.))
    scalar=np.zeros((len(fine.points),len(coarse.points)))
    for i,point in enumerate(fine.points):
        lam=np.einsum("j,tjk->tk",np.r_[1.,point],inverses)
        owner=int(np.flatnonzero(np.all(lam>=-tolerance,axis=1))[0]);scalar[i,coarse.cells[owner]]=lam[owner]
    coarse_directions=coarse.points[coarse.edges[:,1]]-coarse.points[coarse.edges[:,0]]
    fine_directions=fine.points[fine.edges[:,1]]-fine.points[fine.edges[:,0]]
    checks=dict(edge_interval_coverage_defect=float(max(coverage)),
                constant_field_defect=float(la.norm(P@coarse_directions-fine_directions)),
                gradient_commuting_defect=float(la.norm(P@coarse.D.toarray()-fine.D@scalar)))
    assert max(checks.values())<1e-9
    return P,scalar,checks


def coarse_space(root,level,system,ctx,native):
    tick=time.perf_counter();coarse=assemble(*load_mesh(root/"reference/matlab_3d",level))
    prolong,scalar,checks=edge_prolongation(system,coarse)
    j1,j0=shared_maps(coarse.interior_edges,coarse.boundary_edges,len(coarse.edges))
    first=np.asarray(prolong@j1);second=np.asarray(prolong@j0)
    d=ctx["data"];D=d["D"];M=d["M"];dg=D.T@M@D
    first-=D@la.solve(dg,D.T@M@first,assume_a="pos")
    second-=D@la.solve(dg,D.T@M@second,assume_a="pos")
    raw=np.vstack((first[d["interior"]],second[d["interior"]],first[d["boundary"]]))
    coordinates=native["dual_map"]@raw
    V,diag=metric_basis(coordinates,np.eye(866))
    checks.update(level=level,raw_dimension=raw.shape[1],dimension=V.shape[1],
                  shared_trace_defect=float(la.norm(first[d["boundary"]]-second[d["boundary"]])),
                  constraint_defect=float(la.norm(native["constraints"]@raw)),
                  conversion_defect=float(la.norm(native["C"]@coordinates-raw)/max(la.norm(raw),1.)))
    assert max(checks[k] for k in ("shared_trace_defect","constraint_defect","conversion_defect"))<1e-9
    return V,dict(prolongation=prolong,scalar_prolongation=scalar,raw_native=raw,V=V,rank_diagonal=diag),checks,time.perf_counter()-tick


def factor_spaces(spaces,L,floor):
    factors=[];checks=[];matrix_seconds=factor_seconds=check_seconds=0.
    for i,V in enumerate(spaces):
        tick=time.perf_counter();small=V.conj().T@L@V;matrix_seconds+=time.perf_counter()-tick
        tick=time.perf_counter();s=la.svdvals(small) if small.size else np.empty(0);check_seconds+=time.perf_counter()-tick
        rel=float(s[-1]/s[0]) if len(s) else None
        valid=not len(s) or rel>floor
        tick=time.perf_counter();factor=la.lu_factor(small) if len(s) and valid else None;factor_seconds+=time.perf_counter()-tick
        factors.append((V,factor));checks.append(dict(block=i,dimension=V.shape[1],beta=float(s[-1]) if len(s) else None,
                                                     relative_sigma=rel,valid=bool(valid)))
    return factors,checks,dict(matrix_seconds=matrix_seconds,factor_seconds=factor_seconds,check_seconds=check_seconds)


def apply_local(factors,rhs):
    output=np.zeros_like(rhs,dtype=complex)
    for V,factor in factors:
        if V.shape[1]:
            if factor is None:raise ValueError("Unusable local factor")
            output+=V@la.lu_solve(factor,V.conj().T@rhs)
    return output


def balanced_action(local,coarse,L,rhs):
    y0=apply_local(coarse,rhs)
    correction=apply_local(local,rhs-L@y0)
    return y0+correction-apply_local(coarse,L@correction)
