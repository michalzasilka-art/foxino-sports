// CLASS RACE, the board's arithmetic, for every new snow game (22 Dec 2026, C1): where each rider is right now although his phone speaks only four times a second and the Wi-Fi is
// late, and who is which place. No picture and no page in here, so Node can test it (the picture is mtb2cast.js). The timeline is the one of mtbcast.js (6 and 7 Dec 2026).
//   const L = makeLine({ start: 0, finish: 1699, questions: 14 });
//   L.add({ id, name, rider, helm }), L.remove(id), L.state(id, st), L.lost(id), L.back(id)
//   L.tick(r, dt) → r.s, r.v, r.now (the state at that moment), r.y                       // once a frame
//   L.order() → riders by place, L.gap(r) → seconds behind the first, L.results()                     L.near(r, 3) → the classmates nearest to him right now (for his phone)
// PLACES: by the race clock each phone sends (t, finT), and that clock hardly counts reading: 8 s instead of 2 s for every question costs over a minute on the wall, but only a few seconds
// of race. So the words decide, not how fast somebody reads. Two riders at different places on the trail are compared where both have been: the split time at the spot of the one behind,
// against the one who is farthest down the trail. That is how downhill races are timed.
// WHOSE CLOCK (23 Dec 2026, C5): the race clock starts for everybody with GO (L.go()). Two kinds of riders have a clock of their own (r.own), and the board puts a small clock beside their names:
//   'late'  = he joined the class later, or his phone was still loading at GO: his clock starts when he starts. He gets a place after his first answer, before that he is the last one
//   'again' = his phone was loaded again in the middle of the race: he starts at the top, and his clock goes on from where it stopped. The loading costs him nothing, but the first try counts, so
//             nobody wins by starting again with the answers in his head
// They may be far behind the others on the trail, so each of them is compared with every rider at the place where both have been (order()).
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
export const LOST_FOR = 120000;   // (ms without a word from his phone: he is out)

export function makeLine(o) {
  const start = o.start || 0, fin = o.finish, VMAX = o.vmax || 30, STEP = 5, now = o.now || (() => performance.now()), wall = o.wall || (() => Date.now()), R = new Map(); let n = 0;
  const L = { R, riding: false };
  const fresh = () => ({ buf: [], net: null, s: start, v: 0, y: 0, now: null, sp: [], t: 0, fin: false, finT: 0, pts: 0, right: 0, asked: 0, a: '', off: null, offW: 0, lastTp: 0, gapE: null, lateE: null, lateD: 0, dly: null, corr: 0, corrV: 0, vAvg: null, lost: 0, gone: false, place: 0, late: 0, own: '', slow: false, timed: false });
  L.add = (p) => { const name = String(p.name || 'Rider').slice(0, 12); let r = R.get(p.id); if (!r) { r = { id: p.id, i: n++, ...fresh(), slow: L.goT != null }; R.set(p.id, r);
    // (a phone that forgets who it was, a private window, comes back as somebody new: the same name while the first one is silent is the same pupil)
    const q = L.goT != null && [...R.values()].find((x) => x !== r && (x.lost || x.gone) && !x.fin && x.t > 0 && x.name.toLowerCase() === name.toLowerCase()); if (q) { again(r, q.t + q.late); q.gone = q.twin = true; } }
    r.name = name; r.rider = p.rider; r.helm = p.helm | 0; return r; };
  const again = (r, t) => { r.own = 'again'; r.late = t; };
  L.remove = (id) => R.delete(id); L.reset = () => { L.goT = null; for (const r of R.values()) Object.assign(r, fresh()); }; L.go = (slow) => { L.goT = now(); for (const id of slow || []) { const r = R.get(id); if (r) r.slow = true; } };   // (slow = the phones that were still loading at GO, the teacher's page knows them)
  L.lost = (id) => { const r = R.get(id); if (r && !r.gone && !r.lost && !r.fin) r.lost = now(); }; L.back = (id) => { const r = R.get(id); if (r) { r.lost = 0; r.gone = r.twin = false; } };

  // a word from a phone. When was it true? tp = the phone's own clock; the smallest (arrival - tp) seen is the difference of the clocks plus the quickest trip, so a word that waited in the Wi-Fi counts as old
  L.state = (id, f) => {
    const r = R.get(id); if (!r || !f || !Number.isFinite(f.s)) return null; const at = now(); let T = at;
    if (typeof f.tp === 'number') { if (r.lastTp && f.tp <= r.lastTp && f.tp > r.lastTp - 60000) return null; if (r.lastTp && f.tp < r.lastTp - 60000) r.off = null; r.lastTp = f.tp; const w = wall(), d = w - f.tp; r.off = r.off == null ? d : Math.min(d, r.off + (w - (r.offW || w)) * 0.002); r.offW = w; T -= Math.max(0, d - r.off); }
    r.lost = 0; r.gone = r.twin = false; const B = r.buf, last = B[B.length - 1], was = r.net; if (last && T <= last.T) T = last.T + 1;
    if (last && f.s < last.s && (f.s < last.s - 30 || (Number.isFinite(f.t) && f.t < r.t - 3))) { if (L.goT != null && !r.fin && r.t > 0) again(r, r.late + r.t); B.length = 0; r.sp = []; r.s = f.s; r.corr = r.corrV = 0; }   // (his phone was loaded again: he starts at the top)
    if (last && B.length && T > last.T) { const h = (T - last.T) / 1000, v = (f.s - last.s) / h; if (v >= 0 && v <= VMAX) r.vAvg = r.vAvg == null ? v : r.vAvg + (v - r.vAvg) * (1 - Math.exp(-h / 6)); }
    B.push({ T, s: f.s, v: f.fin && (f.vv || 0) < 0.3 ? 0 : f.vv || 0, y: f.y, ct: f.ct, clip: f.clip, f }); while (B.length > 3 && B[1].T < at - 4000) B.shift();
    if (r.lastT != null) { const g = cl(T - r.lastT, 0, 2000); r.gapE = r.gapE == null ? g : r.gapE + (g - r.gapE) * 0.08; } r.lastT = T;
    const late = Math.max(0, at - T); r.lateE = r.lateE == null ? late : r.lateE + (late - r.lateE) * 0.08; r.lateD += (Math.abs(late - r.lateE) - r.lateD) * 0.08;
    if (!r.timed && L.goT != null && f.t > 0) { r.timed = true; if (!r.own && f.s < start + 60 && !f.a && (T - L.goT) / 1000 - f.t > (r.slow ? 5 : 20)) r.own = 'late'; }   // (about three seconds from GO on the board to the first metre are normal, a weak phone that was ready needs up to ten: he is not late. Only before the first question: later the time he read is in it)
    // his split times, every 5 m
    if (Number.isFinite(f.t)) { const s0 = was && B.length > 1 ? was.s : start, t0 = was && B.length > 1 ? r.t : 0; for (let k = Math.max(0, Math.floor((s0 - start) / STEP) + 1); start + k * STEP <= f.s && k < 4000; k++) r.sp[k] = t0 + (f.t - t0) * cl((start + k * STEP - s0) / Math.max(0.01, f.s - s0), 0, 1); r.t = f.t; }
    r.pts = f.pts ?? r.pts; r.right = f.right ?? r.right; r.asked = f.asked ?? r.asked; r.a = f.a ?? r.a; if (f.fin && !r.fin) { r.fin = true; r.finT = f.finT || r.t; r.finW = at; } r.net = f; return { r, was, T };
  };

  // the speed along the trail at word j, from the places round it: never negative, never more than three times the slower side, so the curve cannot overshoot (Fritsch-Carlson)
  const tan = (B, j) => { const p = B[j - 1], c = B[j], q = B[j + 1], a = p && c.T - p.T >= 40 ? (c.s - p.s) / (c.T - p.T) * 1000 : null, b = q && q.T - c.T >= 40 ? (q.s - c.s) / (q.T - c.T) * 1000 : null; if (a == null && b == null) return Math.min(VMAX, c.v); if (a == null) return cl(b, 0, VMAX); if (b == null) return cl(q ? a : c.v, 0, VMAX); return a <= 0 || b <= 0 ? 0 : Math.min(VMAX, (a + b) / 2, 3 * Math.min(a, b)); };
  L.sample = (r, T) => {
    const B = r.buf; let i = B.length - 1; if (i < 0) return null; while (i > 0 && B[i].T > T) i--; const a = B[i], b = B[i + 1], out = { s: a.s, v: a.v, y: a.y, ct: a.ct, f: a.f }; if (T <= a.T) return out; if (a.ct != null) out.ct = a.ct + (a.f.cs || 0) * Math.min((T - a.T) / 1000, 1.5);
    if (b) { const h = (b.T - a.T) / 1000, u = (T - a.T) / (b.T - a.T), u2 = u * u, u3 = u2 * u, ma = tan(B, i), mb = tan(B, i + 1); out.s = cl((2 * u3 - 3 * u2 + 1) * a.s + (u3 - 2 * u2 + u) * h * ma + (3 * u2 - 2 * u3) * b.s + (u3 - u2) * h * mb, Math.min(a.s, b.s), Math.max(a.s, b.s)); out.v = cl(((6 * u2 - 6 * u) * (a.s - b.s) + (3 * u2 - 4 * u + 1) * h * ma + (3 * u2 - 2 * u) * h * mb) / h, 0, VMAX); if (a.f.air && b.f.air && a.y != null && b.y != null) out.y = a.y + (b.y - a.y) * u; if (a.clip === b.clip && a.ct != null && b.ct >= a.ct) out.ct = a.ct + (b.ct - a.ct) * u; return out; }
    // nothing newer: on at his speed, and after a second and a half at his usual pace, for his phone rides on without the Wi-Fi. Never over the finish by guess
    const h = (T - a.T) / 1000, on = a.f.fin ? 0 : a.f.q ? a.v : r.vAvg ?? a.v; out.v = h < 1.5 ? a.v : on; out.s = a.s + a.v * Math.min(h, 1.5) + Math.max(0, Math.min(h, 60) - 1.5) * on; if (!a.f.fin) out.s = Math.min(out.s, Math.max(a.s, fin - 6)); return out;
  };
  // where the board draws him: a little in the past (so there is nearly always a word on both sides), and a wrong guess melts away instead of jumping
  L.tick = (r, dt) => {
    if (!r.buf.length) return r; const want = cl((r.gapE ?? 250) * 1.15 + (r.lateE || 0) + 2.5 * (r.lateD || 0), 160, 700); r.dly = r.dly == null ? want : r.dly + cl(want - r.dly, -120 * dt, 120 * dt);
    const p = L.sample(r, now() - r.dly), s0 = r.s; if (r.seen == null || p.s < s0 - 25 || p.s > s0 + 60) { r.seen = 1; r.corr = 0; r.s = p.s; } else { const e = p.s - (s0 + p.v * dt); r.s = Math.max(s0, s0 + p.v * dt + e * (1 - Math.exp(-7 * dt))); } r.v = dt > 0 ? cl((r.s - s0) / dt, 0, VMAX * 1.5) : p.v; r.y = p.y; r.ct = p.ct; r.now = p.f; return r;
  };

  // ---- the places
  const raw = (r, s) => { if (r.fin && s >= fin) return r.finT; const x = cl((s - start) / STEP, 0, 1e6), i = Math.floor(x), a = r.sp[i] ?? (i <= 0 ? 0 : null), b = r.sp[i + 1]; if (a == null) return r.t; return b == null ? a + (r.net && r.net.s > start + i * STEP ? (r.t - a) * cl((s - start - i * STEP) / Math.max(0.01, r.net.s - start - i * STEP), 0, 1) : 0) : a + (b - a) * (x - i); };
  const far = (r) => (r.fin ? fin : r.net ? Math.min(fin, r.net.s) : start), time = L.time = (r) => (r.fin ? r.finT : r.t) + r.late, split = (r, s) => raw(r, s) + r.late;
  const waits = (r) => !r.fin && L.goT != null && now() - L.goT > 8000 && (!r.timed || (r.own === 'late' && !r.a));   // (still loading, or late and before his first answer: no place yet, he is listed last)
  const less = (q, r) => { const s = Math.min(far(q), far(r)); return split(q, s) - split(r, s); };   // (seconds by which q is quicker (-) or slower (+) than r, where both have been)
  L.order = () => {
    const all = [...R.values()].filter((r) => !r.gone), W = all.filter(waits).sort((a, b) => a.i - b.i); let A = all.filter((r) => !waits(r)), O = A.filter((r) => r.own); if (O.length < A.length) A = A.filter((r) => !r.own); else O = [];
    let lead = null; for (const r of A) if (!lead || far(r) > far(lead) || (far(r) === far(lead) && time(r) < time(lead))) lead = r; for (const r of A) { r.key = r === lead ? 0 : time(r) - split(lead, far(r)); r.rank = r.key + (r.fin ? 0 : 0.05 * (r.place || 0)); } A.sort((a, b) => (a.rank - b.rank) || (far(b) - far(a)) || (a.i - b.i)); const top = A.length ? A[0].key : 0;   // (0.05 s per place: two who ride side by side do not change places every second)
    for (const r of O) { r.key = time(r) - split(lead, far(r)); r.rank = A.filter((q) => less(q, r) + (r.fin && q.fin || !r.place ? 0 : q.place < r.place ? -0.05 : 0.05) <= 0).length; } O.sort((a, b) => (a.rank - b.rank) || less(a, b) || (a.i - b.i)).reverse().forEach((r) => A.splice(r.rank, 0, r));   // (a clock of his own: as many are before him as were quicker where he is now)
    A.push(...W); A.forEach((r, i) => { r.place = i + 1; r.gap = Math.max(0, (r.key || 0) - top); r.wait = i >= A.length - W.length; }); if (O.length) { let g = 0; A.forEach((r, i) => { if (r.own && !r.wait) { const q = A.slice(i + 1).find((x) => !x.own && !x.wait); r.gap = Math.max(g, q ? Math.min(r.gap, q.gap) : r.gap); } g = r.gap; }); } return A; };   // (the gap written beside a clock of his own fits between his neighbours')
  // the nearest to him: where each one must be by now. Those in front count more, he does not see behind him; whoever was near stays, until somebody is clearly nearer. o.like(q, d, picked) = metres of advantage
  L.near = (r, n = 3, o = {}) => { const t = now(), at = (q) => (q.net ? q.net.s + (q.net.vv || 0) * cl((t - q.lastT) / 1000, 0, 1) : start), s = at(r), was = r.nearIds || []; const A = [...R.values()].filter((q) => q !== r && !q.gone && !q.lost && (!q.net || q.fin || t - q.lastT < (o.stale || 2200))).map((q) => { const d = at(q) - s; return { q, d, k: (d >= -1 ? Math.abs(d) : 8 - 2 * d) - (was.includes(q.id) ? o.keep ?? 7 : 0) + ((q.i - r.i + 40) % 40) * 0.01 }; }).filter((x) => x.d > -(o.back || 12) && x.d < (o.ahead || 70)), out = []; while (out.length < n && A.length) { let b = 0, k = 1e9; A.forEach((x, i) => { const v = x.k - (o.like ? o.like(x.q, x.d, out) : 0); if (v < k) { k = v; b = i; } }); out.push(A.splice(b, 1)[0].q); } r.nearIds = out.map((q) => q.id); return out; };
  L.riding = () => [...R.values()].filter((r) => !r.gone && !r.fin).length;   // (how many are still on the way)
  L.check = () => { const t = now(); for (const r of R.values()) if (r.lost && !r.gone && t - r.lost > LOST_FOR) r.gone = true; const A = [...R.values()].filter((r) => !r.gone); return A.length > 0 && A.every((r) => r.fin); };   // (true: everybody is home)
  L.progress = (r) => +cl((far(r) - start) / (fin - start), 0, 1).toFixed(3);
  // whoever is still on the way when the teacher ends the race comes after those who are home
  L.results = () => { const A = L.order(), home = A.filter((r) => r.fin).sort((a, b) => time(a) - time(b)), rest = A.filter((r) => !r.fin), out = [...R.values()].filter((r) => r.gone && !r.twin); return [...home, ...rest, ...out].map((r, i) => ({ id: r.id, name: r.name, rider: r.rider, helm: r.helm, place: i + 1, time: r.fin ? +time(r).toFixed(2) : null, own: r.own, right: r.right, asked: o.questions || r.asked, pts: r.pts })); };
  return L;
}
