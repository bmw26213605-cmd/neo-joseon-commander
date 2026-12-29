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
├── package.json                    ← Capacitor 6 (core/android/cli 6.2.x), Node 20 · JDK 17
├── capacitor.config.json           ← appId com.nobrake.neojoseon · appName 네오 조선 야전사령관 · webDir www
├── .gitignore                      ← android/, node_modules/, *.jks 등 제외 (키스토어 커밋 금지)
├── www/
│   ├── index.html                  ← mini-apps/neo-joseon-commander/index.html 그대로 복사본 (v5.1, sha256 동일)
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
│   ├── check_www.py                ← www 번들 무결성 검사 (참조 에셋 누락·외부 URL 여부)
│   ├── prepare_android.sh          ← android-res 복사 + Gradle 패치 실행
│   └── patch_android.py            ← 서명 설정 주입 · versionCode/versionName · 세로 고정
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
| 폰에 디버그 APK 설치가 안 됨 | 파일 관리자에서 “출처를 알 수 없는 앱 설치” 허용 후 설치 |

---

## 🔁 업데이트하는 방법 (다음 버전)

1. 게임 원본 `mini-apps/neo-joseon-commander/index.html` (+ 필요 시 `.webp`)을 이 저장소의 **`www/`** 로 덮어쓰기 (commit)
2. `Actions → Build Android AAB → Run workflow` 에서 `version_code` 를 이전 +1, `version_name` 을 새 버전(예: `5.2.0`)으로 실행
3. 새 `app-release.aab` 를 Play Console 새 버전으로 업로드 → 검토 요청

> `android/` 폴더는 저장소에 커밋하지 않습니다. 워크플로가 매 실행마다 `npx cap add android`로 새로 만들고 `scripts/prepare_android.sh`로 아이콘·서명·버전을 주입합니다(멱등).

---

## ⚠️ 꼭 알아 둘 점 — AdMob 광고 연결 상태

- 이 키트의 `www/index.html`은 **v5.1 원본 그대로**입니다. 현재 광고 화면(보상형 버프 6종·오프라인 2배·랭킹전 도전권)은 **3초 시뮬레이션**이며 **Google AdMob SDK 호출은 아직 들어 있지 않습니다.**
- `privacy-policy/index.html` 과 `listing_ko.md` §7(데이터 보안)은 **“1차 출시에 AdMob 보상형 광고가 연결된다”는 전제**로 작성했습니다. 실제 출시 전에 둘 중 하나로 맞추세요.
  1. **AdMob을 연결한다**: AdMob 계정에서 앱 ID·보상형 광고 단위 ID 발급 → `@capacitor-community/admob` 플러그인 추가 + `AndroidManifest.xml`에 AdMob 앱 ID 메타데이터 + `game.js`의 `startAd(kind)`/`finishAd(kind)`를 `AdMob.showRewardVideoAd()` 보상 콜백으로 교체 → 새 커밋 빌드. (UMP 동의 폼도 AdMob 콘솔에서 설정)
  2. **AdMob 없이 먼저 출시한다**: 플레이 ‘광고 포함’ = **아니요**, 데이터 보안 = **수집 데이터 없음** (§7-3)으로 제출하고, 방침 제4조도 광고 미포함으로 한 줄 수정. (광고가 없으면 `INTERNET` 권한도 사실상 불필요)
- 인앱 결제(광고 제거 패스)는 아직 실제 결제 연동이 없으므로 ‘인앱 결제 없음’으로 제출합니다.

---

## 🤖 (참고) 메인 에이전트/CLI용 `gh` 명령 요약

```bash
# 1) 공개 저장소 생성 + 키트 push
gh repo create bmw26213605-cmd/neo-joseon-commander --public --source . --remote origin --push

# 2) Pages 켜기 (main / 루트)
gh api -X POST repos/bmw26213605-cmd/neo-joseon-commander/pages --input - <<'JSON'
{"source":{"branch":"main","path":"/"}}
JSON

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

*키트 생성: 2026-12-29 · 기준 v5.1 (`ppmo_n72ITQGVFQk7EfFGBgfbhApi7EcOjKhHi_9zmV0`) · 문의: bmw26213605@gmail.com*
