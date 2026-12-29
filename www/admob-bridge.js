/* =====================================================================
   네오 조선 야전사령관 — Google AdMob 보상형 광고 브리지 (Capacitor 6 Android)
   ---------------------------------------------------------------------
   · AdMob App ID     : ca-app-pub-8813440841888312~4865566717
     → AndroidManifest.xml 의 <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID">
       (scripts/patch_android.py 가 빌드 때 자동 주입)
   · Rewarded Ad Unit : ca-app-pub-8813440841888312/7595195505
   · Native plugin    : @capacitor-community/admob 6.2.0
     (Capacitor 6.2.x · compileSdk 34 · JDK 17 · play-services-ads 23.0.0)
   · Android WebView 안에서는 Capacitor Android 가 페이지마다 자동 주입하는
     window.Capacitor.Plugins.AdMob 래퍼(initialize / prepareRewardVideoAd /
     showRewardVideoAd / addListener)를 그대로 사용합니다. (별도 JS 번들 불필요)
   · 보상은 AdMob 의 보상 획득 이벤트 'onRewardedVideoAdReward'
     (= RewardAdPluginEvents.Rewarded)가 도착했을 때에만 1회 지급됩니다.
     광고를 끝까지 보지 않고 닫으면 'dismissed' → 보상 없음.
   · 일반 브라우저(웹 미리보기)에서는 isNative() === false →
     게임은 기존 3초 시뮬레이션을 그대로 사용합니다.
   · 개발용 테스트 광고: window.NJC_ADMOB_TESTING = true 또는 주소 뒤에
     ?admob_testing=1 / #admob_testing=1 → isTesting:true 로 요청해
     Google 공식 샘플 보상형 광고 단위(ca-app-pub-3940256099942544/5224354917)를
     불러옵니다.  출시 기본값은 false = 실제 광고 단위.
   ===================================================================== */
(function (w) {
  'use strict';

  var APP_ID = 'ca-app-pub-8813440841888312~4865566717';
  var REWARDED_AD_UNIT_ID = 'ca-app-pub-8813440841888312/7595195505';

  /* RewardAdPluginEvents (@capacitor-community/admob 6.2.0) 의 네이티브 이벤트 이름과 동일 */
  var EV = {
    Loaded: 'onRewardedVideoAdLoaded',
    FailedToLoad: 'onRewardedVideoAdFailedToLoad',
    Showed: 'onRewardedVideoAdShowed',
    FailedToShow: 'onRewardedVideoAdFailedToShow',
    Dismissed: 'onRewardedVideoAdDismissed',
    Rewarded: 'onRewardedVideoAdReward'
  };

  var LOAD_TIMEOUT_MS = 12000;   /* prepareRewardVideoAd 응답이 없으면 실패 처리 */
  var CLOSE_GRACE_MS = 5000;     /* 보상 지급 후 Dismissed 가 늦게 올 때 세션 정리 */

  var initPromise = null;
  var listenersBound = false;
  var session = null;            /* 진행 중인 광고 1건 (중복 요청 + 중복 지급 방지) */
  var lastError = null;

  function log(msg, err) {
    try { if (w.console && w.console.log) w.console.log('[NJCAdMob] ' + msg + (err ? ' ' : ''), err || ''); } catch (e) {}
  }

  function errText(err) {
    if (!err) return 'unknown error';
    if (typeof err === 'string') return err;
    if (err.message) return String(err.message);
    if (err.errorMessage) return String(err.errorMessage);
    if (typeof err.code !== 'undefined') return 'error code ' + err.code;
    return 'error';
  }

  /* Capacitor Android 이 주입한 네이티브 플러그인 래퍼 (네이티브 앱에서만 존재) */
  function getAdMob() {
    try {
      var c = w.Capacitor;
      if (c && typeof c.isNativePlatform === 'function' && c.isNativePlatform() === true &&
          c.Plugins && c.Plugins.AdMob &&
          typeof c.Plugins.AdMob.prepareRewardVideoAd === 'function' &&
          typeof c.Plugins.AdMob.showRewardVideoAd === 'function') {
        return c.Plugins.AdMob;
      }
    } catch (e) {}
    return null;
  }

  function isNative() { return !!getAdMob(); }

  function isTesting() {
    if (w.NJC_ADMOB_TESTING === true) return true;
    try {
      var loc = w.location || {};
      var hay = String(loc.search || '') + '&' + String(loc.hash || '');
      return /(?:[?&#]|^)admob_testing=1(?:&|$)/.test(hay);
    } catch (e) {}
    return false;
  }

  function on(p, eventName, fn) {
    try {
      var h = p.addListener(eventName, fn);
      if (h && typeof h.then === 'function') { h.then(function () {}, function () {}); }
    } catch (e) {
      log('addListener failed: ' + eventName, e);
    }
  }

  function bindListeners(p) {
    if (listenersBound) return;
    listenersBound = true;

    /* ⭐ 보상은 이 이벤트가 왔을 때에만 지급된다 */
    on(p, EV.Rewarded, function (reward) {
      var s = session;
      if (!s || s.settled) return;
      s.rewarded = true;
      settle(s, 'rewarded', reward || null);
    });

    /* 광고 화면이 닫힘 — Rewarded 없이 닫혔으면 보상 없음 */
    on(p, EV.Dismissed, function () {
      var s = session;
      if (!s) return;
      if (!s.settled) settle(s, s.rewarded ? 'rewarded' : 'dismissed', null);
      if (s.closeTimer) { clearTimeout(s.closeTimer); s.closeTimer = null; }
      if (session === s) session = null;
    });

    on(p, EV.FailedToLoad, function (err) {
      var s = session;
      if (!s || s.settled) return;
      lastError = errText(err);
      settle(s, 'failed', lastError);
    });

    on(p, EV.FailedToShow, function (err) {
      var s = session;
      if (!s || s.settled) return;
      lastError = errText(err);
      settle(s, 'failed_show', lastError);
    });

    on(p, EV.Showed, function () {
      if (session) session.phase = 'showing';
    });

    on(p, EV.Loaded, function () {
      /* prepareRewardVideoAd 프로미스가 이미 resolve 되지만, 이벤트만 먼저 오는 경우를 대비 */
      if (session && session.phase === 'loading') {
        session.phase = 'loaded';
        if (session.timer) { clearTimeout(session.timer); session.timer = null; }
      }
    });
  }

  function settle(s, result, detail) {
    if (!s || s.settled) return;
    s.settled = true;
    s.result = result;
    if (s.timer) { clearTimeout(s.timer); s.timer = null; }
    try {
      s.onDone({ result: result, detail: detail || null, kind: s.kind });
    } catch (e) {
      log('onDone threw', e);
    }
    if (result === 'rewarded') {
      /* 광고 화면이 실제로 닫히는 Dismissed 까지 세션을 유지 → 중복 요청·중복 지급 방지 */
      if (!s.closeTimer) {
        s.closeTimer = setTimeout(function () {
          s.closeTimer = null;
          if (session === s) session = null;
        }, CLOSE_GRACE_MS);
      }
    } else if (session === s) {
      session = null;
    }
  }

  /* 앱 시작 시 1회 초기화 (AdMob SDK + 이벤트 리스너) */
  function init() {
    var p = getAdMob();
    if (!p) return Promise.resolve(false);
    if (!initPromise) {
      initPromise = Promise.resolve()
        .then(function () {
          bindListeners(p);
          return p.initialize({ initializeForTesting: isTesting() });
        })
        .then(function () {
          log('initialized (isTesting=' + isTesting() + ')');
          return true;
        })
        .catch(function (err) {
          lastError = errText(err);
          log('initialize failed', err);
          initPromise = null;   /* 다음 요청 때 다시 시도 */
          return false;
        });
    }
    return initPromise;
  }

  /*
   * 보상형 광고 1회 재생.
   *   onDone({ result, detail, kind }) 이 정확히 1번 호출된다.
   *   result: 'rewarded' | 'dismissed' | 'failed' | 'failed_show' | 'timeout' | 'busy' | 'unavailable'
   * 반환값: 네이티브 앱이면 true(비동기 진행), 일반 브라우저면 false(호출자는 시뮬레이션 유지).
   */
  function showRewarded(kind, onDone) {
    var p = getAdMob();
    if (!p) {
      if (typeof onDone === 'function') onDone({ result: 'unavailable', detail: null, kind: kind || '' });
      return false;
    }
    if (typeof onDone !== 'function') onDone = function () {};
    if (session) { onDone({ result: 'busy', detail: null, kind: kind || '' }); return true; }

    var s = {
      kind: kind || '',
      onDone: onDone,
      phase: 'init',
      rewarded: false,
      settled: false,
      result: null,
      timer: null,
      closeTimer: null
    };
    session = s;
    lastError = null;

    s.timer = setTimeout(function () {
      if (!s.settled) settle(s, 'timeout', 'ad load timed out after ' + LOAD_TIMEOUT_MS + 'ms');
    }, LOAD_TIMEOUT_MS);

    init().then(function (ready) {
      if (s.settled) return null;
      if (!ready) { settle(s, 'failed', lastError || 'initialize failed'); return null; }
      s.phase = 'loading';
      return Promise.resolve()
        .then(function () {
          return p.prepareRewardVideoAd({ adId: REWARDED_AD_UNIT_ID, isTesting: isTesting() });
        })
        .then(function () {
          if (s.settled) return null;
          if (s.phase === 'loading') {
            s.phase = 'loaded';
            if (s.timer) { clearTimeout(s.timer); s.timer = null; }
          }
          s.phase = 'showing';
          return Promise.resolve(p.showRewardVideoAd()).then(function (item) {
            /* 네이티브 OnUserEarnedRewardListener 에서만 resolve 됨 —
               Rewarded 이벤트가 어떤 이유로 누락된 경우의 안전망 (같은 순간에 발생) */
            if (!s.settled && !s.rewarded) {
              s.rewarded = true;
              settle(s, 'rewarded', item || null);
            }
          });
        })
        .catch(function (err) {
          lastError = errText(err);
          settle(s, s.phase === 'showing' ? 'failed_show' : 'failed', lastError);
        });
    }).catch(function (err) {
      lastError = errText(err);
      settle(s, 'failed', lastError);
    });

    return true;
  }

  w.NJCAdMob = {
    APP_ID: APP_ID,
    REWARDED_AD_UNIT_ID: REWARDED_AD_UNIT_ID,
    EVENTS: EV,
    isNative: isNative,
    isTesting: isTesting,
    init: init,
    showRewarded: showRewarded,
    isBusy: function () { return !!session; },
    lastError: function () { return lastError; }
  };

  if (isNative()) {
    init();
  } else if (w.addEventListener) {
    /* Capacitor 주입이 늦는 환경을 대비한 1회 재확인 */
    w.addEventListener('DOMContentLoaded', function () { if (isNative()) init(); }, { once: true });
  }
})(window);
