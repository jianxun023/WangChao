function N = IndRefN(x,y,z)
% Chao Wang, Jan/08/2024
% This function gives the value for the index of refraction N.

% case 1
N(1,1) = 16;
N(1,2) = 0;
N(1,3) = 0;
N(2,1) = 0;
N(2,2) = 16;
N(2,3) = 0;
N(3,1) = 0;
N(3,2) = 0;
N(3,3) =16;
% 
% % case 2
% N(1,1) = 16;
% N(1,2) = 1;
% N(1,3) = 0;
% N(2,1) = 1;
% N(2,2) = 16;
% N(2,3) = 0;
% N(3,1) = 0;
% N(3,2) = 0;
% N(3,3) = 14;

% % case 3
% N(1,1) = 16;
% N(1,2) = x;
% N(1,3) = y;
% N(2,1) = x;
% N(2,2) = 16;
% N(2,3) = z;
% N(3,1) = y;
% N(3,2) = z;
% N(3,3) = 14;