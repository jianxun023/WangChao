"""Independent E054 saved-operator, field, cost and archive audit."""
from pathlib import Path
from datetime import datetime,timezone
from itertools import combinations
import argparse,ast,csv,hashlib,io,json,re,subprocess
import numpy as np
import scipy.linalg as la
from maxwell_research.nedelec import assemble,load_mesh
from saved_u1_field_audit import SavedFieldAudit,npz,rows
from validate_u1_structured_space_archive import check_fields

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"research/experiments/E054_enriched_local_tests/runs/E054-20261205-001"
OUT=ROOT/"research/results/u1_enriched_local_20261205"
E053=ROOT/"research/experiments/E053_structured_trial_spaces/runs/E053-20261205-001"
METHODS=["galerkin","local_o25","balanced_o25_c0","balanced_o25_c1","exact_sparse"]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(["git",*args],cwd=ROOT,text=True)
def rel(a,b):return float(la.norm(a-b)/max(la.norm(b),1.))


def main(visual_reviewed):
    result=dict(scope="independent saved operator, physical field, cost and archive checks; no new experiment",
                checked_at_utc=datetime.now(timezone.utc).isoformat(),validator_sha256=sha(__file__),
                field_audit_sha256=sha(ROOT/"scripts/validate_u1_structured_space_archive.py"),
                physics_loader_sha256=sha(ROOT/"scripts/saved_u1_field_audit.py"))
    baseline=read(OUT/"baseline_runs.json");assert len(baseline["manifests"])==119
    for p,digest in baseline["manifests"].items():assert sha(ROOT/p)==digest,p
    changed=git("diff","--name-only",baseline["baseline_commit"]).splitlines()+git("ls-files","--others","--exclude-standard").splitlines()
    for p in changed:
        assert not p.startswith(("research/library/","research/literature/","research/proposals/")),p
        if p.startswith("research/results/"):assert p.startswith(str(OUT.relative_to(ROOT))+"/"),p
        if "/runs/" in p:assert p.startswith(str(RUN.relative_to(ROOT))+"/"),p
    old=list(csv.DictReader(io.StringIO(git("show",baseline["baseline_commit"]+":research/experiment_register.csv"))))
    new=rows(ROOT/"research/experiment_register.csv");assert all(r in new for r in old)
    assert sum(r["status"]=="completed" for r in new)==120
    statuses=list((ROOT/"research/experiments").glob("*/runs/*/status.json"));assert len(statuses)==120
    assert all(read(p)["state"]=="completed" for p in statuses)
    entries=0
    for name in ("output_manifest.json","snapshot_manifest.json"):
        for p,digest in read(RUN/name).items():assert sha(RUN/p)==digest,p;entries+=1
    for p,digest in read(RUN/"provenance.json")["input_artifacts"].items():assert sha(ROOT/p)==digest,p
    assert sha(ROOT/"research/26_u1_enriched_local_tests.md")==sha(RUN/"theory_snapshot/26_u1_enriched_local_tests.md")
    for p in ("scripts/run_u1_enriched_local_tests.py","scripts/run_u1_structured_spaces.py","src/maxwell_research/local_test_spaces.py","src/maxwell_research/projection_diagnostics.py"):
        assert sha(ROOT/p)==sha(RUN/"artifacts/code_snapshot"/p),p
    cfg=read(RUN/"config.json");s=read(RUN/"metrics/summary.json");cases=s["cases"]
    assert len(cases)==10 and s["scored_cases"]==10 and not s["failed_candidates"]
    assert not s["new_training"] and not s["passed_for_U2"]
    local_seal=read(RUN/"local_prediction_manifest.json");all_seal=read(RUN/"prediction_manifest.json")
    for sealed in (local_seal,all_seal):
        assert not sealed["reference_fields_decoded"]
        for p,digest in sealed["files"].items():assert sha(RUN/p)==digest,p
    assert not local_seal["global_factor_created"] and local_seal["candidate_count"]==8 and all_seal["candidate_count"]==10
    assert datetime.fromisoformat(local_seal["sealed_at_utc"])<datetime.fromisoformat(all_seal["sealed_at_utc"])<datetime.fromisoformat(s["reference_decoded_at_utc"])
    assert sha(RUN/"local_prediction_manifest.json")==s["local_manifest_sha256"] and sha(RUN/"prediction_manifest.json")==s["prediction_manifest_sha256"]
    assert list(local_seal["generation_inputs"])==cfg["generation_inputs"]
    assert list(local_seal["generation_input_arrays"].values())==[["K","M","D","interior","boundary"],["A","B","Q","C1","C0"],["added"]]
    for p,digest in local_seal["generation_inputs"].items():assert sha(ROOT/p)==digest
    tree=ast.parse((RUN/"artifacts/code_snapshot/scripts/run_u1_enriched_local_tests.py").read_text())
    funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
    for name in ("setup_without_reference","generate_local","make_prediction"):
        identifiers={n.id for n in ast.walk(funcs[name]) if isinstance(n,ast.Name)}
        assert not {"context","REF","splu"}.intersection(identifiers),name
    work=ast.unparse(funcs["work"])
    assert work.index("generate_local(")<work.index("generate_controls(")<work.index("context(ROOT)")
    audit=SavedFieldAudit(ROOT,RUN);K,M,D,G=audit.K,audit.M,audit.D,audit.G;i,b=audit.i,audit.b
    C1,C0,A,B=(audit.mat[k] for k in ("C1","C0","A","B"));ni,nb,n=len(i),len(b),len(K)
    J1=np.zeros((n,920));J0=np.zeros_like(J1)
    J1[i,np.arange(ni)]=1;J0[i,ni+np.arange(ni)]=1
    J1[b,2*ni+np.arange(nb)]=1;J0[b,2*ni+np.arange(nb)]=1
    Gc=J1.T@G@J1+J0.T@G@J0;C=np.vstack((C1[i],C0[i],C1[b]));dual=C.T@Gc
    constraints=np.vstack((D.T@M@J1,D.T@M@J0));z=complex(*cfg["shift"]);L=(A-z*B).conj().T
    native_L=(2*J1.T@K@J1-J0.T@K@J0-z*(16*J1.T@M@J1-J0.T@M@J0)).conj().T
    spaces={r:npz(RUN/f"artifacts/setup/trial_{r}.npz")["Q"] for r in (576,609)}
    assert np.array_equal(spaces[576],audit.mat["Q"])
    assert np.array_equal(spaces[609][:,:576],spaces[576])
    assert np.array_equal(spaces[609][:,576:],npz(E053/"artifacts/spaces/space_100.npz")["added"])
    for r,Q in spaces.items():
        assert Q.shape==(866,r) and la.norm(Q.T@Q-np.eye(r))<1e-9
        assert la.norm((C1@Q)[b]-(C0@Q)[b])<1e-9 and la.norm(constraints@C@Q)<1e-9
    full_sv=npz(RUN/"artifacts/exact_predictions/full_shift_singular_values.npz")["singular_values"]
    assert rel(full_sv,la.svdvals(L))<1e-10 and abs(full_sv[-1]-s["reference_costs"]["full_beta"])<1e-10
    fine=assemble(*load_mesh(ROOT/"reference/matlab_3d",2))
    assert rel(fine.K.toarray(),K)<1e-12 and rel(fine.M.toarray(),M)<1e-12
    edge_id={tuple(e):j for j,e in enumerate(fine.edges)};stars=[set() for _ in fine.edges]
    for ti,cell in enumerate(fine.cells):
        for pair in combinations(cell,2):stars[edge_id[tuple(sorted(pair))]].add(ti)
    bary=fine.points[fine.cells].mean(axis=1);ipos={int(e):j for j,e in enumerate(i)};bpos={int(e):j for j,e in enumerate(b)}
    patches=npz(RUN/"artifacts/setup/patches.npz");local_spaces=[];max_structure=0.
    for record in rows(RUN/"artifacts/setup/patches.csv"):
        pid=int(record["patch_id"]);key=np.asarray(ast.literal_eval(record["key"]));pre=f"patch_{pid}_"
        cells=set(map(int,patches[pre+"cells"]));active=set(map(int,patches[pre+"active_edges"]))
        assert cells==set(np.flatnonzero(np.all((bary>=key*.5-.25-1e-12)&(bary<=key*.5+.75+1e-12),axis=1)))
        assert active=={e for e,star in enumerate(stars) if star.issubset(cells)}
        expected=set()
        for e in active:
            if e in ipos:expected.update((ipos[e],ni+ipos[e]))
            else:expected.add(2*ni+bpos[e])
        idx,coeff=patches[pre+"indices"],patches[pre+"coefficients"]
        assert set(idx)==expected and len(set(idx))==len(idx)
        Z=np.zeros((920,coeff.shape[1]));Z[idx]=coeff;V=dual@Z
        defect=max(float(la.norm(constraints@Z)),rel(C@V,Z),float(la.norm(V.T@V-np.eye(V.shape[1]))))
        max_structure=max(max_structure,defect);assert defect<1e-9
        assert V.shape[1]==int(record["dimension"]);local_spaces.append(V)
    costs=read(RUN/"artifacts/setup/costs.json");setup=costs["setup"];raw_sv=la.svdvals(np.column_stack(local_spaces))
    assert int(np.sum(raw_sv>1e-10*raw_sv[0]))==setup["local"]["union_dimension"]
    all_spaces={"local":local_spaces};coarse_checks={}
    for level in (0,1):
        key=f"c{level}";saved=npz(RUN/f"artifacts/setup/coarse_{key}.npz")
        prolong,scalar,raw,V=(saved[k] for k in ("prolongation","scalar_prolongation","raw_native","V"))
        coarse=assemble(*load_mesh(ROOT/"reference/matlab_3d",level));dirs=lambda m:m.points[m.edges[:,1]]-m.points[m.edges[:,0]]
        checks=dict(constant=rel(prolong@dirs(coarse),dirs(fine)),gradient=rel(prolong@coarse.D.toarray(),fine.D@scalar),
                    mass=rel(prolong.T@M@prolong,coarse.M.toarray()),curl=rel(prolong.T@K@prolong,coarse.K.toarray()),
                    constraints=float(la.norm(constraints@raw)),gram=float(la.norm(V.T@V-np.eye(V.shape[1]))),
                    image=rel(V@(V.T@dual@raw),dual@raw))
        assert max(checks.values())<1e-9,(key,checks);assert V.shape[1]==setup[key]["dimension"]==(20 if level==0 else 122)
        assert la.norm((J1@raw)[b]-(J0@raw)[b])<1e-10;all_spaces[key]=[V];coarse_checks[key]=checks
    blocks=rows(RUN/"artifacts/setup/block_checks.csv");operators={}
    for family,vs in all_spaces.items():
        H=np.zeros((866,866),complex)
        for j,V in enumerate(vs):
            block=V.conj().T@L@V;sv=la.svdvals(block);record=next(t for t in blocks if t["family"]==family and int(t["block"])==j)
            assert abs(sv[-1]-float(record["beta"]))<1e-9 and sv[-1]/sv[0]>cfg["relative_inverse_floor"] and record["valid"]=="True"
            H+=V@la.solve(block,V.conj().T)
        operators[family]=H
    actions={"galerkin":np.eye(866),"local_o25":operators["local"]}
    for k in ("c0","c1"):
        H0=operators[k];actions[f"balanced_o25_{k}"]=H0+(np.eye(866)-H0@L)@operators["local"]@(np.eye(866)-L@H0)
    checks_saved={r["case_id"]:r for r in rows(OUT/"test_diagnostics.csv")}
    extra={"action":0.,"normalized_residual":0.,"test_space_gap":0.};ys={};timing_count=0
    comparisons={r["case_id"]:r for r in rows(RUN/"metrics/reference_test_comparison.csv")}
    for c in cases:
        name,method,r=c["case_id"],c["method"],c["final_dofs"];Q=spaces[r]
        folder=RUN/("artifacts/exact_predictions" if method=="exact_sparse" else "artifacts/local_predictions")
        saved=npz(folder/f"{name}_test.npz");Y=saved["Y"];ys[name]=Y;sv=la.svdvals(Y)
        assert rel(sv,saved["singular_values"])<1e-9 and int(np.sum(sv>cfg["basis_rank_floor"]*sv[0]))==r==c["basis_rank"]
        if method=="exact_sparse":
            assert rel(L@Y,Q)<1e-9 and rel(native_L@C@Y,Gc@C@Q)<1e-9
        else:
            defect=rel(actions[method]@Q,Y);assert defect<1e-9;extra["action"]=max(extra["action"],defect)
        check=read(folder/f"{name}_check.json");assert check["basis_rank"]==r
        assert abs(la.norm(L@Y-Q)/la.norm(Q)-check["raw_adjoint_relative_residual"])<1e-9
        for k,v in check.items():
            if v is None:assert checks_saved[name][k]==""
            elif isinstance(v,str):assert checks_saved[name][k]==v
            else:assert float(checks_saved[name][k])==v
        P=la.qr(Y,mode="economic")[0];anchor=P.conj().T@L.conj().T@Q;sa=la.svdvals(anchor)
        assert abs(sa[-1]-check["anchor_beta"])<1e-9 and abs(sa[-1]/sa[0]-check["anchor_relative_sigma"])<1e-10
        normalized=P@la.inv(anchor).conj().T;res=L@normalized-Q
        defect=abs(la.norm(res,2)-check["normalized_adjoint_residual_norm"]);extra["normalized_residual"]=max(extra["normalized_residual"],float(defect));assert defect<1e-7
        assert la.norm(Q.T@res)/max(la.norm(L)*la.norm(normalized),1.)<1e-9
        if method.startswith("balanced"):
            V0=all_spaces[method[-2:]][0];defect=la.norm(V0.T@(Q-L@Y))/max(la.norm(L)*la.norm(Y),1.)
            assert defect<1e-9 and abs(defect-check["coarse_balance_relative_defect"])<1e-10
        prediction=npz(folder/f"{name}_spectrum.npz");field=npz(RUN/f"artifacts/{name}.npz")
        for k in ("all_eigenvalues","target_eigenvalues","coefficients"):assert np.array_equal(prediction[k],field[k],equal_nan=True)
        check_fields(audit,RUN,c,Q,P)
        repetitions=rows(folder/f"{name}_timings.csv");assert [int(t["repeat"]) for t in repetitions]==[0,1,2];timing_count+=len(repetitions)
        for t in repetitions:
            assert abs(float(t["action_seconds"])+float(t["qr_seconds"])-float(t["total_seconds"]))<1e-12
            assert float(t["repeat_relative_difference"])<1e-10
        assert abs(np.median([float(t["total_seconds"]) for t in repetitions])-c["test_build_seconds"])<1e-12
        families=[] if method in ("galerkin","exact_sparse") else ["local"]+([method[-2:]] if method.startswith("balanced") else [])
        prep=sum(sum(setup[k][p] for p in ("geometry_seconds","matrix_seconds","factor_seconds","check_seconds")) for k in families)
        if method=="exact_sparse":prep=s["reference_costs"]["sparse_factor_seconds"]
        assert abs(prep-c["preparation_seconds"])<1e-12
        cached=sum(c[k] for k in ("test_build_seconds","assembly_seconds","eigensolve_seconds"));prepared=sum(s["common_costs"].values())+prep+cached
        validated=prepared+sum(c[k] for k in ("test_diagnostic_seconds","validation_seconds","representation_seconds"))+s["evaluation_context_seconds"]+s["reference_costs"]["full_beta_check_seconds"]
        assert max(abs(cached-c["cached_core_seconds"]),abs(prepared-c["prepared_stage_seconds"]),abs(validated-c["validated_stage_seconds"]))<1e-10
    for method in METHODS:
        a,b_=ys[f"r576_{method}"],ys[f"r609_{method}"]
        defect=rel(b_[:,:576],a);assert defect<1e-9
        record=next(t for t in rows(RUN/"metrics/prefix_checks.csv") if t["method"]==method)
        assert abs(defect-float(record["prefix_relative_difference"]))<1e-12
    for c in cases:
        r,name=c["final_dofs"],c["case_id"]
        exact=next(t for t in cases if t["case_id"]==f"r{r}_exact_sparse")
        assert c["cost_potential_vs_exact"]==(c["method"] in METHODS[1:4] and c["meets_two_field_accuracy"] and c["validated_stage_seconds"]<exact["validated_stage_seconds"])
        P=la.qr(ys[name],mode="economic")[0];Pe=la.qr(ys[exact["case_id"]],mode="economic")[0]
        gap=la.norm(Pe-P@(P.conj().T@Pe),2);defect=abs(gap-float(comparisons[name]["test_space_gap"]))
        extra["test_space_gap"]=max(extra["test_space_gap"],float(defect));assert defect<1e-8
    bounds=rows(RUN/"metrics/representation_bounds.csv");assert len(bounds)==18;max_best_error=0.
    for r,Q in spaces.items():
        for field in ("E1","E0","joint"):
            mapped=audit.RH@(C1 if field=="E1" else C0)@Q if field!="joint" else np.vstack((audit.RH@C1@Q,audit.RH@C0@Q))
            ref=[]
            for ids in ([0],[1,2],[3,4]):
                ff=audit.ref["target_fields"][ids]
                rr=audit.RH@ff[:,0 if field=="E1" else 1,:].T if field!="joint" else np.vstack((audit.RH@ff[:,0,:].T,audit.RH@ff[:,1,:].T))
                ref.append(la.qr(rr,mode="economic")[0])
            U=np.column_stack(ref);coeff,_,rank,_=la.lstsq(mapped,U,cond=cfg["representation_rank_floor"],lapack_driver="gelsd")
            residual=U-mapped@coeff;offset=0;values=[]
            expected_rank=320+(r-576) if field=="E1" else 320 if field=="E0" else r;assert rank==expected_rank
            for cid,width in enumerate((1,2,2)):
                gap=float(la.norm(residual[:,offset:offset+width],2));offset+=width
                record=next(t for t in bounds if t["case_id"]==f"r{r}" and t["field"]==field and int(t["cluster_id"])==cid)
                error=abs(gap-float(record["best_gap"]));max_best_error=max(max_best_error,error);assert error<1e-9;values.append(gap)
                for c in cases:
                    if c["final_dofs"]!=r:continue
                    if field=="joint":actual=next(float(t["actual_gap"]) for t in rows(RUN/f"metrics/{c['case_id']}_field_clusters.csv") if int(t["cluster_id"])==cid)
                    else:actual=next(float(t["individual_field_gap"]) for t in rows(RUN/f"metrics/{c['case_id']}_individual_fields.csv") if t["field"]==field and int(t["cluster_id"])==cid)
                    assert gap<=actual+1e-9
            key="maximum_best_field_gap" if field=="joint" else f"maximum_best_{field}_gap"
            for c in cases:
                if c["final_dofs"]==r:assert abs(max(values)-c[key])<1e-9
    for source,target in (("cases.csv","all_cases.csv"),("representation_bounds.csv","representation_bounds.csv"),
                          ("prefix_checks.csv","prefix_checks.csv"),("regression.csv","regression.csv"),("reference_test_comparison.csv","reference_test_comparison.csv")):
        assert (RUN/"metrics"/source).read_bytes()==(OUT/target).read_bytes()
    paired=rows(OUT/"paired_changes.csv");assert len(paired)==45
    for row in paired:
        a,b_=(next(c for c in cases if c["case_id"]==f"r{r}_{row['method']}")[row["metric"]] for r in (576,609))
        assert float(row["value_576"])==a and float(row["value_609"])==b_ and float(row["change"])==b_-a
    assert timing_count==30 and len(rows(OUT/"construction_timings.csv"))==30
    for key,pred in (("two_field_success_cases",lambda c:c["meets_two_field_accuracy"]),
                     ("local_two_field_success_cases",lambda c:c["method"] in METHODS[1:4] and c["meets_two_field_accuracy"]),
                     ("cost_potential_cases",lambda c:c["cost_potential_vs_exact"])):
        assert [c["case_id"] for c in cases if pred(c)]==s[key]
    pp=read(OUT/"postprocess_provenance.json");assert pp["script_sha256"]==sha(ROOT/pp["script"])
    assert pp["source_run_manifest_sha256"]==sha(RUN/"output_manifest.json")
    docs=list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs+=[ROOT/p for p in ("AGENTS.md","README.md","research/README.md","research/01_research_plan.md","research/02_theory_ledger.md","research/CHANGELOG.md","research/26_u1_enriched_local_tests.md")]
    links=0
    for p in docs:
        text=p.read_text();assert text.count("$$")%2==0 and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",text),p
        for link in re.findall(r"\]\(([^\s)]+)\)",text):
            if link.startswith(("http:","https:","#","mailto:")):continue
            target=(p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json",OUT/"manifest.sha256"):continue
            assert target.exists(),(p,link);links+=1
    assert visual_reviewed,"Inspect both figures before passing --visual-reviewed."
    result.update(passed=True,historical_runs_preserved=119,completed_runs=120,manifest_entries_verified=entries,
                  local_seal_files_verified=len(local_seal["files"]),all_prediction_seal_files_verified=len(all_seal["files"]),
                  local_before_global_and_reference_verified=True,scored_cases=10,field_pairs_checked=audit.pairs,
                  field_errors=audit.errors,operator_errors=extra,maximum_patch_structure_error=max_structure,
                  coarse_prolongation_checks=coarse_checks,maximum_best_gap_error=max_best_error,best_gap_rows_verified=18,
                  same_operator_prefix_checks=5,timing_repetitions_verified=30,paired_metric_changes_verified=45,
                  documents_checked=len(docs),links_checked=links,visual_review="Both PNGs inspected: ten cases, separate two-field metrics, log-axis label and complete cost comparison.")
    (OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    paths=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.sha256")
    (OUT/"manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--visual-reviewed",action="store_true");main(parser.parse_args().visual_reviewed)
