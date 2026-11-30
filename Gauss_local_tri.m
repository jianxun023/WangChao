function [Gweight_local_tri,Gpoint_local_tri]=Gauss_local_tri(Gweight_ref_tri,Gpoint_ref_tri,vertices_triangle)
% Last modified by Chao Wang, 11/01/2022.
% Generate the Gauss coefficients and Gauss points on the local triangle by using affine tranformation
% vertices_triangle: the coordinates of the vertices of the local triangle 
% Gauss_coefficient_local_triangle,Gauss_point_local_triangle:the Gauss coefficients and Gauss points on the local triangle.

x1 = vertices_triangle(1,1);
y1 = vertices_triangle(1,2);
x2 = vertices_triangle(2,1);
y2 = vertices_triangle(2,2);
x3 = vertices_triangle(3,1);
y3  =vertices_triangle(3,2);
Jacobi = abs(det([1 x1 y1; 1 x2 y2; 1 x3 y3]));
% Gweight_ref_tri,Gpoint_ref_tri: the Gauss coefficients and Gauss points on the reference triangle
Gweight_local_tri = Gweight_ref_tri*Jacobi;
Gpoint_local_tri(:,1) = x1+(x2-x1)*Gpoint_ref_tri(:,1)+(x3-x1)*Gpoint_ref_tri(:,2);
Gpoint_local_tri(:,2) = y1+(y2-y1)*Gpoint_ref_tri(:,1)+(y3-y1)*Gpoint_ref_tri(:,2);