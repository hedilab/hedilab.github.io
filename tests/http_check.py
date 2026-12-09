#!/usr/bin/env python3
"""Actual local HTTP GET tests at domain root and project prefix (no browser or remote requests)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import build_opener,ProxyHandler
from urllib.parse import urljoin,urlparse
from html.parser import HTMLParser
import shutil, mimetypes, json
ROOT=Path(__file__).resolve().parents[1];DOCS=ROOT/'docs'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
class Refs(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag in ('a','link') and a.get('href'):self.links.append(a['href'])
  if tag in ('img','script') and a.get('src'):self.links.append(a['src'])
with TemporaryDirectory() as tmp:
 root=Path(tmp)
 shutil.copytree(DOCS,root/'hedi-lab')
 for f in DOCS.iterdir():
  if f.is_dir():shutil.copytree(f,root/f.name)
  else:shutil.copy2(f,root/f.name)
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
 Thread(target=server.serve_forever,daemon=True).start()
 opener=build_opener(ProxyHandler({}))
 origin=f'http://127.0.0.1:{server.server_port}'
 try:
  for prefix in ('/','/hedi-lab/'):
   seen=set();base=origin+prefix
   def get(url):
    if url in seen:return
    seen.add(url)
    with opener.open(url,timeout=8) as r:
     assert r.status==200 and r.read(),url
     ext=Path(urlparse(url).path).suffix
     expected={'.html':'text/html','.js':None,'.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.txt':'text/plain'}.get(ext)
     if expected:assert r.headers.get_content_type()==expected,(url,r.headers.get_content_type(),expected)
   get(base); get(base+'robots.txt')
   for f in sorted(DOCS.glob('*.html')):
    u=base+f.name;get(u);p=Refs();p.feed(f.read_text(encoding='utf-8'))
    for h in p.links:
     parsed=urlparse(h)
     if parsed.scheme or parsed.netloc:continue
     absurl=urljoin(u,h).split('#',1)[0];assert absurl.startswith(base),(h,absurl)
     get(absurl)
   print(f'PASS actual local HTTP GET: {prefix} - {len(seen)} distinct page/asset requests, including relative paths and MIME types')
 finally: server.shutdown();server.server_close()
