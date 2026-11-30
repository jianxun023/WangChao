function Mat_loc = Matr_loc_edge(T_triangle, vertices_triangle, Gweight_local, Gpoint_local, trial_der_deg, test_der_deg, local_dof)
% by Wang Chao on Jan 9 2024

N = length(Gweight_local);
Mat_loc = zeros(local_dof,local_dof);

for i = 1:local_dof  % for trial
        
    for j = 1:local_dof % for test
        
        for k = 1:N
            
            % compute the value of trial FE basis function at Gauss point k
            trial_local_basis = tri_local_basis_edge(T_triangle, vertices_triangle, Gpoint_local(k,:), i, trial_der_deg);
            % compute the value of test FE basis function at Gauss point k
            test_local_basis = tri_local_basis_edge(T_triangle, vertices_triangle, Gpoint_local(k,:), j, test_der_deg);
    
            temp =  trial_local_basis' * test_local_basis;
            
            Mat_loc(j,i) = Mat_loc(j,i) + Gweight_local(k) * temp;
            
        end
            
    end
        
end