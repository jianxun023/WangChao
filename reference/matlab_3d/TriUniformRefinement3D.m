function [T, Fb, Fi, Edge, Vp, Vn] = TriUniformRefinement3D(T0,k)
%
% Nov 4, 2019
%
% T0 = initial unlabeled triangulation
% k = number of refinment levels.
%
% T is a cell array.  T{j} is the matrix containing
% the triangles in the j-th level refinement.
%
% Fb (resp. Fi) is a cell array. Fb(j) is the matrix
% containing the boundary (resp. inteiror) faces of the 
% j-th refinement.
%
% Edge is a cell array.  Edge{j} is the matrix
% containing the edges of the
% j-th refinement.
%
% Vp (resp. Vn) is a cell array. Vp{j} is the matrix
% containing the vertices (resp. not) corresponding to the
% dofs of the j-th refinement.
%
[L, Vp{1}, Vn{1}]=telabel(T0,[],[]);

[Fb{1},Fi{1}]=facelabel(L);

Edge{1}=edgelabel(L);

[rowT0, colT0]=size(T0);

S=reshape(L',4,4*rowT0);
[rowS,colS]=size(S);
%
T{1}=sort(L(:,[4 8 12 16])')';
%
for j=2:k
    R=teurefine(L);
    
    [L,Vp{j},Vn{j}]=telabel(R,Vp{j-1},Vn{j-1});
    
    [Fb{j},Fi{j}]=facelabel(L);
    
    Edge{j}=edgelabel(L);
    
    T{j}=sort(L(:,[4 8 12 16])')';
end