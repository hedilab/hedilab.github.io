#!/usr/bin/env python3
"""Read a user-exported Google Scholar CSV; produce local review TSV, never edit site data.
Usage: python tools/reconcile_scholar.py /path/to/scholar.csv /path/to/review.tsv
Exported data may include unpublished items: keep input and output outside a public repository.
"""
import argparse,csv,json,re,unicodedata
from pathlib import Path
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parents[1]
def norm(v): return ''.join(c for c in unicodedata.normalize('NFKC',str(v or '')).casefold() if c.isalnum())
def doi(v):
 v=str(v or '').strip();v=re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)','',v,flags=re.I)
 return v.casefold() if re.fullmatch(r'10\.\d{4,9}/\S+',v,re.I) else ''
def compare(rows, papers):
 by_doi=defaultdict(set);by_title=defaultdict(set);by_id={p['id']:p for p in papers}
 for p in papers:
  for v in [p.get('doi'),p.get('preprint_doi')]:
   if doi(v):by_doi[doi(v)].add(p['id'])
  for title in [p['title'], *p.get('title_aliases',[])]:
   if norm(title):by_title[norm(title)].add(p['id'])
 found=set();results=[];seen=set()
 for n,row in enumerate(rows,2):
  r={norm(k):str(v or '').strip() for k,v in row.items() if k};title=r.get('title','');d=doi(r.get('doi',''));t=norm(title);yr=r.get('year',''); ids_d=by_doi[d] if d else set();ids_t=by_title[t] if t else set();ids=ids_d|ids_t
  key=(d,t,yr)
  if not title: status='INVALID_NO_TITLE'
  elif key in seen:status='DUPLICATE_INPUT_REVIEW'
  elif len(ids)>1: status='AMBIGUOUS_REVIEW'
  elif len(ids)==1:
   pid=next(iter(ids));p=by_id[pid];already_matched=pid in found;found.add(pid)
   local_dois={doi(p.get('doi')),doi(p.get('preprint_doi'))}-{''}
   if d and local_dois and d not in local_dois:status='DOI_CONFLICT_REVIEW'
   elif yr and str(p.get('year') or '') and yr!=str(p['year']):status='YEAR_CONFLICT_REVIEW'
   elif ids_d and t!=norm(p['title']):status='DOI_MATCH_TITLE_REVIEW'
   elif already_matched:status='REPEATED_SITE_MATCH_REVIEW'
   elif ids_d:status='DOI_MATCH_REVIEW'
   elif t==norm(p['title']):status='TITLE_MATCH_REVIEW'
   else:status='APPROVED_TITLE_ALIAS_MATCH_REVIEW'
  else:status='NEW_CANDIDATE_REVIEW'
  seen.add(key);results.append(dict(status=status,scholar_row=n,site_ids='; '.join(sorted(ids)),title=title,authors=r.get('authors',r.get('author','')),year=yr,venue=r.get('publication',r.get('journal','')),volume=r.get('volume',''),issue=r.get('number',r.get('issue','')),pages=r.get('pages',''),doi=d))
 for p in papers:
  if p['id'] not in found:results.append(dict(status='SITE_ONLY_REVIEW',scholar_row='',site_ids=p['id'],title=p['title'],authors=p.get('authors',''),year=p.get('year') or '',venue=p.get('venue',''),doi=p.get('doi') or p.get('preprint_doi') or ''))
 return results
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('csv_file',type=Path);ap.add_argument('review_tsv',type=Path);a=ap.parse_args()
 with a.csv_file.open(encoding='utf-8-sig',newline='') as f:
  reader=csv.DictReader(f)
  if not reader.fieldnames or 'title' not in {norm(x) for x in reader.fieldnames}:ap.error('CSV requires a Title column; export Google Scholar citations as CSV.')
  rows=list(reader)
 papers=json.loads((ROOT/'content/publications.json').read_text(encoding='utf-8'));result=compare(rows,papers)
 # Protect spreadsheet users from formula injection in untrusted bibliographic exports.
 def safe(v):
  v=str(v or '');return "'"+v if v.startswith(('=','+','-','@','\t','\r')) else v
 with a.review_tsv.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['status','scholar_row','site_ids','title','authors','year','venue','volume','issue','pages','doi'],delimiter='\t');w.writeheader();w.writerows({k:safe(v) for k,v in r.items()} for r in result)
 print('Review only; publications.json unchanged:',dict(Counter(r['status'] for r in result)))
