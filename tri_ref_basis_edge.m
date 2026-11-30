function result = tri_ref_basis_edge(vertice, basis_index, der_deg)
% by Wang Chao on Jan 9 2024
% This function gives the basis edge element of the first family on a
% reference triangle.

% coordinate at Gauss point (reference)
x = vertice(1);
y = vertice(2);

if der_deg == 0
    
    if basis_index == 1
        
        result = [-y; x];
        
    elseif basis_index == 2
        
        result = [-y; x-1];
        
    elseif basis_index == 3
        
        result = [1-y; x];
        
    end
    
elseif der_deg == 1
    
    if basis_index == 1
        
        result = 2;
        
    elseif basis_index ==2
        
        result = 2;
        
    elseif basis_index == 3
        
        result = 2;
        
    end
    
end