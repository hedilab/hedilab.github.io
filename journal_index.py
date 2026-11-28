"""Single source of truth for the journal-level index snapshot.
This module does not query or assert article-level accession numbers.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
INDEX_ORDER=['SCIE','SSCI','AHCI','ESCI','Scopus','KCI','KCI Excellent']
GROUPS=['SCIE/SSCI/AHCI','ESCI/SCOPUS','KCI','Index verification pending']

def journal_group(indexes):
 """Exclusive display group. Use AHCI for Arts & Humanities Citation Index."""
 indexes=set(indexes)
 if indexes & {'SCIE','SSCI','AHCI'}:return GROUPS[0]
 if indexes & {'ESCI','Scopus'}:return GROUPS[1]
 if indexes & {'KCI','KCI Excellent'}:return GROUPS[2]
 return GROUPS[-1]
NON_RESEARCH=['Accepted journal articles','Editorials','Book chapters','Conference']
CATEGORIES=GROUPS+NON_RESEARCH

def registry():
 return json.loads((ROOT/'content/journal_index.json').read_text(encoding='utf-8'))

def classify(p,reg):
 """Return category, current index tags, coverage evidence and caveats.
 Grouping is intentionally CURRENT venue status; not historical accreditation.
 A missing start year means unknown, not non-coverage.
 """
 cat=p['category']; jid=p.get('journal_id'); snapshot=reg['as_of']; j=reg['journals'].get(jid)
 if cat in ('Book chapters','Conference'):
  assert not jid,(p['id'],jid)
  return dict(group=cat,current=[],year_supported=[],year_unconfirmed=[],later_coverage=[],coverage='not-applicable')
 if not j:
  return dict(group=cat if cat in NON_RESEARCH else GROUPS[-1],current=[],year_supported=[],year_unconfirmed=[],later_coverage=[],coverage='pending')
 current=[i for i in INDEX_ORDER if i in j['current_indexes']]
 assert set(current)==set(j['current_indexes'])==set(j['coverage_start_year']),jid
 if cat in NON_RESEARCH: group=cat
 else:group=journal_group(current)
 year=p.get('year'); starts=j['coverage_start_year']; now=int(snapshot[:4])
 if cat=='Accepted journal articles' or not year:
  state='accepted-or-undated';yes=[];unknown=[];later=[]
 elif year>now:
  state='future-issue';yes=[];unknown=[];later=[]
 else:
  yes=[i for i in current if (starts[i] is not None and starts[i]<=year) or year in j.get('confirmed_years',{}).get(i,[])]
  # A current source establishes current-year journal coverage as of check date, not article indexing.
  if year==now: yes=[i for i in current if starts[i] is None or starts[i]<=year]
  unknown=[i for i in current if i not in yes and starts[i] is None and year<now]
  later=[i for i in current if starts[i] is not None and starts[i]>year]
  state='partial' if unknown else ('changed' if later else ('year-supported' if current else 'pending'))
 return dict(group=group,current=current,year_supported=yes,year_unconfirmed=unknown,later_coverage=later,coverage=state)

if __name__=='__main__':
 import csv,collections
 pfile=ROOT/'content/publications.json';papers=json.loads(pfile.read_text(encoding='utf-8'));reg=registry()
 # Preserve legacy group for audit, but persist the new derived group for other tools.
 for p in papers:
  p.setdefault('pre_index_review_category',p['category'])
  p.setdefault('legacy_category',p['category'])
  p['category']=classify(p,reg)['group']
 pfile.write_text(json.dumps(papers,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 # Audit all 98 records, including explicit N/A for non-journal works.
 fields=['id','year','type','title','venue','doi','previous_group','current_group','journal_id','journal_title','issn','current_journal_indexes','publication_year_supported_indexes','publication_year_unconfirmed_indexes','coverage_starts_after_publication_year','coverage_status','coverage_start_year_by_index','individually_confirmed_years','checked_on','evidence_type','source_urls','notes','article_level_index_verified']
 with (ROOT/'JOURNAL_INDEX_AUDIT.tsv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader()
  for p in papers:
   x=classify(p,reg);j=reg['journals'].get(p.get('journal_id'),{});w.writerow(dict(id=p['id'],year=p.get('year') or '',type='Journal article' if x['group'] in GROUPS else x['group'],title=p['title'],venue=p['venue'],doi=p.get('doi',''),previous_group=p['pre_index_review_category'],current_group=x['group'],journal_id=p.get('journal_id',''),journal_title=j.get('title',''),issn='; '.join(j.get('issn',[])),current_journal_indexes='; '.join(x['current']),publication_year_supported_indexes='; '.join(x['year_supported']),publication_year_unconfirmed_indexes='; '.join(x['year_unconfirmed']),coverage_starts_after_publication_year='; '.join(x['later_coverage']),coverage_status=x['coverage'],coverage_start_year_by_index='; '.join(f'{i}: {v if v is not None else "unknown"}' for i,v in j.get('coverage_start_year',{}).items()),individually_confirmed_years=json.dumps(j.get('confirmed_years',{}),ensure_ascii=False),checked_on=j.get('checked_on',''),evidence_type=j.get('evidence_type',''),source_urls=' | '.join(j.get('sources',[])),notes=j.get('notes',''),article_level_index_verified='Not independently audited' if j else 'Not applicable'))
 fields2=['journal_id','title','issn','current_indexes','coverage_start_year','confirmed_years','checked_on','evidence_type','sources','notes','published_article_count','editorial_count','accepted_count']
 with (ROOT/'JOURNAL_INDEX_REGISTRY.tsv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields2,delimiter='\t');w.writeheader()
  for jid,j in reg['journals'].items():
   matches=[p for p in papers if p.get('journal_id')==jid];row={k:v for k,v in j.items()};row['journal_id']=jid
   for k in ['issn','current_indexes','sources']:row[k]=' | '.join(row[k])
   row['coverage_start_year']='; '.join(f'{i}: {v if v is not None else "unknown"}' for i,v in j['coverage_start_year'].items())
   row['confirmed_years']=json.dumps(j.get('confirmed_years',{}),ensure_ascii=False);row.update(published_article_count=sum(p['category'] in GROUPS for p in matches),editorial_count=sum(p['category']=='Editorials' for p in matches),accepted_count=sum(p['category']=='Accepted journal articles' for p in matches));w.writerow(row)
 print('Groups:',dict(collections.Counter(p['category'] for p in papers)))
 print('Current tags (published research papers):',dict(collections.Counter(i for p in papers if p['category'] in GROUPS for i in classify(p,reg)['current'])))
 print('Coverage status (published research papers):',dict(collections.Counter(classify(p,reg)['coverage'] for p in papers if p['category'] in GROUPS)))
