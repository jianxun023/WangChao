function Mat_loc = MatrMixNminI_loc(T_triangle, vertices_triangle, Gweight_local, Gpoint_local, trial_der_deg, test_der_deg, local_dof_curl2, local_dof_edge, family, basis_type)
% by Wang Chao on Jan 10 2024
%
N = length(Gweight_local);
Mat_loc = zeros(local_dof_edge,local_dof_curl2);

for i = 1:local_dof_curl2  % for trial
        
    for j = 1:local_dof_edge % for test
        
        for k = 1:N
            
            % compute the value of trial FE basis function at Gauss point k
            trial_local_basis = tri_local_basis_curl2(T_triangle, vertices_triangle, Gpoint_local(k,:), i, trial_der_deg, family, basis_type);
            % compute the value of test FE basis function at Gauss point k
            test_local_basis = tri_local_basis_edge(T_triangle, vertices_triangle, Gpoint_local(k,:), j, test_der_deg);
    
            NIF = IndRefN(Gpoint_local(k,1), Gpoint_local(k,2));
            M = inv(NIF-eye(2));
            
            temp =  (NIF*M*trial_local_basis)' * (test_local_basis);
            
            Mat_loc(j,i) = Mat_loc(j,i) + Gweight_local(k) * temp;
            
        end
            
    end
        
end