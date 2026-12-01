function Mat_loc = Matr_loc_Edge(TT, Gweight_local, Gpoint_local,  trial_der_deg, test_der_deg, familyEdge )
% Chao Wang, 08/07/2021.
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

if familyEdge == 1
    loc_dof = 6;
elseif familyEdge == 2
    loc_dof = 20;
end

Gpn = length(Gweight_local);
Mat_loc = zeros(loc_dof,loc_dof);

for i = 1:loc_dof 
        
    for j = 1:loc_dof 
        
         for k = 1:Gpn
    
             % compute the value of trial FE basis function at Gauss point i
             trial_local_basis = basis_local_edge(Gpoint_local(k,:), TT, i, trial_der_deg, familyEdge);
             % compute the value of test FE basis function at Gauss point i
             test_local_basis = basis_local_edge(Gpoint_local(k,:), TT, j, test_der_deg, familyEdge);
    
             temp = trial_local_basis' * test_local_basis;
             
             Mat_loc(j,i) = Mat_loc(j,i) + Gweight_local(k)*temp;
    
         end

    end

end
