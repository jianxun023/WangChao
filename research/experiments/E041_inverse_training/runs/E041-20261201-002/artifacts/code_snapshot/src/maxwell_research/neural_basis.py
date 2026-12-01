"""Real coordinate neural bases, edge integration, and fixed-mesh evaluation."""
from pathlib import Path
import math
import numpy as np
import scipy.linalg as la
import torch
from torch import nn
from .nedelec import assemble,load_mesh,whitened

TEACHER_REL="research/experiments/E020_source_reduction/runs/E020-20261201-002/artifacts/pod_training.npz"


class Aggregation(nn.Module):
    def __init__(self, din, dout, family):
        super().__init__()
        self.family=family
        self.linear=nn.Linear(din,dout)
        self.extra=nn.Linear(din,dout,bias=False) if family!="mlp" else None
        nn.init.xavier_uniform_(self.linear.weight)
        nn.init.zeros_(self.linear.bias)
        if self.extra is not None:
            nn.init.zeros_(self.extra.weight)

    def forward(self,x):
        z=self.linear(x)
        if self.extra is not None:
            feature=x.square() if self.family=="quadratic" else torch.sin(math.pi*x)
            z=z+self.extra(feature)
        return torch.tanh(z)


class SpatialBasis(nn.Module):
    def __init__(self,family,width,p=128):
        super().__init__()
        self.family,self.width,self.p=family,width,p
        self.layer1=Aggregation(3,width,family)
        self.layer2=Aggregation(width,width,family)
        self.output=nn.Linear(width,3*p)
        nn.init.normal_(self.output.weight,std=.02)
        nn.init.zeros_(self.output.bias)

    def forward(self,x):
        return self.output(self.layer2(self.layer1(2*x-1)))


def prepare_data(root,p=128):
    root=Path(root)
    s=assemble(*load_mesh(root/"reference/matlab_3d",2))
    K,M,B=s.K.toarray(),s.M.toarray(),s.B.toarray()
    G=K+M+B
    R=la.cholesky(G,lower=False)
    Rb=la.cholesky(s.Hb,lower=False)
    J=np.eye(len(s.edges))[:,s.boundary_edges]
    Ei=np.eye(len(s.edges))[:,s.interior_edges]
    vertices=np.setdiff1d(np.arange(len(s.points)),s.boundary_vertices)
    D=s.D[:,vertices].toarray()
    Q=np.eye(len(s.edges))-D@la.solve(D.T@M@D,D.T@M,assume_a="pos")
    QE=Q@Ei
    A=R@QE
    Ua,sa,Va=la.svd(A,full_matrices=False)
    rank=int(np.sum(sa>sa[0]*1e-12))
    assert rank==289
    with np.load(root/TEACHER_REL) as f:
        teacher=np.asarray(f["internal_basis"][:,:p],dtype=float)
    compressed=sa[:rank,None]*Va[:rank]
    target=Ua[:,:rank].T@R@teacher
    edges=s.edges[s.interior_edges]
    return dict(K=K,M=M,B=B,G=G,R=R,Rb=Rb,J=J,H=s.Hb,
                load=s.load,Pb=Q@J,QE=QE,D=D,
                boundary=s.boundary_edges,interior=s.interior_edges,
                compressed_map=compressed,target=target,teacher=teacher,
                edge_start=s.points[edges[:,0]],
                edge_vector=s.points[edges[:,1]]-s.points[edges[:,0]])


def edge_tensors(data,order=4,reverse=False):
    nodes,weights=np.polynomial.legendre.leggauss(order)
    nodes=(nodes+1)/2;weights=weights/2
    start=data["edge_start"];direction=data["edge_vector"]
    if reverse:
        start=start+direction
        direction=-direction
    points=start[:,None,:]+direction[:,None,:]*nodes[None,:,None]
    return (torch.as_tensor(points.reshape(-1,3),dtype=torch.float64),
            torch.as_tensor(direction,dtype=torch.float64),
            torch.as_tensor(weights,dtype=torch.float64))


def edge_values(model,tensors):
    points,directions,weights=tensors
    values=model(points).reshape(len(directions),len(weights),3,model.p)
    return torch.einsum("eqdj,ed,q->ej",values,directions,weights)


def fitting_loss(model,tensors,mapping,target):
    F=edge_values(model,tensors)
    return (mapping@F-target[:,:model.p]).square().sum()/model.p


def physical_basis(Y,data,tolerance=1e-10):
    U,singular,_=la.svd(data["R"]@Y,full_matrices=False)
    if singular[0]==0:
        rank=0
    else:
        rank=int(np.sum(singular>singular[0]*tolerance))
    internal=la.solve_triangular(data["R"],U[:,:rank])
    raw=np.column_stack((data["Pb"],internal))
    white,_=la.qr(data["R"]@raw,mode="economic")
    P=la.solve_triangular(data["R"],white)
    return P,internal,singular,rank


def evaluate_sources(P,data,etas):
    K,M,B,G,R,Rb=data["K"],data["M"],data["B"],data["G"],data["R"],data["Rb"]
    boundary=data["boundary"]
    Rbi=la.solve_triangular(Rb,np.eye(len(Rb)))
    rows=[]
    for er,ei in etas:
        eta=complex(er,ei)
        full=[];reduced=[];rel=[];absolute=[];br=[];bh=[];bounds=[]
        for j in (0,1):
            L=(K-eta*M-1j*B) if j==0 else (2*K-16*eta*M-1j*B)
            S=la.solve(L,data["load"])
            Lr=P.T@L@P
            Sr=P@la.solve(Lr,P.T@data["load"])
            full.append(S);reduced.append(Sr)
            error=float(la.svdvals(R@(S-Sr)@Rbi)[0])
            rel.append(error/float(la.svdvals(R@S@Rbi)[0]))
            absolute.append(error)
            br.append(float(la.svdvals(Lr)[-1]))
            beta=float(la.svdvals(whitened(L,G))[-1]);bh.append(beta)
            residual=la.solve_triangular(R.T,(data["load"]-L@Sr)@Rbi,lower=True)
            bounds.append(float(la.svdvals(residual)[0]/beta))
        T=Rb@(full[1]-full[0])[boundary]@Rbi
        Tr=Rb@(reduced[1]-reduced[0])[boundary]@Rbi
        E=Tr-T
        rows.append({
            "eta_real":er,"eta_imag":ei,"dimension":P.shape[1],
            "max_relative_source_error_X":max(rel),
            "source_0_relative_error":rel[0],"source_1_relative_error":rel[1],
            "rho_point":float(la.svdvals(la.solve(T,E))[0]),
            "boundary_operator_error":float(la.svdvals(E)[0]),
            "reciprocity_defect":float(la.norm(Tr-Tr.T)/la.norm(Tr)),
            "minimum_beta_reduced":min(br),"minimum_beta_full":min(bh),
            "residual_bounds_cover":all(e<=bound*(1+1e-8)+1e-10 for e,bound in zip(absolute,bounds)),
            "source_0_absolute_error":absolute[0],"source_1_absolute_error":absolute[1],
            "source_0_residual_bound":bounds[0],"source_1_residual_bound":bounds[1]})
    return rows


def reduced_transmission_pencil(internal,data):
    V=np.column_stack((internal,data["Pb"]))
    p=internal.shape[1]
    Kr=V.T@data["K"]@V
    Mr=V.T@data["M"]@V
    def block(X,a,c):
        ii,ib=X[:p,:p],X[:p,p:]
        bi,bb=X[p:,:p],X[p:,p:]
        return np.block([[a*ii,np.zeros_like(ii),a*ib],
                         [np.zeros_like(ii),-c*ii,-c*ib],
                         [a*bi,-c*bi,(a-c)*bb]])
    return block(Kr,2.,1.),block(Mr,16.,1.)
