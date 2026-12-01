function result = basis_local_H1(vertice, TT, basis_index, der_deg)
% Wang Chao Dec 6 2024
% coordinate at Gauss point
x = vertice(1);
y = vertice(2);
z = vertice(3);

% phi_i = ai + bi*x + ci*y + di*z;
a1 = TT(1,1); b1 = TT(2,1); c1 = TT(3,1); d1 = TT(4,1);
a2 = TT(1,2); b2 = TT(2,2); c2 = TT(3,2); d2 = TT(4,2);
a3 = TT(1,3); b3 = TT(2,3); c3 = TT(3,3); d3 = TT(4,3);
a4 = TT(1,4); b4 = TT(2,4); c4 = TT(3,4); d4 = TT(4,4);

phi1 = (a1+b1*x+c1*y+d1*z);
phi2 = (a2+b2*x+c2*y+d2*z);
phi3 = (a3+b3*x+c3*y+d3*z);
phi4 = (a4+b4*x+c4*y+d4*z);

gradphi1 = [b1; c1; d1];
gradphi2 = [b2; c2; d2];
gradphi3 = [b3; c3; d3];
gradphi4 = [b4; c4; d4];

if der_deg == 0
    
    if basis_index == 1
        result = phi1;
    elseif basis_index == 2
        result = phi2;
    elseif basis_index == 3
        result = phi3;
    elseif basis_index == 4
        result = phi4;
    end

elseif der_deg == 1

    if basis_index == 1
        result = gradphi1;
    elseif basis_index == 2
        result = gradphi2;
    elseif basis_index == 3
        result = gradphi3;
    elseif basis_index == 4
        result = gradphi4;
    end

end


 