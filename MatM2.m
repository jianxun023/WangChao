function M2 = MatM2(T,Ei,Eb,Vp,Gpn)
% by Wang Chao on Jan 9
% This function gives the matrix of C,
% where C_{ij} = (curl psi_j, curl psi_j).
N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);

total_dof = N_Eb+N_Ei;
local_dof = 3;

M2 = sparse(total_dof,total_dof);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

for n = 1:N_ele
    % vertices: store the coordinates of all the grid points of the partition
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tri, Gpoint_local_tri ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);
    
    M2_loc = Matr_loc_edge(T(n,:), vertices, Gweight_local_tri, Gpoint_local_tri, 0, 0, local_dof); 
    
    GI = find_GlobNum_edge(T, Ei, Eb, n);   
    
    M2(GI',GI) = M2(GI',GI)+M2_loc;
    
end