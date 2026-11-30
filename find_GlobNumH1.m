function GI = find_GlobNumH1(T, TC, n, basis_type)
% Last modified: Chao Wang, 27/03/2024
% This function gives the global number for the n-th element
% n is the n-th element

if basis_type==1

   LI=find(T(n,:)>0);
   GI=T(n,LI);

elseif basis_type==2

   LI=find(T(n,:)>0);
   GI=T(n,LI);
   GI=[GI TC(n,:)];

end