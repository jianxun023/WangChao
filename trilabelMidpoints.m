function [Eb,Ei,TC,CVb,CVi]=trilabelMidpoints(T,VpN,VnN)
%
% Feb 25, 2017
%
% This M-file labels the edges of the
% labelled triangles stored in the input 
% rowT x 9 matrix T, and the midpoints in each edge.
% 
% The output matrix Eb of boundary edges is a rowEb x 4 matrix,
% where an edge is stored in terms of the indices of 
% its endpoints, the index of the triangle containing
% the boundary edge and its midpoints.
%
% The output matrix Ei of interior edges is a rowEbx5 matrix,
% where an edge is stored in terms of the indices of
% its endpoints, the indices of the triangles
% sharing the edge and its midpoints. 
% 
% TC is the matrix containing the midpoints of the
% triangulation  stored in the input 
% rowT x 9 matrix T.
%
% CVb (resp. CVi) is the matrix
% containing the midpoints of boundary (resp. interior) edges of the
% triangulation stored in the input 
% rowT x 9 matrix T.





[rowT,colT]=size(T);
Ei=[];
Eb=[];
TC=zeros(rowT,3);
CVb=[];
CVi=[];
flagP=1+VpN;
flagN=-1-VnN;
for j=1:rowT
    q=sort(T(j,[3,6,9]));
    p=[q(1),q(2)];
    m1=find(T(j,[3,6,9])==p(1));
    m2=find(T(j,[3,6,9])==p(2));
    K=edgerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        if p(1)<0&&p(2)<0 
        Ei=[Ei;p j j+K flagN];
        CVi=[CVi;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagN];
        TC(j,1)=flagN;
        qq=sort(T(j+K,[3,6,9]));
        temp1=find(qq==p(1));
        temp2=find(qq==p(2));
        if temp1+temp2==3
            TC(j+K,1)=flagN;
        elseif temp1+temp2==5
            TC(j+K,2)=flagN;
        else
            TC(j+K,3)=flagN;
        end
        flagN=flagN-1;  
        else
        Ei=[Ei;p j j+K flagP];
        CVi=[CVi;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagP];
        TC(j,1)=flagP;
        qq=sort(T(j+K,[3,6,9]));
        temp1=find(qq==p(1));
        temp2=find(qq==p(2));
        if temp1+temp2==3
            TC(j+K,1)=flagP;
        elseif temp1+temp2==5
            TC(j+K,2)=flagP;
        else
            TC(j+K,3)=flagP;
        end
        flagP=flagP+1;
       end
    else
        C=edgeredundent(Ei,p);
        if min(size(C))==0
            if p(1)<0&&p(2)<0
               Eb=[Eb;p j flagN];
               CVb=[CVb;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagN];
               TC(j,1)=flagN;
               flagN=flagN-1;
            else
               Eb=[Eb;p j flagP];
               CVb=[CVb;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagP];
               TC(j,1)=flagP;
               flagP=flagP+1;
            end
        end
    end
    %
    p=[q(2),q(3)];
    m1=find(T(j,[3,6,9])==p(1));
    m2=find(T(j,[3,6,9])==p(2));
    K=edgerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        if p(1)<0&&p(2)<0
        Ei=[Ei;p j j+K flagN];
        CVi=[CVi;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagN];
        TC(j,2)=flagN;
        qq=sort(T(j+K,[3,6,9]));
        temp1=find(qq==p(1));
        temp2=find(qq==p(2));      
        if temp1+temp2==3
            TC(j+K,1)=flagN;
        elseif temp1+temp2==5
            TC(j+K,2)=flagN;
        else 
            TC(j+K,3)=flagN;
        end
        flagN=flagN-1;
        else
        Ei=[Ei;p j j+K flagP];
        CVi=[CVi;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagP];
        TC(j,2)=flagP;
        qq=sort(T(j+K,[3,6,9]));
        temp1=find(qq==p(1));
        temp2=find(qq==p(2));      
        if temp1+temp2==3
            TC(j+K,1)=flagP;
        elseif temp1+temp2==5
            TC(j+K,2)=flagP;
        else 
            TC(j+K,3)=flagP;
        end
        flagP=flagP+1;
        end
    else
        C=edgeredundent(Ei,p);
        if min(size(C))==0
            if p(1)<0&&p(2)<0
        Eb=[Eb;p j flagN];
        CVb=[CVb;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagN];
        TC(j,2)=flagN;
        flagN=flagN-1;
            else
        Eb=[Eb;p j flagP];
        CVb=[CVb;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagP];
        TC(j,2)=flagP;
        flagP=flagP+1;
            end
        end
    end
    %
    p=[q(1),q(3)];
    m1=find(T(j,[3,6,9])==p(1));
    m2=find(T(j,[3,6,9])==p(2));
    K=edgerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        if p(1)<0&&p(2)<0
        Ei=[Ei;p j j+K flagN];
        CVi=[CVi;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagN];
        TC(j,3)=flagN;
        qq=sort(T(j+K,[3,6,9]));
        temp1=find(qq==p(1));
        temp2=find(qq==p(2));
        if temp1+temp2==3
            TC(j+K,1)=flagN;
        elseif temp1+temp2==5
            TC(j+K,2)=flagN;
        else
            TC(j+K,3)=flagN;
        end
        flagN=flagN-1;
        else
        Ei=[Ei;p j j+K flagP];
        CVi=[CVi;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagP];
        TC(j,3)=flagP;
        qq=sort(T(j+K,[3,6,9]));
        temp1=find(qq==p(1));
        temp2=find(qq==p(2));
        if temp1+temp2==3
            TC(j+K,1)=flagP;
        elseif temp1+temp2==5
            TC(j+K,2)=flagP;
        else
            TC(j+K,3)=flagP;
        end
        flagP=flagP+1;
        end
    else
        C=edgeredundent(Ei,p);
        if min(size(C))==0
            if p(1)<0&&p(2)<0
        Eb=[Eb;p j flagN];
        CVb=[CVb;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagN];
        TC(j,3)=flagN;
        flagN=flagN+1;       
            else
        Eb=[Eb;p j flagP];
        CVb=[CVb;0.5*(T(j,3*m1-2)+T(j,3*m2-2)) 0.5*(T(j,3*m1-1)+T(j,3*m2-1)) flagP];
        TC(j,3)=flagP;
        flagP=flagP+1;
            end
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