// The stadium track of Tennis and Penalties, made in code, no downloads, nothing borrowed (23 Dec 2026, C3). Bright where the bike's and the Halfpipe's are dark: D major, 150 beats a minute,
// stamping feet and clapping hands from the stand, a bouncing bass, brass that answers, a tune to sing along. Eight bars that go round; the layers come in with the streak.
//   import { renderStadium } from './toymusic3.js?v=1';   import { makeTrack } from './toymusic2.js?v=1';      // the player is the Halfpipe's: same length of a bar, same layers
//   const M = makeTrack(A, out, renderStadium(rnd));       // M.set({ streak, slow, kmh, ask }), M.hit(k), M.end(), M.stop()
const BPM = 150, BAR = 240 / BPM, BARS = 8, LEN = BAR * BARS, S16 = BAR / 16, RD = 32000, RT = 24000, TAU = 6.283185307, HZ = (m) => 440 * Math.pow(2, (m - 69) / 12), cl = (v, a, b) => Math.max(a, Math.min(b, v));

export function renderStadium(rnd = Math.random) {
  const N = () => rnd() * 2 - 1, make = (rate, sec, f) => { const n = Math.floor(sec * rate), d = new Float32Array(n), e = Math.floor(0.004 * rate); for (let i = 0; i < n; i++) d[i] = f(i / rate, i) * Math.min(1, (n - i) / e); return d; };
  const loop = (rate) => { const d = new Float32Array(Math.round(LEN * rate)), n = d.length; return { d, put(src, step, g) { let at = Math.round(step * S16 * rate) % n; for (let i = 0; i < src.length; i++) { d[at] += src[i] * g; if (++at === n) at = 0; } } }; };
  let hp = 0, lp = 0; const high = (c) => { const w = N(); hp += c * (w - hp); return w - hp; }, low = (c) => { lp += c * (N() - lp); return lp; };
  // ---- the stand: a hundred feet, a hundred hands (many small knocks a few hundredths apart), over a real drum
  const kick = make(RD, 0.3, (t) => { const f = 50 * t + (140 / 32) * (1 - Math.exp(-32 * t)); return Math.tanh(1.9 * Math.sin(TAU * f) * Math.exp(-t * 10)) + 0.4 * high(0.5) * Math.exp(-t * 420); });
  const many = (sec, n, spread, one) => { const d = new Float32Array(Math.floor(sec * RD)); for (let k = 0; k < n; k++) { const at = Math.floor(Math.abs(N() + N()) * 0.5 * spread * RD), g = 0.5 + 0.5 * rnd(), h = one(); for (let i = 0; i < h.length && at + i < d.length; i++) d[at + i] += h[i] * g; } return d; };
  const foot = () => { const f0 = 70 + 40 * rnd(); return make(RD, 0.14, (t) => Math.sin(TAU * f0 * t) * Math.exp(-t * 34) + 0.5 * low(0.12) * Math.exp(-t * 40)); }, hand = () => { const c = 0.28 + 0.3 * rnd(), q = 90 + 60 * rnd(); return make(RD, 0.07, (t) => high(c) * Math.exp(-t * q) * Math.min(1, t * 2500)); };
  const stomp = many(0.24, 16, 0.03, foot), clap = many(0.2, 22, 0.028, hand), snap = make(RD, 0.16, (t) => 0.7 * high(0.24) * Math.exp(-t * 26) + 0.5 * Math.sin(TAU * (190 * t + 0.9 * (1 - Math.exp(-70 * t)))) * Math.exp(-t * 32));
  const hat = make(RD, 0.045, (t) => high(0.74) * Math.exp(-t * 105)), shake = make(RD, 0.07, (t) => high(0.66) * Math.sin(Math.min(1, t * 28) * 1.57) * Math.exp(-t * 42)), tamb = make(RD, 0.16, (t) => (high(0.7) * 0.6 + 0.25 * Math.sin(TAU * 6100 * t) + 0.2 * Math.sin(TAU * 8300 * t)) * Math.exp(-t * 24)), crash = make(RD, 1.6, (t) => high(0.5) * (0.7 * Math.exp(-t * 2.9) + 0.5 * Math.exp(-t * 14)));
  const D1 = loop(RD), D2 = loop(RD);
  for (let b = 0; b < BARS; b++) {
    const s = b * 16, last = b === 7, mid = b === 3;
    for (const k of b % 2 ? [0, 6, 8, 11] : [0, 8, 10]) if (!(last && k > 7)) { D1.put(kick, s + k, k ? 0.8 : 0.95); D1.put(stomp, s + k, 0.35); }
    if (!last) for (const k of [4, 12]) { D1.put(clap, s + k, 0.8); D1.put(snap, s + k, 0.55); } if (mid) { D1.put(clap, s + 14, 0.7); D1.put(clap, s + 15, 0.5); }
    if (last) { D1.put(clap, s + 4, 0.85); D1.put(snap, s + 4, 0.6); for (const k of [8, 10, 12, 13, 14]) { D1.put(clap, s + k, 0.75); D1.put(stomp, s + k, 0.45); } }   // (the end of the round: clap, clap, clap-clap-clap)
    for (let k = 0; k < 16; k += 2) D1.put(hat, s + k, k % 4 ? 0.34 : 0.18);
    for (let k = 0; k < 16; k++) D2.put(shake, s + k, [0.24, 0.13, 0.3, 0.15][k % 4] * (0.9 + 0.2 * rnd())); for (const k of [2, 6, 10, 14]) D2.put(tamb, s + k, 0.2); if (b === 0 || b === 4) D2.put(crash, s, 0.3);
  }
  // ---- the notes: D D G A · D Bm G A
  const ROOT = [38, 38, 43, 45, 38, 35, 43, 45], MIN = [0, 0, 0, 0, 0, 1, 0, 0], third = (b) => (MIN[b] ? 3 : 4), BASS = loop(RT), RIFF = loop(RT), LEAD = loop(RT);
  const bs = {}, bass = (m, sec) => bs[[m, sec]] || (bs[[m, sec]] = pull(m, sec)), pull = (m, sec) => { const f = HZ(m); let p = rnd(), a = 0, b = 0, u = 0; return make(RT, sec, (t) => { p += f / RT; p -= p | 0; u += f / RT; const c = cl(TAU * (1500 * Math.exp(-t * 15) + 260) / RT, 0.02, 0.8); a += c * ((p < 0.5 ? 0.7 : -0.7) + (2 * p - 1) * 0.4 - a); b += c * (a - b); return (b * 0.9 + 0.5 * Math.sin(TAU * u)) * Math.min(1, t * 400) * Math.exp(-t * 2.4) * Math.min(1, (sec - t) * 120); }); };
  for (let b = 0; b < BARS; b++) { const r = ROOT[b] > 40 ? ROOT[b] - 12 : ROOT[b], nx = ROOT[(b + 1) % 8] > 40 ? ROOT[(b + 1) % 8] - 12 : ROOT[(b + 1) % 8]; for (const [k, up, l, g] of [[0, 0, 0.17, 1], [3, 12, 0.09, 0.7], [4, 0, 0.12, 0.8], [6, 12, 0.14, 0.9], [8, 0, 0.17, 0.95], [11, 12, 0.09, 0.7], [12, 7, 0.13, 0.85], [14, 0, 0.13, 0.85]]) BASS.put(bass(k === 14 && nx !== r ? nx + (nx < r ? 2 : -2) : r + up, l), b * 16 + k, 0.55 * g); }
  // ---- the brass: three horns, a hard edge that opens with a small swell
  const kept = {}, horn = (m, sec, k = 1) => kept[[m, sec.toFixed(2), k]] || (kept[[m, sec.toFixed(2), k]] = blow(m, sec, k)), blow = (m, sec, k) => { const fs = [HZ(m), HZ(m) * 1.004, HZ(m) * 0.997], ph = [rnd(), rnd(), rnd()]; let a = 0, b = 0; return make(RT, sec, (t) => { const v = 1 + 0.005 * Math.sin(TAU * 5.4 * t) * Math.min(1, t * 4); let x = 0; for (let i = 0; i < 3; i++) { ph[i] += fs[i] * v / RT; ph[i] -= ph[i] | 0; x += 2 * ph[i] - 1; } const c = cl(TAU * (500 + 3100 * k * Math.min(1, t * 32) * (0.45 + 0.55 * Math.exp(-t * 7))) / RT, 0.02, 0.85); a += c * (x * 0.42 - a); b += c * (a - b); return b * Math.min(1, t * 130) * Math.min(1, (sec - t) * 45); }); };
  for (let b = 0; b < BARS; b++) { const r = ROOT[b] + (ROOT[b] > 40 ? 12 : 24), ch = [0, third(b), 7]; for (const [k, l, g] of b % 4 === 3 ? [[0, 0.1, 0.9], [2, 0.1, 0.8], [4, 0.3, 1], [10, 0.1, 0.8], [12, 0.3, 1]] : [[2, 0.1, 0.8], [3, 0.1, 0.7], [6, 0.2, 1], [11, 0.1, 0.8], [14, 0.12, 0.9]]) for (const n of ch) RIFF.put(horn(r + n, l), b * 16 + k, 0.17 * g); }
  // ---- the tune: [sixteenth, note, how long]
  const TUNE = [[[0, 78, 3], [3, 78, 3], [6, 81, 4], [10, 78, 2], [12, 76, 4]], [[0, 74, 6], [8, 69, 3], [11, 71, 3], [14, 74, 2]], [[0, 71, 3], [3, 74, 3], [6, 79, 4], [10, 78, 2], [12, 74, 4]], [[0, 76, 8], [10, 76, 2], [12, 78, 2], [14, 79, 2]], [[0, 81, 3], [3, 81, 3], [6, 86, 4], [10, 81, 2], [12, 78, 4]], [[0, 78, 6], [8, 74, 3], [11, 76, 3], [14, 78, 2]], [[0, 79, 3], [3, 78, 3], [6, 76, 4], [10, 74, 2], [12, 71, 4]], [[0, 73, 4], [4, 76, 4], [8, 81, 7]]];
  TUNE.forEach((B, b) => B.forEach(([k, m, n]) => { const L = n * S16 * 0.93, f = HZ(m); LEAD.put(horn(m, L, 1.2), b * 16 + k, 0.26); let p = 0; LEAD.put(make(RT, L, (t) => { p += f * 2 * (1 + 0.004 * Math.sin(TAU * 6 * t)) / RT; return Math.sin(TAU * p) * Math.min(1, t * 60) * Math.min(1, (L - t) * 40) * 0.5; }), b * 16 + k, 0.12); }));
  // the end: D major, wide, everybody claps once
  const END = new Float32Array(Math.floor(2 * RT)); [[26, 1], [38, 0.9], [50, 0.6], [57, 0.6], [62, 0.6], [66, 0.6], [69, 0.5], [74, 0.55]].forEach(([m, g]) => { const h = horn(m, 1.9, 1.1); for (let i = 0; i < h.length; i++) END[i] += 0.16 * g * h[i] * Math.exp(-i / RT * 1.3); });
  const even = (d, rms) => { let s = 0, p = 0; for (const v of d) { s += v * v; p = Math.max(p, Math.abs(v)); } const g = Math.min(rms / Math.sqrt(s / d.length), 1.3 / p); for (let i = 0; i < d.length; i++) d[i] *= g; return d; };
  even(D1.d, 0.19); even(D2.d, 0.05); even(BASS.d, 0.19); even(RIFF.d, 0.1); even(LEAD.d, 0.12); even(crash, 0.1); even(END, 0.2);
  return { rate: { drums: RD, more: RD, bass: RT, riff: RT, lead: RT, crash: RD, kick: RD, end: RT }, drums: D1.d, more: D2.d, bass: BASS.d, riff: RIFF.d, lead: LEAD.d, crash, kick, end: END };
}
