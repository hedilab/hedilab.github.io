#!/usr/bin/env python3
"""Preflight for public deployment. Not a substitute for human consent/license review."""
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]; DOCS=ROOT/'docs'
allowed={'.html','.css','.js','.svg','.png','.jpg','.jpeg','.webp','.ico','.txt','.xml','.woff2'}
for p in DOCS.rglob('*'):
 if p.is_dir():continue
 assert not p.is_symlink(),('Symlink in published payload',p)
 assert p.suffix.lower() in allowed or p.name in {'.nojekyll','.gitkeep'},('Disallowed published file type',p)
 assert not any(s in p.name.lower() for s in ('author-review','review_only','citations.csv','private','_review.zip')),p
for p in (ROOT/'content').glob('*.json'):
 data=json.loads(p.read_text(encoding='utf-8'))
 def visit(x):
  if isinstance(x,dict):
   assert x.get('public') is not False,('Nonpublic record in public repository JSON',p)
   for y in x.values():visit(y)
  elif isinstance(x,list):
   for y in x:visit(y)
 visit(data)
# Reject unreferenced personal photographs. Author consent still has to be checked by the site owner.
people=json.loads((ROOT/'content/people.json').read_text(encoding='utf-8'))
registered={x.get('image') for x in [people['director'],*people['researchers'],*people['alumni']] if x.get('public',True)}
for subdir in ('people','alumni'):
 for p in (DOCS/'assets/images'/subdir).rglob('*'):
  if p.is_file() and p.name!='.gitkeep':assert p.relative_to(DOCS).as_posix() in registered,('Unregistered portrait',p)
sys.path.insert(0,str(ROOT))
from photo_gallery import load_events
photo_events=load_events()
assert not list(DOCS.rglob('*.pdf'))
print('PASS: public asset types, JSON public flags, referenced portraits and event photos, no raw PDFs/review archives; human approval still required.')
