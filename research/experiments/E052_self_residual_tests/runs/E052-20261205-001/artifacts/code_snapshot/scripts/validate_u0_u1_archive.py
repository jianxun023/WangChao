"""Audit saved E043--E045 records and independently recompute field diagnostics.

This does not run another eigensolve, construct a new candidate, or train a model.
The validation criteria concern numerical consistency, not spectral certification.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import io
import json
import re
import subprocess
import numpy as np
import scipy.linalg as la

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/results/u0_20261204"
RUNS = {
    eid: ROOT / f"research/experiments/{eid}_{name}/runs/{eid}-20261204-001"
    for eid, name in (("E043", "root_sensitivity"),
                      ("E044", "local_space_pilot"),
                      ("E045", "trace_data_diagnostic"))
}


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def main():
    results = {"scope": "archive consistency and saved-field recomputation; no spectral certification",
               "checked_at_utc": datetime.now(timezone.utc).isoformat(),
               "validator_sha256": sha(__file__)}
    baseline = read(OUT / "baseline_runs.json")
    assert len(baseline["manifests"]) == 109
    for path, digest in baseline["manifests"].items():
        assert sha(ROOT / path) == digest, path
    changed = git("diff", "--name-only", baseline["baseline_commit"]).splitlines()
    changed += git("ls-files", "--others", "--exclude-standard").splitlines()
    new_run_prefixes = [str(x.relative_to(ROOT)) + "/" for x in RUNS.values()]
    for path in changed:
        assert not path.startswith(("research/library/", "research/literature/", "research/proposals/")), path
        if "/runs/" in path:
            assert any(path.startswith(prefix) for prefix in new_run_prefixes), path
    old_register = list(csv.DictReader(io.StringIO(git(
        "show", baseline["baseline_commit"] + ":research/experiment_register.csv"))))
    new_register = rows(ROOT / "research/experiment_register.csv")
    for old_row in old_register:
        if old_row["status"] == "completed":
            assert old_row in new_register
    assert sum(r["status"] == "completed" for r in new_register) == 112
    statuses = list((ROOT / "research/experiments").glob("*/runs/*/status.json"))
    assert len(statuses) == 112
    assert all(read(p)["state"] == "completed" for p in statuses)
    results["historical_runs_preserved"] = 109
    results["completed_runs"] = 112
    counts = {}
    for eid, run in RUNS.items():
        count = 0
        for manifest in ("output_manifest.json", "snapshot_manifest.json"):
            entries = read(run / manifest)
            for path, digest in entries.items():
                assert sha(run / path) == digest, str(run / path)
                count += 1
        provenance = read(run / "provenance.json")
        for path, digest in provenance["input_artifacts"].items():
            assert sha(ROOT / path) == digest, path
        assert read(run / "status.json")["state"] == "completed"
        assert not read(run / "metrics/summary.json")["new_training"]
        counts[eid] = {"manifest_entries_verified": count,
                       "input_artifacts_verified": len(provenance["input_artifacts"])}
    results["new_run_integrity"] = counts
    for eid, theory in (("E043", "15_u0_structure_and_sensitivity.md"),
                       ("E044", "16_u1_local_space_pilot.md"),
                       ("E045", "17_u1_trace_data_diagnostic.md")):
        assert sha(ROOT / "research" / theory) == sha(RUNS[eid] / "theory_snapshot" / theory)

    s0 = read(RUNS["E043"] / "metrics/summary.json")
    fields = rows(RUNS["E043"] / "metrics/field_error_split.csv")
    assert len(fields) == 63 and len({r["model"] for r in fields}) == 21
    assert s0["passed_for_U1"] and s0["root_absolute_difference"] < 1e-10
    for row in fields:
        assert float(row["best_gap"]) <= float(row["actual_gap"]) + 1e-10
        for key in ("old_gap_difference", "pythagorean_relative_defect", "predicted_space_inclusion_defect"):
            assert abs(float(row[key])) < 1e-9, (key, row)
    derivative = rows(RUNS["E043"] / "metrics/derivative_checks.csv")
    best_derivatives = {}
    for row in derivative:
        key = row["model"], row["cluster_id"]
        best_derivatives[key] = min(best_derivatives.get(key, np.inf), float(row["relative_error"]))
    assert len(best_derivatives) == 66 and max(best_derivatives.values()) < 1e-5
    orders = [float(r["observed_order"]) for r in rows(RUNS["E043"] / "metrics/small_perturbation.csv")
              if r["observed_order"]]
    assert len(orders) == 210 and min(orders) > 1.99 and max(orders) < 2.01
    results["U0"] = {"field_cases": len(fields), "best_derivative_error_max": max(best_derivatives.values()),
                     "interpretable_orders": len(orders), "order_min": min(orders),
                     "order_median": float(np.median(orders)), "order_max": max(orders)}

    data_path = ROOT / "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
    ref_path = ROOT / "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz"
    with np.load(data_path) as handle:
        data = dict(handle)
    with np.load(ref_path) as handle:
        reference = handle["target_fields"]
        reference_eta = handle["target_eigenvalues"]
    with np.load(RUNS["E044"] / "artifacts/dictionary.npz") as handle:
        lift = handle["W"]
    K, M = data["K"], data["M"]
    G = K + M
    RH = la.cholesky(G)
    grad = data["D"].T @ M
    clusters = [[0], [1, 2], [3, 4]]
    n = len(G)
    def white(x):
        return np.vstack((RH @ x[:n], RH @ x[n:]))
    max_projected_residual = 0.
    max_gap_formula_difference = 0.
    max_per_field_difference = 0.
    max_phase_difference = 0.
    post = {(r["experiment"], r["case_id"], int(r["cluster_id"]), r["field"]): r
            for r in rows(OUT / "per_field_postprocess.csv")}
    assert len(post) == 198
    case_count = 0
    all_fields = 0
    for eid, expected in (("E044", 20), ("E045", 13)):
        run = RUNS[eid]
        summary = read(run / "metrics/summary.json")
        cases = summary["cases"]
        assert len(cases) == expected == summary["case_count"]
        raw_fields = {(r["case_id"], int(r["cluster_id"])): r for r in rows(run / "metrics/field_clusters.csv")}
        rectangle = read(run / "config.json")["rectangle"]
        for case in cases:
            name = case["case_id"]
            with np.load(run / f"artifacts/{name}.npz") as handle:
                artifact = dict(handle)
            Z1, Z0, R = (artifact[k] for k in ("Z1", "Z0", "R"))
            p1, p0, q = Z1.shape[1], Z0.shape[1], R.shape[1]
            assert (p1, p0, q, p1+p0+q) == (case["p1"], case["p0"], case["q"], case["final_dofs"])
            S1 = np.column_stack((Z1, np.zeros((n, p0)), lift @ R))
            S0 = np.column_stack((np.zeros((n, p1)), Z0, lift @ R))
            S = np.vstack((S1, S0))
            gram = S1.T @ G @ S1 + S0.T @ G @ S0
            assert la.norm(gram - np.eye(len(gram))) / np.sqrt(len(gram)) < 1e-9
            assert la.norm(S1[data["boundary"]] - S0[data["boundary"]]) < 1e-9
            assert max(la.norm(grad @ X) / max(la.norm(grad)*la.norm(X), 1.) for X in (S1, S0)) < 1e-9
            eig = artifact["all_eigenvalues"]
            a, b, c, d = rectangle
            inside = np.isfinite(eig) & (eig.real > a) & (eig.real < b) & (eig.imag > c) & (eig.imag < d)
            assert int(inside.sum()) == len(artifact["target_eigenvalues"]) == case["root_count"]
            matches = rows(run / f"metrics/{name}_root_matching.csv")
            mapping = {int(r["reference_index"]): int(r["predicted_index"]) for r in matches}
            assert len(mapping) == case["matched_count"]
            assert 5 - len(mapping) == case["missed_reference_count"]
            assert case["root_count"] - len(mapping) == case["extra_prediction_count"]
            predicted = artifact["target_fields"]
            for eta, (u, v) in zip(artifact["target_eigenvalues"], predicted):
                r1, r0 = 2*K@u-16*eta*(M@u), K@v-eta*(M@v)
                projected = S1.T @ r1 - S0.T @ r0
                rel = la.norm(projected) / max(la.norm(S1)*la.norm(r1)+la.norm(S0)*la.norm(r0), 1.)
                max_projected_residual = max(max_projected_residual, float(rel))
                assert rel < 1e-10, (eid, name, rel)
                assert abs(np.vdot(u, M@u).real + np.vdot(v, M@v).real - 1.) < 1e-10
                all_fields += 1
            for r in matches:
                i, j = int(r["reference_index"]), int(r["predicted_index"])
                value = abs(artifact["target_eigenvalues"][j]-reference_eta[i])/abs(reference_eta[i])
                assert abs(value-float(r["relative_eta_error"])) < 1e-10
            for cid, indices in enumerate(clusters):
                valid = all(i in mapping for i in indices)
                assert (raw_fields[name, cid]["valid"] == "True") == valid
                for j, label in ((0, "E1"), (1, "E0")):
                    record = post[eid, name, cid, label]
                    assert (record["valid"] == "True") == valid
                    if not valid:
                        assert not record["individual_field_subspace_gap"]
                        continue
                    x = reference[indices, j, :].T
                    y = predicted[[mapping[i] for i in indices], j, :].T
                    qa = la.qr(RH @ x, mode="economic")[0]
                    qb = la.qr(RH @ y, mode="economic")[0]
                    singular = la.svdvals(qb.conj().T @ qa)[-1]
                    gap = np.sqrt(max(0., 1.-singular**2))
                    difference = abs(gap-float(record["individual_field_subspace_gap"]))
                    max_per_field_difference = max(max_per_field_difference, float(difference))
                    assert difference < 1e-7
                if valid:
                    x = reference[indices].reshape(len(indices), -1).T
                    y = predicted[[mapping[i] for i in indices]].reshape(len(indices), -1).T
                    qa, qb = (la.qr(white(v), mode="economic")[0] for v in (x, y))
                    gap = np.sqrt(max(0., 1.-la.svdvals(qb.conj().T @ qa)[-1]**2))
                    difference = abs(gap-float(raw_fields[name, cid]["actual_gap"]))
                    max_gap_formula_difference = max(max_gap_formula_difference, float(difference))
                    assert difference < 1e-7
                    if len(indices) == 1:
                        # Saved fields are jointly L2-normalized; normalize both again for clarity.
                        aa, bb = reference[indices[0]].copy(), predicted[mapping[indices[0]]].copy()
                        aa /= np.sqrt(sum(np.vdot(t, M@t).real for t in aa))
                        bb /= np.sqrt(sum(np.vdot(t, M@t).real for t in bb))
                        an = sum(np.vdot(t, G@t).real for t in aa)
                        bn = sum(np.vdot(t, G@t).real for t in bb)
                        ab = sum(np.vdot(t, G@s) for t, s in zip(bb, aa))
                        value = np.sqrt(max(0., an+bn-2*abs(ab))/an)
                        actual = float(post[eid, name, cid, "E1"]["single_root_joint_L2_normalized_Hcurl_common_phase_error"])
                        max_phase_difference = max(max_phase_difference, float(abs(value-actual)))
                        assert abs(value-actual) < 1e-7
            meets = (case["matched_count"] == 5 and case["extra_prediction_count"] == 0
                     and case["max_matched_relative_eta_error"] <= .001
                     and case["maximum_field_gap"] is not None and case["maximum_field_gap"] <= .01)
            assert meets == case["meets_accuracy"]
            if case["q"] < 288 and not name.startswith("oracle"):
                assert not meets, (eid, name)
            case_count += 1
    results["saved_fields"] = dict(cases=case_count, eigenfield_pairs_checked=all_fields,
                                   max_projected_residual=max_projected_residual,
                                   max_joint_gap_formula_difference=max_gap_formula_difference,
                                   max_per_field_formula_difference=max_per_field_difference,
                                   max_phase_formula_difference=max_phase_difference)
    assert not read(RUNS["E044"] / "metrics/summary.json")["passed_for_U2"]
    assert read(RUNS["E045"] / "metrics/summary.json")["coupled_source_success_cases"] == []
    pp = read(OUT / "postprocess_provenance.json")
    assert pp["script_sha256"] == sha(ROOT / pp["script"])
    assert pp["reference_sha256"] == sha(ref_path) and pp["data_sha256"] == sha(data_path)
    for eid, digest in pp["source_run_manifests"].items():
        assert sha(RUNS[eid] / "output_manifest.json") == digest
    # Check new authored navigation/report links, not historical copied documents.
    docs = list(OUT.glob("*.md")) + list((OUT / "reports").glob("*.md"))
    docs += [ROOT / p for p in ("README.md", "research/README.md", "research/01_research_plan.md",
                               "research/02_theory_ledger.md", "research/15_u0_structure_and_sensitivity.md",
                               "research/16_u1_local_space_pilot.md", "research/17_u1_trace_data_diagnostic.md")]
    link_count = 0
    for path in docs:
        content = path.read_text()
        assert not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", content), path
        assert content.count("$$") % 2 == 0, path
        for target in re.findall(r"\]\(([^)\s]+)\)", content):
            if target.startswith(("http:", "https:", "#", "mailto:")):
                continue
            resolved = (path.parent / target.split("#")[0]).resolve()
            if resolved in (OUT / "validation.json", OUT / "manifest.sha256"):
                continue
            assert resolved.exists(), (str(path.relative_to(ROOT)), target)
            link_count += 1
    results["documents"] = {"checked": len(docs), "local_links": link_count,
                            "visual_check": "Three PNGs inspected manually; axes, legends and annotations readable",
                            "errata": "U0-C missing plus recorded separately; frozen bytes unchanged"}
    results["passed"] = True
    (OUT / "validation.json").write_text(json.dumps(results, ensure_ascii=False, indent=2)+"\n")
    paths = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "manifest.sha256")
    (OUT / "manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
