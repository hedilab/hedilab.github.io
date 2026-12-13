"""Generate the GitHub Pages artifact from validated legacy content and the campaign theme."""
import json, re, shutil, sys, subprocess, os
from pathlib import Path
from html import unescape
from urllib.parse import urlsplit
from html.parser import HTMLParser
import tempfile
root=Path(__file__).resolve().parent
os.chdir(root)
if not (root/'build.py').exists(): raise SystemExit('Install in the website repository root.')
if not (root/'build.py').exists(): raise SystemExit('Install in the website repository root.')
theme=root/'theme'
base=root/'docs'
out=root/'_hedi_pages'
read=lambda p:p.read_text(encoding='utf-8')
write=lambda p,s:p.write_text(s,encoding='utf-8')
if '--validated' not in sys.argv:
 for script in ('make_figures.py','journal_index.py','build.py','verify.py','tests/public_payload_check.py'):
  subprocess.run([sys.executable,script],check=True)
def figure(m):
 key=re.search(r'/(?:ga-)?(trf|kbs|ijhci|jrcs|mdsi)(?:-reliability)?\.svg',m[0])
 if not key: return m[0]
 return '<details class="paper-art"><summary>View research figure</summary>'+read(theme/(key[1]+'.part'))+'</details>'
def news(m):
 date,tag,body=m.groups()
 return f'<article class="home-news-entry"><p>{date} <span>· {tag}</span></p><div>{body}</div></article>'
def render(p):
 old=read(base/p.name)
 body=re.search('<main[^>]*>(.*?)</main>',old,re.S)[1]
 s=read(p)
 if p.stem=='index':
  items=re.finditer('<article class="news-item"[^>]*><div class="paper-meta"><span>(.*?)</span><span>(.*?)</span></div>(.*?)</article>',body,re.S)
  cards=re.findall('<article class="project-card project-compact">.*?</article>',body,re.S)
  s=s.replace('@@NEWS@@',''.join(map(news,items)).replace(' ↗</a>','</a>')).replace('@@PROJECTS@@',''.join(cards).replace(' ↗</a>','</a>'))
  s=s.replace('All six projects and timeline','All projects and timeline')
 elif p.stem=='publications':
  groups=body[body.index('<section class="pub-group"'):]
  groups=re.sub(r'<figure class="visual paper-figure">.*?</figure>',figure,groups,flags=re.S)
  groups=re.sub('<p class="index-caveat">.*?</p>','',groups,flags=re.S)
  s=s.replace('@@GROUPS@@',groups)
  for field in ('year','category'):
   pat='<select id="'+field+'">.*?</select>'
   s=re.sub(pat,lambda _:re.search(pat,body,re.S)[0],s,flags=re.S)
 elif p.stem!='research':
  body=re.sub('<p class="eyebrow">.*?</p>','',body,flags=re.S).replace(' ↗</a>','</a>')
  body=body.replace(' (2027 – present)</p>',' (expected 2027)</p>')
  s=s.replace('@@CONTENT@@',body)
 tags=''.join(re.findall(r'<(?:meta name="robots"|meta property="og:[^"]+"|link rel="canonical")[^>]*>',old))
 s=re.sub(r'<meta property="og:[^"]+"[^>]*>','',s).replace('</head>',tags+'</head>')
 assert '@@' not in s
 return s
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:
   assert a['id'] not in ids, (name,a['id'])
   ids.add(a['id'])
  for key in ('src','href'):
   if a.get(key):refs.append((name,a[key]))
with tempfile.TemporaryDirectory(dir=root) as tmp:
 stage=Path(tmp)/'pages'
 shutil.copytree(theme/'static',stage)
 for name in ['robots.txt','.nojekyll','sitemap.xml']:
  if (base/name).exists():shutil.copy2(base/name,stage/name)
 refs=[];pages={}
 for p in theme.glob('*.html'):
  name=p.name;ids=pages[name]=set()
  html=render(p);write(stage/name,html);Check().feed(html)
  assert 'hero-network.svg' not in html and 'framework-v05.svg' not in html
  if name=='publications.html':
   rows=re.findall('<article class="paper" id="([^"]+)" data-paper[^>]*data-category="([^"]+)"',html)
   catalog={x['id']:x for x in json.loads(read(root/'content/publications.json'))}
   assert len(rows)==len(catalog)>0
   papers=[]
   for pid,cat in rows:
    record=catalog[pid]
    assert record.get('public',True)
    item={k:record.get(k,'') for k in ['title','year','authors','venue','source_url']}
    item['category']=unescape(cat)
    if record.get('doi'):item['source_url']='https://doi.org/'+record['doi']
    papers.append(item)
   write(stage/'papers.json',json.dumps(papers,ensure_ascii=False))
 assert len(pages)==8
 for name,ref in refs:
  u=urlsplit(ref)
  if u.scheme or u.netloc:continue
  path=u.path or name
  target=stage/path
  assert target.resolve().is_relative_to(stage)
  if not target.is_file() and path.startswith('assets/'):
   assert target.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.svg')
   target.parent.mkdir(parents=True,exist_ok=True)
   shutil.copy2(base/path,target)
  assert target.is_file(),(name,ref)
  if u.fragment:assert u.fragment in pages[path],(name,ref)
 for f in stage.rglob('*'):
  if f.is_file():assert f.suffix.lower() in ('.html','.css','.js','.png','.jpg','.jpeg','.webp','.svg','.ttf','.txt','.xml') or f.name in ('.nojekyll','papers.json'),f
 if out.exists():
  if not (out/'figures.js').is_file():raise RuntimeError('Unexpected output directory')
  shutil.rmtree(out)
 stage.rename(out)
print('Validated',len(pages),'pages and',len(rows),'publication records in',out)
