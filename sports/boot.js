// boot.js — the FoxSports pages on weak school Wi-Fi (2026-12-02, Prompt Queue perf audit: "on some student devices the first load
// gets stuck at about 5%"). The bar starts at 5% and, before this file, only moved once the game's code had arrived (Penalties: only at
// the very end), and one dropped request on a flaky network left the page there for good. Loaded first, as a plain script in <head>:
//  · fetch() of this site's files (the 3D models, JSON) is tried again when it fails or stalls (no answer for 20 s, no bytes for 15 s),
//    up to 4 tries, so one dropped connection no longer stops the game;
//  · the loading bar moves with the bytes that really arrive (the game's own steps still win when they are further on), with the
//    megabytes under it, so a slow load looks slow, not stuck;
//  · a watchdog: a game file that fails to arrive (a script error) or a load where nothing happens for 45 s (network idle, phone idle)
//    reloads the page by itself (at most twice in 10 minutes; what already arrived comes from the browser cache), then shows TRY AGAIN.
// Pages: <script src="/sports/boot.js?v=1" data-mb="…"></script> first in <head>; data-mb = the megabytes the page usually downloads
// before it can be played (the snow engine's page: the table below by ?sport=).
(function () {
  'use strict';
  if (window.FUGIO_NET) return;
  var NET = window.FUGIO_NET = { bytes: 0, files: 0, inflight: 0, retries: 0, failed: [], last: Date.now() };
  var me = document.currentScript;
  var Q = new URLSearchParams(location.search);
  var MB = { halfpipe: 6.4, skijump: 1.8, paddling: 5.4, mtb: 8, canyon: 4.5, jetski: 4.5, aqua: 5.2, bmx: 5.2, climb: 6.7, darts: 4.5, slalom: 2, sled: 2, biathlon: 2 };   // (measured 2026-12-02, compressed MB before playable)
  var expected = 1048576 * (+(me && me.dataset.mb) || MB[Q.get('bike') === '1' ? 'mtb' : Q.get('sport')] || 6);
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var same = function (u) { try { var x = new URL(u, location.href); return x.origin === location.origin && /^https?:$/.test(x.protocol); } catch (e) { return false; } };   // (this site only; not blob: or data: pictures)

  // ---------- fetch with retry ----------
  var F = window.fetch && window.fetch.bind(window);
  var HEAD_MS = 20000, STALL_MS = 15000, TRIES = 4;
  function attempt(input, init, outer) {
    var ac = new AbortController(), timer = 0, stalled = false;
    var stop = function () { ac.abort(); };
    var arm = function (ms) { clearTimeout(timer); timer = setTimeout(function () { stalled = true; ac.abort(); }, ms); };
    if (outer) { if (outer.aborted) ac.abort(); else outer.addEventListener('abort', stop); }
    var opts = {}; if (init) for (var k in init) opts[k] = init[k]; opts.signal = ac.signal;
    arm(HEAD_MS);
    return F(input instanceof Request ? input.clone() : input, opts).then(function (res) {
      if (!res.ok || !res.body || !res.body.getReader) { clearTimeout(timer); return res; }
      var reader = res.body.getReader(), parts = [], n = 0;
      arm(STALL_MS);
      var pump = function () {
        return reader.read().then(function (r) {
          if (r.done) return;
          parts.push(r.value); n += r.value.byteLength; NET.bytes += r.value.byteLength; NET.last = Date.now(); arm(STALL_MS);
          return pump();
        });
      };
      return pump().then(function () {
        clearTimeout(timer);
        var buf = new Uint8Array(n), o = 0; for (var i = 0; i < parts.length; i++) { buf.set(parts[i], o); o += parts[i].byteLength; }
        var h = new Headers(); var ct = res.headers.get('content-type'); if (ct) h.set('content-type', ct); h.set('content-length', String(n));
        NET.files++;
        return new Response(buf, { status: res.status, statusText: res.statusText, headers: h });
      }, function (e) { NET.bytes -= n; throw e; });
    }).catch(function (e) { clearTimeout(timer); if (stalled) { var s = new Error('stalled'); s.name = 'StallError'; throw s; } throw e; })
      .finally(function () { if (outer) outer.removeEventListener('abort', stop); });
  }
  if (F && window.AbortController && window.ReadableStream && window.Promise && Promise.prototype.finally) {
    window.fetch = function (input, init) {
      var url = typeof input === 'string' ? input : (input && input.url) || String(input);
      var method = String((init && init.method) || (input && input.method) || 'GET').toUpperCase();
      if (method !== 'GET' || !same(url)) return F(input, init);
      var outer = (init && init.signal) || (input instanceof Request ? input.signal : null);
      NET.inflight++;
      var i = 0, err = null;
      var go = function () {
        return attempt(input, init, outer).then(function (res) {
          if (res.status >= 500 && i < TRIES - 1) throw new Error('HTTP ' + res.status);
          return res;
        }).catch(function (e) {
          if ((outer && outer.aborted) || ++i >= TRIES) { if (!(outer && outer.aborted)) NET.failed.push(url); throw e; }
          err = e; NET.retries++; NET.last = Date.now();
          return sleep(700 * i).then(go);
        });
      };
      return go().finally(function () { NET.inflight--; });
    };
  }

  // ---------- phones: a model's pictures at most 1024 px on the GPU ----------
  // A 2048 px picture takes 21 MB of graphics memory (with its mipmaps), a 1024 px one 5 MB; on a phone screen these models look the
  // same, and a cheap phone with a dozen 2k pictures runs short of memory and slows down. Only phones (or an Android / Chromebook with ≤ 4 GB) are
  // capped; tablets, computers and whiteboards keep the full pictures. ?tex=full turns the cap off, ?tex=phone forces it (tests).
  var T = Q.get('tex');
  // (low memory counts only on Android and Chromebooks: desktop Brave reports a random deviceMemory for privacy)
  var LOWMEM = navigator.deviceMemory > 0 && navigator.deviceMemory <= 4 && /Android|CrOS/.test(navigator.userAgent);
  // (asked at the first picture, not now: this file runs before the page's viewport tag, when a phone's page is still 980 px wide;
  // a touch screen too: Brave may report a small desktop window as the screen)
  var isPhone = function () { if (NET.phone == null) NET.phone = T === 'phone' || (Math.min(screen.width, screen.height, innerWidth || 1e4, innerHeight || 1e4) < 600 && navigator.maxTouchPoints > 0) || LOWMEM; return NET.phone; };
  NET.phone = null; NET.capped = 0;
  if (T !== 'full' && window.createImageBitmap && window.Blob) {
    var CIB = window.createImageBitmap, CAP = 1024;
    window.createImageBitmap = function (src, o) {
      // only the pictures inside 3D models (three.js decodes them from a Blob with createImageBitmap(blob, options)), only on phones
      if (!(src instanceof Blob) || arguments.length > 2 || (o && (o.resizeWidth || o.resizeHeight)) || !isPhone()) return CIB.apply(window, arguments);
      return CIB.call(window, src, o).then(function (bm) {
        if (bm.width <= CAP && bm.height <= CAP) return bm;
        var k = CAP / Math.max(bm.width, bm.height), o2 = {};
        if (o) for (var x in o) if (x !== 'imageOrientation') o2[x] = o[x];   // (the first decode already applied any flip)
        o2.resizeWidth = Math.max(1, Math.round(bm.width * k)); o2.resizeHeight = Math.max(1, Math.round(bm.height * k)); o2.resizeQuality = 'high';
        return CIB.call(window, bm, o2).then(function (small) { if (small.width >= bm.width) { small.close(); return bm; } bm.close(); NET.capped++; return small; }, function () { return bm; });
      });
    };
  }

  // ---------- low-memory phones: at most 1.5 screen pixels per CSS pixel ----------
  // The games draw at devicePixelRatio, capped at 2 (and their governor steps down on slow frames). A phone that says it has 4 GB or
  // less (Android or a Chromebook; iPhones do not say) starts at 1.5: 44 % fewer pixels to fill every frame, and smaller render targets. ?dpr=N forces N.
  var DQ = +Q.get('dpr'), DCAP = DQ > 0 ? DQ : (LOWMEM ? 1.5 : 0);
  if (DCAP) {
    try {
      var dd = Object.getOwnPropertyDescriptor(window, 'devicePixelRatio') || Object.getOwnPropertyDescriptor(Object.getPrototypeOf(window), 'devicePixelRatio');
      if (dd && dd.get && dd.configurable !== false) { Object.defineProperty(window, 'devicePixelRatio', { configurable: true, enumerable: true, get: function () { return Math.min(dd.get.call(window), DCAP); } }); NET.dpr = DCAP; }
    } catch (e) {}
  }

  // ---------- the loading screen: real progress, the watchdog ----------
  var done = function () { var l = document.getElementById('loading'); return !l || l.classList.contains('gone') || l.hidden; };
  var key = 'fugio-boot|' + location.pathname + '|' + (Q.get('sport') || '');
  var recent = function () { try { var now = Date.now(); return JSON.parse(sessionStorage.getItem(key) || '[]').filter(function (t) { return now - t < 600000; }); } catch (e) { return []; } };
  var note = null, retryBtn = null, gave = false;
  function ui() {
    if (note || !document.body) return;
    var l = document.getElementById('loading'); if (!l) return;
    var st = document.createElement('style');
    st.textContent = '.fg-net{position:absolute;left:0;right:0;bottom:max(18px,env(safe-area-inset-bottom));z-index:5;text-align:center;font:800 13px/1.3 Nunito,system-ui,sans-serif;color:rgba(255,255,255,.82);letter-spacing:.3px;text-shadow:0 1px 2px rgba(0,0,0,.35);pointer-events:none}'
      + '.fg-net button{pointer-events:auto;display:block;margin:10px auto 0;padding:12px 26px;border:0;border-radius:99px;background:#fff;color:#1d2b6b;font:900 16px/1 Nunito,system-ui,sans-serif;letter-spacing:.6px;box-shadow:0 6px 16px rgba(0,0,0,.3)}';
    document.head.appendChild(st);
    note = document.createElement('div'); note.className = 'fg-net'; note.setAttribute('aria-live', 'polite'); l.appendChild(note);
  }
  function say(t, button) {
    ui(); if (!note) return;
    note.textContent = t;
    if (button && !retryBtn) { retryBtn = document.createElement('button'); retryBtn.type = 'button'; retryBtn.textContent = 'TRY AGAIN'; retryBtn.onclick = function () { location.reload(); }; }
    if (button) note.appendChild(retryBtn);
  }
  function retry(why) {
    if (done() || gave) return;
    var a = recent();
    if (a.length < 2) {
      gave = true; a.push(Date.now()); try { sessionStorage.setItem(key, JSON.stringify(a)); } catch (e) {}
      say('The Wi-Fi is slow, trying again…'); setTimeout(function () { location.reload(); }, 1500);
    } else { gave = true; say('The Wi-Fi is very slow right now.', true); }
    try { console.warn('[boot] ' + why); } catch (e) {}
  }
  // a game file that does not arrive (a module script, the question bank, the styles) = the page cannot start: try again now
  addEventListener('error', function (e) {
    var t = e.target; if (!t || t === window || done()) return;
    var src = t.src || (t.rel === 'stylesheet' && t.href) || '';
    if ((t.tagName === 'SCRIPT' || t.tagName === 'LINK') && src && same(src)) retry('failed ' + src);
  }, true);
  // the bar: max(the game's own step, the bytes that arrived) — and the megabytes under it
  var bar = null, gameW = 0, ourW = '', bytesDone = 0, seen = 0;
  try { new PerformanceObserver(function (l) { l.getEntries().forEach(function (r) { bytesDone += r.encodedBodySize || 0; /* (the bytes that came over the network: compressed, every finished file) */ }); seen++; NET.last = Date.now(); }).observe({ type: 'resource', buffered: true }); } catch (e) {}
  var lastSig = '', lastChange = Date.now(), lastTick = Date.now(), busy = 0;
  var tick = setInterval(function () {
    var now = Date.now(); busy = busy * 0.97 + Math.max(0, now - lastTick - 500); lastTick = now;   // (a phone busy building the world is not a stall)
    if (done()) { clearInterval(tick); if (note) note.remove(); try { sessionStorage.removeItem(key); } catch (e) {} return; }
    if (!bar) { bar = document.getElementById('loadBar') || document.getElementById('loadFill'); if (bar) new MutationObserver(function () { var w = bar.style.width; if (w && w !== ourW) gameW = parseFloat(w) || 0; }).observe(bar, { attributes: true, attributeFilter: ['style'] }); }
    var got = bytesDone;   // (NET.bytes: the decoded bytes of fetches still arriving: only a sign of life for the watchdog)
    if (bar && gameW < 100) { var est = Math.min(92, 4 + 88 * got / expected); var w = Math.max(gameW, est); var cur = parseFloat(bar.style.width) || 0; if (w > cur + 0.4) { ourW = w.toFixed(1) + '%'; bar.style.width = ourW; } }
    if (!gave && got > 65536) say((NET.retries ? 'Weak Wi-Fi, still loading · ' : 'Loading · ') + (got / 1048576).toFixed(1) + ' MB');
    var txt = document.getElementById('loadTxt') || document.getElementById('loadText');
    var sig = [seen, NET.bytes, NET.retries, gameW, txt && txt.textContent].join('|');
    if (sig !== lastSig) { lastSig = sig; lastChange = now; busy = 0; }
    if (txt && /webgl|3d graphics/i.test(txt.textContent)) { clearInterval(tick); if (note) note.remove(); return; }   // (a device without 3D graphics: the game's own message stays; reloading would not help)
    if (txt && /could not load/i.test(txt.textContent) && now - lastChange > 4000) retry('could not load');
    else if (now - lastChange > 45000 && busy < 4000 && !document.hidden) retry('nothing happened for 45 s');
    if (document.hidden) lastChange = now;   // (a phone in a pocket: the browser pauses the page)
  }, 500);
})();
