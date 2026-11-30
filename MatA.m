function A = MatA(T,Ei,Eb,Vp,Gpn,family,basis_type)
% by Wang Chao on Jan 8 2024
% This function gives the matrix of A, 
% where A_{ij}=(curlcurl phi_j,curlcurl phi_i)_{N-I}.
% Here phi is the basis function space X_h\subset H(curl^2).

N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);
N_Vp = size(Vp,1);

if family == 1
    total_dof = N_Vp+2*(N_Eb+N_Ei);
    local_dof = 9;
elseif family == 2
    if basis_type == 2
        total_dof = N_Vp+3*(N_Eb+N_Ei)+N_ele;
        local_dof = 13;
    elseif basis_type == 3
        total_dof = N_Vp+5*(N_Eb+N_Ei)+3*N_ele;
        local_dof = 21;
    end
elseif family == 3
    total_dof = N_Vp+(N_Eb+N_Ei);
    local_dof = 6;
end

A = sparse(total_dof,total_dof);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

for n = 1:N_ele
    % vertices: store the coordinates of all the grid points of the partition
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tri, Gpoint_local_tri ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);
    
    A_loc = MatrNminI_loc(T(n,:), vertices, Gweight_local_tri, Gpoint_local_tri, 2, 2, local_dof, family, basis_type);
    
    GI = find_GlobNum_curl2(T, Ei, Eb, Vp, n, family, basis_type);
    
    A(GI',GI) = A(GI',GI)+A_loc;
    
end

