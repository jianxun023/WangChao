"""Fixed-discrete structural and root-cluster diagnostics; no work on import."""
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
from .nedelec import whitened


def shared_maps(interior, boundary, size):
    """Sparse maps x=(u_i,v_i,t) -> u,v, with exactly one common trace."""
    ni, nb = len(interior), len(boundary)
    shape = (size, 2 * ni + nb)
    first = sp.coo_matrix(
        (np.ones(ni + nb),
         (np.r_[interior, boundary], np.r_[np.arange(ni), 2 * ni + np.arange(nb)])),
        shape=shape).tocsr()
    second = sp.coo_matrix(
        (np.ones(ni + nb),
         (np.r_[interior, boundary], np.r_[ni + np.arange(ni), 2 * ni + np.arange(nb)])),
        shape=shape).tocsr()
    return first, second


def coupled_pencil(K, M, first, second):
    return (2 * first.T @ K @ first - second.T @ K @ second,
            16 * first.T @ M @ first - second.T @ M @ second)


def pair_basis(internal, lift):
    n, p = internal.shape
    q = lift.shape[1]
    S = np.zeros((2 * n, 2 * p + q), dtype=np.result_type(internal, lift))
    S[:n, :p] = internal
    S[n:, p:2*p] = internal
    S[:n, 2*p:] = lift
    S[n:, 2*p:] = lift
    return S


def whiten_pair(A, metric_factor):
    n = len(metric_factor)
    return np.vstack((metric_factor @ A[:n], metric_factor @ A[n:]))


class BoundaryResponse:
    """Physical boundary coordinates; source order 1 then 0."""
    def __init__(self, data, basis=None):
        self.data = data
        rb = data["Rb"]
        rbi = la.solve_triangular(rb, np.eye(len(rb)), lower=False)
        if basis is None:
            self.K, self.M, self.B = [data[x] for x in ("K", "M", "B")]
            self.load = data["load"] @ rbi
            self.trace = rb @ data["J"].T
            gram = data["G"]
        else:
            P = basis
            self.K, self.M, self.B = [P.T @ data[x] @ P for x in ("K", "M", "B")]
            self.load = P.T @ data["load"] @ rbi
            self.trace = rb @ P[data["boundary"]]
            gram = P.T @ data["G"] @ P
        self.white = [whitened(x, gram) for x in (self.K, self.M, self.B)]

    def evaluate(self, eta, derivative=False, stability=False):
        values, derivatives, checks = [], [], []
        for a, c in ((2., 16.), (1., 1.)):
            L = a * self.K - c * eta * self.M - 1j * self.B
            lu = la.lu_factor(L)
            response = la.lu_solve(lu, self.load)
            values.append(self.trace @ response)
            if derivative:
                derivatives.append(self.trace @ la.lu_solve(lu, c * self.M @ response))
            if stability:
                Kw, Mw, Bw = self.white
                s = la.svdvals(a * Kw - c * eta * Mw - 1j * Bw)
                checks.append(dict(beta=float(s[-1]), relative_sigma=float(s[-1]/s[0]),
                                   solve_residual=float(la.norm(L @ response-self.load)/la.norm(self.load))))
        return values[0]-values[1], (derivatives[0]-derivatives[1] if derivative else None), checks


def derivative_audit(operator, eta, steps):
    value, derivative, checks = operator.evaluate(eta, derivative=True, stability=True)
    rows = []
    for scale in steps:
        h = scale * max(1., abs(eta))
        plus = operator.evaluate(eta+h)[0]
        minus = operator.evaluate(eta-h)[0]
        fd = (plus-minus)/(2*h)
        rows.append(dict(step=float(h), relative_error=float(
            la.norm(fd-derivative)/max(la.norm(derivative), 1e-30))))
    return value, derivative, checks, rows


def root_coordinates(T, derivative, dimension):
    Uall, singular, Vh = la.svd(T)
    VAll = Vh.conj().T
    U, V = Uall[:, -dimension:], VAll[:, -dimension:]
    Uc, Vc = Uall[:, :-dimension], VAll[:, :-dimension]
    D = Uc.conj().T @ T @ Vc
    G = U.conj().T @ derivative @ V
    gs = la.svdvals(G)
    return dict(U=U, V=V, Uc=Uc, Vc=Vc, D=D, G=G, singular=singular,
                G_singular=gs, G_inverse_norm=float(1/gs[-1]),
                G_condition=float(gs[0]/gs[-1]))


def field_error_split(reference, predicted, whitened_space):
    """Operator gaps plus exact Frobenius Pythagorean decomposition."""
    Q = la.qr(reference, mode="economic")[0]
    Z = la.qr(predicted, mode="economic")[0]
    W = whitened_space
    Pq = W @ (W.conj().T @ Q)
    Zq = Z @ (Z.conj().T @ Q)
    best, actual, internal = Q-Pq, Q-Zq, Pq-Zq
    best2, actual2, inner2 = [float(la.norm(A, "fro")**2) for A in (best, actual, internal)]
    return dict(
        best_gap=float(la.svdvals(best)[0]), actual_gap=float(la.svdvals(actual)[0]),
        best_fro_squared=best2, actual_fro_squared=actual2, within_space_fro_squared=inner2,
        representation_fraction=best2/actual2 if actual2>1e-14 else None,
        pythagorean_relative_defect=abs(actual2-best2-inner2)/max(actual2, 1e-14),
        predicted_space_inclusion_defect=float(la.norm(Z-W@(W.conj().T@Z))),
    )
