function [Eb,Ei]=edgelabel(T)
%
% July 11, 2007
%
% This M-file labels the edges of the
% labelled triangles stored in the input 
% rowT x 9 matrix T.
% 
% The output matrix Eb of boundary edges is a rowEb x 3 matrix,
% where an edge is stored in terms of the indices of 
% its endpoints and the index of the triangle containing
% the boundary edge.
%
% The output matrix Ei of interior edges is a rowEbx4 matrix,
% where an edge is stored in terms of the indices of
% its endpoints and the indices of the triangles
% sharing the edge.
% 
[rowT,colT]=size(T);
Ei=[];
Eb=[];
for j=1:rowT
    p=sort(T(j,[3 6]));
    K=edgerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        Ei=[Ei;p j j+K];
    else
        C=edgeredundent(Ei,p);
        if min(size(C))==0
        Eb=[Eb;p j];
        end
    end
    %
    p=sort(T(j,[6 9]));
    K=edgerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        Ei=[Ei;p j j+K];
    else
        C=edgeredundent(Ei,p);
        if min(size(C))==0
        Eb=[Eb;p j];
        end
    end
    %
    p=sort(T(j,[9 3]));
    K=edgerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        Ei=[Ei;p j j+K];
    else
        C=edgeredundent(Ei,p);
        if min(size(C))==0
        Eb=[Eb;p j];
        end
    end
end
%

function R=edgerelative(z,p)
%
% Find the indices of the triangles that share 
% the edge whose vertices are stored in p in terms
% of the two global indices.
%
[mz,nz]=size(z);
I1=find(z(:,3)==p(1));
I2=find(z(:,6)==p(1));
I3=find(z(:,9)==p(1));
I=union(I1,I2);
I=union(I,I3);  % I stores the indices of all the triangles
                % that have p(1) as a vertex.
%
J1=find(z(:,3)==p(2));
J2=find(z(:,6)==p(2));
J3=find(z(:,9)==p(2));
J=union(J1,J2);
J=union(J,J3);  % J stores the indices of all the triangles
                % that have p(2) as a vertex.
%
R=intersect(I,J);  

function C=edgeredundent(z,p)
%
% This M-file find the edges in z that coincide with
% the edge in p.
%
if min(size(z))==0
    C=[];
else
I1=find(z(:,1)==p(1));
I2=find(z(:,2)==p(1));
I=union(I1,I2);
J1=find(z(:,1)==p(2));
J2=find(z(:,2)==p(2));
J=union(J1,J2);
C=intersect(I,J);
end