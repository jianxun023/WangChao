function S3 = MatS3(T,Ei,Eb,Vp,Gpn,family,basis_type)
% by Wang Chao on Jan 9 2024
% This function gives the matrix S3, 
% where S3_{ij}=(curl psi_j, curl phi_i).
% Here phi is the basis function space X_h\subset H(curl^2) and psi is th basis function in Y_h\subset H(curl).

N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);
N_Vp = size(Vp,1);

if family == 1
    total_dof_curl2 = N_Vp+2*(N_Eb+N_Ei);
    local_dof_curl2 = 9;
elseif family == 2
    if basis_type == 2
        total_dof_curl2 = N_Vp+3*(N_Eb+N_Ei)+N_ele;
        local_dof_curl2 = 13;
    elseif basis_type == 3
        total_dof_curl2 = N_Vp+5*(N_Eb+N_Ei)+3*N_ele;
        local_dof_curl2 = 21;
    end
elseif family == 3
    total_dof_curl2 = N_Vp+(N_Eb+N_Ei);
    local_dof_curl2 =6;
end

total_dof_edge = N_Eb+N_Ei;
local_dof_edge = 3;

S3 = sparse(total_dof_curl2,total_dof_edge);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

for n = 1:N_ele
    % vertices: store the coordinates of all the grid points of the partition
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tri, Gpoint_local_tri ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);
    
    S3_loc = MatrMix_loc(T(n,:), vertices, Gweight_local_tri, Gpoint_local_tri, 1, 1, local_dof_curl2, local_dof_edge, family, basis_type); 
    
    GI_curl2 = find_GlobNum_curl2(T, Ei, Eb, Vp, n, family, basis_type);
    GI_edge = find_GlobNum_edge(T, Ei, Eb, n);
    
    S3(GI_curl2',GI_edge) = S3(GI_curl2',GI_edge)+S3_loc;
    
end

