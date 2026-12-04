"""Independent variable-dimension E053 geometry, spectrum, field and cost audit."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,ast,csv,hashlib,io,json,re,subprocess
import numpy as np
import scipy.linalg as la
from saved_u1_field_audit import SavedFieldAudit,npz,rows

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"research/experiments/E053_structured_trial_spaces/runs/E053-20261205-001"
OUT=ROOT/"research/results/u1_structured_spaces_20261205"
E044=ROOT/"research/experiments/E044_local_space_pilot/runs/E044-20261204-001"
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(["git",*args],cwd=ROOT,text=True)
def rel(a,b):return float(la.norm(a-b)/max(la.norm(b),1.))


def check_fields(audit,run,c,Q,P):
    """Recompute physical metrics with r taken from each saved space."""
    saved=npz(run/f"artifacts/{c['case_id']}.npz")
    eta,ff,coords=(saved[k] for k in ("target_eigenvalues","target_fields","target_coordinates"))
    values=saved["all_eigenvalues"];inside=np.isfinite(values)&(values.real>1.2)&(values.real<2.4)&(values.imag>-.6)&(values.imag<.6)
    assert len(values)==Q.shape[1] and int(inside.sum())==len(eta)==c["root_count"]
    ids=np.flatnonzero(inside);ids=ids[np.lexsort((values[ids].imag,values[ids].real))]
    assert np.array_equal(values[ids],eta) and rel(np.sqrt(eta.astype(complex)),saved["target_k"])<1e-12
    match=rows(run/f"metrics/{c['case_id']}_root_matching.csv");mapping={int(r["reference_index"]):int(r["predicted_index"]) for r in match}
    assert len(mapping)==len(set(mapping.values()))==c["matched_count"]
    assert len(eta)-len(mapping)==c["extra_prediction_count"] and 5-len(mapping)==c["missed_reference_count"]
    for m in match:
        a,b=int(m["reference_index"]),int(m["predicted_index"]);ev=audit.ref["target_eigenvalues"][a]
        error=abs(eta[b]-ev)/abs(ev);assert error<=.1 and abs(error-float(m["relative_eta_error"]))<1e-10
        kerror=abs(np.sqrt(complex(eta[b]))-np.sqrt(complex(ev)))/abs(np.sqrt(complex(ev)))
        assert abs(kerror-float(m["relative_k_error"]))<1e-10
    assert abs(max(float(m["relative_eta_error"]) for m in match)-c["max_matched_relative_eta_error"])<1e-10
    assert sum(float(m["relative_eta_error"])<=.001 for m in match)==c["strict_1e_minus_3_count"]
    C1,C0,A,B=(audit.mat[k] for k in ("C1","C0","A","B"));K,M,D,G=audit.K,audit.M,audit.D,audit.G
    reconstructed=np.stack((C1@coords,C0@coords),axis=1).transpose(2,1,0)
    audit.check("reconstruction",rel(reconstructed,ff),1e-10)
    assert rel(Q@(Q.T@coords),coords)<1e-10
    residuals=rows(run/f"metrics/{c['case_id']}_residuals.csv")
    for j,(e,(u,v)) in enumerate(zip(eta,ff)):
        assert abs(np.vdot(u,M@u).real+np.vdot(v,M@v).real-1)<1e-10
        assert la.norm(u[audit.b]-v[audit.b])<1e-9 and max(la.norm(D.T@M@w) for w in (u,v))<1e-9
        r1,r0=2*K@u-16*e*(M@u),K@v-e*(M@v)
        internal=np.r_[r1[audit.i],-r0[audit.i]];boundary=(r1-r0)[audit.b]
        full=np.r_[internal,boundary];norm=np.sqrt(np.vdot(u,G@u).real+np.vdot(v,G@v).real)
        dual=la.norm(la.solve_triangular(audit.Rc.T,full,lower=True))/norm
        audit.check("dual",abs(dual-float(residuals[j]["full_dual_residual"])),1e-9)
        assert abs(la.norm(internal)/norm-float(residuals[j]["internal_euclidean_residual"]))<1e-9
        assert abs(la.norm(boundary)/norm-float(residuals[j]["boundary_weak_euclidean_residual"]))<1e-9
        residual=P.conj().T@((A-e*B)@coords[:,j]);audit.check("projected",la.norm(residual)/max(la.norm(A-e*B)*la.norm(coords[:,j]),1.),1e-10)
        audit.pairs+=1
    assert abs(max(float(r["full_dual_residual"]) for r in residuals)-c["maximum_full_dual_residual"])<1e-10
    joint={int(r["cluster_id"]):r for r in rows(run/f"metrics/{c['case_id']}_field_clusters.csv")}
    single={(int(r["cluster_id"]),r["field"]):r for r in rows(run/f"metrics/{c['case_id']}_individual_fields.csv")}
    RH=audit.RH
    for cid,indices in enumerate(([0],[1,2],[3,4])):
        valid=all(k in mapping for k in indices);assert (joint[cid]["valid"]=="True")==valid
        if not valid:continue
        rr=audit.ref["target_fields"][indices];pp=ff[[mapping[k] for k in indices]]
        Ua,Ub=[la.qr(np.vstack((RH@x[:,0,:].T,RH@x[:,1,:].T)),mode="economic")[0] for x in (rr,pp)]
        gap=np.sqrt(max(0.,1-la.svdvals(Ub.conj().T@Ua)[-1]**2))
        audit.check("joint_gap",abs(gap-float(joint[cid]["actual_gap"])),1e-7)
        for index,field in ((0,"E1"),(1,"E0")):
            Ua,Ub=[la.qr(RH@x[:,index,:].T,mode="economic")[0] for x in (rr,pp)]
            gap=np.sqrt(max(0.,1-la.svdvals(Ub.conj().T@Ua)[-1]**2))
            audit.check("individual_gap",abs(gap-float(single[cid,field]["individual_field_gap"])),1e-7)
        if len(indices)==1:
            aa,bb=rr[0].copy(),pp[0];aa/=np.sqrt(sum(np.vdot(t,M@t).real for t in aa))
            an=sum(np.vdot(t,G@t).real for t in aa);bn=sum(np.vdot(t,G@t).real for t in bb)
            cross=sum(np.vdot(b_,G@a_) for a_,b_ in zip(aa,bb))
            phase=np.sqrt(max(0.,an+bn-2*abs(cross))/an)
            audit.check("phase",abs(phase-float(single[cid,"E1"]["single_root_common_phase_error"])),1e-7)
    maxjoint=max(float(r["actual_gap"]) for r in joint.values());assert abs(maxjoint-c["maximum_field_gap"])<1e-10
    e1=max(float(r["individual_field_gap"]) for (j,f),r in single.items() if f=="E1")
    e0=max(float(r["individual_field_gap"]) for (j,f),r in single.items() if f=="E0")
    assert abs(e1-c["maximum_E1_gap"])<1e-10 and abs(e0-c["maximum_E0_gap"])<1e-10
    legacy=len(mapping)==5 and c["extra_prediction_count"]==0 and c["max_matched_relative_eta_error"]<=.001 and maxjoint<=.01
    assert legacy==c["meets_accuracy"]==c["meets_legacy_accuracy"]
    assert (legacy and max(e1,e0)<=.01)==c["meets_two_field_accuracy"]


def main(visual_reviewed):
    result=dict(scope="independent fixed-grid variable-space archive audit; no new experiment",
                checked_at_utc=datetime.now(timezone.utc).isoformat(),validator_sha256=sha(__file__),
                physics_loader_sha256=sha(ROOT/"scripts/saved_u1_field_audit.py"))
    baseline=read(OUT/"baseline_runs.json");assert len(baseline["manifests"])==118
    for p,digest in baseline["manifests"].items():assert sha(ROOT/p)==digest,p
    changed=git("diff","--name-only",baseline["baseline_commit"]).splitlines()+git("ls-files","--others","--exclude-standard").splitlines()
    for p in changed:
        assert not p.startswith(("research/library/","research/literature/","research/proposals/")),p
        if p.startswith("research/results/"):assert p.startswith(str(OUT.relative_to(ROOT))+"/"),p
        if "/runs/" in p:assert p.startswith(str(RUN.relative_to(ROOT))+"/"),p
    oldrows=list(csv.DictReader(io.StringIO(git("show",baseline["baseline_commit"]+":research/experiment_register.csv"))))
    newrows=rows(ROOT/"research/experiment_register.csv");assert all(r in newrows for r in oldrows)
    assert sum(r["status"]=="completed" for r in newrows)==119
    statuses=list((ROOT/"research/experiments").glob("*/runs/*/status.json"));assert len(statuses)==119
    assert all(read(p)["state"]=="completed" for p in statuses)
    count=0
    for name in ("output_manifest.json","snapshot_manifest.json"):
        for p,digest in read(RUN/name).items():assert sha(RUN/p)==digest,p;count+=1
    prov=read(RUN/"provenance.json")
    for p,digest in prov["input_artifacts"].items():assert sha(ROOT/p)==digest
    for p in ("scripts/run_u1_structured_spaces.py","src/maxwell_research/structured_trial_spaces.py","src/maxwell_research/projection_diagnostics.py"):
        assert sha(ROOT/p)==sha(RUN/"artifacts/code_snapshot"/p)
    assert sha(ROOT/"research/25_u1_structured_space_diagnostic.md")==sha(RUN/"theory_snapshot/25_u1_structured_space_diagnostic.md")
    cfg=read(RUN/"config.json");summary=read(RUN/"metrics/summary.json");cases=summary["cases"]
    assert len(cases)==summary["scored_cases"]==8 and not summary["failed_candidates"]
    assert not summary["new_training"] and not summary["passed_for_U2"] and summary["uses_exact_global_test"]
    assert not summary["uses_reference_fields_to_choose_space"]
    ss,ps=read(RUN/"space_manifest.json"),read(RUN/"prediction_manifest.json")
    for seal in (ss,ps):
        assert not seal["reference_fields_decoded"]
        for p,digest in seal["files"].items():assert sha(RUN/p)==digest,p
    assert list(ss["generation_inputs"])==cfg["generation_inputs"]
    for p,digest in ss["generation_inputs"].items():assert sha(ROOT/p)==digest
    assert list(ss["generation_input_arrays"].values())==[["K","M","D","interior","boundary"],["W"],["A","B","Q","C1","C0"]]
    assert sha(RUN/"space_manifest.json")==summary["space_manifest_sha256"] and sha(RUN/"prediction_manifest.json")==summary["prediction_manifest_sha256"]
    assert datetime.fromisoformat(ss["sealed_at_utc"])<datetime.fromisoformat(ps["sealed_at_utc"])<datetime.fromisoformat(summary["reference_decoded_at_utc"])
    tree=ast.parse((RUN/"artifacts/code_snapshot/scripts/run_u1_structured_spaces.py").read_text());funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
    for n in ("generate_spaces","exact_predictions"):
        names={node.id for node in ast.walk(funcs[n]) if isinstance(node,ast.Name)}
        assert not {"context","REF"}.intersection(names),n
    work=ast.unparse(funcs["work"]);assert work.index("generate_spaces(")<work.index("exact_predictions(")<work.index("context(ROOT)")
    audit=SavedFieldAudit(ROOT,RUN);base=audit.mat["Q"];A,B,C1,C0=(audit.mat[k] for k in ("A","B","C1","C0"))
    L=(A-complex(*cfg["shift"])*B).conj().T;G=audit.G
    W=npz(E044/"artifacts/dictionary.npz")["W"];primitive=npz(RUN/"artifacts/spaces/primitive_bases.npz")
    Z=primitive["interior_physical_basis"];assert Z.shape==(604,289)
    assert la.norm(Z[audit.b])<1e-12 and la.norm(audit.D.T@audit.M@Z)<1e-9
    assert la.norm(Z.T@G@Z-np.eye(289))<1e-9
    assert np.linalg.matrix_rank(audit.D.T@audit.M[:,audit.i],tol=1e-10)==27
    assert la.norm(W[audit.b]-np.eye(288))<1e-12 and la.norm(audit.D.T@audit.M@W)<1e-9
    I1,I0=C1.T@G@Z,C0.T@G@Z;T=C1.T@G@W+C0.T@G@W
    assert max(la.norm(C1@I1-Z),la.norm(C0@I0-Z),la.norm(C0@I1),la.norm(C1@I0))<1e-9
    Rt=primitive["trace_cholesky"];assert rel(Rt.T@Rt,T.T@T)<1e-10
    trace=la.solve_triangular(Rt.T,T.T,lower=True).T
    specs=read(RUN/"artifacts/spaces/specifications.json");spaces={};max_structure_error=0.
    for spec,bits in zip(specs,cfg["switches"]):
        name=spec["case_id"];d=npz(RUN/f"artifacts/spaces/{name}.npz");Q=np.column_stack((base,d["added"]));spaces[name]=Q
        expected=576+33*bits[0]+33*bits[1]+224*bits[2];assert Q.shape[1]==spec["final_dofs"]==expected
        gram=la.norm(Q.T@Q-np.eye(expected));assert gram<1e-9;max_structure_error=max(max_structure_error,float(gram))
        blocks=[V for V,flag in zip((I1,I0,trace),bits) if flag]
        if blocks:
            raw=np.column_stack(blocks);delta=raw-base@(base.T@raw);s=la.svdvals(delta)
            assert rel(s,d["missing_singular_values"])<1e-10
            rank=int(np.sum(s>max(cfg["space_rank_floor"]*s[0],cfg["space_absolute_floor"])));assert rank==expected-576
            assert rel(Q@(Q.T@raw),raw)<1e-9
        S1,S0=C1@Q,C0@Q
        assert la.norm(S1[audit.b]-S0[audit.b])<1e-9
        assert max(la.norm(audit.D.T@audit.M@S1),la.norm(audit.D.T@audit.M@S0))<1e-9
    inc=rows(RUN/"artifacts/spaces/inclusions.csv");assert len(inc)==19
    for r in inc:
        S,Tq=spaces[r["smaller"]],spaces[r["larger"]]
        value=la.norm(S-Tq@(Tq.T@S))/np.sqrt(S.shape[1]);assert value<1e-9 and abs(value-float(r["relative_inclusion_defect"]))<1e-10
    assert la.norm(spaces["space_111"]@spaces["space_111"].T-np.eye(866))<1e-9
    checks={r["case_id"]:r for r in rows(RUN/"artifacts/predictions/test_checks.csv")};timings=rows(RUN/"artifacts/predictions/construction_timings.csv");assert len(timings)==24
    full_sv=npz(RUN/"artifacts/predictions/full_shift_singular_values.npz")["singular_values"]
    assert rel(full_sv,la.svdvals(L))<1e-10 and abs(full_sv[-1]-summary["common_reference_costs"]["full_beta"])<1e-10
    bounds=rows(RUN/"metrics/representation_bounds.csv");assert len(bounds)==72
    max_bound_error=0.;lower_bound_violations=[]
    for c in cases:
        name=c["case_id"];Q=spaces[name];r=Q.shape[1];assert r==c["p1"]+c["p0"]+c["q"]==c["final_dofs"]
        test=npz(RUN/f"artifacts/predictions/{name}_test.npz");Y=test["Y"];P=la.qr(Y,mode="economic")[0]
        assert rel(la.svdvals(Y),test["singular_values"])<1e-9
        assert Y.shape==(866,r) and la.norm(L@Y-Q)/la.norm(Q)<1e-9
        assert la.norm(Y.conj().T@L.conj().T@Q-np.eye(r))/np.sqrt(r)<1e-9
        assert int(checks[name]["test_rank"])==r
        sa=la.svdvals(P.conj().T@L.conj().T@Q);assert abs(sa[-1]-float(checks[name]["anchor_beta"]))<1e-9
        saved=npz(RUN/f"artifacts/{name}.npz");generated=npz(RUN/f"artifacts/predictions/{name}_spectrum.npz")
        for k in ("all_eigenvalues","target_eigenvalues","coefficients"):assert np.array_equal(saved[k],generated[k],equal_nan=True)
        check_fields(audit,RUN,c,Q,P)
        times=[t for t in timings if t["case_id"]==name];assert [int(t["repeat"]) for t in times]==[0,1,2]
        for t in times:
            assert abs(sum(float(t[k]) for k in ("rhs_seconds","solve_seconds","convert_seconds","qr_seconds"))-float(t["total_seconds"]))<1e-12
            assert float(t["repeat_relative_difference"])<1e-10
        assert abs(np.median([float(t["total_seconds"]) for t in times])-c["test_build_seconds"])<1e-12
        pipeline=ss["common_seconds"]+c["space_build_seconds"]+c["space_diagnostic_seconds"]+sum(summary["common_reference_costs"][k] for k in ("native_assembly_seconds","shared_factor_seconds","full_beta_check_seconds"))+sum(c[k] for k in ("test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","validation_seconds","representation_seconds"))+summary["evaluation_context_seconds"]
        assert abs(pipeline-c["reference_pipeline_seconds"])<1e-10
        actual_single=rows(RUN/f"metrics/{name}_individual_fields.csv");actual_joint=rows(RUN/f"metrics/{name}_field_clusters.csv")
        for field in ("E1","E0","joint"):
            mapped=audit.RH@(C1 if field=="E1" else C0)@Q if field!="joint" else np.vstack((audit.RH@C1@Q,audit.RH@C0@Q))
            references=[]
            for ids in ([0],[1,2],[3,4]):
                ff=audit.ref["target_fields"][ids]
                rr=audit.RH@ff[:,0 if field=="E1" else 1,:].T if field!="joint" else np.vstack((audit.RH@ff[:,0,:].T,audit.RH@ff[:,1,:].T))
                references.append(la.qr(rr,mode="economic")[0])
            U=np.column_stack(references)
            coefficients,_,rank,singular=la.lstsq(mapped,U,cond=cfg["representation_rank_floor"],lapack_driver="gelsd")
            residual=U-mapped@coefficients
            expected_rank=c["p1"]+c["q"] if field=="E1" else c["p0"]+c["q"] if field=="E0" else r
            assert rank==expected_rank
            if field!="joint":assert rel(singular,npz(RUN/f"artifacts/{name}_representation_singular_values.npz")[field+"_singular_values"])<1e-9
            start=0;best_values=[]
            for cid,width in enumerate((1,2,2)):
                gap=float(la.norm(residual[:,start:start+width],2));start+=width
                br=next(v for v in bounds if v["case_id"]==name and v["field"]==field and int(v["cluster_id"])==cid)
                err=abs(gap-float(br["best_gap"]));max_bound_error=max(max_bound_error,err);assert err<1e-9
                assert int(br["field_range_rank"])==rank;best_values.append(float(br["best_gap"]))
                actual=float(next(v["actual_gap"] for v in actual_joint if int(v["cluster_id"])==cid)) if field=="joint" else float(next(v["individual_field_gap"] for v in actual_single if v["field"]==field and int(v["cluster_id"])==cid))
                if gap>actual+1e-9:lower_bound_violations.append((name,field,cid))
            key="maximum_best_field_gap" if field=="joint" else f"maximum_best_{field}_gap"
            assert abs(max(best_values)-c[key])<1e-10
        assert c["representation_margin_met"]==(max(c[k] for k in ("maximum_best_field_gap","maximum_best_E1_gap","maximum_best_E0_gap"))<=.005)
    assert not lower_bound_violations
    monotonic=rows(RUN/"metrics/representation_monotonicity.csv");assert len(monotonic)==171
    for row in monotonic:
        a=next(float(r["best_gap"]) for r in bounds if r["case_id"]==row["smaller"] and r["field"]==row["field"] and r["cluster_id"]==row["cluster_id"])
        b=next(float(r["best_gap"]) for r in bounds if r["case_id"]==row["larger"] and r["field"]==row["field"] and r["cluster_id"]==row["cluster_id"])
        assert a==float(row["smaller_gap"]) and b==float(row["larger_gap"]) and b<=a+1e-9
    assert [c["case_id"] for c in cases if c["meets_two_field_accuracy"]]==summary["two_field_success_cases"]
    assert [c["case_id"] for c in cases if c["representation_margin_met"]]==summary["representation_margin_cases"]
    for outname,rawname in (("all_cases.csv","cases.csv"),("representation_bounds.csv","representation_bounds.csv"),("representation_monotonicity.csv","representation_monotonicity.csv")):
        assert (OUT/outname).read_bytes()==(RUN/"metrics"/rawname).read_bytes()
    paired=rows(OUT/"paired_effects.csv");assert len(paired)==84
    by={c["case_id"]:c for c in cases}
    for row in paired:
        a,b=by[row["smaller"]][row["metric"]],by[row["larger"]][row["metric"]]
        assert float(row["before"])==a and float(row["after"])==b and float(row["change"])==b-a
    pp=read(OUT/"postprocess_provenance.json");assert pp["script_sha256"]==sha(ROOT/pp["script"])
    assert pp["source_run_manifest_sha256"]==sha(RUN/"output_manifest.json")
    docs=list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs += [ROOT/p for p in ("AGENTS.md","README.md","research/README.md","research/01_research_plan.md","research/02_theory_ledger.md","research/CHANGELOG.md","research/25_u1_structured_space_diagnostic.md")]
    links=0
    for p in docs:
        text=p.read_text();assert text.count("$$")%2==0 and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",text),p
        for link in re.findall(r"\]\(([^\s)]+)\)",text):
            if link.startswith(("http:","https:","#","mailto:")):continue
            target=(p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json",OUT/"manifest.sha256"):continue
            assert target.exists(),(p,link);links+=1
    assert visual_reviewed,"Inspect both PNGs before passing --visual-reviewed."
    result.update(passed=True,historical_runs_preserved=118,completed_runs=119,manifest_entries_verified=count,
                  sealed_space_files_verified=len(ss["files"]),sealed_prediction_files_verified=len(ps["files"]),
                  generation_before_reference_verified=True,scored_cases=8,field_pairs_checked=audit.pairs,field_errors=audit.errors,
                  maximum_space_gram_error=max_structure_error,maximum_independent_best_gap_error=max_bound_error,
                  lower_bound_violations=lower_bound_violations,space_inclusions_verified=19,best_gap_monotonicity_checks=171,
                  timing_repetitions_verified=24,paired_effect_rows_verified=84,documents_checked=len(docs),links_checked=links,
                  visual_review="Both PNGs inspected: all eight spaces, actual dimensions, separate E1/E0/joint metrics and threshold labels.")
    (OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    paths=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.sha256")
    (OUT/"manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--visual-reviewed",action="store_true");main(parser.parse_args().visual_reviewed)
