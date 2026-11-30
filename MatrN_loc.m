function Mat_loc = MatrN_loc(T_triangle, vertices_triangle, Gweight_local, Gpoint_local, trial_der_deg, test_der_deg, local_dof, family, basis_type)
% Last modified by Chao Wang, Jan 8 2024.
% Use Gauss quadrature to compute a volume integral on a local element T for a matrix.
% The integrand of the volume integral must be in the following format:
% a trial FE basis function(or its derivatives) * a test FE basis function (or its derivatives).

% Gweight_local,Gpoint_local:the Gauss weights and Gauss points on the triangular element T.
% trial_basis_index: the index of trial FE basis function to specify which trial FE basis function we want to use.
% test_basis_index: the index of test FE basis function to specify which test FE basis function we want to use.
% trial_der_deg=0,1,2: zero,first,second order curl for trial function, respectively.
% test_der_deg=0,1,2: zero,first,second order curl for test function, respectively.

% Gpn: the number of the Gauss points of the Gauss quadrature we are using.
%  trial_basis_index:i 
%  test_basis_index:j

N = length(Gweight_local);
Mat_loc = zeros(local_dof,local_dof);

for i = 1:local_dof  % for trial
        
    for j = 1:local_dof % for test
        
        for k = 1:N
            
            % compute the value of trial FE basis function at Gauss point k
            trial_local_basis = tri_local_basis_curl2(T_triangle, vertices_triangle, Gpoint_local(k,:), i, trial_der_deg, family, basis_type);
            % compute the value of test FE basis function at Gauss point k
            test_local_basis = tri_local_basis_curl2(T_triangle, vertices_triangle, Gpoint_local(k,:), j, test_der_deg, family, basis_type);
    
            NIF = IndRefN(Gpoint_local(k,1), Gpoint_local(k,2));

            M = inv(NIF-eye(2));
            
            temp =  ( M*trial_local_basis )' * (NIF*test_local_basis);
            
            Mat_loc(j,i) = Mat_loc(j,i) + Gweight_local(k) * temp;
            
        end
            
    end
        
end
