#!/usr/bin/env python3
"""Optional Chromium preview smoke test. Requires playwright and Chromium.
Inline mode deliberately tests local content without network navigation.
"""
from pathlib import Path
import argparse,base64,mimetypes,json,re,sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];DOCS=ROOT/'docs'
parser=argparse.ArgumentParser();parser.add_argument('--chromium',default=None);parser.add_argument('--screenshots',type=Path);args=parser.parse_args()
css=(DOCS/'assets/style.css').read_text(encoding='utf-8');js=(DOCS/'assets/site.js').read_text(encoding='utf-8')
def inline_html(path):
 s=path.read_text(encoding='utf-8').replace('<link rel="stylesheet" href="assets/style.css">','<style>'+css+'</style>').replace('<script src="assets/site.js" defer></script>','')
 s=s.replace('loading="lazy"','loading="eager"')
 def replace(m):
  f=DOCS/m.group(1);assert f.is_file(),f
  return 'src="data:'+mimetypes.guess_type(f.name)[0]+';base64,'+base64.b64encode(f.read_bytes()).decode()+'"'
 s=re.sub(r'src="(assets/[^\"]+)"',replace,s)
 return s.replace('</body>','<script>'+js+'</script></body>')
total=len(json.loads((ROOT/'content/publications.json').read_text(encoding='utf-8')))
result={'method':'Chromium inline HTML, CSS, JS and original asset bytes; no actual hosted URL navigation or external-link checks.','results':[],'functions':{}}
with sync_playwright() as pw:
 launch={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
 if args.chromium:launch['executable_path']=args.chromium
 browser=pw.chromium.launch(**launch)
 page=browser.new_page();errors=[];page.on('pageerror',lambda exc:errors.append(str(exc)))
 for width in [1440,768,390,320]:
  page.set_viewport_size({'width':width,'height':900 if width>680 else 844})
  for f in sorted(DOCS.glob('*.html')):
   errors.clear();page.set_content(inline_html(f),wait_until='load');page.evaluate('Promise.all(Array.from(document.images, i => i.decode().catch(()=>{})))')
   dims=page.evaluate('''() => ({scroll: document.documentElement.scrollWidth, bad: Array.from(document.images).filter(i=>!i.naturalWidth).length})''')
   assert dims['scroll']<=width+1 and dims['bad']==0 and not errors,(f,width,dims,errors)
   result['results'].append({'page':f.name,'width':width,**dims,'js_errors':len(errors)})
   if args.screenshots and width in [1440,390] and f.name in ['index.html','research.html','publications.html','people.html','projects.html','news.html','photo.html','contact.html']:
    args.screenshots.mkdir(parents=True,exist_ok=True)
    stem={'index':'home'}.get(f.stem,f.stem)
    page.screenshot(path=str(args.screenshots/f'HEDI_Lab_v0.9.1_{stem}_{width}.png'),full_page=True,animations='disabled')
 page.set_viewport_size({'width':1440,'height':900});page.set_content(inline_html(DOCS/'publications.html'))
 page.locator('#search').fill('10.1016/j.trf.2026.103873');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#ssci-1').is_visible()
 page.locator('#year').select_option('2027');assert page.locator('#result-count').inner_text()==f'1 of {total} records';page.locator('#reset').click();assert page.locator('#result-count').inner_text()==f'{total} of {total} records';result['functions']['TRF DOI search + year filter + reset']='PASS'
 page.locator('#search').fill('7662075');page.locator('#category').select_option('SCIE/SSCI/AHCI');assert page.locator('#result-count').inner_text()==f'1 of {total} records';page.locator('#search').fill('10.1016/j.knosys.2026.117437');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#kbs-subliminal-learning').is_visible();assert '10.1016/j.knosys.2026.117437' in page.locator('#kbs-subliminal-learning .copy-bib').get_attribute('data-bibtex');result['functions']['KBS DOI and SSRN search, published category and BibTeX']='PASS'
 page.locator('#reset').click();page.locator('#search').fill('10.1016/j.elerap.2023.101250');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#dasom-ecra-2023').is_visible();page.locator('#reset').click();page.locator('#category').select_option('Editorials');assert page.locator('#result-count').inner_text()==f'1 of {total} records';result['functions']['New DASOM DOI search and editorial filter']='PASS'
 page.locator('#reset').click();page.locator('#kind').select_option('Book chapter');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#ai-human-behavior-chapter-2022').is_visible();assert '@incollection' in page.locator('#ai-human-behavior-chapter-2022 .copy-bib').get_attribute('data-bibtex');result['functions']['Book chapter filter and correct BibTeX type']='PASS'
 page.locator('#reset').click();page.locator('#search').fill('통신사 서비스에서의 교차 구매 행동에 대한 고객 충성도 모델 개발');assert page.locator('#scopus-2').is_visible();assert page.locator('#result-count').inner_text()==f'1 of {total} records';result['functions']['Korean title alias search']='PASS'
 page.locator('#reset').click();page.locator('#year').select_option('2009');assert page.locator('#scholar-conference-2009-078').is_visible();assert page.locator('#result-count').inner_text()==f'1 of {total} records';result['functions']['Historical conference and year filter']='PASS'
 page.locator('#reset').click();page.locator('#category').select_option('SCIE/SSCI/AHCI');assert page.locator('#result-count').inner_text()==f'46 of {total} records';page.locator('#index-filter').select_option('SSCI');assert page.locator('#result-count').inner_text()==f'20 of {total} records';assert page.locator('#ssci-1').is_visible();assert not page.locator('#ssci-35').is_visible();result['functions']['SCIE/SSCI/AHCI group and SSCI filter, editorial excluded']='PASS'
 page.locator('#reset').click();page.locator('#category').select_option('ESCI/SCOPUS');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#scopus-3').is_visible();page.locator('#index-filter').select_option('KCI');assert page.locator('#result-count').inner_text()==f'1 of {total} records';page.locator('#reset').click();page.locator('#category').select_option('KCI');assert page.locator('#result-count').inner_text()==f'7 of {total} records';assert not page.locator('#scopus-3').is_visible();page.locator('#reset').click();page.locator('#index-filter').select_option('AHCI');assert page.locator('#result-count').inner_text()==f'0 of {total} records';assert page.locator('#no-results').is_visible();result['functions']['Merged ESCI/SCOPUS, KCI exclusivity, prospective AHCI filter']='PASS'
 page.locator('#reset').click();page.locator('#index-filter').select_option('SCIE');assert page.locator('#result-count').inner_text()==f'40 of {total} records';assert page.locator('#kbs-subliminal-learning').is_visible();assert not page.locator('#ssci-1').is_visible();result['functions']['SCIE filter includes published KBS paper and excludes SSCI-only journal']='PASS'
 page.locator('#reset').click();page.locator('#index-filter').select_option('ESCI');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#scopus-3').is_visible();page.locator('#reset').click();page.locator('#index-filter').select_option('KCI Excellent');assert page.locator('#result-count').inner_text()==f'2 of {total} records';result['functions']['Exact ESCI and KCI Excellent tags']='PASS'
 page.locator('#reset').click();page.locator('#coverage-filter').select_option('partial');assert page.locator('#result-count').inner_text()==f'2 of {total} records';assert page.locator('#ssci-37').is_visible() and page.locator('#ssci-39').is_visible();page.locator('#ssci-39 details.index-evidence summary').click();assert page.locator('#ssci-39 details.index-evidence').evaluate('(x)=>x.open');assert 'Historical coverage pending: SCIE' in page.locator('#ssci-39 details.index-evidence').inner_text();page.locator('#reset').click();page.locator('#coverage-filter').select_option('changed');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#sdg-youth-2021').is_visible();result['functions']['Historical coverage evidence, changed coverage, evidence detail']='PASS'
 page.locator('#reset').click();page.locator('#coverage-filter').select_option('future-issue');assert page.locator('#result-count').inner_text()==f'1 of {total} records';assert page.locator('#ssci-1').is_visible();page.locator('#reset').click();assert page.locator('#result-count').inner_text()==f'{total} of {total} records';result['functions']['Future issue and full filter reset']='PASS'
 page.locator('#reset').click();page.locator('#ssci-1 .copy-bib').click();page.wait_for_timeout(350);status=page.locator('#copy-status').inner_text();assert 'BibTeX' in status,status;result['functions']['TRF BibTeX action']='PASS (clipboard or manual-copy dialog)'
 if page.locator('dialog').count():page.locator('dialog button').click()
 page.set_content(inline_html(DOCS/'research.html'));details=page.locator('#autonomous-driving details.figure-evidence');details.locator('summary').click();assert details.evaluate('(x)=>x.open');assert '.147' in details.inner_text();details.locator('summary').click();assert not details.evaluate('(x)=>x.open');result['functions']['Research findings expansion']='PASS'
 page.set_viewport_size({'width':390,'height':844});page.set_content(inline_html(DOCS/'index.html'));page.locator('.menu-toggle').click();assert page.locator('.menu-toggle').get_attribute('aria-expanded')=='true';page.keyboard.press('Escape');assert page.locator('.menu-toggle').get_attribute('aria-expanded')=='false';result['functions']['Mobile menu and Escape']='PASS'
 page.set_viewport_size({'width':1440,'height':900});page.set_content(inline_html(DOCS/'people.html'));page.locator('#director img').evaluate('(x)=>x.decode()');assert page.locator('#director img').count()==1;assert page.locator('#director img').evaluate('(x)=>x.complete && x.naturalWidth>0');assert page.locator('.person-card').count()==4;assert page.locator('.person-card .member-stage').count()==2;assert page.locator('.person-card img').count()==0;assert 'Scopus ↗' not in page.locator('#director').inner_text() and 'CV ↗' not in page.locator('#director').inner_text();result['functions']['People directory: portrait, graduating profiles, photo fallback and no unverified CV/Scopus link']='PASS'
 page.set_content(inline_html(DOCS/'projects.html'));assert page.locator('.funding-row').count()==6;assert page.locator('.project-portfolio').count()==6;assert page.locator('#dasom-plus-plus .project-objectives li').count()==4;assert page.locator('#dasom-plus-plus .project-papers').count()==2;assert page.locator('#dasom-plus-plus .project-papers').first.locator('li').count()==5;details=page.locator('#dasom-plus-plus .project-papers').last;details.locator('summary').click();assert details.evaluate('(x)=>x.open');assert 'not a verified funding attribution' in details.inner_text();result['functions']['Project timeline, planned objectives, grant acknowledgments vs related work']='PASS'
 page.set_content(inline_html(DOCS/'news.html'));assert page.locator('.news-item').count()==11;assert page.locator('.news-item[data-news-kind="acceptance"]').count()==1;assert page.locator('.news-item[data-news-kind="funding"]').count()==1;assert page.locator('.news-item[data-news-kind="award"]').count()==2;assert page.locator('.news-item[data-news-kind="publication"] a[href="publications.html#kbs-subliminal-learning"]').count()==1;assert page.locator('.news-item[data-news-kind="funding"] a[href="projects.html#dasom-plus-plus"]').count()==1;result['functions']['News dating, preserved legacy awards and funding/project link']='PASS'
 page.set_viewport_size({'width':1440,'height':900});page.set_content(inline_html(DOCS/'index.html'))
 assert page.locator('.brand-mark').count()==1 and page.locator('.brand-mark').evaluate('(x)=>x.complete && x.naturalWidth>0')
 assert page.locator('.feature-preview').count()==4 and page.locator('.feature-preview img').count()==4
 assert all(page.locator('.feature-preview img').evaluate_all('(imgs)=>imgs.map(i=>i.naturalWidth>0)'))
 assert page.locator('.hero-art img').count()==1 and page.locator('.hero-art img').evaluate('(x)=>x.naturalWidth>0')
 assert page.locator('.featured-section').evaluate('(x)=>x.offsetTop')<page.locator('.framework-section').evaluate('(x)=>x.offsetTop')
 result['functions']['Active logo, hero artwork, four distinct feature previews and section hierarchy']='PASS'
 page.set_viewport_size({'width':740,'height':844});page.set_content(inline_html(DOCS/'index.html'));assert page.locator('.menu-toggle').is_visible();page.locator('.menu-toggle').click();assert page.locator('#main-nav').is_visible();page.keyboard.press('Escape');assert not page.locator('#main-nav').is_visible();result['functions']['Compact tablet menu at 740px']='PASS'
 page.emulate_media(reduced_motion='reduce');assert page.evaluate('getComputedStyle(document.documentElement).scrollBehavior')=='auto';result['functions']['Reduced-motion preference']='PASS'
 browser.close()
(ROOT/'browser_test.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(f'PASS: {len(result["results"])} viewport/page combinations; {len(result["functions"])} function checks')
