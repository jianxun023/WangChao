function R=teurefine(T)
%
% Nov 6 2019
%
% This M-file refine the tetrahedrons in the labeled 
% trianagulation matrix T uniformly into the (not fully
% labelded) tetrahedrons in the matrix R. 
%
R=[];
[rowT,colT]=size(T);
t=1:rowT;
z=zeros(rowT,1);
p1=T(:,1:4); p2=T(:,5:8); p3=T(:,9:12); p4=T(:,13:16);
p5_m=[0.5*p1(:,1:3)+0.5*p2(:,1:3),z];
p6_m=[0.5*p1(:,1:3)+0.5*p3(:,1:3),z];
p7_m=[0.5*p1(:,1:3)+0.5*p4(:,1:3),z];
p8_m=[0.5*p2(:,1:3)+0.5*p3(:,1:3),z];
p9_m=[0.5*p2(:,1:3)+0.5*p4(:,1:3),z];
p10_m=[0.5*p3(:,1:3)+0.5*p4(:,1:3),z];
%
R=[R;p1 p5_m p6_m p7_m];
R=[R;p2 p5_m p8_m p9_m];
R=[R;p3 p6_m p8_m p10_m];
R=[R;p4 p7_m p9_m p10_m];
%
% After cutting off four subtetrahedra at the corners, the remaining
% octahedron can be subdivided in three different ways by choosing one of
% three possible interior diagonals: [6 9], [7 8] or [5 10]. For better
% mesh quality, we choose the shortest interior diagonal. 
d78=(p7_m(:,1)-p8_m(:,1)).^2+(p7_m(:,2)-p8_m(:,2)).^2+(p7_m(:,3)-p8_m(:,3)).^2;
d69=(p6_m(:,1)-p9_m(:,1)).^2+(p6_m(:,2)-p9_m(:,2)).^2+(p6_m(:,3)-p9_m(:,3)).^2;
d510=(p5_m(:,1)-p10_m(:,1)).^2+(p5_m(:,2)-p10_m(:,2)).^2+(p5_m(:,3)-p10_m(:,3)).^2;
%
[tempvar,minindex] = min([d78 d69 d510],[],2);
%
idx = (minindex == 1);
t1=t(idx);
R=[R;p6_m(t1,:) p8_m(t1,:) p7_m(t1,:) p5_m(t1,:)];
R=[R;p9_m(t1,:) p7_m(t1,:) p8_m(t1,:) p5_m(t1,:)];
R=[R;p6_m(t1,:) p8_m(t1,:) p10_m(t1,:) p7_m(t1,:)];
R=[R;p9_m(t1,:) p7_m(t1,:) p10_m(t1,:) p8_m(t1,:)];
%
idx = (minindex == 2);
t2=t(idx);
R=[R;p5_m(t2,:) p6_m(t2,:) p7_m(t2,:) p9_m(t2,:)];
R=[R;p5_m(t2,:) p6_m(t2,:) p9_m(t2,:) p8_m(t2,:)];
R=[R;p6_m(t2,:) p7_m(t2,:) p9_m(t2,:) p10_m(t2,:)];
R=[R;p6_m(t2,:) p8_m(t2,:) p10_m(t2,:) p9_m(t2,:)];
%
idx = (minindex ==3);
t3=t(idx);
R=[R;p6_m(t3,:) p8_m(t3,:) p10_m(t3,:) p5_m(t3,:)];
R=[R;p9_m(t3,:) p7_m(t3,:) p10_m(t3,:) p5_m(t3,:)];
R=[R;p6_m(t3,:) p10_m(t3,:) p5_m(t3,:) p7_m(t3,:)];
R=[R;p9_m(t3,:) p10_m(t3,:) p5_m(t3,:) p8_m(t3,:)];


