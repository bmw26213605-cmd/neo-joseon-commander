#!/usr/bin/env python3
"""Sanity-check the Capacitor web bundle (www/) before an Android build.

- every local asset referenced by www/index.html exists in www/
- the bundle makes no external network/font requests (game is fully self-contained)
- the title tag is present
Exit code 1 on any problem.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
WWW = os.path.join(ROOT, 'www')
INDEX = os.path.join(WWW, 'index.html')
ASSET_EXT = r'(?:webp|png|jpg|jpeg|svg|gif|mp3|ogg|wav|m4a|json|js|css|woff2?|ttf)'

def main():
    if not os.path.isfile(INDEX):
        sys.exit('ERROR: www/index.html missing')
    html = open(INDEX, encoding='utf-8').read()
    errors = []

    # 1) quoted asset file names (skip JS property access like B.wave — requires a quote before the name)
    quoted = set(re.findall(r"""['"]([A-Za-z0-9_][A-Za-z0-9_./-]*\.%s)['"]""" % ASSET_EXT, html))
    # 2) css url(...)
    for u in re.findall(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', html):
        u = u.strip()
        if u.startswith('data:') or u.startswith('#'):
            continue
        quoted.add(u.split('?')[0].split('#')[0])

    missing = []
    for ref in sorted(quoted):
        if re.match(r'^[a-z]+://', ref):
            errors.append('external asset reference: ' + ref)
            continue
        p = os.path.normpath(os.path.join(WWW, ref))
        if not p.startswith(WWW) or not os.path.isfile(p):
            missing.append(ref)
    if missing:
        errors.append('missing asset files: ' + ', '.join(missing))

    # 3) no remote http(s) resource in the page
    remote = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', html)))
    if remote:
        errors.append('external URLs found (offline app expected none): ' + ', '.join(remote[:5]))

    # 4) required markers
    if '<title>' not in html or '네오 조선 야전사령관' not in html:
        errors.append('<title> 네오 조선 야전사령관 not found')
    if 'localStorage' not in html:
        errors.append('localStorage usage not found')

    print('www bundle: %d file(s), %d local asset ref(s), %d bytes index.html' % (
        len([f for f in os.listdir(WWW) if os.path.isfile(os.path.join(WWW, f))]),
        len(quoted), len(html.encode('utf-8'))))
    print('  assets referenced: ' + ', '.join(sorted(quoted)) if quoted else '  (no assets)')
    if errors:
        for e in errors:
            print('ERROR: ' + e, file=sys.stderr)
        sys.exit(1)
    print('OK: www bundle is complete and self-contained')

if __name__ == '__main__':
    main()
