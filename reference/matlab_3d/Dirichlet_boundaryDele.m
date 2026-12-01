function A = Dirichlet_boundaryDele(A, T, Fb, Fi, Edge, Vp, familyCurl2, familyEdge)
% by Wang Chao on Dec 6 2024
% This function add the Dirichlet boundary condition for the FEM scheme.
% We delete the dofs for the boundary.

total_dof = size(A,1);

nFb = size(Fb,1);
nFi = size(Fi,1);
N_Vp = size(Vp,1);
nEdge = size(Edge,1);
N_ele = size(T,1);

% boundary_dof_Node = unique([Fb(:,1);Fb(:,2);Fb(:,3)]);

boundary_dof_curl2=[];

for k=1:nFb  % for familycurl2 == 1
    
    GlbNmEdge1 = intersect( find(Fb(k,1)==Edge(:,1)), find(Fb(k,2)==Edge(:,2)) );
    GlbNmEdge2 = intersect( find(Fb(k,1)==Edge(:,1)), find(Fb(k,3)==Edge(:,2)) );
    GlbNmEdge3 = intersect( find(Fb(k,2)==Edge(:,1)), find(Fb(k,3)==Edge(:,2)) );

    N_Note1 = Fb(1);  N_Note2 = Fb(2); N_Note3 = Fb(3);

    BNote1 = 26*(N_Note1-1)+[1:26];  
    BNote2 = 26*(N_Note2-1)+[1:26];
    BNote3 = 26*(N_Note3-1)+[1:26];

    BEdge1 = 26*N_Vp + 20*(GlbNmEdge1-1)+[1:20];
    BEdge2 = 26*N_Vp + 20*(GlbNmEdge2-1)+[1:20];
    BEdge3 = 26*N_Vp + 20*(GlbNmEdge3-1)+[1:20];

    BFace = 26*N_Vp + 20*nEdge + 17*(k-1)+[1:17];
    
    boundary_dof_curl2_ele = [BNote1 BNote2 BNote3 BEdge1 BEdge2 BEdge3 BFace];
    
    comm_boundary = intersect(boundary_dof_curl2,boundary_dof_curl2_ele);
    new_boundary2 = setdiff(boundary_dof_curl2_ele,comm_boundary);

    unit_boundary = [boundary_dof_curl2,new_boundary2];

    boundary_dof_curl2 = sort(unit_boundary);

end

boundary_dof_curl2 = boundary_dof_curl2';

total_dof_curl2 = 26*N_Vp+20*nEdge+17*(nFb+nFi)+23*N_ele;

% 
boundary_dof_edge = [];

if familyEdge == 1
    total_dof_edge =nEdge;
    for k=1:nFb
        GlbNmEdge1 = intersect( find(Fb(k,1)==Edge(:,1)), find(Fb(k,2)==Edge(:,2)) );
        GlbNmEdge2 = intersect( find(Fb(k,1)==Edge(:,1)), find(Fb(k,3)==Edge(:,2)) );
        GlbNmEdge3 = intersect( find(Fb(k,2)==Edge(:,1)), find(Fb(k,3)==Edge(:,2)) );

        boundary_dof_edge_ele = [GlbNmEdge1 GlbNmEdge2 GlbNmEdge3];
        comm_boundary_edge = intersect(boundary_dof_edge, boundary_dof_edge_ele);
        new_boundary2_edge = setdiff(boundary_dof_edge_ele,comm_boundary_edge);
        unit_boundary_edge = [boundary_dof_edge,new_boundary2_edge];
        boundary_dof_edge = sort(unit_boundary_edge);
    end

elseif familyEdge == 2
    total_dof_edge = 2*(nEdge+nFb+nFi);
    for k=1:nFb
    
        GlbNmEdge1 = intersect( find(Fb(k,1)==Edge(:,1)), find(Fb(k,2)==Edge(:,2)) );
        GlbNmEdge2 = intersect( find(Fb(k,1)==Edge(:,1)), find(Fb(k,3)==Edge(:,2)) );
        GlbNmEdge3 = intersect( find(Fb(k,2)==Edge(:,1)), find(Fb(k,3)==Edge(:,2)) );
    
        boundary_dof_edge_ele = [2*GlbNmEdge1-1, 2*GlbNmEdge1, 2*GlbNmEdge2-1, 2*GlbNmEdge2, 2*GlbNmEdge3-1, 2*GlbNmEdge3,...
             2*nEdge+2*k-1, 2*(nEdge+k)];
        comm_boundary_edge = intersect(boundary_dof_edge, boundary_dof_edge_ele);
        new_boundary2_edge = setdiff(boundary_dof_edge_ele,comm_boundary_edge);
        unit_boundary_edge = [boundary_dof_edge,new_boundary2_edge];
        boundary_dof_edge = sort(unit_boundary_edge);
    end
end
boundary_dof_edge = boundary_dof_edge';

boundary_dof_Node = [unique([Fb(:,1);Fb(:,2);Fb(:,3)])];

b0 = boundary_dof_curl2;
b1 = total_dof_curl2+boundary_dof_Node;
b2 = total_dof_curl2+(N_Vp)+boundary_dof_edge; % note: edge_boundary_curl2=edge_boundary
b3 = total_dof_curl2+(N_Vp)+total_dof_edge+boundary_dof_Node;

boundary_dof = [b0; b1; b2; b3];

inner_dof = setdiff(1:total_dof, boundary_dof );

A = A(inner_dof, inner_dof);
