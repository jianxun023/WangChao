
% domain

T3 = [-1 -1 -1 0 1 -1 -1 0  1  1 -1 0 1 1 1 0;
     -1 -1 -1 0 -1  1 -1 0  1  1 -1 0 1 1 1 0;
     -1 -1 -1 0 -1 -1  1 0  1 -1  1 0 1 1 1 0;
     -1 -1 -1 0 -1 -1  1 0 -1  1  1 0 1 1 1 0;
     -1 -1 -1 0  1 -1 -1 0  1 -1  1 0 1 1 1 0;
     -1 -1 -1 0 -1  1 -1 0 -1  1  1 0 1 1 1 0];

 T5 = [0 0 0 0 1 0 0 0 1 1 0 0 1 1 1 0;
       0 0 0 0 0 1 0 0 1 1 0 0 1 1 1 0;
       0 0 0 0 0 0 1 0 1 0 1 0 1 1 1 0;
       0 0 0 0 0 0 1 0 0 1 1 0 1 1 1 0;
       0 0 0 0 1 0 0 0 1 0 1 0 1 1 1 0;
       0 0 0 0 0 1 0 0 0 1 1 0 1 1 1 0];

 T7 = [ 0  0  0  0  1  0  0  0  1  1  0  0  1  1 0.5 0;
        0  0  0  0  0  1  0  0  1  1  0  0  1  1 0.5 0;
        0  0  0  0  0  0 0.5 0  1  0 0.5 0  1  1 0.5 0;
        0  0  0  0  0  0 0.5 0  0  1 0.5 0  1  1 0.5 0;
        0  0  0  0  1  0  0  0  1  0 0.5 0  1  1 0.5 0;
        0  0  0  0  0  1  0  0  0  1 0.5 0  1  1 0.5 0;
       -1  0  0  0  0  0  0  0  0  1  0  0  0  1 0.5 0;
       -1  0  0  0 -1  1  0  0  0  1  0  0  0  1 0.5 0;
       -1  0  0  0 -1  0 0.5 0  0  0 0.5 0  0  1 0.5 0;
       -1  0  0  0 -1  0 0.5 0 -1  1 0.5 0  0  1 0.5 0;
       -1  0  0  0  0  0  0  0  0  0 0.5 0  0  1 0.5 0;
       -1  0  0  0 -1  1  0  0 -1  1 0.5 0  0  1 0.5 0;
       -1 -1  0  0  0 -1  0  0  0  0  0  0  0  0 0.5 0;
       -1 -1  0  0 -1  0  0  0  0  0  0  0  0  0 0.5 0;
       -1 -1  0  0 -1 -1 0.5 0  0 -1 0.5 0  0  0 0.5 0;
       -1 -1  0  0 -1 -1 0.5 0 -1  0 0.5 0  0  0 0.5 0;
       -1 -1  0  0  0 -1  0  0  0 -1 0.5 0  0  0 0.5 0;
       -1 -1  0  0 -1  0  0  0 -1  0 0.5 0  0  0 0.5 0]; % now the data is based on this one

%   T7 = [ 0  0  0  0  1  0  0  0  1  1  0  0  1  1  1 0;
%         0  0  0  0  0  1  0  0  1  1  0  0  1  1  1 0;
%         0  0  0  0  0  0  1 0  1  0  1 0  1  1  1 0;
%         0  0  0  0  0  0  1 0  0  1  1 0  1  1  1 0;
%         0  0  0  0  1  0  0  0  1  0  1 0  1  1  1 0;
%         0  0  0  0  0  1  0  0  0  1  1 0  1  1  1 0;
%        -1  0  0  0  0  0  0  0  0  1  0  0  0  1  1 0;
%        -1  0  0  0 -1  1  0  0  0  1  0  0  0  1  1 0;
%        -1  0  0  0 -1  0  1 0  0  0  1 0  0  1  1 0;
%        -1  0  0  0 -1  0  1 0 -1  1  1 0  0  1  1 0;
%        -1  0  0  0  0  0  0  0  0  0  1 0  0  1  1 0;
%        -1  0  0  0 -1  1  0  0 -1  1  1 0  0  1  1 0;
%        -1 -1  0  0  0 -1  0  0  0  0  0  0  0  0  1 0;
%        -1 -1  0  0 -1  0  0  0  0  0  0  0  0  0  1 0;
%        -1 -1  0  0 -1 -1  1 0  0 -1  1 0  0  0  1 0;
%        -1 -1  0  0 -1 -1  1 0 -1  0  1 0  0  0  1 0;
%        -1 -1  0  0  0 -1  0  0  0 -1  1 0  0  0  1 0;
%        -1 -1  0  0 -1  0  0  0 -1  0  1 0  0  0  1 0];

%% mesh
layer = 4;
% 
% [T,Fb,Fi,Edge,Vp,Vn]=TriUnifomRefinement3D(T5,layer);
% 
% save T T
% save Fb Fb
% save Fi Fi
% save Edge Edge
% save Vp Vp
% save Vn Vn

load T
load Fb
load Fi
load Edge
load Vp 
load Vn

n=2;
vNCMeshDraw3D(T{n},Fb{n},Fi{n},Edge{n},Vp{n},5)

%% solve
uh = cell(1,layer);
wh = cell(1,layer);
kh = cell(1,layer);
A = cell(1,layer);
C = cell(1,layer);
S1 = cell(1,layer);
S2 = cell(1,layer);
S3 = cell(1,layer);
M = cell(1,layer);
Ah = cell(1,layer);
Bh = cell(1,layer);
Uh = cell(1,layer);
F = cell(1,layer);
Q = cell(1,layer);
M1 = cell(1,layer);
M2 = cell(1,layer);
% 
Gpn = 5;              % number of Gaussian point
familyCurl2 = 1;
familyEdge = 1;
% basis_typeH1=1;

for i=1:layer

   % Assemble matrix A
    A{i} = MatA(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2);
   % Assemble matrix C
    C{i} = MatC(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyEdge);
    % Assemble matrix S1
    S1{i} = MatS1(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2);
    % Assemble matrix S2
    S2{i} = MatS2(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2);
    % Assemble matrix S3
    S3{i} = MatS3(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2,familyEdge);
    % Assemble matrix M
    M{i} = MatM(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2,familyEdge);
    % Assemble the matrix (u,grad p)
    F{i} = MatLagru(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2);
    % Assemble the matrix (w,grad r)
    Q{i} = MatLagrw(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyEdge);
    % % Assemble the matrix (u,v)
    % M1{i} = MatM1(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyCurl2);
    % % Assemble the matrix (w,z)
    % M2{i} = MatM2(T{i},Fb{i},Fi{i},Edge{i},Vp{i},Gpn,familyEdge);
 
    n = size(A{i},1);
    m = size(C{i},1);
    k = size(F{i},1);

    Z1 = zeros(n,m);
    Z2 = zeros(n,k);
    Z3 = zeros(k,k);
    Z4 = zeros(k,m);
    Z5 = zeros(m,m);
    %
    % % regularization model
    % epsi1 = 1e-6;   epsi2 = 1e-6; 
    % Ah{i} = [A{i}+epsi1*M1{i} Z1; Z1' C{i}+epsi2*M2{i}];
    % Bh{i} = [S1{i}+S2{i} -S3{i}; M{i} Z5];
    % 
    % Ah{i} = Dirichlet_boundaryDele(Ah{i}, T{i}, Ei{i}, Eb{i}, Vp{i}, CVb{i}, family, basis_typeCurl2,basis_typeH1);
    % Bh{i} = Dirichlet_boundaryDele(Bh{i}, T{i}, Ei{i}, Eb{i}, Vp{i}, CVb{i}, family, basis_typeCurl2,basis_typeH1);

    % % add constraints for u and w
    Ah{i} = [A{i} F{i}' Z1 Z2; F{i} Z3 Z4 Z3; Z1' Z4' C{i} Q{i}'; Z2' Z3' Q{i} Z3];
    Bh{i} = [S1{i}+S2{i} Z2 -S3{i} Z2; Z2' Z3 Z4 Z3; M{i} Z4' Z5 Z4'; Z2' Z3 Z4 Z3];

    Ah{i} = Dirichlet_boundaryDele(Ah{i}, T{i}, Fb{i}, Fi{i}, Edge{i}, Vp{i},familyCurl2, familyEdge);
    Bh{i} = Dirichlet_boundaryDele(Bh{i}, T{i}, Fb{i}, Fi{i}, Edge{i}, Vp{i},familyCurl2, familyEdge);

    options.tol = 1e-10;
    options.maxit = 2000;
    [Uh_temp,kh_temp] = eigs(Ah{i},Bh{i},12,'smallestabs',options);
    
    Uh{i} = Uh_temp;
    kh{i} = diag(sqrt(kh_temp));
   
end

save Ah Ah
save Bh Bh
save A A
save S1 S1
save S2 S2
save S3 S3
save M M
save C C
save F F
save Q Q
% save M1 M1
% save M2 M2


%% error analysis
% L2Norm = ErrorAnalyTs('fun_u',uh,T,Ei,Eb,Vp,Gpn,0,family,basis_type);
% H2curlNorm = ErrorAnalyTs('curlcurlu',uh,T,Ei,Eb,Vp,Gpn,2,family,basis_type);
% 
% % % 
% % save H2curlNorm H2curlNorm
% % save L2Norm L2Norm
% % save RH2curlNorm RH2curlNorm
% % save RL2Norm RL2Norm
% % 
% for i = 1:layer-1 
%     orderH2curl(i) = log(H2curlNorm(i)/H2curlNorm(i+1))/log(2);
%     orderL2(i) = log(L2Norm(i)/L2Norm(i+1))/log(2);
% end 
% 
% save orderH2curl orderH2curl
% save orderL2 orderL2
