function [T,Eb,Ei,Vp,Vn,TC,CVb,CVi]=TriGradedRefinement(T0,g,k)
%
% July 12, 2007
%
% T0 = initial unlabeled triangulation
%  g = corners with grading parameters
%  k = number of refinment levels.
%
% T is a cell array.  T{j} is the matrix containing
% the triangles in the j-th level refinement.
%
% Eb (resp. Ei) is a cell array.  Eb{j} is the matrix
% containing the boundary (resp. interior) edges of the
% j-th refinement.
%
% Vp (resp. Vn) is a cell array. Vp{j} is the matrix
% containing the vertices (resp. not) corresponding to the
% dofs of the j-th refinement.
%
[L,Vp{1},Vn{1}]=trilabel(T0,[],[]);
% [Eb{1},Ei{1}]=edgelabel(L);
[rowVp1,colVp1]=size(Vp{1});
[rowVn1,colVn1]=size(Vn{1});
[Eb{1},Ei{1},TC{1},CVb{1},CVi{1}]=trilabelMidpoints(L,rowVp1,rowVn1);
[rowT0,colT0]=size(T0);
[rowg,colg]=size(g);
S=reshape(L',3,3*rowT0);
[rowS,colS]=size(S);
G=[];
for i=1:rowg
   q=S(1:2,:)-g(i,1:2)'*ones(1,colS);
   q=q(1,:).^2+q(2,:).^2;
   index=find(q==0,1);
   G=[G;S(3,index) g(i,3)];
end
%
T{1}=sort(L(:,[3 6 9])')';
%
for j=2:k
    R=trigrefine(L,Eb{j-1},G);
    [L,Vp{j},Vn{j}]=trilabel(R,Vp{j-1},Vn{j-1});
%     [Eb{j},Ei{j}]=edgelabel(L);
    [rowVpj,colVpj]=size(Vp{j});
    [rowVnj,colVnj]=size(Vn{j});
    [Eb{j},Ei{j},TC{j},CVb{j},CVi{j}]=trilabelMidpoints(L,rowVpj,rowVnj);
    
    T{j}=sort(L(:,[3 6 9])')';
end