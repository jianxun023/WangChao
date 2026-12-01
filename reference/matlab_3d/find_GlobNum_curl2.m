function GI = find_GlobNum_curl2(T, Vp, Edge, Fb, Fi, n)
% Mar 5 2024 by Chao Wang
% This function gives the global number for each element.
N_Edge = size(Edge,1);
N_Vp = size(Vp,1);

d = [1, 2; 1, 3; 1, 4; 2, 3; 2, 4; 3, 4];
dv = [1, 2, 3; 1, 2, 4; 1, 3, 4; 2, 3, 4];

Fc = [ Fb(:,1:3); Fi(:,1:3) ];
N_Face = size(Fc,1);
GI = [];

for i = 1:4
 
    for j = 1:3
       
        GI(3*i-(3-j)) = 26*(T(n,i)-1) + j;

    end
    
    for j = 1:8

       GI(12+8*i-(8-j)) = 26*(T(n,i)-1) + 3 + j;

    end
    
    for j=1:15

       GI(44+15*i-(15-j)) = 26*(T(n,i)-1) + 3 + 8 + j;

    end

end

for i = 1:6
    
    EndPoint_trial = T(n,d(i,:));
    EdgeN = intersect ( find( EndPoint_trial(1)==Edge(:,1) ), find( EndPoint_trial(2)==Edge(:,2) ) );
    
    for j=1:3

        GI(104+3*i-(3-j)) = 26*N_Vp + 20*(EdgeN-1) + j;

    end
    
    for j=1:10

       GI(104+18+10*i-(10-j)) = 26*N_Vp + 20*(EdgeN-1) + 3 + j;

    end

    for j=1:7

       GI(190+7*i-(7-j)) = 26*N_Vp + 20*(EdgeN-1) + 3 + 10 + j;

    end
        
end
    
for i = 1:4
        
    EndPoint_trial = T(n,dv(i,:));
    FaceN = intersect( find(EndPoint_trial(1)==Fc(:,1)), intersect(find(EndPoint_trial(2)==Fc(:,2)), find(EndPoint_trial(3)==Fc(:,3))) );

    GI(182+2*i-1) = 26*N_Vp + 20*N_Edge + 17*(FaceN-1) + 1;
    GI(182+2*i) = 26*N_Vp + 20*N_Edge + 17*(FaceN-1) + 2;

    for j=1:15

        GI(232+15*i-(15-j)) = 26*N_Vp + 20*N_Edge + 17*(FaceN-1) + 2 + j;

    end
 
end

for j=1:23

    GI(292+j) = 26*N_Vp + 20*N_Edge + 17*N_Face + 23*(n-1) + j;

end
