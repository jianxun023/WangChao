-- Typesetting only; scientific source files are never edited.
local header_text={}
local function raw_text(latex,original)
  header_text[latex]=original
  return pandoc.RawInline('latex',latex)
end
function Code(el)
  local s=el.text
  if not s:find('[{}\n]') then
    return raw_text('\\nolinkurl{' .. s .. '}',s)
  end
end
function Str(el)
  -- Allow wrapping of long machine identifiers and full-precision numbers.
  if (#el.text > 15 or (#el.text > 8 and el.text:find('_'))) and el.text:match('^[A-Za-z0-9_.,%-]+$') then
    return raw_text('\\nolinkurl{'..el.text..'}',el.text)
  end
  if #el.text > 25 then
    local escapes={['\\']='\\textbackslash{}',['{']='\\{',['}']='\\}',
      ['%']='\\%',['#']='\\#',['&']='\\&',['$']='\\$',['_']='\\_',
      ['^']='\\textasciicircum{}',['~']='\\textasciitilde{}'}
    local out={}
    for _,cp in utf8.codes(el.text) do
      local c=utf8.char(cp)
      table.insert(out,escapes[c] or c)
      if c=='=' or c=='+' or c=='−' or c=='_' or c==',' or c=='/' or c=='≤' or c=='≥' then
        table.insert(out,'\\allowbreak{}')
      end
    end
    return raw_text(table.concat(out),el.text)
  end
end
function Math(el)
  el.text=el.text:gsub('([A-Za-z])̃','\\tilde{%1}'):gsub('([A-Za-z])̂','\\hat{%1}')
  if el.mathtype=='DisplayMath' then
    local s=el.text
    local tag=s:match('(\\tag%b{})') or ''
    local body=s:gsub('\\tag%b{}',''):gsub('^%s+',''):gsub('%s+$','')
    if tag=='\\tag{P10}' or (tag=='\\tag{D1}' and s:find('ell_')) then
      body=body:gsub('\\quad','\\\\')
      el.text='\\begin{gathered}'..body..'\\end{gathered}'..tag
    elseif tag=='\\tag{OR11}' then
      body=body:gsub('\\qquad','\\\\')
      el.text='\\begin{gathered}'..body..'\\end{gathered}'..tag
    elseif tag=='\\tag{SG3}' or tag=='\\tag{OR3}' or
      (s:find('L_0=K',1,true) and s:find('widetilde S_j=P',1,true)) then
      local k=0
      body=body:gsub('\\quad',function() k=k+1; if k==2 then return '\\\\' else return '\\quad' end end)
      el.text='\\begin{gathered}'..body..'\\end{gathered}'..tag
    end
  end
  return el
end
function Header(el)
  -- Plain text in bookmarks; URL-format macros are inappropriate there.
  return el:walk({RawInline=function(x)
    if header_text[x.text] then return pandoc.Str(header_text[x.text]) end
    local value=x.text:match('^\\nolinkurl{(.-)}$')
    if value then return pandoc.Str(value) end
  end})
end
function Table(el)
  local n=#el.colspecs
  local weights={}
  if n==2 then weights={0.32,0.68}
  elseif n==3 then weights={0.20,0.40,0.40}
  else for i=1,n do weights[i]=1/n end end
  for i=1,n do el.colspecs[i]={el.colspecs[i][1],weights[i]} end
  return {pandoc.RawBlock('latex','\\begingroup\\small\\setlength{\\tabcolsep}{3pt}'), el,
    pandoc.RawBlock('latex','\\endgroup')}
end
function Image(el)
  el.attributes.width='94%'
  return el
end
