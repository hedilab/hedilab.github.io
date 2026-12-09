"""Validate and render the public Photo archive; standard library only."""
from pathlib import Path
from datetime import date
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parent
PHOTO_DIR = ROOT / 'docs/assets/images/photo'
CATEGORIES = ('Conference', 'Award', 'Lab event', 'Other')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
FILENAME = re.compile(r'[a-z0-9][a-z0-9_-]*\.(?:jpg|jpeg|png|webp)')


def load_events():
    events = json.loads((ROOT / 'content/photos.json').read_text(encoding='utf-8'))
    if not isinstance(events, list):
        raise ValueError('photos.json must contain an array of events')
    registered, ids = set(), set()
    for event in events:
        if not isinstance(event, dict):
            raise ValueError('Each photo event must be an object')
        event_id = event.get('id', '')
        if not isinstance(event_id, str) or not SLUG.fullmatch(event_id) or event_id in ids:
            raise ValueError(f'Invalid or duplicate event ID: {event_id}')
        ids.add(event_id)
        if event.get('public') is not True:
            raise ValueError(f'Only approved public events belong in this repository: {event_id}')
        for field in ('title', 'date', 'category'):
            if not isinstance(event.get(field), str) or not event[field].strip():
                raise ValueError(f'Missing {field}: {event_id}')
        try:
            event_date = date.fromisoformat(event['date'])
            if event_date.isoformat() != event['date']:
                raise ValueError
        except ValueError:
            raise ValueError(f'Use a real date in YYYY-MM-DD format: {event_id}') from None
        if event['category'] not in CATEGORIES:
            raise ValueError(f'Unknown event category: {event_id}')
        for field in ('location', 'description'):
            if field in event and not isinstance(event[field], str):
                raise ValueError(f'{field} must be text: {event_id}')
        photos = event.get('photos')
        if not isinstance(photos, list) or not photos:
            raise ValueError(f'At least one photo is required: {event_id}')
        for photo in photos:
            if not isinstance(photo, dict):
                raise ValueError(f'Invalid photo: {event_id}')
            filename = photo.get('file', '')
            if not isinstance(filename, str) or not FILENAME.fullmatch(filename):
                raise ValueError(f'Use lowercase JPG, JPEG, PNG or WebP filenames: {event_id}/{filename}')
            if not isinstance(photo.get('alt'), str) or not photo['alt'].strip():
                raise ValueError(f'Photo alt text is required: {event_id}/{filename}')
            if 'caption' in photo and not isinstance(photo['caption'], str):
                raise ValueError(f'Photo caption must be text: {event_id}/{filename}')
            path = PHOTO_DIR / event_id / filename
            if path in registered or not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(PHOTO_DIR.resolve()) or path.stat().st_size == 0:
                raise ValueError(f'Missing, duplicate, empty or unsafe photo: {event_id}/{filename}')
            registered.add(path)
    if PHOTO_DIR.is_symlink():
        raise ValueError('Photo directory cannot be a symlink')
    for path in PHOTO_DIR.rglob('*'):
        if path.is_symlink():
            raise ValueError(f'Symlink in Photo directory: {path.name}')
        if path.is_file() and path.name != '.gitkeep' and path not in registered:
            raise ValueError(f'Unregistered public photo: {path.relative_to(PHOTO_DIR)}')
    return sorted(events, key=lambda event: (event['date'], event['id']), reverse=True)


def photo_archive(events):
    def e(value):
        return escape(str(value), quote=True)

    if not events:
        return '<section class="section photo-empty"><h2>Photo archive</h2><p>Photos from conferences, awards and lab activities will appear here.</p></section>'
    result = []
    for year in sorted({event['date'][:4] for event in events}, reverse=True):
        cards = []
        for event in events:
            if not event['date'].startswith(year):
                continue
            images = []
            for photo in event['photos']:
                src = f'assets/images/photo/{event["id"]}/{photo["file"]}'
                caption = f'<figcaption>{e(photo["caption"])}</figcaption>' if photo.get('caption') else ''
                images.append(f'<figure class="photo-figure"><a href="{e(src)}" target="_blank" rel="noopener" aria-label="Open full-size photo (new tab): {e(photo["alt"])}"><img src="{e(src)}" alt="{e(photo["alt"])}" loading="lazy" decoding="async"></a>{caption}</figure>')
            location = f'<p class="photo-location">{e(event["location"])}</p>' if event.get('location') else ''
            description = f'<p class="photo-description">{e(event["description"])}</p>' if event.get('description') else ''
            cards.append(f'<article class="photo-event" id="{e(event["id"])}"><div class="photo-event-meta"><span class="photo-category">{e(event["category"])}</span><time datetime="{e(event["date"])}">{e(event["date"])}</time></div><h3>{e(event["title"])}</h3>{location}{description}<div class="photo-images">{"".join(images)}</div></article>')
        result.append(f'<section class="section photo-year" aria-labelledby="photo-year-{year}"><div class="section-heading"><p class="eyebrow">Photo archive</p><h2 id="photo-year-{year}">{year}</h2></div><div class="photo-events">{"".join(cards)}</div></section>')
    return ''.join(result)
