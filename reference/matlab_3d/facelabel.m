function [Fb,Fi]=facelabel(T)
%
% Nov 5 2019 
%
% This M-file labels the faces of the labelled 
% tetrahedrons stored in the input rowT x 16
% matrix T.
%
% The output matrix Fb of boundary faces is a 
% rowFb x 4 matrix, where a face is stored in 
% terms of the indices of its vertex and the 
% index of the teterhedron containing the 
% boundary face.
% 
% The output matrix Fi of interior faces is a 
% rowFi x 5 matrix, where a face is stored in 
% terms of the indices of its vertex and the 
% indices of the tetrahedrons sharing the face.
%
[rowT,colT]=size(T); % rowT=No.of tetrahedrons colT=16
Fi=[];
Fb=[];
for j=1:rowT
    p=sort(T(j,[4 8 12]));
    K=facerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        Fi=[Fi; p j j+K];
    else
        C=faceredundent(Fi,p);
        if min(size(C))==0
            Fb=[Fb; p j];
        end
    end
    %
    p=sort(T(j,[4 8 16]));
    K=facerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        Fi=[Fi; p j j+K];
    else
        C=faceredundent(Fi,p);
        if min(size(C))==0
            Fb=[Fb; p j];
        end
    end
    %
    p=sort(T(j,[8 12 16]));
    K=facerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
         Fi=[Fi; p j j+K];
    else
        C=faceredundent(Fi,p);
        if min(size(C))==0
            Fb=[Fb; p j];
        end
    end
    %
    p=sort(T(j,[12 16 4]));
    K=facerelative(T(j+1:rowT,:),p);
    if min(size(K))==1
        Fi=[Fi; p j j+K];
    else
        C=faceredundent(Fi,p);
        if min(size(C))==0
            Fb=[Fb; p j];
        end
    end
end



%
function R=facerelative(z,p)
%
% Find the indices of the tetrahedrons that share 
% the face whose vertices are stored in p in terms 
% of the three global indices.
%
[mz,nz]=size(z);
I1=find(z(:,4)==p(1));
I2=find(z(:,8)==p(1));
I3=find(z(:,12)==p(1));
I4=find(z(:,16)==p(1));
I=union(I1,I2);  % I stores the indices of 
I=union(I,I3);   % all the tetrahedrons that 
I=union(I,I4);   % have p(1) as a vertex.
%
J1=find(z(:,4)==p(2));
J2=find(z(:,8)==p(2));
J3=find(z(:,12)==p(2));
J4=find(z(:,16)==p(2));
J=union(J1,J2);  % J stores the indices of
J=union(J,J3);   % all the tetrahedrons that
J=union(J,J4);   % have p(2) as a vertex.
%
K1=find(z(:,4)==p(3));
K2=find(z(:,8)==p(3));
K3=find(z(:,12)==p(3));
K4=find(z(:,16)==p(3));
K=union(K1,K2);  % K stores the indices of 
K=union(K,K3);   % all the tetrahedrons that
K=union(K,K4);   % have p(3) as a vertex.
% 
R=intersect(I,J);
R=intersect(R,K);


function C=faceredundent(z,p)
% 
% This M-file find the faces in z that coincide
% with the face in p.
%
if min(size(z))==0
    C=[];
else
    I1=find(z(:,1)==p(1));
    I2=find(z(:,2)==p(1));
    I3=find(z(:,3)==p(1));
    I=union(I1,I2);
    I=union(I,I3);
    J1=find(z(:,1)==p(2));
    J2=find(z(:,2)==p(2));
    J3=find(z(:,3)==p(2));
    J=union(J1,J2);
    J=union(J,J3);
    K1=find(z(:,1)==p(3));
    K2=find(z(:,2)==p(3));
    K3=find(z(:,3)==p(3));
    K=union(K1,K2);
    K=union(K,K3);
    C=intersect(I,J);
    C=intersect(C,K);
end
