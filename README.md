# 네오 조선 야전사령관 — Android 출시 저장소

Google Play 출시용 **PC 없는 빌드 키트**입니다. 패키지 ID `com.nobrake.neojoseon` · Capacitor 6 (Node 20 · JDK 17 · Android SDK 34).

- 🚀 **시작하기 → [`README_PC_FREE.md`](README_PC_FREE.md)** (5분 셋업: 저장소 → Pages → 업로드 키 → 시크릿 4개 → AAB 빌드 → Play Console)
- 🔒 개인정보처리방침 (GitHub Pages): <https://bmw26213605-cmd.github.io/neo-joseon-commander/privacy-policy/> — 원본 [`privacy-policy/index.html`](privacy-policy/index.html)
- 🏪 스토어 문구·설문 초안: [`store-assets/listing_ko.md`](store-assets/listing_ko.md)
- 🎨 스토어 이미지: `store-assets/icon_512.png` · `store-assets/feature_graphic_1024x500.png` · `store-assets/screenshots/`
- ⚙️ 자동 빌드: [`.github/workflows/build-aab.yml`](.github/workflows/build-aab.yml) (main push / 수동 실행)
- 🔑 업로드 키 생성(비공개 저장소 전용): [`.github/workflows/make-keystore.yml`](.github/workflows/make-keystore.yml)

> 이 저장소는 **Public** 이어야 GitHub Pages가 무료로 동작합니다. 키스토어 생성은 반드시 비공개 저장소 `neo-joseon-signing`에서 하고, `*.jks` / `*.base64` 는 절대 커밋하지 마세요.
