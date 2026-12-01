function [Gweight_local_tetra,Gpoint_local_tetra] = Gauss_local_tetra(Gweight_ref_tetra,Gpoint_ref_tetra,vertices_tetra)
% Chao Wang, 26/06/2021.
% Generate the Gauss coefficients and Gauss points on the local tetrahedron by using affine tranformation
% vertices_tetra: the coordinates of the vertices of the local etrahedron 
% Gauss_coefficient_local_tetra,Gauss_point_local_tetra:the Gauss weights and Gauss points on the local tetrahedron.

x1 = vertices_tetra(1,1);
y1 = vertices_tetra(1,2);
z1 = vertices_tetra(1,3);
x2 = vertices_tetra(2,1);
y2 = vertices_tetra(2,2);
z2 = vertices_tetra(2,3);
x3 = vertices_tetra(3,1);
y3 = vertices_tetra(3,2);
z3 = vertices_tetra(3,3);
x4 = vertices_tetra(4,1);
y4 = vertices_tetra(4,2);
z4 = vertices_tetra(4,3);

% Jacobi = abs(det([x2-x1, x3-x1, x4-x1; y2-y1, y3-y1, y4-y1; z2-z1, z3-z1, z4-z1]));
Jacobi = abs(det([1 x1 y1 z1; 1 x2 y2 z2; 1 x3 y3 z3; 1 x4 y4 z4]));
Gweight_local_tetra = Jacobi*Gweight_ref_tetra;
Gpoint_local_tetra(:,1) = x1+(x2-x1)*Gpoint_ref_tetra(:,1)+(x3-x1)*Gpoint_ref_tetra(:,2)+(x4-x1)*Gpoint_ref_tetra(:,3);
Gpoint_local_tetra(:,2) = y1+(y2-y1)*Gpoint_ref_tetra(:,1)+(y3-y1)*Gpoint_ref_tetra(:,2)+(y4-y1)*Gpoint_ref_tetra(:,3);
Gpoint_local_tetra(:,3) = z1+(z2-z1)*Gpoint_ref_tetra(:,1)+(z3-z1)*Gpoint_ref_tetra(:,2)+(z4-z1)*Gpoint_ref_tetra(:,3);

