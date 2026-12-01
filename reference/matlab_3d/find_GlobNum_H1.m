function GI = find_GlobNum_H1(T, n)
% Wang Chao on Dec 6 2024

% if basis_type==1

   LI=find(T(n,:)>0);
   GI=T(n,LI);

% elseif basis_type==2
% 
%    LI=find(T(n,:)>0);
%    GI=T(n,LI);
%    GI=[GI TC(n,:)];
% 
% end