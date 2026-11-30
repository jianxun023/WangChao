function C = MatC(T,Ei,Eb,Vp,Gpn)
% by Wang Chao on Jan 9
% This function gives the matrix of C,
% where C_{ij} = (curl psi_j, curl psi_j).
% Here psi is th basis function in Y_h\subset H(curl).

N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);

total_dof = N_Eb+N_Ei;
local_dof = 3;

C = sparse(total_dof,total_dof);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

for n = 1:N_ele
    % vertices: store the coordinates of all the grid points of the partition
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tri, Gpoint_local_tri ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);
    
    C_loc = Matr_loc_edge(T(n,:), vertices, Gweight_local_tri, Gpoint_local_tri, 1, 1, local_dof); 
    
    GI = find_GlobNum_edge(T, Ei, Eb, n);   
    
    C(GI',GI) = C(GI',GI)+C_loc;
    
end