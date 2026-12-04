"""Audit E048 archives and independently verify saved operators, spectra and fields.

Reconstructs the frozen local actions for verification only; no new candidate,
full adjoint solve, eigensolver run, training or modification of raw results.
"""
from pathlib import Path
from datetime import datetime, timezone
from itertools import combinations
import argparse, ast, csv, hashlib, io, json, re, subprocess
import numpy as np
import scipy.linalg as la
from maxwell_research.nedelec import assemble, load_mesh

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/results/u1_local_test_20261204"
RUN = ROOT / "research/experiments/E048_local_test_spaces/runs/E048-20261204-001"


def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open() as f: return list(csv.DictReader(f))
def npz(p):
    with np.load(p) as f: return dict(f)
def git(*args): return subprocess.check_output(["git", *args], cwd=ROOT, text=True)
def relative(a, b): return float(la.norm(a-b)/max(la.norm(b), 1.))


def main(visual_reviewed):
    result = dict(scope="fixed discrete archive and independent saved-data verification; no contour or continuous certification",
                  checked_at_utc=datetime.now(timezone.utc).isoformat(), validator_sha256=sha(__file__))
    baseline = read(OUT / "baseline_runs.json"); assert len(baseline["manifests"]) == 114
    for p, digest in baseline["manifests"].items(): assert sha(ROOT/p) == digest, p
    changed = git("diff", "--name-only", baseline["baseline_commit"]).splitlines() + git("ls-files", "--others", "--exclude-standard").splitlines()
    for p in changed:
        assert not p.startswith(("research/library/", "research/literature/", "research/proposals/")), p
        if p.startswith("research/results/"): assert p.startswith(str(OUT.relative_to(ROOT))+"/"), p
        if "/runs/" in p: assert p.startswith(str(RUN.relative_to(ROOT))+"/"), p
    old = list(csv.DictReader(io.StringIO(git("show", baseline["baseline_commit"]+":research/experiment_register.csv"))))
    new = rows(ROOT / "research/experiment_register.csv")
    assert all(r in new for r in old if r["status"] == "completed")
    assert sum(r["status"] == "completed" for r in new) == 115
    statuses = list((ROOT / "research/experiments").glob("*/runs/*/status.json")); assert len(statuses) == 115
    assert all(read(p)["state"] == "completed" for p in statuses)
    entries = 0
    for filename in ("output_manifest.json", "snapshot_manifest.json"):
        for p, digest in read(RUN / filename).items(): assert sha(RUN/p) == digest, p; entries += 1
    provenance = read(RUN / "provenance.json")
    for p, digest in provenance["input_artifacts"].items(): assert sha(ROOT/p) == digest, p
    for name in ("21_u1_local_test_spaces.md", "20_u1_field_metrics.md", "18_u1_projection_stability.md"):
        assert sha(RUN/"theory_snapshot"/name) == sha(ROOT/"research"/name)
    for name in ("scripts/run_u1_local_tests.py", "src/maxwell_research/local_test_spaces.py"):
        assert sha(RUN/"artifacts/code_snapshot"/name) == sha(ROOT/name)
    result.update(historical_runs_preserved=114, completed_runs=115, manifest_entries_verified=entries,
                  input_artifacts_verified=len(provenance["input_artifacts"]))
    summary = read(RUN / "metrics/summary.json"); cfg = read(RUN / "config.json")
    assert not summary["new_training"] and not summary["passed_for_U2"]
    assert summary["local_accuracy_success_cases"] == [] and summary["cost_potential_cases"] == []
    assert len(summary["cases"]) == 9 and summary["scored_cases"] == 6
    data = npz(ROOT / "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz")
    reference = npz(ROOT / "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz")
    prev = ROOT / "research/experiments/E046_projection_diagnostic/runs/E046-20261204-001"
    matrices = npz(RUN / "artifacts/coordinate_system.npz"); oldmat = npz(prev / "artifacts/coordinate_system.npz")
    for name in ("C1", "C0", "A", "B", "Q"): assert relative(matrices[name], oldmat[name]) < 1e-12
    C1, C0, Q, A, B = (matrices[k] for k in ("C1", "C0", "Q", "A", "B"))
    K, M, D = data["K"], data["M"], data["D"]; G = K+M; RH = la.cholesky(G)
    i, b = data["interior"], data["boundary"]; ni, nb, n = len(i), len(b), len(G)
    J1 = np.zeros((n, 2*ni+nb)); J0 = np.zeros_like(J1)
    J1[i, np.arange(ni)] = 1; J0[i, ni+np.arange(ni)] = 1
    J1[b, 2*ni+np.arange(nb)] = 1; J0[b, 2*ni+np.arange(nb)] = 1
    C = np.vstack((C1[i], C0[i], C1[b])); Gc = J1.T@G@J1+J0.T@G@J0; Rc = la.cholesky(Gc)
    constraints = np.vstack((D.T@M@J1, D.T@M@J0)); dual = C.T@Gc
    Af = 2*J1.T@K@J1-J0.T@K@J0; Bf = 16*J1.T@M@J1-J0.T@M@J0
    assert la.norm(C.T@Gc@C-np.eye(866)) < 1e-9 and la.norm(constraints@C) < 1e-9
    assert relative(A, C.T@Af@C) < 1e-12 and relative(B, C.T@Bf@C) < 1e-12
    assert la.norm(Q.T@Q-np.eye(576)) < 1e-9
    z = complex(*cfg["shift"]); L = (A-z*B).conj().T
    beta = la.svdvals(L)[-1]; assert abs(beta-summary["full_beta"]) < 1e-10
    fine = assemble(*load_mesh(ROOT / "reference/matlab_3d", 2))
    assert relative(fine.K.toarray(), K) < 1e-12 and relative(fine.M.toarray(), M) < 1e-12
    edge_id = {tuple(e): index for index, e in enumerate(fine.edges)}
    star = [set() for _ in fine.edges]
    for ti, cell in enumerate(fine.cells):
        for pair in combinations(cell, 2): star[edge_id[tuple(sorted(pair))]].add(ti)
    bary = fine.points[fine.cells].mean(axis=1); ipos = {int(e): j for j, e in enumerate(i)}; bpos = {int(e): j for j, e in enumerate(b)}
    setup = read(RUN / "metrics/setup_costs.json"); blocks = rows(RUN / "metrics/block_checks.csv")
    patch_records = rows(RUN / "metrics/patches.csv"); spaces = {}; operators = {}; structural = {}; prolonged = {}
    for family, delta in (("o00", 0.), ("o25", .25)):
        saved = npz(RUN / f"artifacts/patches_{family}.npz"); vs = []; defect = 0.
        for record in [r for r in patch_records if float(r["overlap"]) == delta]:
            pid = int(record["patch_id"]); key = np.asarray(ast.literal_eval(record["key"])); pre = f"patch_{pid}_"
            cells = set(map(int, saved[pre+"cells"])); active = set(map(int, saved[pre+"active_edges"]))
            expected = set(np.flatnonzero(np.all((bary >= key*.5-delta-1e-12)&(bary <= key*.5+.5+delta+1e-12), axis=1)))
            assert cells == expected
            assert active == {e for e, s in enumerate(star) if s.issubset(cells)}
            expected_indices = set()
            for e in active:
                if e in ipos: expected_indices.update((ipos[e], ni+ipos[e]))
                else: expected_indices.add(2*ni+bpos[e])
            idx, coeff = saved[pre+"indices"], saved[pre+"coefficients"]
            assert set(idx) == expected_indices and len(set(idx)) == len(idx)
            Z = np.zeros((920, coeff.shape[1])); Z[idx] = coeff; V = dual@Z
            defect = max(defect, float(la.norm(constraints@Z)), relative(C@V, Z), float(la.norm(V.T@V-np.eye(V.shape[1]))))
            assert V.shape[1] == int(record["dimension"]); vs.append(V)
        assert defect < 1e-9
        singular = la.svdvals(np.column_stack(vs)); rank = int(np.sum(singular > 1e-10*singular[0]))
        assert rank == setup[family]["union_dimension"]
        spaces[family] = vs; structural[family] = dict(union_rank=rank, maximum_defect=defect)
    for level in (0, 1):
        family = f"c{level}"; saved = npz(RUN / f"artifacts/coarse_{family}.npz")
        coarse = assemble(*load_mesh(ROOT / "reference/matlab_3d", level))
        P, scalar, raw, V = (saved[k] for k in ("prolongation", "scalar_prolongation", "raw_native", "V"))
        dirs = lambda s: s.points[s.edges[:, 1]]-s.points[s.edges[:, 0]]
        checks = dict(constant=relative(P@dirs(coarse), dirs(fine)),
                      gradient_commuting=relative(P@coarse.D.toarray(), fine.D@scalar),
                      mass_pullback=relative(P.T@M@P, coarse.M.toarray()),
                      curl_pullback=relative(P.T@K@P, coarse.K.toarray()),
                      constraints=float(la.norm(constraints@raw)),
                      gram=float(la.norm(V.T@V-np.eye(V.shape[1]))),
                      raw_in_span=relative(V@(V.T@dual@raw), dual@raw))
        assert max(checks.values()) < 1e-9, (family, checks)
        assert V.shape[1] == setup[family]["dimension"]
        assert la.norm((J1@raw)[b]-(J0@raw)[b]) < 1e-10
        spaces[family] = [V]; prolonged[family] = checks
    # Independent matrix expansion of each frozen one-pass operator.
    for family, vs in spaces.items():
        H = np.zeros((866, 866), dtype=complex)
        for j, V in enumerate(vs):
            block = V.conj().T@L@V; s = la.svdvals(block)
            record = next(row for row in blocks if row["family"] == family and int(row["block"]) == j)
            assert abs(s[-1]-float(record["beta"])) < 1e-9 and s[-1]/s[0] > cfg["relative_inverse_floor"]
            assert record["valid"] == "True"
            H += V@la.solve(block, V.conj().T)
        operators[family] = H
    result.update(local_structure=structural, coarse_prolongation=prolonged, full_beta=float(beta))
    test_records = {r["case_id"]: r for r in rows(RUN / "metrics/test_checks.csv")}
    timing = rows(RUN / "metrics/construction_timings.csv"); assert len(timing) == 27
    exact = npz(RUN / "artifacts/exact_dense_test.npz")["Y"]; exactP = la.qr(exact, mode="economic")[0]
    errors = dict(local_action=0., projected=0., reconstruction=0., joint_gap=0., individual_gap=0., dual_residual=0., phase=0., canonical_residual=0.)
    pairs = 0; failed = []; verified = []
    common = sum(summary[k] for k in ("context_seconds", "native_assembly_seconds", "reference_beta_check_seconds"))
    sparse_time = next(c["measured_stage_fresh_seconds"] for c in summary["cases"] if c["case_id"] == "exact_sparse")
    for case in summary["cases"]:
        name = case["case_id"]; saved = npz(RUN / f"artifacts/{name}_test.npz"); Y = saved["Y"]
        s = la.svdvals(Y); rank = int(np.sum(s > cfg["basis_rank_floor"]*s[0])); assert rank == case["basis_rank"]
        assert relative(s, saved["singular_values"]) < 1e-10
        tr = test_records[name]; assert rank == int(tr["basis_rank"])
        residual = la.norm(L@Y-Q)/la.norm(Q); assert abs(residual-float(tr["raw_adjoint_relative_residual"])) < 1e-9
        if case["arm"] in ("one_level", "balanced"):
            H = operators[case["local"]]
            if case["coarse"] is not None:
                H0 = operators[case["coarse"]]; H = H0+(np.eye(866)-H0@L)@H@(np.eye(866)-L@H0)
            defect = relative(H@Q, Y); assert defect < 1e-9; errors["local_action"] = max(errors["local_action"], defect)
        elif name == "galerkin": assert relative(Y, Q) < 1e-12
        else:
            assert residual < 1e-9
            assert relative((Af-z*Bf).conj().T@C@Y, Gc@C@Q) < 1e-9
            assert relative(Y, exact) < 1e-9
        times = [r for r in timing if r["case_id"] == name]; assert [int(r["repeat"]) for r in times] == [0, 1, 2]
        for row in times:
            assert abs(float(row["action_seconds"])+float(row["qr_seconds"])-float(row["total_seconds"])) < 1e-12
            assert float(row["repeat_relative_difference"]) < 1e-10
        assert abs(np.median([float(r["total_seconds"]) for r in times])-case["test_build_seconds"]) < 1e-12
        if case["arm"] in ("one_level", "balanced"):
            families = [k for k in (case["local"], case["coarse"]) if k]
            prep = sum(sum(setup[k][t] for t in ("geometry_seconds", "matrix_seconds", "factor_seconds", "check_seconds")) for k in families)
        elif name == "exact_dense": prep = summary["dense_factor_seconds"]
        elif name == "exact_sparse": prep = summary["sparse_factor_seconds"]+summary["sparse_rhs_seconds"]
        else: prep = 0.
        assert abs(prep-case["preparation_seconds"]) < 1e-10
        if rank < 576:
            assert case["status"] == "failed_test_rank" and not case["meets_accuracy"]
            assert not (RUN / f"artifacts/{name}.npz").exists()
            failed.append(name); continue
        P = la.qr(Y, mode="economic")[0]; assert la.norm(P.conj().T@P-np.eye(576)) < 1e-9
        anchor = P.conj().T@L.conj().T@Q
        normalized = P@la.inv(anchor).conj().T; cr = L@normalized-Q
        defect = abs(la.norm(cr, 2)-float(tr["normalized_adjoint_residual_norm"]))
        errors["canonical_residual"] = max(errors["canonical_residual"], float(defect)); assert defect < 1e-8
        assert la.norm(Q.T@cr)/max(la.norm(L)*la.norm(normalized), 1.) < 1e-9
        gap = la.norm(exactP-P@(P.conj().T@exactP), 2); assert abs(gap-float(tr["test_space_gap"])) < 1e-8
        if case["coarse"]:
            V0 = spaces[case["coarse"]][0]; balance = la.norm(V0.T@(Q-L@Y))/max(la.norm(L)*la.norm(Y), 1.)
            assert balance < 1e-9 and abs(balance-float(tr["coarse_balance_relative_defect"])) < 1e-10
        saved = npz(RUN / f"artifacts/{name}.npz"); eta, pred, coords = (saved[k] for k in ("target_eigenvalues", "target_fields", "target_coordinates"))
        vals = saved["all_eigenvalues"]
        inside = np.isfinite(vals)&(vals.real>1.2)&(vals.real<2.4)&(vals.imag>-.6)&(vals.imag<.6)
        assert int(inside.sum()) == len(eta) == case["root_count"]
        assert relative(np.sqrt(eta.astype(complex)), saved["target_k"]) < 1e-12
        matching = rows(RUN / f"metrics/{name}_root_matching.csv")
        mapping = {int(r["reference_index"]): int(r["predicted_index"]) for r in matching}
        assert len(set(mapping.values())) == len(mapping) == case["matched_count"]
        assert len(eta)-len(mapping) == case["extra_prediction_count"] and 5-len(mapping) == case["missed_reference_count"]
        for row in matching:
            a, j = int(row["reference_index"]), int(row["predicted_index"]); ref = reference["target_eigenvalues"][a]
            assert abs(abs(eta[j]-ref)/abs(ref)-float(row["relative_eta_error"])) < 1e-10
            assert abs(abs(np.sqrt(complex(eta[j]))-np.sqrt(complex(ref)))/abs(np.sqrt(complex(ref)))-float(row["relative_k_error"])) < 1e-10
        assert abs(max(float(r["relative_eta_error"]) for r in matching)-case["max_matched_relative_eta_error"]) < 1e-10
        assert sum(float(r["relative_eta_error"]) <= .001 for r in matching) == case["strict_1e_minus_3_count"]
        reconstructed = np.stack((C1@coords, C0@coords), axis=1).transpose(2, 1, 0)
        defect = relative(reconstructed, pred); errors["reconstruction"] = max(errors["reconstruction"], defect); assert defect < 1e-10
        assert relative(Q@(Q.T@coords), coords) < 1e-10
        residuals = rows(RUN / f"metrics/{name}_residuals.csv")
        for j, (e, (u, v)) in enumerate(zip(eta, pred)):
            assert abs(np.vdot(u, M@u).real+np.vdot(v, M@v).real-1) < 1e-10
            assert la.norm(u[b]-v[b]) < 1e-9 and max(la.norm(D.T@M@t) for t in (u, v)) < 1e-9
            r1, r0 = 2*K@u-16*e*(M@u), K@v-e*(M@v)
            full = np.r_[r1[i], -r0[i], (r1-r0)[b]]; norm = np.sqrt(np.vdot(u, G@u).real+np.vdot(v, G@v).real)
            res = la.norm(la.solve_triangular(Rc.T, full, lower=True))/norm
            defect = abs(res-float(residuals[j]["full_dual_residual"])); errors["dual_residual"] = max(errors["dual_residual"], float(defect)); assert defect < 1e-9
            projected = P.conj().T@((A-e*B)@coords[:, j]); defect = la.norm(projected)/max(la.norm(A-e*B)*la.norm(coords[:, j]), 1.)
            errors["projected"] = max(errors["projected"], float(defect)); assert defect < 1e-10; pairs += 1
        joint = {int(r["cluster_id"]): r for r in rows(RUN / f"metrics/{name}_field_clusters.csv")}
        individual = {(int(r["cluster_id"]), r["field"]): r for r in rows(RUN / f"metrics/{name}_individual_fields.csv")}
        for cid, indices in enumerate(([0], [1, 2], [3, 4])):
            assert joint[cid]["valid"] == "True"
            xr = reference["target_fields"][indices]; yr = pred[[mapping[t] for t in indices]]
            qa, qb = [la.qr(np.vstack((RH@x[:, 0, :].T, RH@x[:, 1, :].T)), mode="economic")[0] for x in (xr, yr)]
            val = np.sqrt(max(0., 1-la.svdvals(qb.conj().T@qa)[-1]**2))
            defect = abs(val-float(joint[cid]["actual_gap"])); errors["joint_gap"] = max(errors["joint_gap"], float(defect)); assert defect < 1e-7
            for j, field in ((0, "E1"), (1, "E0")):
                aa, bb = [la.qr(RH@x[:, j, :].T, mode="economic")[0] for x in (xr, yr)]
                val = np.sqrt(max(0., 1-la.svdvals(bb.conj().T@aa)[-1]**2))
                defect = abs(val-float(individual[cid, field]["individual_field_gap"])); errors["individual_gap"] = max(errors["individual_gap"], float(defect)); assert defect < 1e-7
            if len(indices) == 1:
                aa, bb = xr[0].copy(), yr[0]; aa /= np.sqrt(sum(np.vdot(t, M@t).real for t in aa))
                an = sum(np.vdot(t, G@t).real for t in aa); bn = sum(np.vdot(t, G@t).real for t in bb)
                cross = sum(np.vdot(b_, G@a_) for a_, b_ in zip(aa, bb)); val = np.sqrt(max(0., an+bn-2*abs(cross))/an)
                defect = abs(val-float(individual[cid, "E1"]["single_root_common_phase_error"])); errors["phase"] = max(errors["phase"], float(defect)); assert defect < 1e-7
        assert abs(max(float(t["actual_gap"]) for t in joint.values())-case["maximum_field_gap"]) < 1e-10
        meets = case["matched_count"] == 5 and case["extra_prediction_count"] == 0 and case["max_matched_relative_eta_error"] <= .001 and case["maximum_field_gap"] <= .01
        assert meets == case["meets_accuracy"]
        cached = sum(case[k] for k in ("test_build_seconds", "test_diagnostic_seconds", "assembly_seconds", "eigensolve_seconds", "validation_seconds"))
        assert abs(cached-case["measured_stage_cached_seconds"]) < 1e-10
        assert abs(common+prep+cached-case["measured_stage_fresh_seconds"]) < 1e-10
        assert case["cost_potential_vs_sparse"] == bool(case["arm"] in ("one_level", "balanced") and meets and common+prep+cached < sparse_time)
        verified.append(name)
    assert failed == summary["failed_candidates"]
    old_exact = next(c for c in read(prev / "metrics/summary.json")["cases"] if c["case_id"] == "inverse_test_1")
    for c in summary["cases"]:
        if c["case_id"].startswith("exact_"):
            for k in ("maximum_field_gap", "max_matched_relative_eta_error"): assert abs(c[k]-old_exact[k]) < 1e-8
    pp = read(OUT / "postprocess_provenance.json")
    assert pp["script_sha256"] == sha(ROOT/pp["script"]) and pp["source_run_manifest_sha256"] == sha(RUN/"output_manifest.json")
    assert (OUT/"all_cases.csv").read_bytes() == (RUN/"metrics/cases.csv").read_bytes()
    docs = list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs += [ROOT/p for p in ("README.md", "AGENTS.md", "research/README.md", "research/01_research_plan.md", "research/02_theory_ledger.md", "research/21_u1_local_test_spaces.md", "research/CHANGELOG.md")]
    links = 0
    for p in docs:
        text = p.read_text(); assert text.count("$$") % 2 == 0, p
        assert not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text), p
        for link in re.findall(r"\]\(([^\s)]+)\)", text):
            if link.startswith(("https:", "http:", "#", "mailto:")): continue
            target = (p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json", OUT/"manifest.sha256"): continue
            assert target.exists(), (p, link); links += 1
    assert visual_reviewed, "Inspect the two generated PNGs before passing --visual-reviewed."
    result.update(passed=True, verified_scored_cases=verified, rank_failures_verified=failed,
                  field_pairs_checked=pairs, max_errors=errors, timing_repetitions_verified=27,
                  documents_checked=len(docs), links_checked=links,
                  visual_review="Both PNGs manually inspected; units, labels and legends readable.")
    (OUT / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n")
    paths = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "manifest.sha256")
    (OUT / "manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--visual-reviewed", action="store_true")
    main(parser.parse_args().visual_reviewed)
