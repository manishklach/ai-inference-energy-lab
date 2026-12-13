from pathlib import Path
import re,json,subprocess,posixpath,os,urllib.parse
files=set(subprocess.check_output(['git','ls-files'],text=True).splitlines())
docs={p:Path(p).read_text(encoding='utf8') for p in files if p.endswith('.md')}
blocks=[]; urls=set();n=0;bad=[]
for p,s in docs.items():
 blocks+=re.findall(r'(?ms)^(?:~~~|\x60{3})mermaid\s*\n(.*?)^(?:~~~|\x60{3})',s)
 for u in re.findall(r'\]\(([^)\s]+)',s):
  if u.startswith('http'):urls.add(u);continue
  if ':' in u:continue
  path,_,anchor=urllib.parse.unquote(u).partition('#')
  q=posixpath.normpath(posixpath.join(posixpath.dirname(p),path)) if path else p
  n+=1
  if q not in files and not any(x.startswith(q+'/') for x in files):bad.append((p,u))
  if anchor and q in docs:
   slugs=[re.sub(r'[^\w -]','',t.lower()).replace(' ','-') for t in re.findall(r'^#+ (.*)$',docs[q],re.M)]
   if anchor not in slugs:bad.append((p,u))
print(len(docs),n,len(urls),len(blocks),bad[:20])

if bad:
    raise SystemExit("Invalid local documentation links")
