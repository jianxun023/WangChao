function R=trigrefine(T,Eb,G)
%
% August 16, 2007
%
% This M-file generate a graded refinement R of the
% triangulation stored in T.  The boundary 
% edges of the triangulation is stored in Eb.  The input G 
% contains the graded corners and grading parameters.
%
[rowT,colT]=size(T); % colT must be 9
[rowG,colG]=size(G); % colG must be 2
%
R=[];
C=G(:,1);  % C is the list of graded corners
%
B=Eb;
[rowB,colB]=size(B);
while rowB>0
    t=B(1,3);
    I=find(B(2:rowB,3)==t);
    if min(size(I))>0
    BEdges=[B(1,1:2), B(1+I,1:2)];
    else
        BEdges=[B(1,1:2), B(1,1:2)];
    end
    p1=T(t,1:3);p2=T(t,4:6);p3=T(t,7:9);
        %
        if ismember(p1(3),C)
            r=G(find(C==p1(3)),2);
            [T1,T2,T3,T4]=refine(p1,p2,p3,r,BEdges);
        %
        elseif ismember(p2(3),C)
            r=G(find(C==p2(3)),2);
            [T1,T2,T3,T4]=refine(p2,p3,p1,r,BEdges);
        %
        elseif ismember(p3(3),C)
            r=G(find(C==p3(3)),2);
            [T1,T2,T3,T4]=refine(p3,p1,p2,r,BEdges);
        else
            [T1,T2,T3,T4]=refine(p1,p2,p3,.5,BEdges);
        end
        %
        R=[R;T1;T2;T3;T4];
    %
    K=setdiff(2:rowB,1+I);
    B=B(K,:);
    [rowB,colB]=size(B);
end
%
Int=setdiff(1:rowT,Eb(:,3));
%
MC=max(size(C));
for j=1:MC
    a=find(T(Int,3)==C(j));
    a=Int(a);
    Int=setdiff(Int,a);
    %
    if min(size(a))>0
    Ma=max(size(a));
    %
    for k=1:Ma
        p1=T(a(k),1:3);p2=T(a(k),4:6);p3=T(a(k),7:9);
        r=G(j,2);
    [T1,T2,T3,T4]=refine(p1,p2,p3,r,[inf,inf,inf,inf]);
    R=[R;T1;T2;T3;T4];
    end
    %
    end
    %
    a=find(T(Int,6)==C(j));
    a=Int(a);
    Int=setdiff(Int,a);
    %
    if min(size(a))>0
    Ma=max(size(a));
    %
    for k=1:Ma
        p1=T(a(k),4:6);p2=T(a(k),1:3);p3=T(a(k),7:9);
        r=G(j,2);
    [T1,T2,T3,T4]=refine(p1,p2,p3,r,[inf,inf,inf,inf]);
    R=[R;T1;T2;T3;T4];
    end
    %
    end
    %
    a=find(T(Int,9)==C(j));
    a=Int(a);
    Int=setdiff(Int,a);
    if min(size(a))>0
    Ma=max(size(a));
    %
    for k=1:Ma
        p1=T(a(k),7:9);p2=T(a(k),4:6);p3=T(a(k),1:3);
        r=G(j,2);
    [T1,T2,T3,T4]=refine(p1,p2,p3,r,[inf,inf,inf,inf]);
    R=[R;T1;T2;T3;T4];
    end
    %
    end
end
%
[T1,T2,T3,T4]=urefine(T(Int,:));
R=[R;T1;T2;T3;T4];


function [T1,T2,T3,T4]=refine(p1,p2,p3,r,BEdges)
%
rc=1-r;
[rowBEdges,colBEdges]=size(BEdges);
%
if p2(3)<0 & p3(3)<0
    if sort([p2(3) p3(3)])==BEdges(1:2) | sort([p2(3) p3(3)])==BEdges(3:4)
        tag=-.5;
    else
        tag=0;
    end
else
    tag=0;
end
%
m1=[(.5)*p2(1:2)+(.5)*p3(1:2),tag];
%
if p1(3)<0 & p3(3)<0
    if sort([p1(3) p3(3)])==BEdges(1:2) | sort([p1(3) p3(3)])==BEdges(3:4)
        tag=-.5;
    else
        tag=0;
    end
else
    tag=0;
end
%
m2=[r*p3(1:2)+rc*p1(1:2),tag];
%
if p1(3)<0 & p2(3)<0
    if sort([p1(3) p2(3)])==BEdges(1:2) | sort([p1(3) p2(3)])==BEdges(3:4)
        tag=-.5;
    else
        tag=0;
    end
else
    tag=0;
end
%
m3=[r*p2(1:2)+rc*p1(1:2),tag];
%
T1=[p1 m2 m3];
T2=[p2 m3 m1];
T3=[p3 m1 m2];
T4=[m1 m2 m3];

function [T1,T2,T3,T4]=urefine(W)
%
[rowW,colW]=size(W);
z=zeros(rowW,1);
r=0.5;
%
p1=W(:,1:3);p2=W(:,4:6);p3=W(:,7:9);
m1=[r*p2(:,1:2)+r*p3(:,1:2),z];
m2=[r*p3(:,1:2)+r*p1(:,1:2),z];
m3=[r*p1(:,1:2)+r*p2(:,1:2), z];
%
T1=[p1 m2 m3];
T2=[p2 m3 m1];
T3=[p3 m1 m2];
T4=[m1 m2 m3];