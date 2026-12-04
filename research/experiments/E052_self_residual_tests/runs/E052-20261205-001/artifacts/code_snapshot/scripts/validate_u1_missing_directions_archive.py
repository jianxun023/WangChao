"""Independent frozen-data audit of E049; no candidate or eigensolver reruns."""
from pathlib import Path
from datetime import datetime, timezone
import argparse,csv,hashlib,io,json,re,subprocess
import numpy as np
import scipy.linalg as la

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_missing_directions_20261205"
RUN=ROOT/"research/experiments/E049_missing_test_directions/runs/E049-20261205-001"
OLD=ROOT/"research/experiments/E048_local_test_spaces/runs/E048-20261204-001"
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def npz(p):
    with np.load(p) as f:return dict(f)
def git(*args):return subprocess.check_output(["git",*args],cwd=ROOT,text=True)
def relative(a,b):return float(la.norm(a-b)/max(la.norm(b),1.))


def main(visual_reviewed):
    result=dict(scope="independent saved-data verification; no continuous or contour certification",
                checked_at_utc=datetime.now(timezone.utc).isoformat(),validator_sha256=sha(__file__))
    base=read(OUT/"baseline_runs.json");assert len(base["manifests"])==115
    for p,digest in base["manifests"].items():assert sha(ROOT/p)==digest,p
    changed=git("diff","--name-only",base["baseline_commit"]).splitlines()+git("ls-files","--others","--exclude-standard").splitlines()
    for p in changed:
        assert not p.startswith(("research/library/","research/literature/","research/proposals/")),p
        if p.startswith("research/results/"):assert p.startswith(str(OUT.relative_to(ROOT))+"/"),p
        if "/runs/" in p:assert p.startswith(str(RUN.relative_to(ROOT))+"/"),p
    oldreg=list(csv.DictReader(io.StringIO(git("show",base["baseline_commit"]+":research/experiment_register.csv"))))
    newreg=rows(ROOT/"research/experiment_register.csv")
    assert all(r in newreg for r in oldreg if r["status"]=="completed")
    assert sum(r["status"]=="completed" for r in newreg)==116
    statuses=list((ROOT/"research/experiments").glob("*/runs/*/status.json"));assert len(statuses)==116
    assert all(read(p)["state"]=="completed" for p in statuses)
    entries=0
    for filename in ("output_manifest.json","snapshot_manifest.json"):
        for p,digest in read(RUN/filename).items():assert sha(RUN/p)==digest,p;entries+=1
    prov=read(RUN/"provenance.json")
    for p,digest in prov["input_artifacts"].items():assert sha(ROOT/p)==digest,p
    for filename in ("22_u1_missing_test_directions.md","21_u1_local_test_spaces.md","20_u1_field_metrics.md"):
        assert sha(RUN/"theory_snapshot"/filename)==sha(ROOT/"research"/filename)
    for filename in ("scripts/run_u1_missing_directions.py","src/maxwell_research/missing_test_directions.py"):
        assert sha(RUN/"artifacts/code_snapshot"/filename)==sha(ROOT/filename)
    cfg=read(RUN/"config.json");summary=read(RUN/"metrics/summary.json");cases=summary["cases"]
    assert len(cases)==25 and summary["uses_exact_global_test_teacher"] and not summary["new_training"] and not summary["passed_for_U2"]
    result.update(historical_runs_preserved=115,completed_runs=116,manifest_entries_verified=entries,inputs_verified=len(prov["input_artifacts"]))
    data=npz(ROOT/"research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz")
    ref=npz(ROOT/"research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz")
    mat=npz(OLD/"artifacts/coordinate_system.npz");A,B,Q,C1,C0=(mat[k] for k in ("A","B","Q","C1","C0"))
    K,M,D=data["K"],data["M"],data["D"];G=K+M;RH=la.cholesky(G);i,b=data["interior"],data["boundary"]
    ni,nb,n=len(i),len(b),len(M);J1=np.zeros((n,2*ni+nb));J0=np.zeros_like(J1)
    J1[i,np.arange(ni)]=1;J0[i,ni+np.arange(ni)]=1;J1[b,2*ni+np.arange(nb)]=1;J0[b,2*ni+np.arange(nb)]=1
    Gc=J1.T@G@J1+J0.T@G@J0;Rc=la.cholesky(Gc);C=np.vstack((C1[i],C0[i],C1[b]))
    assert la.norm(C.T@Gc@C-np.eye(866))<1e-9
    assert relative(A,2*C1.T@K@C1-C0.T@K@C0)<1e-12
    assert relative(B,16*C1.T@M@C1-C0.T@M@C0)<1e-12
    exact=npz(OLD/"artifacts/exact_sparse_test.npz")["Y"];exactP=la.qr(exact,mode="economic")[0];exact_s=la.svdvals(exact)
    z=complex(*cfg["shift"]);L=(A-z*B).conj().T;assert la.norm(L@exact-Q)/la.norm(Q)<1e-9
    setups=read(RUN/"metrics/setup_costs.json");curves=rows(RUN/"metrics/singular_curves.csv")
    assert len(curves)==3*576
    decompositions={};decomp_errors={}
    for source in cfg["sources"]:
        saved=npz(RUN/f"artifacts/{source}_decomposition.npz");P,U,s,Vh=(saved[k] for k in ("P","U","singular_values","Vh"))
        assert P.shape==(866,576) and U.shape==(866,290) and Vh.shape==(290,576)
        delta=exactP-P@(P.conj().T@exactP)
        oldY=npz(OLD/f"artifacts/{source}_test.npz")["Y"]
        errors=dict(local_span=relative(P@(P.conj().T@oldY),oldY),P_gram=float(la.norm(P.conj().T@P-np.eye(576))),
                    U_gram=float(la.norm(U.conj().T@U-np.eye(290))),cross=float(la.norm(P.conj().T@U)),
                    svd_reconstruction=relative((U*s)@Vh,delta),
                    direct_singular_values=relative(la.svdvals(delta)[:290],s))
        assert max(errors.values())<1e-9,(source,errors)
        rank=int(np.sum(s>cfg["missing_rank_floor"]*s[0]));assert rank==setups[source]["numerical_rank"]
        rs=[row for row in curves if row["source"]==source]
        assert np.allclose([float(row["singular_value"]) for row in rs],np.r_[s,np.zeros(286)],rtol=1e-12,atol=1e-14)
        assert [int(row["index"]) for row in rs]==list(range(1,577))
        decompositions[source]=saved;decomp_errors[source]=errors
    timings=rows(RUN/"metrics/construction_timings.csv");assert len(timings)==75
    tests={r["case_id"]:r for r in rows(RUN/"metrics/test_checks.csv")};assert len(tests)==25
    oldcases={c["case_id"]:c for c in read(OLD/"metrics/summary.json")["cases"]}
    err=dict(projected=0.,reconstruction=0.,joint_gap=0.,individual_gap=0.,phase=0.,dual=0.,projection_tail=0.)
    fields_checked=0;failed=[];success=[];small=[];scored=0
    for case in cases:
        name,source,m=case["case_id"],case["source"],case["actual_added"];check=tests[name]
        if source:
            dd=decompositions[source];W=np.column_stack((dd["P"],dd["U"][:,:m]))
            assert m==min(case["requested_added"],setups[source]["numerical_rank"])
            assert la.norm(W.conj().T@W-np.eye(576+m))<1e-9
            # Explicit combined projector, independent of the split projector in the run.
            Y=(W@W.conj().T)@exact
            s=dd["singular_values"];tail=float(s[m]) if m<len(s) else 0.
            assert abs(tail-float(check["missing_tail"]))<1e-10
            energy=1-float(np.sum(s[m:]**2)/np.sum(s**2)) if np.any(s) else 1.
            assert abs(energy-float(check["captured_squared_fraction"]))<1e-10
            assert abs(np.sqrt(np.sum(s[m:]**2))-float(check["missing_fro_tail"]))<1e-10
            cutoff=float((s[m-1]-s[m])/s[m-1]) if 0<m<len(s) and s[m-1]>0 else None
            assert (check["near_degenerate_cutoff"]=="True")==bool(cutoff is not None and cutoff<=cfg["cutoff_gap_flag"])
        else:Y=exact;tail=0.
        sy=la.svdvals(Y);rank=int(np.sum(sy>cfg["basis_rank_floor"]*sy[0]))
        assert rank==case["basis_rank"]==int(check["basis_rank"])
        assert relative(sy,npz(RUN/f"artifacts/{name}_test_singular_values.npz")["singular_values"])<1e-9
        assert abs(la.norm(Y-exact,2)/exact_s[0]-float(check["exact_Y_relative_error"]))<1e-9
        assert float(check["exact_Y_relative_error"])<=tail+1e-9
        assert sy[-1]+1e-9>=np.sqrt(max(0.,1-tail**2))*exact_s[-1]
        assert abs(la.norm(L@Y-Q)/la.norm(Q)-float(check["adjoint_relative_residual"]))<1e-9
        ts=[t for t in timings if t["case_id"]==name];assert [int(t["repeat"]) for t in ts]==[0,1,2]
        for t in ts:
            assert abs(float(t["projection_seconds"])+float(t["qr_seconds"])-float(t["total_seconds"]))<1e-12
            assert float(t["repeat_difference"])<1e-10
        assert abs(np.median([float(t["total_seconds"]) for t in ts])-case["test_build_seconds"])<1e-12
        if rank<576:
            assert case["status"]=="failed_test_rank" and not case["meets_accuracy"]
            assert not (RUN/f"artifacts/{name}.npz").exists();failed.append(name);continue
        scored+=1;P=la.qr(Y,mode="economic")[0]
        gap=la.norm(exactP-P@(P.conj().T@exactP),2);defect=abs(gap-tail);err["projection_tail"]=max(err["projection_tail"],float(defect));assert defect<1e-9
        assert abs(gap-float(check["test_space_gap"]))<1e-9
        anchor_s=la.svdvals(P.conj().T@(A-z*B)@Q)
        assert abs(anchor_s[-1]-float(check["anchor_beta"]))<1e-9
        assert abs(anchor_s[-1]/anchor_s[0]-float(check["anchor_relative_sigma"]))<1e-9
        saved=npz(RUN/f"artifacts/{name}.npz");eta,pred,coords=(saved[k] for k in ("target_eigenvalues","target_fields","target_coordinates"))
        vals=saved["all_eigenvalues"];inside=np.isfinite(vals)&(vals.real>1.2)&(vals.real<2.4)&(vals.imag>-.6)&(vals.imag<.6)
        assert len(vals)==576 and int(inside.sum())==len(eta)==case["root_count"]
        assert relative(np.sqrt(eta.astype(complex)),saved["target_k"])<1e-12
        matching=rows(RUN/f"metrics/{name}_root_matching.csv");mapping={int(t["reference_index"]):int(t["predicted_index"]) for t in matching}
        assert len(set(mapping.values()))==len(mapping)==case["matched_count"]
        assert len(eta)-len(mapping)==case["extra_prediction_count"] and 5-len(mapping)==case["missed_reference_count"]
        for row in matching:
            a,j=int(row["reference_index"]),int(row["predicted_index"]);refval=ref["target_eigenvalues"][a]
            e=abs(eta[j]-refval)/abs(refval);assert e<=.1 and abs(e-float(row["relative_eta_error"]))<1e-10
            assert abs(abs(np.sqrt(complex(eta[j]))-np.sqrt(complex(refval)))/abs(np.sqrt(complex(refval)))-float(row["relative_k_error"]))<1e-10
        if matching:assert abs(max(float(t["relative_eta_error"]) for t in matching)-case["max_matched_relative_eta_error"])<1e-10
        assert sum(float(t["relative_eta_error"])<=.001 for t in matching)==case["strict_1e_minus_3_count"]
        reconstructed=np.stack((C1@coords,C0@coords),axis=1).transpose(2,1,0)
        defect=relative(reconstructed,pred);err["reconstruction"]=max(err["reconstruction"],defect);assert defect<1e-10
        assert relative(Q@(Q.T@coords),coords)<1e-10
        residuals=rows(RUN/f"metrics/{name}_residuals.csv")
        for j,(e,(u,v)) in enumerate(zip(eta,pred)):
            assert abs(np.vdot(u,M@u).real+np.vdot(v,M@v).real-1)<1e-10
            assert la.norm(u[b]-v[b])<1e-9 and max(la.norm(D.T@M@t) for t in (u,v))<1e-9
            r1,r0=2*K@u-16*e*M@u,K@v-e*M@v;full=np.r_[r1[i],-r0[i],(r1-r0)[b]]
            scale=np.sqrt(np.vdot(u,G@u).real+np.vdot(v,G@v).real)
            dual=la.norm(la.solve_triangular(Rc.T,full,lower=True))/scale
            defect=abs(dual-float(residuals[j]["full_dual_residual"]));err["dual"]=max(err["dual"],float(defect));assert defect<1e-9
            projected=P.conj().T@((A-e*B)@coords[:,j]);defect=la.norm(projected)/max(la.norm(A-e*B)*la.norm(coords[:,j]),1.)
            err["projected"]=max(err["projected"],float(defect));assert defect<1e-10;fields_checked+=1
        joint={int(t["cluster_id"]):t for t in rows(RUN/f"metrics/{name}_field_clusters.csv")}
        individual={(int(t["cluster_id"]),t["field"]):t for t in rows(RUN/f"metrics/{name}_individual_fields.csv")}
        for cid,indices in enumerate(([0],[1,2],[3,4])):
            valid=all(k in mapping for k in indices);assert (joint[cid]["valid"]=="True")==valid
            if not valid:continue
            xr,yr=ref["target_fields"][indices],pred[[mapping[t] for t in indices]]
            aa,bb=[la.qr(np.vstack((RH@x[:,0,:].T,RH@x[:,1,:].T)),mode="economic")[0] for x in (xr,yr)]
            gap=np.sqrt(max(0.,1-la.svdvals(bb.conj().T@aa)[-1]**2))
            defect=abs(gap-float(joint[cid]["actual_gap"]));err["joint_gap"]=max(err["joint_gap"],float(defect));assert defect<1e-7
            for j,field in ((0,"E1"),(1,"E0")):
                aa,bb=[la.qr(RH@x[:,j,:].T,mode="economic")[0] for x in (xr,yr)]
                gap=np.sqrt(max(0.,1-la.svdvals(bb.conj().T@aa)[-1]**2))
                defect=abs(gap-float(individual[cid,field]["individual_field_gap"]));err["individual_gap"]=max(err["individual_gap"],float(defect));assert defect<1e-7
            if len(indices)==1:
                aa,bb=xr[0].copy(),yr[0];aa/=np.sqrt(sum(np.vdot(t,M@t).real for t in aa))
                an=sum(np.vdot(t,G@t).real for t in aa);bn=sum(np.vdot(t,G@t).real for t in bb);cross=sum(np.vdot(b_,G@a_) for a_,b_ in zip(aa,bb))
                phase=np.sqrt(max(0.,an+bn-2*abs(cross))/an)
                defect=abs(phase-float(individual[cid,"E1"]["single_root_common_phase_error"]));err["phase"]=max(err["phase"],float(defect));assert defect<1e-7
        if all(t["valid"]=="True" for t in joint.values()):assert abs(max(float(t["actual_gap"]) for t in joint.values())-case["maximum_field_gap"])<1e-10
        else:assert case["maximum_field_gap"] is None
        meets=case["matched_count"]==5 and case["extra_prediction_count"]==0 and case["max_matched_relative_eta_error"]<=.001 and case["maximum_field_gap"] is not None and case["maximum_field_gap"]<=.01
        assert meets==case["meets_accuracy"]
        if meets and source:
            success.append(name)
            if case["requested_added"]<=32:small.append(name)
        stage=sum(case[k] for k in ("decomposition_seconds","test_build_seconds","test_diagnostic_seconds","assembly_seconds","eigensolve_seconds","validation_seconds"))
        stage+=summary["common_load_seconds"]+summary["reference_checks_seconds"]
        assert abs(stage-case["measured_reused_teacher_stage_seconds"])<1e-10
        if source is None or case["requested_added"] in (0,290):
            old=oldcases[source if source and case["requested_added"]==0 else "exact_sparse"]
            for k in ("maximum_field_gap","max_matched_relative_eta_error"):assert abs(case[k]-old[k])<1e-7
            for k in ("matched_count","root_count","extra_prediction_count"):assert case[k]==old[k]
    assert success==summary["accuracy_success_cases"] and small==summary["small_budget_success_cases"]
    assert failed==summary["failed_candidates"] and scored==summary["scored_cases"]
    for source in cfg["sources"]:
        first=next((c["requested_added"] for c in cases if c["source"]==source and c["meets_accuracy"]),None)
        assert first==summary["first_tested_success_budget"][source]
    pp=read(OUT/"postprocess_provenance.json")
    assert pp["script_sha256"]==sha(ROOT/pp["script"]) and pp["source_run_manifest_sha256"]==sha(RUN/"output_manifest.json")
    assert (OUT/"all_cases.csv").read_bytes()==(RUN/"metrics/cases.csv").read_bytes()
    docs=list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs += [ROOT/p for p in ("README.md","AGENTS.md","research/README.md","research/01_research_plan.md","research/02_theory_ledger.md","research/CHANGELOG.md","research/22_u1_missing_test_directions.md")]
    links=0
    for p in docs:
        text=p.read_text();assert text.count("$$")%2==0,p
        assert not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",text),p
        for link in re.findall(r"\]\(([^\s)]+)\)",text):
            if link.startswith(("http:","https:","#","mailto:")):continue
            target=(p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json",OUT/"manifest.sha256"):continue
            assert target.exists(),(p,link);links+=1
    assert visual_reviewed,"Inspect generated PNGs before --visual-reviewed."
    result.update(passed=True,decomposition_errors=decomp_errors,scored_cases=scored,failed_candidates=failed,
                  field_pairs_checked=fields_checked,max_errors=err,timing_repetitions_verified=75,
                  documents_checked=len(docs),links_checked=links,
                  visual_review="Two PNGs inspected: all three starting spaces, thresholds, units and labels readable.")
    (OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    paths=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.sha256")
    (OUT/"manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--visual-reviewed",action="store_true");main(parser.parse_args().visual_reviewed)
