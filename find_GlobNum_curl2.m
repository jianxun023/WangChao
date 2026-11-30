function GI = find_GlobNum_curl2(T, Ei, Eb, Vp, n, family, basis_type)
% Last modified: Chao Wang, 11/02/2021
% This function gives the global number for the n-th element
% n is the n-th element

N_Eb = size(Eb,1);
N_Ei = size(Ei,1);
N_ele = size(T,1);
N_Vp = size(Vp,1);

Edge = [Ei(:,1:2); Eb(:,1:2)];
% Edge(1,:)=Eb(1,1:2);
% Edge(2,:)=Eb(2,1:2);
% Edge(3,:)=Ei(1,1:2);
% Edge(4,:)=Eb(4,1:2);
% Edge(5,:)=Eb(3,1:2);

if T(n,2)<T(n,3)
    edge_glob(1) = intersect(find(Edge(:,1)==T(n,2)), find(Edge(:,2)==T(n,3))); % local edge 1: between p2 and p3
else
    edge_glob(1) = intersect(find(Edge(:,1)==T(n,3)), find(Edge(:,2)==T(n,2)));
end
if T(n,1)<T(n,3)
    edge_glob(2) = intersect(find(Edge(:,1)==T(n,1)), find(Edge(:,2)==T(n,3))); % local edge 2: between p1 and p3
else
    edge_glob(2) = intersect(find(Edge(:,1)==T(n,3)), find(Edge(:,2)==T(n,1)));
end
if T(n,1)<T(n,2)
    edge_glob(3) = intersect(find(Edge(:,1)==T(n,1)), find(Edge(:,2)==T(n,2))); % local edge 3: between p1 and p2
else
    edge_glob(3) = intersect(find(Edge(:,1)==T(n,2)), find(Edge(:,2)==T(n,1)));
end

if family == 1
    
    local_dof = 9;
    GI = zeros(local_dof,1);
    for i = 1:3
        GI(i) = T(n,i);
        GI(3+i) = N_Vp + edge_glob(i);
        GI(6+i) = N_Vp + (N_Eb+N_Ei) + edge_glob(i);
    end
    
    
elseif family == 2
    
    if basis_type == 2
        
        local_dof = 13;
        GI = zeros(local_dof,1);
        for i = 1:3
            GI(i) = T(n,i);
            GI(3+i) = N_Vp + edge_glob(i);
            GI(6+i) = N_Vp + (N_Eb+N_Ei) + edge_glob(i);
            GI(9+i) = N_Vp + 2*(N_Eb+N_Ei) + edge_glob(i);
        end
        GI(13) = N_Vp + 3*(N_Eb+N_Ei) + n;
        
    elseif basis_type == 3
        
        local_dof = 21;
        GI = zeros(local_dof,1);
        for i = 1:3
            GI(i) = T(n,i);
            GI(3+i) = N_Vp + edge_glob(i);
            GI(6+i) = N_Vp + (N_Eb+N_Ei) + edge_glob(i);
            GI(9+i) = N_Vp + 2*(N_Eb+N_Ei) + edge_glob(i);
            GI(12+i) = N_Vp + 3*(N_Eb+N_Ei) + edge_glob(i);
            GI(15+i) = N_Vp + 4*(N_Eb+N_Ei) + edge_glob(i);
            GI(18+i) = N_Vp + 5*(N_Eb+N_Ei) + (i-1)*N_ele + n;
        end
        
    end
    
    
elseif family == 3
    
    local_dof =6;
    GI = zeros(local_dof,1);
    for i = 1:3
        GI(i) = T(n,i);
        GI(3+i) = N_Vp + edge_glob(i);
    end
    
end

GI=GI';