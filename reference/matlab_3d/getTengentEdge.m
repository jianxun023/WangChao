function A = getTengentEdge(vertices,T,Edge)
% 03/05/2024 by Wang Chao
% This function gives the tengent vector for each edge (6 totally) for one
% element.

% x1=vertices(1,1); y1=vertices(1,2); z1=vertices(1,3);
% x2=vertices(2,1); y2=vertices(2,2); z2=vertices(2,3);
% x3=vertices(3,1); y3=vertices(3,2); z3=vertices(3,3);
% x4=vertices(4,1); y4=vertices(4,2); z4=vertices(4,3);

% NE1 = intersect(find(T(1)==Edge(:,1)), find(T(2)==Edge(:,2)));
% NE2 = intersect(find(T(1)==Edge(:,1)), find(T(3)==Edge(:,2)));
% NE3 = intersect(find(T(1)==Edge(:,1)), find(T(4)==Edge(:,2)));
% NE4 = intersect(find(T(2)==Edge(:,1)), find(T(3)==Edge(:,2)));
% NE5 = intersect(find(T(2)==Edge(:,1)), find(T(4)==Edge(:,2)));
% NE6 = intersect(find(T(3)==Edge(:,1)), find(T(4)==Edge(:,2)));
% 
% sort_NE = sort([NE1, NE2, NE3, NE4, NE5, NE6]);
% 
% E1N1 = T(find(T==Edge(sort_NE(1),1))); E1N2 = T(find(T==Edge(sort_NE(1),2)));
% E2N1 = T(find(T==Edge(sort_NE(2),1))); E2N2 = T(find(T==Edge(sort_NE(2),2)));
% E3N1 = T(find(T==Edge(sort_NE(3),1))); E3N2 = T(find(T==Edge(sort_NE(3),2)));
% E4N1 = T(find(T==Edge(sort_NE(4),1))); E4N2 = T(find(T==Edge(sort_NE(4),2)));
% E5N1 = T(find(T==Edge(sort_NE(5),1))); E5N2 = T(find(T==Edge(sort_NE(5),2)));
% E6N1 = T(find(T==Edge(sort_NE(6),1))); E6N2 = T(find(T==Edge(sort_NE(6),2)));

% A(1,:) = vertices(E1N2,:)-vertices(E1N1,:);
% A(2,:) = vertices(E2N2,:)-vertices(E2N1,:);
% A(3,:) = vertices(E3N2,:)-vertices(E3N1,:);
% A(4,:) = vertices(E4N2,:)-vertices(E4N1,:);
% A(5,:) = vertices(E5N2,:)-vertices(E5N1,:);
% A(6,:) = vertices(E6N2,:)-vertices(E6N1,:);

 A(1,:) = vertices(2,:)-vertices(1,:);
 A(2,:) = vertices(3,:)-vertices(1,:);
 A(3,:) = vertices(4,:)-vertices(1,:);
 A(4,:) = vertices(3,:)-vertices(2,:);
 A(5,:) = vertices(4,:)-vertices(2,:);
 A(6,:) = vertices(4,:)-vertices(3,:);
