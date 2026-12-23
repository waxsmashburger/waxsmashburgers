#!/usr/bin/env python3
"""Stamp CSS/JS links in every page with a hash of the file, e.g. js/forms.js?v=1a2b3c4d.

Run after changing anything in website/css or website/js:  python3 scripts/version-assets.py
Pages are never cached, so visitors fetch the new file right away instead of an old cached copy."""
import hashlib, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'website')
ASSETS = ['css/wax.css', 'js/forms.js', 'js/catering-rules.js', 'js/reviews.js']

stamp = {a: hashlib.sha256(open(os.path.join(ROOT, a), 'rb').read()).hexdigest()[:8] for a in ASSETS}
changed = 0
for dirpath, _, files in os.walk(ROOT):
    for f in files:
        if not f.endswith('.html'):
            continue
        path = os.path.join(dirpath, f)
        html = new = open(path, encoding='utf-8').read()
        for asset, h in stamp.items():
            new = re.sub(r'((?:src|href)="[^"]*' + re.escape(asset) + r')(\?v=[0-9a-f]+)?"', r'\1?v=' + h + '"', new)
        if new != html:
            open(path, 'w', encoding='utf-8').write(new)
            changed += 1
print('versions:', stamp, '| pages updated:', changed, file=sys.stderr)
