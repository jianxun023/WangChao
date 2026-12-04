function Table(el)
  local n=#el.colspecs
  local weights={}
  if n==2 then weights={0.25,0.75}
  elseif n==3 then weights={0.20,0.40,0.40}
  else for i=1,n do weights[i]=1/n end end
  for i=1,n do el.colspecs[i]={el.colspecs[i][1],weights[i]} end
  return {pandoc.RawBlock('latex','\\begingroup\\small\\setlength{\\tabcolsep}{3pt}'),el,pandoc.RawBlock('latex','\\endgroup')}
end
function Math(el)
  if el.mathtype=='DisplayMath' then
    local s=el.text
    local tag=s:match('(\\tag%b{})') or ''
    local body=s:gsub('\\tag%b{}','')
    return pandoc.RawInline('latex','\\begin{equation*}\\begin{adjustbox}{max width=.97\\linewidth}$\\displaystyle '..body..'$\\end{adjustbox}'..tag..'\\end{equation*}')
  end
end
