"""Independently audit the E052 data boundary, correction algebra and fields."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,ast,csv,hashlib,io,json,re,subprocess
import numpy as np
import scipy.linalg as la
from saved_u1_field_audit import SavedFieldAudit,npz,rows

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"research/experiments/E052_self_residual_tests/runs/E052-20261205-001"
OUT=ROOT/"research/results/u1_self_residual_20261205"
OLD=ROOT/"research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(["git",*args],cwd=ROOT,text=True)
def rel(a,b):return float(la.norm(a-b)/max(la.norm(b),1.))


def grouped(values,tolerance):
    adjacency=abs(values[:,None]-values[None,:])<=tolerance*np.maximum(1.,np.maximum(abs(values[:,None]),abs(values[None,:])))
    remaining=set(range(len(values)));groups=[]
    while remaining:
        todo=[min(remaining)];group=set()
        while todo:
            j=todo.pop()
            if j in group:continue
            group.add(j);todo.extend(int(k) for k in np.flatnonzero(adjacency[j]) if k not in group)
        remaining-=group;groups.append(sorted(group))
    return groups


def main(visual_reviewed):
    result=dict(scope="fixed-grid independent archive and algebra audit; no new experiment or certification",
                checked_at_utc=datetime.now(timezone.utc).isoformat(),validator_sha256=sha(__file__),
                field_audit_sha256=sha(ROOT/"scripts/saved_u1_field_audit.py"))
    base=read(OUT/"baseline_runs.json");assert len(base["manifests"])==117
    for p,digest in base["manifests"].items():assert sha(ROOT/p)==digest,p
    changes=git("diff","--name-only",base["baseline_commit"]).splitlines()+git("ls-files","--others","--exclude-standard").splitlines()
    for p in changes:
        assert not p.startswith(("research/library/","research/literature/","research/proposals/")),p
        if p.startswith("research/results/"):assert p.startswith(str(OUT.relative_to(ROOT))+"/"),p
        if "/runs/" in p:assert p.startswith(str(RUN.relative_to(ROOT))+"/"),p
    oldreg=list(csv.DictReader(io.StringIO(git("show",base["baseline_commit"]+":research/experiment_register.csv"))))
    newreg=rows(ROOT/"research/experiment_register.csv");assert all(r in newreg for r in oldreg)
    assert sum(r["status"]=="completed" for r in newreg)==118
    statuses=list((ROOT/"research/experiments").glob("*/runs/*/status.json"));assert len(statuses)==118
    assert all(read(p)["state"]=="completed" for p in statuses)
    verified=0
    for name in ("output_manifest.json","snapshot_manifest.json"):
        for p,digest in read(RUN/name).items():assert sha(RUN/p)==digest,p;verified+=1
    prov=read(RUN/"provenance.json")
    for p,digest in prov["input_artifacts"].items():assert sha(ROOT/p)==digest,p
    for p in ("scripts/run_u1_self_residual_tests.py","src/maxwell_research/self_residual_tests.py"):
        assert sha(ROOT/p)==sha(RUN/"artifacts/code_snapshot"/p)
    assert sha(ROOT/"research/24_u1_self_residual_correction.md")==sha(RUN/"theory_snapshot/24_u1_self_residual_correction.md")
    cfg=read(RUN/"config.json");summary=read(RUN/"metrics/summary.json");cases=summary["cases"]
    assert len(cases)==22 and summary["scored_cases"]==22 and not summary["failed_candidates"]
    assert not summary["new_training"] and not summary["passed_for_U2"]
    assert not summary["exact_target_spectrum_used_for_generation"] and not summary["exact_inverse_teacher_used_for_generation"]
    seal=read(RUN/"generation_manifest.json");gen=RUN/"artifacts/generation"
    expected=[str(OLD.relative_to(ROOT))+"/artifacts/coordinate_system.npz"]+[str(OLD.relative_to(ROOT))+f"/artifacts/{s}_test.npz" for s in cfg["sources"]]
    assert list(seal["generation_inputs"])==cfg["generation_inputs"]==expected
    assert seal["generation_input_arrays"][expected[0]]==["A","B","Q"]
    assert all(seal["generation_input_arrays"][p]==["Y"] for p in expected[1:])
    for p,digest in seal["generation_inputs"].items():assert sha(ROOT/p)==digest
    for p,digest in seal["files"].items():assert sha(RUN/p)==digest
    assert not seal["reference_fields_loaded"] and not seal["exact_teacher_loaded"]
    assert seal["candidate_count"]==21 and sha(RUN/"generation_manifest.json")==summary["generation_manifest_sha256"]
    assert datetime.fromisoformat(seal["sealed_at_utc"])<datetime.fromisoformat(summary["reference_loaded_at_utc"])
    # Inspect the actual frozen code: generation precedes context(), and pure math has no file I/O.
    runner=ast.parse((RUN/"artifacts/code_snapshot/scripts/run_u1_self_residual_tests.py").read_text())
    funcs={n.name:n for n in runner.body if isinstance(n,ast.FunctionDef)}
    generator=ast.unparse(funcs["generate_candidates"])
    assert "context(" not in generator and "exact_sparse_control(" not in generator and "REF" not in generator
    work=ast.unparse(funcs["work"]);assert work.index("generate_candidates(")<work.index("context(ROOT)")
    pure=(RUN/"artifacts/code_snapshot/src/maxwell_research/self_residual_tests.py").read_text()
    assert "np.load(" not in pure and "open(" not in pure
    audit=SavedFieldAudit(ROOT,RUN);A,B,Q=(audit.mat[k] for k in ("A","B","Q"));AQ,BQ=A@Q,B@Q
    L=(A-complex(*cfg["shift"])*B).conj().T;gen_specs=read(gen/"candidate_specs.json");costs=read(gen/"source_costs.json")
    checks={r["case_id"]:r for r in rows(gen/"test_checks.csv")};times=rows(gen/"construction_timings.csv")
    assert len(times)==54 and len(gen_specs)==len(checks)==21
    source_states={};maximum_direction_error=0.;maximum_correction_error=0.;maximum_anchor_error=0.;all_clusters=rows(gen/"initial_clusters.csv")
    for source in cfg["sources"]:
        raw=npz(OLD/f"artifacts/{source}_test.npz")["Y"];P=la.qr(raw,mode="economic")[0]
        E=P.conj().T@L.conj().T@Q;Y0=la.solve(E,P.conj().T).conj().T;R0=L@Y0-Q
        assert la.norm(Q.conj().T@R0)<1e-9
        normal=npz(gen/f"{source}_normalization.npz");assert rel(normal["anchor_singular_values"],la.svdvals(E))<1e-10
        init=npz(gen/f"{source}_initial_spectrum.npz");vals,vecs=init["target_eigenvalues"],init["coefficients"]
        record_groups=[r for r in all_clusters if r["source"]==source]
        assert [ast.literal_eval(r["indices"]) for r in record_groups]==grouped(vals,cfg["cluster_tolerance"])
        blocks=npz(gen/f"{source}_predicted_blocks.npz");H=[]
        for row in record_groups:
            j=int(row["cluster_id"]);ids=ast.literal_eval(row["indices"]);X,theta,S=(blocks[f"{k}_{j}"] for k in ("X","theta","S"))
            assert la.norm(X.conj().T@X-np.eye(len(ids)))<1e-10
            R=X.conj().T@vecs[:,ids];assert rel(X@R,vecs[:,ids])<1e-10
            assert rel(theta@R,R@np.diag(vals[ids]))<1e-9 and rel(S,AQ@X-BQ@X@theta)<1e-10
            assert la.norm(P.conj().T@S)<1e-9
            norm=float(la.norm(S));scale=max(la.norm(AQ@X)+la.norm(BQ@X@theta),1.)
            skip=norm<=cfg["zero_residual_floor"]*scale;assert skip==(row["zero_skipped"]=="True")
            assert abs(norm-float(row["residual_norm"]))<1e-10
            if not skip:H.append(S/(np.sqrt(len(record_groups))*norm))
        Hf=np.column_stack(H) if H else np.empty((866,0),complex);assert rel(Hf,blocks["H_field"])<1e-10
        dirs={}
        for arm,H in (("field",Hf),("adjoint",R0)):
            d=npz(gen/f"{source}_{arm}_directions.npz");Z,s,Vh=d["Z"],d["singular_values"],d["Vh"]
            delta=H-Y0@(Q.conj().T@L@H)
            rank=int(np.sum(s>max(cfg["direction_rank_floor"]*s[0],cfg["direction_absolute_floor"]))) if len(s) else 0
            assert rank==costs[source][arm]["numerical_rank"]
            err=max(rel(la.svdvals(delta),s),rel(delta@Vh.conj().T,Z*s[:Z.shape[1]]),
                    float(la.norm(Z.conj().T@Z-np.eye(Z.shape[1]))))
            maximum_direction_error=max(maximum_direction_error,err);assert err<1e-9
            assert la.norm(Q.conj().T@L@Z)/max(la.norm(L)*la.norm(Z),1.)<1e-9
            assert abs(la.norm(delta)-costs[source][arm]["projected_input_norm"])<1e-8
            assert Z.shape[1]==(rank if arm=="field" else min(rank,costs[source]["budget_cap"]))
            dirs[arm]=Z
        assert dirs["field"].shape[1]==costs[source]["budget_cap"]
        source_states[source]=(P,Y0,R0,dirs)
    successes={a:[] for a in cfg["arms"]};scored=0
    for c in cases:
        name=c["case_id"]
        if c["method"]=="exact_sparse":
            d=npz(RUN/"artifacts/exact_sparse_control_test.npz");Y=d["Y"];P=la.qr(Y,mode="economic")[0]
            assert la.norm(L@Y-Q)/la.norm(Q)<1e-9
            t=read(RUN/"metrics/exact_control_checks.json");sv=la.svdvals(Y)
            assert rel(sv,d["singular_values"])<1e-10
            assert rel(la.svdvals(L),d["full_shift_singular_values"])<1e-10
            assert abs(d["full_shift_singular_values"][-1]-summary["exact_control_costs"]["full_beta"])<1e-10
            repeats=rows(RUN/"metrics/exact_control_timings.csv")
        else:
            P0,Y0,R0,dirs=source_states[c["source"]];t=checks[name]
            generated=npz(gen/f"{name}_spectrum.npz");scored_data=npz(RUN/f"artifacts/{name}.npz")
            for key in ("all_eigenvalues","target_eigenvalues","coefficients"):assert np.array_equal(generated[key],scored_data[key],equal_nan=True)
            spec=next(r for r in gen_specs if r["case_id"]==name)
            for key in ("source","method","requested_directions","actual_directions","status"):assert c[key]==spec[key]
            if c["method"]=="initial":Y,P=Y0,P0;repeats=[]
            else:
                limit=costs[c["source"]]["budget_cap"] if c["requested_directions"]=="all" else c["requested_directions"]
                Z=dirs[c["method"]][:,:min(limit,dirs[c["method"]].shape[1])];assert Z.shape[1]==c["actual_directions"]
                saved=npz(gen/f"{name}_correction.npz");C=saved["coefficients"];H=L@Z
                C_independent=la.lstsq(H,-R0,cond=cfg["inverse_rank_floor"],lapack_driver="gelsd")[0] if Z.shape[1] else C
                err=rel(C,C_independent);maximum_correction_error=max(maximum_correction_error,err);assert err<1e-9
                Y=Y0+Z@C;P=la.qr(Y,mode="economic")[0];R1=L@Y-Q
                before,after=la.norm(R0),la.norm(R1);assert after<=before*(1+1e-9)
                assert abs(after/before-c["residual_ratio"])<1e-9
                assert abs(before-float(t["residual_before"]))<1e-8 and abs(after-float(t["residual_after"]))<1e-8
                assert abs(before**2-after**2-float(t["removed_residual_energy"]))/max(before**2,1.)<1e-9
                assert rel(la.svdvals(H),saved["least_squares_singular_values"])<1e-10
                repeats=[r for r in times if r["case_id"]==name]
            sv=la.svdvals(Y);assert rel(sv,npz(gen/f"{name}_test_checks.npz")["singular_values"])<1e-9
        rank=int(np.sum(sv>cfg["basis_rank_floor"]*sv[0]));assert rank==c["basis_rank"]==576
        anchor=float(la.norm(Q.conj().T@L@Y-np.eye(576))/np.sqrt(576));maximum_anchor_error=max(maximum_anchor_error,anchor);assert anchor<1e-9
        assert abs(anchor-float(t["anchor_identity_defect"]))<1e-9
        sa=la.svdvals(P.conj().T@L.conj().T@Q);assert abs(sa[-1]-float(t["anchor_beta"]))<1e-9
        assert abs(la.norm(L@Y-Q)/la.norm(Q)-float(t["adjoint_relative_residual"]))<1e-9
        if repeats:
            assert [int(r["repeat"]) for r in repeats]==[0,1,2]
            assert max(float(r["repeat_relative_difference"]) for r in repeats)<1e-10
            assert abs(np.median([float(r["construction_seconds"]) for r in repeats])-c["test_build_seconds"])<1e-12
        audit.audit(c,P);scored+=1
        if c["method"] in successes and c["meets_accuracy"]:successes[c["method"]].append(name)
        if c["method"] in cfg["arms"]:
            cc=costs[c["source"]]
            preparation=cc["field_residual_seconds"]+cc["field_direction_svd_seconds"]+(cc["adjoint_direction_svd_seconds"] if c["method"]=="adjoint" else 0.)
            pipeline=seal["common_seconds"]+sum(cc[k] for k in ("load_local_qr_seconds","initial_assembly_seconds","initial_eigensolve_seconds","normalization_seconds","initial_diagnostic_seconds"))+preparation+sum(c[k] for k in ("test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds"))
            assert abs(pipeline-c["generation_pipeline_seconds"])<1e-10
        assert abs(c["generation_pipeline_seconds"]+c["validation_seconds"]+summary["context_evaluation_seconds"]-c["measured_cached_pipeline_with_evaluation_seconds"])<1e-10
    assert successes==summary["correction_success_cases"]
    bounds=rows(RUN/"metrics/individual_representation_bounds.csv");bound_errors=[]
    for field,key,index in (("E1","C1",0),("E0","C0",1)):
        W=audit.RH@audit.mat[key]@Q;sv=la.svdvals(W);rank=int(np.sum(sv>cfg["representation_rank_floor"]*sv[0]))
        saved=npz(RUN/"artifacts/individual_range_singular_values.npz")[field+"_singular_values"]
        assert rel(sv,saved)<1e-10
        for cid,ids in enumerate(([0],[1,2],[3,4])):
            U=la.qr(audit.RH@audit.ref["target_fields"][ids,index,:].T,mode="economic")[0]
            coefficients=la.lstsq(W,U,cond=cfg["representation_rank_floor"],lapack_driver="gelsd")[0]
            best=float(la.norm(U-W@coefficients,2));row=next(r for r in bounds if r["field"]==field and int(r["cluster_id"])==cid)
            err=abs(best-float(row["best_gap"]));bound_errors.append(err);assert err<1e-9 and rank==int(row["field_range_rank"])
            for c in cases:
                rr=rows(RUN/f"metrics/{c['case_id']}_individual_fields.csv")
                a=next(r for r in rr if r["field"]==field and int(r["cluster_id"])==cid)
                if a["valid"]=="True":assert float(a["individual_field_gap"])+1e-9>=best
    assert (OUT/"all_cases.csv").read_bytes()==(RUN/"metrics/cases.csv").read_bytes()
    assert (OUT/"individual_representation_bounds.csv").read_bytes()==(RUN/"metrics/individual_representation_bounds.csv").read_bytes()
    fields=rows(OUT/"field_error_summary.csv");assert len(fields)==22
    for c,row in zip(cases,fields):
        assert c["case_id"]==row["case_id"] and float(row["joint_gap"])==c["maximum_field_gap"]
        rr=rows(RUN/f"metrics/{c['case_id']}_individual_fields.csv")
        for field in ("E1","E0"):assert float(row[field+"_gap"])==max(float(r["individual_field_gap"]) for r in rr if r["field"]==field)
    pp=read(OUT/"postprocess_provenance.json");assert pp["script_sha256"]==sha(ROOT/pp["script"])
    assert pp["source_run_manifest_sha256"]==sha(RUN/"output_manifest.json")
    docs=list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs += [ROOT/p for p in ("AGENTS.md","README.md","research/README.md","research/01_research_plan.md","research/02_theory_ledger.md","research/CHANGELOG.md","research/24_u1_self_residual_correction.md")]
    links=0
    for p in docs:
        text=p.read_text();assert text.count("$$")%2==0 and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",text),p
        for link in re.findall(r"\]\(([^\s)]+)\)",text):
            if link.startswith(("http:","https:","#","mailto:")):continue
            target=(p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json",OUT/"manifest.sha256"):continue
            assert target.exists(),(p,link);links+=1
    assert visual_reviewed,"Manually inspect the two PNG figures first."
    result.update(passed=True,historical_runs_preserved=117,completed_runs=118,manifest_entries_verified=verified,
                  inputs_verified=len(prov["input_artifacts"]),sealed_candidate_files_verified=len(seal["files"]),
                  generation_before_reference_verified=True,scored_cases=scored,field_pairs_checked=audit.pairs,field_errors=audit.errors,
                  maximum_direction_identity_error=maximum_direction_error,maximum_independent_lstsq_error=maximum_correction_error,
                  maximum_anchor_identity_error=maximum_anchor_error,maximum_independent_representation_error=max(bound_errors),
                  nonincreasing_residual_checks=18,timing_repetitions_verified=57,individual_field_summary_rows_verified=22,
                  documents_checked=len(docs),links_checked=links,
                  visual_review="Both PNGs inspected: three sources, both methods, actual direction counts and distinct field/residual units.")
    (OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    paths=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.sha256")
    (OUT/"manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--visual-reviewed",action="store_true");main(parser.parse_args().visual_reviewed)
