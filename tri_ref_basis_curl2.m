function result = tri_ref_basis_curl2(vertice, basis_index, der_deg, family, basis_type)
% Last modified by Chao Wang, 11/03/2022.
% This is for the local basis functions of triangle FE.

% coordinate at Gauss point (reference)
x = vertice(1);
y = vertice(2);

% der_deg==1 means \curl\lambda 
% der_deg==2 means \curl\curl\lambda

if family ==1 
    
    if der_deg == 0
        if basis_index == 1
            result = [ ((x.*y)/3 - y/2 + y.^2/3 - x.*y.^2.*(4.*x + 4.*y - 5));...
                       (x/2 - (x.*y)/3 - x.^2/3 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
        elseif basis_index == 2
            result = [ (- y/6 - (x.*y)/3 - x.*y.^2.*(4.*x + 4.*y - 5));...
                       (x.^2/3 - x/6 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
        elseif basis_index == 3
            result = [ (y/6 - y.^2/3 - x.*y.^2.*(4.*x + 4.*y - 5));...
                       (x/6 + (x.*y)/3 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
        elseif basis_index == 4
            result = [ 6.*x.*y.^2.*(4.*x + 4.*y - 5);...
                       (-6.*x.^2.*y.*(4.*x + 4.*y - 5)) ];
        elseif basis_index == 5
            result = [ 6.*x.*y.^2.*(4.*x + 4.*y - 5);...
                       (- 6.*x.^2.*y.*(4.*x + 4.*y - 5) - 1) ];
        elseif basis_index == 6
            result = [ (6.*x.*y.^2.*(4.*x + 4.*y - 5) + 1);...
                       (-6.*x.^2.*y.*(4.*x + 4.*y - 5)) ];
        elseif basis_index == 7
            result = [ (-6.*y);...
                       (-6.*x) ];
        elseif basis_index == 8
            result = [ 6.*y;...
                       (6.*x + 12.*y - 6) ];
        elseif basis_index == 9
            result = [ (12.*x + 6.*y - 6);...
                       6.*x ];
        end 
    elseif der_deg == 1
        if basis_index == 1
            result = (20.*y.*x.^2 + (4.*y.*(4.*y - 5) + 4.*y.^2 - 1).*x - y + 1);
        elseif basis_index == 2
            result = (20.*y.*x.^2 + (4.*y.*(4.*y - 5) + 4.*y.^2 + 1).*x);
        elseif basis_index == 3
            result = (20.*y.*x.^2 + (4.*y.*(4.*y - 5) + 4.*y.^2).*x + y);
        elseif basis_index == 4
            result = (- 120.*y.*x.^2 + (- 24.*y.*(4.*y - 5) - 24.*y.^2).*x);
        elseif basis_index == 5
            result = (- 120.*y.*x.^2 + (- 24.*y.*(4.*y - 5) - 24.*y.^2).*x);
        elseif basis_index == 6
            result = (- 120.*y.*x.^2 + (- 24.*y.*(4.*y - 5) - 24.*y.^2).*x);
        elseif basis_index == 7
            result = 0;
        elseif basis_index == 8
            result = 0;
        elseif basis_index == 9
            result = 0;
        end 
    elseif der_deg == 2
        if basis_index == 1
            result = [ (20.*x.^2 + (40.*y - 20).*x - 1);...
                       (1 - 40.*x.*y - 4.*y.^2 - 4.*y.*(4.*y - 5)) ];
        elseif basis_index == 2
            result = [ (20.*x.^2 + (40.*y - 20).*x);...
                       (- 4.*y.*(4.*y - 5) - 40.*x.*y - 4.*y.^2 - 1) ];
        elseif basis_index == 3
            result = [ (20.*x.^2 + (40.*y - 20).*x + 1);...
                       (- 4.*y.*(4.*y - 5) - 40.*x.*y - 4.*y.^2) ];
        elseif basis_index == 4
            result = [ (- 120.*x.^2 + (120 - 240.*y).*x);...
                       (24.*y.*(4.*y - 5) + 240.*x.*y + 24.*y.^2) ];
        elseif basis_index == 5
            result = [ (- 120.*x.^2 + (120 - 240.*y).*x);...
                       (24.*y.*(4.*y - 5) + 240.*x.*y + 24.*y.^2) ];
        elseif basis_index == 6
            result = [ (- 120.*x.^2 + (120 - 240.*y).*x);...
                       (24.*y.*(4.*y - 5) + 240.*x.*y + 24.*y.^2) ];
        elseif basis_index == 7
            result = [ 0;
                       0 ];
        elseif basis_index == 8
            result = [ 0;
                       0 ];
        elseif basis_index == 9
            result = [ 0;
                       0 ];
        end 
    end
    
elseif family == 2
    
    if basis_type == 2
        
         if der_deg == 0
             if basis_index == 1
                 result = [ (y.^2/2 - y/2 - x.*y.^2.*(4.*x + 4.*y - 5));...
                            (x/2 - x.^2/2 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 2
                 result = [ (x.*y - y + y.^2 - x.*y.^2.*(4.*x + 4.*y - 5));...
                            (2.*x.*y - x + x.^2 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 3
                 result = [ (y - 2.*x.*y - y.^2 - x.*y.^2.*(4.*x + 4.*y - 5));...
                            (x - x.*y - x.^2 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 4
                 result = [ ((3.*y.^2)/2 - 3.*x.*y + 6.*x.*y.^2.*(4.*x + 4.*y - 5));...
                            (3.*x.*y - (3.*x.^2)/2 - 6.*x.^2.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 5
                 result = [ (27.*x.*y - 15.*y + (33.*y.^2)/2 + 6.*x.*y.^2.*(4.*x + 4.*y - 5));...
                            (33.*x.*y - 15.*y - 15.*x + (27.*x.^2)/2 + 15.*y.^2 - 6.*x.^2.*y.*(4.*x + 4.*y - 5) + 3/2) ];
             elseif basis_index == 6
                 result = [ (15.*x + 15.*y - 33.*x.*y - 15.*x.^2 - (27.*y.^2)/2 + 6.*x.*y.^2.*(4.*x + 4.*y - 5) - 3/2);...
                            (15.*x - 27.*x.*y - (33.*x.^2)/2 - 6.*x.^2.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 7
                 result = [ (60.*x.*y - 36.*y + 30.*y.^2);...
                            (60.*x.*y - 36.*x + 30.*x.^2) ];
             elseif basis_index == 8
                 result = [ (36.*y - 60.*x.*y - 30.*y.^2);...
                            (36.*x + 12.*y - 60.*x.*y - 30.*x.^2 - 6) ];
             elseif basis_index == 9
                 result = [ (12.*x + 36.*y - 60.*x.*y - 30.*y.^2 - 6);...
                            (36.*x - 60.*x.*y - 30.*x.^2) ];
             elseif basis_index == 10
                 result = [ (- 30.*y.^2 + 60.*x.*y);...
                            (30.*x.^2 - 60.*y.*x) ];
             elseif basis_index == 11
                 result = [ (60.*y - 60.*x.*y - 90.*y.^2);...
                            (- 30.*x.^2 - 180.*x.*y + 60.*x - 180.*y.^2 + 180.*y - 30) ];
             elseif basis_index == 12
                 result = [ (180.*x.^2 + 180.*x.*y - 180.*x + 30.*y.^2 - 60.*y + 30);...
                            (60.*x.*y - 60.*x + 90.*x.^2) ];
             elseif basis_index == 13
                 result = [ (120.*x.*y - 60.*y + 60.*y.^2);...
                            (120.*x.*y - 60.*x + 60.*x.^2)];
             end
         elseif der_deg == 1
             if basis_index == 1
                 result = (4.*x.*y.^2 - y - x + 4.*x.^2.*y + 4.*x.*y.*(4.*x + 4.*y - 5) + 1);
             elseif basis_index == 2
                 result = (x + 4.*x.*y.^2 + 4.*x.^2.*y + 4.*x.*y.*(4.*x + 4.*y - 5));
             elseif basis_index == 3
                 result = (y + 4.*x.*y.^2 + 4.*x.^2.*y + 4.*x.*y.*(4.*x + 4.*y - 5));
             elseif basis_index == 4
                 result = (- 24.*x.*y.^2 - 24.*x.^2.*y - 24.*x.*y.*(4.*x + 4.*y - 5));
             elseif basis_index == 5
                 result = (- 24.*x.*y.^2 - 24.*x.^2.*y - 24.*x.*y.*(4.*x + 4.*y - 5));
             elseif basis_index == 6
                 result = (- 24.*x.*y.^2 - 24.*x.^2.*y - 24.*x.*y.*(4.*x + 4.*y - 5));
             elseif basis_index == 7
                 result = 0;
             elseif basis_index == 8
                 result = 0;
             elseif basis_index == 9
                 result = 0;
             elseif basis_index == 10
                 result = 0;
             elseif basis_index == 11
                 result = 0;
             elseif basis_index == 12
                 result = 0;
             elseif basis_index == 13
                 result = 0;
             end
         elseif der_deg == 2
             if basis_index == 1
                 result = [ (24.*x.*y + 4.*x.^2 + 4.*x.*(4.*x + 4.*y - 5) - 1);...
                            (1 - 4.*y.^2 - 4.*y.*(4.*x + 4.*y - 5) - 24.*x.*y) ];
             elseif basis_index == 2
                 result = [ (24.*x.*y + 4.*x.^2 + 4.*x.*(4.*x + 4.*y - 5));...
                            (- 24.*x.*y - 4.*y.^2 - 4.*y.*(4.*x + 4.*y - 5) - 1) ];
             elseif basis_index == 3
                 result = [ (24.*x.*y + 4.*x.^2 + 4.*x.*(4.*x + 4.*y - 5) + 1);...
                            (- 24.*x.*y - 4.*y.^2 - 4.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 4
                 result = [ (- 144.*x.*y - 24.*x.^2 - 24.*x.*(4.*x + 4.*y - 5));...
                            (144.*x.*y + 24.*y.^2 + 24.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 5
                 result = [ (- 144.*x.*y - 24.*x.^2 - 24.*x.*(4.*x + 4.*y - 5));...
                            (144.*x.*y + 24.*y.^2 + 24.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 6
                 result = [ (- 144.*x.*y - 24.*x.^2 - 24.*x.*(4.*x + 4.*y - 5));...
                            (144.*x.*y + 24.*y.^2 + 24.*y.*(4.*x + 4.*y - 5)) ];
             elseif basis_index == 7
                 result = [ 0;
                            0 ];
             elseif basis_index == 8
                 result = [ 0;
                            0 ];
             elseif basis_index == 9
                 result = [ 0;
                            0 ];
             elseif basis_index == 10
                 result = [ 0;
                            0 ];
             elseif basis_index == 11
                 result = [ 0;
                            0 ];
             elseif basis_index == 12
                 result = [ 0;
                            0 ];
             elseif basis_index == 13
                 result = [ 0;
                            0 ];
             end
         end
        
    elseif basis_type == 3
        
        if der_deg == 0
            if basis_index == 1
                result = [ (x.*y - x.*y.^2 - (x.^2.*y)/2 - y.^3/2 + y.^2 - y/2);...
                            (x.^3/2 + x.^2.*y - x.^2 + (x.*y.^2)/2 - x.*y + x/2) ];
            elseif basis_index == 2
                    result = [ (- 4.*x.^2.*y - 7.*x.*y.^2 + (17.*x.*y)/3 - (7.*y.^3)/3 + 4.*y.^2 - (5.*y)/3);...
                               (- (2.*x.^3)/3 - 7.*x.^2.*y + (7.*x.^2)/3 - 7.*x.*y.^2 + 8.*x.*y - (5.*x)/3) ];
            elseif basis_index == 3
                result = [ (7.*x.^2.*y + 7.*x.*y.^2 - 8.*x.*y + (2.*y.^3)/3 - (7.*y.^2)/3 + (5.*y)/3);...
                           ((7.*x.^3)/3 + 7.*x.^2.*y - 4.*x.^2 + 4.*x.*y.^2 - (17.*x.*y)/3 + (5.*x)/3) ];
            elseif basis_index == 4
                result = [ ((63.*x.^2.*y)/2 - 24.*x.*y + 12.*y.^2 - (21.*y.^3)/2 + 6.*x.*y.^2.*(4.*x + 4.*y - 5));...
                            (24.*x.*y - (63.*x.*y.^2)/2 - 12.*x.^2 + (21.*x.^3)/2 - 6.*x.^2.*y.*(4.*x + 4.*y - 5)) ];
            elseif basis_index == 5
                result = [ (321.*x.*y - (135.*y)/2 - 315.*x.*y.^2 - (567.*x.^2.*y)/2 + 132.*y.^2 - 63.*y.^3 + 6.*x.*y.^2.*(4.*x + 4.*y - 5));...
                           (264.*x.*y - 15.*y - (135.*x)/2 - 189.*x.*y.^2 - 315.*x.^2.*y + (321.*x.^2)/2 - (189.*x.^3)/2 + 15.*y.^2 - 6.*x.^2.*y.*(4.*x + 4.*y - 5) + 3/2) ];
            elseif basis_index == 6
                result = [ (15.*x + (135.*y)/2 - 264.*x.*y + 315.*x.*y.^2 + 189.*x.^2.*y - 15.*x.^2 - (321.*y.^2)/2 + (189.*y.^3)/2 + 6.*x.*y.^2.*(4.*x + 4.*y - 5) - 3/2);...
                            ((135.*x)/2 - 321.*x.*y + (567.*x.*y.^2)/2 + 315.*x.^2.*y - 132.*x.^2 + 63.*x.^3 - 6.*x.^2.*y.*(4.*x + 4.*y - 5)) ];
            elseif basis_index == 7
                result = [ (- 315.*x.^2.*y - 630.*x.*y.^2 + 480.*x.*y - 105.*y.^3 + 240.*y.^2 - 120.*y);...
                           (- 105.*x.^3 - 630.*x.^2.*y + 240.*x.^2 - 315.*x.*y.^2 + 480.*x.*y - 120.*x)  ];
            elseif basis_index == 8
                result = [ (315.*x.^2.*y - 270.*x.*y - 210.*y.^3 + 180.*y.^2 + 15.*y);...
                           (105.*x.^3 - 135.*x.^2 - 630.*x.*y.^2 + 360.*x.*y + 15.*x - 420.*y.^3 + 630.*y.^2 - 240.*y + 15)  ];
            elseif basis_index == 9
                result = [ (- 420.*x.^3 - 630.*x.^2.*y + 630.*x.^2 + 360.*x.*y - 240.*x + 105.*y.^3 - 135.*y.^2 + 15.*y + 15);...
                            (- 210.*x.^3 + 180.*x.^2 + 315.*x.*y.^2 - 270.*x.*y + 15.*x) ];
            elseif basis_index == 10
                result = [ (- 630.*x.^2.*y + 480.*x.*y + 210.*y.^3 - 240.*y.^2);...
                            (- 210.*x.^3 + 240.*x.^2 + 630.*x.*y.^2 - 480.*x.*y) ];
            elseif basis_index == 11
                result = [ (630.*x.^2.*y + 1260.*x.*y.^2 - 900.*x.*y + 420.*y.^3 - 720.*y.^2 + 270.*y);...
                           (210.*x.^3 + 1260.*x.^2.*y - 450.*x.^2 + 1260.*x.*y.^2 - 1440.*x.*y + 270.*x - 180.*y.^2 + 180.*y - 30) ];
            elseif basis_index == 12
                result = [ (- 1260.*x.^2.*y + 180.*x.^2 - 1260.*x.*y.^2 + 1440.*x.*y - 180.*x - 210.*y.^3 + 450.*y.^2 - 270.*y + 30);...
                           (- 420.*x.^3 - 1260.*x.^2.*y + 720.*x.^2 - 630.*x.*y.^2 + 900.*x.*y - 270.*x) ];
            elseif basis_index == 13
                result = [ (- 420.*x.^2.*y + 840.*x.*y.^2 - 140.*y.^3);...
                           (- 140.*x.^3 + 840.*x.^2.*y - 420.*x.*y.^2)  ];
            elseif basis_index == 14
                result = [ (420.*x.^2.*y + 1680.*x.*y.^2 - 840.*x.*y + 1400.*y.^3 - 1680.*y.^2 + 420.*y);...
                           (140.*x.^3 + 1680.*x.^2.*y - 420.*x.^2 + 4200.*x.*y.^2 - 3360.*x.*y + 420.*x + 2800.*y.^3 - 4200.*y.^2 + 1680.*y - 140) ];
            elseif basis_index == 15
                result = [ (2800.*x.^3 + 4200.*x.^2.*y - 4200.*x.^2 + 1680.*x.*y.^2 - 3360.*x.*y + 1680.*x + 140.*y.^3 - 420.*y.^2 + 420.*y - 140);...
                           (1400.*x.^3 + 1680.*x.^2.*y - 1680.*x.^2 + 420.*x.*y.^2 - 840.*x.*y + 420.*x) ];
            elseif basis_index == 16
                result = [ (- x.*y.^2 - x.*y.^2.*(4.*x + 4.*y - 5));...
                           (x.^2.*y + x.^2.*y.*(4.*x + 4.*y - 5))  ];
            elseif basis_index == 17
                result = [ ((10.*y)/3 - 16.*x.*y + 15.*x.*y.^2 + 14.*x.^2.*y - (20.*y.^2)/3 + (10.*y.^3)/3 - x.*y.^2.*(4.*x + 4.*y - 5));...
                           ((10.*x)/3 - (28.*x.*y)/3 + 6.*x.*y.^2 + 13.*x.^2.*y - 8.*x.^2 + (14.*x.^3)/3 + x.^2.*y.*(4.*x + 4.*y - 5))  ];
            elseif basis_index == 18
                result = [ ((28.*x.*y)/3 - (10.*y)/3 - 13.*x.*y.^2 - 6.*x.^2.*y + 8.*y.^2 - (14.*y.^3)/3 - x.*y.^2.*(4.*x + 4.*y - 5));...
                           (16.*x.*y - (10.*x)/3 - 14.*x.*y.^2 - 15.*x.^2.*y + (20.*x.^2)/3 - (10.*x.^3)/3 + x.^2.*y.*(4.*x + 4.*y - 5)) ];
            elseif basis_index == 19
                result = [ (- 3780.*x.^2.*y - 5040.*x.*y.^2 + 4320.*x.*y - 1260.*y.^3 + 2160.*y.^2 - 900.*y);...
                           (- 1260.*x.^3 - 5040.*x.^2.*y + 2160.*x.^2 - 3780.*x.*y.^2 + 4320.*x.*y - 900.*x)  ];
            elseif basis_index == 20
                result = [ (5040.*x.^2.*y + 5040.*x.*y.^2 - 5040.*x.*y + 840.*y.^3 - 1680.*y.^2 + 840.*y);...
                           (1680.*x.^3 + 5040.*x.^2.*y - 2520.*x.^2 + 2520.*x.*y.^2 - 3360.*x.*y + 840.*x)  ];
            elseif basis_index == 21
                result = [ (2520.*x.^2.*y + 5040.*x.*y.^2 - 3360.*x.*y + 1680.*y.^3 - 2520.*y.^2 + 840.*y);...
                           (840.*x.^3 + 5040.*x.^2.*y - 1680.*x.^2 + 5040.*x.*y.^2 - 5040.*x.*y + 840.*x)  ];
            end
         elseif der_deg == 1
            if basis_index == 1
                result = (2.*x.^2 + 4.*x.*y - 3.*x + 2.*y.^2 - 3.*y + 1);
            elseif basis_index == 2
                result = (2.*x.^2 - x);
            elseif basis_index == 3
                result = (2.*y.^2 - y);
            elseif basis_index == 4
                result = (- 24.*x.*y.^2 - 24.*x.^2.*y - 24.*x.*y.*(4.*x + 4.*y - 5));
            elseif basis_index == 5
                result = (- 24.*x.*y.^2 - 24.*x.^2.*y - 24.*x.*y.*(4.*x + 4.*y - 5));
            elseif basis_index == 6
                result = (- 24.*x.*y.^2 - 24.*x.^2.*y - 24.*x.*y.*(4.*x + 4.*y - 5));
            elseif basis_index == 7
                result = 0;
            elseif basis_index == 8
                result = 0;
            elseif basis_index == 9
                result = 0;
            elseif basis_index == 10
                result = 0;
            elseif basis_index == 11
                result = 0;
            elseif basis_index == 12
                result = 0;
            elseif basis_index == 13
                result = 0;
            elseif basis_index == 14
                result = 0;
            elseif basis_index == 15
                result = 0;
            elseif basis_index == 16
                result = (4.*x.*y + 4.*x.*y.^2 + 4.*x.^2.*y + 4.*x.*y.*(4.*x + 4.*y - 5));
            elseif basis_index == 17
                result = (4.*y - 4.*x.*y + 4.*x.*y.^2 + 4.*x.^2.*y - 4.*y.^2 + 4.*x.*y.*(4.*x + 4.*y - 5));
            elseif basis_index == 18
                result = (4.*x - 4.*x.*y + 4.*x.*y.^2 + 4.*x.^2.*y - 4.*x.^2 + 4.*x.*y.*(4.*x + 4.*y - 5));
            elseif basis_index == 19
                result = 0;
            elseif basis_index == 20
                result = 0;
            elseif basis_index == 21
                result = 0;
            end
         elseif der_deg == 2
            if basis_index == 1
                result = [ (4.*x + 4.*y - 3);...
                           (3 - 4.*y - 4.*x) ];
            elseif basis_index == 2
                result = [ 0;...
                           (1 - 4.*x)  ];
            elseif basis_index == 3
                result = [ (4.*y - 1);...
                           0 ];
            elseif basis_index == 4
                result = [ (- 144.*x.*y - 24.*x.^2 - 24.*x.*(4.*x + 4.*y - 5));...
                           (144.*x.*y + 24.*y.^2 + 24.*y.*(4.*x + 4.*y - 5))  ];
            elseif basis_index == 5
                result = [ (- 144.*x.*y - 24.*x.^2 - 24.*x.*(4.*x + 4.*y - 5));...
                           (144.*x.*y + 24.*y.^2 + 24.*y.*(4.*x + 4.*y - 5))  ];
            elseif basis_index == 6
                result = [ (- 144.*x.*y - 24.*x.^2 - 24.*x.*(4.*x + 4.*y - 5));...
                           (144.*x.*y + 24.*y.^2 + 24.*y.*(4.*x + 4.*y - 5))  ];
            elseif basis_index == 7
                result = [ 0;...
                           0  ];
            elseif basis_index == 8
                result = [ 0;...
                           0 ];
            elseif basis_index == 9
                result = [ 0;...
                           0  ];
            elseif basis_index == 10
                result = [ 0;...
                           0  ];
            elseif basis_index == 11
                result = [ 0;...
                           0  ];
            elseif basis_index == 12
                result = [ 0;...
                           0  ];
            elseif basis_index == 13
                result = [ 0;...
                           0  ];
            elseif basis_index == 14
                result = [ 0;...
                           0  ];
            elseif basis_index == 15
                result = [ 0;...
                           0  ];
            elseif basis_index == 16
                result = [ (4.*x + 24.*x.*y + 4.*x.^2 + 4.*x.*(4.*x + 4.*y - 5));...
                           (- 4.*y - 24.*x.*y - 4.*y.^2 - 4.*y.*(4.*x + 4.*y - 5)) ];
            elseif basis_index == 17
                result = [ (24.*x.*y - 8.*y - 4.*x + 4.*x.^2 + 4.*x.*(4.*x + 4.*y - 5) + 4);...
                           (4.*y - 24.*x.*y - 4.*y.^2 - 4.*y.*(4.*x + 4.*y - 5))  ];
            elseif basis_index == 18
                result = [ (24.*x.*y - 4.*x + 4.*x.^2 + 4.*x.*(4.*x + 4.*y - 5));...
                           (8.*x + 4.*y - 24.*x.*y - 4.*y.^2 - 4.*y.*(4.*x + 4.*y - 5) - 4)  ];
            elseif basis_index == 19
                result = [ 0;...
                           0  ];
            elseif basis_index == 20
                result = [ 0;...
                           0  ];
            elseif basis_index == 21
                result = [ 0;...
                           0  ];
            end
        end
        
    end
    
elseif family ==3
    
    if der_deg == 0
        if basis_index == 1
            result = [ (y.*(x + y))/2 - y/2 + (x.*y)/2 + y.*(3.*x - 4.*x.*y).*(x + y - 1);...
                       (x.*(8.*x.^2.*y + 2.*x.^2 + 8.*x.*y.^2 - 6.*x.*y - 3.*x + 1))/2   ];
        elseif basis_index == 2
            result = [ -x.*y.*(4.*y - 3).*(x + y - 1);...
                       x.^2.*(4.*y + 1).*(x + y - 1)  ];
        elseif basis_index == 3
            result = [  x.*y + y.*(3.*x - 4.*x.*y).*(x + y - 1);...
                        x.*y + x.*(x + 4.*x.*y).*(x + y - 1) ];
        elseif basis_index == 4
            result = [ - y.*(x + y) - 3.*x.*y - 6.*y.*(3.*x - 4.*x.*y).*(x + y - 1);...
                        x.*(x + y) - 3.*x.*y - 6.*x.*(x + 4.*x.*y).*(x + y - 1)  ];
        elseif basis_index == 5
            result = [ - y.*(x + y) - 3.*x.*y - 6.*y.*(3.*x - 4.*x.*y).*(x + y - 1);...
                        x.*(x + y) - 3.*x.*y - 6.*x.*(x + 4.*x.*y).*(x + y - 1) - 1  ];
        elseif basis_index == 6
            result = [ 1 - 3.*x.*y - 6.*y.*(3.*x - 4.*x.*y).*(x + y - 1) - y.*(x + y);...
                       x.*(x + y) - 3.*x.*y - 6.*x.*(x + 4.*x.*y).*(x + y - 1)  ];
        end
    elseif der_deg == 1
        if basis_index == 1
            result = 20.*x.^2.*y + 20.*x.*y.^2 - 20.*x.*y - x - y + 1;
        elseif basis_index == 2
            result =  x.*(20.*x.*y - 20.*y + 20.*y.^2 + 1);
        elseif basis_index == 3
            result = y.*(20.*x.*y - 20.*x + 20.*x.^2 + 1);
        elseif basis_index == 4
            result =  -120.*x.*y.*(x + y - 1);
        elseif basis_index == 5
            result = -120.*x.*y.*(x + y - 1);
        elseif basis_index == 6
            result = -120.*x.*y.*(x + y - 1);
        end
    elseif der_deg == 2
        if basis_index == 1
            result = [ 40.*x.*y - 20.*x + 20.*x.^2 - 1;...
                       20.*y - 40.*x.*y - 20.*y.^2 + 1 ];
        elseif basis_index == 2
            result = [ x.*(20.*x + 40.*y - 20);...
                       20.*y - 40.*x.*y - 20.*y.^2 - 1  ];
        elseif basis_index == 3
            result = [ 40.*x.*y - 20.*x + 20.*x.^2 + 1;...
                       -y.*(40.*x + 20.*y - 20)  ];
        elseif basis_index == 4
            result = [ - 120.*x.*(x + y - 1) - 120.*x.*y;...
                       120.*y.*(x + y - 1) + 120.*x.*y  ];
        elseif basis_index == 5
            result = [ - 120.*x.*(x + y - 1) - 120.*x.*y;...
                       120.*y.*(x + y - 1) + 120.*x.*y  ];
        elseif basis_index == 6
            result = [ - 120.*x.*(x + y - 1) - 120.*x.*y;...
                       120.*y.*(x + y - 1) + 120.*x.*y  ];
        end
    end
    
end

