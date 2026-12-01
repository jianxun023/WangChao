function A = MatC(T,Fb,Fi,Edge,Vp,Gpn,familyEdge)
% Chao Wang Dec 4 2024
% This funcditon gives the matrix C
% each element in the matris has the following form:
% a_ij = int_T (curl phi_j, curl phi_i)
% where phi_j is the trial basis function for H(curl) and phi_i is the test
% basis function for H(curl)

% numbers of boundary face, inner face and edge
N_Fb = size(Fb,1);
N_Fi = size(Fi,1);
N_Edge = size(Edge,1);
N_ele = size(T,1);

if familyEdge == 1
    % local_dof = 6;
    total_dof = N_Edge;
elseif familyEdge ==2
    % local_dof = 20;
    total_dof = 2*(N_Fb + N_Fi + N_Edge);
end

A = sparse(total_dof,total_dof);


% Guass quadrature's points and weights on the refenrece tegrahedron and reference interval.
[Gweight_ref_tetra,Gpoint_ref_tetra] = Gauss_ref_tetra(Gpn);

for n = 1:N_ele
    
    vertices = Vp(T(n,:),:);
    % parameters
    [t1, t2, t3, t4] = getCoefficient(vertices); % compute a b c d for four basic functions
    TT = [t1, t2, t3, t4];
    
    [ Gweight_local_tetra, Gpoint_local_tetra ] = Gauss_local_tetra(Gweight_ref_tetra,Gpoint_ref_tetra,vertices);
    
    curl_loc = Matr_loc_Edge(TT, Gweight_local_tetra, Gpoint_local_tetra, 1, 1, familyEdge);
    
    GI = find_GlobNum_Edge(T, Edge, Fb, Fi, n, familyEdge);
    
    A(GI',GI) = A(GI',GI) + curl_loc;
    
end
