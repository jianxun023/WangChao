function A = LagrMatu(T,TC, Ei,Eb,Vp,Gpn,family,basis_type,basis_typeH1)
% by Chao Wang Nov 15 2024
% This funcditon gives the lagrange matrix (u,grad s)
% each element in the matris has the following form:
% a_ij = int_T (phi_j, grad p_i)
% where phi is the trial basis function in X_h\subset H(curl^2) and p is
% the test basis function in P_h\subset H^1

N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);
N_Vp = size(Vp,1);

if family == 1
    total_dofHCurl2 = N_Vp+2*(N_Eb+N_Ei);
    local_dofHcurl2 = 9;
elseif family == 2
    if basis_type == 2
        total_dofHCurl2 = N_Vp+3*(N_Eb+N_Ei)+N_ele;
        local_dofHcurl2 = 13;
    elseif basis_type == 3
        total_dofHCurl2 = N_Vp+5*(N_Eb+N_Ei)+3*N_ele;
        local_dofHcurl2 = 21;
    end
elseif family == 3
    total_dofHCurl2 = N_Vp+(N_Eb+N_Ei);
    local_dofHcurl2 =6;
end

if basis_typeH1==1
    total_dofH1=N_Vp;
    local_dofH1 = 3;
elseif basis_typeH1==2
    total_dofH1=N_Vp+(N_Ei+N_Eb);
    local_dofH1=6;
end

A = sparse(total_dofH1,total_dofHCurl2);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

for n = 1:N_ele
    % vertices: store the coordinates of all the grid points of the partition
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tri, Gpoint_local_tri ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);
    
    Lagr_loc = Matr_locSPu(T(n,:), vertices, Gweight_local_tri, Gpoint_local_tri, 0, 1, local_dofHcurl2, local_dofH1, family, basis_type,basis_typeH1);
    
    GI_curlcurl = find_GlobNum_curl2(T, Ei, Eb, Vp, n, family, basis_type);
    GI_H1 = find_GlobNumH1(T, TC, n, basis_typeH1);
    
    A(GI_H1,GI_curlcurl) = A(GI_H1,GI_curlcurl)+Lagr_loc;
    
end