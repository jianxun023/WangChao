function result = tri_local_basis_curl2(T_triangle, vertices_triangle, Gpoint_loc, basis_index, der_deg, family, basis_type)
% last modified by Chao Wang, 11/02/2021
% This function gives the local basis function in X_h\subset H(curl^2)

a = zeros(3,1);
b = zeros(3,1);
c = zeros(3,1);

result = zeros(2,1);

x1 = vertices_triangle(1,1);
y1 = vertices_triangle(1,2);
x2 = vertices_triangle(2,1);
y2 = vertices_triangle(2,2);
x3 = vertices_triangle(3,1);
y3 = vertices_triangle(3,2);
x = Gpoint_loc(1);
y = Gpoint_loc(2);

Jacobi = det([1,x1,y1; 1,x2,y2;1,x3,y3])/2;

a(1)=x2*y3-x3*y2; a(2)=x3*y1-x1*y3; a(3)=x1*y2-x2*y1;
b(1)=y2-y3; b(2)=y3-y1; b(3)=y1-y2;
c(1)=x3-x2; c(2)=x1-x3; c(3)=x2-x1;

xhat = ( a(2)+b(2)*x+c(2)*y )/2/Jacobi;
yhat = ( a(3)+b(3)*x+c(3)*y )/2/Jacobi;

ver = [xhat, yhat];

B=[b(2),c(2);b(3),c(3)]/2/Jacobi;  
C=[c(3),-c(2);-b(3),b(2)];

if (basis_index-4)*(basis_index-10)==0
    if T_triangle(3)>T_triangle(2)
        seq = 1;
    else
        seq = -1;
    end
elseif (basis_index-5)*(basis_index-11)==0
    if T_triangle(1)>T_triangle(3)
        seq = 1;
    else
        seq = -1;
    end
elseif (basis_index-6)*(basis_index-12)==0
    if T_triangle(2)>T_triangle(1)
        seq = 1;
    else
        seq = -1;
    end
else
    seq = 1;
end

if (basis_index-1)*(basis_index-2)*(basis_index-3)*(basis_index-16)*(basis_index-17)*(basis_index-18)==0
    s = det(C);
else 
    s = 1;
end

result_temp = tri_ref_basis_curl2(ver, basis_index, der_deg, family, basis_type);
    
if family == 1
    if der_deg == 0
        result(1) =seq*(result_temp(1)*B(1,1)+result_temp(2)*B(2,1))*s;
        result(2) =seq*(result_temp(1)*B(1,2)+result_temp(2)*B(2,2))*s;
    elseif der_deg == 1
        result = seq*result_temp/det(C)*s;
    elseif der_deg == 2
        result(1) = seq*(result_temp(1)*C(1,1)+result_temp(2)*C(1,2))/det(C)/det(C)*s; 
        result(2) = seq*(result_temp(1)*C(2,1)+result_temp(2)*C(2,2))/det(C)/det(C)*s;
    end
elseif family == 2
    
    if basis_type == 2
        if der_deg == 0
            result(1) =seq*(result_temp(1)*B(1,1)+result_temp(2)*B(2,1))*s;
            result(2) =seq*(result_temp(1)*B(1,2)+result_temp(2)*B(2,2))*s;
        elseif der_deg == 1
            result = seq*result_temp/det(C)*s;
        elseif der_deg == 2
            result(1) = seq*(result_temp(1)*C(1,1)+result_temp(2)*C(1,2))/det(C)/det(C)*s;
            result(2) = seq*(result_temp(1)*C(2,1)+result_temp(2)*C(2,2))/det(C)/det(C)*s;
        end
    elseif basis_type == 3 
        if der_deg == 0
            result(1) = seq*(result_temp(1)*B(1,1)+result_temp(2)*B(2,1))*s;
            result(2) = seq*(result_temp(1)*B(1,2)+result_temp(2)*B(2,2))*s;
        elseif der_deg == 1
            result = seq*result_temp/det(C)*s;
        elseif der_deg == 2
            result(1) = seq*(result_temp(1)*C(1,1)+result_temp(2)*C(1,2))/det(C)/det(C)*s;
            result(2) = seq*(result_temp(1)*C(2,1)+result_temp(2)*C(2,2))/det(C)/det(C)*s;
        end
    end
    
elseif family == 3
    if der_deg == 0
        result(1) = seq*(result_temp(1)*B(1,1)+result_temp(2)*B(2,1))*s;
        result(2) = seq*(result_temp(1)*B(1,2)+result_temp(2)*B(2,2))*s;
    elseif der_deg == 1
        result = seq*result_temp/det(C)*s;
    elseif der_deg == 2
        result(1) = seq*(result_temp(1)*C(1,1)+result_temp(2)*C(1,2))/det(C)/det(C)*s;
        result(2) = seq*(result_temp(1)*C(2,1)+result_temp(2)*C(2,2))/det(C)/det(C)*s;
    end
end


