function A = Dirichlet_boundaryDele(A, T, Ei, Eb, Vp, CVb, family, basis_type, basis_typeH1)
% by Wang Chao on Nov 21 2023
% This function add the Dirichlet boundary condition for the FEM scheme.
% We delete the dofs for the boundary.

total_dof = size(A,1);

N_Ei = size(Ei,1);
N_Eb = size(Eb,1);
N_Vp = size(Vp,1);
N_T = size(T,1);

rowE = N_Ei+N_Eb;
total_dof_edge = rowE;

node_boundary = unique([Eb(:,1);Eb(:,2)]);
edge_boundary_curl2 = [N_Ei+1:N_Ei+N_Eb]';

if family == 1
    
    total_dof_curl2 = N_Vp + 2*total_dof_edge;
    boundary_dof_curl2 = [ node_boundary; edge_boundary_curl2 + N_Vp; edge_boundary_curl2 + N_Vp + (N_Ei+N_Eb) ];
    
elseif family == 2
    
    if basis_type  == 2

        total_dof_curl2 = N_Vp + 3*total_dof_edge + N_T;
        boundary_dof_curl2 = [node_boundary; edge_boundary_curl2 + N_Vp; edge_boundary_curl2 + N_Vp + (N_Ei+N_Eb); edge_boundary_curl2 + N_Vp + 2*(N_Ei+N_Eb)];

    elseif basis_type == 3

        total_dof_curl2 = N_Vp + 5*total_dof_edge + 3*N_T;
        boundary_dof_curl2 = [node_boundary; edge_boundary_curl2 + N_Vp; edge_boundary_curl2 + N_Vp + (N_Ei+N_Eb);...
                          edge_boundary_curl2 + N_Vp + 2*(N_Ei+N_Eb); edge_boundary_curl2 + N_Vp + 3*(N_Ei+N_Eb);...
                          edge_boundary_curl2 + N_Vp + 4*(N_Ei+N_Eb)];
    end
    
elseif family == 3

    total_dof_curl2 = N_Vp + total_dof_edge;
    boundary_dof_curl2 = [ node_boundary; edge_boundary_curl2 + N_Vp ];

end
% 
if basis_typeH1 == 2
   
    boundary_dof_Node = [unique([Eb(:,1);Eb(:,2)]); CVb(:,3)];

    b0 = boundary_dof_curl2;
    b1 = total_dof_curl2+boundary_dof_Node;
    b2 = total_dof_curl2+(N_Vp+rowE)+edge_boundary_curl2;
    b3 = total_dof_curl2+(N_Vp+rowE)+rowE+boundary_dof_Node;

elseif basis_typeH1 == 1
   
    boundary_dof_Node = [unique([Eb(:,1);Eb(:,2)])];

    b0 = boundary_dof_curl2;
    b1 = total_dof_curl2+boundary_dof_Node;
    b2 = total_dof_curl2+(N_Vp)+edge_boundary_curl2; % note: edge_boundary_curl2=edge_boundary
    b3 = total_dof_curl2+(N_Vp)+rowE+boundary_dof_Node;

end

boundary_dof = [b0; b1; b2; b3];

inner_dof = setdiff(1:total_dof, boundary_dof );

A = A(inner_dof, inner_dof);
