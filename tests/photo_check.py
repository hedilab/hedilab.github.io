#!/usr/bin/env python3
"""Exercise the Photo archive in an isolated checkout, never public data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import base64, json, os, shutil, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
ENV = {**os.environ, 'HEDI_SITE_MODE': 'production', 'HEDI_SITE_URL': 'https://example.invalid/hedi-lab'}
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aI90AAAAASUVORK5CYII=')
with TemporaryDirectory() as tmp:
    root = Path(tmp) / 'site'
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.zip'))
    directory = root / 'docs/assets/images/photo'
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
    (directory / '.gitkeep').touch()
    data = root / 'content/photos.json'
    def save(events):
        data.write_text(json.dumps(events, ensure_ascii=False), encoding='utf-8')
    def run(script, expected=True, message=''):
        result = subprocess.run([sys.executable, script], cwd=root, env=ENV, capture_output=True, text=True)
        assert (result.returncode == 0) == expected, (script, result.stdout, result.stderr)
        if message:
            assert message in result.stderr, result.stderr
    def image(event, filename):
        p = directory / event / filename
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(PNG)
        return p
    def html():
        return (root / 'docs/photo.html').read_text(encoding='utf-8')
    save([])
    run('build.py'); run('verify.py'); run('tests/public_payload_check.py')
    assert 'Photos from conferences, awards and lab activities will appear here.' in html()
    first = {'id': 'qa-2025-event', 'date': '2025-03-01', 'category': 'Lab event', 'title': 'QA older event', 'photos': [{'file': '01.png', 'alt': 'QA image'}], 'public': True}
    newest = {'id': 'qa-2026-event', 'date': '2026-11-01', 'category': 'Conference', 'title': 'QA newer event & <test>', 'location': 'QA location', 'description': 'QA description', 'photos': [{'file': '01.png', 'alt': 'QA image one'}, {'file': '02.png', 'alt': 'QA image two', 'caption': 'QA caption'}], 'public': True}
    middle = {'id': 'qa-2026-award', 'date': '2026-02-01', 'category': 'Award', 'title': 'QA award', 'photos': [{'file': '01.png', 'alt': 'QA award image'}], 'public': True}
    events = [first, middle, newest]
    for event in events:
        for photo in event['photos']:
            image(event['id'], photo['file'])
    save(events)
    run('build.py'); run('verify.py'); run('tests/public_payload_check.py'); run('tests/http_check.py')
    page = html()
    assert page.index('id="qa-2026-event"') < page.index('id="qa-2026-award"') < page.index('id="qa-2025-event"')
    assert 'QA newer event &amp; &lt;test&gt;' in page and 'QA caption' in page and 'QA location' in page
    assert page.count('class="photo-figure"') == 4 and page.count('target="_blank" rel="noopener" aria-label="Open full-size photo') == 4
    assert 'https://example.invalid/hedi-lab/photo.html' in (root / 'docs/sitemap.xml').read_text(encoding='utf-8')
    for file in (root / 'docs').glob('*.html'):
        assert 'href="photo.html"' in file.read_text(encoding='utf-8'), file
    save(events + [newest]); run('build.py', False, 'duplicate event ID')
    save([dict(newest, public=False)]); run('build.py', False, 'Only approved public events')
    save([dict(newest, date='2026-02-30')]); run('build.py', False, 'real date')
    save([dict(newest, photos=[{'file': '../01.png', 'alt': 'QA'}])]); run('build.py', False, 'lowercase')
    save([dict(newest, photos=[{'file': '01.png', 'alt': ''}])]); run('build.py', False, 'alt text')
    save([dict(newest, photos=[newest['photos'][0]] * 2)]); run('build.py', False, 'duplicate')
    save(events); missing = directory / newest['id'] / '02.png'; missing.unlink()
    run('build.py', False, 'Missing, duplicate, empty or unsafe photo')
    image(newest['id'], '02.png'); unregistered = image(newest['id'], 'extra.png')
    run('build.py', False, 'Unregistered public photo'); run('tests/public_payload_check.py', False, 'Unregistered public photo')
    unregistered.unlink(); run('build.py'); run('verify.py')
print('PASS: Photo empty state, 3 test events / 4 photos, date order, year groups, escape/alt/full-size links, navigation/sitemap/HTTP, missing/duplicate/unsafe/unregistered/nonpublic validation. No test events are published.')
