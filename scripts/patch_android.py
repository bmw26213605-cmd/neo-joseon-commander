#!/usr/bin/env python3
"""Patch the freshly generated Capacitor Android project for release signing & version.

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

Exit code 1 with a clear message if anything expected is missing.
"""
import argparse
import os
import re
import sys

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


def patch_manifest(path):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    out = src
    if 'android:screenOrientation' not in out:
        new_out, n = re.subn(r'(\n(\s*)<activity\b)', r'\1\n\2    android:screenOrientation="portrait"', out, count=1)
        if n != 1:
            sys.exit('ERROR: <activity> tag not found in ' + path)
        out = new_out
    if out != src:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)
    print('patched %s (portrait lock)' % path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gradle', required=True)
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--version-code', type=int, default=1)
    ap.add_argument('--version-name', default='5.1.0')
    ap.add_argument('--app-id', default='com.nobrake.neojoseon')
    a = ap.parse_args()

    if not os.path.isfile(a.gradle):
        sys.exit('ERROR: gradle file not found: ' + a.gradle)
    if not os.path.isfile(a.manifest):
        sys.exit('ERROR: manifest not found: ' + a.manifest)
    patch_gradle(a.gradle, a.version_code, a.version_name, a.app_id)
    patch_manifest(a.manifest)


if __name__ == '__main__':
    main()
