
%% domain
% T3=[-0.5 -0.5 0  0.5 -0.5 0 -0.5 0.5 0;
%      0.5 -0.5 0 -0.5  0.5 0  0.5 0.5 0];

T3=[0 0 0 1 0 0 0 1 0;
    1 0 0 0 1 0 1 1 0];

T5=[0 0 0 0 1 0 1 0 0;
    0 1 0 1 0 0 1 1 -0.5;
    0 1 0 1 1 -0.5 0 2 0;
    0 2 0 1 2 -0.5 1 1 -0.5;
    0 2 0 1 2 -0.5 0 3 0;
    0 3 0 1 3 -0.5 1 2 -0.5;
    0 3 0 1 3 -0.5 0 4 0;
    0 4 0 1 4 0 1 3 -0.5;
    1 3 -0.5 1 4 0 2 3 -0.5
    2 3 -0.5 2 4 0 1 4 0
    2 3 -0.5 2 4 0 3 3 -0.5
    3 3 -0.5 2 4 0 3 4 0
    3 3 -0.5 3 4 0 4 3 0
    4 3 0 3 4 0 4 4 0
    3 3 -0.5 4 3 0 4 2 0
    3 3 -0.5 4 2 0 3 2 -0.5
    3 2 -0.5 4 2 0 4 1 0
    3 2 -0.5 3 1 -0.5 4 1 0
    3 1 -0.5 4 1 0 4 0 0
    3 1 -0.5 4 0 0 3 0 0
    3 1 -0.5 3 0 0 2 1 -0.5
    2 1 -0.5 2 0 0 3 0 0
    2 1 -0.5 2 0 0 1 1 -0.5
    1 1 -0.5 1 0 0 2 0 0];

T7=[0   0    0   0   0.15   0   0.25   0   0;
   0  0.15  0 0.25   0    0   0.25   0.2   0;
   0  0.15  0 0.25  0.2   0    0     0.3   0;
   0   0.3  0 0.25  0.2   0   0.25   0.4   0;
   0   0.3  0 0.25  0.4   0    0    0.45   0;
 0.25  0.4  0   0   0.45  0   0.25  0.625  0;
   0  0.45  0 0.25  0.625 0    0    0.625  0;
   0  0.75  0 0.25  0.75  0    0      1    0;
   0    1   0 0.25  0.75  0    0.3    1    0;
 0.25 0.75  0 0.3    1    0    0.5   0.7   0;
  0.3   1   0 0.5   0.7   0   0.58    1    0;
  0.5  0.7  0 0.58   1    0   0.75   0.7   0;
 0.58   1   0 0.75  0.7   0    0.8    1    0;
 0.75  0.7  0 0.8    1    0     1   0.85   0;
  0.8   1   0  1    0.85  0     1     1    0;
 0.75  0.7  0  1    0.85  0     1    0.7   0;
 0.25 0.75  0 0.25  0.625 0    0.5   0.7   0;
 0.25 0.625 0 0.5   0.7   0    0.5   0.5   0;
 0.25 0.625 0 0.5   0.5   0   0.25   0.4   0;
  0.5  0.5  0 0.25  0.4   0    0.5   0.3   0;
 0.25  0.4  0 0.5   0.3   0   0.25   0.2   0;
  0.5  0.3  0 0.25  0.2   0    0.5  0.15   0;
 0.25  0.2  0 0.5  0.15   0   0.25    0    0;
  0.5 0.15  0 0.25   0    0    0.5    0    0;
 0.25 0.625 0  0   0.625  0     0   0.75   0;
 0.25 0.625 0  0   0.75   0   0.25  0.75   0;];
  
T9=[0.5 sqrt(3)/4 0 0.25     0     0   0  sqrt(3)/4 0;
    0.5 sqrt(3)/4 0  0   sqrt(3)/4 0 0.25 sqrt(3)/2 0;
    0.5 sqrt(3)/4 0 0.25 sqrt(3)/2 0 0.75 sqrt(3)/2 0;
    0.5 sqrt(3)/4 0 0.75 sqrt(3)/2 0   1  sqrt(3)/4 0;
    0.5 sqrt(3)/4 0  1   sqrt(3)/4 0 0.75     0     0;
    0.5 sqrt(3)/4 0 0.75     0     0 0.25     0     0;];

T13=[0    0  0  0  0.5 0  0.5  0  0;
     0   0.5 0 0.5  0  0  0.5 0.5 0;
     0   0.5 0 0.5 0.5 0   0   1  0;
    0.5  0.5 0  0   1  0  0.5  1  0;
    0.5  0.5 0 0.5  1  0   1  0.5 0;
    0.5   1  0  1  0.5 0   1   1  0;];

%% mesh
layer = 3;

% [T,Eb,Ei,Vp,Vn,TC,CVb,CVi]=TriUniformRefinement(T13,layer);
 [T,Eb,Ei,Vp,Vn,TC,CVb,CVi]=TriGradedRefinement(T13,[0.5 0.5 (1/2)^(3/2)],layer);

save T T
save Eb Eb
save Ei Ei
save Vp Vp
save Vn Vn
save TC TC
save CVb CVb
save CVi CVi

load T
load Eb
load Ei
load Vp
load Vn
load TC
load CVb
load CVi

j=3;
vNCPOnedraw(T{j},Eb{j},Ei{j},Vp{j},Vn{j},TC{j},CVb{j},CVi{j},3)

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
family = 3;
basis_typeCurl2 = 2;
basis_typeH1=1;

for i=1:layer

   % Assemble matrix A
    A{i} = MatA(T{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2);
   % Assemble matrix C
    C{i} = MatC(T{i},Ei{i},Eb{i},Vp{i},Gpn);
    % Assemble matrix S1
    S1{i} = MatS1(T{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2);
    % Assemble matrix S2
    S2{i} = MatS2(T{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2);
    % Assemble matrix S3
    S3{i} = MatS3(T{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2);
    % Assemble matrix M
    M{i} = MatM(T{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2);
    % Assemble the matrix (u,grad p)
    F{i} = LagrMatu(T{i},TC{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2,basis_typeH1);
    % Assemble the matrix (w,grad r)
    Q{i} = LagrMatw(T{i},TC{i},Ei{i},Eb{i},Vp{i},Gpn,basis_typeH1);
    % % Assemble the matrix (u,v)
    % M1{i} = MatM1(T{i},Ei{i},Eb{i},Vp{i},Gpn,family,basis_typeCurl2);
    % % Assemble the matrix (w,z)
    % M2{i} = MatM2(T{i},Ei{i},Eb{i},Vp{i},Gpn);
 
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

    Ah{i} = Dirichlet_boundaryDele(Ah{i}, T{i}, Ei{i}, Eb{i}, Vp{i},CVb{i}, family, basis_typeCurl2, basis_typeH1);
    Bh{i} = Dirichlet_boundaryDele(Bh{i}, T{i}, Ei{i}, Eb{i}, Vp{i},CVb{i}, family, basis_typeCurl2,basis_typeH1);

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
for i=2:layer-1
    errk1(i)=abs(kh{i}(1)-kh{i+1}(1));
    errk2(i)=abs(kh{i}(2)-kh{i+1}(2));
    errk3(i)=abs(kh{i}(3)-kh{i+1}(3));
    errk4(i)=abs(kh{i}(4)-kh{i+1}(4));
    errk5(i)=abs(kh{i}(5)-kh{i+1}(5));
    errk6(i)=abs(kh{i}(6)-kh{i+1}(6));
    errk7(i)=abs(kh{i}(7)-kh{i+1}(7));
    errk8(i)=abs(kh{i}(8)-kh{i+1}(8));

end

for i = 2:layer-2
    orderk1(i) = log(errk1(i)/errk1(i+1))/log(2);
    orderk2(i) = log(errk2(i)/errk2(i+1))/log(2);
    orderk3(i) = log(errk3(i)/errk3(i+1))/log(2);
    orderk4(i) = log(errk4(i)/errk4(i+1))/log(2);
    orderk5(i) = log(errk5(i)/errk5(i+1))/log(2);
    orderk6(i) = log(errk6(i)/errk6(i+1))/log(2);
    orderk7(i) = log(errk7(i)/errk7(i+1))/log(2);
    orderk8(i) = log(errk8(i)/errk8(i+1))/log(2);
end 
% 
% save orderH2curl orderH2curl
% save orderL2 orderL2
%% plot 
x=[log(1/16), log(1/32), log(1/64)];
figure;
hold on;
plot(x, errk1(4:6), 'b+-', 'DisplayName', 'kh1');
plot(x, errk2(4:6), 'ro-', 'DisplayName', 'kh2');
plot(x, errk3(4:6), 'g*-', 'DisplayName', 'kh3');
plot(x, errk4(4:6), 'k--', 'DisplayName', 'kh4');
plot(x, errk5(4:6), 'm:', 'DisplayName', 'kh5');
plot(x, errk6(4:6), 'c^-', 'DisplayName', 'kh6');

title('unit square with N=16I');
xlabel('log(h)');
ylabel('log(relative error)');
legend('Location', 'best');

