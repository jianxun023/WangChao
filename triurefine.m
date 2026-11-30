function R=triurefine(T,Eb)
%
% August 16, 2007
%
% This M-file refine the triangles in the labeled
% triangulation matrix T uniformly into the (not fully
% labed) triangles in the matrix R.  The edge matrix
% Eb contains the boundary edges of the triangles in T.
%
R=[];
[rowT,colT]=size(T);
%[rowE,colE]=size(E);
%
%B1=find((E(:,3)-E(:,4))==0); % B1 constains the indices of boundary edges
%B2=E(B1,3);    % B2 contains the indices of trinagles with boundary edges
%B=[B2 B1];
B=Eb;
[rowB,colB]=size(B);
while rowB >= 1
     I=find(B(1:rowB,3)==B(1,3));
    %I=find(B(1:rowB,1)==B(1,1));
    if max(size(I))==2
        index1=intersect(B(I(1),1:2),B(I(2),1:2));
        %index1=intersect(E(B(I(1),2),1:2),E(B(I(2),2),1:2));
        index2=setdiff(B(I(1),1:2),index1);
        %index2=setdiff(E(B(I(1),2),1:2),index1);
        index3=setdiff(B(I(2),1:2),index1);
        %index3=setdiff(E(B(I(2),2),1:2),index1);
        a1=3*find(T(B(1,3),[3 6 9])==index1);
        a2=3*find(T(B(1,3),[3 6 9])==index2);
        a3=3*find(T(B(1,3),[3 6 9])==index3);
        p1=T(B(1,3),[a1-2,a1-1, a1]);
        p2=T(B(1,3),[a2-2 a2-1, a2]);
        p3=T(B(1,3),[a3-2 a3-1, a3]);
        %
        m1=[(.5)*p2(1:2)+(0.5)*p3(1:2),0];
        %
        if p1(3)<0 & p3(3)<0
            m2=[(.50)*p1(1:2)+(.5)*p3(1:2),-.5];
        else
            m2=[(.50)*p1(1:2)+(.5)*p3(1:2),0];
        end
        %
        if p1(3)<0 & p2(3)<0
            m3=[(.5)*p1(1:2)+(0.5)*p2(1:2),-.5];
        else
            m3=[(.5)*p1(1:2)+(0.5)*p2(1:2),0];
        end
        %
        R=[R;p1 m2 m3];
        R=[R;p2 m3 m1];
        R=[R;p3 m1 m2];
        R=[R;m1 m2 m3];
        %
    else
        index1=B(1,1);
        index2=B(1,2);
        %index1=E(B(1,2),1);
        %index2=E(B(1,2),2);
        index3=setdiff(T(B(1,3),[3 6 9]),[index1,index2]);
        a1=3*find(T(B(1,3),[3 6 9])==index1);
        a2=3*find(T(B(1,3),[3 6 9])==index2);
        a3=3*find(T(B(1,3),[3 6 9])==index3);
        p1=T(B(1,3),[a1-2,a1-1, a1]);
        p2=T(B(1,3),[a2-2 a2-1, a2]);
        p3=T(B(1,3),[a3-2 a3-1, a3]);
        %
        m1=[(.5)*p2(1:2)+(0.5)*p3(1:2),0];
        m2=[(.50)*p1(1:2)+(.5)*p3(1:2),0];
        if p1(3)<0 & p2(3)<0
            m3=[(0.5)*p1(1:2)+(0.5)*p2(1:2),-.5];
        else
            m3=[(0.5)*p1(1:2)+(0.5)*p2(1:2),0];
        end
        %
        R=[R;p1 m2 m3];
        R=[R;p2 m3 m1];
        R=[R;p3 m1 m2];
        R=[R;m1 m2 m3];
    end
    %
    K=setdiff(1:rowB,I);
    B=B(K,:);
    [rowB,colB]=size(B);
end
%
Int=setdiff(1:rowT,Eb(:,3));
%Int=setdiff(1:rowT,B2);
%
if min(size(Int))>0
z=zeros(max(size(Int)),1);
p1=T(Int,1:3);p2=T(Int,4:6);p3=T(Int,7:9);
m1=[0.5*p2(:,1:2)+0.5*p3(:,1:2),z];
m2=[0.5*p3(:,1:2)+0.5*p1(:,1:2),z];
m3=[0.5*p1(:,1:2)+0.5*p2(:,1:2),z];
%
R=[R;p1 m2 m3];
R=[R;p2 m3 m1];
R=[R;p3 m1 m2];
R=[R;m1 m2 m3];
end