#!/usr/bin/env python3
"""Sanity-check the Capacitor web bundle (www/) before an Android build.

- every local asset referenced by www/index.html exists in www/
- the bundle makes no external network/font requests (game is fully self-contained)
- the title tag is present
- the AdMob bridge (www/admob-bridge.js) is wired: local script ref, production App ID +
  Rewarded Ad Unit ID present, and no remote URL inside any local .js asset
Exit code 1 on any problem.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
WWW = os.path.join(ROOT, 'www')
INDEX = os.path.join(WWW, 'index.html')
ASSET_EXT = r'(?:webp|png|jpg|jpeg|svg|gif|mp3|ogg|wav|m4a|json|js|css|woff2?|ttf)'

ADMOB_BRIDGE = 'admob-bridge.js'
ADMOB_APP_ID = 'ca-app-pub-8813440841888312~4865566717'
ADMOB_REWARDED_UNIT_ID = 'ca-app-pub-8813440841888312/7595195505'

# v5.2+: quoted strings that look like asset names but are NOT fetched files:
#   neo_joseon_card.png — download="..." filename of the runtime-generated share-card blob (canvas.toBlob)
DOWNLOAD_ONLY_NAMES = {'neo_joseon_card.png'}
# v5.2+: the only http(s) URL allowed in the page — the game's own web-demo address shown as TEXT in the
#   share-card / share text constant (WEB_URL). It is never fetched (no script/link/img/fetch uses it).
ALLOWED_DISPLAY_URLS = {'https://bmw26213605-cmd.github.io/neo-joseon-commander/'}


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
        if ref in DOWNLOAD_ONLY_NAMES:
            continue
        if re.match(r'^[a-z]+://', ref):
            errors.append('external asset reference: ' + ref)
            continue
        p = os.path.normpath(os.path.join(WWW, ref))
        if not p.startswith(WWW) or not os.path.isfile(p):
            missing.append(ref)
    if missing:
        errors.append('missing asset files: ' + ', '.join(missing))

    # 3) no remote http(s) resource in the page (and in local .js assets)
    remote = sorted(set(u for u in re.findall(r'https?://[^\s"\'<>)]+', html) if u not in ALLOWED_DISPLAY_URLS))
    if remote:
        errors.append('external URLs found (offline app expected none): ' + ', '.join(remote[:5]))
    js_files = sorted(f for f in os.listdir(WWW) if f.endswith('.js'))
    for f in js_files:
        js = open(os.path.join(WWW, f), encoding='utf-8').read()
        js_remote = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', js)))
        if js_remote:
            errors.append('external URLs found in %s (offline app expected none): %s' % (f, ', '.join(js_remote[:5])))

    # 4) required markers
    if '<title>' not in html or '네오 조선 야전사령관' not in html:
        errors.append('<title> 네오 조선 야전사령관 not found')
    if 'localStorage' not in html:
        errors.append('localStorage usage not found')

    # 5) AdMob bridge wiring
    if ('<script src="%s"></script>' % ADMOB_BRIDGE) not in html and ("'%s'" % ADMOB_BRIDGE) not in html:
        errors.append('index.html does not load %s' % ADMOB_BRIDGE)
    if 'NJCAdMob.showRewarded' not in html:
        errors.append('index.html does not call NJCAdMob.showRewarded (native rewarded ad hook missing)')
    if ADMOB_BRIDGE not in quoted:
        errors.append('%s is not referenced as a local asset by index.html' % ADMOB_BRIDGE)
    bridge_path = os.path.join(WWW, ADMOB_BRIDGE)
    if os.path.isfile(bridge_path):
        bridge = open(bridge_path, encoding='utf-8').read()
        if ADMOB_APP_ID not in bridge:
            errors.append('AdMob App ID %s not found in %s' % (ADMOB_APP_ID, ADMOB_BRIDGE))
        if ADMOB_REWARDED_UNIT_ID not in bridge:
            errors.append('AdMob Rewarded Ad Unit ID %s not found in %s' % (ADMOB_REWARDED_UNIT_ID, ADMOB_BRIDGE))
        if 'onRewardedVideoAdReward' not in bridge:
            errors.append('Rewarded event listener (onRewardedVideoAdReward) not found in %s' % ADMOB_BRIDGE)
    else:
        errors.append('www/%s missing' % ADMOB_BRIDGE)

    print('www bundle: %d file(s), %d local asset ref(s), %d bytes index.html' % (
        len([f for f in os.listdir(WWW) if os.path.isfile(os.path.join(WWW, f))]),
        len(quoted), len(html.encode('utf-8'))))
    print('  assets referenced: ' + ', '.join(sorted(quoted)) if quoted else '  (no assets)')
    print('  local js: ' + (', '.join(js_files) if js_files else '(none)'))
    if errors:
        for e in errors:
            print('ERROR: ' + e, file=sys.stderr)
        sys.exit(1)
    print('OK: www bundle is complete and self-contained (AdMob rewarded bridge wired)')


if __name__ == '__main__':
    main()
