function Mat_loc = Matr_locLagru(TT, vertices, T, m, n,Gweight_local, Gpoint_local, order_trail, order_test, loc_dof_curl2, loc_dof_H1)
% Wang Chao Dec 6 2024

Gpn = length(Gweight_local);
Mat_loc = zeros(loc_dof_H1,loc_dof_curl2);

for k=1:Gpn

    x = Gpoint_local(k,1); y = Gpoint_local(k,2); z = Gpoint_local(k,3);

    [u1,u2,u3,curlu1,curlu2,curlu3,curlcurlu1,curlcurlu2,curlcurlu3] = basis_u(x,y,z,vertices',T, m,n);

    if order_trail == 0
        u_trail = [u1 u2 u3];
    elseif order_trail == 1
        u_trail = [curlu1 curlu2 curlu3];
    elseif order_trail == 2
        u_trail = [curlcurlu1 curlcurlu2 curlcurlu3];
    end

    for i = 1:loc_dof_curl2 % for trail
        for j = 1:loc_dof_H1 % for test

            u_test = basis_local_H1(Gpoint_local(k,:), TT, j, order_test);

            temp = u_trail(i,:)*u_test*Gweight_local(k);

            Mat_loc(j,i) = Mat_loc(j,i) + temp;

        end
    end

end

end
