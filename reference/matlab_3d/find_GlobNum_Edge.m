function GI = find_GlobNum_Edge(T, Edge, Fb, Fi, n, family)
% Dec 5 2022 Chao Wang
% This function gives the global number for each element.
N_Edge = size(Edge,1);

d = [1, 2; 1, 3; 1, 4; 2, 3; 2, 4; 3, 4];
dv = [1, 2, 3; 1, 2, 4; 1, 3, 4; 2, 3, 4];

Fc = [ Fb(:,1:3); Fi(:,1:3) ];

GI = [];

if family == 1

    for i = 1:6
        
        EndPoint_trial = T(n,d(i,:));
        GlbNm = intersect ( find( EndPoint_trial(1)==Edge(:,1) ), find( EndPoint_trial(2)==Edge(:,2) ) );
        
        GI(i) = GlbNm;
        
    end

elseif family == 2

    for i = 1:6
        
        EndPoint_trial = T(n,d(i,:));
        GlbNm = intersect ( find( EndPoint_trial(1)==Edge(:,1) ), find( EndPoint_trial(2)==Edge(:,2) ) );
        
        GI(2*i-1) = 2*GlbNm-1;
        GI(2*i) = 2*GlbNm;
        
    end
    
    for i = 1:4
        
        EndPoint_trial = T(n,dv(i,:));
        GlbNm = N_Edge + intersect( find(EndPoint_trial(1)==Fc(:,1)), intersect(find(EndPoint_trial(2)==Fc(:,2)), find(EndPoint_trial(3)==Fc(:,3))) );

        GI(12+2*i-1) = 2*GlbNm-1;
        GI(12+2*i) = 2*GlbNm;
 
    end

end