function Mat_loc = Matr_locSPu(T_triangle, vertices_triangle, Gweight_local, Gpoint_local, trial_der_deg, test_der_deg, local_dof_trail,local_dof_test, family, basis_type,basis_typeH1)
% Last modified by Chao Wang, 11/02/2022.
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
Mat_loc = zeros(local_dof_test,local_dof_trail);

for i = 1:local_dof_trail  % for trial
        
    for j = 1:local_dof_test % for test
        
        for k = 1:N
            
            % compute the value of trial FE basis function at Gauss point k
            trial_local_basis = tri_local_basis_curl2(T_triangle, vertices_triangle, Gpoint_local(k,:), i, trial_der_deg, family, basis_type);
            % compute the value of test FE basis function at Gauss point k  
            test_local_basis(1,1) = tri_local_basisH1(vertices_triangle, Gpoint_local(k,:),basis_typeH1,j,test_der_deg,0);
            test_local_basis(2,1) = tri_local_basisH1(vertices_triangle, Gpoint_local(k,:),basis_typeH1,j,0,test_der_deg);
    
            temp =  trial_local_basis' * test_local_basis;
            
            Mat_loc(j,i) = Mat_loc(j,i) +Gweight_local(k) * temp;
            
        end
            
    end
        
end
