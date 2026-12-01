function [t1, t2, t3, t4] = getCoefficient(vertices)
% t1=[a1,b1,c1,d1]^T; t2=[a2,b2,c2,d2]^T; 
% t3=[a3,b3,c3,d3]^T; t4=[a4,b4,c4,d4]^T;

D = [[1 1 1 1]', vertices];
t1 = D \ [1; 0; 0; 0];
t2 = D \ [0; 1; 0; 0];
t3 = D \ [0; 0; 1; 0];
t4 = D \ [0; 0; 0; 1];