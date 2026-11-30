function N = IndRefN(x,y)
% Chao Wang, Jan/08/2024
% This function gives the value for the index of refraction N.

% % case 1
N(1,1) = 16;
N(1,2) = 0;
N(2,1) = 0;
N(2,2) =16;
% % 
% case 2
% N(1,1) = 8+x-y;
% N(1,2) = 0;
% N(2,1) = 0;
% N(2,2) = 8+x-y;

% % case 3
% N(1,1) = 16;
% N(1,2) = x;
% N(2,1) = x;
% N(2,2) = 2;