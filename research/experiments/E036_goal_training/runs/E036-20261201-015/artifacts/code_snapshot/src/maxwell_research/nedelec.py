"""Lowest-order, edge-integral Nedelec elements on affine tetrahedra.

Global edges point from smaller to larger vertex index.  Matrices use
test rows and trial columns.  No numerical experiment runs on import.
"""
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
from scipy.io import loadmat

LOCAL_EDGES = tuple(combinations(range(4), 2))
LOCAL_FACES = tuple(combinations(range(4), 3))


@dataclass
class System:
    points: np.ndarray
    cells: np.ndarray
    edges: np.ndarray
    boundary_faces: np.ndarray
    boundary_edges: np.ndarray
    interior_edges: np.ndarray
    boundary_vertices: np.ndarray
    K: sp.csr_matrix
    M: sp.csr_matrix
    B: sp.csr_matrix
    D: sp.csr_matrix
    volume: float
    surface_area: float
    quadrature_error_mass: float
    quadrature_error_boundary: float
    edge_dof_error: float

    @property
    def G(self):
        return self.K + self.M + self.B

    @property
    def Hb(self):
        return self.B[self.boundary_edges][:, self.boundary_edges].toarray()

    @property
    def load(self):
        return self.B[:, self.boundary_edges].toarray()


def load_mesh(directory, level):
    directory = Path(directory)
    points = np.asarray(loadmat(directory / "Vp.mat")["Vp"].flat[level], dtype=float)
    cells = np.asarray(loadmat(directory / "T.mat")["T"].flat[level], dtype=int) - 1
    return points, cells


def local_geometry(vertices):
    affine = np.column_stack((np.ones(4), vertices))
    inverse = la.inv(affine)
    gradients = inverse[1:].T
    volume = abs(la.det((vertices[1:] - vertices[0]).T)) / 6
    if volume <= 0:
        raise ValueError("Degenerate tetrahedron")
    coefficients = np.zeros((6, 4, 3))
    curls = np.zeros((6, 3))
    for e, (a, b) in enumerate(LOCAL_EDGES):
        coefficients[e, a] = gradients[b]
        coefficients[e, b] = -gradients[a]
        curls[e] = 2 * np.cross(gradients[a], gradients[b])
    return volume, coefficients, curls


def assemble(points, cells, independent_checks=True):
    points = np.asarray(points, dtype=float)
    # Sorting vertices preserves the physical tetrahedron and fixes edge signs.
    cells = np.sort(np.asarray(cells, dtype=int), axis=1)
    edge_set = sorted({tuple(c[[a, b]]) for c in cells for a, b in LOCAL_EDGES})
    edges = np.asarray(edge_set, dtype=int)
    edge_lookup = {e: i for i, e in enumerate(edge_set)}
    face_owners = {}
    for ti, c in enumerate(cells):
        for f in LOCAL_FACES:
            face_owners.setdefault(tuple(c[list(f)]), []).append((ti, f))
    if any(len(v) > 2 for v in face_owners.values()):
        raise ValueError("Nonmanifold tetrahedral mesh")
    exterior = {f: owners[0] for f, owners in face_owners.items() if len(owners) == 1}
    boundary_faces = np.asarray(sorted(exterior), dtype=int)
    boundary_edge_set = {tuple(f[[a, b]]) for f in boundary_faces for a, b in combinations(range(3), 2)}
    boundary_edges = np.asarray(sorted(edge_lookup[e] for e in boundary_edge_set))
    interior_edges = np.setdiff1d(np.arange(len(edges)), boundary_edges)
    boundary_vertices = np.unique(boundary_faces)
    rows, cols, kv, mv, bv = [], [], [], [], []
    volume_total = area_total = 0.0
    mass_check = boundary_check = edge_check = 0.0
    alpha, beta = (5 + 3*np.sqrt(5))/20, (5 - np.sqrt(5))/20
    tetra_q = np.full((4, 4), beta)
    np.fill_diagonal(tetra_q, alpha)
    face_q = np.array([[2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3]])
    for ti, cell in enumerate(cells):
        vertices = points[cell]
        volume, coeff, curls = local_geometry(vertices)
        volume_total += volume
        indices = np.array([edge_lookup[tuple(cell[[a, b]])] for a, b in LOCAL_EDGES])
        moment = volume * (np.ones((4, 4)) + np.eye(4)) / 20
        mass = np.einsum("epd,pq,fqd->ef", coeff, moment, coeff)
        stiffness = volume * curls @ curls.T
        boundary = np.zeros((6, 6))
        if independent_checks:
            values = np.einsum("qp,epd->qed", tetra_q, coeff)
            mass_q = volume / 4 * np.einsum("qed,qfd->ef", values, values)
            mass_check = max(mass_check, la.norm(mass - mass_q) / la.norm(mass))
            dofs = np.zeros((6, 6))
            for row, (a, b) in enumerate(LOCAL_EDGES):
                lambdas = np.zeros(4)
                lambdas[[a, b]] = 0.5
                basis_at_mid = np.einsum("p,epd->ed", lambdas, coeff)
                dofs[row] = basis_at_mid @ (vertices[b] - vertices[a])
            edge_check = max(edge_check, float(np.max(np.abs(dofs - np.eye(6)))))
        for f in LOCAL_FACES:
            if tuple(cell[list(f)]) not in exterior:
                continue
            verts = vertices[list(f)]
            cross = np.cross(verts[1] - verts[0], verts[2] - verts[0])
            area = la.norm(cross) / 2
            normal = cross / (2*area)
            area_total += area
            projection = np.eye(3) - np.outer(normal, normal)
            tangent = coeff[:, list(f)] @ projection
            # Trace is identically zero for edges outside this boundary face.
            for e, (a, b) in enumerate(LOCAL_EDGES):
                if a not in f or b not in f:
                    tangent[e] = 0
            face_moment = area * (np.ones((3, 3)) + np.eye(3)) / 12
            contribution = np.einsum("epd,pq,fqd->ef", tangent, face_moment, tangent)
            boundary += contribution
            if independent_checks:
                values = np.einsum("qp,epd->qed", face_q, tangent)
                boundary_q = area / 3 * np.einsum("qed,qfd->ef", values, values)
                boundary_check = max(boundary_check, la.norm(contribution-boundary_q)/la.norm(contribution))
        rows.extend(np.repeat(indices, 6))
        cols.extend(np.tile(indices, 6))
        kv.extend(stiffness.ravel())
        mv.extend(mass.ravel())
        bv.extend(boundary.ravel())
    shape = (len(edges), len(edges))
    def sparse(values):
        result = sp.coo_matrix((values, (rows, cols)), shape=shape).tocsr()
        result.eliminate_zeros()
        return result
    row = np.repeat(np.arange(len(edges)), 2)
    D = sp.coo_matrix((np.tile([-1., 1.], len(edges)), (row, edges.ravel())),
                      shape=(len(edges), len(points))).tocsr()
    return System(points, cells, edges, boundary_faces, boundary_edges, interior_edges,
                  boundary_vertices, sparse(kv), sparse(mv), sparse(bv), D,
                  volume_total, area_total, mass_check, boundary_check, edge_check)


def source_matrix(system, eta, material=1, delta=0.0):
    if material == 1:
        return 2*system.K - 16*(eta+delta*eta**2)*system.M - 1j*system.B
    return system.K - eta*system.M - 1j*system.B


def source_derivative(system, eta, material=1, delta=0.0):
    return (-16*(1+2*delta*eta) if material == 1 else -1)*system.M


def boundary_operator(system, eta, delta=0.0, derivative=False):
    load = system.load
    b = system.boundary_edges
    responses, derivatives = [], []
    for j in (1, 0):
        matrix = source_matrix(system, eta, j, delta).toarray()
        factor = la.lu_factor(matrix)
        sol = la.lu_solve(factor, load)
        responses.append(sol[b])
        if derivative:
            ds = la.lu_solve(factor, -source_derivative(system, eta, j, delta) @ sol)
            derivatives.append(ds[b])
    result = responses[0] - responses[1]
    return (result, derivatives[0]-derivatives[1]) if derivative else result


def transmission_pencil(system):
    """Symmetric indefinite pencil for A=2I, N=16I, shared tangential trace."""
    i, b = system.interior_edges, system.boundary_edges
    def build(matrix, a, c):
        ii, ib = matrix[i][:, i], matrix[i][:, b]
        bi, bb = matrix[b][:, i], matrix[b][:, b]
        return sp.bmat([[a*ii, None, a*ib],
                        [None, -c*ii, -c*ib],
                        [a*bi, -c*bi, (a-c)*bb]], format="csr")
    return build(system.K, 2., 1.), build(system.M, 16., 1.)


def reconstruct_fields(system, vector):
    i, b = system.interior_edges, system.boundary_edges
    ni = len(i)
    u, v = np.zeros(len(system.edges), complex), np.zeros(len(system.edges), complex)
    u[i], v[i] = vector[:ni], vector[ni:2*ni]
    u[b] = v[b] = vector[2*ni:]
    norm = np.sqrt(np.real(np.vdot(u, system.M@u)+np.vdot(v, system.M@v)))
    return u/norm, v/norm


def rectangle_nodes(bounds, n_per_side):
    x0, x1, y0, y1 = bounds
    corners = [x0+1j*y0, x1+1j*y0, x1+1j*y1, x0+1j*y1]
    return np.concatenate([a+(b-a)*np.arange(n_per_side)/n_per_side
                           for a, b in zip(corners, corners[1:]+corners[:1])])


def in_rectangle(values, bounds):
    x0, x1, y0, y1 = bounds
    return (values.real > x0) & (values.real < x1) & (values.imag > y0) & (values.imag < y1)


def whitened(matrix, gram):
    """R^{-H} matrix R^{-1}, with gram = R^H R."""
    R = la.cholesky(gram, lower=False)
    left = la.solve_triangular(R.conj().T, matrix, lower=True)
    return la.solve_triangular(R.T, left.T, lower=True).T
