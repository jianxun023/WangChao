"""Known-spectrum goal teachers; deliberately offline, not a predictive solver."""
import numpy as np
import scipy.linalg as la
from .nedelec import in_rectangle
from .projection_diagnostics import connected_root_groups


def spectral_goals(A, B, Q, exact, cfg):
    AQ, BQ = A@Q, B@Q
    At, Bt = exact.conj().T@AQ, exact.conj().T@BQ
    values, left, right = la.eig(At, Bt, left=True, right=True)
    ids = np.flatnonzero(in_rectangle(values, cfg["rectangle"]))
    ids = ids[np.lexsort((values[ids].imag, values[ids].real))]
    target, vl, vr = values[ids], left[:, ids], right[:, ids]
    groups = connected_root_groups(target, cfg["cluster_tolerance"])
    assert len(target) == 5 and [len(g) for g in groups] == [1,2,2]
    archive = dict(all_eigenvalues=values, target_eigenvalues=target, target_indices=ids,
                   left_original=vl, right_original=vr)
    HL, HR, Z = [], [], []; records = []; J = len(groups)
    for j, indices in enumerate(groups):
        ls, rs = la.svdvals(vl[:, indices]), la.svdvals(vr[:, indices])
        assert min(ls[-1]/ls[0], rs[-1]/rs[0]) > cfg["cluster_rank_floor"]
        Aj = la.qr(vl[:, indices], mode="economic")[0]
        X, R = la.qr(vr[:, indices], mode="economic")
        theta = la.solve(R.T, (R@np.diag(target[indices])).T).T
        S = AQ@X-BQ@X@theta
        leftlift = exact@Aj; an = float(la.norm(leftlift)); sn = float(la.norm(S))
        scale = max(la.norm(AQ@X)+la.norm(BQ@X@theta), 1.)
        skip = sn <= cfg["zero_right_residual_floor"]*scale
        Z.append(Aj/(np.sqrt(J)*an)); HL.append(leftlift/(np.sqrt(J)*an))
        if not skip: HR.append(S/(np.sqrt(J)*sn))
        left_defect = max(float(la.norm(vl[:, k].conj()@At-target[k]*(vl[:, k].conj()@Bt)) /
                                max(la.norm(At)+abs(target[k])*la.norm(Bt),1.)) for k in indices)
        block_defect = float(la.norm(At@X-Bt@X@theta)/max(la.norm(At@X)+la.norm(Bt@X@theta),1.))
        assert max(left_defect, block_defect) < 1e-9
        pair = la.svdvals(Aj.conj().T@Bt@X)
        records.append(dict(cluster_id=j,indices=str(indices),dimension=len(indices),
                            center_real=float(np.mean(target[indices]).real),center_imag=float(np.mean(target[indices]).imag),
                            left_relative_sigma=float(ls[-1]/ls[0]),right_relative_sigma=float(rs[-1]/rs[0]),
                            left_lift_norm=an,right_residual_norm=sn,right_zero_skipped=bool(skip),
                            left_eigen_defect=left_defect,right_block_defect=block_defect,
                            derivative_pair_sigma_min=float(pair[-1]),derivative_pair_sigma_max=float(pair[0])))
        archive.update({f"A_{j}":Aj,f"X_{j}":X,f"theta_{j}":theta,f"S_{j}":S})
    archive["Z_left"] = np.column_stack(Z)
    archive["H_left"] = np.column_stack(HL)
    archive["H_right"] = np.column_stack(HR) if HR else np.empty((A.shape[0],0),complex)
    archive["H_joint"] = np.column_stack((archive["H_left"],archive["H_right"]))/np.sqrt(2)
    return archive, records, AQ, BQ


def goal_decomposition(P, H, rank_floor=1e-10):
    complement = la.qr(P, mode="full")[0][:,P.shape[1]:]
    u, s, vh = la.svd(complement.conj().T@H, full_matrices=False, lapack_driver="gesdd")
    U = complement@u
    delta = H-P@(P.conj().T@H)
    rank = int(np.sum(s>rank_floor*s[0])) if len(s) and s[0] else 0
    checks = dict(numerical_rank=rank, columns=H.shape[1],
                  orthogonality=float(la.norm(P.conj().T@U)),
                  gram_defect=float(la.norm(U.conj().T@U-np.eye(U.shape[1]))),
                  reconstruction=float(la.norm(delta-(U*s)@vh)))
    assert max(checks[k] for k in ("orthogonality","gram_defect","reconstruction"))<1e-9
    return dict(U=U,singular_values=s,Vh=vh),checks
