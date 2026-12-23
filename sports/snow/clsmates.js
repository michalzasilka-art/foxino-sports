// CLASS RACE, the phone: the nearest classmates beside him (22 Dec 2026, C1). For every new snow game; what belongs to the bike is in mtb2mates.js.
// The board knows where everybody is. Twice a second it sends each phone the three nearest ({ near: [word, ...] }, made by pack), and once, or when somebody joins, which riders the class
// chose ({ kinds: { fox: 7, rob: 2 } }), so the phone can load their figures while it waits for START.
//   const N = makeNear({ asks: [metres of every question], end: 1729 });    N.word(list);    for (const m of N.tick(dt)) … m.s, m.v, m.a (0..1: how much of him is there), m.name, m.rider, m.helm, m.w
//   poolOf(kinds, own, { fox: 1 }) → up to three figures worth loading, most wanted first          const tags = makeTags(); tags.show([{ i, name, x, y }])
// A word is old when it arrives (phone, board, phone: a quarter of a second or more), so he is drawn where he must be by now: on at his speed, but never past the next question, for there he
// stops to read. When his words stop he rides on for a moment and fades out; nobody ever stands about as a statue.
//   const CH = makeCheers((rider) => url);  CH.say(name, rider)        a classmate at home cheers for him (23 Dec 2026, C5)      CH.update(quiet) once a frame: quiet = a question is open, then it waits
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), r1 = (v) => Math.round(v * 10) / 10, r2 = (v) => Math.round(v * 100) / 100;
export const NEAR = { n: 3, every: 0.5, back: 12, ahead: 70, stale: 2200, trip: 90, keep: 7 };   // (stale: ms without a word, then he fades; trip: ms from the board to the phone; keep: metres by which a new one has to be nearer)

// what the board sends about one classmate. r = a rider of clsline.js
export const pack = (r, now) => { const n = r.net || {}, fly = n.air ? 1 : 0; return [r.i, r.name, r.rider, r.helm | 0, r2(n.s ?? r.s), r1(n.vv || 0), (n.q ? 1 : 0) | (n.fin ? 2 : 0) | (n.bon ? 4 : 0) | (fly ? 8 : 0), n.k ?? 1, n.clip || '', r2(n.ct || 0), r2(n.cs || 0), fly && n.y ? r2(n.y) : 0, fly && n.ro ? r2(n.ro) : 0, Math.round(r.net ? Math.max(0, now - r.lastT) : 0)]; };
const open = (a) => (Array.isArray(a) && Number.isInteger(a[0]) && Number.isFinite(a[4]) ? { i: a[0], name: String(a[1] || 'Rider').slice(0, 12), rider: String(a[2] || 'fox'), helm: a[3] | 0, s: a[4], v: cl(+a[5] || 0, 0, 40), q: !!(a[6] & 1), fin: !!(a[6] & 2), bon: !!(a[6] & 4), air: !!(a[6] & 8), k: cl(a[7] | 0, 0, 2), clip: String(a[8] || ''), ct: +a[9] || 0, cs: +a[10] || 0, y: +a[11] || 0, ro: +a[12] || 0, age: cl(+a[13] || 0, 0, 5000) } : null);

// which figures the phone loads: as many of a kind as the class can need, the most chosen first, never more than three. most = at most so many of one kind (the heavy one)
export const poolOf = (kinds, own, most = {}) => { const K = { ...kinds }; if (K[own]) K[own]--; const L = Object.keys(K).filter((k) => K[k] > 0).sort((a, b) => K[b] - K[a] || (a < b ? -1 : 1)), out = []; for (let round = 0; round < 3; round++) for (const k of L) if (out.length < NEAR.n && K[k] > round && round < (most[k] ?? 3)) out.push(k); return out; };

export function makeNear(o) {
  const M = new Map(), ASK = o.asks.slice().sort((a, b) => a - b), now0 = o.now || (() => performance.now()), N = { M };
  N.clear = () => M.clear();
  N.word = (L, now = now0()) => { if (!Array.isArray(L)) return; for (const m of M.values()) m.on = false; for (const a of L.slice(0, NEAR.n)) { const w = open(a); if (!w) continue; w.at = now - w.age - NEAR.trip; let m = M.get(w.i); if (m && w.s < m.w.s - 30) { M.delete(w.i); m = null; } if (!m) M.set(w.i, m = { i: w.i, s: null, v: 0, a: 0 }); Object.assign(m, { on: true, name: w.name, rider: w.rider, helm: w.helm, w }); } };
  // where he must be by now
  const goal = (m, now) => { const w = m.w, t = cl((now - w.at) / 1000, 0, 3); let s = w.s + (w.fin && w.v < 0.5 ? 0 : w.v * t); m.wait = false; if (!w.q) { const a = ASK.find((x) => x > w.s + 0.3); if (a != null && s > a) { s = a + Math.min(1, (s - a) * 0.1); m.wait = true; } } return Math.min(s, o.end); };
  N.tick = (dt, now = now0()) => {
    for (const m of [...M.values()]) {
      const live = m.on && (now - m.w.at < NEAR.stale || m.w.fin), g = goal(m, now); let out = !live;
      if (m.s != null && Math.abs(g - m.s) > 35) { if (m.a > 0) out = true; else m.s = null; }   // (his words were gone for long: he fades and comes back at the right place)
      if (m.s == null) { m.s = g; m.v = m.w.v; } else { const want = cl((m.wait ? 0 : m.w.v) + (g - m.s) * 1.8, 0, m.w.v * 1.5 + 6); m.v += (want - m.v) * (1 - Math.exp(-7 * dt)); m.s += m.v * dt; }
      m.a = cl(m.a + (out ? -dt / 0.45 : dt / 0.35), 0, 1); if (!live && m.a <= 0) M.delete(m.i);
    }
    return [...M.values()].filter((m) => m.s != null && m.a > 0);
  };
  return N;
}

// "Ben: GO!" from somebody who is home: one at a time in the lower left corner, never while a question is open, and at most the two newest wait. Whoever cheers again and again is shown once
export function makeCheers(head) {
  if (!document.getElementById('clsChCss')) { const st = document.createElement('style'); st.id = 'clsChCss'; st.textContent = '.cls-cheer { position: fixed; left: calc(12px + env(safe-area-inset-left, 0px)); bottom: calc(18px + env(safe-area-inset-bottom, 0px)); z-index: 7; pointer-events: none; display: flex; align-items: center; gap: .4em; font: 400 clamp(17px, 4.6vmin, 30px)/1 "Lilita One", Nunito, sans-serif; padding: .16em .7em .22em .2em; border-radius: 1.2em; color: #14102e; background: #fff; box-shadow: 0 0 0 3px #14102e; white-space: nowrap; opacity: 0; transform: translateX(-120%); transition: transform .28s cubic-bezier(.2, 1.3, .4, 1), opacity .15s; } .cls-cheer.on { opacity: 1; transform: none; } .cls-cheer i { width: 1.6em; height: 1.6em; border-radius: 50%; background: #ffc928 center/cover no-repeat; } .cls-cheer b { font-weight: 400; color: #e8263a; }'; document.head.appendChild(st); }
  const el = document.createElement('div'); el.className = 'cls-cheer'; el.innerHTML = '<i></i><span></span><b>GO!</b>'; document.body.appendChild(el); let Q = [], off = 0;
  return { el, say(name, rider) { name = String(name || '').slice(0, 12); Q = Q.filter((x) => x.name !== name).slice(-1); Q.push({ name, rider, at: performance.now() }); }, clear() { Q = []; off = 0; el.classList.remove('on'); },
    update(quiet) { const t = performance.now(); if (quiet) { if (off) { off = 0; el.classList.remove('on'); } return; } if (off && t > off) { off = 0; el.classList.remove('on'); el.dataset.t = t; } if (off || t - (+el.dataset.t || 0) < 400) return; Q = Q.filter((x) => t - x.at < 9000); const c = Q.shift(); if (!c) return; el.children[0].style.backgroundImage = `url(${head(c.rider)})`; el.children[1].textContent = c.name + ':'; off = t + 1900; el.classList.add('on'); } };
}

// the names over them: small, never more than three, gone at once when a question is up
export function makeTags() {
  if (!document.getElementById('clsTagCss')) { const st = document.createElement('style'); st.id = 'clsTagCss'; st.textContent = '.cls-tag { position: fixed; left: 0; top: 0; z-index: 6; pointer-events: none; font: 900 clamp(12px, 2.1vmin, 20px)/1 Nunito, system-ui, sans-serif; padding: .22em .5em .26em; border-radius: .5em; color: #fff; background: rgba(34, 28, 70, .78); white-space: nowrap; opacity: 0; transition: opacity .18s; will-change: transform; } .cls-tag.on { opacity: 1; }'; document.head.appendChild(st); }
  const L = [0, 1, 2].map(() => { const el = document.createElement('div'); el.className = 'cls-tag'; document.body.appendChild(el); return { el, i: -1, on: false, w: 0 }; });
  return { els: L, show(A) {
    const box = [], free = new Set(L); for (const a of A) { const t = L.find((x) => x.i === a.i && free.has(x)); if (t) { a.t = t; free.delete(t); } } for (const a of A) if (!a.t) { const t = [...free].find((x) => !x.on) || [...free][0]; if (!t) continue; free.delete(t); a.t = t; t.i = a.i; if (t.el.textContent !== a.name) { t.el.textContent = a.name; t.w = 0; } }
    for (const a of A) { const t = a.t; if (!t) continue; t.w ||= t.el.offsetWidth || 60; const h = 26, ok = a.x > t.w / 2 + 4 && a.x < innerWidth - t.w / 2 - 4 && !box.some((b) => Math.abs(b.x - a.x) < (b.w + t.w) / 2 + 4 && Math.abs(b.y - a.y) < h); if (ok) { box.push({ x: a.x, y: a.y, w: t.w }); t.el.style.transform = `translate(${a.x.toFixed(1)}px,${a.y.toFixed(1)}px) translate(-50%,-100%)`; } if (t.on !== ok) { t.on = ok; t.el.classList.toggle('on', ok); } }
    for (const t of free) if (t.on) { t.on = false; t.el.classList.remove('on'); } } };
}
