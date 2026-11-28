#!/usr/bin/env python3
"""Isolated regression test of JSON-driven People, Projects and News updates."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, shutil, subprocess, sys, os
ROOT=Path(__file__).resolve().parents[1]
TEST_ENV={**os.environ,'HEDI_SITE_MODE':'preview','HEDI_SITE_URL':''}
with TemporaryDirectory() as tmp:
    root=Path(tmp)/'site'
    shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns('__pycache__','.git','*.zip'))
    def load(name):
        return json.loads((root/'content'/f'{name}.json').read_text(encoding='utf-8'))
    def save(name,value):
        (root/'content'/f'{name}.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    people=load('people'); projects=load('projects'); site=load('site')
    photo='assets/images/people/qa-sample.svg'
    dest=root/'docs'/photo;dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="60" height="80"><rect width="60" height="80" fill="#999"/></svg>',encoding='utf-8')
    people['researchers'] += [
        {'id':'qa-sample-member','name':'QA Sample Member','role':'Test Researcher','education':'Test program','interests':['QA'],'image':photo,'research_projects':['dasom-plus-plus'],'public':True},
        {'id':'qa-hidden-member','name':'QA Hidden Member','image':'','public':False},
        {'id':'qa-initials-member','name':'QA Initials Member','image':'assets/images/people/does-not-exist.svg','public':True}]
    projects.append({'id':'qa-sample-project','title':'QA Sample Project','short_title':'QA project','start':'2026-11','end':'2028-01','period':'Nov. 2026 – Jan. 2028','status':'Current','role':'Test','sponsor':'Test sponsor','overview':'Test objective.','related_publications':['ssci-3'],'funded_publications':[]})
    site['research_news'] += [
        {'date':'2026-11-27','category':'Research funding','kind':'funding','title':'QA Sample Announcement','text':'Test announcement','project':'qa-sample-project','public':True},
        {'date':'2026-11-27','category':'Publication','kind':'publication','title':'QA Hidden Announcement','text':'Test hidden item','public':False}]
    save('people',people);save('projects',projects);save('site',site)
    subprocess.run([sys.executable,'build.py'],cwd=root,check=True,capture_output=True,env=TEST_ENV)
    subprocess.run([sys.executable,'verify.py'],cwd=root,check=True,capture_output=True,env=TEST_ENV)
    html=lambda name:(root/'docs'/f'{name}.html').read_text(encoding='utf-8')
    p=html('people'); assert 'id="qa-sample-member"' in p and 'src="'+photo+'"' in p and 'projects.html#dasom-plus-plus' in p
    assert 'QA Hidden Member' not in p and 'id="qa-initials-member"' in p and 'does-not-exist.svg' not in p
    assert 'id="qa-sample-project"' in html('projects') and 'href="#qa-sample-project"' in html('projects')
    assert 'QA Sample Announcement' in html('news') and 'QA Sample Announcement' in html('index') and 'QA Hidden Announcement' not in html('news')
    # Remove image; automatic initials fallback still builds with no broken references.
    dest.unlink();subprocess.run([sys.executable,'build.py'],cwd=root,check=True,capture_output=True,env=TEST_ENV);assert 'src="'+photo+'"' not in html('people')
    subprocess.run([sys.executable,'verify.py'],cwd=root,check=True,capture_output=True,env=TEST_ENV)
print('PASS: temporary JSON additions for researcher, picture/initials, project timeline, related paper, latest news, public=false suppression and removed-image fallback. No test record is published.')
