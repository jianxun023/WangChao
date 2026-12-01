function [T,NVp,NVn]=telabel(R,Vp,Vn)
% Nov 5 2019
%
% This M-file labels the new vertices in R (a partially)
% labeled triangulation obtained by a refinement process).
% The vertices of a tetrahedron is stored along 
% the rows of R. Each vertex (x,y,z) is stored as
% [x y z n] where n>=1 (or <=-1) if (x y z) is already
% labeled as the n-th global vertex, n=0 if [x y z] 
% is a new vertex to be included, and n=-0.5 if [x y z]
% is not to be included as a global node with a positive 
% index.
%
% The matrix Vp (resp. Vn) contains the vertices that are
% already labelded with positive (resp. negative) indices.
%
% The output matrix T contains the fully labeled tetrahedron
% in the triangulation.
%
% The matrix NVp (resp. NVn) is an update of Vp (resp. Vn) with
% the new vertices included.
%
NVp=Vp;
NVn=Vn;
[rowR, colR]=size(R); % rowR=No. of tetrahedron colR=16
r=4*rowR;
T=reshape(R',4,r); 
Max=max(T(4,:));
Min=ceil(min(T(4,:)));
i=find(T(4,:)==0,1);
j=find(T(4,:)==-.5,1);
c=min(size(i));
d=min(size(j));
while c==1
    NVp=[NVp; T(1:3,i)'];
    Max=Max+1;
    q=T(1:3,i:r)-T(1:3,i)*ones(1,r-i+1);
    I=find(q(1,:).^2+q(2,:).^2+q(3,:).^2==0);
    I=I+i-1;
    T(4,I)=Max;
    i=find(T(4,1:r)==0,1);
    c=min(size(i));
end
%
while d==1
   NVn=[NVn;T(1:3,j)'];
   Min=Min-1;
   q=T(1:3,j:r)-T(1:3,j)*ones(1,r-j+1);
   J=find(q(1,:).^2+q(2,:).^2+q(3,:).^2==0);
   J=J+j-1;
   T(4,J)=Min;
   j=find(T(4,1:r)==-.5,1);
   d=min(size(j));
end
%
T=reshape(T,16,rowR);
T=T';
