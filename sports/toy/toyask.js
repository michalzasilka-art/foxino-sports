// FOXINO SPORTS · toy kit: the question panel and the three answer cards (22 Dec 2026, C3; Michal: "make a question every jump and find a way to
// make the answers and the question good visible before the jump so the student has time to pick the right side").
// One cream panel with the sentence, three big cards that never move: left, middle, right. Every lane has a shape AND a colour, the same everywhere:
//   0 left = magenta triangle · 1 middle = gold circle · 2 right = royal blue square     (COLORS, SHAPES, laneShape, makeSign for the 3D world)
//   3 = turquoise star, only with four answers: ask({ how: 'tap', n: 4 }). Penalties: the four corners of the goal. Upright the cards then sit two by two,
//   0 top left, 1 top right, 2 bottom left, 3 bottom right, on a phone on its side and on a big screen in one row (grid: true | false in ask() to decide yourself). In grey
//   the four differ too: 18, 26, 46 and 63 percent bright, and no two outlines are alike
// The calls are fastask.js's (ask, ready, left, pass, update, botPick, openFor, cancel, reset, open, closedAt, log, q, COLORS), so a game swaps the import:
//   import { makeFastAsk } from '../toy/toyask.js?v=3';
//   const FA = makeFastAsk(E, { total: 16, burst: 'drops', onPick: (k) => steerTo(k) });
//   FA.ask({ how: 'steer', tag: 'JUMP 3 / 16', left: () => 1 .. 0 }).then((r) => …);     // r: { ok, k, q, secs, grade, timedOut, again }
// Two ways to answer:
//   how: 'steer'  he rides through one of three lanes. FA.lane(k) every frame says where he is heading: that card turns full colour, grows, and Foxino
//                 stands under it (FA.lane(k, x) with x = 0 .. 2, his exact place between the lanes, lets Foxino slide along). Tapping a card or the
//                 keys 1 2 3 call onPick(k): the game steers him there. At the lift-off FA.tuck() shrinks the cards away; FA.pass(k) is the answer.
//   how: 'tap'    the cards sit in the thumb zone at the bottom; a tap (or the keys 1 2 3) IS the answer.
// ask({ hold: { ok: 450, no: 1000 } }) = how long the result stays, in milliseconds (these two if left out; Darts: longer). FA.foot() = where the question panel ends, in pixels, without its opening movement
// ask({ q }) asks a question the game has made itself (or the friend's phone sent). ask({ slot: 0 | 1 | 2 }) puts the right word in that place (two players: both phones have the same right path); without it the words stay in their order.
// secs, timeout and the bar count real seconds (update(rdt)), also when the world runs in slow motion; closedAt and ready() stay on the engine's clock E.T.
// (fastask's 'ride' means 'steer' here, its 'world' means 'tap'; anchors are not used: the words never float in the world)
// Right: a tick on the card, a burst, gone in 0.45 s. Wrong: a cross on his card and a tick on the right one, with the whole right sentence, for 1 s
// while play goes on; the missed question comes back once. FA.bottom() is the lowest pixel the question covers, for the camera.
import { burst } from '../burst.js?v=2';
import { isMuted } from '/penalty/sound.js';

export const COLORS = ['#E84FB5', '#FFC928', '#2F6BFF', '#19C9BE'], EDGES = ['#A92F86', '#C98A12', '#2347B8', '#0E857F'], SHAPES = ['triangle', 'circle', 'square', 'star'], INK = '#221C46', CREAM = '#FFF3DA';
// the three shapes in a 100 x 100 box, corners as round as a toy's
const PATHS = ['M38 15Q50-3 62 15L95 73Q104 92 84 92L16 92Q-4 92 5 73Z', 'M50 5A45 45 0 1 1 50 95A45 45 0 1 1 50 5Z', 'M27 8H73Q92 8 92 27V73Q92 92 73 92H27Q8 92 8 73V27Q8 8 27 8Z',
  'M46 11.6Q50 3.5 54 11.6L63.2 30.3Q65 33.9 68.9 34.4L89.6 37.4Q98.5 38.7 92.1 45L77.1 59.6Q74.3 62.4 74.9 66.3L78.5 86.9Q80 95.8 72 91.6L53.5 81.9Q50 80 46.5 81.9L28 91.6Q20 95.8 21.5 86.9L25.1 66.3Q25.7 62.4 22.9 59.6L7.9 45Q1.5 38.7 10.4 37.4L31.1 34.4Q35 33.9 36.8 30.3Z'];
export const shapeSVG = (k, o = {}) => `<svg viewBox="-9 -9 118 118" aria-hidden="true"><path d="${PATHS[k]}" fill="${o.fill || COLORS[k]}" stroke="#fff" stroke-width="22" stroke-linejoin="round"/><path d="${PATHS[k]}" fill="${o.fill || COLORS[k]}" stroke="${INK}" stroke-width="11" stroke-linejoin="round"/></svg>`;
const TICK = `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#3db66b" stroke="${INK}" stroke-width="5"/><path d="M13.5 25l7.5 7.5L35 17" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const CROSS = `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#ff6b5e" stroke="${INK}" stroke-width="5"/><path d="M16 16l16 16M32 16L16 32" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>`;

const QS = new URLSearchParams(location.search), BOT = QS.get('bot'), BOTMS = +QS.get('botms') || 1500;
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const hints = (t) => esc(t).replace(/\(([^)]*)\)/g, '<i>($1)</i>');
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), FONT = '"Lilita One", sans-serif';

// a word in at most two lines, as big as it fits a box: { fs, text } (text with a line break where it is best split)
let mc = null; const widthOf = (t, fs) => { if (!mc) mc = document.createElement('canvas').getContext('2d'); mc.font = `400 ${fs}px ${FONT}`; return mc.measureText(t).width + t.length * 0.2; };
export function fitWord(t, w, h, max, min) {
  const cuts = [...t.matchAll(/[ -]/g)].map((m) => m.index + 1).filter((i) => i < t.length);
  for (let fs = max; ; fs -= 0.5) {
    if (fs * 1.06 <= h && widthOf(t, fs) <= w) return { fs, text: t };
    if (cuts.length && fs * 2.08 <= h) { let best = null; for (const i of cuts) { const a = t.slice(0, i).trimEnd(), b = t.slice(i), m = Math.max(widthOf(a, fs), widthOf(b, fs)); if (m <= w && (!best || m < best.m)) best = { m, text: a + '\n' + b }; } if (best) return { fs, text: best.text }; }
    if (fs <= min) {   // (an endless word like "disappointment": up to 14% narrower letters first, then a little smaller, never cut)
      let m = widthOf(t, min), text = t; if (min * 2.08 <= h) for (const i of cuts) { const a = t.slice(0, i).trimEnd(), b = t.slice(i), x = Math.max(widthOf(a, min), widthOf(b, min)); if (x < m) { m = x; text = a + '\n' + b; } }
      const s = Math.min(1, w / m), sx = Math.max(0.86, s); return { fs: min * s / sx, text, sx };
    }
  }
}

// a light tick when another card lights up (a wooden 'tock' of 25 ms) and 10 ms of vibration; the mute button silences the sound
let AC = null; const ctx = () => { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); } catch (e) {} return AC; };
function tick() { try { navigator.vibrate && navigator.vibrate(10); } catch (e) {} if (isMuted()) return; try { const A = ctx(), t = A.currentTime, q = A.createOscillator(), g = A.createGain(); q.type = 'triangle'; q.frequency.setValueAtTime(1180, t); q.frequency.exponentialRampToValueAtTime(620, t + 0.03); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.11, t + 0.003); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.035); q.connect(g).connect(A.destination); q.start(t); q.stop(t + 0.045); } catch (e) {} }

export function makeFastAsk(E, o = {}) {
  const total = o.total || 20, gap = o.gap ?? 3, againAfter = o.againAfter ?? 2, kind = o.burst || 'confetti';
  if (!document.getElementById('taCss')) { const l = document.createElement('link'); l.id = 'taCss'; l.rel = 'stylesheet'; l.href = new URL('./toy.css?v=2', import.meta.url).href; l.onload = () => fit(); document.head.appendChild(l); }
  const root = document.createElement('div'); root.id = 'ta'; root.className = 'steer'; root.style.visibility = 'hidden';
  root.innerHTML = `<div class="ta-col"><div class="ta-q" role="status"><span class="ta-tag"></span><div class="ta-sw"><div class="ta-s"></div></div><div class="ta-bar"><b></b></div></div><div class="ta-row">${[0, 1, 2, 3].map((k) => `<button type="button" class="ta-c k${k}"${k > 2 ? ' hidden' : ''} data-k="${k}"><span class="ta-w"></span><span class="ta-sh">${shapeSVG(k)}</span><span class="ta-mark"></span></button>`).join('')}<div class="ta-me"><i></i></div></div></div>`;
  document.body.appendChild(root);
  const $ = (s) => root.querySelector(s), qEl = $('.ta-q'), tagEl = $('.ta-tag'), sEl = $('.ta-s'), barEl = $('.ta-bar'), barB = $('.ta-bar b'), row = $('.ta-row'), meEl = $('.ta-me'), cards = [...root.querySelectorAll('.ta-c')];
  let A = null, pend = [], closeT = null, hideT = null, now = 0, wall = 0, laneK = -2, laneX = -9, barV = -1, lastK = 1;
  const pickOf = (a) => a.opts.onPick || o.onPick, live = () => A && !A.done && !A.tucked;
  const choose = (k) => { if (!live() || k >= A.n) return; if (A.tap) { if (now - A.t0 > 0.25) answer(k); } else { const f = pickOf(A); if (f) f(k); } };   // (a tap in the first quarter second was meant for the game, not for the card that just appeared)
  cards.forEach((b, k) => { b.addEventListener('pointerdown', (e) => { e.stopPropagation(); if (A && !A.tap) choose(k); }); b.addEventListener('click', (e) => { e.stopPropagation(); if (A && A.tap) choose(k); }); });
  addEventListener('pointerdown', ctx, { once: true, capture: true });   // (phones allow sound only after a touch)
  addEventListener('keydown', (e) => { if (/^[1234]$/.test(e.key) && !e.repeat) choose(+e.key - 1); });

  const FA = {
    COLORS, SHAPES, total, open: false, closedAt: -99, log: [], q: null,
    ready: () => !FA.open && E.T - FA.closedAt >= gap,
    left: () => Math.max(0, total - E.asked),
    // the browser draws the panel, the cards and the burst once behind the loading screen, so the first question costs no frame
    warmFx() { try { root.style.visibility = ''; root.style.opacity = '.001'; root.classList.add('on'); fit(); burst(kind, innerWidth / 2, innerHeight / 2, { big: true }); setTimeout(() => { root.style.opacity = ''; if (!A) { root.classList.remove('on'); root.style.visibility = 'hidden'; } }, 400); } catch (e) {} },
    reset() { if (A && !A.done) { A.done = true; A.resolve({ ok: false, cancelled: true, skipped: true }); } close(true); pend = []; FA.open = false; FA.closedAt = -99; FA.log = []; FA.q = null; },
    ask(opts = {}) {
      return new Promise((resolve) => {
        if (A && !A.done) FA.cancel();
        let q = opts.q || null, again = false;   // (opts.q = a ready question from the game or from the friend's phone: { before, after, right, words: [{ text, ok }], correct })
        if (!q && pend.length && E.asked >= pend[0].after) { q = pend.shift().q; again = true; }   // (a missed one comes back, once)
        const tapped = opts.how === 'tap' || opts.how === 'world', want = Math.min(tapped ? 4 : 3, opts.n || 3);   // (four answers only where he taps: a ride has three lanes)
        for (let i = 0; i < 8 && window.FSQ && (!q || (q.words.length < want && !again)); i++) q = FSQ.make(FSQ.packs(), packIds(), { n: want, count: E.asked }) || q;   // (three lanes, three words: a sentence with fewer is skipped if there is another)
        if (!q) { resolve({ ok: true, k: 0, skipped: true }); return; }
        const sl = opts.slot; if (sl >= 0 && sl < q.words.length && sl !== q.correct) { const w = q.words, r = q.correct; [w[sl], w[r]] = [w[r], w[sl]]; q.correct = sl; }   // (two players: the same place is right on both phones)
        E.asked++; E.slow = 1; clearTimeout(closeT); clearTimeout(hideT);
        const how = opts.how || 'steer', tap = how === 'tap' || how === 'world', n = q.words.length;
        A = { q, opts, how, tap, again, t0: now, done: false, tucked: false, resolve, n, bot: pick(q, E.asked) };
        FA.q = q; FA.open = true; laneK = -2; laneX = -9; barV = -1;
        tagEl.textContent = again ? 'AGAIN!' : (opts.tag || `${E.asked} / ${total}`); tagEl.className = 'ta-tag' + (again ? ' again' : '');
        cards.forEach((b, k) => { b.hidden = k >= n; b.className = `ta-c k${k}`; b.setAttribute('aria-label', k < n ? `${n > 3 ? SHAPES[k] : ['left', 'middle', 'right'][k]}: ${q.words[k].text}` : ''); b.lastElementChild.innerHTML = ''; });
        const grid = tap && n > 3 && (opts.grid ?? (innerHeight > innerWidth * 1.05)); A.grid = grid; root.className = (tap ? 'tap' : 'steer') + (n > 3 ? ' four' : '') + (grid ? ' grid' : ''); root.style.opacity = ''; root.style.visibility = ''; bar(1); fit(); void root.offsetWidth; root.classList.add('on'); document.body.classList.add('ta-open'); if (!tap) FA.lane(Math.min(lastK, n - 1));   // (one card is always lit, from the first moment: the lane he was in last)
        setTimeout(() => { if (A && !A.done) root.classList.add('set'); }, 300);
        E.sfx && E.sfx.bubble && E.sfx.bubble();
      });
    },
    // steer: the lane he is heading for (0 left, 1 middle, 2 right). x (0 .. 2, optional) = his exact place: Foxino slides with it. Exactly one card is lit all the
    // time: a k of -1 (between two lanes) means the nearest one, or the last one when x is not given, and the card changes only once he is clearly over the
    // line between two lanes (0.12 of a lane, about 0.4 m: no flicker). Each change ticks
    lane(k, x) {
      if (!A || A.done || A.tap) return;
      if (x != null) { const near = cl(Math.round(x), 0, A.n - 1); if (!(k >= 0)) k = near; if (laneK >= 0 && k !== laneK && Math.abs(x - laneK) < 0.62) k = laneK; } else if (!(k >= 0)) k = laneK >= 0 ? laneK : lastK;
      if (k !== laneK) { if (laneK >= 0 && now - A.t0 > 0.12) tick(); laneK = lastK = k; root.classList.toggle('lit', k >= 0 && k < A.n); cards.forEach((b, i) => b.classList.toggle('me', i === k)); }
      const p = cl(x ?? k, 0, 2); if (Math.abs(p - laneX) > 0.004) { laneX = p; meEl.style.transform = `translateX(calc(${(p * 100).toFixed(1)}% + ${p.toFixed(3)} * var(--gap)))`; }
    },
    tuck() { if (A && !A.done && !A.tucked) { A.tucked = true; root.classList.add('tuck'); } },   // (the lift-off: the cards make room for the hoops, the sentence stays)
    pass(k) { if (A && !A.done) answer(k); },   // (steer: he went through lane k; -1 = through none of them)
    cancel() { if (!A || A.done) return; A.done = true; E.asked = Math.max(0, E.asked - 1); const r = A.resolve; close(true); FA.open = false; FA.closedAt = E.T; r({ ok: false, cancelled: true, skipped: true }); },
    botPick: () => (A && !A.done ? A.bot : -1),
    openFor: () => (A && !A.done ? now - A.t0 : 0),
    bottom: () => { if (!A) return 0; const r = (A.tap || A.tucked ? qEl : row).getBoundingClientRect(); return r.bottom + (A.tap || A.tucked ? 0 : parseFloat(getComputedStyle(root).getPropertyValue('--me')) + 8); },
    foot: () => (A && qEl.offsetParent ? qEl.offsetParent.offsetTop + qEl.offsetTop + qEl.offsetHeight : 0),
    // rdt = the real seconds since the last picture: the question counts real time, however slow the world runs (left out: the page's own clock)
    update(rdt) {
      const w = performance.now(); now += typeof rdt === 'number' ? rdt : Math.min(0.1, (w - wall) / 1000); wall = w; if (!A || A.done) return;
      const tl = A.opts.timeout, left = A.opts.left ? cl(A.opts.left(), 0, 1) : tl ? cl(1 - (now - A.t0) / tl, 0, 1) : 1; bar(left);
      if (tl && now - A.t0 >= tl) answer(-1);   // (no answer in time: counts as missed)
      else if (BOT && BOT !== 'idle' && A.tap && now - A.t0 >= BOTMS / 1000 && A.bot >= 0) answer(A.bot);   // (tests: the tap way answers by itself)
    },
  };
  function sentence(q, full) { sEl.innerHTML = `${hints(q.before)}${full ? `<span class="ta-gap ok">${esc(q.right)}</span>` : '<span class="ta-gap"></span>'}${hints(q.after)}`; }
  function bar(v) { if (Math.abs(v - barV) < 0.004) return; barV = v; barB.style.transform = `scaleX(${v.toFixed(3)})`; barEl.classList.toggle('low', v < 0.3); }

  // Sizes. The words: 26 px at 390 wide, all three alike, two lines where that is bigger; a long one goes down to 17. The sentence: 24 px when it fits in two lines, else 22 px, at most three
  // lines down to 19 px, four at 18 (two and three on a phone on its side); the room for the
  // right word is kept free from the start, so nothing jumps when it appears. The cards never end below 40% of the screen, and in the
  // tap way the panel not below 28%, so the rider stays free (at a jump he hangs in the air between panel and cards). The pupil's own text size
  // counts too: the sentence grows first, then the cards take what room is left.
  function fit() {
    if (!A) return; const W = innerWidth, H = innerHeight, side = H <= 520 && W >= H, big = W >= 700 && H >= 560;
    const ts = cl(parseFloat(getComputedStyle(document.documentElement).fontSize) / 16 || 1, 1, 2); root.style.removeProperty('--ch');
    const badge = parseFloat(getComputedStyle(root).getPropertyValue('--badge')) || 28, words = A.q.words.slice(0, A.n).map((x) => x.text), max = Math.round((big ? 36 : side ? 25 : 26) * Math.min(ts, 1.4)), lines = (fs) => (side ? (fs >= 18 ? 2 : 3) : fs >= 19 ? 3 : 4), limit = H * (A.tap ? (ts > 1.15 ? 0.34 : 0.28) : side ? 0.44 : ts > 1.15 ? 0.45 : 0.4), top = qEl.offsetParent ? qEl.offsetParent.offsetTop : 60, rest = A.tap ? 0 : row.offsetHeight + badge / 2 + 9, sw = sEl.parentNode, lo2 = 15;
    let F, lo, fs = Math.round((big ? 30 : side ? 21 : W < 375 ? 21 : 22) * ts); sw.style.minHeight = '';
    if (!side && !big) { const f = Math.round(24 * ts), rows = (p) => { sEl.style.fontSize = p + 'px'; sentence(A.q, true); const h = sEl.offsetHeight; sentence(A.q, false); return Math.round(Math.max(h, sEl.offsetHeight) / (p * 1.2)); }; if (rows(f) <= Math.min(2, rows(fs))) fs = f; }   // (a short sentence: 24 px when that costs no extra line, two at most)
    for (; ; fs--) { sEl.style.fontSize = fs + 'px'; sentence(A.q, true); const h1 = sEl.offsetHeight; sentence(A.q, false); const h = Math.max(h1, sEl.offsetHeight); if (fs <= lo2 || (h <= fs * 1.2 * lines(fs) + 8 && top + qEl.offsetHeight - sEl.offsetHeight + h + rest <= limit)) { sw.style.minHeight = h + 'px'; break; } }
    if (ts > 1) { const c = cards[0].offsetHeight, free = A.tap ? H : limit - top - qEl.offsetHeight - rest; root.style.setProperty('--ch', Math.round(Math.max(c, Math.min(c * (side ? 1.15 : 1.3), c + free))) + 'px'); }
    for (const long of [false, true]) { root.classList.toggle('long', long); const w = cards[0].clientWidth - (big ? 22 : 12), h = cards[0].clientHeight - badge * 0.3 - 8; F = words.map((t) => fitWord(t, w, h, max, 17)); lo = Math.min(...F.map((f) => f.fs)); F = F.map((f, k) => (f.fs > lo * 1.12 ? fitWord(words[k], w, h, lo * 1.12, 13) : f)); if (lo >= 19) break; }
    F.forEach((f, k) => { const s = cards[k].firstElementChild; s.textContent = f.text; s.style.fontSize = f.fs.toFixed(1) + 'px'; s.style.transform = f.sx && f.sx < 1 ? `scaleX(${f.sx.toFixed(3)})` : ''; });
  }
  function answer(k) {
    const a = A; if (!a || a.done) return; a.done = true;
    const q = a.q, ok = k === q.correct, secs = now - a.t0, timedOut = k < 0;
    FA.log.push({ secs, ok, again: a.again, how: a.how });
    sentence(q, true);
    root.classList.remove('tuck', 'lit', 'set'); root.classList.add('shut'); root.classList.toggle('yes', ok); cards.forEach((b) => b.classList.remove('me'));
    const mark = (i, yes) => { const c = cards[i]; if (!c) return; c.lastElementChild.innerHTML = yes ? TICK : CROSS; void c.offsetWidth; c.classList.add(yes ? 'right' : 'wrong'); };
    mark(q.correct, true); if (!ok && k >= 0) mark(k, false);
    if (ok) {
      E.right++; E.combo = (E.combo || 0) + 1; E.sfx && E.sfx.pop && E.sfx.pop(true); try { navigator.vibrate && navigator.vibrate(25); } catch (e) {}
      try { const r = cards[k].getBoundingClientRect(); burst(kind, r.left + r.width / 2, r.top + r.height / 2, { big: secs < 4 }); } catch (e) {}
    } else { E.combo = 0; if (!E.missed.includes(q)) E.missed.push(q); if (!a.again && !a.opts.q) pend.push({ q, after: E.asked + againAfter }); E.sfx && E.sfx.pop && E.sfx.pop(false); }
    combo(); closeT = setTimeout(() => { if (A === a) close(false); }, (a.opts.hold && a.opts.hold[ok ? 'ok' : 'no']) || (ok ? 450 : 1000));
    FA.open = false; FA.closedAt = E.T + (ok ? 0 : 1);
    a.resolve({ ok, k, q, secs, timedOut, again: a.again, grade: !ok ? 'bad' : secs < 4 ? 'perfect' : secs < 8 ? 'great' : 'good' });
  }
  function close(now) { clearTimeout(closeT); clearTimeout(hideT); A = null; root.classList.remove('on', 'set'); document.body.classList.remove('ta-open'); const end = () => { root.style.visibility = 'hidden'; root.classList.remove('shut', 'yes', 'lit', 'tuck'); }; if (now) end(); else hideT = setTimeout(end, 160); }
  function combo() { const el = document.getElementById('combo'); if (!el) return;   // (the engine's "3 in a row" chip, as its own answers draw it)
    if (E.combo >= 2) { el.hidden = false; el.innerHTML = `🔥 <b>${E.combo}</b> in a row`; el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); } else el.hidden = true; }
  function packIds() { const P = FSQ.packs(); let ids = []; try { ids = JSON.parse(localStorage.getItem('sports-packs') || 'null') || JSON.parse(localStorage.getItem('tennis-packs') || '[]') || []; } catch (e) {}
    ids = ids.filter((id) => P.some((p) => p.id === id)); return ids.length ? ids : P.length ? [P[0].id] : []; }   // (the same packages the engine's start screen picked)
  function pick(q, n) { if (!BOT || BOT === 'idle') return -1; const wrong = (q.correct + 1) % q.words.length; return BOT === 'wrong' || (BOT === '1' && n % 4 === 0) ? wrong : q.correct; }   // (tests, as the engine's own bot)
  const refit = () => { if (A && !A.done) { if (A.n > 3 && A.tap && A.opts.grid == null) root.classList.toggle('grid', innerHeight > innerWidth * 1.05); fit(); } }; addEventListener('resize', refit); if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', refit);
  window.FASTASK = FA;   // (tests)
  return FA;
}
export const makeToyAsk = makeFastAsk;

// ---- the same lanes in the 3D world
// laneShape(THREE, k, r): the lane's rounded shape as a THREE.Shape, r = its half size in metres, y up: ShapeGeometry for a print on the water or the
// ramp, ExtrudeGeometry for a gate or a sign
export function laneShape(THREE, k, r = 1) {
  const s = new THREE.Shape(), R = (x) => x * r; if (k === 1) { s.absarc(0, 0, R(0.94), 0, Math.PI * 2, false); return s; }
  const P = k === 0 ? [[0, 1.02], [-1.06, -0.88], [1.06, -0.88]] : k === 3 ? Array.from({ length: 10 }, (_, i) => { const a = Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? 0.53 : 1.06; return [Math.cos(a) * q, Math.sin(a) * q - 0.08]; }) : [[-0.86, 0.86], [-0.86, -0.86], [0.86, -0.86], [0.86, 0.86]], c = k === 0 ? 0.36 : k === 3 ? 0.17 : 0.34, n = P.length;
  for (let i = 0; i < n; i++) { const p = P[i], a = P[(i + n - 1) % n], b = P[(i + 1) % n], to = (q) => { const d = Math.hypot(q[0] - p[0], q[1] - p[1]); return [p[0] + (q[0] - p[0]) / d * c, p[1] + (q[1] - p[1]) / d * c]; }, u = to(a), v = to(b);
    if (i) s.lineTo(R(u[0]), R(u[1])); else s.moveTo(R(u[0]), R(u[1])); s.quadraticCurveTo(R(p[0]), R(p[1]), R(v[0]), R(v[1])); }
  s.closePath(); return s;
}
// makeSign(word, k, { canvas, state }): the picture for the sign over a hoop or a gate: the card itself, 512 x 256 (2 : 1), see-through round it. Give the
// old canvas back to draw the next word into it (then texture.needsUpdate = true). state: 'ok' a tick, 'no' a cross
export function makeSign(word, k, opt = {}) {
  const c = opt.canvas || document.createElement('canvas'), W = 512, H = 256; if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } const g = c.getContext('2d'); g.clearRect(0, 0, W, H);
  const box = (x, y, w, h, r, f) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = f; g.fill(); };
  box(4, 46, 504, 206, 52, INK); box(16, 58, 480, 182, 42, EDGES[k]); box(16, 58, 480, 166, 42, COLORS[k]); box(32, 76, 448, 132, 28, CREAM);
  const f = fitWord(String(word), 428, 128, 96, 40), L = f.text.split('\n'); g.font = `400 ${f.fs}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = INK; L.forEach((t, i) => g.fillText(t, W / 2, 146 + (i - (L.length - 1) / 2) * f.fs * 1.02));
  g.save(); g.translate(W / 2 - 41, 8); g.scale(0.82, 0.82); const p = new Path2D(PATHS[k]); g.lineJoin = 'round'; g.lineWidth = 26; g.strokeStyle = '#fff'; g.stroke(p); g.lineWidth = 14; g.strokeStyle = INK; g.stroke(p); g.fillStyle = COLORS[k]; g.fill(p); g.restore();
  if (opt.state) { const ok = opt.state === 'ok'; g.beginPath(); g.arc(452, 62, 50, 0, 7); g.fillStyle = ok ? '#3DB66B' : '#FF6B5E'; g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); g.lineWidth = 17; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#fff'; g.beginPath(); if (ok) { g.moveTo(427, 68); g.lineTo(445, 86); g.lineTo(478, 48); } else { g.moveTo(432, 46); g.lineTo(472, 86); g.moveTo(472, 46); g.lineTo(432, 86); } g.stroke(); }
  return c;
}
