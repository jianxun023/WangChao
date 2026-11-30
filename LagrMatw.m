function A = LagrMatw(T,TC,Ei,Eb,Vp,Gpn,basis_typeH1)
% Last modified: Chao Wang NOv 15 2024
% This funcditon gives the lagrange matrix (u,grad r)
% each element in the matris has the following form:
% a_ij = int_T (psi_j, grad q_i)
% where phi is the trial basis function in X_h\subset H(curl) and q is
% the test basis function in Q_h\subset H^1

N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);
N_Vp = size(Vp,1);

total_dof_edge = N_Eb+N_Ei;
local_dof_edge = 3;

if basis_typeH1==1
    total_dofH1=N_Vp;
    local_dofH1 = 3;
elseif basis_typeH1==2
    total_dofH1=N_Vp+(N_Ei+N_Eb);
    local_dofH1=6;
end

A = sparse(total_dofH1,total_dof_edge);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

for n = 1:N_ele
    % vertices: store the coordinates of all the grid points of the partition
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tri, Gpoint_local_tri ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);
    
    Lagr_loc = Matr_locSPw(T(n,:), vertices, Gweight_local_tri, Gpoint_local_tri, 0, 1, local_dof_edge, local_dofH1, basis_typeH1);
    
    GI = find_GlobNum_edge(T, Ei, Eb, n); 
    GI_H1 = find_GlobNumH1(T, TC, n, basis_typeH1);
    
    A(GI_H1,GI) = A(GI_H1,GI)+Lagr_loc;
    
end