function Mat_loc = Matr_locMix_NminI(TT, vertices, T, m,n,Gweight_local, Gpoint_local, order_trail, order_test, familycurl2, familyEdge )
% Chao Wang, Dec 5 2024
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
if familycurl2 == 1
    loc_dof_curl2 = 315;
elseif familycurl2 == 2
    loc_dof_curl2 = 18;
end

if familyEdge == 1
    loc_dof_edge = 6;
elseif familyEdge == 2
    loc_dof_edge = 20;
end

Gpn = length(Gweight_local);
Mat_loc = zeros(loc_dof_edge,loc_dof_curl2);

for k=1:Gpn

    x = Gpoint_local(k,1); y = Gpoint_local(k,2); z = Gpoint_local(k,3);

    [u1,u2,u3,curlu1,curlu2,curlu3,curlcurlu1,curlcurlu2,curlcurlu3] = basis_u(x,y,z,vertices',T, m,n);

    if order_test == 0
        u_trail = [u1 u2 u3];
    elseif order_test == 1
        u_trail = [curlu1 curlu2 curlu3];
    elseif order_test == 2
        u_trail = [curlcurlu1 curlcurlu2 curlcurlu3];
    end

    NIF = IndRefN(Gpoint_local(k,1), Gpoint_local(k,2), Gpoint_local(k,3));
    M = inv(NIF-eye(3));

    for i =1:loc_dof_curl2 % for trail
        for j =1:loc_dof_edge % for test

            u_test = basis_local_edge(Gpoint_local(k,:), TT, j, order_trail,familyEdge);

            temp = (M*NIF*u_trail(i,:)')'*u_test*Gweight_local(k);

            Mat_loc(j,i) = Mat_loc(j,i) + temp;

        end
    end

end

end
