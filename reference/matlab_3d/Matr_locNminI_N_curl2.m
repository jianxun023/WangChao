function Mat_loc = Matr_locNminI_N_curl2( vertices, T, m,n,Gweight_local, Gpoint_local, order_trial, order_test, family)
% Chao Wang, 03/05/2021.
% Use Gauss quadrature to compute a volume integral on a local tetrahedron element T for a matrix.
% The integrand of the volume integral must be in the following format:
% a trial FE basis function(or its derivatives) * a test FE basis function (or its derivatives).

% Gweight_local,Gpoint_local:the Gauss weights and Gauss points on the triangular element T.
% trial_basis_index: the index of trial FE basis function to specify which trial FE basis function we want to use.
% test_basis_index: the index of test FE basis function to specify which test FE basis function we want to use.
% trial_der_deg=0,1,2: zero,first,second order curl for trial function, respectively.
% test_der_deg=0,1,2: zero,first,second order curl for test function, respectively.
% TT is the coefficients for the basis functions

% Gpn: the number of the Gauss points of the Gauss quadrature we are using.

if family == 1
    loc_dof = 315;
elseif family == 2
    loc_dof =18;
end

Gpn = length(Gweight_local);
Mat_loc = zeros(loc_dof,loc_dof);

for k=1:Gpn

    x = Gpoint_local(k,1); y = Gpoint_local(k,2); z = Gpoint_local(k,3);

    [u1,u2,u3,curlu1,curlu2,curlu3,curlcurlu1,curlcurlu2,curlcurlu3] = basis_u_curl2(x,y,z,vertices',T, m,n);

    if order_trial == 0
        u_trail = [u1 u2 u3];
    elseif order_trial == 1
        u_trail = [curlu1 curlu2 curlu3];
    elseif order_trial == 2
        u_trail = [curlcurlu1 curlcurlu2 curlcurlu3];
    end

    if order_test == 0
        u_test = [u1 u2 u3];
    elseif order_test == 1
        u_test = [curlu1 curlu2 curlu3];
    elseif order_test == 2
        u_test = [curlcurlu1 curlcurlu2 curlcurlu3];
    end

    NIF = IndRefN(Gpoint_local(k,1), Gpoint_local(k,2), Gpoint_local(k,3));
    M = inv(NIF-eye(3));

    for i =1:loc_dof % for trail
        for j =1:loc_dof % for test
            temp = (M*u_trail(i,:)')'*(NIF*u_test(j,:)')*Gweight_local(k);
            Mat_loc(j,i) = Mat_loc(j,i) + temp;
        end
    end

end

end
