function Mat_loc = Matr_loc_curl2( vertices, T, m,n,Gweight_local, Gpoint_local, order, loc_dof )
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

Gpn = length(Gweight_local);
Mat_loc = zeros(loc_dof,loc_dof);

for i=1:Gpn

    x = Gpoint_local(i,1); y = Gpoint_local(i,2); z = Gpoint_local(i,3);

    [u1,u2,u3,curlu1,curlu2,curlu3,curlcurlu1,curlcurlu2,curlcurlu3] = basis_u_curl2(x,y,z,vertices',T, m,n);

    if order == 0

       u = [u1 u2 u3];

    elseif order==1
       
        u = [curlu1 curlu2 curlu3];

    elseif order==2
        
        u = [curlcurlu1 curlcurlu2 curlcurlu3];

    end

    Mat_loc = Mat_loc + u*u'.*Gweight_local(i);

end

end
