function [T,NVp,NVn]=trilabel(R,Vp,Vn)
%
% July 11, 2007
%
% This M-file labels the new vertices in R (a partially
% labeled triangulation obtained by a refinement process).
% The vertices of a triangle is stored along
% the rows of R.  Each vertex (x,y) is stored 
% as [x,y,n] where n>=1 (or <=-1) if (x,y) is already
% labeled as the n-th global vertex, n=0 if
% [x,y] is a new vertex to be included, and
% n=-.5 if [x,y] is not to be included as a
% global node with a positive index.
%
% The matrix Vp (resp. Vn) contains the vertices that
% are already labeled with positive (resp. negative) indices.
%
% The output matrix T contains the fully labeled triangles
% in the triangulation and the matrix V contains all the
% labeled vertices.
%
% The matrix NVp (resp.NVn) is an update of Vp (resp. Vn)
% with the new vertices included.
% 
NVp=Vp;
NVn=Vn;
[rowR,colR]=size(R);
r=3*rowR;
T=reshape(R',3,r);
Max=max(T(3,:));
Min=ceil(min(T(3,:)));
i=find(T(3,:)==0,1);
j=find(T(3,:)==-.5,1);
c=min(size(i));
d=min(size(j));
while c==1
    NVp=[NVp;T(1:2,i)'];
    Max=Max+1;
    q=T(1:2,i:r)-T(1:2,i)*ones(1,r-i+1);
    I=find(q(1,:).^2+q(2,:).^2==0);
    I=I+i-1;
    T(3,I)=Max;
    i=find(T(3,1:r)==0,1);
    c=min(size(i));
end
%
while d==1
    NVn=[NVn;T(1:2,j)'];
    Min=Min-1;
    q=T(1:2,j:r)-T(1:2,j)*ones(1,r-j+1);
    J=find(q(1,:).^2+q(2,:).^2==0);
    J=J+j-1;
    T(3,J)=Min;
    j=find(T(3,1:r)==-.5,1);
    d=min(size(j));
end
%
T=reshape(T,9,rowR);
T=T';