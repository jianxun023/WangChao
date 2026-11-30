function result = ErrorLocTs( uh_dof, T_ele,vertices, fun_u, local_dof, Gpn, order, family, basis_type)
% Last modified by Chao Wang on 11/07/2022
% This function gives the error on one element.

result = 0;

x1 = vertices(1,1);
y1 = vertices(1,2);
x2 = vertices(2,1);
y2 = vertices(2,2);
x3 = vertices(3,1);
y3 = vertices(3,2);

[Gweight_ref_tri,Gpoint_ref_tri] = Gauss_ref_tri(Gpn);

[ Gweight_local, Gpoint_local ] = Gauss_local_tri(Gweight_ref_tri, Gpoint_ref_tri, vertices);

N = length(Gweight_local); % number of Gaussian point

for i = 1:N
    uh_xy = zeros(2,1);
    u_xy = feval(fun_u, Gpoint_local(i,1), Gpoint_local(i,2));
    
    for j = 1:local_dof % 
            
        trial_local_basis = tri_local_basis(T_ele, vertices, Gpoint_local(i,:), j, order, family, basis_type);
            
        temp_uh_xy = trial_local_basis * uh_dof(j);
        % u_xy = trial_local_basis * u_loc(j);
            
        uh_xy = uh_xy + temp_uh_xy;

    end
    
    temp = Gweight_local(i)*sum(abs(uh_xy'-u_xy').^2);
            
    result = result + temp;
end