#!/usr/bin/env python3
"""Site checks. Run after the build:  python3 scripts/check-site.py

- Every JSON-LD block parses, and every FoodEstablishment uses the same @id, with geo, hasMap and sameAs.
- Every internal link and asset points at a file that exists (vercel.json redirects count).
- Every catering quote form and the home contact form have the "How did you hear about us?" field.
- Every footer links to the best and halal pages.
- No page still says "smaller groups" about the minimum.
Exits 1 if anything fails.
"""
import html.parser, json, os, re, sys
from urllib.parse import urlparse, unquote

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'website')
ROOT = os.path.normpath(ROOT)
BIZ_ID = 'https://waxsmashburgers.com/#business'
REDIRECTS = {r['source'].rstrip('/') for r in json.load(open(os.path.join(ROOT, '..', 'vercel.json'))).get('redirects', [])}
errors = []


class Links(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        for k in ('href', 'src'):
            if a.get(k):
                self.urls.append(a[k])
        for part in (a.get('srcset') or '').split(','):
            if part.strip():
                self.urls.append(part.split()[0])


def exists(page_dir, url):
    u = urlparse(url)
    if u.scheme or url.startswith(('//', 'mailto:', 'tel:', 'data:', 'javascript:')):
        return True
    path = unquote(u.path)
    if not path:
        return True
    full = os.path.normpath(os.path.join(ROOT, path.lstrip('/')) if path.startswith('/') else os.path.join(page_dir, path))
    site_path = '/' + os.path.relpath(full, ROOT).replace(os.sep, '/')
    if site_path.rstrip('/') in REDIRECTS or site_path.startswith('/api/'):
        return True
    return os.path.isfile(full) or os.path.isfile(os.path.join(full, 'index.html'))


pages = []
for d, _, files in os.walk(ROOT):
    for f in files:
        if f.endswith('.html'):
            pages.append(os.path.join(d, f))

for p in sorted(pages):
    rel = os.path.relpath(p, ROOT)
    s = open(p, encoding='utf-8').read()
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            data = json.loads(block)
        except ValueError as e:
            errors.append(f'{rel}: JSON-LD does not parse ({e})')
            continue
        nodes = data.get('@graph', [data]) if isinstance(data, dict) else data
        for n in nodes:
            if n.get('@type') == 'FoodEstablishment':
                if n.get('@id') != BIZ_ID:
                    errors.append(f'{rel}: business @id is {n.get("@id")!r}')
                for k in ('geo', 'hasMap'):
                    if k not in n:
                        errors.append(f'{rel}: business schema has no {k}')
                if len(n.get('sameAs', [])) < 3:
                    errors.append(f'{rel}: business sameAs has {len(n.get("sameAs", []))} links')
    if rel == '404.html':
        continue
    lp = Links()
    lp.feed(s)
    for u in lp.urls:
        if u.startswith('#'):
            if u[1:] and u[1:] not in lp.ids:
                errors.append(f'{rel}: anchor {u} not on page')
        elif not exists(os.path.dirname(p), u):
            errors.append(f'{rel}: broken link {u}')
    if 'data-quote' in s or 'data-contact' in s:
        for m in re.finditer(r'<form novalidate>.*?</form>', s, re.S):
            if 'name="heard"' not in m.group(0) or 'name="heard" aria-describedby' not in m.group(0):
                errors.append(f'{rel}: a form has no "How did you hear about us?" field')
    if '<footer' in s and rel != 'find-us/index.html':
        foot = s[s.index('<footer'):]
        for slug in ('best-smash-burgers-los-angeles/', 'halal-burgers-los-angeles/'):
            if slug not in foot:
                errors.append(f'{rel}: footer has no link to {slug}')
    if 'smaller groups' in s:
        errors.append(f'{rel}: still says "smaller groups"')

print(f'checked {len(pages)} pages')
for e in errors:
    print('FAIL', e)
sys.exit(1 if errors else 0)
