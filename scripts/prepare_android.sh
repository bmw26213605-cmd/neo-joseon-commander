#!/usr/bin/env bash
# Prepare the generated Capacitor Android project for a release build.
# Called by .github/workflows/build-aab.yml AFTER `npx cap add android` / `npx cap sync android`.
#
#   VERSION_CODE=1 VERSION_NAME=5.1.0 bash scripts/prepare_android.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GRADLE="$ROOT/android/app/build.gradle"
MANIFEST="$ROOT/android/app/src/main/AndroidManifest.xml"
RES_DST="$ROOT/android/app/src/main/res"
RES_SRC="$ROOT/android-res"

if [ ! -f "$GRADLE" ]; then
  echo "ERROR: $GRADLE not found — run 'npx cap add android' first." >&2
  exit 1
fi

# 1) Launcher icons + adaptive icon + splash screens (pre-generated PNGs / XML)
if [ -d "$RES_SRC" ]; then
  cp -R "$RES_SRC"/. "$RES_DST"/
  echo "copied android-res -> android/app/src/main/res"
fi

# 2) Release signing config + version + portrait lock + AdMob APPLICATION_ID
python3 "$ROOT/scripts/patch_android.py" \
  --gradle "$GRADLE" \
  --manifest "$MANIFEST" \
  --version-code "${VERSION_CODE:-1}" \
  --version-name "${VERSION_NAME:-5.1.0}" \
  --app-id "com.nobrake.neojoseon" \
  --admob-app-id "ca-app-pub-8813440841888312~4865566717"

# 3) Gradle wrapper executable
chmod +x "$ROOT/android/gradlew"

echo "--- build.gradle signing/version lines ---"
grep -nE "signingConfig|versionCode|versionName|applicationId" "$GRADLE" || true
echo "--- AndroidManifest activity & AdMob ---"
grep -nE "screenOrientation|<activity|android:label|APPLICATION_ID|uses-permission" "$MANIFEST" || true
