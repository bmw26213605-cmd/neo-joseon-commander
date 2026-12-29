# 📦 네오 조선 야전사령관 — PC 없이 Google Play 출시 키트

**PC 없이 휴대폰/브라우저만으로** GitHub Actions에서 서명된 Android 앱 번들(`.aab`)을 빌드하고, GitHub Pages로 개인정보처리방침을 공개해 Google Play Console에 올리는 전체 키트입니다.

| 항목 | 값 |
| --- | --- |
| 앱 이름 | **네오 조선 야전사령관** (v5.1) |
| 패키지 ID | `com.nobrake.neojoseon` |
| GitHub 계정 | **`bmw26213605-cmd`** |
| 저장소 이름(권장) | **`neo-joseon-commander`** (Public — GitHub Pages 무료 사용 조건) |
| 개인정보처리방침 URL | **`https://bmw26213605-cmd.github.io/neo-joseon-commander/privacy-policy/`** |
| 서명 키 생성용 비공개 저장소(권장) | **`neo-joseon-signing`** (Private — 업로드 키를 안전하게 만들기 위한 저장소) |
| AdMob App ID | **`ca-app-pub-8813440841888312~4865566717`** (AndroidManifest `APPLICATION_ID` 메타데이터 — 빌드 시 자동 주입) |
| AdMob 보상형 광고 단위 ID | **`ca-app-pub-8813440841888312/7595195505`** (`www/admob-bridge.js`) |
| AdMob 퍼블리셔 ID | `ca-app-pub-8813440841888312` |
| app-ads.txt | `app-ads.txt` — **도메인 루트** `bmw26213605-cmd.github.io` 저장소에도 올려야 함 (아래 📺 AdMob 절차 참고) |
| 빌드 결과물 | Actions Artifact `neo-joseon-release-aab` → zip 안 `app-release.aab` |

> ⚠️ 이 저장소(`neo-joseon-commander`)는 **Public** 이어야 GitHub Pages(무료 플랜)가 동작합니다.
> 그래서 **업로드 키(keystore) 생성만은 반드시 비공개 저장소 `neo-joseon-signing`에서** 하세요.
> 공개 저장소에서 키를 만들면 Artifact를 누구나 내려받을 수 있습니다. (워크플로 `make-keystore.yml`이 공개 저장소 실행을 자동으로 차단합니다)
> 시크릿(`Settings → Secrets and variables → Actions`)은 공개 저장소에서도 암호화되어 저장되며 로그에도 마스킹됩니다.

---

## 🗂 키트 구성 (저장소 루트에 그대로 올리면 됩니다)

```text
projects/neo-joseon-android/        ← 이 폴더 전체가 저장소 루트
├── README_PC_FREE.md               ← 이 문서
├── package.json                    ← Capacitor 6 (core/android/cli 6.2.x) + @capacitor-community/admob ^6.2.0 · Node 20 · JDK 17
├── capacitor.config.json           ← appId com.nobrake.neojoseon · appName 네오 조선 야전사령관 · webDir www
├── app-ads.txt                     ← AdMob app-ads.txt (google.com, pub-8813440841888312, DIRECT, f08c47fec0942fa0) — 도메인 루트에도 복사
├── .gitignore                      ← android/, node_modules/, *.jks 등 제외 (키스토어 커밋 금지)
├── www/
│   ├── index.html                  ← v5.1 + AdMob 브리지 훅 (mini-apps 원본과 파일이 다름 — ‘업데이트하는 방법’ 참고)
│   ├── admob-bridge.js             ← Google AdMob 보상형 광고 브리지 (Android Capacitor 네이티브에서만 동작, 웹에서는 no-op)
│   └── bg-night.webp · boss-general.webp · commander-hero.webp · drone-uav.webp · enemy-trooper.webp
├── privacy-policy/index.html       ← 개인정보처리방침 (한국어 본문 + English summary, 외부 리소스 0개)
├── store-assets/
│   ├── icon_512.png                ← 512×512 앱 아이콘 (정사각·둥근 마스크 없음)
│   ├── feature_graphic_1024x500.png← 1024×500 그래픽 배너
│   ├── screenshots/01~06_*.png     ← 휴대폰 스크린샷 6장 (780×1688 / 720×1440)
│   └── listing_ko.md               ← 스토어 문구·콘텐츠 등급·데이터 보안 설문 초안
├── android-res/                    ← Android 런처 아이콘(adaptive icon)·스플래시 (밀도별 PNG + XML)
├── resources/                      ← icon.png(1024) · splash.png(2732) (원본/향후 재생성용)
├── scripts/
│   ├── check_www.py                ← www 번들 무결성 검사 (참조 에셋 누락·외부 URL 여부·AdMob 브리지 연결 확인)
│   ├── prepare_android.sh          ← android-res 복사 + Gradle 패치 실행
│   └── patch_android.py            ← 서명 설정 주입 · versionCode/versionName · 세로 고정 · AdMob APPLICATION_ID 메타데이터 + 권한
└── .github/workflows/
    ├── build-aab.yml               ← [주 워크플로] push(main)/수동 실행 → 서명 AAB (시크릿 없으면 디버그 APK)
    └── make-keystore.yml           ← [비공개 저장소 전용] 업로드 키 생성 → base64 아티팩트
```

---

## ⏱ 5분 셋업 — 순서대로

### 1단계. 저장소 만들고 키트 올리기 (1분)

1. <https://github.com/new> → Repository name **`neo-joseon-commander`** → **Public** → Create repository
2. 이 폴더(`projects/neo-joseon-android/`)의 **내용 전체**를 저장소 루트에 업로드(Add file → Upload files — 폴더째 드래그).
   - `main` 브랜치에 올리면 **`Build Android AAB` 워크플로가 자동으로 한 번 실행**됩니다.
   - 이 시점에는 아직 시크릿이 없으므로 **디버그 APK**(`neo-joseon-debug-apk`)가 만들어집니다 → 다운로드해서 폰에 설치해 미리 플레이해 볼 수 있습니다.
3. `.github/workflows/` 파일은 업로드 후 Actions 탭에 `Build Android AAB (Google Play)` 와 `Make Upload Keystore (비공개 저장소 전용)` 두 개가 보이면 정상입니다.

> CLI로 올리는 경우 (선택): 이 폴더에서
> `git init -b main && git add . && git commit -m "네오 조선 야전사령관 v5.1 출시 키트" && git remote add origin https://github.com/bmw26213605-cmd/neo-joseon-commander.git && git push -u origin main`

---

### 2단계. GitHub Pages 켜기 — 개인정보처리방침 주소 만들기 (30초)

1. 저장소 → **Settings** → 왼쪽 **Pages**
2. **Build and deployment** → Source: **Deploy from a branch** → Branch: **`main`** / **`/ (root)`** → **Save**
3. 1~3분 뒤 아래 주소가 열리면 성공 (Play Console의 ‘개인정보처리방침’ 칸에 이 URL 입력):
   **`https://bmw26213605-cmd.github.io/neo-joseon-commander/privacy-policy/`**

> 루트 주소(`…/neo-joseon-commander/`)는 404가 나와도 정상입니다. `/privacy-policy/` 만 쓰면 됩니다.
> AdMob `app-ads.txt` 는 이 저장소가 아니라 **도메인 루트 저장소 `bmw26213605-cmd.github.io`** 에 올립니다(아래 📺 AdMob 절차 2번).

---

### 3단계. 업로드 키(keystore) 만들기 — 두 가지 방법 중 하나

Play에 올리는 `.aab`는 **업로드 키**로 서명해야 합니다. 키는 한 번 만들면 계속 같은 것을 씁니다. (분실 시 Play Console에서 ‘업로드 키 재설정’ 요청 가능, Google Play 앱 서명 사용 시 앱 서명 키는 Google이 보관)

#### 방법 A — PC 없이 GitHub Actions로 만들기 (권장 · 약 2분)

1. <https://github.com/new> → Repository name **`neo-joseon-signing`** → **Private** → Create repository
2. 이 키트의 **`.github/workflows/make-keystore.yml`** 파일 하나만 그 저장소의 같은 경로(`.github/workflows/make-keystore.yml`)에 업로드
3. private 저장소 → **Actions** → `Make Upload Keystore (비공개 저장소 전용)` → **Run workflow** → 입력:
   - `password` : 키스토어 비밀번호 (**8자 이상**, 영문+숫자 조합 권장 — 꼭 따로 적어 두세요. 이 값을 시크릿 두 곳에 똑같이 넣습니다)
   - `alias` : `upload` (그대로)
   - `owner` : 인증서 소유자 이름 (예: `Juhan Noh`)
   - `org` : `Nobrake` (그대로)
4. 실행이 끝나면 실행 화면 하단 **Artifacts** → **`upload-keystore-b64`** 다운로드(zip) → 풀면 `upload-keystore.jks.base64` 파일 → 파일 안의 **긴 한 줄 문자열 전체**를 복사 (이것이 `KEYSTORE_BASE64` 값)
5. **바로 Artifact를 삭제**하고(Artifacts 오른쪽 ⋮ → Delete), 가능하면 `neo-joseon-signing` 저장소도 삭제하세요. (jks 원본은 보관하고 싶으면 base64 파일을 개인 클라우드에 보관)
6. 다음(4단계)으로

#### 방법 B — PC/터미널이 있을 때 (CLI)

```bash
keytool -genkeypair -v -keystore upload-keystore.jks -storetype PKCS12 \
  -alias upload -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass '비밀번호' -keypass '비밀번호' \
  -dname "CN=Juhan Noh, OU=Mobile, O=Nobrake, C=KR"

# base64 한 줄로 변환 (Linux)
base64 -w0 upload-keystore.jks > upload-keystore.jks.base64
# macOS: base64 -i upload-keystore.jks -o upload-keystore.jks.base64
```

→ `upload-keystore.jks.base64` 의 전체 문자열이 `KEYSTORE_BASE64` 값입니다.
**`upload-keystore.jks` 원본은 절대 저장소에 커밋하지 마세요.** (`.gitignore`에 `*.jks`, `*.base64` 이미 제외됨)

---

### 4단계. 시크릿 4개 등록 (1분)

**공개 저장소 `neo-joseon-commander`** → **Settings** → **Secrets and variables** → **Actions** → **New repository secret** 로 아래 4개를 등록:

| Name | Value |
| --- | --- |
| `KEYSTORE_BASE64` | 3단계에서 복사한 **긴 한 줄 문자열 전체** |
| `KEYSTORE_PASSWORD` | 3단계에서 정한 **password** |
| `KEY_ALIAS` | `upload` (3단계에서 바꿨으면 그 값) |
| `KEY_PASSWORD` | 3단계의 **password 와 같은 값** (PKCS12 키스토어는 key 비밀번호 = store 비밀번호) |

---

### 5단계. 서명된 AAB 빌드 → 다운로드 (3~5분)

1. `neo-joseon-commander` 저장소 → **Actions** → `Build Android AAB (Google Play)` → **Run workflow**
   - `version_code` : 첫 출시 **`1`** (업데이트할 때마다 정수 +1)
   - `version_name` : **`5.1.0`**
   - **Run workflow** 클릭
2. 3~5분 뒤 초록 체크 ✅ → 실행 화면 하단 **Artifacts** → **`neo-joseon-release-aab`** 다운로드 → zip 안의 **`app-release.aab`** 가 Play Console에 올릴 파일입니다.
   - 로그 마지막에 `AAB size: …` 와 `artifacts` 목록이 보이고, 잡 요약에 “✅ 서명된 AAB 완성” 이 뜨면 정상입니다.
   - 시크릿이 하나라도 비어 있으면 자동으로 **디버그 APK**(`neo-joseon-debug-apk`, 폰 설치 테스트용)로 대체 빌드되고 요약에 ⚠️ 안내가 뜹니다.

---

### 6단계. Google Play Console에 올리기

1. <https://play.google.com/console> → 개발자 계정 가입(본인확인) → **$25 일회성 등록비** 결제 *(결제는 직접 하셔야 합니다)*
2. **앱 만들기** → 앱 이름 `네오 조선 야전사령관` · 기본 언어 **한국어** · 앱(게임) · **무료** → 만들기
3. **프로덕션(또는 비공개 테스트) → 새 버전 만들기** → **App bundle 업로드** → `app-release.aab`
   - “Google Play 앱 서명” 사용(권장): 앱 서명 키는 Google이 생성·보관, 업로드 키는 우리가 만든 것 사용
4. **스토어 등록정보 → 앱 정보**: `store-assets/listing_ko.md` 의 §2~§5 내용을 그대로 복사해 붙여넣기
   - 앱 아이콘: `store-assets/icon_512.png`
   - 그래픽 배너: `store-assets/feature_graphic_1024x500.png`
   - 휴대폰 스크린샷: `store-assets/screenshots/01~06` 순서대로 6장
   - 개인정보처리방침: `https://bmw26213605-cmd.github.io/neo-joseon-commander/privacy-policy/`
   - 개발자 연락처 이메일: `bmw26213605@gmail.com`
   - **웹사이트(개발자 웹사이트)**: `https://bmw26213605-cmd.github.io/` ← AdMob 이 이 도메인 루트에서 `app-ads.txt` 를 읽습니다(아래 📺 AdMob 절차 2번)
5. **앱 콘텐츠** 설문: `listing_ko.md` 의 §6(콘텐츠 등급)·§7(데이터 보안)·§8(광고 포함·앱 액세스·타깃층) 초안대로 답하기
6. **테스트**: 개인(개인 개발자) 계정은 **비공개 테스트에 테스터 12명 · 14일 연속** 참여 후 프로덕션 신청이 가능합니다. (내부 테스트 트랙으로 먼저 실기기 확인 추천)
7. **프로덕션 → 검토 요청** → 승인되면 출시 🎉

---

## 🔍 빌드가 실패하거나 이상할 때

| 증상 | 원인 / 해결 |
| --- | --- |
| 요약에 “⚠️ 서명 시크릿이 아직 없어 디버그 APK로 대체 빌드” | 정상 동작입니다. 4단계 시크릿 4개를 모두 등록하고 다시 실행하세요 |
| `base64: invalid input` | `KEYSTORE_BASE64` 에 파일 경로나 따옴표까지 붙여넣은 경우입니다. `.base64` **파일 내용 전체**(`…=`로 끝나는 한 줄)만 넣으세요. 줄바꿈·공백은 워크플로가 자동 제거합니다 |
| `ERROR: AAB is not signed` | `KEYSTORE_*` 값이 서로 다른(비밀번호 불일치) 경우입니다. 3단계에서 정한 password를 `KEYSTORE_PASSWORD`·`KEY_PASSWORD` 둘 다에 넣었는지 확인 |
| `versionCode … has already been used` (Play 업로드 시) | 이미 올린 versionCode와 같습니다. **Run workflow** 시 `version_code` 를 +1 해서 다시 빌드하세요 |
| 빌드는 성공했는데 앱 이름이 이상하게 보임 | `strings.xml` 은 `capacitor.config.json` 의 `appName`(한글)을 그대로 씁니다. 정상입니다 |
| 첫 실행에서 Gradle/SDK 오류 | Actions 로그를 확인하고 **Re-run failed jobs** 한 번 눌러 보세요. 일시적인 SDK 다운로드 실패는 재실행으로 해결됩니다 |
| 스플래시에서 멈춘 듯 보임 | 첫 로딩 후 자동 전투 화면으로 넘어갑니다(네트워크 불필요) |
| 앱에서 “📺 광고를 불러오지 못했습니다” 토스트 | AdMob 광고 단위가 아직 노필이거나 네트워크 불안정입니다. 잠시 후 다시 시도. 테스트는 주소에 `?admob_testing=1` (또는 `window.NJC_ADMOB_TESTING = true`) |
| 앱에서 “광고를 끝까지 보지 않아 보상이 지급되지 않았습니다” | 광고를 중간에 닫은 경우입니다 — 보상은 광고를 끝까지 봤을 때(`onRewardedVideoAdReward`)에만 지급(정상 동작) |
| AdMob 초기화 실패·앱 시작 직후 광고 관련 오류 | `scripts/prepare_android.sh` 로그의 `APPLICATION_ID=` 값이 `ca-app-pub-8813440841888312~4865566717` 인지 확인. units/승인 상태는 AdMob 콘솔 → 앱 → 광고 단위에서 확인 |
| 폰에 디버그 APK 설치가 안 됨 | 파일 관리자에서 “출처를 알 수 없는 앱 설치” 허용 후 설치 |

---

## 🔁 업데이트하는 방법 (다음 버전)

1. 게임 원본을 고쳤다면 `mini-apps/neo-joseon-commander/index.html` → `www/index.html` 로 옮기되 **AdMob 훅을 지우지 않도록 병합**하세요. (그냥 덮어쓰면 AdMob 연결이 풀립니다)
   - 메인 `<script>` 바로 앞의 `<script src="admob-bridge.js"></script>`
   - `isNativeAd()` 함수와 `startAd(kind)` 의 Android AdMob 분기(웹 미리보기 3초 시뮬레이션은 그대로 유지)
   - 광고 화면 안내 문구의 `isNativeAd()` 조건
   - `www/admob-bridge.js` 와 `package.json` 의 `@capacitor-community/admob` 은 그대로 유지
2. `Actions → Build Android AAB → Run workflow` 에서 `version_code` 를 이전 +1, `version_name` 을 새 버전(예: `5.2.0`)으로 실행
3. 새 `app-release.aab` 를 Play Console 새 버전으로 업로드 → 검토 요청

> `android/` 폴더는 저장소에 커밋하지 않습니다. 워크플로가 매 실행마다 `npx cap add android`로 새로 만들고 `scripts/prepare_android.sh`로 아이콘·서명·버전을 주입합니다(멱등).

---

## 📺 AdMob 보상형 광고 — SDK 연결 완료 (v5.1 + @capacitor-community/admob 6.2.0)

| 항목 | 값 |
| --- | --- |
| AdMob 앱 | **네오 조선 야전사령관** (`com.nobrake.neojoseon`) |
| AdMob App ID | **`ca-app-pub-8813440841888312~4865566717`** — `AndroidManifest.xml` 의 `<meta-data android:name="com.google.android.gms.ads.APPLICATION_ID">` (`scripts/patch_android.py` 가 빌드 때 멱등 주입) |
| 보상형(Rewarded) 광고 단위 ID | **`ca-app-pub-8813440841888312/7595195505`** — `www/admob-bridge.js` 의 `REWARDED_AD_UNIT_ID` |
| 퍼블리셔 ID | `ca-app-pub-8813440841888312` |
| 플러그인 | `@capacitor-community/admob` **`^6.2.0`** (Capacitor 6.2.x · compileSdk 34 · JDK 17 · play-services-ads 23.0.0) |
| app-ads.txt | 저장소 루트 `app-ads.txt` = `google.com, pub-8813440841888312, DIRECT, f08c47fec0942fa0` → **도메인 루트 저장소 `bmw26213605-cmd.github.io` 에도 같이 올려야 함** (아래 2번) |

### 동작 방식 (`www/admob-bridge.js` 한 파일 + `index.html` 최소 훅)

- **Android Capacitor 앱에서만** 동작합니다: `window.Capacitor.isNativePlatform() === true` 이고 Capacitor Android 가 페이지마다 주입하는 `window.Capacitor.Plugins.AdMob` 래퍼(`initialize` / `prepareRewardVideoAd` / `showRewardVideoAd` / `addListener`)가 있을 때. 별도 플러그인 JS 번들은 필요 없습니다(네이티브 래퍼를 그대로 사용).
- 앱 시작 시 `AdMob.initialize({ initializeForTesting: false })` 를 **1회** 실행합니다.
- 광고 버튼(공격력·골드·공속 버프 6종, 무료 보급 10회, 축복·보호권, 오프라인 2배, 랭킹전 도전권 +3, 기밀 보스 도전권 +1)을 누르면
  `prepareRewardVideoAd({ adId: 'ca-app-pub-8813440841888312/7595195505', isTesting: false })` → `showRewardVideoAd()` 를 실행합니다.
- **보상은 AdMob 이 `onRewardedVideoAdReward` (= `RewardAdPluginEvents.Rewarded`) 이벤트를 보냈을 때에만 1회 지급**됩니다(`finishAd(kind)`).
  - 광고를 중간에 닫으면(`onRewardedVideoAdDismissed` 만 도착, Rewarded 없음) 보상 없이 “광고를 끝까지 보지 않아 보상이 지급되지 않았습니다” 토스트.
  - 로드 실패·노필·표시 실패·12초 타임아웃이면 “📺 광고를 불러오지 못했습니다” 토스트만 뜨고 **무료 보상은 지급되지 않습니다**.
  - 세션 가드로 중복 요청(`busy`)·중복 지급(Rewarded 중복/Dismissed 후 resolve)을 차단합니다.
- **일반 브라우저(PC·모바일 웹 미리보기)에서는 기존 3초 시뮬레이션이 그대로** 동작합니다(브리지가 no-op, `isNative() === false`).
- 👑 광고 제거 패스 체험 토글(`njc.adFree`)은 그대로: ON 이면 광고 없이 즉시 지급, 기존 `njc.*` localStorage 키 변경 없음.
- 광고 화면 문구도 플랫폼에 따라 달라집니다(앱: “Google AdMob 보상형 광고가 재생됩니다” / 웹: “3초 시뮬레이션”).
- 권한: `INTERNET`·`ACCESS_NETWORK_STATE` 는 매니페스트에 명시(`patch_android.py`) + AdMob 플러그인에서도 병합됩니다. `com.google.android.gms.permission.AD_ID` 는 **play-services-ads-lite 23.0.0 라이브러리 매니페스트에 이미 선언되어 Gradle 머지로 자동 포함**되므로 수동으로 넣지 않았습니다.

### 개발 중 테스트 광고로 확인하려면

- 주소에 `?admob_testing=1` 을 붙이거나 디버그 WebView 콘솔에서 `window.NJC_ADMOB_TESTING = true; location.reload();`
- 그러면 `isTesting: true` 로 요청되어 Google 공식 샘플 보상형 광고 단위(`ca-app-pub-3940256099942544/5224354917`)가 재생됩니다.
- **출시 기본값은 `isTesting: false` (우리 앱의 실제 광고 단위)** 입니다. 새로 만든 광고 단위는 승인 전까지 노필이 날 수 있으니 AdMob 콘솔 → 앱 → 광고 단위 상태를 확인하세요.

### 🎯 사람이 꼭 해야 할 나머지 (AdMob 콘솔·Play Console)

1. **AdMob 결제 프로필(Payment profile)** — AdMob → 결제 → 지급 정보(세금·주소) 등록·승인. 이게 되어 있어야 광고 단위가 정상 승인·지급됩니다. **(아직 안 하셨다면 지금 하세요)**
2. **app-ads.txt 를 도메인 루트에 게시** — AdMob 은 Play 스토어 등록정보의 **개발자 웹사이트** 도메인 루트(`https://도메인/app-ads.txt`)에서 `app-ads.txt` 를 읽습니다. GitHub Pages 루트는 **사용자 사이트 저장소**가 필요합니다:
   - 저장소 **`bmw26213605-cmd.github.io`** (Public) 생성 → 루트에 이 키트의 **`app-ads.txt`** 를 그대로 업로드
   - Settings → Pages → Source: Deploy from a branch → **main / (root)** → Save
   - 1~3분 뒤 **`https://bmw26213605-cmd.github.io/app-ads.txt`** 가 아래 한 줄을 그대로 보여야 합니다:
     ```text
     google.com, pub-8813440841888312, DIRECT, f08c47fec0942fa0
     ```
   - Play Console → **스토어 등록정보 → 웹사이트**에 **`https://bmw26213605-cmd.github.io/`** 입력 (AdMob 이 이 도메인 루트에서 app-ads.txt 를 크롤링)
   - AdMob 콘솔 → 앱 → **app-ads.txt** → 확인 버튼으로 검증 (반영까지 최대 24시간)
3. **AdMob 콘솔 → 앱 → 광고 단위** 에서 `Rewarded` 광고 단위(`ca-app-pub-8813440841888312/7595195505`)가 **활성**인지 확인.
4. **Play Console ‘광고 포함’ = 예**, **데이터 보안**은 `listing_ko.md` §7-2(AdMob 연결 기준)로 답변.
5. (선택 · EEA/영국 배포 시) **UMP 동의 폼** — AdMob 콘솔 → 개인 정보 보호 및 메시지에서 동의 메시지를 만들고, 앱에서 `AdMob.requestConsentInfo()` / `showConsentForm()` 호출을 추가해야 합니다. **국내 배포만이라면 필수는 아닙니다** (현재 브리지에는 UMP 호출 미포함 — 개인정보처리방침 제4조 문구와 맞추려면 해외 배포 전에 추가).
6. 인앱 결제(광고 제거 패스)는 아직 실제 결제 연동이 없으므로 ‘인앱 결제 없음’으로 제출합니다.

---

## 🤖 (참고) 메인 에이전트/CLI용 `gh` 명령 요약

```bash
# 1) 공개 저장소 생성 + 키트 push
gh repo create bmw26213605-cmd/neo-joseon-commander --public --source . --remote origin --push

# 2) Pages 켜기 (main / 루트)
gh api -X POST repos/bmw26213605-cmd/neo-joseon-commander/pages --input - <<'JSON'
{"source":{"branch":"main","path":"/"}}
JSON

# 2.5) AdMob app-ads.txt — 도메인 루트 저장소(bmw26213605-cmd.github.io) 생성 후 app-ads.txt + Pages
gh repo create bmw26213605-cmd/bmw26213605-cmd.github.io --public
#    로컬에 이 저장소를 clone 해 app-ads.txt (google.com, pub-8813440841888312, DIRECT, f08c47fec0942fa0) 를 push
# gh api -X POST repos/bmw26213605-cmd/bmw26213605-cmd.github.io/pages --input - <<'JSON'
# {"source":{"branch":"main","path":"/"}}
# JSON
# 확인: curl -s https://bmw26213605-cmd.github.io/app-ads.txt

# 3) 업로드 키: 비공개 저장소에서 워크플로 실행 → 아티팩트 다운로드
gh repo create bmw26213605-cmd/neo-joseon-signing --private
#    (make-keystore.yml 을 .github/workflows/ 에 올린 뒤)
gh workflow run make-keystore.yml -R bmw26213605-cmd/neo-joseon-signing \
  -f password='********' -f alias=upload -f owner='Juhan Noh' -f org=Nobrake
gh run watch -R bmw26213605-cmd/neo-joseon-signing
gh run download -R bmw26213605-cmd/neo-joseon-signing -n upload-keystore-b64

# 4) 시크릿 4개 등록 (stdin 으로 값 전달 — 명령 기록에 남지 않게)
gh secret set KEYSTORE_BASE64 -R bmw26213605-cmd/neo-joseon-commander < upload-keystore.jks.base64
gh secret set KEYSTORE_PASSWORD -R bmw26213605-cmd/neo-joseon-commander --body '********'
gh secret set KEY_ALIAS -R bmw26213605-cmd/neo-joseon-commander --body 'upload'
gh secret set KEY_PASSWORD -R bmw26213605-cmd/neo-joseon-commander --body '********'

# 5) 빌드 실행 & AAB 받기
gh workflow run build-aab.yml -R bmw26213605-cmd/neo-joseon-commander -f version_code=1 -f version_name=5.1.0
gh run watch -R bmw26213605-cmd/neo-joseon-commander
gh run download -R bmw26213605-cmd/neo-joseon-commander -n neo-joseon-release-aab
```

---

*키트 생성: 2026-12-29 · 기준 v5.1 (`ppmo_n72ITQGVFQk7EfFGBgfbhApi7EcOjKhHi_9zmV0`) · AdMob 연결: @capacitor-community/admob 6.2.0 (App ID `ca-app-pub-8813440841888312~4865566717` · Rewarded `ca-app-pub-8813440841888312/7595195505`) · 문의: bmw26213605@gmail.com*
