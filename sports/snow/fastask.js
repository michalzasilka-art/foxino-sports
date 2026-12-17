// FOXINO SPORTS · the quick question strip (overnight 16 → 17 Dec 2026, plan page 2: "many questions, hardly any interruption").
// Shared by JetSki, BMX and Mountain Climb (owner: C1). The game never stops for a question: no pause, no slow motion, no card in the
// middle of the screen. The sentence sits in one strip at the top (two lines at most, under 12% of the screen's height); the three words
// are in the world (labels over three points the game gives) or within thumb reach (three buttons at the bottom).
// Three ways to answer:  how: 'ride'  the game says which one he rode through: FA.pass(k)  (labels in the world, not tappable)
//                        how: 'tap'   three buttons at the bottom (keys 1 2 3 on a computer)
//                        how: 'world' tap the word in the world (the labels over the anchors are buttons; keys 1 2 3 too)
// A right answer closes the strip at once; a wrong one (or none in time) shows the right word in green for 1 s while play goes on, then
// closes. A missed question comes back once, later in the same run. FA.open is true while a question is up: no hazard may hit then.
// The engine's own counters stay right for its result screen (E.asked, E.right, E.combo, E.missed).
//
//   import { makeFastAsk } from './fastask.js?v=1';
//   const FA = makeFastAsk(E, { total: 20, burst: 'drops' });                 // once, in build()
//   FA.reset();                                                                // at the start of every run (reset())
//   if (FA.ready()) FA.ask({ how: 'ride', anchors: (out) => { out[0].copy(..); out[1].copy(..); out[2].copy(..); }, tag: 'GATE 3' })
//     .then((r) => { r.ok ? turbo() : splash(); });                           // r: { ok, k, q, secs, grade, timedOut, again }
//   FA.update(rdt);                                                            // every frame, from the game's update()
//   FA.pass(k);                                                                // ride: he went through gate k (0 = left … 2 = right)
//   FA.botPick()                                                               // tests: the gate the ?bot=1 / ?bot=wrong steering bot aims for
//   FA.cancel();                                                               // the run ended with a question up: it counts neither way
import { burst } from '../burst.js?v=2';

const COLORS = ['#ff7eb6', '#ffd84a', '#5fd8ff'];   // (one colour per slot, left to right: the game can tint its gates the same)
const QS = new URLSearchParams(location.search), BOT = QS.get('bot'), BOTMS = +QS.get('botms') || 1500;
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const hints = (t) => esc(t).replace(/\(([^)]*)\)/g, '<i>($1)</i>');
const cl = (v, a, b) => Math.max(a, Math.min(b, v));

const CSS = `
#faStrip { position: fixed; left: 50%; top: calc(56px + var(--safe-t, 0px)); z-index: 4; width: min(680px, calc(100% - 16px)); box-sizing: border-box; transform: translate(-50%, -14px); opacity: 0;
  display: flex; align-items: center; gap: 8px; padding: 5px 12px 7px; background: #fff; border-radius: 16px; box-shadow: 0 4px 0 rgba(29,22,64,.18), 0 8px 20px rgba(0,0,0,.18);
  pointer-events: none; transition: transform .18s ease-out, opacity .18s ease-out; overflow: hidden; }
#faStrip.on { transform: translate(-50%, 0); opacity: 1; }
#faStrip.good { box-shadow: 0 0 0 4px #4dff8a, 0 8px 20px rgba(0,0,0,.18); }
#faTag { flex: none; padding: 3px 8px; border-radius: 99px; background: #5b2bb0; color: #fff; font: 400 12px/1.1 'Lilita One', sans-serif; letter-spacing: .6px; white-space: nowrap; }
#faTag.again { background: #ff7d22; }
#faSent { flex: 1; min-width: 0; text-align: center; color: #1d1640; font-weight: 900; line-height: 1.18; overflow-wrap: anywhere; }
#faSent i { font-style: normal; color: #5a4a8c; font-weight: 700; font-size: .8em; }
#faSent .gap { display: inline-block; min-width: 2.6em; border-bottom: 4px solid #ffcd1c; margin: 0 .1em; }
#faSent .gap.ok { border: 0; padding: 0 .3em; border-radius: 8px; background: #2fbf6a; color: #fff; }
#faBar { position: absolute; left: 0; bottom: 0; height: 4px; width: 100%; background: #ffcd1c; transform-origin: left; }
.faW { position: fixed; left: 0; top: 0; z-index: 3; border: 0; background: none; padding: 4px; margin: 0; cursor: pointer; opacity: 0; transition: opacity .2s; will-change: transform; pointer-events: none; }
.faW.on { opacity: 1; }
.faW.tap { pointer-events: auto; }
.faW span, .faB span { display: block; padding: 7px 13px; border-radius: 20px; background: rgba(29,22,64,.78); border: 3px solid var(--c); color: #fff; white-space: nowrap;
  font: 400 clamp(17px, 4.6vw, 26px)/1.08 'Lilita One', sans-serif; letter-spacing: .4px; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,.25); }
.faW.right span, .faB.right span { background: rgba(20,150,70,.95); border-color: #b9ffcf; box-shadow: 0 0 22px rgba(77,255,138,.95); }
.faW.on.dim, .faB.dim { opacity: .3; }
#faBtns { position: fixed; left: 50%; bottom: calc(40px + var(--safe-b, 0px)); z-index: 4; transform: translateX(-50%); width: min(560px, calc(100% - 16px)); display: flex; gap: 8px; opacity: 0; pointer-events: none; transition: opacity .18s; }
#faBtns.on { opacity: 1; pointer-events: auto; }
.faB { flex: 1; min-width: 0; border: 0; background: none; padding: 0; cursor: pointer; }
.faB span { padding: 12px 6px; border-radius: 18px; overflow: hidden; text-overflow: ellipsis; }
.faB:active span, .faW.tap:active span { transform: scale(.94); }
body.fa-open #combo { display: none; }
`;

export function makeFastAsk(E, o = {}) {
  const THREE = E.THREE, total = o.total || 20, gap = o.gap ?? 3, againAfter = o.againAfter ?? 2, kind = o.burst || 'snow';
  if (!document.getElementById('faCss')) { const st = document.createElement('style'); st.id = 'faCss'; st.textContent = CSS; document.head.appendChild(st); }
  const strip = document.createElement('div'); strip.id = 'faStrip'; strip.innerHTML = '<span id="faTag"></span><div id="faSent"></div><i id="faBar"></i>'; document.body.appendChild(strip);
  const tagEl = strip.querySelector('#faTag'), sentEl = strip.querySelector('#faSent'), barEl = strip.querySelector('#faBar');
  const btnRow = document.createElement('div'); btnRow.id = 'faBtns'; document.body.appendChild(btnRow);
  const mkBtn = (cls, i) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; b.style.setProperty('--c', COLORS[i]); b.innerHTML = '<span></span>';
    b.addEventListener('pointerdown', (e) => { e.stopPropagation(); }); b.addEventListener('click', (e) => { e.stopPropagation(); if (A && !A.done && A.tappable) answer(i); }); return b; };
  const btns = [0, 1, 2].map((i) => { const b = mkBtn('faB', i); btnRow.appendChild(b); return b; });
  const words = [0, 1, 2].map((i) => { const b = mkBtn('faW', i); document.body.appendChild(b); return b; });
  const out = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], pv = new THREE.Vector3();
  addEventListener('keydown', (e) => { if (A && !A.done && A.tappable && /^[123]$/.test(e.key) && +e.key <= A.q.words.length) answer(+e.key - 1); });
  let A = null, pend = [], closeT = null;

  const FA = {
    COLORS, total, open: false, closedAt: -99, log: [], q: null,
    // a new question may come once the last one has closed and he has had `gap` seconds of pure play
    ready: () => !FA.open && E.T - FA.closedAt >= gap,
    left: () => Math.max(0, total - E.asked),
    warmFx() { try { burst(kind, innerWidth / 2, innerHeight / 2, { big: true }); burst(kind, innerWidth / 2, innerHeight / 2, { big: false }); } catch (e) {} },   // (the game's loading screen covers it: the first answer's burst is then not the first ever drawn)
    reset() { if (A && !A.done) { A.done = true; A.resolve({ ok: false, cancelled: true, skipped: true }); } hideAll(true); A = null; pend = []; FA.open = false; FA.closedAt = -99; FA.log = []; FA.q = null; },
    ask(opts = {}) {
      return new Promise((resolve) => {
        if (A && !A.done) FA.cancel();
        let q = null, again = false;
        if (pend.length && E.asked >= pend[0].after) { q = pend.shift().q; again = true; }   // (a missed one comes back, once)
        if (!q) q = window.FSQ ? FSQ.make(FSQ.packs(), packIds(), { n: Math.min(3, opts.n || 3), count: E.asked }) : null;
        if (!q) { resolve({ ok: true, k: 0, skipped: true }); return; }
        E.asked++; E.slow = 1;
        const how = opts.how || 'ride', n = q.words.length;
        A = { q, opts, how, again, t0: E.T, done: false, resolve, n, tappable: how !== 'ride', world: !!opts.anchors && how !== 'tap', bot: pick(q, E.asked) };
        FA.q = q; FA.open = true; clearTimeout(closeT);
        tagEl.textContent = again ? 'AGAIN!' : (opts.tag || `${E.asked} / ${total}`); tagEl.className = again ? 'again' : '';
        sentEl.innerHTML = `${hints(q.before)}<span class="gap">&nbsp;</span>${hints(q.after)}`; fit();
        strip.className = 'on'; barEl.style.transform = 'scaleX(1)'; document.body.classList.add('fa-open');
        const showBtns = how === 'tap' || opts.buttons;
        btns.forEach((b, i) => { b.hidden = i >= n; b.className = 'faB'; b.querySelector('span').textContent = i < n ? q.words[i].text : ''; });
        btnRow.className = showBtns ? 'on' : '';
        words.forEach((w, i) => { w.hidden = !A.world || i >= n; w.className = 'faW' + (A.tappable ? ' tap' : ''); w.querySelector('span').textContent = i < n ? q.words[i].text : ''; w._on = false; });
        E.sfx && E.sfx.bubble && E.sfx.bubble();
      });
    },
    pass(k) { if (A && !A.done) answer(k); },   // (ride: he went through slot k; -1 = through none of them)
    cancel() { if (!A || A.done) return; A.done = true; E.asked = Math.max(0, E.asked - 1); const r = A.resolve; hideAll(true); FA.open = false; FA.closedAt = E.T; r({ ok: false, cancelled: true, skipped: true }); },
    botPick: () => (A && !A.done ? A.bot : -1),
    openFor: () => (A && !A.done ? E.T - A.t0 : 0),
    update(rdt) {
      if (!A) return;
      if (!A.done) {
        const tl = A.opts.timeout, left = A.opts.left ? cl(A.opts.left(), 0, 1) : tl ? cl(1 - (E.T - A.t0) / tl, 0, 1) : null;
        barEl.style.transform = `scaleX(${left == null ? 1 : left})`; barEl.style.background = left != null && left < 0.3 ? '#ff7d22' : '#ffcd1c';
        if (tl && E.T - A.t0 >= tl) answer(-1);   // (no answer in time: counts as missed, the right word glows)
        else if (BOT && BOT !== 'idle' && A.tappable && E.T - A.t0 >= BOTMS / 1000 && A.bot >= 0) answer(A.bot);   // (tests: tap modes answer by themselves)
      }
      if (A && A.world) place();
    },
  };
  // the words over the world anchors: on screen, below the strip, never on top of each other
  function place() {
    if (!A || !A.opts.anchors) return;
    try { A.opts.anchors(out); } catch (e) { return; }
    const W = innerWidth, H = innerHeight, top = strip.getBoundingClientRect().bottom + 8, L = [];
    for (let i = 0; i < A.n; i++) { const w = words[i]; pv.copy(out[i]).project(E.camera);
      const vis = pv.z < 1 && pv.z > -1; if (!vis) { w.classList.remove('on'); continue; }   /* (BUG 112: ahead but off to the side on a bend: the words stay, pinned at the edge in their order, and slide in as the camera turns) */
      const bw = w.offsetWidth || 90, bh = w.offsetHeight || 44; L.push({ i, w, x: cl((pv.x * 0.5 + 0.5) * W, -W, 2 * W), y: cl((-pv.y * 0.5 + 0.5) * H, -H, 2 * H), bw, bh }); }
    L.sort((a, b) => a.x - b.x);
    for (let pass = 0; pass < 3; pass++) for (let j = 1; j < L.length; j++) { const a = L[j - 1], b = L[j], need = (a.bw + b.bw) / 2 + 6 - (b.x - a.x); if (need > 0 && Math.abs(a.y - b.y) < (a.bh + b.bh) / 2) { a.x -= need / 2; b.x += need / 2; } }
    for (const p of L) { p.x = cl(p.x, p.bw / 2 + 6, W - p.bw / 2 - 6); p.y = cl(p.y, top + p.bh / 2, H - p.bh / 2 - 60); }
    for (let j = 1; j < L.length; j++) { const a = L[j - 1], b = L[j]; if (Math.abs(a.y - b.y) < (a.bh + b.bh) / 2) b.x = Math.max(b.x, a.x + (a.bw + b.bw) / 2 + 6); }   // (clamped to an edge they would stack: push them apart along the edge, still in order)
    if (L.length) { const z = L[L.length - 1]; z.x = Math.min(z.x, W - z.bw / 2 - 6); }
    for (let j = L.length - 2; j >= 0; j--) { const a = L[j], b = L[j + 1]; if (Math.abs(a.y - b.y) < (a.bh + b.bh) / 2) a.x = Math.min(a.x, b.x - (a.bw + b.bw) / 2 - 6); }
    for (const p of L) { p.w.style.transform = `translate(${p.x - p.bw / 2}px, ${p.y - p.bh / 2}px)`; if (!A.done || p.w.classList.contains('right')) p.w.classList.add('on'); }
  }
  // the sentence fits in two lines and under 11.5% of the screen's height: the font steps down until it does, never under 15 px (BUG 102: the gap's inline box makes two lines a few px taller than 2 line-heights, so the old test took every two-line sentence for three and shrank it onto one line)
  function fit() {
    const maxH = Math.max(34, innerHeight * 0.115) - 12; let fs = cl(innerWidth * 0.052, 16, 24);
    sentEl.style.fontSize = fs + 'px'; for (let i = 0; i < 12 && (sentEl.scrollHeight > maxH || sentEl.scrollHeight > fs * 1.18 * 2.6) && fs > 15; i++) { fs = Math.max(15, fs - 1); sentEl.style.fontSize = fs + 'px'; }
  }
  function answer(k) {
    const a = A; if (!a || a.done) return; a.done = true;
    const q = a.q, ok = k === q.correct, secs = E.T - a.t0, timedOut = k < 0;
    FA.log.push({ secs, ok, again: a.again, how: a.how });
    sentEl.innerHTML = `${hints(q.before)}<span class="gap ok">${esc(q.right)}</span>${hints(q.after)}`;
    const el = (a.world ? words : btns)[ok ? k : q.correct];
    if (ok) {
      E.right++; E.combo = (E.combo || 0) + 1; E.sfx && E.sfx.pop && E.sfx.pop(true); try { navigator.vibrate && navigator.vibrate(25); } catch (e) {}
      try { const vis = el && !el.hidden && (a.world ? el.classList.contains('on') : btnRow.classList.contains('on')), r = (vis ? el : sentEl.querySelector('.gap')).getBoundingClientRect();
        burst(kind, r.left + r.width / 2, r.top + r.height / 2, { big: secs < 4 }); } catch (e) {}   // (from the word he picked, else from the gap in the sentence)
      combo(); finish(a, 0);   // (a right answer: the strip goes at once, the burst plays on)
    } else {
      E.combo = 0; if (!E.missed.includes(q)) E.missed.push(q); if (!a.again) pend.push({ q, after: E.asked + againAfter }); E.sfx && E.sfx.pop && E.sfx.pop(false); combo();
      strip.classList.remove('good'); for (const set of [words, btns]) set.forEach((b, i) => { b.classList.toggle('right', i === q.correct); b.classList.toggle('dim', i !== q.correct); b.classList.remove('tap'); });
      if (a.world) words.forEach((w, i) => { if (i !== q.correct) w.classList.remove('on'); });
      finish(a, 1);   // (wrong: the right word glows green for 1 s while play goes on)
    }
    FA.open = false; FA.closedAt = E.T + (ok ? 0 : 1);
    a.resolve({ ok, k, q, secs, timedOut, again: a.again, grade: !ok ? 'bad' : secs < 4 ? 'perfect' : secs < 8 ? 'great' : 'good' });
  }
  function finish(a, s) {
    if (s) { closeT = setTimeout(() => { if (A === a) { hideAll(false); A = null; } }, s * 1000); return; }
    strip.classList.add('good'); hideAll(false); A = null;
  }
  function hideAll(now) {
    strip.classList.remove('on'); btnRow.className = ''; words.forEach((w) => { w.classList.remove('on', 'tap', 'dim'); }); document.body.classList.remove('fa-open');
    setTimeout(() => strip.classList.remove('good'), 200); if (now) clearTimeout(closeT);
  }
  function combo() { const el = document.getElementById('combo'); if (!el) return;   // (the engine's "3 in a row" chip, as its own answers draw it)
    if (E.combo >= 2) { el.hidden = false; el.innerHTML = `🔥 <b>${E.combo}</b> in a row`; el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); } else el.hidden = true; }
  function packIds() { const P = FSQ.packs(); let ids = []; try { ids = JSON.parse(localStorage.getItem('sports-packs') || 'null') || JSON.parse(localStorage.getItem('tennis-packs') || '[]') || []; } catch (e) {}
    ids = ids.filter((id) => P.some((p) => p.id === id)); return ids.length ? ids : P.length ? [P[0].id] : []; }   // (the same packages the engine's start screen picked)
  // tests: ?bot=1 right except every 4th, ?bot=wrong always wrong (as the engine's own bot)
  function pick(q, n) { if (!BOT || BOT === 'idle') return -1; const wrong = (q.correct + 1) % q.words.length; return BOT === 'wrong' || (BOT === '1' && n % 4 === 0) ? wrong : q.correct; }
  addEventListener('resize', () => { if (A && !A.done) fit(); });
  window.FASTASK = FA;   // (tests)
  return FA;
}
