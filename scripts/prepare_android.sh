#!/usr/bin/env bash
# Prepare the generated Capacitor Android project for a release build.
# Called by .github/workflows/build-aab.yml AFTER `npx cap add android` / `npx cap sync android`.
#
#   VERSION_CODE=3 VERSION_NAME=6.1.0 bash scripts/prepare_android.sh
#
#  Play Console 요구(2026): targetSdk 36 · compileSdk 36 · minSdk 24 (AGP 8.11.1 / Gradle 8.13)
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

# 2) Play Console 요구 SDK(36/36/24)용 플랫폼·빌드툴 설치 — CI 러너엔 34만 깔려 있으므로 여기서 함께 받는다
SDKMANAGER="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}/cmdline-tools/latest/bin/sdkmanager"
if ! command -v sdkmanager >/dev/null 2>&1 && [ -x "$SDKMANAGER" ]; then
  sdkmanager() { "$SDKMANAGER" "$@"; }
fi
if command -v sdkmanager >/dev/null 2>&1; then
  yes | sdkmanager --licenses >/dev/null 2>&1 || true
  sdkmanager "platforms;android-36" "build-tools;36.0.0" >/dev/null 2>&1 || echo "WARN: sdkmanager install android-36/build-tools 36.0.0 failed — Gradle이 자동 다운로드를 시도합니다"
  echo "--- installed platform/build-tools ---"
  ls "${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}/platforms" 2>/dev/null || true
  ls "${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}/build-tools" 2>/dev/null || true
fi

# 3) Release signing config + version + portrait lock + AdMob APPLICATION_ID + SDK 36/36/24 · AGP/Gradle 상향
python3 "$ROOT/scripts/patch_android.py" \
  --gradle "$GRADLE" \
  --manifest "$MANIFEST" \
  --version-code "${VERSION_CODE:-3}" \
  --version-name "${VERSION_NAME:-6.1.0}" \
  --app-id "com.nobrake.neojoseon" \
  --admob-app-id "ca-app-pub-8813440841888312~4865566717" \
  --compile-sdk 36 \
  --target-sdk 36 \
  --min-sdk 24 \
  --agp-version 8.11.1 \
  --gradle-version 8.13 \
  --build-tools 36.0.0

# 4) Gradle wrapper executable
chmod +x "$ROOT/android/gradlew"

echo "--- build.gradle signing/version lines ---"
grep -nE "signingConfig|versionCode|versionName|applicationId|compileSdk|buildToolsVersion" "$GRADLE" || true
echo "--- variables.gradle SDK lines ---"
grep -nE "minSdkVersion|compileSdkVersion|targetSdkVersion" "$ROOT/android/variables.gradle" || true
echo "--- AGP / Gradle wrapper ---"
grep -n "com.android.tools.build:gradle" "$ROOT/android/build.gradle" || true
grep -n "distributionUrl" "$ROOT/android/gradle/wrapper/gradle-wrapper.properties" || true
echo "--- AndroidManifest activity & AdMob ---"
grep -nE "screenOrientation|<activity|android:label|APPLICATION_ID|uses-permission" "$MANIFEST" || true
