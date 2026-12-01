function Edge=edgelabel(T)
%
% Nov 5 2019
% 
% This M-file labels the edges of the labelled 
% tetrahedrons stored in the input rowT x 16 
% matrix T.
%
% The output matrix Edge is a 
% rowEb x 2 matrix, where an edge is stored
% in terms of the indices of its endpoints. 
%
%
[rowT, colT]=size(T); % rowT=No. of tetrahedron  colT=16
Edge=[];
for j=1:rowT
    p=sort(T(j,[4 8]));
    K=edgeredundent(Edge,p);
    if min(size(K))==0
        Edge=[Edge; p(1) p(2)];
    end
    %
    p=sort(T(j,[4 12]));
    K=edgeredundent(Edge,p);
    if min(size(K))==0
        Edge=[Edge; p(1) p(2)];
    end
    %
    p=sort(T(j,[4 16]));
    K=edgeredundent(Edge,p);
    if min(size(K))==0
        Edge=[Edge; p(1) p(2)];
    end
    %
    p=sort(T(j,[8 12]));
    K=edgeredundent(Edge,p);
    if min(size(K))==0
        Edge=[Edge; p(1) p(2)];
    end
    %
    p=sort(T(j,[8 16]));
    K=edgeredundent(Edge,p);
    if min(size(K))==0
        Edge=[Edge; p(1) p(2)];
    end
    %
    p=sort(T(j,[12 16]));
    K=edgeredundent(Edge,p);
    if min(size(K))==0
        Edge=[Edge; p(1) p(2)];
    end
end



function R=edgeredundent(z,p)
% 
% This M-file find the edges in
% z that coincide with
% the edge in p.
%
[mz,nz]=size(z);
if mz==0
   R=[];
else
   I1=find(z(:,1)==p(1));
   I2=find(z(:,2)==p(1));
   I=union(I1,I2);  % I stores the indices of all the tetrahedrons that have p(1) as a vertex.
   %
   J1=find(z(:,1)==p(2));
   J2=find(z(:,2)==p(2));
   J=union(J1,J2);  % J stores the indices of all the tetrahedrons that have p(2) as a vertex.
%
   R=intersect(I,J);
end

