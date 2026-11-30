function r=tri_local_basisH1(vertices,Gpoint_loc,basis_type,basis_index,der_deg_x,der_deg_y)
% Chao Wang, 24/06/2021.
% This is for the local basis functions of triangular FE.
% x,y: the coordinates of the point where we want to evaluate the local FE basis function.
% left_lower_point: The coordinates of the left-lower vertice of the current element whose FE local basis we are evaluating. 
% h_partition: the step size of the partition.
% basis_type: the type of the FE.
% basis_type=1:2D linear FE.
% basis_type=2:2D Lagrange quadratic FE.
% basis_index: the index of basis function to specify which basis function we want to use.
% derivative_degree_x:the derivative degree of the FE basis function with respect to x.
% derivative_degree_y:the derivative degree of the FE basis function with respect to y.

% J is the Jacobi matrix of the affine mapping, which has four elememts J_11, J_12, J_21, J_22.
% J_det is the determinant of J.
% x_hat,y_hat: the '\hat{x}' and '\hat{y}' in the affine mapping, which are for the coordinates of
% the reference element(see my "Notes for tool box of standard triangular FE" section 1-3).

% More explanation is in my "Notes for tool box of standard triangular FE" section 1-4.

x=Gpoint_loc(1); y=Gpoint_loc(2);

J_11=vertices(2,1)-vertices(1,1);
J_12=vertices(3,1)-vertices(1,1);
J_21=vertices(2,2)-vertices(1,2);
J_22=vertices(3,2)-vertices(1,2);
J_det=J_11*J_22-J_12*J_21;

x_hat=(J_22*(x-vertices(1,1))-J_12*(y-vertices(1,2)))/J_det; % J_det = 2Area
y_hat=(-J_21*(x-vertices(1,1))+J_11*(y-vertices(1,2)))/J_det;

if der_deg_x == 0 && der_deg_y == 0
    r=tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,0,0);
elseif der_deg_x == 1 && der_deg_y == 0
    r=(tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,1,0)*J_22+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,0,1)*(-J_21))/J_det;
elseif der_deg_x == 0 && der_deg_y == 1
    r=(tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,1,0)*(-J_12)+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,0,1)*J_11)/J_det;
elseif der_deg_x == 2 && der_deg_y == 0
    r=(tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,2,0)*J_22^2+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,0,2)*J_21^2+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,1,1)*(-2*J_21*J_22))/J_det^2;
elseif der_deg_x == 0 && der_deg_y == 2
    r=(tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,2,0)*J_12^2+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,0,2)*J_11^2+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,1,1)*(-2*J_11*J_12))/J_det^2;
elseif der_deg_x == 1 && der_deg_y == 1
    r=(tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,2,0)*(-J_22*J_12)+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,0,2)*(-J_21*J_11)+tri_ref_basisH1(x_hat,y_hat,basis_type,basis_index,1,1)*(J_21*J_12+J_11*J_22))/J_det^2;
end