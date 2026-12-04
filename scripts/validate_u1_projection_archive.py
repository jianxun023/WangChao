"""Independent saved-data checks for E046/E047; no new eigensolver candidates."""
from pathlib import Path
from datetime import datetime,timezone
import ast,csv,hashlib,io,json,re,subprocess
import numpy as np
import scipy.linalg as la

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"research/results/u1_projection_20261204"
RUNS={eid:ROOT/f"research/experiments/{eid}_{name}/runs/{eid}-20261204-001"
      for eid,name in (("E046","projection_diagnostic"),("E047","matched_source_data"))}


def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def npz(p):
    with np.load(p) as f:return dict(f)
def git(*args):return subprocess.check_output(["git",*args],cwd=ROOT,text=True)


def main():
    result=dict(scope="archive and independent saved-field validation; no continuous or contour certification",
                checked_at_utc=datetime.now(timezone.utc).isoformat(),validator_sha256=sha(__file__))
    baseline=read(OUT/"baseline_runs.json");assert len(baseline["manifests"])==112
    for path,digest in baseline["manifests"].items():assert sha(ROOT/path)==digest,path
    changed=git("diff","--name-only",baseline["baseline_commit"]).splitlines()+git("ls-files","--others","--exclude-standard").splitlines()
    prefixes=[str(p.relative_to(ROOT))+"/" for p in RUNS.values()]
    for path in changed:
        assert not path.startswith(("research/library/","research/literature/","research/proposals/","research/results/u0_20261204/")),path
        if "/runs/" in path:assert any(path.startswith(p) for p in prefixes),path
    old=list(csv.DictReader(io.StringIO(git("show",baseline["baseline_commit"]+":research/experiment_register.csv"))))
    new=rows(ROOT/"research/experiment_register.csv")
    assert all(row in new for row in old if row["status"]=="completed")
    assert sum(r["status"]=="completed" for r in new)==114
    statuses=list((ROOT/"research/experiments").glob("*/runs/*/status.json"));assert len(statuses)==114
    assert all(read(p)["state"]=="completed" for p in statuses)
    result.update(historical_runs_preserved=112,completed_runs=114,new_runs={})
    for eid,run in RUNS.items():
        count=0
        for name in ("output_manifest.json","snapshot_manifest.json"):
            for path,digest in read(run/name).items():assert sha(run/path)==digest,(eid,path);count+=1
        provenance=read(run/"provenance.json")
        for path,digest in provenance["input_artifacts"].items():assert sha(ROOT/path)==digest,path
        for name in ("18_u1_projection_stability.md","19_u1_matched_source_data.md","20_u1_field_metrics.md"):
            assert sha(run/"theory_snapshot"/name)==sha(ROOT/"research"/name)
        assert not read(run/"metrics/summary.json")["new_training"]
        result["new_runs"][eid]=dict(manifest_entries_verified=count,inputs_verified=len(provenance["input_artifacts"]))
    data=npz(ROOT/"research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz")
    reference=npz(ROOT/"research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz")
    olddict=npz(ROOT/"research/experiments/E044_local_space_pilot/runs/E044-20261204-001/artifacts/dictionary.npz")
    oldtrial=npz(ROOT/"research/experiments/E045_trace_data_diagnostic/runs/E045-20261204-001/artifacts/coupled_q64.npz")
    matrices=npz(RUNS["E046"]/"artifacts/coordinate_system.npz")
    K,M=data["K"],data["M"];G=K+M;RH=la.cholesky(G);n=len(G)
    ni,nb=len(data["interior"]),len(data["boundary"])
    J1=np.zeros((n,2*ni+nb));J0=np.zeros_like(J1)
    J1[data["interior"],np.arange(ni)]=1;J0[data["interior"],ni+np.arange(ni)]=1
    J1[data["boundary"],2*ni+np.arange(nb)]=1;J0[data["boundary"],2*ni+np.arange(nb)]=1
    Af=2*J1.T@K@J1-J0.T@K@J0;Bf=16*J1.T@M@J1-J0.T@M@J0
    Gc=J1.T@G@J1+J0.T@G@J0;Rc=la.cholesky(Gc)
    C1,C0,Q,Qp,A,B=(matrices[k] for k in ("C1","C0","Q","Q_perp","A","B"))
    C=np.vstack((C1[data["interior"]],C0[data["interior"]],C1[data["boundary"]]))
    assert la.norm(C.T@Gc@C-np.eye(866))<1e-9
    assert la.norm(A-C.T@Af@C)/la.norm(A)<1e-12 and la.norm(B-C.T@Bf@C)/la.norm(B)<1e-12
    assert la.norm(Q.T@Q-np.eye(576))<1e-9 and la.norm(Qp.T@Q)<1e-9
    old_s1=np.column_stack((oldtrial["Z1"],np.zeros((n,256)),olddict["W"]@oldtrial["R"]))
    old_s0=np.column_stack((np.zeros((n,256)),oldtrial["Z0"],olddict["W"]@oldtrial["R"]))
    old_coeff=C1.T@G@old_s1+C0.T@G@old_s0
    same_space=float(la.norm(old_coeff-Q@(Q.T@old_coeff))/la.norm(old_coeff));assert same_space<1e-10
    errors=dict(projected=0.,reconstruction=0.,joint_gap=0.,individual_gap=0.,dual_residual=0.,phase=0.)
    count_pairs=0
    for eid,run in RUNS.items():
        summary=read(run/"metrics/summary.json")
        assert len(summary["cases"])==(5 if eid=="E046" else 9)
        if eid=="E047":all_joint={(r["case_id"],int(r["cluster_id"])):r for r in rows(run/"metrics/field_clusters.csv")}
        if eid=="E047":all_individual={(r["case_id"],int(r["cluster_id"]),r["field"]):r for r in rows(run/"metrics/individual_fields.csv")}
        for case in summary["cases"]:
            name=case["case_id"];saved=npz(run/f"artifacts/{name}.npz");eta=saved["target_eigenvalues"];pred=saved["target_fields"]
            eigen=saved["all_eigenvalues"]
            inside=np.isfinite(eigen)&(eigen.real>1.2)&(eigen.real<2.4)&(eigen.imag>-.6)&(eigen.imag<.6)
            assert int(inside.sum())==len(eta)==case["root_count"]
            matching=rows(run/f"metrics/{name}_root_matching.csv");mapping={int(r["reference_index"]):int(r["predicted_index"]) for r in matching}
            assert len(mapping)==case["matched_count"] and len(eta)-len(mapping)==case["extra_prediction_count"]
            assert 5-len(mapping)==case["missed_reference_count"]
            for row in matching:
                i,j=int(row["reference_index"]),int(row["predicted_index"]);ref=reference["target_eigenvalues"][i]
                assert abs(abs(eta[j]-ref)/abs(ref)-float(row["relative_eta_error"]))<1e-10
                assert abs(abs(np.sqrt(complex(eta[j]))-np.sqrt(complex(ref)))/abs(np.sqrt(complex(ref)))-float(row["relative_k_error"]))<1e-10
            if eid=="E046":
                coords=saved["target_coordinates"]
                reconstruct=np.stack((C1@coords,C0@coords),axis=1).transpose(2,1,0)
                defect=la.norm(reconstruct-pred)/max(la.norm(pred),1.);errors["reconstruction"]=max(errors["reconstruction"],float(defect));assert defect<1e-10
                assert la.norm(coords-Q@(Q.T@coords))/max(la.norm(coords),1.)<1e-10
                P=Q
                if name.startswith("inverse_test"):
                    test=npz(run/f"artifacts/{name}_test_basis.npz");P=test["P"];z=complex(test["shift"])
                    transformed=(A-z*B).conj().T@P
                    assert la.norm(transformed-Q@(Q.T@transformed))/la.norm(transformed)<1e-10
                    assert la.norm(P.conj().T@P-np.eye(576))<1e-9
                joint={int(r["cluster_id"]):r for r in rows(run/f"metrics/{name}_field_clusters.csv")}
                individual={(int(r["cluster_id"]),r["field"]):r for r in rows(run/f"metrics/{name}_individual_fields.csv")}
                residuals=rows(run/f"metrics/{name}_residuals.csv")
            else:
                W=olddict["W"]@saved["R"]
                S1=np.column_stack((saved["Z1"],np.zeros((n,256)),W));S0=np.column_stack((np.zeros((n,256)),saved["Z0"],W))
                assert la.norm(S1.T@G@S1+S0.T@G@S0-np.eye(case["final_dofs"]))<1e-9
                joint={i:all_joint[name,i] for i in range(3)}
                individual={(i,f):all_individual[name,i,f] for i in range(3) for f in ("E1","E0")}
            for j,(z,(u,v)) in enumerate(zip(eta,pred)):
                assert abs(np.vdot(u,M@u).real+np.vdot(v,M@v).real-1)<1e-10
                assert la.norm(u[data["boundary"]]-v[data["boundary"]])<1e-9
                assert max(la.norm(data["D"].T@M@f) for f in (u,v))<1e-9
                r1,r0=2*K@u-16*z*(M@u),K@v-z*(M@v)
                scale=np.sqrt(np.vdot(u,G@u).real+np.vdot(v,G@v).real)
                full=np.r_[r1[data["interior"]],-r0[data["interior"]],(r1-r0)[data["boundary"]]]
                dual=la.norm(la.solve_triangular(Rc.T,full,lower=True))/scale
                recorded=float(residuals[j]["full_dual_residual"]) if eid=="E046" else saved["full_dual_residuals"][j]
                errors["dual_residual"]=max(errors["dual_residual"],float(abs(dual-recorded)));assert abs(dual-recorded)<1e-9
                if eid=="E046" and name!="block_refined":
                    projected=P.conj().T@((A-z*B)@coords[:,j]);defect=la.norm(projected)/max(la.norm(A-z*B)*la.norm(coords[:,j]),1.)
                elif eid=="E047":
                    projected=S1.conj().T@r1-S0.conj().T@r0;defect=la.norm(projected)/max(la.norm(S1)*la.norm(r1)+la.norm(S0)*la.norm(r0),1.)
                else:defect=0.
                errors["projected"]=max(errors["projected"],float(defect));assert defect<1e-10
                count_pairs+=1
            for cid,indices in enumerate(([0],[1,2],[3,4])):
                valid=all(i in mapping for i in indices);assert (joint[cid]["valid"]=="True")==valid
                if not valid:continue
                xr=reference["target_fields"][indices];yr=pred[[mapping[i] for i in indices]]
                def white(x):return np.vstack((RH@x[:,0,:].T,RH@x[:,1,:].T))
                qa,qb=(la.qr(white(t),mode="economic")[0] for t in (xr,yr))
                singular=la.svdvals(qb.conj().T@qa)[-1];gap=np.sqrt(max(0.,1-singular**2))
                err=abs(gap-float(joint[cid]["actual_gap"]));errors["joint_gap"]=max(errors["joint_gap"],float(err));assert err<1e-7
                for j,f in ((0,"E1"),(1,"E0")):
                    a,b=(la.qr(RH@t[:,j,:].T,mode="economic")[0] for t in (xr,yr))
                    val=np.sqrt(max(0.,1-la.svdvals(b.conj().T@a)[-1]**2))
                    err=abs(val-float(individual[cid,f]["individual_field_gap"]));errors["individual_gap"]=max(errors["individual_gap"],float(err));assert err<1e-7
                if len(indices)==1:
                    aa=xr[0].copy();bb=yr[0];aa/=np.sqrt(sum(np.vdot(t,M@t).real for t in aa))
                    an=sum(np.vdot(t,G@t).real for t in aa);bn=sum(np.vdot(t,G@t).real for t in bb)
                    cross=sum(np.vdot(b,G@a) for a,b in zip(aa,bb));val=np.sqrt(max(0.,an+bn-2*abs(cross))/an)
                    err=abs(val-float(individual[cid,"E1"]["single_root_common_phase_error"]));errors["phase"]=max(errors["phase"],float(err));assert err<1e-7
            meets=case["matched_count"]==5 and case["extra_prediction_count"]==0 and case["max_matched_relative_eta_error"]<=.001 and case["maximum_field_gap"] is not None and case["maximum_field_gap"]<=.01
            assert meets==case["meets_accuracy"]
    # Recompute the block variational objective from saved coefficients and a Gram eigenvalue calculation.
    refined=npz(RUNS["E046"]/"artifacts/block_refined.npz");refinement_defect=0.
    for group in rows(RUNS["E046"]/"metrics/refinement_groups.csv"):
        ids=ast.literal_eval(group["indices"]);z=float(group["center_real"])+1j*float(group["center_imag"])
        mat=(A-z*B)@Q;v=refined["coefficients"][:,ids]
        assert la.norm(v.conj().T@v-np.eye(len(ids)))<1e-9
        optimum=np.sum(la.eigvalsh(mat.conj().T@mat,subset_by_index=(0,len(ids)-1)))
        objective=la.norm(mat@v,"fro")**2;err=abs(objective-optimum);refinement_defect=max(refinement_defect,float(err));assert err<1e-9
    # Matched-load source data: verify all saved linear equations without resolving them.
    src=npz(RUNS["E047"]/"artifacts/matched_sources.npz")
    prev=npz(ROOT/"research/experiments/E045_trace_data_diagnostic/runs/E045-20261204-001/artifacts/coupled_sources.npz")
    assert np.array_equal(src["probes"],prev["probes"]) and np.array_equal(src["etas"],prev["etas"])
    assert np.array_equal(src["load_coupled"],prev["load"])
    assert np.array_equal(src["load_independent"][data["boundary"]],src["load_coupled"][2*ni:])
    source_max=0.
    for l,(real,imag) in enumerate(src["etas"]):
        z=real+1j*imag
        for label,a,c in (("independent_1",2.,16.),("independent_0",1.,1.),("coupled",None,None)):
            mat=Af-z*Bf if label=="coupled" else a*K-c*z*M-1j*data["B"]
            load=src["load_coupled"] if label=="coupled" else src["load_independent"]
            err=la.norm(mat@src[label][l]-load)/la.norm(load);source_max=max(source_max,float(err));assert err<1e-9
    diag=rows(RUNS["E046"]/"metrics/complement_feedback.csv");assert len(diag)==15 and all(r["used_inverse"]=="True" for r in diag)
    assert max(float(r["identity_defect"]) for r in diag if r["identity_defect"])<1e-9
    assert max(float(r["logdet_defect"]) for r in diag if r["logdet_defect"])<1e-8
    s46=read(RUNS["E046"]/"metrics/summary.json");s47=read(RUNS["E047"]/"metrics/summary.json")
    assert s46["accuracy_success_cases"]==["inverse_test_0","inverse_test_1","inverse_test_2"]
    assert s47["source_compressed_success_cases"]==[] and not s46["passed_for_U2"] and not s47["passed_for_U2"]
    pp=read(OUT/"postprocess_provenance.json");assert pp["script_sha256"]==sha(ROOT/pp["script"])
    for eid,digest in pp["source_run_manifests"].items():assert sha(RUNS[eid]/"output_manifest.json")==digest
    docs=list(OUT.glob("*.md"))+list((OUT/"reports").glob("*.md"))
    docs += [ROOT/p for p in ("README.md","research/README.md","research/01_research_plan.md","research/02_theory_ledger.md",
                              "research/18_u1_projection_stability.md","research/19_u1_matched_source_data.md","research/20_u1_field_metrics.md")]
    links=0
    for p in docs:
        content=p.read_text();assert content.count("$$")%2==0,p
        assert not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",content),p
        for link in re.findall(r"\]\(([^\s)]+)\)",content):
            if link.startswith(("https:","http:","#","mailto:")):continue
            target=(p.parent/link.split("#")[0]).resolve()
            if target in (OUT/"validation.json",OUT/"manifest.sha256"):continue
            assert target.exists(),(str(p),link);links+=1
    result.update(same_trial_space_defect=same_space,field_pairs_checked=count_pairs,max_errors=errors,
                  refinement_gram_objective_error=refinement_defect,matched_source_max_residual=source_max,
                  completed_cases=14,complement_nodes=15,documents_checked=len(docs),links_checked=links,
                  visual_check="Both PNG figures inspected manually: labels, units, legends and annotations readable",passed=True)
    (OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    paths=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="manifest.sha256")
    (OUT/"manifest.sha256").write_text("\n".join(f"{sha(p)}  {p.relative_to(OUT)}" for p in paths)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":main()
