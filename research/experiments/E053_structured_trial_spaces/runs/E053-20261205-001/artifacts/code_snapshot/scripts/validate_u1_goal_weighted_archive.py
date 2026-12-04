"""Independent E051 archive, teacher, projection and physical field verification."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,ast,csv,hashlib,io,json,re,subprocess
import numpy as np
import scipy.linalg as la
from saved_u1_field_audit import SavedFieldAudit,npz,rows

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_goal_weighted_20261205"
RUN=ROOT/"research/experiments/E051_goal_weighted_tests/runs/E051-20261205-001"
OLD=ROOT/"research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
PREV=ROOT/"research/experiments/E049_missing_test_directions/runs/E049-20261205-001"
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(["git",*args],cwd=ROOT,text=True)
def rel(a,b):return float(la.norm(a-b)/max(la.norm(b),1.))


def main(visual_reviewed):
    result=dict(scope="known-spectrum offline archive verification; no new candidate, training or certification",
                checked_at_utc=datetime.now(timezone.utc).isoformat(),validator_sha256=sha(__file__),
                field_audit_sha256=sha(ROOT/"scripts/saved_u1_field_audit.py"))
    base=read(OUT/"baseline_runs.json");assert len(base["manifests"])==116
    for p,digest in base["manifests"].items():assert sha(ROOT/p)==digest,p
    changed=git("diff","--name-only",base["baseline_commit"]).splitlines()+git("ls-files","--others","--exclude-standard").splitlines()
    for p in changed:
        assert not p.startswith(("research/library/","research/literature/","research/proposals/")),p
        if p.startswith("research/results/"):assert p.startswith(str(OUT.relative_to(ROOT))+"/"),p
        if "/runs/" in p:assert p.startswith(str(RUN.relative_to(ROOT))+"/"),p
    oldreg=list(csv.DictReader(io.StringIO(git("show",base["baseline_commit"]+":research/experiment_register.csv"))))
    newreg=rows(ROOT/"research/experiment_register.csv")
    assert all(r in newreg for r in oldreg)  # E050 and every existing record also unchanged.
    assert sum(r["status"]=="completed" for r in newreg)==117
    statuses=list((ROOT/"research/experiments").glob("*/runs/*/status.json"));assert len(statuses)==117
    assert all(read(p)["state"]=="completed" for p in statuses)
    count=0
    for name in ("output_manifest.json","snapshot_manifest.json"):
        for p,digest in read(RUN/name).items():assert sha(RUN/p)==digest,p;count+=1
    prov=read(RUN/"provenance.json")
    for p,digest in prov["input_artifacts"].items():assert sha(ROOT/p)==digest,p
    for name in ("23_u1_goal_weighted_tests.md","22_u1_missing_test_directions.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md"):
        assert sha(RUN/"theory_snapshot"/name)==sha(ROOT/"research"/name)
    for name in ("scripts/run_u1_goal_weighted_tests.py","src/maxwell_research/goal_weighted_tests.py"):
        assert sha(RUN/"artifacts/code_snapshot"/name)==sha(ROOT/name)
    result.update(historical_runs_preserved=116,completed_runs=117,manifest_entries_verified=count,inputs_verified=len(prov["input_artifacts"]))
    cfg=read(RUN/"config.json");summary=read(RUN/"metrics/summary.json");cases=summary["cases"]
    assert len(cases)==49 and summary["uses_known_target_spectrum"] and summary["uses_exact_global_test_teacher"]
    assert not summary["new_training"] and not summary["passed_for_U2"]
    audit=SavedFieldAudit(ROOT,RUN);A,B,Q=(audit.mat[k] for k in ("A","B","Q"));AQ,BQ=A@Q,B@Q
    exact=npz(OLD/"artifacts/exact_sparse_test.npz")["Y"];exactP=la.qr(exact,mode="economic")[0]
    At,Bt=exact.conj().T@AQ,exact.conj().T@BQ;z=complex(*cfg["shift"]);L=(A-z*B).conj().T
    assert la.norm(At-z*Bt-np.eye(576))<1e-9
    goals=npz(RUN/"artifacts/spectral_teacher.npz");groups=rows(RUN/"metrics/teacher_clusters.csv")
    assert [int(g["dimension"]) for g in groups]==[1,2,2]
    target=goals["target_eigenvalues"];all_values=goals["all_eigenvalues"]
    inside=np.isfinite(all_values)&(all_values.real>1.2)&(all_values.real<2.4)&(all_values.imag>-.6)&(all_values.imag<.6)
    assert int(inside.sum())==5 and np.array_equal(all_values[goals["target_indices"]],target)
    assert set(goals["target_indices"])==set(np.flatnonzero(inside))
    left,right=goals["left_original"],goals["right_original"];HL=[];HR=[];Z=[];teacher_error=0.
    for record in groups:
        j=int(record["cluster_id"]);ids=ast.literal_eval(record["indices"])
        Aj,X,theta,S=(goals[f"{k}_{j}"] for k in ("A","X","theta","S"))
        assert la.norm(Aj.conj().T@Aj-np.eye(len(ids)))<1e-10 and la.norm(X.conj().T@X-np.eye(len(ids)))<1e-10
        assert rel(Aj@(Aj.conj().T@left[:,ids]),left[:,ids])<1e-10
        assert rel(X@(X.conj().T@right[:,ids]),right[:,ids])<1e-10
        R=X.conj().T@right[:,ids];assert la.norm(theta@R-R@np.diag(target[ids]))<1e-9
        err=rel(At@X,Bt@X@theta);teacher_error=max(teacher_error,err);assert err<1e-9
        assert rel(S,AQ@X-BQ@X@theta)<1e-9 and la.norm(exact.conj().T@S)<1e-9
        for k in ids:
            err=la.norm(left[:,k].conj()@At-target[k]*(left[:,k].conj()@Bt))/max(la.norm(At)+abs(target[k])*la.norm(Bt),1.)
            teacher_error=max(teacher_error,float(err));assert err<1e-9
        an,sn=float(la.norm(exact@Aj)),float(la.norm(S))
        assert abs(an-float(record["left_lift_norm"]))<1e-10 and abs(sn-float(record["right_residual_norm"]))<1e-10
        skip=sn<=cfg["zero_right_residual_floor"]*max(la.norm(AQ@X)+la.norm(BQ@X@theta),1.)
        assert skip==(record["right_zero_skipped"]=="True")
        HL.append(exact@Aj/(np.sqrt(3)*an));Z.append(Aj/(np.sqrt(3)*an))
        if not skip:HR.append(S/(np.sqrt(3)*sn))
        pair=la.svdvals(Aj.conj().T@Bt@X)
        assert abs(pair[-1]-float(record["derivative_pair_sigma_min"]))<1e-9
    assert rel(np.column_stack(HL),goals["H_left"])<1e-10 and rel(np.column_stack(Z),goals["Z_left"])<1e-10
    assert rel(np.column_stack(HR),goals["H_right"])<1e-10
    assert rel(np.column_stack((goals["H_left"],goals["H_right"]))/np.sqrt(2),goals["H_joint"])<1e-10
    assert abs(la.norm(goals["H_left"])**2-1)<1e-10
    assert la.norm(goals["H_left"].conj().T@goals["H_right"])<1e-9
    # Check frozen connected grouping without rerunning an eigensolver.
    assigned={k:int(g["cluster_id"]) for g in groups for k in ast.literal_eval(g["indices"])}
    assert set(assigned)==set(range(5))
    for j in range(5):
        for k in range(j):
            close=abs(target[j]-target[k])<=cfg["cluster_tolerance"]*max(1.,abs(target[j]),abs(target[k]))
            assert close==(assigned[j]==assigned[k])
    setups=read(RUN/"metrics/setup_costs.json");decomps={};decomp_errors={}
    for source in cfg["sources"]:
        prior=npz(PREV/f"artifacts/{source}_decomposition.npz");P=prior["P"];decomps[source,"global"]=prior
        for arm in ("left","joint"):
            d=npz(RUN/f"artifacts/{source}_{arm}_directions.npz");U,s,Vh=(d[k] for k in ("U","singular_values","Vh"))
            H=goals["H_"+arm];delta=H-P@(P.conj().T@H)
            checks=dict(orthogonality=float(la.norm(P.conj().T@U)),gram=float(la.norm(U.conj().T@U-np.eye(U.shape[1]))),
                        reconstruction=rel((U*s)@Vh,delta),singular_values=rel(la.svdvals(delta),s))
            assert max(checks.values())<1e-9
            rank=int(np.sum(s>cfg["missing_rank_floor"]*s[0]));assert rank==setups[source+"_"+arm]["numerical_rank"]
            decomps[source,arm]=dict(P=P,**d);decomp_errors[source+"_"+arm]=checks
    times=rows(RUN/"metrics/construction_timings.csv");assert len(times)==147
    tests={t["case_id"]:t for t in rows(RUN/"metrics/test_checks.csv")}
    blocks={(t["case_id"],int(t["cluster_id"])):t for t in rows(RUN/"metrics/block_preservation.csv")};assert len(blocks)==147
    old={c["case_id"]:c for c in read(OLD/"metrics/summary.json")["cases"]};prev={c["case_id"]:c for c in read(PREV/"metrics/summary.json")["cases"]}
    failed=[];scored=0;success={a:[] for a in cfg["arms"]};max_block_error=0.;max_goal_error=0.
    for case in cases:
        name,source,arm,m=case["case_id"],case["source"],case["method"],case["actual_added"];t=tests[name]
        if source:
            d=decomps[source,arm];assert m==min(case["requested_added"],setups[source+"_"+arm]["numerical_rank"])
            W=np.column_stack((d["P"],d["U"][:,:m]));assert la.norm(W.conj().T@W-np.eye(576+m))<1e-9
            Y=(W@W.conj().T)@exact
            H=exactP if arm=="global" else goals["H_"+arm]
            tail=float(d["singular_values"][m]) if m<len(d["singular_values"]) else 0.
            actual=float(la.norm(H-W@(W.conj().T@H),2));max_goal_error=max(max_goal_error,abs(actual-tail))
            assert abs(actual-tail)<1e-9 and abs(actual-float(t["goal_projection_residual"]))<1e-9
        else:Y=exact
        sy=la.svdvals(Y);rank=int(np.sum(sy>cfg["basis_rank_floor"]*sy[0]))
        assert rank==case["basis_rank"]==int(t["basis_rank"])
        assert rel(sy,npz(RUN/f"artifacts/{name}_test_singular_values.npz")["singular_values"])<1e-9
        left_error=float(la.norm((Y-exact)@goals["Z_left"],2));assert abs(left_error-float(t["left_weighted_error"]))<1e-9
        assert abs(la.norm(L@Y-Q)/la.norm(Q)-float(t["adjoint_relative_residual"]))<1e-9
        for record in groups:
            j=int(record["cluster_id"]);X,theta=goals[f"X_{j}"],goals[f"theta_{j}"]
            lhs=Y.conj().T@AQ@X;rhs=Y.conj().T@BQ@X@theta;defect=float(la.norm(lhs-rhs)/max(la.norm(lhs)+la.norm(rhs),1.))
            b=blocks[name,j];diff=abs(defect-float(b["right_block_relative_defect"]));max_block_error=max(max_block_error,diff);assert diff<1e-9
            aj=goals[f"A_{j}"];err=float(la.norm((Y-exact)@aj)/max(la.norm(exact@aj),1.))
            assert abs(err-float(b["left_lift_relative_defect"]))<1e-9
            if source and arm=="joint" and m==setups[source+"_"+arm]["numerical_rank"]:assert defect<1e-9
        if source and arm in ("left","joint") and m==setups[source+"_"+arm]["numerical_rank"]:assert left_error<1e-9
        tt=[r for r in times if r["case_id"]==name];assert [int(r["repeat"]) for r in tt]==[0,1,2]
        for r in tt:
            assert abs(float(r["projection_seconds"])+float(r["qr_seconds"])-float(r["total_seconds"]))<1e-12
            assert float(r["repeat_difference"])<1e-10
        assert abs(np.median([float(r["total_seconds"]) for r in tt])-case["test_build_seconds"])<1e-12
        if rank<576:
            assert case["status"]=="failed_test_rank" and not case["meets_accuracy"]
            assert not (RUN/f"artifacts/{name}.npz").exists();failed.append(name);continue
        scored+=1;P=la.qr(Y,mode="economic")[0]
        gap=float(la.norm(exactP-P@(P.conj().T@exactP),2));assert abs(gap-float(t["test_space_gap"]))<1e-9
        sa=la.svdvals(P.conj().T@(A-z*B)@Q)
        assert abs(sa[-1]-float(t["anchor_beta"]))<1e-9 and abs(sa[-1]/sa[0]-float(t["anchor_relative_sigma"]))<1e-9
        audit.audit(case,P)
        stage=summary["base_seconds"]+summary["teacher_seconds"]+sum(case[k] for k in ("goal_build_seconds","test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","validation_seconds"))
        assert abs(stage-case["measured_reused_teacher_stage_seconds"])<1e-10
        if source and case["meets_accuracy"]:success[arm].append(name)
        control=None
        if not source:control=old["exact_sparse"]
        elif case["requested_added"]==0:control=old[source]
        elif arm=="global" and case["requested_added"] in (4,8):control=prev[f"{source}_m{case['requested_added']:03d}"]
        if control:
            for k in ("root_count","matched_count","extra_prediction_count"):assert case[k]==control[k]
            for k in ("maximum_field_gap","max_matched_relative_eta_error"):assert abs(case[k]-control[k])<1e-7
    assert failed==summary["failed_candidates"] and scored==summary["scored_cases"] and success==summary["accuracy_success_cases"]
    for source in cfg["sources"]:
        for arm in cfg["arms"]:
            first=next((c["requested_added"] for c in cases if c["source"]==source and c["method"]==arm and c["meets_accuracy"]),None)
            assert first==summary["first_tested_success_budget"][source][arm]
    pp=read(OUT/"postprocess_provenance.json");assert pp["script_sha256"]==sha(ROOT/pp["script"])
    assert pp["source_run_manifest_sha256"]==sha(RUN/"output_manifest.json")
    assert (OUT/"all_cases.csv").read_bytes()==(RUN/"metrics/cases.csv").read_bytes()
    field_summary=rows(OUT/"field_error_summary.csv");assert len(field_summary)==49
    for c,r in zip(cases,field_summary):
        assert r["case_id"]==c["case_id"] and float(r["joint_gap"])==c["maximum_field_gap"]
        rr=rows(RUN/f"metrics/{c['case_id']}_individual_fields.csv")
        for field in ("E1","E0"):
            maximum=max(float(v["individual_field_gap"]) for v in rr if v["field"]==field and v["valid"]=="True")
            assert float(r[field+"_gap"])==maximum
    docs=list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs += [ROOT/p for p in ("README.md","AGENTS.md","research/README.md","research/01_research_plan.md","research/02_theory_ledger.md","research/CHANGELOG.md","research/23_u1_goal_weighted_tests.md")]
    links=0
    for p in docs:
        text=p.read_text();assert text.count("$$")%2==0,p
        assert not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",text),p
        for link in re.findall(r"\]\(([^\s)]+)\)",text):
            if link.startswith(("http:","https:","#","mailto:")):continue
            target=(p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json",OUT/"manifest.sha256"):continue
            assert target.exists(),(p,link);links+=1
    assert visual_reviewed,"Inspect PNGs before passing --visual-reviewed."
    result.update(passed=True,teacher_maximum_defect=teacher_error,decomposition_checks=decomp_errors,
                  maximum_goal_tail_identity_error=max_goal_error,maximum_block_check_error=max_block_error,
                  scored_cases=scored,failed_candidates=failed,field_pairs_checked=audit.pairs,field_errors=audit.errors,
                  timing_repetitions_verified=147,individual_field_summary_rows_verified=49,documents_checked=len(docs),links_checked=links,
                  visual_review="Both figures manually inspected: all three sources, method labels, units, thresholds and extra-root counts readable.")
    (OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    paths=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.sha256")
    (OUT/"manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--visual-reviewed",action="store_true");main(parser.parse_args().visual_reviewed)
