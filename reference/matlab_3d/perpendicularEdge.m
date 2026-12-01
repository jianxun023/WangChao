function [A,B] = perpendicularEdge(vertices,T,Edge)
% 03/05/2024 by Wang Chao
% This function gives two perpendicular vectors for each edge (6 totally)
% on each element.
t = getTengentEdge(vertices,T,Edge);

for i = 1:6

    if t(i,1)==0 && t(i,2)==0
        x=t(i,1); y=t(i,3);
        A(i,:)=[-y, 0, x];
        B(i,:)= cross(t(i,:),A(i,:));
    else
        x = t(i,1); y = t(i,2);
        A(i,:) = [-y,x,0];
        B(i,:) = cross(t(i,:),A(i,:));
    end

end
