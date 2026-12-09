#!/usr/bin/env python3
"""Build static GitHub Pages HTML from JSON; standard library only."""
from pathlib import Path
from html import escape
import json, re, os
from urllib.parse import urlsplit
from datetime import date
from xml.etree import ElementTree as ET
from journal_index import CATEGORIES, GROUPS, INDEX_ORDER, classify, registry
from photo_gallery import load_events, photo_archive
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs'
OUT.mkdir(exist_ok=True)
def load(n): return json.loads((ROOT/'content'/f'{n}.json').read_text(encoding='utf-8'))
brand=load('brand'); active_brand=brand['active']; site_url=os.environ.get('HEDI_SITE_URL','').rstrip('/')
if site_url:
 u=urlsplit(site_url)
 if u.scheme!='https' or not u.netloc or u.query or u.fragment or u.username or u.password: raise ValueError('HEDI_SITE_URL must be a public HTTPS base URL')
site_mode=os.environ.get('HEDI_SITE_MODE','preview').strip().lower()
if site_mode not in ('preview','production'): raise ValueError('HEDI_SITE_MODE must be preview or production')
if site_mode=='production' and not site_url: raise ValueError('Production builds require HEDI_SITE_URL')
s=load('site'); papers=load('publications'); projects=load('projects'); people=load('people'); working=load('working_papers')
papers=sorted(papers,key=lambda x: (-(x.get('year') or 0),x.get('legacy_number',0)))
by_id={p['id']:p for p in papers}; project_by_id={p['id']:p for p in projects}
INDEX_REGISTRY=registry()
for p in papers:
 p['category']=classify(p,INDEX_REGISTRY)['group']
if len(by_id)!=len(papers) or len(project_by_id)!=len(projects): raise ValueError('Duplicate content ID')
if any(p['category'] not in CATEGORIES for p in papers): raise ValueError('Unknown publication group')
assert len({p['doi'].lower() for p in papers if p.get('doi')})==sum(bool(p.get('doi')) for p in papers), 'Duplicate DOI'
for r in s['research']:
 if set(r['publications'])-by_id.keys() or set(r['projects'])-project_by_id.keys(): raise ValueError('Unresolved research references: '+r['id'])
if set(s['featured_publications'])-by_id.keys(): raise ValueError('Unresolved featured publications')
for p in projects:
 if (set(p.get('related_publications',[]))|{x['id'] for x in p.get('funded_publications',[])}) <= by_id.keys(): pass
 else: raise ValueError('Unresolved project publication: '+p['id'])
for n in s.get('research_news',[]):
 if n.get('publication') and n['publication'] not in by_id: raise ValueError('Unresolved news publication')
 if n.get('project') and n['project'] not in project_by_id: raise ValueError('Unresolved news project')
for p in people['researchers']+people['alumni']:
 if set(p.get('research_projects',[]))-project_by_id.keys(): raise ValueError('Unresolved member project: '+p['name'])

def e(t): return escape(str(t),quote=True)
def link(url,label,cls=''): return f'<a class="{e(cls)}" href="{e(url)}">{e(label)}</a>'
def tags(items): return '<div class="tags">'+''.join(f'<span>{e(x)}</span>' for x in items)+'</div>'
def section(k,title,body,extra=''): return f'<section class="section {extra}"><div class="section-heading"><p class="eyebrow">{e(k)}</p><h2>{e(title)}</h2></div>{body}</section>'
def pageintro(k,title,desc): return f'<section class="page-intro"><p class="eyebrow">{e(k)}</p><h1>{e(title)}</h1><p class="lead">{e(desc)}</p></section>'
def note(t): return f'<p class="note">{e(t)}</p>'
photo_events=load_events()
nav=[('index.html','Home'),('research.html','Research'),('publications.html','Publications'),('people.html','People'),('projects.html','Projects'),('news.html','News'),('photo.html','Photo'),('contact.html','Contact')]
def page(fname,title,desc,body):
 n=''.join(f'<a href="{"./" if f=="index.html" else f}"'+(' aria-current="page"' if f==fname else '')+f'>{t}</a>' for f,t in nav)
 robots_meta='index,follow' if site_mode=='production' else 'noindex,nofollow'
 share_meta=''
 if site_url:
  canonical=site_url+('/' if fname=='index.html' else '/'+fname)
  share_meta=f'<link rel="canonical" href="{e(canonical)}"><meta property="og:url" content="{e(canonical)}"><meta property="og:image" content="{e(site_url)}/assets/brand/social-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="HEDI Lab, Human Experience &amp; Data Intelligence Laboratory"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{e(site_url)}/assets/brand/social-card.png">'
 html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(desc)}"><meta name="robots" content="{robots_meta}"><meta name="theme-color" content="#112D3C"><meta property="og:type" content="website"><meta property="og:site_name" content="HEDI Lab"><meta property="og:title" content="{e(title)} | HEDI Lab"><meta property="og:description" content="{e(desc)}">{share_meta}<title>{e(title)} | HEDI Lab</title><link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="assets/favicon.png" type="image/png" sizes="32x32"><link rel="stylesheet" href="assets/style.css"><script src="assets/site.js" defer></script></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="nav-wrap"><a class="brand" href="./"><img class="brand-mark" src="assets/brand/{e(active_brand)}-mark.svg" width="44" height="44" alt="HEDI Lab symbol" aria-hidden="true"><span><strong>HEDI<span class="brand-accent"> Lab</span></strong><small>Human Experience &amp; Data Intelligence Laboratory</small></span></a><button class="menu-toggle" type="button" aria-controls="main-nav" aria-expanded="false">Menu</button><nav id="main-nav" aria-label="Main navigation">{n}</nav></div></header><main id="main" class="main-wrap" tabindex="-1">{body}</main><footer><div class="footer-wrap"><div><a class="footer-brand" href="./"><img src="assets/brand/{e(active_brand)}-dark.svg" alt="HEDI Lab symbol" aria-hidden="true" width="36" height="36">HEDI Lab</a><p>{e(s['affiliation'])}</p><p>Human Experience &amp; Data Intelligence Laboratory</p></div><div><p class="footer-title">Contact</p><p>{e(s['address'])}</p>{link('mailto:'+s['email'],s['email'])}<br>{link('tel:'+s.get('phone',''),s.get('phone',''))}</div><div><p class="footer-title">Explore</p>{link('publications.html','Publications')}<br>{link('people.html','People')}<br>{link('contact.html','Join / collaborate')}</div></div><div class="footer-bottom"><span>© HEDI Lab · Dongduk Women’s University</span><a href="{e(s['legacy'])}">Legacy website</a></div></footer></body></html>'''
 (OUT/fname).write_text(html,encoding='utf-8')
def asset_exists(path):
 if not path or not isinstance(path,str): return False
 rel=Path(path)
 if rel.is_absolute() or '..' in rel.parts: return False
 target=(OUT/rel).resolve()
 return target.is_relative_to(OUT.resolve()) and target.is_file()
def image_figure(info,cls=''):
 path=info.get('image','')
 if not asset_exists(path): return ''
 alt=info.get('alt','Research illustration'); caption=info.get('caption','')
 label=info.get('visual_type','Conceptual overview')
 source=link(info['source_url'],info.get('source_label','Source study')+' ↗') if info.get('source_url') else ''
 original=link(info['original_figure_url'],'Publisher figure ↗') if info.get('original_figure_url') else ''
 key_points=info.get('key_findings',[])
 details=('<details class="figure-evidence"><summary>Read figure findings</summary><ul>'+''.join('<li>'+e(point)+'</li>' for point in key_points)+'</ul></details>') if key_points else ''
 return f'<figure class="visual {e(cls)}"><div class="figure-type">{e(label)}</div><a class="visual-link" href="{e(path)}" target="_blank" rel="noopener" aria-label="Open full-size illustration in a new tab"><img src="{e(path)}" alt="{e(alt)}" loading="lazy" decoding="async"></a><figcaption><span>{e(caption)}</span><span class="figure-links">{source}{original}<a href="{e(path)}" target="_blank" rel="noopener">Full size ↗</a></span></figcaption>{details}</figure>'
def author_names(value):
 # Legacy English citations use Surname, Initials.; Korean names are comma separated.
 value=value.strip().replace(', & ', ', ').replace(' & ', ', ')
 if re.search(r'[가-힣]',value): return [x.strip().rstrip('.') for x in value.split(',') if x.strip()]
 return [x.strip() for x in re.split(r',\s+(?=[^,]+,\s*[A-Za-z]\.)',value) if x.strip()]
def tex(value):
 # Preserve Unicode and protect special characters in copied BibTeX.
 return ''.join({'&':r'\&','%':r'\%','#':r'\#','_':r'\_','{':r'\{','}':r'\}','\\':r'\textbackslash{}'}.get(c,c) for c in str(value))
def bibtex(p):
 if p.get('bibtex'): return p['bibtex']
 names=author_names(p['authors']); author=' and '.join(tex(a.replace('*','').strip()) for a in names)
 isconf=p['category']=='Conference'; ischapter=p['category']=='Book chapters'; kind='inproceedings' if isconf else ('incollection' if ischapter else 'article')
 # Infer venue only when the legacy citation separates a numeric volume or page span.
 venue=p['venue'].rstrip('.')
 match=re.search(r',\s+(\d+)(?:\(([^)]+)\))?(?:,\s+(.+))?$',venue)
 fields=[('author',author),('title','{'+tex(p['title'])+'}')]
 if match:
  name=venue[:match.start()]; fields.append(('booktitle' if isconf or ischapter else 'journal',tex(name)))
  if not isconf: fields.append(('volume',match.group(1)))
  if match.group(2) and not isconf: fields.append(('number',tex(match.group(2))))
  if match.group(3) and re.fullmatch(r'\d+[–-]\d+',match.group(3)): fields.append(('pages',match.group(3).replace('–','--').replace('---','--')))
  elif match.group(3) and re.fullmatch(r'[A-Za-z]?\d+',match.group(3)): fields.append(('eid',match.group(3)))
 else:
  name=venue; pm=re.search(r',\s+(\d+)[–-](\d+)$',venue)
  if pm: name=venue[:pm.start()];fields.append(('pages',pm.group(1)+'--'+pm.group(2)))
  fields.append(('booktitle' if isconf or ischapter else 'journal',tex(name)))
 if p.get('year'): fields.append(('year',str(p['year'])))
 if p.get('doi'): fields.append(('doi',tex(p['doi'])))
 # Legacy entries sometimes lack an article number or complete proceedings metadata.
 fields.append(('note',tex('Generated citation (verify against publisher): '+p['venue'])))
 return '@'+kind+'{hedilab-'+p['id']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields)+'\n}'
# Match the director as a complete author name, not the first-listed author.
# The existing asterisks are correspondence metadata and must remain unchanged.
DIRECTOR_NAME=re.compile(r'(?:^|[,&])\s*(?P<name>Kim,\s*(?:W\.(?:\s*J\.)?|Wonjoon|Woonjoon)|(?:Wonjoon|Woonjoon)\s+Kim|김원준)(?=\s*(?:\*|,|&|\.?\s*$))',re.IGNORECASE)
def author_html(p):
 original=p['authors']; parts=[]; last=0
 for match in DIRECTOR_NAME.finditer(original):
  start,end=match.span('name')
  parts.extend((e(original[last:start]),'<strong>'+e(original[start:end])+'</strong>'));last=end
 parts.append(e(original[last:]))
 return ''.join(parts)
def paper(p,compact=False):
 year=str(p['year']) if p['year'] else 'Year pending'
 links=''
 if p.get('doi'): links+=link('https://doi.org/'+p['doi'],'DOI ↗','paper-link')
 if p.get('preprint_url'): links+=link(p['preprint_url'],'SSRN preprint ↗','paper-link')
 if p.get('publisher_url'): links+=link(p['publisher_url'],'Publisher ↗','paper-link')
 if p.get('source_url') and not compact and p.get('source_url')!=p.get('preprint_url'): links+=link(p['source_url'],'Source record ↗','paper-link')
 if p.get('data'): links+=link(p['data'],'Data ↗','paper-link')
 if p.get('code'): links+=link(p['code'],'Code ↗','paper-link')
 if not compact: links+=f'<button class="paper-link copy-bib" type="button" data-bibtex="{e(bibtex(p))}">Copy BibTeX</button>'
 search=p['title']+' '+p['authors']+' '+p['venue']+' '+str(p.get('keywords',''))+' '+p.get('doi','')+' '+p.get('preprint_doi','')+' '+p.get('publication_status','')+' '+' '.join(p.get('search_aliases',[]))
 kind='Conference' if p['category']=='Conference' else ('Book chapter' if p['category']=='Book chapters' else ('Editorial' if p['category']=='Editorials' else 'Journal'))
 ix=classify(p,INDEX_REGISTRY);j=INDEX_REGISTRY['journals'].get(p.get('journal_id'),{});is_research=ix['group'] in GROUPS
 meta=f'<span>{e(year)}</span><span>{e(p["category"])}</span>'
 indexmeta=''
 if j:
  indexmeta='<div class="index-row"><span class="index-caption">Current journal indexes:</span>'+''.join(f'<span class="index-tag">{e(i)}</span>' for i in ix['current'])+'</div>'
  if not compact:
   state=ix['coverage'];supported=' / '.join(ix['year_supported']);unconfirmed=' / '.join(ix['year_unconfirmed']);later=' / '.join(ix['later_coverage'])
   messages={'year-supported':f'Coverage evidence supports {year}: {supported}.','changed':f'{year} coverage supported: {supported}. Later-listed coverage: {later} (not attributed to this publication year).','partial':f'{year} coverage supported: {supported or "not independently established"}. Historical coverage pending: {unconfirmed}.','future-issue':f'Future issue year; {year} coverage is not asserted. Journal snapshot is current as of the stated date.','accepted-or-undated':'Journal-level information only; accepted paper is not counted as an indexed published article.'}
   message=messages.get(state,'Historical coverage pending.')
   if state in ('changed','partial','future-issue','accepted-or-undated'):indexmeta+=f'<p class="index-caveat">{e(message)}</p>'
   if ix['group']=='Editorials':message+=' Editorial, excluded from research-paper totals.'
   if j.get('notes'):message+=' '+j['notes']
   source_links=' · '.join(link(url,f'Source {n+1}') for n,url in enumerate(j['sources']))
   indexmeta+=f'<details class="index-evidence"><summary>Index evidence and coverage</summary><p>{e(message)}</p><p>ISSN: {e(" / ".join(j["issn"]))} · Checked {e(j["checked_on"])} · {e(j["evidence_type"])}</p><p>{source_links}</p></details>'
 search+=' '+ ' '.join(ix['current'])
 if p.get('publication_status'): meta+=f'<span class="status active">{e(p["publication_status"])}</span>'
 if p.get('scope'): meta+=f'<span>{e(p["scope"])}</span>'
 verified=p.get('verification','').startswith('Bibliographic identity verified')
 if not compact: meta+=f'<span class="record-status">{"Source matched" if verified else ("Scholar record" if p.get("scholar_matched") else "Verification pending")}</span>'
 figure=image_figure(p['figure'],'paper-figure') if p.get('figure') and not compact else ''
 title=e(p['title']) if not compact else f'<a href="publications.html#{e(p["id"])}">{e(p["title"])}</a>'
 identity=f' id="{e(p["id"])}"' if not compact else ''
 return f'''<article class="paper{' compact' if compact else ''}"{identity} data-paper data-verified="{str(verified).lower()}" data-type="{kind}" data-category="{e(p['category'])}" data-year="{e(year)}" data-indexes="{e('|'.join(ix['current']) if is_research else '')}" data-coverage="{e(ix['coverage'] if is_research else 'not-applicable')}" data-scope="{e(p.get('scope','Unverified'))}" data-search="{e(search)}"><div class="paper-meta">{meta}</div><h3>{title}</h3><p class="authors">{author_html(p)}</p><p class="venue">{e(p['venue'])}</p>{indexmeta}{figure}{'<div class="paper-links">'+links+'</div>' if links else ''}</article>'''
def framework():
 f=s['framework']; steps=''.join(f'<li><span>0{i+1}</span><strong>{e(x["title"])}</strong><p>{e(x["text"])}</p></li>' for i,x in enumerate(f['steps']))
 return image_figure(f,'framework-visual')+'<ol class="framework-steps">'+steps+'</ol>'
def representative(x):
 pid=x.get('source_id')
 if pid:
  p=by_id[pid]
  return f'<div class="featured-citation"><span class="feature-label">Featured study</span><a href="publications.html#{e(pid)}">{e(p["title"])}</a><small>{e(p["venue"])}{(" · "+e(p["publication_status"])) if p.get("publication_status") else ""}</small></div>'
 pending=x.get('pending_feature',{})
 return f'<div class="featured-citation"><span class="feature-label">Featured study reserved</span><strong>{e(pending.get("venue",""))}</strong><small>{e(pending.get("status",""))}</small></div>'
def research_cards():
 cards=[]
 for i,x in enumerate(s['research'],1):
  img=x['image']; assert asset_exists(img)
  visual=f'<figure class="feature-preview"><a href="{e(img)}" target="_blank" rel="noopener" aria-label="Open full-size graphical abstract for {e(x["title"])}"><img src="{e(img)}" alt="{e(x["alt"])}" width="1200" height="720" loading="lazy" decoding="async"></a><figcaption><span>Graphical abstract · research-based summary</span><a href="{e(img)}" target="_blank" rel="noopener">Full size ↗</a></figcaption></figure>'
  cards.append(f'<article class="research-card feature-card"><div class="research-top"><span class="research-num">{i:02d}</span><span class="pillar">{e(x["pillar"])}</span></div><h3><a href="research.html#{e(x["id"])}">{e(x["title"])}</a></h3>{visual}<p>{e(x["summary"])}</p>{representative(x)}<a class="text-link" href="research.html#{e(x["id"])}">Explore research &amp; findings <span aria-hidden="true">↗</span></a></article>')
 return '<div class="research-grid">'+''.join(cards)+'</div>'
def research_detail(x,i):
 related=''.join(f'<li><a href="publications.html#{e(pid)}">{e(by_id[pid]["title"])}</a><small>{e(by_id[pid]["venue"])} · {e(by_id[pid]["year"] or "Year pending")}</small></li>' for pid in x['publications'] if pid in by_id and pid!=x.get('source_id'))
 projs=''.join(f'<li><a href="projects.html#{e(pid)}">{e(project_by_id[pid]["title"])}</a></li>' for pid in x['projects'] if pid in project_by_id)
 visual=image_figure(x,'research-visual')
 if not visual: visual='<div class="method-strip" role="img" aria-label="Human factors evaluation workflow: measure, analyze, design and validate"><div><b>01</b>Measure</div><div><b>02</b>Analyze</div><div><b>03</b>Design &amp; validate</div></div>'
 additional=''.join(image_figure(v,'research-extra-visual') for v in x.get('additional_visuals',[]))
 return f'''<article class="research-detail" id="{e(x["id"])}"><div class="research-top"><span class="research-num">0{i+1}</span><span class="pillar">{e(x["pillar"])}</span></div><h2>{e(x["title"])}</h2><p class="research-question">{e(x["question"])}</p><div class="research-detail-grid featured-detail-grid"><div class="research-visual-wrap">{visual}</div><div><p>{e(x["summary"])}</p><h3>Methods &amp; topics</h3>{tags(x["tags"])}{('<h3>Related research projects</h3><ul class="related-projects">'+projs+'</ul>') if projs else ''}</div></div>{('<div class="extra-visuals">'+additional+'</div>') if additional else ''}{representative(x)}{('<h3>Further reading</h3><ul class="related-papers">'+related+'</ul>') if related else ''}</article>'''
def project_link(pid):
 p=by_id[pid]
 return f'<a href="publications.html#{e(pid)}">{e(p["title"])}</a><small>{e(p["venue"])}</small>'
def project(p,compact=False):
 identity='' if compact else f' id="{e(p["id"])}"'
 current=p['status']=='Current'
 overview=f'<p class="project-overview">{e(p["overview"])}</p>' if p.get('overview') else ''
 visual=image_figure(p['figure'],'project-figure') if p.get('figure') and not compact else ''
 meta=f'<div class="paper-meta"><span class="status {"active" if current else ""}">{e(p["status"])}</span><span>{e(p["period"])}</span></div>'
 title=f'<h3>{e(p["title"])}</h3>'
 if compact:
  return f'<article class="project-card project-compact">{meta}{title}<p>{e(p["sponsor"])} · {e(p["role"])}</p>{overview}<a class="text-link" href="projects.html#{e(p["id"])}">Explore this project ↗</a></article>'
 fields=[('Sponsor',p['sponsor']),('Investigator role',p['role']),('Period',p['period'])]
 if p.get('grant_id'): fields.append(('Grant number',p['grant_id']))
 facts='<dl class="project-facts">'+''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k,v in fields)+'</dl>'
 objectives=''
 if p.get('objectives'):
  objectives='<h4>Research objectives</h4><p class="small">Planned research directions; not a claim that all methods or deliverables have been completed.</p><ol class="project-objectives">'+''.join(f'<li><span class="objective-index">{i:02d}</span><div><strong>{e(x["title"])}</strong><p>{e(x["text"])}</p></div></li>' for i,x in enumerate(p['objectives'],1))+'</ol>'
 funded=''
 if p.get('funded_publications'):
  funded='<details class="project-papers" open><summary>Publications acknowledging this grant <span>'+str(len(p['funded_publications']))+'</span></summary><p class="small">The listed article funding statements acknowledge the grant number above. This does not imply that each article is a direct deliverable of the proposed framework.</p><ul class="related-projects">'+''.join(f'<li>{project_link(x["id"])}{link(x["source"],"Funding statement / article ↗","evidence-link")}</li>' for x in p['funded_publications'])+'</ul></details>'
 related=''
 if p.get('related_publications'):
  related='<details class="project-papers"><summary>Related research &amp; antecedents <span>'+str(len(p['related_publications']))+'</span></summary><p class="small">Thematic links only; not a verified funding attribution.</p><ul class="related-projects">'+''.join(f'<li>{project_link(pid)}</li>' for pid in p['related_publications'])+'</ul></details>'
 sources=f'<div class="project-source">{link(p["announcement"],p.get("announcement_label","Announcement")+" ↗","paper-link")}</div>' if p.get('announcement') else ''
 return f'<article class="project-card project-portfolio {"current-portfolio" if current else ""}"{identity}>{meta}{title}{facts}{overview}{visual}{objectives}{sources}{funded}{related}</article>'
def project_timeline():
 # Month-based inclusive intervals; no claim of funding amounts or actual completion rates.
 def month(v):
  y,m=map(int,v.split('-')); assert 1<=m<=12; return 12*y+m-1
 eligible=[p for p in projects if p.get('start') and p.get('end')]
 if not eligible: return ''
 first=min(month(p['start']) for p in eligible); last=max(month(p['end']) for p in eligible)+1
 y0=first//12;y1=(last-1)//12; origin=12*y0;span=12*(y1-y0+1)
 years=list(range(y0,y1+1))
 ticks=''.join(f'<span>{y}</span>' for y in years)
 header=f'<div class="funding-axis"><span>Research project</span><div class="funding-years" style="--years:{len(years)}">{ticks}</div></div>'
 asof=month(s['content_as_of'][:7]); today=100*(asof-origin+.5)/span
 rows=[]
 for p in sorted(eligible,key=lambda p: p['start'],reverse=True):
  a,b=month(p['start']),month(p['end'])+1; assert b>a
  left=100*(a-origin)/span; width=100*(b-a)/span
  marker=f'<span class="timeline-today" style="left:{today:.5f}%"></span>' if 0<=today<=100 else ''
  rows.append(f'<li class="funding-row"><div class="funding-label"><a href="#{e(p["id"])}">{e(p.get("short_title",p["title"]))}</a><small>{e(p["period"])} · {e(p["status"])}</small></div><div class="funding-track" aria-hidden="true" style="--years:{len(years)}"><span class="funding-bar {"ongoing" if p["status"]=="Current" else ""}" style="left:{left:.5f}%;width:{width:.5f}%"></span>{marker}</div></li>')
 return '<div class="funding-timeline">'+header+'<ul>'+''.join(rows)+'</ul><div class="timeline-key"><span><i class="ongoing"></i>Current</span><span><i></i>Completed</span><span><i class="today-key"></i>Content snapshot: '+e(s['content_as_of'][:7])+'</span></div></div>'+note('Month-level periods and investigator roles follow the legacy lab record. The timeline is not a budget or progress chart.')
# The hero graphic is a conceptual motif, not empirical research data.
hero='''<section class="hero"><div class="hero-copy"><p class="eyebrow">HCI SCIENCE MAJOR · DONGDUK WOMEN’S UNIVERSITY</p><h1>Human Experience<br>&amp; Data Intelligence<br>Laboratory</h1><p class="hero-mission">MISSION_TEXT</p><p class="hero-description">Human Experience &amp; Data Intelligence Laboratory brings together human factors, data-driven methods and trustworthy AI research to understand human experience and develop reliable intelligent systems.</p><div class="actions"><a class="btn primary" href="research.html">Explore research <span aria-hidden="true">↗</span></a><a class="btn ghost" href="publications.html">View publications</a></div></div><div class="hero-art"><img src="assets/brand/hero-network.svg" width="520" height="368" alt="Conceptual network connecting human–robot interaction, autonomous driving, data-driven UX and trustworthy AI" fetchpriority="high" decoding="async"><p class="hero-art-label">Four research directions · One human-centered mission</p></div></section>'''
featured=[by_id[pid] for pid in s.get("featured_publications",[]) if pid in by_id]
hero=hero.replace('MISSION_TEXT',e(s.get('mission','Understanding humans. Advancing intelligence.')))
def news_date(n):
 d=n.get('date','')
 if re.fullmatch(r'\d{4}-\d{2}-\d{2}',d): return f'<time datetime="{e(d)}">{e(d)}</time>'
 return e(n.get('date_label') or d or 'Date not specified')
def recent_news(items,archive=False):
 cards=[]
 for n in items:
  if n.get('public',True) is False: continue
  pid=n.get('publication');project_id=n.get('project');title=e(n['title'])
  if pid:title=f'<a href="publications.html#{e(pid)}">{title}</a>'
  elif project_id:title=f'<a href="projects.html#{e(project_id)}">{title}</a>'
  source=link(n['source_url'],n.get('source_label','Source')+' ↗','evidence-link') if n.get('source_url') else ''
  kind=n.get('kind','award' if archive else 'publication')
  lang=' lang="ko"' if archive else ''
  cards.append(f'<article class="news-item" data-news-kind="{e(kind)}"><div class="paper-meta"><span>{news_date(n)}</span><span>{e(n["category"])}</span></div><h3{lang}>{title}</h3><p{lang}>{e(n["text"])}</p>{source}</article>')
 return '<div class="news-list">'+''.join(cards)+'</div>'
# Keep undated, author-confirmed acceptances visible without falsely assigning an event date.
news_items=[n for n in s.get('research_news',[]) if n.get('public',True)]
news_pending=[n for n in news_items if not n.get('date')]
news_dated=sorted([n for n in news_items if n.get('date')],key=lambda n:n['date'],reverse=True)
news_latest=(news_pending+news_dated)[:4]
body=hero+section('Research areas','Featured research',research_cards(),'featured-section')+section('Research at HEDI Lab','Our research framework',framework(),'framework-section')+section('Current research','Funded research',''.join(project(p,True) for p in projects if p['status']=='Current')+'<a class="text-link" href="projects.html">View projects ↗</a>')+section('Lab news','Latest research news',recent_news(news_latest)+'<a class="text-link" href="news.html">See all news ↗</a>')+'''<section class="join"><div><p class="eyebrow">JOIN / COLLABORATE</p><h2>Build the next generation of human-centered systems.</h2><p>Interested in human factors, learning algorithms or programming? Contact the director to discuss research opportunities.</p></div><a class="btn primary" href="contact.html">Get in touch ↗</a></section>'''
page('index.html','Human Experience & Data Intelligence Laboratory','Human factors, AI safety, multimodal data and user experience research at Dongduk Women’s University.',body)
research_nav='<nav class="topic-nav" aria-label="Research areas">'+''.join(f'<a href="#{e(x["id"])}">0{i+1} {e(x["title"])}</a>' for i,x in enumerate(s['research']))+'</nav>'
body=pageintro('01 / Research','Research areas','Four complementary research areas connect human-centered measurement and applications with methodological advances in AI.')+section('Research framework','Understanding humans. Advancing intelligence.',framework(),'framework-section')+research_nav+'<span id="affective-computing" class="legacy-anchor" aria-hidden="true"></span>'+''.join(research_detail(x,i) for i,x in enumerate(s['research']))+section('Research program','Current research initiative',''.join(project(p,True) for p in projects if p['status']=='Current')+'<a class="text-link" href="projects.html">All research projects ↗</a>')
page('research.html','Research','Research areas of the Human Experience & Data Intelligence Laboratory.',body)
# Each citation has meaningful static HTML. JS augments it, does not fetch data.
years=sorted({p['year'] for p in papers if p['year']},reverse=True)
opts=''.join(f'<option value="{y}">{y}</option>' for y in years)
catopts=''.join(f'<option>{e(cat)}</option>' for cat in CATEGORIES if any(p["category"]==cat for p in papers))
indexopts=''.join(f'<option>{e(idx)}</option>' for idx in INDEX_ORDER)
controls=f'''<div class="filters" role="search"><div class="field search-field"><label for="search">Search publications</label><input type="search" id="search" placeholder="Title, author, journal, keyword, DOI…"></div><div class="field"><label for="kind">Publication type</label><select id="kind"><option value="">All types</option><option>Journal</option><option>Conference</option><option>Book chapter</option><option>Editorial</option></select></div><div class="field"><label for="category">Publication group</label><select id="category"><option value="">All groups</option>{catopts}</select></div><div class="field"><label for="index-filter">Journal index (current)</label><select id="index-filter"><option value="">All indexes</option>{indexopts}</select></div><div class="field"><label for="coverage-filter">Publication-year evidence</label><select id="coverage-filter"><option value="">All records</option><option value="year-supported">Coverage supported</option><option value="changed">Later coverage differs</option><option value="partial">Partial historical evidence</option><option value="future-issue">Future issue</option><option value="pending">Pending</option></select></div><div class="field"><label for="year">Year</label><select id="year"><option value="">All years</option>{opts}<option>Year pending</option></select></div><div class="field"><label for="scope">Conference scope</label><select id="scope"><option value="">All</option><option value="International">International</option><option value="Domestic">Domestic</option><option value="Unverified">Unverified</option></select></div><div class="field"><label for="verification">Record status</label><select id="verification"><option value="">All</option><option value="true">Source matched</option><option value="false">Pending</option></select></div><button class="reset" id="reset" type="button">Reset</button></div><p id="result-count" class="result-count" aria-live="polite">{len(papers)} records</p><p id="copy-status" class="sr-only" role="status"></p><noscript><p>Search filters and BibTeX copying require JavaScript. All records are listed below.</p></noscript>'''
body=pageintro('02 / Publications','Publications','Journal articles, book chapters, editorials, accepted papers and conference contributions. Browse by year, type or keyword.')+('<p class="note">Researcher profiles: '+link(people['director']['scholar'],'Google Scholar ↗')+' · '+link(people['director']['orcid'],'ORCID ↗')+'</p>')+note('The archive incorporates the author-provided Google Scholar export and additional confirmed or previously listed works. Source matched indicates bibliographic identity checked against a public source; Scholar record indicates an export match awaiting independent confirmation. Journal groups and tags reflect journal-level indexing checked on 27 November 2026, not individual article database accession. Historical coverage is documented separately. The journal index filter excludes editorials, accepted papers, book chapters and conferences. Published journal articles are assigned once, in priority order: SCIE/SSCI/AHCI, ESCI/SCOPUS, then KCI. AHCI denotes the Arts & Humanities Citation Index (A&HCI). Multiple index tags do not imply multiple publications. Bold indicates Wonjoon Kim; * denotes corresponding authors (where recorded). Accepted papers are distinct from published works; a preprint DOI is not a publisher DOI. Check generated BibTeX against the publisher before use.')+controls
for cat in CATEGORIES:
 if not any(p["category"]==cat for p in papers): continue
 body+=f'<section class="pub-group" data-group><h2>{e(cat)} <span class="group-count">{sum(p["category"]==cat for p in papers)}</span></h2><div class="paper-list">'+''.join(paper(p) for p in papers if p['category']==cat)+'</div></section>'
body+='<p id="no-results" hidden>No matching records. Try another keyword or reset the filters.</p>'
public_work=[p for p in working if p.get('public') is True]
if public_work: body+=section('Research in progress','Working papers','<div class="paper-list">'+''.join(f'<article class="paper"><div class="paper-meta">{e(p.get("status","Working paper"))}</div><h3>{e(p["title"])}</h3><p>{e(p.get("authors",""))}</p></article>' for p in public_work)+'</div>')
page('publications.html','Publications','Browse journal articles, book chapters and conference proceedings from HEDI Lab.',body)
def photo(p,cls=''):
 initials=''.join(w[0] for w in p['name'].replace(',','').split()[:2] if w)
 path=p.get('image',''); exists=asset_exists(path)
 return f'<div class="profile-photo {e(cls)}"><span class="profile-fallback" aria-hidden="true">{e(initials)}</span>'+ (f'<img src="{e(path)}" alt="Portrait of {e(p["name"])}" loading="lazy" decoding="async">' if exists else '')+'</div>'
def person_card(p):
 extra=''.join(link(url,label,'paper-link') for url,label in [(p.get('profile_url'),'Profile ↗'),('mailto:'+p['email'] if p.get('email') else '', 'Email ↗')] if url)
 position=f'<p class="person-role">{e(p["current_position"])}</p>' if p.get('current_position') else ''
 role=f'<p class="person-role">{e(p["role"])}</p>' if p.get('role') else ''
 links_html='<div class="paper-links">'+extra+'</div>' if extra else ''
 projs=''.join(f'<li>{link("projects.html#"+pid,project_by_id[pid]["short_title"])}</li>' for pid in p.get('research_projects',[]))
 projs_html='<div class="member-projects"><strong>Projects</strong><ul>'+projs+'</ul></div>' if projs else ''
 stage='<span class="member-stage">Expected graduation · '+e(p['graduation_year'])+'</span>' if p.get('graduation_status')=='expected' and p.get('graduation_year') else ''
 identity=f' id="{e(p["id"])}"' if p.get('id') else ''
 return f'<article class="person-card"{identity}>{photo(p)}<div class="person-info">{stage}<h3>{e(p["name"])}</h3>{role}{position}<p>{e(p.get("education",""))}</p>{tags(p.get("interests",[]))}{projs_html}{links_html}</div></article>'
d=people['director']; positions=''.join(f'<li><span>{e(p["period"])}</span><div>{e(p["role"])}</div></li>' for p in d['positions'])
director_links=''.join(link(url,label,'paper-link') for url,label in [('mailto:'+d['email'],'Email ↗'),(d.get('scholar'),'Google Scholar ↗'),(d.get('orcid'),'ORCID ↗'),(d.get('department'),'Faculty profile ↗'),(d.get('scopus'),'Scopus ↗'),(d.get('cv'),'CV ↗')] if url)
researchers=[p for p in people['researchers'] if p.get('public',True)]
alumni=[p for p in people['alumni'] if p.get('public',True)]
former=[p for p in alumni if p.get('stage')!='graduating']
graduating=[p for p in alumni if p.get('stage')=='graduating']
recruit=people.get('recruitment',{})
recruit_html=f'<article class="recruit-card recruitment-panel"><div><h3>{e(recruit.get("title","Research opportunities"))}</h3><p>{e(recruit.get("text","Contact the director for research opportunities."))}</p>{tags(recruit.get("interests",[]))}</div><div class="recruit-action"><h4>How to inquire</h4><p>{e(recruit.get("guidance",""))}</p><a class="btn outline" href="contact.html">Contact the director ↗</a><p class="small">{e(recruit.get("note",""))}</p></div></article>'
profile_sources=' · '.join(link(x['url'],x['label']+' ↗','evidence-link') for x in d.get('profile_sources',[]))
profile=f'''<article class="director director-profile" id="director"><div class="portrait-column">{photo(d,'director-photo')}<div class="director-contact"><span>Office</span><strong>{e(d['office'])}</strong><span>Contact</span>{link('tel:'+d.get('phone',''),d.get('phone',''))}{link('mailto:'+d['email'],d['email'])}</div></div><div class="director-main"><p class="eyebrow">PRINCIPAL INVESTIGATOR</p><h3>{e(d['name'])}</h3><p class="director-role">{e(d.get('role','Lab director'))}</p><p class="role">{e(d.get('affiliation','HCI Science Major · Dongduk Women’s University'))}</p><p class="degree">{e(d.get('degree',''))}</p><p class="bio">{e(d['bio'])}</p><h4>Research interests</h4>{tags(d.get('interests',[]))}<div class="paper-links">{director_links}</div><p class="profile-source small">{profile_sources}</p></div></article><h3 class="subhead">Academic appointments &amp; education</h3><ol class="timeline">{positions}</ol>'''
body=pageintro('03 / People','People','Meet the lab director and the research community.')+section('Director','Lab director',profile)
if researchers:
 body+=section('Members','Researchers','<div class="two-grid">'+''.join(person_card(p) for p in researchers)+'</div>')
else:
 body+=section('Members','Researchers',note('Please contact the lab director for information about current research members and opportunities.'))
body+=section('Join / collaborate','Research opportunities',recruit_html)
if graduating:body+=section('Member profiles','Graduating members','<div class="two-grid">'+''.join(person_card(p) for p in graduating)+'</div>')
if former:body+=section('Alumni','Alumni',note('Education and research interests follow the legacy member profiles. Current career details are included only when confirmed.')+'<div class="two-grid">'+''.join(person_card(p) for p in former)+'</div>')
page('people.html','People','Lab director, researchers and alumni.',body)
body=pageintro('04 / Projects','Research projects','Research supported by academic and industry partners.')+section('Research portfolio','Project timeline',project_timeline())+section('Ongoing','Current projects',''.join(project(p) for p in projects if p['status']=='Current'))+section('Archive','Completed projects','<div class="two-grid portfolio-grid">'+''.join(project(p) for p in sorted(projects,key=lambda x:x.get('start',''),reverse=True) if p['status']=='Completed')+'</div>')+note('Project periods and roles follow the legacy lab record. Funding acknowledgments are distinguished from topic-related work. Research objectives describe aims rather than completed deliverables.')
page('projects.html','Projects','Current and completed research projects at HEDI Lab.',body)
body=pageintro('05 / News','Lab news','Research milestones, awards and announcements.')
if news_pending:body+=section('Research milestone','Accepted articles',recent_news(news_pending))
for yr in sorted({n['date'][:4] for n in news_dated},reverse=True):
 body+=section('News archive',yr,recent_news([n for n in news_dated if n['date'].startswith(yr)]))
body+=section('Legacy archive','Awards & achievements',recent_news(s['news'],archive=True))
page('news.html','News','HEDI Lab research highlights and legacy news.',body)
body=pageintro('06 / Photo','Photo gallery','Conferences, awards and moments from life at HEDI Lab.')+photo_archive(photo_events)
page('photo.html','Photo','Photographs from conferences, awards and lab activities at HEDI Lab.',body)
map_url='https://www.google.com/maps/search/?api=1&query=Dongduk+Women%27s+University+60+Hwarang-ro+13-gil+Seoul'
body=pageintro('07 / Contact','Contact & collaboration','For research opportunities, academic collaboration or questions about our work, please contact the lab director.')+section('Contact details','Visit HEDI Lab',f'''<div class="two-grid"><article class="project-card"><h3>Human Experience & Data Intelligence Laboratory</h3><p>{e(s['affiliation'])}</p><p>{e(s['address'])}</p><p>Email: {link('mailto:'+s['email'],s['email'],'text-link')}</p><p>Telephone: {link('tel:'+s['phone'],s['phone'])}</p><p class="small">{link(s['contact_source'],'University faculty directory ↗')}</p><a class="btn outline" href="{e(map_url)}">Open map ↗</a></article><article class="project-card"><h3>Join the lab</h3><p>Prospective applicants with interests in human factors, learning algorithms and programming are welcome to contact the director. Please introduce your research interests and background.</p><a class="btn outline" href="mailto:{e(s['email'])}">Contact the director ↗</a></article></div>''')
page('contact.html','Contact','Contact the Human Experience & Data Intelligence Laboratory.',body)
(OUT/'teaching.html').unlink(missing_ok=True)
(OUT/'lecture.html').unlink(missing_ok=True)
(OUT/'.nojekyll').touch()
# The preview is public if uploaded; noindex is not access control. Do not block crawlers in robots.txt, or they cannot see the noindex directive.
robots='User-agent: *\nAllow: /\n'
if site_mode=='production':
 root=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
 for filename,_ in nav:
  ET.SubElement(ET.SubElement(root,'url'),'loc').text=site_url+('/' if filename=='index.html' else '/'+filename)
 ET.ElementTree(root).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
 robots+='Sitemap: '+site_url+'/sitemap.xml\n'
else:
 (OUT/'sitemap.xml').unlink(missing_ok=True)
(OUT/'robots.txt').write_text(robots,encoding='utf-8')
print(f'Built {len(nav)} pages and {len(papers)} publication records in {OUT}')
