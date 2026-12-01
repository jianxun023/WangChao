function vNCMeshDraw3D(T,Fb,Fi,Edge,Vp,Label)
%
% Nov 7, 2019
%
% This M-file draws the triangulation whose 
% vertices are stored in V and whose triangls
% are stored in T.
%
%
% Tetrahedron are labelled if the value of Label is 1.
%
% Vertices are labelled if the value of Label is 2.
%
% Faces are labelled if the value of Label is 3.
%
% Edges are labelled if the value of Label is 4.
%
% Otherwise nothing is labelled.
%
h=tetramesh(T,Vp,ones(size(T,1),1));
set(h,'facecolor',[0.35 0.75 0.35],'edgecolor','k');
set(h,'FaceAlpha',0.4);
view(3);
% axis off;
axis equal; axis tight
%
[rowT,colT]=size(T);
if Label==1
    ft=10;
    for i=1:rowT
        c=(Vp(T(i,1),:)+Vp(T(i,2),:)+Vp(T(i,3),:)+Vp(T(i,4),:))/4;
        text(c(1,1),c(1,2),c(1,3),int2str(i),...
          'FontSize',ft,'Color','r')
    end
elseif Label==2
    fv=15;
    [rowVp,colVp]=size(Vp);
    for i=1:rowVp
        text(Vp(i,1),Vp(i,2),Vp(i,3),int2str(i),'FontSize',fv,'color','m')
    end
    
elseif Label==3
    ff=15;
    [rowFb,colFb]=size(Fb);
    [rowFi,colFi]=size(Fi);
    for i=1:rowFb
        cf=(Vp(Fb(i,1),:)+Vp(Fb(i,2),:)+Vp(Fb(i,3),:))/3;
        text(cf(1,1),cf(1,2),cf(1,3),int2str(i),...
          'FontSize',ff,'Color','r')
    end
    for i=1:rowFi
        cf=(Vp(Fi(i,1),:)+Vp(Fi(i,2),:)+Vp(Fi(i,3),:))/3;
        text(cf(1,1),cf(1,2),cf(1,3),int2str(i+rowFb),...
          'FontSize',ff,'Color','r')
    end
elseif Label==4
    fe=15;
    [rowEdge,colEdge]=size(Edge);
    for i=1:rowEdge
        m=(Vp(Edge(i,1),:)+Vp(Edge(i,2),:))/2;
        text(m(1,1),m(1,2),m(1,3),int2str(i),...
          'FontSize',fe,'Color','r')
    end
    
else
    
end

