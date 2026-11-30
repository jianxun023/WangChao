function GI = find_GlobNum_edge(T, Ei, Eb, n)
% by Wang Chao on Jan 9 2024
% This function gives the golbal index for the dofs of linear edge element on a
% triangle element.

% rowEb = size(Eb,1);

% % find global number
%     GI=[];
%     % the first edge
%     a11=find(Eb(:,1)==T(n,2));
%     a12=find(Eb(:,2)==T(n,3));
%     [b1,c1]=size(intersect(a11,a12));
%     if b1==1 && c1==1
%        GI = [GI; intersect(a11,a12)];
%     else
%        GI = [GI; rowEb+ intersect( find(Ei(:,1)==T(n,2)), find(Ei(:,2)==T(n,3)) )];
%     end
%     % the second edge
%     a21=find(Eb(:,1)==T(n,1));
%     a22=find(Eb(:,2)==T(n,3));
%     [b2,c2]=size(intersect(a21,a22));
%     if b2==1 && c2==1
%        GI = [GI; intersect(a21,a22)];
%     else
%        GI = [GI; rowEb+ intersect( find(Ei(:,1)==T(n,1)), find(Ei(:,2)==T(n,3)) )];
%     end  
%     % the third edge
%     a31=find(Eb(:,1)==T(n,1));
%     a32=find(Eb(:,2)==T(n,2));
%     [b3,c3]=size(intersect(a31,a32));
%     if b3==1 && c3==1
%        GI = [GI; intersect(a31,a32)];
%     else
%        GI = [GI; rowEb+ intersect( find(Ei(:,1)==T(n,1)), find(Ei(:,2)==T(n,2)) )];
%     end 
% 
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
    
GI = [edge_glob(1) edge_glob(2) edge_glob(3)]';