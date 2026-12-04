"""Independent physical checks shared by new U1 archive audits.

Reads saved eigenpairs; never solves for or filters candidate eigenvalues.
"""
import csv
from pathlib import Path
import numpy as np
import scipy.linalg as la


def npz(path):
    with np.load(path) as f:return dict(f)


def rows(path):
    with Path(path).open() as f:return list(csv.DictReader(f))


class SavedFieldAudit:
    def __init__(self,root,run):
        self.run=Path(run)
        data=npz(root/"research/experiments/E029_neural_preflight/runs/E029-20261201-001/artifacts/neural_data.npz")
        self.ref=npz(root/"research/experiments/E042_inverse_evaluation/runs/E042-20261201-001/artifacts/full_reference_fields.npz")
        self.mat=npz(root/"research/experiments/E048_local_test_spaces/runs/E048-20261204-001/artifacts/coordinate_system.npz")
        self.K,self.M,self.D=data["K"],data["M"],data["D"];self.G=self.K+self.M
        self.i,self.b=data["interior"],data["boundary"];n=len(self.G);ni,nb=len(self.i),len(self.b)
        J1=np.zeros((n,2*ni+nb));J0=np.zeros_like(J1)
        J1[self.i,np.arange(ni)]=1;J0[self.i,ni+np.arange(ni)]=1
        J1[self.b,2*ni+np.arange(nb)]=1;J0[self.b,2*ni+np.arange(nb)]=1
        Gc=J1.T@self.G@J1+J0.T@self.G@J0;self.Rc=la.cholesky(Gc);self.RH=la.cholesky(self.G)
        C1,C0=(self.mat[k] for k in ("C1","C0"));C=np.vstack((C1[self.i],C0[self.i],C1[self.b]))
        assert la.norm(C.T@Gc@C-np.eye(866))<1e-9
        assert la.norm(self.mat["A"]-(2*C1.T@self.K@C1-C0.T@self.K@C0))/la.norm(self.mat["A"])<1e-12
        assert la.norm(self.mat["B"]-(16*C1.T@self.M@C1-C0.T@self.M@C0))/la.norm(self.mat["B"])<1e-12
        self.errors={k:0. for k in ("projected","reconstruction","joint_gap","individual_gap","phase","dual")}
        self.pairs=0

    def check(self,key,value,tolerance):
        self.errors[key]=max(self.errors[key],float(value));assert value<tolerance,(key,value)

    def audit(self,case,P):
        name=case["case_id"];saved=npz(self.run/f"artifacts/{name}.npz")
        eta,pred,coords=(saved[k] for k in ("target_eigenvalues","target_fields","target_coordinates"))
        vals=saved["all_eigenvalues"]
        inside=np.isfinite(vals)&(vals.real>1.2)&(vals.real<2.4)&(vals.imag>-.6)&(vals.imag<.6)
        assert len(vals)==576 and int(inside.sum())==len(eta)==case["root_count"]
        assert la.norm(np.sqrt(eta.astype(complex))-saved["target_k"])<1e-10
        matching=rows(self.run/f"metrics/{name}_root_matching.csv")
        mapping={int(t["reference_index"]):int(t["predicted_index"]) for t in matching}
        assert len(set(mapping.values()))==len(mapping)==case["matched_count"]
        assert len(eta)-len(mapping)==case["extra_prediction_count"] and 5-len(mapping)==case["missed_reference_count"]
        for row in matching:
            a,j=int(row["reference_index"]),int(row["predicted_index"]);refval=self.ref["target_eigenvalues"][a]
            error=abs(eta[j]-refval)/abs(refval);assert error<=.1 and abs(error-float(row["relative_eta_error"]))<1e-10
            kerror=abs(np.sqrt(complex(eta[j]))-np.sqrt(complex(refval)))/abs(np.sqrt(complex(refval)))
            assert abs(kerror-float(row["relative_k_error"]))<1e-10
        if matching:assert abs(max(float(t["relative_eta_error"]) for t in matching)-case["max_matched_relative_eta_error"])<1e-10
        assert sum(float(t["relative_eta_error"])<=.001 for t in matching)==case["strict_1e_minus_3_count"]
        C1,C0,Q,A,B=(self.mat[k] for k in ("C1","C0","Q","A","B"))
        reconstructed=np.stack((C1@coords,C0@coords),axis=1).transpose(2,1,0)
        self.check("reconstruction",la.norm(reconstructed-pred)/max(la.norm(pred),1.),1e-10)
        assert la.norm(Q@(Q.T@coords)-coords)/max(la.norm(coords),1.)<1e-10
        rs=rows(self.run/f"metrics/{name}_residuals.csv")
        K,M,D,G,i,b=self.K,self.M,self.D,self.G,self.i,self.b
        for j,(e,(u,v)) in enumerate(zip(eta,pred)):
            assert abs(np.vdot(u,M@u).real+np.vdot(v,M@v).real-1)<1e-10
            assert la.norm(u[b]-v[b])<1e-9 and max(la.norm(D.T@M@t) for t in (u,v))<1e-9
            r1,r0=2*K@u-16*e*(M@u),K@v-e*(M@v);full=np.r_[r1[i],-r0[i],(r1-r0)[b]]
            scale=np.sqrt(np.vdot(u,G@u).real+np.vdot(v,G@v).real)
            dual=la.norm(la.solve_triangular(self.Rc.T,full,lower=True))/scale
            self.check("dual",abs(dual-float(rs[j]["full_dual_residual"])),1e-9)
            res=P.conj().T@((A-e*B)@coords[:,j]);self.check("projected",la.norm(res)/max(la.norm(A-e*B)*la.norm(coords[:,j]),1.),1e-10)
            self.pairs+=1
        assert abs(max(float(t["full_dual_residual"]) for t in rs)-case["maximum_full_dual_residual"])<1e-10
        joint={int(t["cluster_id"]):t for t in rows(self.run/f"metrics/{name}_field_clusters.csv")}
        ind={(int(t["cluster_id"]),t["field"]):t for t in rows(self.run/f"metrics/{name}_individual_fields.csv")}
        RH=self.RH
        for cid,indices in enumerate(([0],[1,2],[3,4])):
            valid=all(k in mapping for k in indices);assert (joint[cid]["valid"]=="True")==valid
            if not valid:continue
            xr,yr=self.ref["target_fields"][indices],pred[[mapping[t] for t in indices]]
            aa,bb=[la.qr(np.vstack((RH@x[:,0,:].T,RH@x[:,1,:].T)),mode="economic")[0] for x in (xr,yr)]
            gap=np.sqrt(max(0.,1-la.svdvals(bb.conj().T@aa)[-1]**2));self.check("joint_gap",abs(gap-float(joint[cid]["actual_gap"])),1e-7)
            for j,f in ((0,"E1"),(1,"E0")):
                aa,bb=[la.qr(RH@x[:,j,:].T,mode="economic")[0] for x in (xr,yr)]
                gap=np.sqrt(max(0.,1-la.svdvals(bb.conj().T@aa)[-1]**2));self.check("individual_gap",abs(gap-float(ind[cid,f]["individual_field_gap"])),1e-7)
            if len(indices)==1:
                aa,bb=xr[0].copy(),yr[0];aa/=np.sqrt(sum(np.vdot(t,M@t).real for t in aa))
                an=sum(np.vdot(t,G@t).real for t in aa);bn=sum(np.vdot(t,G@t).real for t in bb)
                cross=sum(np.vdot(b_,G@a_) for a_,b_ in zip(aa,bb));phase=np.sqrt(max(0.,an+bn-2*abs(cross))/an)
                self.check("phase",abs(phase-float(ind[cid,"E1"]["single_root_common_phase_error"])),1e-7)
        if all(t["valid"]=="True" for t in joint.values()):assert abs(max(float(t["actual_gap"]) for t in joint.values())-case["maximum_field_gap"])<1e-10
        else:assert case["maximum_field_gap"] is None
        meets=case["matched_count"]==5 and case["extra_prediction_count"]==0 and case["max_matched_relative_eta_error"]<=.001 and case["maximum_field_gap"] is not None and case["maximum_field_gap"]<=.01
        assert meets==case["meets_accuracy"]
