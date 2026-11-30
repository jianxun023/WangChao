function [T,Eb,Ei,Vp,Vn,TC,CVb,CVi]=TriUniformRefinement(T0,k)
%
% July 12, 2007
%
% T0 = initial unlabeled triangulation
%  k = number of refinment levels.
%
% T is a cell array.  T{j}  is the matrix containing
% the triangles in the j-th level refinement.
%
%
% Eb (resp. Ei) is a cell array.  Eb{j} is the matrix
% containing the boundary (resp. interior) edges of the
% j-th refinement.
%
% Vp (resp. Vn) is a cell array. Vp{j} is the matrix
% containing the vertices (resp. not) corresponding to the
% dofs of the j-th refinement.
%
% TC is a cell array.  TC{j}  is the matrix containing
% the midpoints of  the triangles in the j-th level refinement.
%
%
% CVb (resp. CVi) is a cell array.  CVb{j} (resp. CVi{j}) is the matrix
% containing the midpoints of boundary (resp. interior) edges of the
% j-th refinement.
%
%

[L,Vp{1},Vn{1}]=trilabel(T0,[],[]);
[rowVp1,colVp1]=size(Vp{1});
[rowVn1,colVn1]=size(Vn{1});
%[Eb{1},Ei{1}]=edgelabel(L);
[Eb{1},Ei{1},TC{1},CVb{1},CVi{1}]=trilabelMidpoints(L,rowVp1,rowVn1);
[rowT0,colT0]=size(T0);
S=reshape(L',3,3*rowT0);
[rowS,colS]=size(S);
%
T{1}=sort(L(:,[3 6 9])')';
%
for j=2:k
    R=triurefine(L,Eb{j-1});
    [L,Vp{j},Vn{j}]=trilabel(R,Vp{j-1},Vn{j-1});
%    [Eb{j},Ei{j}]=edgelabel(L);
[rowVpj,colVpj]=size(Vp{j});
[rowVnj,colVnj]=size(Vn{j});
    [Eb{j},Ei{j},TC{j},CVb{j},CVi{j}]=trilabelMidpoints(L,rowVpj,rowVnj);

    T{j}=sort(L(:,[3 6 9])')';
end
