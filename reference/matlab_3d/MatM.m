function A = MatM(T,Fb,Fi,Edge,Vp,Gpn,familycurl2, familyEdge)
% Chao Wang Dec 5 2024
% This funcditon gives the curl-curl matrix
% each element in the matris has the following form:
% a_ij = int_T (curlcurl phi_i, curlcurl phi_j)
% where phi_j is the trial basis function and phi_i is the test basis function

% numbers of boundary face, inner face and edge
N_Vp = size(Vp,1);
N_Fb = size(Fb,1);
N_Fi = size(Fi,1);
N_Edge = size(Edge,1);
N_ele = size(T,1);

if familycurl2 == 1
    % local_dof_curl2 = 315;
    total_dof_curl2 = 26*N_Vp+20*N_Edge+17*(N_Fb+N_Fi)+23*N_ele;
elseif familycurl2 == 2
    % local_dof_curl2 = 18;
    total_dof_curl2 = N_Vp + N_Edge + N_Fb+N_Fi + N_ele; % please modify
end

if familyEdge == 1
    % local_dof_edge = 6;
    total_dof_edge = N_Edge;
elseif familyEdge == 2
    % local_dof_edge = 20;
    total_dof_edge = 2*(N_Fb + N_Fi + N_Edge);
end

A = sparse(total_dof_edge,total_dof_curl2);

% Guass quadrature's points and weights on the refenrece tegrahedron and reference interval.
[Gweight_ref_tetra,Gpoint_ref_tetra] = Gauss_ref_tetra(Gpn);    

for n = 1:N_ele
    
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tetra, Gpoint_local_tetra ] = Gauss_local_tetra(Gweight_ref_tetra,Gpoint_ref_tetra,vertices);
    
    t = getTengentEdge(vertices,T(n,:),Edge);

    [M,N] = perpendicularEdge(vertices,T(n,:),Edge);
    % parameters
    [t1, t2, t3, t4] = getCoefficient(vertices); % compute a b c d for four basic functions
    TT = [t1, t2, t3, t4];

    A_loc = Matr_locMix_NminI(TT, vertices, t, M, N,Gweight_local_tetra, Gpoint_local_tetra, 0, 0, familycurl2, familyEdge);
    
    GI_curl2 = find_GlobNum_curl2(T, Vp, Edge, Fb, Fi, n);
    GI_edge = find_GlobNum_Edge(T, Edge, Fb, Fi, n,familyEdge);
    
    A(GI_edge',GI_curl2) = A(GI_edge',GI_curl2) + A_loc;
    
end
