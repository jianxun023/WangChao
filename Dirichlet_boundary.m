function A = Dirichlet_boundary(A, Ei, Eb, Vp, family, basis_type,i,j,k)
% by Wang Chao on Jan 23 2023
%
node_boundary = unique([Eb(:,1);Eb(:,2)]);

% N_node_boundary = size(node_boundary,1);
N_Ei = size(Ei,1);
N_Eb = size(Eb,1);
N_Vp = size(Vp,1);

% Edge(1,:)=Eb(1,1:2);
% Edge(2,:)=Eb(2,1:2);
% Edge(3,:)=Ei(1,1:2);
% Edge(4,:)=Eb(4,1:2);
% Edge(5,:)=Eb(3,1:2);

% edge_boundary = [1 2 4 5]';
edge_boundary_curl2 = [ N_Ei+1:N_Ei+N_Eb ]';

if i==2 && j==2 && k==0
    total_dofu_curl2 = size(A,1);
elseif i==1 && j==2 && k==0
    total_dofu_curl2 = size(A,1);
elseif i==2 && j==1 && k==0
    total_dofu_curl2 = size(A,2);
elseif i==2 && j==0 && k==1
    total_dofu_curl2 = size(A,2);
end

boundary_dof_curl2 = [];

if family == 1
    
    boundary_dof_curl2 = [ node_boundary; edge_boundary_curl2 + N_Vp; edge_boundary_curl2 + N_Vp + (N_Ei+N_Eb) ];
    
elseif family == 2
    
    if basis_type  == 2
        boundary_dof_curl2 = [node_boundary; edge_boundary_curl2 + N_Vp; edge_boundary_curl2 + N_Vp + (N_Ei+N_Eb); edge_boundary_curl2 + N_Vp + 2*(N_Ei+N_Eb)];
    elseif basis_type == 3
        boundary_dof_curl2 = [node_boundary; edge_boundary_curl2 + N_Vp; edge_boundary_curl2 + N_Vp + (N_Ei+N_Eb);...
                          edge_boundary_curl2 + N_Vp + 2*(N_Ei+N_Eb); edge_boundary_curl2 + N_Vp + 3*(N_Ei+N_Eb);...
                          edge_boundary_curl2 + N_Vp + 4*(N_Ei+N_Eb)];
    end
    
elseif family == 3
    boundary_dof_curl2 = [ node_boundary; edge_boundary_curl2 + N_Vp ];
end

rowE = N_Ei+N_Eb;

total_dof_edge = rowE;

boundary_dof_edge = [1:N_Eb]';

total_dof_Node = size(Vp,1);

boundary_dof_Node = sort(unique([Eb(:,1); Eb(:,2)]));

if i==2 && j==2 && k==0
    A(boundary_dof_curl2,:)=sparse(length(boundary_dof_curl2),total_dofu_curl2);
    A(:,boundary_dof_curl2)=sparse(total_dofu_curl2,length(boundary_dof_curl2));
    A(boundary_dof_curl2,boundary_dof_curl2)=speye(length(boundary_dof_curl2),length(boundary_dof_curl2));
elseif i==1 && j==1 && k==0
    A(boundary_dof_edge,:)=sparse(length(boundary_dof_edge),total_dof_edge);
    A(:,boundary_dof_edge)=sparse(total_dof_edge,length(boundary_dof_edge));
    A(boundary_dof_edge,boundary_dof_edge)=speye(length(boundary_dof_edge),length(boundary_dof_edge));
elseif i==1 && j==2 && k==0
    A(boundary_dof_curl2,:)=sparse(length(boundary_dof_curl2),total_dof_edge);
    A(:,boundary_dof_edge)=sparse(total_dofu_curl2,length(boundary_dof_edge));
    A(boundary_dof_curl2,boundary_dof_edge)=speye(length(boundary_dof_curl2),length(boundary_dof_edge));
elseif i==2 && j==1 && k==0
    A(boundary_dof_edge,:)=sparse(length(boundary_dof_edge),total_dofu_curl2);
    A(:,boundary_dof_curl2)=sparse(total_dof_edge,length(boundary_dof_curl2));
    A(boundary_dof_edge,boundary_dof_curl2)=speye(length(boundary_dof_edge),length(boundary_dof_curl2));
elseif i==2 && j==0 && k==1
    A(boundary_dof_Node,:)=sparse(length(boundary_dof_Node),total_dofu_curl2);
    A(:,boundary_dof_curl2)=sparse(total_dof_Node,length(boundary_dof_curl2));
    A(boundary_dof_Node,boundary_dof_curl2)=speye(length(boundary_dof_Node),length(boundary_dof_curl2));
elseif i==0 && j==1 && k==1
    A(boundary_dof_Node,:)=sparse(length(boundary_dof_Node),total_dof_edge);
    A(:,boundary_dof_edge)=sparse(total_dof_Node,length(boundary_dof_edge));
    A(boundary_dof_Node,boundary_dof_edge)=speye(length(boundary_dof_Node),length(boundary_dof_edge));
end



