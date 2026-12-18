// Emre Ships sayfası: ölçüm, mağaza bağlantıları (kampanya izleme), gameplay videosu.
// Çerez ve yerel depolama YOK (dil seçimi hariç, kullanıcı düğmeye basınca). Ziyaretçi kimliği her sayfa açılışında bellekte üretilir.
// Ölçüm PostHog'a (oyunla aynı proje, AB sunucusu) doğrudan HTTP ile gider; DNT / Global Privacy Control açıksa hiçbir şey gönderilmez.
// Oyun ekleme / bağlantı ayarı: _src/emreships/config.json (README.md'ye bak). Bu dosya oyundan bağımsızdır.
(function () {
  'use strict';
  var cfgEl = document.getElementById('ep-config');
  if (!cfgEl) return;
  var CFG = JSON.parse(cfgEl.textContent);
  var html = document.documentElement;
  var ua = navigator.userAgent || '';
  var q = {};
  location.search.replace(/^\?/, '').split('&').forEach(function (p) {
    if (!p) return;
    var i = p.indexOf('=');
    try { q[decodeURIComponent(i < 0 ? p : p.slice(0, i)).toLowerCase()] = i < 0 ? '' : decodeURIComponent(p.slice(i + 1).replace(/\+/g, ' ')); } catch (e) {}
  });

  // ---- cihaz bilgisi ----
  function detectOS() {
    if (/Android/i.test(ua)) return 'Android';
    if (/iPhone|iPod|iPad/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return 'iOS';
    if (/Windows/i.test(ua)) return 'Windows';
    if (/Mac OS X|Macintosh/i.test(ua)) return 'macOS';
    if (/CrOS/i.test(ua)) return 'ChromeOS';
    if (/Linux/i.test(ua)) return 'Linux';
    return 'Other';
  }
  function detectDevice() {
    if (/iPad|Tablet/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) || (/Android/i.test(ua) && !/Mobile/i.test(ua))) return 'tablet';
    if (/Mobi|iPhone|iPod|Android/i.test(ua)) return 'mobile';
    return 'desktop';
  }
  function detectInApp() {
    if (/musical_ly|BytedanceWebview|TikTok|trill_|aweme/i.test(ua)) return 'tiktok';
    if (/Instagram/i.test(ua)) return 'instagram';
    if (/FBAN|FBAV|FB_IAB/i.test(ua)) return 'facebook';
    if (/Twitter|TwitterAndroid/i.test(ua)) return 'x';
    if (/Snapchat/i.test(ua)) return 'snapchat';
    return '';
  }
  function refHost() {
    try { return document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, '') : ''; } catch (e) { return ''; }
  }
  function refSource(h) {
    if (!h) return '';
    if (/(^|\.)tiktok\.com$/.test(h)) return 'tiktok';
    if (/(^|\.)instagram\.com$/.test(h)) return 'instagram';
    if (h === 't.co' || /(^|\.)(x|twitter)\.com$/.test(h)) return 'x';
    return h;
  }
  var OS = detectOS(), DEVICE = detectDevice(), INAPP = detectInApp(), RH = refHost();
  var SOURCE = (q.utm_source || '').toLowerCase() || INAPP || refSource(RH) || 'direct';
  html.setAttribute('data-os', OS === 'iOS' ? 'ios' : OS === 'Android' ? 'android' : 'other');

  var base = {
    page: 'emreships',
    traffic_source: SOURCE,
    utm_source: q.utm_source || null,
    utm_medium: q.utm_medium || null,
    utm_campaign: q.utm_campaign || null,
    utm_content: q.utm_content || null,
    device_type: DEVICE,
    operating_system: OS,
    referrer: document.referrer ? document.referrer.split('?')[0].split('#')[0] : '',
    in_app_browser: INAPP || null,
    language: html.lang
  };

  // ---- gönderim ----
  var A = CFG.analytics || {};
  var host = location.hostname;
  var optedOut = navigator.doNotTrack === '1' || window.doNotTrack === '1' || navigator.globalPrivacyControl === true;
  var live = A.enabled && !optedOut && (A.allowed_hosts || []).indexOf(host) > -1 && !q.ph_off;
  var debug = !!q.ph_debug || host === 'localhost' || host === '127.0.0.1';
  window.__emreshipsEvents = [];

  function uuid7() {
    var t = Date.now(), b = new Uint8Array(16), i;
    if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(b); else for (i = 0; i < 16; i++) b[i] = Math.random() * 256;
    for (i = 5; i >= 0; i--) { b[i] = t & 255; t = Math.floor(t / 256); }
    b[6] = (b[6] & 15) | 112; b[8] = (b[8] & 63) | 128;
    var h = []; for (i = 0; i < 16; i++) h.push((b[i] + 256).toString(16).slice(1));
    return h.slice(0, 4).join('') + '-' + h.slice(4, 6).join('') + '-' + h.slice(6, 8).join('') + '-' + h.slice(8, 10).join('') + '-' + h.slice(10).join('');
  }
  var DISTINCT = uuid7(), SESSION = uuid7();

  function track(event, extra) {
    var props = {}, k;
    for (k in base) props[k] = base[k];
    if (extra) for (k in extra) props[k] = extra[k];
    props.$lib = 'emreships-web';
    props.$current_url = location.href.split('#')[0];
    props.$host = host;
    props.$pathname = location.pathname;
    props.$session_id = SESSION;
    props.$process_person_profile = false; // kişi profili yok, olay anonim
    var body = JSON.stringify({ api_key: A.posthog_key, event: event, distinct_id: DISTINCT, properties: props, timestamp: new Date().toISOString() });
    window.__emreshipsEvents.push({ event: event, properties: props, sent: live });
    if (debug && window.console) console.log('[emreships]', event, props, live ? '(sent)' : '(not sent)');
    if (!live) return;
    var url = A.posthog_host + '/i/v0/e/';
    try {
      fetch(url, { method: 'POST', body: body, keepalive: true, headers: { 'Content-Type': 'text/plain' }, mode: 'cors', credentials: 'omit' }).catch(function () {});
    } catch (e) {
      try { navigator.sendBeacon(url, body); } catch (e2) {}
    }
  }

  // ---- mağaza bağlantıları: kampanya izleme parametreleri ----
  var GAMES = {}; (CFG.games || []).forEach(function (g) { GAMES[g.id] = g; });
  function appendQuery(u, pairs) {
    return u + (u.indexOf('?') > -1 ? '&' : '?') + pairs;
  }
  document.querySelectorAll('a[data-store="app_store"]').forEach(function (a) {
    var g = GAMES[a.getAttribute('data-game-id')]; if (!g) return;
    var ios = g.ios || {};
    if (!ios.provider_token) return; // pt olmadan App Store Connect kampanyası sayılmaz
    var map = ios.campaign_tokens || {};
    var ct = map[SOURCE] || map['default'];
    if (!ct) return;
    a.href = appendQuery(ios.url, 'pt=' + encodeURIComponent(ios.provider_token) + '&ct=' + encodeURIComponent(ct) + '&mt=8');
    a.setAttribute('data-campaign', ct);
  });
  document.querySelectorAll('a[data-store="google_play"]').forEach(function (a) {
    var g = GAMES[a.getAttribute('data-game-id')]; if (!g) return;
    var ref = 'utm_source=' + encodeURIComponent(base.utm_source || SOURCE) + '&utm_medium=' + encodeURIComponent(base.utm_medium || 'emreships') + '&utm_campaign=' + encodeURIComponent(base.utm_campaign || g.id) + (base.utm_content ? '&utm_content=' + encodeURIComponent(base.utm_content) : '');
    a.href = appendQuery(a.getAttribute('href'), 'referrer=' + encodeURIComponent(ref));
  });

  // ---- tıklamalar (sayfa değişse de gider: keepalive) ----
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[data-track]') : null;
    if (!a) return;
    var p = { game_name: a.getAttribute('data-game') || null };
    ['platform', 'step', 'social', 'campaign', 'placement'].forEach(function (k) {
      var v = a.getAttribute('data-' + k); if (v) p[k] = v;
    });
    p.link_url = a.href.split('?')[0];
    track(a.getAttribute('data-track'), p);
  }, true);

  // ---- dil bağlantısı: UTM'ler korunur, tercih yalnız düğmeye basınca saklanır ----
  document.querySelectorAll('a.lang').forEach(function (a) {
    if (location.search) a.href = a.href.split('?')[0] + location.search;
    a.addEventListener('click', function () { try { localStorage.setItem('lang', a.getAttribute('data-set-lang')); } catch (e) {} });
  });

  // ---- gameplay videosu ----
  var v = document.querySelector('video[data-hero]');
  if (v) {
    var gname = v.getAttribute('data-game');
    var playBtn = document.querySelector('.play');
    var started = false, done = false, userStart = false, wantPlay = true;
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var saver = navigator.connection && navigator.connection.saveData;
    function showPlay() { if (playBtn) playBtn.hidden = false; }
    function hidePlay() { if (playBtn) playBtn.hidden = true; }
    function tryPlay() {
      var p; try { p = v.play(); } catch (e) { showPlay(); return; }
      if (p && p.then) p.then(hidePlay, showPlay);
    }
    v.addEventListener('playing', function () {
      hidePlay();
      if (!started) { started = true; track('game_video_play', { game_name: gname, autoplay: !userStart }); }
    });
    v.addEventListener('timeupdate', function () {
      if (!done && v.duration && v.currentTime >= v.duration - 0.5) { done = true; track('game_video_complete', { game_name: gname }); }
    });
    v.addEventListener('error', function () { hidePlay(); });
    if (playBtn) playBtn.addEventListener('click', function () { userStart = true; v.preload = 'auto'; tryPlay(); });
    function boot() {
      if (reduce || saver) { showPlay(); return; }
      v.preload = 'auto'; v.load(); tryPlay();
    }
    if (document.readyState === 'complete') boot(); else window.addEventListener('load', boot);
    // ekran dışındayken durdur (pil, veri)
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (en) {
          if (!started) return;
          if (en.isIntersecting) { if (wantPlay && v.paused) tryPlay(); } else if (!v.paused) v.pause();
        });
      }, { threshold: 0.25 }).observe(v);
    }
    document.addEventListener('visibilitychange', function () { if (document.hidden) v.pause(); else if (started && wantPlay) tryPlay(); });
  }

  track('emreships_page_view', { game_name: CFG.featured_game || null });
})();
