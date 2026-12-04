"""Reference coordinate maps for E046; not an online reduced solver."""
from pathlib import Path
import time
import numpy as np
import scipy.linalg as la
from .u0_diagnostics import shared_maps, field_error_split, whiten_pair

DATA = "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
REF = "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz"
E044 = "research/experiments/E044_local_space_pilot/runs/E044-20261204-001"
E045 = "research/experiments/E045_trace_data_diagnostic/runs/E045-20261204-001"


def load_npz(path):
    with np.load(path) as handle:
        return dict(handle)


def field_maps(artifact, lift):
    z1, z0, trace = (artifact[k] for k in ("Z1", "Z0", "R"))
    n = z1.shape[0]
    return (np.column_stack((z1, np.zeros((n, z0.shape[1])), lift @ trace)),
            np.column_stack((np.zeros((n, z1.shape[1])), z0, lift @ trace)))


def context(root):
    root = Path(root)
    data = load_npz(root / DATA)
    ref = load_npz(root / REF)
    old = load_npz(root / E044 / "artifacts/dictionary.npz")
    full = load_npz(root / E044 / "artifacts/control_global.npz")
    trial = load_npz(root / E045 / "artifacts/coupled_q64.npz")
    c1, c0 = field_maps(full, old["W"])
    s1, s0 = field_maps(trial, old["W"])
    K, M = data["K"], data["M"]
    G = K + M
    gram = c1.T @ G @ c1 + c0.T @ G @ c0
    assert la.norm(gram-np.eye(len(gram))) < 1e-9
    raw_q = c1.T @ G @ s1 + c0.T @ G @ s0
    q = la.qr(raw_q, mode="economic")[0]
    defect = max(la.norm(c1@raw_q-s1)/la.norm(s1), la.norm(c0@raw_q-s0)/la.norm(s0))
    assert defect < 1e-9
    A = 2*c1.T @ K @ c1 - c0.T @ K @ c0
    B = 16*c1.T @ M @ c1 - c0.T @ M @ c0
    j1, j0 = shared_maps(data["interior"], data["boundary"], len(K))
    gc = np.asarray(j1.T @ G @ j1 + j0.T @ G @ j0)
    reference_coordinates = c1.T @ G @ ref["target_fields"][:, 0, :].T + c0.T @ G @ ref["target_fields"][:, 1, :].T
    return dict(data=data, reference=ref, dictionary=old, full=full, trial=trial,
                C1=c1, C0=c0, Q=q, A=A, B=B, G=G, RH=la.cholesky(G),
                Rc=la.cholesky(gc), reference_coordinates=reference_coordinates,
                trial_conversion_defect=float(defect), clusters=[[0], [1, 2], [3, 4]])


def connected_root_groups(values, tolerance):
    remaining = set(range(len(values)))
    groups = []
    while remaining:
        group = {min(remaining)}
        frontier = set(group)
        remaining -= group
        while frontier:
            added = {j for j in remaining if any(abs(values[i]-values[j]) <=
                     tolerance*max(1., abs(values[i]), abs(values[j])) for i in frontier)}
            group |= added
            remaining -= added
            frontier = added
        groups.append(sorted(group))
    return groups


def score_saved_spectrum(run, cfg, ctx, case_id, arm, all_values, target_values,
                         coefficients, timing, match_roots, csv_write):
    """Reconstruct in the same trial space and retain every in-region root."""
    tick = time.perf_counter()
    data, Q, G = ctx["data"], ctx["Q"], ctx["G"]
    M, K = data["M"], data["K"]
    coords = Q @ coefficients
    fields = np.stack((ctx["C1"]@coords, ctx["C0"]@coords), axis=1).transpose(2, 1, 0)
    norm = np.sqrt(np.einsum("kji,il,kjl->k", fields.conj(), M, fields).real)
    fields /= norm[:, None, None]
    coords /= norm[None, :]
    matches, stats = match_roots(ctx["reference"]["target_eigenvalues"], target_values)
    mapping = {r["reference_index"]: r["predicted_index"] for r in matches}
    ref_fields = ctx["reference"]["target_fields"]
    white_space = whiten_pair(np.vstack((ctx["C1"]@Q, ctx["C0"]@Q)), ctx["RH"])
    cluster_rows, individual = [], []
    for cid, indices in enumerate(ctx["clusters"]):
        ref = ref_fields[indices].reshape(len(indices), -1).T
        valid = all(i in mapping for i in indices)
        if valid:
            pred = fields[[mapping[i] for i in indices]].reshape(len(indices), -1).T
            split = field_error_split(whiten_pair(ref, ctx["RH"]), whiten_pair(pred, ctx["RH"]), white_space)
        else:
            qr = la.qr(whiten_pair(ref, ctx["RH"]), mode="economic")[0]
            best = float(la.svdvals(qr-white_space@(white_space.conj().T@qr))[0])
            split = {k: None for k in ("actual_gap", "best_fro_squared", "actual_fro_squared",
                      "within_space_fro_squared", "representation_fraction", "pythagorean_relative_defect",
                      "predicted_space_inclusion_defect")}
            split["best_gap"] = best
        cluster_rows.append(dict(case_id=case_id, cluster_id=cid, dimension=len(indices), valid=valid, **split))
        phase_error = None
        if valid and len(indices) == 1:
            aa, bb = ref_fields[indices[0]].copy(), fields[mapping[indices[0]]].copy()
            aa /= np.sqrt(sum(np.vdot(t, M@t).real for t in aa))
            inner = sum(np.vdot(b, G@a) for a, b in zip(aa, bb))
            phase = inner/abs(inner) if abs(inner) > 1e-30 else 1.
            phase_error = float(np.sqrt(sum(np.vdot(a-phase*b, G@(a-phase*b)).real for a, b in zip(aa, bb)) /
                                        sum(np.vdot(a, G@a).real for a in aa)))
        for j, label in ((0, "E1"), (1, "E0")):
            gap = None
            if valid:
                qa = la.qr(ctx["RH"]@ref_fields[indices, j, :].T, mode="economic")[0]
                qb = la.qr(ctx["RH"]@fields[[mapping[i] for i in indices], j, :].T, mode="economic")[0]
                gap = float(la.svdvals(qa-qb@(qb.conj().T@qa))[0])
            individual.append(dict(case_id=case_id, cluster_id=cid, field=label, valid=valid,
                                   individual_field_gap=gap, single_root_common_phase_error=phase_error))
    residuals = []
    for j, (eta, (u, v)) in enumerate(zip(target_values, fields)):
        r1, r0 = 2*K@u-16*eta*(M@u), K@v-eta*(M@v)
        boundary = (r1-r0)[data["boundary"]]
        internal = np.r_[r1[data["interior"]], -r0[data["interior"]]]
        residual = np.r_[internal, boundary]
        scale = np.sqrt(np.vdot(u, G@u).real+np.vdot(v, G@v).real)
        dual = float(la.norm(la.solve_triangular(ctx["Rc"].T, residual, lower=True))/scale)
        residuals.append(dict(case_id=case_id, predicted_index=j, eta_real=float(eta.real), eta_imag=float(eta.imag),
                              k_real=float(np.sqrt(complex(eta)).real), k_imag=float(np.sqrt(complex(eta)).imag),
                              matched=j in mapping.values(), full_dual_residual=dual,
                              internal_euclidean_residual=float(la.norm(internal)/scale),
                              boundary_weak_euclidean_residual=float(la.norm(boundary)/scale)))
    gap = max(r["actual_gap"] for r in cluster_rows) if all(r["valid"] for r in cluster_rows) else None
    accuracy = bool(stats["matched_count"] == 5 and stats["extra_prediction_count"] == 0 and
                    stats["max_matched_relative_eta_error"] <= cfg["eta_target"] and
                    gap is not None and gap <= cfg["field_subspace_target"])
    p1, p0, qdim = ctx.get("trial_dimensions", (256, 256, 64))
    row = dict(case_id=case_id, arm=arm, final_dofs=Q.shape[1], p1=p1, p0=p0, q=qdim, **stats,
               maximum_field_gap=gap, maximum_best_field_gap=max(r["best_gap"] for r in cluster_rows),
               maximum_full_dual_residual=max((r["full_dual_residual"] for r in residuals), default=None),
               meets_accuracy=accuracy, **timing, validation_seconds=time.perf_counter()-tick)
    np.savez_compressed(run/f"artifacts/{case_id}.npz", all_eigenvalues=all_values,
                        target_eigenvalues=target_values, target_k=np.sqrt(target_values.astype(complex)),
                        target_fields=fields, target_coordinates=coords, coefficients=coefficients)
    csv_write(run/f"metrics/{case_id}_root_matching.csv", matches)
    csv_write(run/f"metrics/{case_id}_field_clusters.csv", cluster_rows)
    csv_write(run/f"metrics/{case_id}_individual_fields.csv", individual)
    csv_write(run/f"metrics/{case_id}_residuals.csv", residuals)
    print("case", row, flush=True)
    return row
