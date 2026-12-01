function A = MatA(T,Fb,Fi,Edge,Vp,Gpn,family)
% Chao Wang Dec 4 2024
% This funcditon gives the matrix A
% each element in the matris has the following form:
% a_ij = int_T (curlcurl phi_j, curlcurl phi_i)_{N-I}
% where phi_j is the trial basis function in H(curl2) and phi_i is the test
% basis function in H(curl2)

% numbers of boundary face, inner face and edge
N_Vp = size(Vp,1);
N_Fb = size(Fb,1);
N_Fi = size(Fi,1);
N_Edge = size(Edge,1);
N_ele = size(T,1);

if family == 1
    % local_dof = 315;
    total_dof = 26*N_Vp+20*N_Edge+17*(N_Fb+N_Fi)+23*N_ele;
elseif family == 2
    % local_dof = 18;
    total_dof = N_Vp + N_Edge + N_Fb+N_Fi + N_ele; % please modify
end

A = sparse(total_dof,total_dof);

% Guass quadrature's points and weights on the refenrece tegrahedron and reference interval.
[Gweight_ref_tetra,Gpoint_ref_tetra] = Gauss_ref_tetra(Gpn);    

for n = 1:N_ele
    
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tetra, Gpoint_local_tetra ] = Gauss_local_tetra(Gweight_ref_tetra,Gpoint_ref_tetra,vertices);
    
    t = getTengentEdge(vertices,T(n,:),Edge);

    [M,N] = perpendicularEdge(vertices,T(n,:),Edge);

    A_loc = Matr_locNminI_curl2(vertices, t, M, N,Gweight_local_tetra, Gpoint_local_tetra, 2, 2, family);
    
    GI = find_GlobNum_curl2(T, Vp, Edge, Fb, Fi, n);
    
    A(GI',GI) = A(GI',GI) + A_loc;
    
end
