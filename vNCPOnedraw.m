function vNCPOnedraw(T,Eb,Ei,Vp,Vn,TC,CVb,CVi,Label)
%
% August 17, 2007
%
% This M-file draws the triangulation whose edges are
% stored in the matrices Eb and Ei, whose vertices are
% stored in V and whose triangls are stored in
% T, whose midpoints are stored in CVb, CVi and TC.
%
% dofs are labeled if the input value for 
% Label is 1.
%
% Triangles are labelled if the value of Label is 2.
%
% Vertices are labelled if the value of Label is 3.
%
% Edges are labelled if the value of Label is 4.
%
% Vertices and midpoints are labelled if the value of Label is 5.
%
% Otherwise nothing is labelled.
%
figure
axis square
hold on
%
[rowEb,colEb]=size(Eb);
% The following loop draws all the boundary edges.
for k=1:rowEb
        x=coordinates(Eb(k,1),Vp,Vn);
        y=coordinates(Eb(k,2),Vp,Vn);
    draw(x(1),y(1),x(2),y(2),1)
end
% The following loop draws all the interior edges.
[rowEi,colEi]=size(Ei);
for k=1:rowEi
        x=coordinates(Ei(k,1),Vp,Vn);
        y=coordinates(Ei(k,2),Vp,Vn);
    draw(x(1),y(1),x(2),y(2),1);
end
%
[rowT,colT]=size(T);
%
if Label==1
    s=.05;     % scaling factor for the lengths of normal and tangenet
    ex=.05;   % extra space
    fdof=5;  % fontsize for dof label
  %
  for i=1:rowEb
      I=setdiff(T(Eb(i,3),:),Eb(i,1:2));
      x1=coordinates(I,Vp,Vn);
      x2=coordinates(Eb(i,1),Vp,Vn);
      x3=coordinates(Eb(i,2),Vp,Vn);
      m=(.5)*(x2+x3);
      t=x2-x3;
      n=[-t(2),t(1)]/norm(t);
      d=m-x1;
      if n*d'>0
          normal=m+s*norm(t)*n;
          pn=normal+ex*norm(t)*n;
      else
          normal=m-s*norm(t)*n;
          pn=normal-ex*norm(t)*n;
      end
      draw(m(1),normal(1),m(2),normal(2),2)
      text(pn(1,1),pn(1,2),int2str(i),...
          'FontSize',fdof,'Color','k')
  end
  %
  for i=1:rowEi
      ind=Ei(i,3);
      I=setdiff(T(ind,:),Ei(i,1:2));
      x1=coordinates(I,Vp,Vn);
      x2=coordinates(Ei(i,1),Vp,Vn);
      x3=coordinates(Ei(i,2),Vp,Vn);
      m=(.5)*(x2+x3);
      t=x2-x3;
      n=[-t(2),t(1)]/norm(t);
      d=m-x1;
      if n*d'>0
          ndir=n;
      else
          ndir=-n;
      end
          normal=m+s*norm(t)*ndir;
          pn=normal+ex*norm(t)*ndir;
          tdir=[-ndir(2),ndir(1)];
          tangent=m+s*norm(t)*tdir;
          pt=tangent+ex*norm(t)*tdir;
      draw(m(1),normal(1),m(2),normal(2),2)
      label=rowEb+2*i-1;
      text(pn(1,1),pn(1,2),int2str(label),...
          'FontSize',fdof,'Color','k')
      draw(m(1),tangent(1),m(2),tangent(2),2)
      label=rowEb+2*i;
      text(pt(1,1),pt(1,2),int2str(label),...
          'FontSize',fdof,'Color','k')
  end
%
elseif Label==2
    ft=10;
for j=1:rowT
      x1=coordinates(T(j,1),Vp,Vn);  % coordinates of vertices in ascending order
      x2=coordinates(T(j,2),Vp,Vn);
      x3=coordinates(T(j,3),Vp,Vn);
      c=(x1+x2+x3)/3;  % coordinates of the center of the triangle
      text(c(1,1),c(1,2),int2str(j),...
          'FontSize',ft,'Color','r')
end
%
elseif Label==3
    fv=15;
    [rowVp,colVp]=size(Vp);
    [rowVn,colVn]=size(Vn);
for j=1:rowVp
    text(Vp(j,1),Vp(j,2),int2str(j),'FontSize',fv,'color','m')
end

for j=1:rowVn
    text(Vn(j,1),Vn(j,2),int2str(-j),'FontSize',fv,'color','m')
end

%      
elseif Label==4
    fe=15;
    for j=1:rowEb
        x1=coordinates(Eb(j,1),Vp,Vn);
        x2=coordinates(Eb(j,2),Vp,Vn);
        m=(.5)*(x1+x2);
        text(m(1),m(2),int2str(j),'FontSize',fe,'color','k')
    end
    %
    for j=1:rowEi
        x1=coordinates(Ei(j,1),Vp,Vn);
        x2=coordinates(Ei(j,2),Vp,Vn);
        m=(.5)*(x1+x2);
        text(m(1),m(2),int2str(j+rowEb),'FontSize',fe,'color','k')
    end
    %
elseif Label==5
    fv=16;
    [rowCVb,colCVb]=size(CVb);
    [rowCVi,colCVi]=size(CVi);
    [rowVp,colVp]=size(Vp);
    [rowVn,colVn]=size(Vn);
    plot(CVb(:,1),CVb(:,2),'o','MarkerEdgeColor','k','MarkerFaceColor','g','MarkerSize',7);
    plot(CVi(:,1),CVi(:,2),'o','MarkerEdgeColor','k','MarkerFaceColor','g','MarkerSize',7);
for j=1:rowCVb
    text(CVb(j,1)+0.01,CVb(j,2),int2str(CVb(j,3)),'FontSize',fv,'color','k')
end

for j=1:rowCVi
    text(CVi(j,1)+0.01,CVi(j,2),int2str(CVi(j,3)),'FontSize',fv,'color','k')
end    
%  
   plot(Vp(:,1),Vp(:,2),'o','MarkerEdgeColor','k','MarkerFaceColor','r','MarkerSize',7);
   if rowVn>0
   plot(Vn(:,1),Vn(:,2),'o','MarkerEdgeColor','k','MarkerFaceColor','r','MarkerSize',7);
   else
   end
for j=1:rowVp
    text(Vp(j,1)+0.01,Vp(j,2),int2str(j),'FontSize',fv,'color','k')
end

for j=1:rowVn
    text(Vn(j,1)+0.01,Vn(j,2),int2str(-j),'FontSize',fv,'color','k')
end
%
else
%   
end


hold off

function draw(x1,x2,y1,y2,color)
%
% blue lines if color=1
% black lines if clor=2
%
if color==1
if x1~=x2
         p=linspace(x1,x2,200);
         z=interp1([x1,x2],[y1,y2],p);
         plot(p,z,'b-')
         else
         p=linspace(y1,y2,200);
         z=interp1([y1,y2],[x1,x2],p);
         plot(z,p,'b-')
end
elseif color==2
if x1~=x2
         p=linspace(x1,x2,200);
         z=interp1([x1,x2],[y1,y2],p);
         plot(p,z,'k-','LineWidth',2)
         else
         p=linspace(y1,y2,200);
         z=interp1([y1,y2],[x1,x2],p);
         plot(z,p,'k-','LineWidth',2)
end   
end


function x=coordinates(index,Vp,Vn)
%
if index>0
    x=Vp(index,1:2);
else
    x=Vn(-index,1:2);
end
    
