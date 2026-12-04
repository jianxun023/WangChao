"""E043: preregistered U0 structural and sensitivity diagnostics."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.optimize import linear_sum_assignment
from maxwell_research.archive import execute_run, dump, sha256
from maxwell_research.nedelec import assemble, load_mesh, transmission_pencil, in_rectangle
from maxwell_research.neural_basis import physical_basis, reduced_transmission_pencil
from maxwell_research.u0_diagnostics import (
    shared_maps, coupled_pencil, pair_basis, whiten_pair, BoundaryResponse,
    derivative_audit, root_coordinates, field_error_split)
from run_neural_evaluation import csv_write

ROOT = Path(__file__).resolve().parents[1]
DATA = "research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz"
EVAL = "research/experiments/E042_inverse_evaluation/runs/E042-20261201-001"
THEORY = "15_u0_structure_and_sensitivity.md"


def read_rows(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def rel(A, B):
    return float(la.norm(A-B)/max(la.norm(B), 1e-30))


def frozen_config():
    old = json.loads((ROOT/EVAL/"config.json").read_text())
    selection = json.loads((ROOT/old["selection_artifact"]).read_text())
    models = old["baseline_models"]+selection["models"]
    keys = ("run_id", "arm", "seed", "artifact", "sha256")
    models = [{k: m.get(k) for k in keys} for m in models]
    inputs = [DATA, EVAL+"/config.json", old["selection_artifact"],
              EVAL+"/metrics/summary.json", EVAL+"/metrics/root_matching.csv",
              EVAL+"/metrics/field_subspaces.csv", EVAL+"/artifacts/full_reference.npz",
              EVAL+"/artifacts/full_reference_fields.npz"]
    inputs += [m["artifact"] for m in models if m["artifact"]]
    inputs += [EVAL+"/artifacts/"+m["run_id"]+"_spectrum.npz" for m in models]
    return dict(
        phase="U0", models=models, mesh_levels=[0, 1, 2], rectangle=[1.2, 2.4, -.6, .6],
        dtype="float64/complex128", new_training=False, deterministic=True,
        inherited_seeds=[101,102,103,104,105], input_artifacts=inputs,
        derivative_steps=[1e-4, 1e-5, 1e-6], homotopy_epsilons=[.01, .003, .001],
        sparse_source_points=[[1.35,.25],[2.25,.25]], cluster_relative_tolerance=1e-8,
        structural_tolerance=1e-11, source_agreement_tolerance=1e-10,
        reference_root_absolute_tolerance=1e-9, null_relative_tolerance=1e-10,
        complement_relative_sigma_floor=1e-8, crossing_relative_sigma_floor=1e-8,
        source_relative_sigma_floor=1e-12, derivative_relative_tolerance=1e-6,
        projection_identity_tolerance=1e-9, old_field_gap_tolerance=1e-7,
        first_order_cancellation_tolerance=1e-9, representation_majority_fraction=.8,
        homotopy_order_interpretation_floor_multiplier=10.,
        maximum_relative_rank_threshold=1e-10,
        generalization_scope="fixed historical mesh/material; development diagnostics")


def preregistration(config):
    names = [THEORY, "04_discrete_reference_theory.md", "07_neural_basis_experiment.md",
             "14_inverse_weighted_goal_experiment.md"]
    links = "\n".join(
        f"- [{n}](theory_snapshot/{n})，SHA-256 {sha256(ROOT/'research'/n)}。" for n in names)
    return """# E043：先核对结构，再分开空间和求解误差

本报告遵循研究归档模板。目的、完整方程、假设、公式、U0-A至D证明、
参数、指标、数值阈值和失败规则均在随运行冻结的理论附件中。
本轮不训练，不更换第七轮模型，不把已知根当成独立测试。
研究对象为单位立方体A=2I、N=16I的固定Nédélec离散，
η=k²，目标矩形(1.2,2.4)+i(-0.6,0.6)，k用主值平方根。
公共迹与两场内部独立计数；两场误差使用联合H(curl)子空间。

""" + links + "\n\n## 运行前冻结的配置\n\n~~~json\n" + json.dumps(
        config, ensure_ascii=False, indent=2) + "\n~~~\n"


def structural_work(run, data, config):
    rows = []
    last = None
    for level in config["mesh_levels"]:
        start = time.perf_counter()
        system = assemble(*load_mesh(ROOT/"reference/matlab_3d", level))
        J1, J0 = shared_maps(system.interior_edges, system.boundary_edges, len(system.edges))
        A, B = coupled_pencil(system.K, system.M, J1, J0)
        oldA, oldB = transmission_pencil(system)
        D0 = system.D[:, np.setdiff1d(np.arange(len(system.points)), system.boundary_vertices)]
        kd = sp.linalg.norm(system.K@system.D)/max(sp.linalg.norm(system.K)*sp.linalg.norm(system.D), 1.)
        bd = sp.linalg.norm(system.B@D0)
        row = dict(level=level, vertices=len(system.points), tetrahedra=len(system.cells),
                   single_field_dofs=len(system.edges), boundary_dofs=len(system.boundary_edges),
                   full_coupled_dofs=A.shape[0], interior_scalar_dofs=D0.shape[1],
                   gradient_constrained_coupled_dimension=A.shape[0]-2*D0.shape[1],
                   A_nnz=A.nnz, B_nnz=B.nnz,
                   mapped_A_relative_difference=float(sp.linalg.norm(A-oldA)/sp.linalg.norm(oldA)),
                   mapped_B_relative_difference=float(sp.linalg.norm(B-oldB)/sp.linalg.norm(oldB)),
                   curl_gradient_defect=float(kd), boundary_gradient_defect=float(bd),
                   volume_error=abs(system.volume-1.), area_error=abs(system.surface_area-6.),
                   mass_quadrature_error=float(system.quadrature_error_mass),
                   boundary_quadrature_error=float(system.quadrature_error_boundary),
                   edge_dof_error=float(system.edge_dof_error), elapsed_seconds=time.perf_counter()-start)
        rows.append(row)
        csv_write(run/"metrics/structure.csv", rows)
        print("structure", row, flush=True)
        if level == 2:
            last = (system, A, B)
    checked = ("mapped_A_relative_difference", "mapped_B_relative_difference",
               "curl_gradient_defect", "boundary_gradient_defect", "volume_error",
               "area_error", "mass_quadrature_error", "boundary_quadrature_error", "edge_dof_error")
    assert all(r[k]<config["structural_tolerance"] for r in rows for k in checked)
    system, A, B = last
    for key in ("K", "M", "B"):
        assert rel(getattr(system, key).toarray(), data[key]) < config["structural_tolerance"]
    sp.save_npz(run/"artifacts/direct_A_sparse.npz", A)
    sp.save_npz(run/"artifacts/direct_B_sparse.npz", B)
    source_rows = []
    for re, im in config["sparse_source_points"]:
        eta = re+1j*im
        for material, a, c in ((1,2.,16.),(0,1.,1.)):
            L = (a*system.K-c*eta*system.M-1j*system.B).tocsc()
            start = time.perf_counter()
            sparse_solution = splu(L).solve(system.load.astype(complex))
            sparse_time = time.perf_counter()-start
            start = time.perf_counter()
            dense_solution = la.solve(L.toarray(), system.load)
            dense_time = time.perf_counter()-start
            source_rows.append(dict(eta_real=re, eta_imag=im, material=material, nnz=L.nnz,
                relative_X_difference=rel(data["R"]@sparse_solution, data["R"]@dense_solution),
                sparse_seconds=sparse_time, dense_seconds=dense_time))
    csv_write(run/"metrics/sparse_source_crosscheck.csv", source_rows)
    assert all(r["relative_X_difference"]<config["source_agreement_tolerance"] for r in source_rows)
    return rows, source_rows, A.toarray(), B.toarray()


def work(run, config):
    started = time.perf_counter()
    with np.load(ROOT/DATA) as f:
        data = dict(f)
    structure, sparse_checks, Ah, Bh = structural_work(run, data, config)
    reference_path = ROOT/EVAL/"artifacts/full_reference_fields.npz"
    with np.load(reference_path) as f:
        reference, reference_fields = f["target_eigenvalues"], f["target_fields"]
    roots = la.eigvals(Ah, Bh)
    ids = np.flatnonzero(in_rectangle(roots, config["rectangle"]))
    computed = roots[ids]
    ri, ci = linear_sum_assignment(abs(reference[:, None]-computed[None, :]))
    assert len(computed)==len(reference)
    root_difference = float(np.max(abs(reference[ri]-computed[ci])))
    assert root_difference<config["reference_root_absolute_tolerance"]
    np.savez_compressed(run/"artifacts/independent_direct_spectrum.npz",
                        all_eigenvalues=roots, target_eigenvalues=computed)
    clusters = []
    for i, e in enumerate(reference):
        hit = next((x for x in clusters if abs(e-reference[x[0]])/abs(reference[x[0]])<
                    config["cluster_relative_tolerance"]), None)
        if hit is None:
            clusters.append([i])
        else:
            hit.append(i)
    assert list(map(len, clusters))==[1, 2, 2]
    full = BoundaryResponse(data)
    R_H = la.cholesky(data["K"]+data["M"], lower=False)
    full_roots, root_rows, derivative_rows, validity = [], [], [], []
    for cluster_id, indices in enumerate(clusters):
        eta = complex(np.mean(reference[indices]))
        T, Tp, source_checks, deriv = derivative_audit(full, eta, config["derivative_steps"])
        coords = root_coordinates(T, Tp, len(indices))
        s, gs = coords["singular"], coords["G_singular"]
        nullity = int(np.sum(s/s[0]<=config["null_relative_tolerance"]))
        valid = (nullity==len(indices) and s[-len(indices)-1]/s[0]>
                 config["complement_relative_sigma_floor"] and gs[-1]/gs[0]>
                 config["crossing_relative_sigma_floor"] and all(
                     x["relative_sigma"]>config["source_relative_sigma_floor"] for x in source_checks))
        ref = reference_fields[indices].reshape(len(indices), -1).T
        Qref = whiten_pair(ref, R_H)
        item = dict(eta=eta, indices=indices, T=T, Tp=Tp, coords=coords, valid=valid, Qref=Qref)
        full_roots.append(item)
        root_rows.append(dict(cluster_id=cluster_id, dimension=len(indices),
            eta_real=eta.real, eta_imag=eta.imag, k_real=np.sqrt(eta).real,
            numerical_nullity=nullity, smallest_relative_sigma=float(s[-1]/s[0]),
            complement_relative_sigma=float(s[-len(indices)-1]/s[0]),
            G_min_sigma=float(gs[-1]), G_condition=coords["G_condition"],
            G_inverse_norm=coords["G_inverse_norm"], local_assumptions_diagnosed=bool(valid),
            full_source_1_beta=source_checks[0]["beta"], full_source_0_beta=source_checks[1]["beta"]))
        for row in deriv:
            derivative_rows.append(dict(model="full", cluster_id=cluster_id, **row))
        validity.append(valid and min(x["relative_error"] for x in deriv)<config["derivative_relative_tolerance"])
        np.savez_compressed(run/f"artifacts/reference_cluster_{cluster_id}.npz",
            T=T, derivative=Tp, eta=eta, **{k:v for k,v in coords.items() if isinstance(v,np.ndarray)})
    csv_write(run/"metrics/reference_clusters.csv", root_rows)
    print("reference clusters", root_rows, flush=True)
    old_matching = read_rows(ROOT/EVAL/"metrics/root_matching.csv")
    old_gaps = read_rows(ROOT/EVAL/"metrics/field_subspaces.csv")
    cluster_rows, field_rows, slope_rows, small_rows, model_rows = [], [], [], [], []
    for model in config["models"]:
        tick = time.perf_counter()
        name = model["run_id"]
        if model["artifact"]:
            assert sha256(ROOT/model["artifact"]) == model["sha256"]
            with np.load(ROOT/model["artifact"]) as f:
                P, internal = f["P"], f["internal"]
        else:
            P, internal, _, _ = physical_basis(data["teacher"], data)
        S = pair_basis(internal, data["Pb"])
        W, space_R = la.qr(whiten_pair(S, R_H), mode="economic")
        sv = la.svdvals(space_R)
        rank = int(np.sum(sv>sv[0]*config["maximum_relative_rank_threshold"]))
        assert rank==S.shape[1]==544
        single_W = la.qr(R_H@P, mode="economic")[0]
        first, second = S[:len(P)], S[len(P):]
        Scoord = np.vstack((first[data["interior"]],second[data["interior"]],first[data["boundary"]]))
        Ar, Br = reduced_transmission_pencil(internal, data)
        projection_error = max(rel(Scoord.T@Ah@Scoord, Ar),rel(Scoord.T@Bh@Scoord, Br))
        trace_error = float(la.norm(first[data["boundary"]]-second[data["boundary"]]))
        assert projection_error<config["structural_tolerance"] and trace_error<config["structural_tolerance"]
        source = BoundaryResponse(data, P)
        with np.load(ROOT/EVAL/f"artifacts/{name}_spectrum.npz") as f:
            predicted_roots, predicted_fields = f["target_eigenvalues"], f["target_fields"]
        mapping = {int(x["reference_index"]):int(x["predicted_index"]) for x in old_matching if x["run_id"]==name}
        archive = {}
        model_valid = True
        for cluster_id, item in enumerate(full_roots):
            eta, indices, coords = item["eta"], item["indices"], item["coords"]
            target_indices = [mapping[x] for x in indices]
            pred = predicted_fields[target_indices].reshape(len(indices), -1).T
            split = field_error_split(item["Qref"], whiten_pair(pred, R_H), W)
            old = next(x for x in old_gaps if x["run_id"]==name and int(x["cluster_id"])==cluster_id and x["metric"]=="Hcurl")
            difference = abs(split["actual_gap"]-float(old["gap"]))
            checks = (split["pythagorean_relative_defect"]<config["projection_identity_tolerance"]
                      and split["predicted_space_inclusion_defect"]<config["projection_identity_tolerance"]
                      and difference<config["old_field_gap_tolerance"])
            assert checks, (name, cluster_id, split, difference)
            field_rows.append(dict(model=name,arm=model["arm"],seed=model["seed"],cluster_id=cluster_id,
                                   dimension=len(indices),old_gap_difference=difference,**split))
            for j in (0, 1):
                refj = R_H@reference_fields[indices,j,:].T
                predj = R_H@predicted_fields[target_indices,j,:].T
                fs = field_error_split(refj, predj, single_W)
                archive[f"field_{cluster_id}_{j}_metrics"] = np.asarray(
                    [fs["best_gap"],fs["actual_gap"],fs["best_fro_squared"],fs["actual_fro_squared"]])
            Tr, Trp, source_checks, deriv = derivative_audit(source, eta, config["derivative_steps"])
            for row in deriv:
                derivative_rows.append(dict(model=name,cluster_id=cluster_id,**row))
            min_derivative = min(x["relative_error"] for x in deriv)
            local_valid = item["valid"] and all(x["relative_sigma"]>
                config["source_relative_sigma_floor"] for x in source_checks)
            model_valid &= bool(local_valid and min_derivative<config["derivative_relative_tolerance"])
            delta = Tr-item["T"]
            U, V, Uc, Vc, D, G = [coords[k] for k in ("U","V","Uc","Vc","D","G")]
            H = U.conj().T@delta@V
            ds = la.svdvals(delta)
            row = dict(model=name,arm=model["arm"],seed=model["seed"],cluster_id=cluster_id,
                dimension=len(indices),boundary_delta_norm_2=float(ds[0]),
                kernel_delta_norm_2=float(la.svdvals(H)[0]),
                complement_delta_on_kernel=float(la.norm(Uc.conj().T@delta@V)),
                local_assumptions_diagnosed=bool(local_valid), derivative_best_relative_error=min_derivative,
                source_1_beta=source_checks[0]["beta"],source_0_beta=source_checks[1]["beta"],
                source_min_relative_sigma=min(x["relative_sigma"] for x in source_checks),
                best_field_gap=split["best_gap"],actual_field_gap=split["actual_gap"],
                representation_fraction=split["representation_fraction"])
            if local_valid:
                slopes, vectors = la.eig(-H, G)
                rr, cc = linear_sum_assignment(abs((eta+slopes)[:,None]-predicted_roots[target_indices][None,:]))
                actual_match = {int(a):target_indices[b] for a,b in zip(rr,cc)}
                for branch, slope in enumerate(slopes):
                    w = vectors[:,branch]
                    g = V@w
                    correction = -Vc@la.solve(D, Uc.conj().T@((delta+slope*item["Tp"])@g))
                    first_order = item["T"]@correction+(delta+slope*item["Tp"])@g
                    cancel = float(la.norm(first_order)/max(la.norm(delta+slope*item["Tp"]),1.))
                    assert cancel<config["first_order_cancellation_tolerance"], (name,cluster_id,cancel)
                    actual_shift = predicted_roots[actual_match[branch]]-eta
                    slope_rows.append(dict(model=name,arm=model["arm"],seed=model["seed"],
                        cluster_id=cluster_id,branch=branch,eta_real=eta.real,
                        predicted_shift_real=float(slope.real),predicted_shift_imag=float(slope.imag),
                        actual_shift_real=float(actual_shift.real),actual_shift_imag=float(actual_shift.imag),
                        absolute_shift_prediction_error=float(abs(slope-actual_shift)),
                        relative_shift_prediction_error=float(abs(slope-actual_shift)/max(abs(actual_shift),1e-12)),
                        first_order_cancellation_defect=cancel))
                    scale = max(la.norm(item["T"],"fro"),1.)
                    baseline = float(la.norm(item["T"]@g)/(scale*la.norm(g)))
                    last = None
                    for epsilon in config["homotopy_epsilons"]:
                        z = eta+epsilon*slope
                        Tx = full.evaluate(z)[0]
                        Tpx = source.evaluate(z)[0]
                        ge = g+epsilon*correction
                        residual = float(la.norm(((1-epsilon)*Tx+epsilon*Tpx)@ge)/(scale*la.norm(ge)))
                        floor = config["homotopy_order_interpretation_floor_multiplier"]*max(baseline,1e-15)
                        order = None
                        if last and min(residual,last[1])>floor:
                            order = float(np.log(last[1]/residual)/np.log(last[0]/epsilon))
                        small_rows.append(dict(model=name,arm=model["arm"],seed=model["seed"],
                            cluster_id=cluster_id,branch=branch,epsilon=epsilon,residual=residual,
                            baseline_residual=baseline,observed_order=order))
                        last = (epsilon,residual)
                    archive[f"cluster_{cluster_id}_branch_{branch}_g"] = g
                    archive[f"cluster_{cluster_id}_branch_{branch}_correction"] = correction
                archive[f"cluster_{cluster_id}_slopes"] = slopes
            cluster_rows.append(row)
            archive[f"cluster_{cluster_id}_G"] = G
            archive[f"cluster_{cluster_id}_H"] = H
            archive[f"cluster_{cluster_id}_delta_singular"] = ds
            archive[f"cluster_{cluster_id}_delta_on_V"] = delta@V
            archive[f"cluster_{cluster_id}_derivative_on_V"] = Trp@V
        np.savez_compressed(run/f"artifacts/{name}_diagnostics.npz",**archive)
        group = [r for r in field_rows if r["model"]==name]
        model_rows.append(dict(model=name,arm=model["arm"],seed=model["seed"],final_coupled_dofs=rank,
            single_source_dimension=P.shape[1],projected_pencil_difference=projection_error,
            trace_defect=trace_error,all_local_checks_passed=bool(model_valid),
            maximum_best_field_gap=max(x["best_gap"] for x in group),
            maximum_actual_field_gap=max(x["actual_gap"] for x in group),
            elapsed_seconds=time.perf_counter()-tick))
        for filename, rows in (("models",model_rows),("field_error_split",field_rows),
                               ("cluster_sensitivity",cluster_rows),("shift_predictions",slope_rows),
                               ("small_perturbation",small_rows),("derivative_checks",derivative_rows)):
            csv_write(run/f"metrics/{filename}.csv",rows)
        print("model",model_rows[-1],flush=True)
    passed = all(validity) and all(x["all_local_checks_passed"] for x in model_rows)
    summary = dict(phase="U0", passed_for_U1=bool(passed), model_count=len(model_rows),
        cluster_case_count=len(cluster_rows), new_training=False, root_absolute_difference=root_difference,
        structural_checks=structure,sparse_source_checks=sparse_checks,reference_clusters=root_rows,
        models=model_rows,total_seconds=time.perf_counter()-started,
        outcome="diagnostics_completed" if passed else "local_assumption_or_derivative_check_failed",
        inference_scope="fixed historical FEM and development roots; no spectral certification")
    narrative = f"""## 本次实际完成

独立核对3层网格的直接耦合结构与稀疏源解；第2层重新计算完整离散谱。
对21个冻结空间、3个根簇共63组情况，记录左右核、解析导数、源稳定性、
一阶位移与小扰动残差，并把双场误差分成空间最佳表示与空间内偏差两部分。
所有结果逐项保存于metrics，参考核与修正向量保存于artifacts。

进入U1的实现及局部假设检查：{passed}。独立根表最大偏差{root_difference:.6e}。
本轮没有训练新模型或改善旧模型；它提供后续空间试验的依据。
完整数值解释另在本轮汇总中给出，不把ε=1预测失败当作局部渐近定理错误。
"""
    return summary,narrative


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id",required=True)
    args = parser.parse_args()
    config = frozen_config()
    execute_run(ROOT,"E043_root_sensitivity",args.run_id,config,preregistration(config),work)
