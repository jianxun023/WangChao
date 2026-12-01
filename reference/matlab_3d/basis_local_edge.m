 function result = basis_local_edge( vertice, TT, basis_index, der_deg, family )
% Chao Wang, 08/07/2021.
% This is for the local basis functions of tetrahedron FE.

% coordinate at Gauss point
x = vertice(1);
y = vertice(2);
z = vertice(3);

% lambdai = ai + bi*x + ci*y + di*z;
a1 = TT(1,1); b1 = TT(2,1); c1 = TT(3,1); d1 = TT(4,1);
a2 = TT(1,2); b2 = TT(2,2); c2 = TT(3,2); d2 = TT(4,2);
a3 = TT(1,3); b3 = TT(2,3); c3 = TT(3,3); d3 = TT(4,3);
a4 = TT(1,4); b4 = TT(2,4); c4 = TT(3,4); d4 = TT(4,4);

lambda1 = (a1+b1*x+c1*y+d1*z);
lambda2 = (a2+b2*x+c2*y+d2*z);
lambda3 = (a3+b3*x+c3*y+d3*z);
lambda4 = (a4+b4*x+c4*y+d4*z);

gradlamda1 = [b1; c1; d1];
gradlamda2 = [b2; c2; d2];
gradlamda3 = [b3; c3; d3];
gradlamda4 = [b4; c4; d4];

if family == 1

    if der_deg == 0

        if basis_index == 1
            result = lambda1*gradlamda2 - lambda2*gradlamda1;
        elseif basis_index == 2
            result = lambda1*gradlamda3 - lambda3*gradlamda1;
        elseif basis_index == 3
            result = lambda1*gradlamda4 - lambda4*gradlamda1;
        elseif basis_index == 4
            result = lambda2*gradlamda3 - lambda3*gradlamda2;
        elseif basis_index == 5
            result = lambda2*gradlamda4 - lambda4*gradlamda2;
        elseif basis_index == 6
            result = lambda3*gradlamda4 - lambda4*gradlamda3;
        end
        
    elseif der_deg == 1

        if basis_index == 1
            result = 2*cross(gradlamda1,gradlamda2);
        elseif basis_index == 2
            result = 2*cross(gradlamda1,gradlamda3);
        elseif basis_index == 3
            result = 2*cross(gradlamda1,gradlamda4);
        elseif basis_index == 4
            result = 2*cross(gradlamda2,gradlamda3);
        elseif basis_index == 5
            result = 2*cross(gradlamda2,gradlamda4);
        elseif basis_index == 6
            result = 2*cross(gradlamda3,gradlamda4);
        end

    end


elseif family == 2
% der_deg==1 means \curl\phi
% der_deg==2 means \curl\curl\phi
% Here, we use the Ahagon's element
% \phi_ij = \lamda_i*(-1+4*\lamda_i)*gradlamda_j + \lamda_j*(1-4*\lamda_i)*gradlamda_i
% \phi_ijk = 4*\lamda_i\lamda_j\gradlamda_k - 4*\lamda_j\lamda_k\gradlamda_i

    if der_deg == 0
    
        if basis_index == 1 
            result = (4*lambda1-1)*(lambda1*gradlamda2 - lambda2*gradlamda1);
        elseif basis_index == 2
            result = -(4*lambda2-1)*(lambda2*gradlamda1 - lambda1*gradlamda2);
        elseif basis_index == 3
            result = (4*lambda1-1)*(lambda1*gradlamda3 - lambda3*gradlamda1);
        elseif basis_index == 4
            result = -(4*lambda3-1)*(lambda3*gradlamda1 - lambda1*gradlamda3);
        elseif basis_index == 5
            result = (4*lambda1-1)*(lambda1*gradlamda4 - lambda4*gradlamda1);
        elseif basis_index == 6
            result = -(4*lambda4-1)*(lambda4*gradlamda1 - lambda1*gradlamda4);
        elseif basis_index == 7
            result = (4*lambda2-1)*(lambda2*gradlamda3 - lambda3*gradlamda2);
        elseif basis_index == 8
            result = -(4*lambda3-1)*(lambda3*gradlamda2 - lambda2*gradlamda3);
        elseif basis_index == 9
            result = (4*lambda2-1)*(lambda2*gradlamda4 - lambda4*gradlamda2);
        elseif basis_index == 10
            result = -(4*lambda4-1)*(lambda4*gradlamda2 - lambda2*gradlamda4);
        elseif basis_index == 11
            result = (4*lambda3-1)*(lambda3*gradlamda4 - lambda4*gradlamda3);
        elseif basis_index == 12
            result = -(4*lambda4-1)*(lambda4*gradlamda3 - lambda3*gradlamda4);
        elseif basis_index == 13
            result = 4*lambda2*(lambda1*gradlamda3 - lambda3*gradlamda1);
        elseif basis_index == 14
            result = 4*lambda1*(lambda3*gradlamda2 - lambda2*gradlamda3);
        elseif basis_index == 15
            result = 4*lambda2*(lambda1*gradlamda4 - lambda4*gradlamda1);
        elseif basis_index == 16
            result = 4*lambda1*(lambda4*gradlamda2 - lambda2*gradlamda4);
        elseif basis_index == 17
            result = 4*lambda3*(lambda1*gradlamda4 - lambda4*gradlamda1);
        elseif basis_index == 18
            result = 4*lambda1*(lambda4*gradlamda3 - lambda3*gradlamda4);
        elseif basis_index == 19
            result = 4*lambda3*(lambda2*gradlamda4 - lambda4*gradlamda2);
        elseif basis_index == 20
            result = 4*lambda2*(lambda4*gradlamda3 - lambda3*gradlamda4);
        end
        
    elseif der_deg ==1
    
        if basis_index == 1
            result = (-2+12*lambda1)*cross(gradlamda1,gradlamda2);
        elseif basis_index == 2
            result = -(-2+12*lambda2)*cross(gradlamda2,gradlamda1);
        elseif basis_index == 3
            result = (-2+12*lambda1)*cross(gradlamda1,gradlamda3);
        elseif basis_index == 4
            result = -(-2+12*lambda3)*cross(gradlamda3,gradlamda1);
        elseif basis_index == 5
            result = (-2+12*lambda1)*cross(gradlamda1,gradlamda4);
        elseif basis_index == 6
            result = -(-2+12*lambda4)*cross(gradlamda4,gradlamda1);
        elseif basis_index == 7
            result = (-2+12*lambda2)*cross(gradlamda2,gradlamda3);
        elseif basis_index == 8
            result = -(-2+12*lambda3)*cross(gradlamda3,gradlamda2);
        elseif basis_index == 9
            result = (-2+12*lambda2)*cross(gradlamda2,gradlamda4);
        elseif basis_index == 10
            result = -(-2+12*lambda4)*cross(gradlamda4,gradlamda2);
        elseif basis_index == 11
            result = (-2+12*lambda3)*cross(gradlamda3,gradlamda4);
        elseif basis_index == 12
            result = -(-2+12*lambda4)*cross(gradlamda4,gradlamda3);
        elseif basis_index == 13
            result = 4*lambda1*cross(gradlamda2,gradlamda3) - 8*lambda2*cross(gradlamda3,gradlamda1) + 4*lambda3*cross(gradlamda1,gradlamda2);
        elseif basis_index == 14
            result = 4*lambda3*cross(gradlamda1,gradlamda2) - 8*lambda1*cross(gradlamda2,gradlamda3) + 4*lambda2*cross(gradlamda3,gradlamda1);
        elseif basis_index == 15
            result = 4*lambda1*cross(gradlamda2,gradlamda4) - 8*lambda2*cross(gradlamda4,gradlamda1) + 4*lambda4*cross(gradlamda1,gradlamda2);
        elseif basis_index == 16
            result = 4*lambda4*cross(gradlamda1,gradlamda2) - 8*lambda1*cross(gradlamda2,gradlamda4) + 4*lambda2*cross(gradlamda4,gradlamda1);
        elseif basis_index == 17
            result = 4*lambda1*cross(gradlamda3,gradlamda4) - 8*lambda3*cross(gradlamda4,gradlamda1) + 4*lambda4*cross(gradlamda1,gradlamda3);
        elseif basis_index == 18
            result = 4*lambda4*cross(gradlamda1,gradlamda3) - 8*lambda1*cross(gradlamda3,gradlamda4) + 4*lambda3*cross(gradlamda4,gradlamda1);
        elseif basis_index == 19
            result = 4*lambda2*cross(gradlamda3,gradlamda4) - 8*lambda3*cross(gradlamda4,gradlamda2) + 4*lambda4*cross(gradlamda2,gradlamda3);
        elseif basis_index == 20
            result = 4*lambda4*cross(gradlamda2,gradlamda3) - 8*lambda2*cross(gradlamda3,gradlamda4) + 4*lambda3*cross(gradlamda4,gradlamda2);
        end
    
    elseif der_deg ==2
    
        if basis_index == 1
            result = 12*cross(gradlamda1,cross(gradlamda1,gradlamda2));
        elseif basis_index == 2
            result = -12*cross(gradlamda2,cross(gradlamda2,gradlamda1));
        elseif basis_index == 3
            result = 12*cross(gradlamda1,cross(gradlamda1,gradlamda3));
        elseif basis_index == 4
            result = -12*cross(gradlamda3,cross(gradlamda3,gradlamda1));
        elseif basis_index == 5
            result = 12*cross(gradlamda1,cross(gradlamda1,gradlamda4));
        elseif basis_index == 6
            result = -12*cross(gradlamda4,cross(gradlamda4,gradlamda1));
        elseif basis_index == 7
            result = 12*cross(gradlamda2,cross(gradlamda2,gradlamda3));
        elseif basis_index == 8
            result = -12*cross(gradlamda3,cross(gradlamda3,gradlamda2));
        elseif basis_index == 9
            result = 12*cross(gradlamda2,cross(gradlamda2,gradlamda4));
        elseif basis_index == 10
            result = -12*cross(gradlamda4,cross(gradlamda4,gradlamda2));
        elseif basis_index == 11
            result = 12*cross(gradlamda3,cross(gradlamda3,gradlamda4));
        elseif basis_index == 12
            result = -12*cross(gradlamda4,cross(gradlamda4,gradlamda3));
        elseif basis_index == 13
            result = 4*cross(gradlamda1,cross(gradlamda2,gradlamda3)) - 8*cross(gradlamda2,cross(gradlamda3,gradlamda1)) + 4*cross(gradlamda3,cross(gradlamda1,gradlamda2));
        elseif basis_index == 14
            result = 4*cross(gradlamda3,cross(gradlamda1,gradlamda2)) - 8*cross(gradlamda1,cross(gradlamda2,gradlamda3)) + 4*cross(gradlamda2,cross(gradlamda3,gradlamda1));
        elseif basis_index == 15
            result = 4*cross(gradlamda1,cross(gradlamda2,gradlamda4)) - 8*cross(gradlamda2,cross(gradlamda4,gradlamda1)) + 4*cross(gradlamda4,cross(gradlamda1,gradlamda2));
        elseif basis_index == 16
            result = 4*cross(gradlamda4,cross(gradlamda1,gradlamda2)) - 8*cross(gradlamda1,cross(gradlamda2,gradlamda4)) + 4*cross(gradlamda2,cross(gradlamda4,gradlamda1));
        elseif basis_index == 17
            result = 4*cross(gradlamda1,cross(gradlamda3,gradlamda4)) - 8*cross(gradlamda3,cross(gradlamda4,gradlamda1)) + 4*cross(gradlamda4,cross(gradlamda1,gradlamda3));
        elseif basis_index == 18
            result = 4*cross(gradlamda4,cross(gradlamda1,gradlamda3)) - 8*cross(gradlamda1,cross(gradlamda3,gradlamda4)) + 4*cross(gradlamda3,cross(gradlamda4,gradlamda1));
        elseif basis_index == 19
            result = 4*cross(gradlamda2,cross(gradlamda3,gradlamda4)) - 8*cross(gradlamda3,cross(gradlamda4,gradlamda2)) + 4*cross(gradlamda4,cross(gradlamda2,gradlamda3));
        elseif basis_index == 20
            result = 4*cross(gradlamda4,cross(gradlamda2,gradlamda3)) - 8*cross(gradlamda2,cross(gradlamda3,gradlamda4)) + 4*cross(gradlamda3,cross(gradlamda4,gradlamda2));
        end
    
    end

end
    
    
    