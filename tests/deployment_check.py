#!/usr/bin/env python3
"""Verify metadata, URL prefixes and safe mode transitions in an isolated build."""
from pathlib import Path
from tempfile import TemporaryDirectory
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import os, subprocess, sys, shutil
ROOT=Path(__file__).resolve().parents[1]
PAGES=('index.html','research.html','publications.html','people.html','projects.html','news.html','photo.html','contact.html')
class Head(HTMLParser):
 def __init__(self): super().__init__(); self.meta={};self.canonical=[];self.lang=None;self.anchors=[];self.current=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if tag=='meta' and ('name' in a or 'property' in a): self.meta[a.get('name',a.get('property'))]=a.get('content')
  if tag=='a':
   self.anchors.append(a.get('href'))
   if a.get('aria-current')=='page':self.current.append(a.get('href'))
  if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
with TemporaryDirectory() as tmp:
 root=Path(tmp)/'site'
 shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns('.git','__pycache__','*.zip','*.csv','*.tsv'))
 def build(mode,url,valid=True):
  env={**os.environ,'HEDI_SITE_MODE':mode,'HEDI_SITE_URL':url}
  p=subprocess.run([sys.executable,'build.py'],cwd=root,env=env,capture_output=True,text=True)
  assert (p.returncode==0)==valid,(mode,url,p.stdout,p.stderr)
  if not valid:return
  docs=root/'docs'
  for fn in PAGES:
   h=Head();h.feed((docs/fn).read_text(encoding='utf-8'))
   assert h.anchors.count('./')==3 and 'index.html' not in h.anchors,fn
   assert 'photo.html' in h.anchors,fn
   assert h.current==['./' if fn=='index.html' else fn],fn
   assert h.lang=='en' and h.meta['description'],fn
   assert h.meta['robots']==('index,follow' if mode=='production' else 'noindex,nofollow'),fn
   if url:
    canonical=url.rstrip('/')+('/' if fn=='index.html' else '/'+fn)
    assert h.canonical==[canonical] and h.meta['og:url']==canonical,fn
    assert h.meta['og:image']==url.rstrip('/')+'/assets/brand/social-card.png',fn
    assert h.meta['twitter:image']==h.meta['og:image'],fn
   else: assert not h.canonical and 'og:image' not in h.meta,fn
  robots=(docs/'robots.txt').read_text()
  assert 'Disallow: /' not in robots # let crawlers see noindex
  sitemap=docs/'sitemap.xml'
  if mode=='production':
   ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
   locs={x.text for x in ET.parse(sitemap).findall('s:url/s:loc',ns)}
   assert locs=={url.rstrip('/')+('/' if f=='index.html' else '/'+f) for f in PAGES}
   assert 'Sitemap: '+url.rstrip('/')+'/sitemap.xml' in robots
  else: assert not sitemap.exists() and 'Sitemap:' not in robots
  subprocess.run([sys.executable,'verify.py'],cwd=root,env=env,check=True,capture_output=True)
  print(f'PASS {mode} {url or "(no site URL)"}: 8 pages; robots, metadata, sitemap and internal references')
 build('preview','')
 build('production','https://example.invalid')
 build('preview','https://example.invalid') # removes stale production sitemap
 build('production','https://example.invalid/hedi-lab')
 build('preview','https://example.invalid/hedi-lab')
 build('production','',False)
 build('preview','http://example.invalid',False)
 build('unknown','https://example.invalid',False)
 print('PASS 3 invalid configuration checks')
