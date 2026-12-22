// The hard track of the Halfpipe, made in code, no downloads, nothing borrowed (22 Dec 2026, C3). Its own thing beside the Mountain Bike's (toymusic.js, which Michal likes and which
// is not touched): 150 beats a minute in half time, so it falls heavily instead of running; D minor with a dark half step; a growling bass that bends its own filter, a big clap on three,
// rattling triplet hats, short stabs, a siren of a lead. Eight bars that go round. The layers come in with the streak, slow motion sinks it, the landing drops it back on the one.
// Worked out once as plain numbers, then five loops run by themselves: a slow frame can never make the beat stumble.
//   import { makeTrack, renderTrack } from '../toy/toymusic2.js?v=1';
//   const RAW = renderTrack(rnd); const M = makeTrack(A, out, RAW);      // the same calls as toymusic.js: M.set({ streak, slow, kmh, ask }), M.hit(k), M.end(), M.stop()
export const BPM = 150, BAR = 240 / BPM, BARS = 8;
const LEN = BAR * BARS, S16 = BAR / 16, RD = 32000, RT = 24000, TAU = 6.283185307, HZ = (m) => 440 * Math.pow(2, (m - 69) / 12), cl = (v, a, b) => Math.max(a, Math.min(b, v));

export function renderTrack(rnd = Math.random) {
  const N = () => rnd() * 2 - 1, make = (rate, sec, f) => { const n = Math.floor(sec * rate), d = new Float32Array(n), e = Math.floor(0.004 * rate); for (let i = 0; i < n; i++) d[i] = f(i / rate, i) * Math.min(1, (n - i) / e); return d; };
  const loop = (rate) => { const d = new Float32Array(Math.round(LEN * rate)), n = d.length; return { d, put(src, step, g) { let at = Math.round(step * S16 * rate) % n; for (let i = 0; i < src.length; i++) { d[at] += src[i] * g; if (++at === n) at = 0; } } }; };
  // ---- the kit: a long booming kick, a clap over a snare, dry hats, a steel hit
  let hp = 0, lp = 0; const high = (c) => { const w = N(); hp += c * (w - hp); return w - hp; }, low = (c) => { lp += c * (N() - lp); return lp; };
  const kick = make(RD, 0.42, (t) => { const f = 43 * t + (170 / 34) * (1 - Math.exp(-34 * t)); return Math.tanh(2.2 * Math.sin(TAU * f) * Math.exp(-t * 6.2)) + 0.6 * high(0.45) * Math.exp(-t * 500); });
  const clap = make(RD, 0.3, (t) => { let e = 0; for (const a of [0, 0.011, 0.023]) if (t >= a) e = Math.max(e, Math.exp(-(t - a) * 90)); return 0.75 * high(0.3) * (e * 0.8 + 0.5 * Math.exp(-t * 15)) + 0.75 * Math.sin(TAU * (168 * t + 1.6 * (1 - Math.exp(-50 * t)))) * Math.exp(-t * 19) + 0.2 * low(0.5) * Math.exp(-t * 22); });
  const hat = make(RD, 0.04, (t) => high(0.78) * Math.exp(-t * 120)), open = make(RD, 0.24, (t) => high(0.72) * Math.exp(-t * 13) * Math.min(1, t * 300));
  const crash = make(RD, 1.7, (t) => high(0.52) * (0.7 * Math.exp(-t * 2.7) + 0.5 * Math.exp(-t * 14)) * (1 + 0.14 * Math.sin(TAU * 6.1 * t)));
  const steel = make(RD, 0.3, (t) => (0.5 * Math.sin(TAU * 611 * t) + 0.4 * Math.sin(TAU * 1013 * t) + 0.3 * Math.sin(TAU * 1787 * t) + 0.25 * high(0.6)) * Math.exp(-t * 17));
  const D1 = loop(RD), D2 = loop(RD);
  for (let b = 0; b < BARS; b++) {
    const s = b * 16, last = b === 7, mid = b === 3;
    for (const [k, g] of [[[0, 1], [3, 0.7], [10, 0.92]], [[0, 1], [6, 0.8], [11, 0.85], [14, 0.6]]][b % 2]) if (!(last && k > 8)) D1.put(kick, s + k, 0.95 * g);
    D1.put(clap, s + 8, 0.95); if (mid) for (let i = 0; i < 6; i++) D1.put(clap, s + 12 + i * 2 / 3, 0.25 + 0.1 * i); if (last) for (let i = 0; i < 8; i++) D1.put(i < 6 ? clap : kick, s + 10 + i * 0.75, 0.3 + 0.07 * i);
    for (let k = 0; k < 16; k += 2) D1.put(hat, s + k, k % 4 ? 0.34 : 0.2);
    for (let k = 1; k < 16; k += 2) D2.put(hat, s + k, 0.16 + 0.05 * rnd()); for (const t0 of b % 2 ? [6, 13] : [14]) for (let i = 0; i < 6; i++) D2.put(hat, s + t0 + i / 3, 0.12 + 0.045 * i);   // (the rattle: six in the time of two)
    D2.put(open, s + 4, 0.2); D2.put(open, s + 12, 0.24); for (const k of [[5], [2, 13], [7], [5, 15]][b % 4]) D2.put(steel, s + k, 0.13); if (b === 0 || b === 4) D2.put(crash, s, 0.32);
  }
  // ---- the growl: two saws and a square through a low-pass with a peak, whose opening goes up and down n times in the note; a sine an octave below holds it up
  const ROOT = [38, 38, 34, 36, 38, 38, 41, 39];
  const growl = (m, steps, n, top) => { const f = HZ(m), L = steps * S16; let p = rnd(), q = rnd(), a = 0, b = 0, u = 0; return make(RT, L * 0.97, (t) => { p += f / RT; q += f * 1.009 / RT; u += f * 0.5 / RT; p -= p | 0; q -= q | 0; const x = (2 * p - 1) * 0.6 + (2 * q - 1) * 0.6 + (p < 0.5 ? 0.4 : -0.4), w = n ? 0.5 - 0.5 * Math.cos(TAU * n * t / L) : Math.exp(-t * 9), c = cl(TAU * (170 + top * w * w) / RT, 0.02, 0.9); b += c * a; const h = x - b - 0.42 * a; a += c * h; return (Math.tanh(1.5 * b + 0.5 * a) * 0.62 + 0.5 * Math.sin(TAU * u * 2) * Math.exp(-t * 0.6)) * Math.min(1, t * 260) * Math.min(1, (L * 0.97 - t) * 90); }); };
  const BASS = loop(RT), RIFF = loop(RT), LEAD = loop(RT);
  // [sixteenth, how long, half steps up, how often the filter opens, how far]
  const BP = [[[0, 3, 0, 1, 1900], [3, 3, 0, 2, 2600], [6, 2, 12, 1, 1500], [8, 4, 0, 3, 2900], [12, 2, 0, 1, 1700], [14, 2, 12, 2, 2400]], [[0, 4, 0, 4, 2700], [4, 2, 0, 1, 1500], [6, 2, 1, 1, 1800], [8, 6, 0, 6, 3300], [14, 2, 10, 0, 2600]], [[0, 6, 0, 3, 2300], [6, 2, 12, 1, 2000], [8, 3, 0, 1, 2200], [11, 3, 0, 2, 2900], [14, 2, 7, 1, 1900]], [[0, 3, 0, 1, 2100], [3, 3, 0, 1, 2500], [6, 2, 0, 1, 2900], [8, 8, 0, 8, 3500]]];
  for (let b = 0; b < BARS; b++) for (const [k, l, up, n, top] of BP[b % 4]) BASS.put(growl(ROOT[b] + up, l, n, top), b * 16 + k, 0.6);
  // ---- the stabs: three short saws close together, hard and dry
  const stab = (m, sec, bright, drop) => { const fs = [HZ(m), HZ(m) * 1.007, HZ(m) * 0.994], ph = [rnd(), rnd(), rnd()]; let a = 0, b = 0; return make(RT, sec, (t) => { let x = 0; for (let i = 0; i < 3; i++) { ph[i] += fs[i] / RT; ph[i] -= ph[i] | 0; x += 2 * ph[i] - 1; } const c = cl(TAU * (bright * Math.exp(-t * drop) + 260) / RT, 0.02, 0.85); a += c * (x * 0.45 - a); b += c * (a - b); return b * Math.min(1, t * 500); }); };
  const RP = [[0, 0], [3, 0], [6, 12], [7, 0], [10, 1], [12, 0], [14, 10]], RP2 = [[0, 12], [2, 12], [3, 10], [6, 7], [8, 12], [11, 13], [12, 12], [14, 7]];
  for (let b = 0; b < BARS; b++) for (const [k, up] of b % 2 ? RP2 : RP) { RIFF.put(stab(ROOT[b] + 24 + up, 0.17, 3600, 17), b * 16 + k, k % 4 ? 0.3 : 0.4); if (k === 0 || k === 6) RIFF.put(stab(ROOT[b] + 31 + up, 0.17, 3200, 17), b * 16 + k, 0.24); }
  // ---- the siren: a lead that slides into every note, with a fifth under it
  const TUNE = [[[0, 74, 7], [8, 77, 4], [12, 75, 4]], [[0, 74, 10], [12, 69, 4]], [[0, 70, 7], [8, 74, 8]], [[0, 72, 6], [6, 76, 2], [8, 79, 8]], [[0, 81, 7], [8, 77, 4], [12, 79, 4]], [[0, 74, 12], [12, 77, 4]], [[0, 77, 6], [6, 81, 2], [8, 84, 8]], [[0, 82, 7], [8, 75, 8]]]; let from = 62;
  TUNE.forEach((B, b) => B.forEach(([k, m, n]) => { const f1 = HZ(m), f0 = HZ(from); from = m; const L = n * S16 * 0.96; let p = 0, q = 0.3, r = 0.6, a = 0; LEAD.put(make(RT, L, (t) => { const f = (f1 + (f0 - f1) * Math.exp(-t * 26)) * (1 + 0.007 * Math.sin(TAU * 6.2 * t) * Math.min(1, t * 4)); p += f / RT; q += f * 1.008 / RT; r += f * 0.6674 / RT; p -= p | 0; q -= q | 0; r -= r | 0; const x = (2 * p - 1) * 0.5 + (2 * q - 1) * 0.4 + (2 * r - 1) * 0.28; a += 0.5 * (x - a); return Math.tanh(1.3 * a) * Math.min(1, t * 140) * (0.62 + 0.38 * Math.exp(-t * 5)) * Math.min(1, (L - t) * 40); }), b * 16 + k, 0.24); }));
  // the end: D major at last, wide, with the big drum
  const END = new Float32Array(Math.floor(2.1 * RT)); [[26, 1.1], [38, 0.9], [45, 0.6], [50, 0.6], [54, 0.55], [57, 0.5], [62, 0.5], [66, 0.35]].forEach(([m, g]) => { const f = HZ(m); let p = rnd(), q = rnd(), a = 0, b = 0; for (let i = 0; i < END.length; i++) { const t = i / RT; p += f / RT; q += f * 1.007 / RT; p -= p | 0; q -= q | 0; const c = cl(TAU * (3600 * Math.exp(-t * 2) + 300) / RT, 0.02, 0.85); a += c * ((2 * p - 1) + 0.8 * (2 * q - 1) - a); b += c * (a - b); END[i] += 0.12 * g * b * Math.exp(-t * 1.6) * Math.min(1, (2.1 - t) * 8) * Math.min(1, t * 300); } });
  const even = (d, rms) => { let s = 0, p = 0; for (const v of d) { s += v * v; p = Math.max(p, Math.abs(v)); } const g = Math.min(rms / Math.sqrt(s / d.length), 1.3 / p); for (let i = 0; i < d.length; i++) d[i] *= g; return d; };
  even(D1.d, 0.2); even(D2.d, 0.055); even(BASS.d, 0.2); even(RIFF.d, 0.1); even(LEAD.d, 0.12); even(crash, 0.1); even(END, 0.2);
  return { rate: { drums: RD, more: RD, bass: RT, riff: RT, lead: RT, crash: RD, kick: RD, end: RT }, drums: D1.d, more: D2.d, bass: BASS.d, riff: RIFF.d, lead: LEAD.d, crash, kick, end: END };
}

const LAYERS = ['drums', 'bass', 'more', 'riff', 'lead'], MIX = { drums: 0.72, bass: 0.56, more: 0.8, riff: 0.62, lead: 0.52 };

// the player works like the bike's (toymusic.js): five loops that start in the same instant, one low-pass over all of them
export function makeTrack(A, out, RAW, o = {}) {
  const B = {}, gain = (v, d) => { const g = A.createGain(); g.gain.value = v; g.connect(d); return g; }, to = (p, v, t) => p.setTargetAtTime(v, A.currentTime, t);
  for (const k of Object.keys(RAW)) if (k !== 'rate') { const b = B[k] = A.createBuffer(1, RAW[k].length, RAW.rate[k]); b.getChannelData(0).set(RAW[k]); }
  const all = gain(0, out), F = A.createBiquadFilter(); F.type = 'lowpass'; F.frequency.value = 900; F.Q.value = 1.1; F.connect(all); const hits = gain(0.34, out), L = {}; for (const k of LAYERS) L[k] = gain(0, F);
  const vol = o.vol ?? 0.5; let take = null, t0 = 0, low = 0, lastHit = -9, on = false;
  function begin(bar, when) { drop(0.012); const g = {}, src = []; for (const k of LAYERS) { const s = A.createBufferSource(); s.buffer = B[k]; s.loop = true; g[k] = gain(1, L[k]); s.connect(g[k]); s.start(when, bar * BAR); src.push(s); } take = { g, src }; t0 = when - bar * BAR; }
  function drop(sec) { if (!take) return; const t = A.currentTime, old = take; take = null; for (const k of LAYERS) { old.g[k].gain.setValueAtTime(1, t); old.g[k].gain.linearRampToValueAtTime(0, t + sec); } for (const s of old.src) s.stop(t + sec + 0.02); }
  const shot = (k, g, rate = 1) => { const s = A.createBufferSource(); s.buffer = B[k]; s.playbackRate.value = rate; s.connect(gain(g, hits)); s.start(); };
  const M = {
    get on() { return on; }, nodes: { all, F, L },
    set(d) {
      if (!on) { on = true; begin(0, A.currentTime + 0.03); to(all.gain, vol, 0.05); }
      const s = d.streak || 0, slow = cl(d.slow ?? 1, 0, 1), v = cl(((d.kmh ?? 60) - 12) / 48, 0, 1), sunk = slow < 0.85; if (sunk) low = A.currentTime;
      const G = { drums: 1, bass: 1, more: s >= 2 ? 1 : s >= 1 ? 0.55 : 0, riff: s >= 3 ? 1 : s >= 2 ? 0.7 : 0, lead: s >= 5 ? 1 : s >= 4 ? 0.65 : 0 }; for (const k of LAYERS) to(L[k].gain, MIX[k] * G[k], 0.12);
      to(F.frequency, sunk ? 280 + 260 * slow : 700 * Math.pow(17, v), sunk ? 0.09 : 0.14); to(all.gain, vol * (sunk ? 0.8 : d.ask ? 0.66 : 1), 0.12);
    },
    hit(k = 1) {
      if (!on) return; const t = A.currentTime, back = t - low < 0.5; if (t - lastHit < 0.35) return; lastHit = t;
      if (back) { const n = (Math.floor((t - t0) / BAR + 0.5) % BARS + BARS) % BARS; begin(n === 7 || n === 3 ? (n + 1) % BARS : n, t + 0.005); low = -9; F.frequency.cancelScheduledValues(t); F.frequency.setValueAtTime(9000, t); to(all.gain, vol, 0.02); }
      shot('crash', (back ? 0.8 : 0.34) * Math.min(1.3, k)); if (back) shot('kick', 1.1 * Math.min(1.3, k), 0.85);
    },
    end() { if (!on) return; on = false; drop(0.03); to(all.gain, 0, 0.05); shot('end', 1.5); shot('crash', 0.7); shot('kick', 1.2, 0.85); },
    stop() { if (!on) return; on = false; to(all.gain, 0, 0.09); drop(0.4); },
  };
  return M;
}
