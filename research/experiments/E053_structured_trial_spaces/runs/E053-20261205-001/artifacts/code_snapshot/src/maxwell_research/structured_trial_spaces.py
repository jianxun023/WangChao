"""Geometry/constraint-based trial-space enrichment without reference fields."""
import numpy as np
import scipy.linalg as la


def structural_blocks(data,mat,W,cfg):
    """Complete zero-trace interiors for each field and the common trace lift."""
    K,M,D=data["K"],data["M"],data["D"]
    interior,boundary=data["interior"],data["boundary"]
    G=K+M;C1,C0=mat["C1"],mat["C0"]
    gradient=D.T@M
    null=la.null_space(gradient[:,interior],rcond=cfg["constraint_rank_floor"])
    R=la.cholesky(null.T@G[np.ix_(interior,interior)]@null)
    Z=np.zeros((len(K),null.shape[1]))
    Z[interior]=la.solve_triangular(R.T,null.T,lower=True).T
    I1,I0=C1.T@G@Z,C0.T@G@Z
    T=C1.T@G@W+C0.T@G@W
    Rt=la.cholesky(T.T@T)
    trace=la.solve_triangular(Rt.T,T.T,lower=True).T
    checks=dict(interior_dimension=Z.shape[1],trace_dimension=trace.shape[1],
        lift_trace_defect=float(la.norm(W[boundary]-np.eye(len(boundary)))),
        lift_gradient_defect=float(la.norm(gradient@W)),
        interior_gradient_defect=float(la.norm(gradient@Z)),
        interior_gram_defect=float(la.norm(Z.T@G@Z-np.eye(Z.shape[1]))),
        first_map_defect=float(la.norm(C1@I1-Z)),second_map_defect=float(la.norm(C0@I0-Z)),
        first_other_field_defect=float(la.norm(C0@I1)),second_other_field_defect=float(la.norm(C1@I0)),
        trace_conversion_defect=float(max(la.norm(C1@T-W),la.norm(C0@T-W))))
    assert checks["interior_dimension"]==289 and checks["trace_dimension"]==288
    assert max(v for k,v in checks.items() if k.endswith("defect"))<cfg["structural_tolerance"]
    return dict(I1=I1,I0=I0,trace=trace),dict(interior_physical_basis=Z,trace_cholesky=Rt),checks


def enrich(base,blocks,switches,cfg):
    """Preserve the original basis columns and append all missing directions."""
    selected=[blocks[k] for k,flag in zip(("I1","I0","trace"),switches) if flag]
    if selected:
        raw=np.column_stack(selected);missing=raw-base@(base.T@raw)
        U,s,_=la.svd(missing,full_matrices=False,lapack_driver="gesdd")
        rank=int(np.sum(s>max(cfg["space_rank_floor"]*s[0],cfg["space_absolute_floor"])))
        projected=U[:,:rank]-base@(base.T@U[:,:rank])
        added=la.qr(projected,mode="economic")[0]
        coverage=float(la.norm(raw-np.column_stack((base,added))@(np.column_stack((base,added)).T@raw))/max(la.norm(raw),1.))
    else:
        added=np.empty((base.shape[0],0));s=np.empty(0);rank=0;coverage=0.
    Q=np.column_stack((base,added));expected=576+33*switches[0]+33*switches[1]+224*switches[2]
    check=dict(final_dofs=Q.shape[1],added_dimensions=rank,expected_dimensions=expected,
               gram_defect=float(la.norm(Q.T@Q-np.eye(Q.shape[1]))),block_coverage_defect=coverage,
               original_space_inclusion_defect=float(la.norm(base-Q@(Q.T@base))))
    assert Q.shape[1]==expected
    assert max(check[k] for k in ("gram_defect","block_coverage_defect","original_space_inclusion_defect"))<cfg["structural_tolerance"]
    return Q,dict(added=added,missing_singular_values=s),check
