function A = MatLagrw(T,Fb,Fi,Edge,Vp,Gpn,family)
% by Wang Chao on Dec 6 2024

% numbers of boundary face, inner face and edge
N_Vp = size(Vp,1);
N_Fb = size(Fb,1);
N_Fi = size(Fi,1);
N_Edge = size(Edge,1);
N_ele = size(T,1);

if family == 1
    % local_dof_Edge = 6;
    total_dof_Edge = N_Edge;
elseif family == 2
    % local_dof_Edge = 20;
    total_dof_Edge = 2*(N_Fb + N_Fi + N_Edge);
end

local_dof_H1 = 4;
total_dof_H1 = N_Vp;

A = sparse(total_dof_H1,total_dof_Edge);

% Guass quadrature's points and weights on the refenrece tegrahedron and reference interval.
[Gweight_ref_tetra,Gpoint_ref_tetra] = Gauss_ref_tetra(Gpn);    

for n = 1:N_ele
    
    vertices = Vp(T(n,:),:);
    
    [ Gweight_local_tetra, Gpoint_local_tetra ] = Gauss_local_tetra(Gweight_ref_tetra,Gpoint_ref_tetra,vertices);
    
    % parameters
    [t1, t2, t3, t4] = getCoefficient(vertices); % compute a b c d for four basic functions
    TT = [t1, t2, t3, t4];

    A_loc = Matr_locLagrw(TT, Gweight_local_tetra, Gpoint_local_tetra, 0, 1,local_dof_H1,family);
    
    GI_Edge = find_GlobNum_Edge(T, Edge, Fb, Fi, n,family);
    GI_H1 = find_GlobNum_H1(T, n);
    
    A(GI_H1',GI_Edge) = A(GI_H1',GI_Edge) + A_loc;
    
end
