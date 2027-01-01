#!/usr/bin/env python3
"""Patch the freshly generated Capacitor Android project for release signing, version & AdMob.

Runs after `npx cap add android` + `npx cap sync android` (CI, see .github/workflows/build-aab.yml).

What it does (all idempotent):
  1. android/app/build.gradle
     - adds a `signingConfigs { release { ... } }` block that reads the keystore from env vars
       (KEYSTORE_PATH / KEYSTORE_PASSWORD / KEY_ALIAS / KEY_PASSWORD) so no secrets touch the repo
     - attaches `signingConfig signingConfigs.release` to the release buildType
     - sets versionCode / versionName
     - stops Gradle from failing when no signing env is present (build falls back to debug APK)
  2. android/app/src/main/AndroidManifest.xml
     - locks MainActivity to portrait (the game is a vertical 9:16 layout)
     - injects the Google AdMob App ID meta-data inside <application>:
         <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID"
                    android:value="ca-app-pub-8813440841888312~4865566717" />
       (idempotent: skipped when already present with the same value, corrected when the value differs)
     - ensures the INTERNET and ACCESS_NETWORK_STATE permissions are declared
       (both are also merged in from the AdMob plugin's own manifest; declared explicitly so the
       manifest stays self-describing if the plugin layout changes)
     - NOTE: `com.google.android.gms.permission.AD_ID` is NOT added by hand — play-services-ads-lite
       23.0.0 (pulled in by @capacitor-community/admob 6.2.0 -> play-services-ads 23.0.0) declares it
       in its library manifest, so Gradle manifest-merging adds it automatically. Adding it again here
       would only duplicate it.

Exit code 1 with a clear message if anything expected is missing.
"""
import argparse
import os
import re
import sys

# Google AdMob — 네오 조선 야전사령관 (com.nobrake.neojoseon)
ADMOB_APP_ID = 'ca-app-pub-8813440841888312~4865566717'
ADMOB_META_NAME = 'com.google.android.gms.ads.APPLICATION_ID'
REQUIRED_PERMISSIONS = (
    'android.permission.INTERNET',
    'android.permission.ACCESS_NETWORK_STATE',
)

SIGN_BLOCK = """    signingConfigs {
        release {
            def ksPath = System.getenv("KEYSTORE_PATH")
            if (ksPath != null && ksPath.length() > 0) {
                storeFile file(ksPath)
                storePassword System.getenv("KEYSTORE_PASSWORD")
                keyAlias System.getenv("KEY_ALIAS")
                keyPassword System.getenv("KEY_PASSWORD")
            }
        }
    }

"""


def patch_gradle(path, version_code, version_name, app_id):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    out = src

    # 1) signingConfigs block (once)
    if 'signingConfigs' not in out:
        m = re.search(r'\n(\s*)buildTypes\s*\{', out)
        if not m:
            sys.exit('ERROR: buildTypes block not found in ' + path)
        out = out[:m.start() + 1] + SIGN_BLOCK + out[m.start() + 1:]

    # 2) release buildType uses the release signing config (once)
    if 'signingConfig signingConfigs.release' not in out:
        new_out, n = re.subn(
            r'(buildTypes\s*\{\s*release\s*\{)',
            r'\1\n            signingConfig signingConfigs.release',
            out, count=1)
        if n != 1:
            sys.exit('ERROR: release buildType not found in ' + path)
        out = new_out

    # 3) versionCode / versionName
    out, n1 = re.subn(r'versionCode\s+\d+', 'versionCode %d' % version_code, out, count=1)
    out, n2 = re.subn(r'versionName\s+"[^"]*"', 'versionName "%s"' % version_name, out, count=1)
    if n1 != 1 or n2 != 1:
        sys.exit('ERROR: versionCode/versionName not found in ' + path)

    # 4) sanity: applicationId must match capacitor appId
    m = re.search(r'applicationId\s+"([^"]+)"', out)
    if not m:
        sys.exit('ERROR: applicationId not found in ' + path)
    if m.group(1) != app_id:
        sys.exit('ERROR: applicationId %r != expected %r' % (m.group(1), app_id))

    if out != src:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)
    print('patched %s (versionCode=%d, versionName=%s, applicationId=%s)' % (path, version_code, version_name, m.group(1)))


def _admob_meta_line(indent, admob_app_id):
    return ('%s<meta-data android:name="%s" android:value="%s" />'
            % (indent, ADMOB_META_NAME, admob_app_id))


def patch_manifest(path, admob_app_id=ADMOB_APP_ID):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    out = src

    # 1) portrait lock on MainActivity (once)
    if 'android:screenOrientation' not in out:
        new_out, n = re.subn(r'(\n(\s*)<activity\b)', r'\1\n\2    android:screenOrientation="portrait"', out, count=1)
        if n != 1:
            sys.exit('ERROR: <activity> tag not found in ' + path)
        out = new_out

    # 2) AdMob App ID <meta-data> inside <application>
    app_m = re.search(r'<application\b[^>]*>', out)
    if not app_m:
        sys.exit('ERROR: <application> tag not found in ' + path)
    if out.find('</application>', app_m.end()) < 0:
        sys.exit('ERROR: </application> closing tag not found in ' + path)

    meta_re = re.compile(
        r'<meta-data\b[^>]*android:name="%s"[^>]*(?:/>|>\s*</meta-data>)'
        % re.escape(ADMOB_META_NAME))
    existing = list(meta_re.finditer(out))

    if existing:
        # keep a single canonical tag; correct the value when it differs
        first = existing[0]
        line_start = out.rfind('\n', 0, first.start()) + 1
        indent = re.match(r'[ \t]*', out[line_start:first.start()]).group(0)
        vm = re.search(r'android:value="([^"]*)"', first.group(0))
        if len(existing) == 1 and vm and vm.group(1) == admob_app_id:
            pass  # already correct — leave untouched
        else:
            line_end = first.end()
            if out[line_end:line_end + 1] == '\n':
                line_end += 1
            replacement = _admob_meta_line(indent, admob_app_id) + '\n'
            for m in reversed(existing[1:]):
                # drop duplicates (also their trailing newline)
                e = m.end() + (1 if out[m.end():m.end() + 1] == '\n' else 0)
                s = out.rfind('\n', 0, m.start()) + 1
                out = out[:s] + out[e:]
            out = out[:line_start] + replacement + out[line_end:]
    else:
        # insert right after the <application ...> opening tag, matching child indentation
        after = out[app_m.end():]
        im = re.search(r'\n([ \t]*)<', after)
        indent = im.group(1) if im else '        '
        if im:
            insert_at = app_m.end()
            inserted = '\n' + _admob_meta_line(indent, admob_app_id)
            out = out[:insert_at] + inserted + out[insert_at:]
        else:
            # single-line <application ...>: keep everything on its own lines
            inserted = '\n' + _admob_meta_line(indent, admob_app_id) + '\n'
            out = out[:app_m.end()] + inserted + out[app_m.end():]

    # 3) ensure required permissions (INTERNET / ACCESS_NETWORK_STATE)
    for perm in REQUIRED_PERMISSIONS:
        if re.search(r'<uses-permission\b[^>]*android:name="%s"' % re.escape(perm), out):
            continue
        end_m = re.search(r'</manifest\s*>', out)
        if not end_m:
            sys.exit('ERROR: </manifest> tag not found in ' + path)
        # insert after the last existing <uses-permission .../> line when there is one
        perms = list(re.finditer(r'[ \t]*<uses-permission\b[^>]*/>[ \t]*\n?', out))
        if perms:
            last = perms[-1]
            line_end = last.end()
            if out[line_end - 1:line_end] != '\n':
                line_end += 1 if out[line_end:line_end + 1] == '\n' else 0
                add = '\n    <uses-permission android:name="%s" />\n' % perm
            else:
                add = '    <uses-permission android:name="%s" />\n' % perm
            out = out[:line_end] + add + out[line_end:]
        else:
            i = end_m.start()
            out = out[:i] + '    <uses-permission android:name="%s" />\n' % perm + out[i:]

    if out != src:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)

    # summary
    vm = re.search(r'android:name="%s"[^>]*android:value="([^"]*)"' % re.escape(ADMOB_META_NAME), out)
    perms_ok = [p.split('.')[-1] for p in REQUIRED_PERMISSIONS
                if re.search(r'<uses-permission\b[^>]*android:name="%s"' % re.escape(p), out)]
    print('patched %s (portrait lock, AdMob APPLICATION_ID=%s, permissions=%s)'
          % (path, vm.group(1) if vm else 'MISSING', '+'.join(perms_ok)))
    if not vm or vm.group(1) != admob_app_id:
        sys.exit('ERROR: AdMob APPLICATION_ID meta-data was not injected correctly in ' + path)


def patch_sdk_versions(root, compile_sdk, target_sdk, min_sdk, agp_version, gradle_version, build_tools):
    """Play Console 2026 요구: targetSdk 36 / compileSdk 36 / minSdk 24.
    Capacitor 6 템플릿(AGP 8.2.1 · Gradle 8.2.1)은 compileSdk 36을 지원하지 않으므로
    변수 스크립트와 AGP·Gradle 버전도 함께 올린다(멱등)."""
    vars_path = os.path.join(root, 'android', 'variables.gradle')
    root_gradle = os.path.join(root, 'android', 'build.gradle')
    app_gradle = os.path.join(root, 'android', 'app', 'build.gradle')
    wrapper = os.path.join(root, 'android', 'gradle', 'wrapper', 'gradle-wrapper.properties')
    props = os.path.join(root, 'android', 'gradle.properties')
    for f in (vars_path, root_gradle, app_gradle, wrapper):
        if not os.path.isfile(f):
            sys.exit('ERROR: android project file missing: ' + f)

    # 1) variables.gradle: minSdk / compileSdk / targetSdk
    v = open(vars_path, encoding='utf-8').read()
    v2 = v
    for key, val in (('minSdkVersion', min_sdk), ('compileSdkVersion', compile_sdk), ('targetSdkVersion', target_sdk)):
        v2, n = re.subn(r'(\b%s\s*=\s*)\d+' % key, r'\g<1>%d' % val, v2)
        if n < 1:
            v2 += '\n%s = %d\n' % (key, val)
    if v2 != v:
        open(vars_path, 'w', encoding='utf-8').write(v2)

    # 2) root build.gradle: Android Gradle Plugin 버전
    rg = open(root_gradle, encoding='utf-8').read()
    rg2, n = re.subn(r"com\.android\.tools\.build:gradle:[0-9][0-9A-Za-z.\-]*", 'com.android.tools.build:gradle:' + agp_version, rg)
    if n != 1:
        sys.exit('ERROR: AGP classpath line not found in ' + root_gradle)
    if rg2 != rg:
        open(root_gradle, 'w', encoding='utf-8').write(rg2)

    # 3) gradle wrapper 배포판
    w = open(wrapper, encoding='utf-8').read()
    w2, n = re.subn(r'gradle-[0-9][0-9A-Za-z.\-]*-(all|bin)\.zip', 'gradle-%s-bin.zip' % gradle_version, w)
    if n != 1:
        sys.exit('ERROR: gradle distributionUrl not found in ' + wrapper)
    if w2 != w:
        open(wrapper, 'w', encoding='utf-8').write(w2)

    # 4) app/build.gradle: buildToolsVersion 명시(설치해 둔 36.0.0 사용)
    ag = open(app_gradle, encoding='utf-8').read()
    ag2 = ag
    if 'buildToolsVersion' in ag2:
        ag2 = re.sub(r'buildToolsVersion\s+["\'][^"\']*["\']', 'buildToolsVersion "%s"' % build_tools, ag2, count=1)
    else:
        ag2, n = re.subn(r'(\n(\s*)compileSdk\s+[^\n]+)', r'\1\n\2buildToolsVersion "%s"' % build_tools, ag2, count=1)
        if n != 1:
            sys.exit('ERROR: compileSdk line not found in ' + app_gradle)
    if ag2 != ag:
        open(app_gradle, 'w', encoding='utf-8').write(ag2)

    # 5) gradle.properties: 신 SDK용 경고 억제 + 필요 시 SDK 자동 다운로드 허용
    pr = open(props, encoding='utf-8').read() if os.path.isfile(props) else ''
    for line in ('android.suppressUnsupportedCompileSdk=%d' % compile_sdk, 'android.builder.sdkDownload=true'):
        k = line.split('=')[0]
        if k not in pr:
            pr = (pr.rstrip('\n') + '\n' if pr else '') + line + '\n'
    open(props, 'w', encoding='utf-8').write(pr)

    v3 = open(vars_path, encoding='utf-8').read()
    vm = re.search(r'minSdkVersion\s*=\s*(\d+)', v3)
    cm = re.search(r'compileSdkVersion\s*=\s*(\d+)', v3)
    tm = re.search(r'targetSdkVersion\s*=\s*(\d+)', v3)
    am = re.search(r'com\.android\.tools\.build:gradle:([0-9][0-9A-Za-z.\-]*)', open(root_gradle, encoding='utf-8').read())
    wm = re.search(r'gradle-([0-9][0-9A-Za-z.\-]*)-bin\.zip', open(wrapper, encoding='utf-8').read())
    print('patched SDK config: minSdk=%s compileSdk=%s targetSdk=%s buildTools=%s AGP=%s Gradle=%s' % (
        vm and vm.group(1), cm and cm.group(1), tm and tm.group(1), build_tools,
        am and am.group(1), wm and wm.group(1)))
    if not (vm and cm and tm and am and wm):
        sys.exit('ERROR: SDK config patch did not apply cleanly')
    if int(tm.group(1)) < 36 or int(cm.group(1)) < 36 or int(vm.group(1)) < 24:
        sys.exit('ERROR: SDK levels below required (minSdk 24 / compileSdk 36 / targetSdk 36)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gradle', required=True)
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--version-code', type=int, default=3)
    ap.add_argument('--version-name', default='6.1.0')
    ap.add_argument('--compile-sdk', type=int, default=36)
    ap.add_argument('--target-sdk', type=int, default=36)
    ap.add_argument('--min-sdk', type=int, default=24)
    ap.add_argument('--agp-version', default='8.11.1')
    ap.add_argument('--gradle-version', default='8.13')
    ap.add_argument('--build-tools', default='36.0.0')
    ap.add_argument('--app-id', default='com.nobrake.neojoseon')
    ap.add_argument('--admob-app-id', default=ADMOB_APP_ID)
    a = ap.parse_args()

    if not os.path.isfile(a.gradle):
        sys.exit('ERROR: gradle file not found: ' + a.gradle)
    if not os.path.isfile(a.manifest):
        sys.exit('ERROR: manifest not found: ' + a.manifest)
    patch_gradle(a.gradle, a.version_code, a.version_name, a.app_id)
    patch_manifest(a.manifest, a.admob_app_id)
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(a.gradle))))
    patch_sdk_versions(root, a.compile_sdk, a.target_sdk, a.min_sdk, a.agp_version, a.gradle_version, a.build_tools)


if __name__ == '__main__':
    main()
