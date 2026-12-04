"""Offline missing-direction diagnostics using a saved exact test teacher."""
import numpy as np
import scipy.linalg as la


def decompose(local_test, exact_orthogonal, rank_floor=1e-10):
    """SVD in the orthogonal complement avoids spurious left singular vectors."""
    P = la.qr(local_test, mode="economic")[0]
    complement = la.qr(P, mode="full")[0][:, P.shape[1]:]
    left, singular, right = la.svd(complement.conj().T@exact_orthogonal,
                                   full_matrices=False, lapack_driver="gesdd")
    U = complement@left
    rank = int(np.sum(singular > rank_floor*singular[0])) if singular[0] else 0
    delta = exact_orthogonal-P@(P.conj().T@exact_orthogonal)
    checks = dict(orthogonality=float(la.norm(P.conj().T@U)),
                  added_gram=float(la.norm(U.conj().T@U-np.eye(len(singular)))),
                  reconstruction=float(la.norm(delta-(U*singular)@right)),
                  numerical_rank=rank)
    assert max(checks[k] for k in ("orthogonality", "added_gram", "reconstruction")) < 1e-9
    return dict(P=P, U=U, singular_values=singular, Vh=right), checks


def project_teacher(decomposition, exact_test, added):
    """Still returns r columns; added controls the intermediate test work space."""
    P, U = decomposition["P"], decomposition["U"][:, :added]
    Y = P@(P.conj().T@exact_test)
    if added:
        Y += U@(U.conj().T@exact_test)
    return Y
