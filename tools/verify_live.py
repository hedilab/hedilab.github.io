#!/usr/bin/env python3
"""After deployment, verify live HTTPS pages, metadata and internal resource URLs.
Usage: python tools/verify_live.py https://OWNER.github.io[/repository] --mode preview
No external DOI or third-party links are opened. Run in the site's actual network environment.
"""
from argparse import ArgumentParser
from html.parser import HTMLParser
from urllib.parse import urlparse,urljoin,urldefrag
from urllib.request import Request,urlopen
from xml.etree import ElementTree as ET
from pathlib import Path
parser=ArgumentParser(description=__doc__);parser.add_argument('url');parser.add_argument('--mode',choices=['preview','production'],default='preview');args=parser.parse_args()
base=args.url.rstrip('/')+'/'
u=urlparse(base)
if u.scheme!='https' or not u.hostname or u.query or u.fragment or u.username or u.password:parser.error('Provide the exact deployed HTTPS base URL')
PAGES=['index.html','research.html','publications.html','people.html','projects.html','news.html','photo.html','contact.html']
class Page(HTMLParser):
 def __init__(self):super().__init__();self.refs=[];self.meta={};self.canonical=[];self.lang=None;self.h1=0;self.anchors=[];self.current=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if tag=='h1':self.h1+=1
  if tag=='meta' and ('name' in a or 'property' in a):self.meta[a.get('name',a.get('property'))]=a.get('content')
  if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
  if tag=='a':
   self.anchors.append(a.get('href'))
   if a.get('aria-current')=='page':self.current.append(a.get('href'))
  if tag in ('a','link') and a.get('href'):self.refs.append(a['href'])
  if tag in ('img','script') and a.get('src'):self.refs.append(a['src'])
cache={}
def fetch(url):
 if url not in cache:
  with urlopen(Request(url,headers={'User-Agent':'HEDI-Lab-Pages-QA/1.0'}),timeout=20) as r:
   assert r.status==200 and r.geturl().startswith(base),(url,r.status,r.geturl())
   content=r.read();assert content,url
   mime=r.headers.get_content_type(); ext=Path(urlparse(url).path).suffix
   expected={'.html':{'text/html'},'.css':{'text/css'},'.js':{'text/javascript','application/javascript'},'.svg':{'image/svg+xml'},'.png':{'image/png'},'.jpg':{'image/jpeg'},'.jpeg':{'image/jpeg'},'.webp':{'image/webp'}}.get(ext)
   if expected:assert mime in expected,(url,mime)
   cache[url]=content
 return cache[url]
fetch(base)
for f in PAGES:
 url=base+f; p=Page();p.feed(fetch(url).decode('utf-8'))
 assert p.anchors.count('./')==3 and 'index.html' not in p.anchors,(f,'Home navigation must use ./')
 assert 'photo.html' in p.anchors,(f,'Photo navigation')
 assert p.current==['./' if f=='index.html' else f],(f,'active navigation')
 assert p.lang=='en' and p.h1==1 and p.meta.get('description'),f
 expected=base if f=='index.html' else url
 assert p.canonical==[expected] and p.meta['og:url']==expected,f
 assert p.meta['robots']==('noindex,nofollow' if args.mode=='preview' else 'index,follow'),f
 assert p.meta['og:image']==base+'assets/brand/social-card.png',f
 fetch(p.meta['og:image'])
 for href in p.refs:
  path=urlparse(href)
  if path.scheme or path.netloc:continue
  local=urldefrag(urljoin(url,href))[0];assert local.startswith(base),(url,href)
  fetch(local)
 print('PASS',f)
robots=fetch(base+'robots.txt').decode('utf-8')
if args.mode=='production':
 ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
 urls={x.text for x in ET.fromstring(fetch(base+'sitemap.xml')).findall('s:url/s:loc',ns)}
 assert urls=={base if f=='index.html' else base+f for f in PAGES}
 assert 'Sitemap: '+base+'sitemap.xml' in robots
else:assert 'Sitemap:' not in robots
print(f'PASS: {len(cache)} live HTTPS page/asset responses; metadata and {args.mode} configuration. External links, browser interaction, search engine indexing and access control are not certified.')
