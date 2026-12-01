function Mat_loc = Matr_locLagrw(TT, Gweight_local, Gpoint_local, trial_der_deg, test_der_deg,loc_dof_H1, family)
% Wang Chao Dec 6 2024

if family == 1
    loc_dof_edge = 6;
elseif family == 2
    loc_dof_edge =20;
end

Gpn = length(Gweight_local);
Mat_loc = zeros(loc_dof_H1,loc_dof_edge);


for i = 1:loc_dof_edge  % for trail 
        
    for j = 1:loc_dof_H1 % for test
        
         for k = 1:Gpn
    
             % compute the value of trial FE basis function at Gauss point k
             trial_local_basis = basis_local_edge(Gpoint_local(k,:), TT, i, trial_der_deg,family);
             % compute the value of test FE basis function at Gauss point k
             test_local_basis = basis_local_H1(Gpoint_local(k,:), TT, j, test_der_deg);
    
             temp = trial_local_basis' * test_local_basis;
             
             Mat_loc(j,i) = Mat_loc(j,i) + Gweight_local(k)*temp;
    
         end

    end

end