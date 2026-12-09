#!/usr/bin/env python3
"""Static release checks. Standard library; checks local references, not remote URLs."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
from collections import Counter
import json
ROOT=Path(__file__).resolve().parent; DOCS=ROOT/'docs'
class Page(HTMLParser):
 def __init__(self):super().__init__(); self.ids=[]; self.refs=[]; self.h1=0;self.alt_errors=[];self.titles=0;self.papers=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if tag=='h1':self.h1+=1
  if tag=='title':self.titles+=1
  if tag=='img' and not a.get('alt'):self.alt_errors.append(a.get('src',''))
  if tag in ('a','link') and a.get('href'):self.refs.append(a['href'])
  if tag in ('script','img') and a.get('src'):self.refs.append(a['src'])
  if tag=='article' and 'data-paper' in a and a.get('id'):self.papers.append(a['id'])
files=sorted(DOCS.glob('*.html'));assert {x.name for x in files}=={'index.html','research.html','publications.html','people.html','projects.html','news.html','photo.html','contact.html'}
parsed={}
for file in files:
 p=Page();p.feed(file.read_text(encoding='utf-8'));parsed[file.resolve()]=p
 assert p.h1==1 and p.titles==1,(file,p.h1,p.titles)
 assert not p.alt_errors,(file,p.alt_errors)
 assert len(p.ids)==len(set(p.ids)),(file,'duplicate id',Counter(p.ids))
 assert 'photo.html' in p.refs,(file,'Photo navigation missing')
 assert p.refs.count('./')==3 and not any(urlparse(h).path=='index.html' for h in p.refs),(file,'Home links must use the canonical directory URL')
 assert not any('lecture.html' in x or 'teaching.html' in x for x in p.refs),file
n=0; external=set()
for file,p in parsed.items():
 for href in p.refs:
  u=urlparse(href)
  if u.scheme or u.netloc:
   if u.scheme in ('http','https'):external.add(href)
   continue
  target=(file.parent/unquote(u.path)).resolve() if u.path else file
  assert target.is_relative_to(DOCS.resolve()),(file,href)
  if target.is_dir():target=target/'index.html'
  assert target.is_file(),(file,href,'missing')
  if u.fragment and target.suffix=='.html':assert unquote(u.fragment) in parsed[target].ids,(file,href,'broken fragment')
  n+=1
from photo_gallery import load_events, photo_archive
photo_events=load_events()
assert photo_archive(photo_events) in (DOCS/'photo.html').read_text(encoding='utf-8'),'Photo archive is stale; run build.py'
print(f'PASS: Photo archive, {len(photo_events)} events, {sum(len(event["photos"]) for event in photo_events)} registered photos.')
p=json.loads((ROOT/'content/publications.json').read_text(encoding='utf-8'));assert set(x['id'] for x in p)==set(parsed[(DOCS/'publications.html').resolve()].papers)
assert len(p)==len(set(x['id'] for x in p))
assert len({x['doi'].lower() for x in p if x.get('doi')})==sum(bool(x.get('doi')) for x in p)

# Publication display regression: preserve exact author text and existing stars,
# emphasize the director only, and keep internal review notices out of public HTML.
import re
from html import unescape
publication_html=(DOCS/'publications.html').read_text(encoding='utf-8')
author_lines=dict(re.findall(r'<article class="paper" id="([^"]+)"[^>]*>.*?<p class="authors">(.*?)</p>',publication_html,re.S))
assert set(author_lines)=={x['id'] for x in p},'Missing publication author lines'
for x in p:
 raw=author_lines[x['id']]; original=x['authors']
 assert unescape(re.sub(r'</?strong>','',raw))==original,('Author order/text or correspondence marker changed',x['id'])
 names=re.findall(r'<strong>([^<]+)</strong>',raw)
 expected=[m.group(1) for m in re.finditer(r'(?:^|[,&])\s*(Kim,\s*(?:W\.(?:\s*J\.)?|Wonjoon|Woonjoon)|(?:Wonjoon|Woonjoon)\s+Kim|김원준)(?=\s*(?:\*|,|&|\.?\s*$))',original,re.I)]
 assert [unescape(n) for n in names]==expected,('Director-only emphasis failed',x['id'])
assert 'class="item-note"' not in publication_html,'Internal review notice leaked into Publications'
assert 'First-listed author is bold' not in publication_html
assert 'Bold indicates Wonjoon Kim; * denotes corresponding authors (where recorded).' in publication_html
print(f'PASS: director-only author emphasis, original author text and correspondence markers preserved for {len(p)} records; internal review notices removed.')
assert not ({x.name for x in (DOCS/'assets/images/research').iterdir()} & {'framework-overview.webp','human-ai-interaction.webp','multimodal-state-estimation.webp'}), 'Old synthetic result illustrations should not be deployed'
working=json.loads((ROOT/'content/working_papers.json').read_text(encoding='utf-8'));assert all(x.get('public') is True for x in working),'Nonpublic working papers cannot be stored in this repository'
print(f'PASS: {len(files)} HTML pages, {len(p)} publication records, {n} local references, one h1 per page, unique IDs, alt text, no legacy Lecture links, no duplicate DOI.')
print(f'External HTTP(S) URLs found: {len(external)} (availability not checked by this test).')

site=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
research=site['research']; assert len(research)==4 and len({r['id'] for r in research})==4
featured=[r['source_id'] for r in research if r.get('source_id')]
assert featured==site['featured_publications'] and len(featured)==len(set(featured))==4
all_related=[pid for r in research for pid in r['publications']]
assert len(all_related)==len(set(all_related)), 'A publication is assigned to multiple research areas'
assert all(r['source_id'] in r['publications'] for r in research if r.get('source_id'))
print('PASS: four distinct research areas, unique featured IDs and non-overlapping area publication lists.')

kbs=next(x for x in p if x['id']=='kbs-subliminal-learning')
assert kbs['category']=='SCIE/SSCI/AHCI' and kbs.get('publication_status')!='Accepted for Publication'
assert kbs['doi']=='10.1016/j.knosys.2026.117437' and kbs['preprint_doi']=='10.2139/ssrn.7662075' and isinstance(kbs['year'],int)
assert kbs['online_date']=='2026-12-05' and kbs['doi'] in kbs['bibtex']
assert kbs['preprint_doi'] not in kbs['bibtex']
kbs_news=[n for n in site['research_news'] if n.get('publication')==kbs['id']]
assert len(kbs_news)==1 and kbs_news[0]['kind']=='publication' and kbs_news[0]['date']==kbs['online_date']
assert 'https://doi.org/'+kbs['doi'] in kbs_news[0]['source_url']
for fn in ('index.html','research.html','publications.html','news.html'):
 assert 'KBS · Accepted' not in (DOCS/fn).read_text(encoding='utf-8'),fn
assert 'KBS · ACCEPTED' not in (DOCS/'assets/images/research/ga-kbs.svg').read_text(encoding='utf-8')
assert not any(r.get('pending_feature') for r in research)
print('PASS: KBS published-paper record, publisher DOI distinct from SSRN preprint, publication news and graphical abstract label.')

# v0.7 graphical abstract assignments and public-candidate scope.
expected={'ssci-3':'ga-ijhci.svg','ssci-1':'ga-trf.svg','jrcs-ux-2023':'ga-jrcs.svg','kbs-subliminal-learning':'ga-kbs.svg'}
import xml.etree.ElementTree as ET
for r in research:
 image=Path(r['image']);assert image.name==expected[r['source_id']]
 assert r.get('key_findings'),r['source_id']
 pub=next(x for x in p if x['id']==r['source_id']);assert pub['figure']['image']==r['image'] and pub['figure']['key_findings']==r['key_findings']
 svg=ET.parse(DOCS/image).getroot();assert svg.attrib['viewBox']=='0 0 1200 720'
 for name in ['index.html','research.html','publications.html']:
  assert r['image'] in (DOCS/name).read_text(encoding='utf-8'),(name,image)
for path in list(DOCS.rglob('*'))+list((ROOT/'content').glob('*.json'))+[ROOT/'featured_figures.py']:
 if path.is_file() and path.suffix in ('.svg','.html','.json','.py'):
  content=path.read_text(encoding='utf-8');assert 'ga-trf-author-review' not in content and 'EnglishEdited_CLEAN' not in content,('Private review artifact',path)
print('PASS: four correctly mapped graphical abstracts, readable evidence summaries, no private TRF draft markers in public sources.')

# Four-source release checks.
trf=next(x for x in p if x['id']=='ssci-1')
assert trf['doi']=='10.1016/j.trf.2026.103873' and trf['year']==2027
assert '787' not in next(x for x in research if x['source_id']=='jrcs-ux-2023')['alt']
jrcs_text=' '.join(ET.parse(DOCS/'assets/images/research/ga-jrcs.svg').getroot().itertext())
assert all(x not in jrcs_text for x in ['Looks','Cost','787','611','494'])
assert '6,748' in (DOCS/'assets/images/research/ga-jrcs.svg').read_text(encoding='utf-8')
assert '3,734' in (DOCS/'assets/images/research/ga-jrcs.svg').read_text(encoding='utf-8')
assert not list(DOCS.rglob('*.pdf')), 'PDFs must not be included in public website'
# Original figure files require manual per-figure rights approval; only explicitly registered assets are allowed.
for file in DOCS.glob('assets/images/research/originals/*'):
 if file.is_file():
  refs=[v for r in research for v in r.get('additional_visuals',[]) if v.get('image')=='assets/images/research/originals/'+file.name]
  assert len(refs)==1 and refs[0].get('reuse_approval'),('Original artwork without recorded reuse approval',file)
print('PASS: published TRF DOI and JRCS context totals; no PDF files; original artwork approval guard.')

# Journal-level index snapshot consistency (not a live indexing or accession check).
from journal_index import registry, classify, GROUPS, journal_group
reg=registry();js=reg['journals'];pubs={x['id']:x for x in p}
assert len(set(i for j in js.values() for i in j['issn']))==sum(len(j['issn']) for j in js.values()),'Duplicate ISSN in registry'
for jid,j in js.items():
 assert j['sources'] and j['checked_on']==reg['as_of'],jid
 for issn in j['issn']:
  digits=issn.replace('-','');assert len(digits)==8 and digits[:7].isdigit() and digits[-1] in '0123456789X' and (sum((8-i)*int(c) for i,c in enumerate(digits[:7]))+(10 if digits[-1]=='X' else int(digits[-1])))%11==0,(jid,issn)
for x in p:
 ix=classify(x,reg);assert x['category']==ix['group'],('Stale group; run journal_index.py',x['id'])
 if x['category'] not in ('Conference','Book chapters','Index verification pending'):assert x.get('journal_id') in js,x['id']
 assert not (set(ix['year_supported']) & (set(ix['year_unconfirmed'])|set(ix['later_coverage']))),x['id']
 assert not (ix['group']==GROUPS[0] and not set(ix['current'])&{'SCIE','SSCI','AHCI'}),x['id']
assert classify(pubs['scopus-3'],reg)['current']==['ESCI','Scopus','KCI']
assert classify(pubs['scopus-3'],reg)['group']=='ESCI/SCOPUS'
# Grouping rule, including prospective index combinations without inventing records.
for tags,expected in [(['AHCI','Scopus'],'SCIE/SSCI/AHCI'),(['SCIE','SSCI','KCI'],'SCIE/SSCI/AHCI'),(['SSCI'],'SCIE/SSCI/AHCI'),(['ESCI','KCI'],'ESCI/SCOPUS'),(['Scopus','KCI'],'ESCI/SCOPUS'),(['Scopus'],'ESCI/SCOPUS'),(['KCI'],'KCI'),(['KCI Excellent'],'KCI'),([], 'Index verification pending')]:
 assert journal_group(tags)==expected,(tags,expected)

assert 'KCI' not in classify(pubs['sdg-youth-2021'],reg)['year_supported']
assert classify(pubs['ssci-1'],reg)['coverage']=='future-issue'
assert classify(pubs['kbs-subliminal-learning'],reg)['group']==GROUPS[0]
assert classify(pubs['kbs-subliminal-learning'],reg)['current']==['SCIE','Scopus']
assert classify(pubs['kbs-subliminal-learning'],reg)['coverage']!='accepted-or-undated'
assert classify(pubs['ssci-35'],reg)['group']=='Editorials'
class IndexPage(HTMLParser):
 def __init__(self):super().__init__();self.data={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='article' and 'data-paper' in a and a.get('id'):self.data[a['id']]=a
ip=IndexPage();ip.feed((DOCS/'publications.html').read_text(encoding='utf-8'));assert set(ip.data)==set(pubs)
for id,a in ip.data.items():
 ix=classify(pubs[id],reg);research=ix['group'] in GROUPS
 assert a['data-category']==ix['group'] and a['data-indexes']==('|'.join(ix['current']) if research else '') and a['data-coverage']==(ix['coverage'] if research else 'not-applicable'),id
print(f'PASS: {len(js)} journal records and ISSN checksums; registry/category/HTML index and coverage consistency; KBS published classification and editorial exclusion; IEMS, HCIS and TRF edge cases.')
