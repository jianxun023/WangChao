function error = ErrorAnalyTs(fun_u,uh,T,Ei,Eb,Vp,Gpn,order,family,basis_type)
% Last modified by Chao Wang on 11/07/2022
% This function gives the error with the true solution exists.

layer = size(T,2);

error = zeros(1,layer);

if family == 1
    local_dof = 9;
elseif family == 2
    if basis_type == 2
        local_dof = 13;
    elseif basis_type == 3
        local_dof = 21;
    end
elseif family == 3
     local_dof = 6;
end

for i = 1:layer
    
    N_ele = size(T{i},1);

    for j = 1:N_ele
    
        vertices = Vp{i}(T{i}(j,:),:);
        
        GI = find_GlobNum(T{i}, Ei{i}, Eb{i}, Vp{i}, j, family, basis_type);
        
        uh_dof = uh{i}(GI);
    
        error_loc = ErrorLocTs( uh_dof, T{i}(j,:),vertices, fun_u, local_dof, Gpn, order, family, basis_type);

        error(i) = error(i) + error_loc;
    
    end
    
    error(i) = sqrt(error(i));
    
end