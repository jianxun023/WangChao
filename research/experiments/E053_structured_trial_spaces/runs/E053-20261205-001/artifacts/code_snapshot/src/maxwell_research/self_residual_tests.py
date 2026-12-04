"""One-pass test correction using only a local solver's own predicted spectrum.

No reference fields, exact inverse-test teacher or file I/O enter this module.
"""
import numpy as np
import scipy.linalg as la
from .projection_diagnostics import connected_root_groups


def normalize_test(P, A, B, Q, shift, floor):
    """Enforce Q* L Y0 = I with a reduced 576-by-576 solve."""
    L = (A-shift*B).conj().T
    E = P.conj().T @ (A-shift*B) @ Q
    singular = la.svdvals(E)
    if singular[-1] <= floor*singular[0]:
        raise ValueError("Initial reduced shift matrix is numerically singular")
    Y0 = la.solve(E.conj(), P.T).T
    R0 = L @ Y0-Q
    defect = la.norm(Q.conj().T @ L @ Y0-np.eye(Q.shape[1]))/np.sqrt(Q.shape[1])
    assert defect < 1e-9
    return Y0, R0, dict(anchor_singular_values=singular, anchor_identity_defect=float(defect))


def predicted_residuals(AQ, BQ, values, vectors, P, cfg):
    """Retain all predicted in-region modes, including any spurious modes."""
    groups = connected_root_groups(values, cfg["cluster_tolerance"])
    blocks, records, archive = [], [], {}
    for j, indices in enumerate(groups):
        original = vectors[:, indices]
        singular = la.svdvals(original)
        if singular[-1] <= cfg["cluster_rank_floor"]*singular[0]:
            raise ValueError("Rank-deficient initial predicted cluster")
        X, R = la.qr(original, mode="economic")
        theta = la.solve(R.T, (R @ np.diag(values[indices])).T).T
        S = AQ @ X-BQ @ X @ theta
        scale = max(la.norm(AQ @ X)+la.norm(BQ @ X @ theta), 1.)
        norm = float(la.norm(S))
        skip = norm <= cfg["zero_residual_floor"]*scale
        defect = float(la.norm(P.conj().T @ S)/scale)
        assert defect < cfg["structural_tolerance"]
        if not skip:
            blocks.append(S/(np.sqrt(len(groups))*norm))
        records.append(dict(cluster_id=j, indices=str(indices), dimension=len(indices),
                            center_real=float(np.mean(values[indices]).real),
                            center_imag=float(np.mean(values[indices]).imag),
                            residual_norm=norm, zero_skipped=bool(skip),
                            coefficient_relative_sigma=float(singular[-1]/singular[0]),
                            projected_residual_defect=defect))
        archive.update({f"X_{j}":X, f"theta_{j}":theta, f"S_{j}":S})
    H = np.column_stack(blocks) if blocks else np.empty((AQ.shape[0], 0), complex)
    return H, records, archive


def constrained_directions(H, Y0, Q, L, cfg, limit=None):
    """SVD of the obliquely projected input; keep only requested leading modes."""
    projected = H-Y0 @ (Q.conj().T @ (L @ H))
    if H.shape[1]:
        U, singular, Vh = la.svd(projected, full_matrices=False, lapack_driver="gesdd")
        rank = int(np.sum(singular > max(cfg["direction_rank_floor"]*singular[0],
                                         cfg["direction_absolute_floor"])))
    else:
        U, singular, Vh = np.empty_like(H), np.empty(0), np.empty((0, 0), complex)
        rank = 0
    keep = min(rank, limit) if limit is not None else rank
    Z = U[:, :keep]
    kernel_defect = float(la.norm(Q.conj().T @ L @ Z)/max(la.norm(L)*la.norm(Z), 1.))
    assert kernel_defect < cfg["structural_tolerance"]
    checks = dict(input_columns=H.shape[1], numerical_rank=rank, retained_columns=keep,
                  projected_input_norm=float(la.norm(projected)), input_norm=float(la.norm(H)),
                  projection_amplification=float(la.norm(projected)/max(la.norm(H), 1e-30)),
                  kernel_relative_defect=kernel_defect)
    return dict(Z=Z, singular_values=singular, Vh=Vh[:keep]), checks


def correct_once(Y0, R0, Z, L, Q, cfg):
    """One small least-squares correction; never iterate to a full solve."""
    H = L @ Z
    if Z.shape[1]:
        U, singular, Vh = la.svd(H, full_matrices=False, lapack_driver="gesdd")
        keep = singular > cfg["inverse_rank_floor"]*singular[0]
        Ur, sr, vr = U[:, keep], singular[keep], Vh[keep]
        coefficients = -vr.conj().T @ ((Ur.conj().T @ R0)/sr[:, None])
    else:
        singular = np.empty(0); Ur = np.empty((L.shape[0], 0), complex)
        coefficients = np.empty((0, Y0.shape[1]), complex); keep = np.empty(0, bool)
    Y1 = Y0+Z @ coefficients
    residual = L @ Y1-Q
    projected = R0-Ur @ (Ur.conj().T @ R0)
    before, after = float(la.norm(R0)), float(la.norm(residual))
    removed = float(la.norm(Ur.conj().T @ R0)**2)
    checks = dict(directions=Z.shape[1], least_squares_rank=int(keep.sum()),
                  residual_before=before, residual_after=after,
                  residual_ratio=after/max(before, 1e-30), removed_residual_energy=removed,
                  residual_formula_defect=float(la.norm(residual-projected)/max(before, 1.)),
                  energy_identity_defect=float(abs(before**2-after**2-removed)/max(before**2, 1.)),
                  anchor_identity_defect=float(la.norm(Q.conj().T @ L @ Y1-np.eye(Q.shape[1]))/np.sqrt(Q.shape[1])))
    assert max(checks[k] for k in ("residual_formula_defect", "energy_identity_defect", "anchor_identity_defect")) < cfg["structural_tolerance"]
    assert after <= before*(1+cfg["structural_tolerance"])+1e-12
    P = la.qr(Y1, mode="economic")[0]
    return Y1, P, dict(coefficients=coefficients, least_squares_singular_values=singular), checks
