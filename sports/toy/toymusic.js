// Driving game music made in code, no downloads, nothing borrowed (22 Dec 2026, C3; Michal: "make it extreme"). 160 beats a minute, E minor, eight bars that
// go round: drums, bass, a second drum layer, a plucked riff and a lead. The layers come in with the streak; in slow motion everything sinks under a low-pass;
// the landing brings it back with a cymbal, on the first beat of a bar.
// Every layer is worked out once as plain numbers (a few hundredths of a second), then five loops run by themselves: a slow frame can never make the beat stumble.
//   import { makeMusic, renderMusic } from '../toy/toymusic.js?v=1';
//   const RAW = renderMusic(rnd);                   // before the tap on PLAY, no audio engine needed
//   const M = makeMusic(A, out, RAW);               // A = the AudioContext, out = the node it plays into
//   M.set({ streak, slow, kmh, ask });              // every frame. slow 1 = normal time; ask true = a question is up on the ground: quieter, never gone
//   M.hit(k);                                       // a landing: opens the filter, cymbal; restarts on the beat when it comes out of slow motion
//   M.end();                                        // the last chord; M.stop() = fades out in 0.3 s
export const BPM = 160, BAR = 240 / BPM, BARS = 8;
const LEN = BAR * BARS, S16 = BAR / 16, RD = 32000, RT = 24000, TAU = 6.283185307, HZ = (m) => 440 * Math.pow(2, (m - 69) / 12), cl = (v, a, b) => Math.max(a, Math.min(b, v));

export function renderMusic(rnd = Math.random) {
  const N = () => rnd() * 2 - 1, make = (rate, sec, f) => { const n = Math.floor(sec * rate), d = new Float32Array(n), e = Math.floor(0.004 * rate); for (let i = 0; i < n; i++) d[i] = f(i / rate, i) * Math.min(1, (n - i) / e); return d; };
  const loop = (rate) => { const d = new Float32Array(Math.round(LEN * rate)), n = d.length; return { d, put(src, step, g) { let at = Math.round(step * S16 * rate) % n; for (let i = 0; i < src.length; i++) { d[at] += src[i] * g; if (++at === n) at = 0; } } }; };   // (a tail runs over the end into the start: the loop has no seam)
  // ---- the drum kit
  let hp = 0, lp = 0; const high = (c) => { const w = N(); hp += c * (w - hp); return w - hp; }, low = (c) => { lp += c * (N() - lp); return lp; };
  const kick = make(RD, 0.24, (t) => { const f = 46 * t + (128 / 30) * (1 - Math.exp(-30 * t)); return Math.tanh(1.7 * Math.sin(TAU * f) * Math.exp(-t * 13)) + 0.5 * high(0.5) * Math.exp(-t * 420); });
  const snare = make(RD, 0.2, (t) => 0.62 * high(0.22) * Math.exp(-t * 21) + 0.6 * Math.sin(TAU * (182 * t + 1.1 * (1 - Math.exp(-60 * t)))) * Math.exp(-t * 27));
  const hat = make(RD, 0.05, (t) => high(0.72) * Math.exp(-t * 95)), open = make(RD, 0.17, (t) => high(0.7) * Math.exp(-t * 19) * Math.min(1, t * 300));
  const crash = make(RD, 1.5, (t) => high(0.5) * (0.75 * Math.exp(-t * 3.1) + 0.5 * Math.exp(-t * 14)) * (1 + 0.12 * Math.sin(TAU * 7.3 * t)));
  const tom = (f0) => make(RD, 0.24, (t) => Math.tanh(1.4 * Math.sin(TAU * (f0 * t + 1.6 * (1 - Math.exp(-26 * t)))) * Math.exp(-t * 12)) + 0.12 * low(0.3) * Math.exp(-t * 30)), toms = [tom(172), tom(138), tom(104)];
  const D1 = loop(RD), D2 = loop(RD);
  for (let b = 0; b < BARS; b++) {
    const s = b * 16, fill = b === 3 ? 1 : b === 7 ? 2 : 0;
    for (const k of b % 2 ? [0, 3, 6, 10] : [0, 6, 10]) if (!(fill === 2 && k >= 8)) D1.put(kick, s + k, k ? 0.8 : 0.95);
    if (fill < 2) { D1.put(snare, s + 4, 0.8); D1.put(snare, s + 12, 0.84); }
    if (fill === 1) for (const [k, g] of [[13, 0.35], [14, 0.5], [15, 0.7]]) D1.put(snare, s + k, g);
    if (fill === 2) { D1.put(snare, s + 4, 0.8); [[8, 0], [9, 0], [10, 0], [11, 1], [12, 1], [13, 1], [14, 2], [15, 2]].forEach(([k, i]) => D1.put(toms[i], s + k, 0.62 + 0.03 * (k - 8))); }
    for (let k = 0; k < 16; k += 2) D1.put(hat, s + k, k % 4 ? 0.3 : 0.2);
    for (let k = 1; k < 16; k += 2) D2.put(hat, s + k, 0.17 + 0.05 * rnd());
    for (const k of [2, 6, 10, 14]) D2.put(open, s + k, 0.24); for (const k of [7, 9]) if (!fill) D2.put(snare, s + k, 0.14);
    if (b === 0 || b === 4) D2.put(crash, s, 0.3);
  }
  // ---- the notes. root = the bass, triad = what the riff and the stabs play above it
  const ROOT = [40, 40, 36, 38, 40, 40, 43, 38], TRI = [[0, 7, 12, 15], [0, 7, 12, 15], [0, 7, 12, 16], [0, 7, 12, 16], [0, 7, 12, 15], [0, 7, 12, 15], [0, 7, 12, 16], [0, 7, 12, 16]];
  // one plucked saw with its own closing filter (two poles), kept for the next time the same note comes
  const kept = {}, pluck = (m, sec, bright, drop, sq = 0, det = 0) => kept[[m, sec, bright, det]] || (kept[[m, sec, bright, det]] = (() => { const f = HZ(m), r2 = 1 + det; let p = rnd(), q = rnd(), a = 0, b = 0; return make(RT, sec, (t) => { p += f / RT; q += f * r2 / RT; p -= p | 0; q -= q | 0; const w = (1 - sq) * (2 * p - 1) + (det ? 0.8 * (2 * q - 1) : 0) + sq * (p < 0.5 ? 0.8 : -0.8), c = cl(TAU * (bright * Math.exp(-t * drop) + f * 1.6) / RT, 0.01, 0.8); a += c * (w - a); b += c * (a - b); return b * Math.min(1, t * 400); }); })());
  const BASS = loop(RT), RIFF = loop(RT), LEAD = loop(RT);
  for (let b = 0; b < BARS; b++) {
    const s = b * 16, r = ROOT[b], next = ROOT[(b + 1) % BARS];
    for (const [k, up, g] of [[0, 0, 1], [2, 0, 0.66], [3, 0, 0.6], [4, 0, 0.86], [6, 12, 0.9], [8, 0, 0.92], [10, 0, 0.7], [11, 0, 0.6], [12, 0, 0.86], [14, 12, 0.88]]) BASS.put(pluck(k === 14 && next !== r ? next + 12 : r + up, k % 4 === 2 || k % 4 === 3 ? 0.1 : 0.17, 2100, 13, 0.4), s + k, 0.5 * g);
    [0, 1, 2, 3, 2, 1, 2, 3, 0, 2, 3, 2, 1, 2, 3, 2].forEach((i, k) => RIFF.put(pluck(r + 24 + TRI[b][i], 0.15, k % 4 ? 2600 : 3900, 20, 0.5), s + k, k % 4 ? 0.2 : 0.3));
    for (const k of b % 2 ? [0, 6, 12] : [0, 3, 6]) for (const n of [0, 7, 12]) LEAD.put(pluck(r + 12 + n, 0.22, 3000, 9, 0, 0.007), s + k, 0.17);
  }
  // the lead: [sixteenth, note, how long]
  const TUNE = [[[0, 76, 6], [6, 79, 2], [8, 83, 6], [14, 81, 2]], [[0, 79, 4], [4, 76, 4], [8, 74, 4], [12, 76, 4]], [[0, 79, 6], [6, 76, 2], [8, 72, 6], [14, 74, 2]], [[0, 78, 6], [6, 81, 2], [8, 78, 8]], [[0, 83, 6], [6, 81, 2], [8, 79, 4], [12, 81, 4]], [[0, 83, 8], [8, 86, 4], [12, 83, 4]], [[0, 83, 6], [6, 81, 2], [8, 79, 4], [12, 78, 4]], [[0, 81, 8], [8, 78, 4], [12, 74, 4]]];
  TUNE.forEach((B, b) => B.forEach(([k, m, n]) => { const f = HZ(m); let p = 0, q = 0.3, a = 0; const L = n * S16 * 0.94; LEAD.put(make(RT, L, (t) => { const v = 1 + 0.004 * Math.sin(TAU * 5.6 * t) * Math.min(1, t * 5); p += f * v / RT; q += f * 1.006 * v / RT; p -= p | 0; q -= q | 0; a += 0.42 * ((p < 0.5 ? 0.5 : -0.5) + (2 * q - 1) * 0.5 - a); return a * Math.min(1, t * 160) * (0.55 + 0.45 * Math.exp(-t * 7)) * Math.min(1, (L - t) * 40); }), b * 16 + k, 0.2); }));
  // the last chord: G major, wide, with the cymbal and a low drum
  const END = make(RT, 1.9, () => 0); [[31, 1], [43, 0.8], [50, 0.6], [55, 0.6], [59, 0.55], [62, 0.5], [67, 0.45]].forEach(([m, g]) => { const f = HZ(m); let p = rnd(), q = rnd(), a = 0, b = 0; for (let i = 0; i < END.length; i++) { const t = i / RT; p += f / RT; q += f * 1.006 / RT; p -= p | 0; q -= q | 0; const c = cl(TAU * (3400 * Math.exp(-t * 2.2) + 300) / RT, 0.02, 0.8); a += c * ((2 * p - 1) + 0.8 * (2 * q - 1) - a); b += c * (a - b); END[i] += 0.13 * g * b * Math.exp(-t * 1.9) * Math.min(1, (1.9 - t) * 8) * Math.min(1, t * 300); } });
  // every layer to its own loudness (root mean square), so the mix below is one row of numbers
  const even = (d, rms) => { let s = 0, p = 0; for (const v of d) { s += v * v; p = Math.max(p, Math.abs(v)); } const g = Math.min(rms / Math.sqrt(s / d.length), 1.3 / p); for (let i = 0; i < d.length; i++) d[i] *= g; return d; };
  even(D1.d, 0.2); even(D2.d, 0.06); even(BASS.d, 0.2); even(RIFF.d, 0.1); even(LEAD.d, 0.12); even(crash, 0.1); even(END, 0.2);
  return { rate: { drums: RD, more: RD, bass: RT, riff: RT, lead: RT, crash: RD, kick: RD, end: RT }, drums: D1.d, more: D2.d, bass: BASS.d, riff: RIFF.d, lead: LEAD.d, crash, kick, end: END };
}

const LAYERS = ['drums', 'bass', 'more', 'riff', 'lead'], MIX = { drums: 0.7, bass: 0.52, more: 0.8, riff: 0.6, lead: 0.55 };

export function makeMusic(A, out, RAW, o = {}) {
  const B = {}, gain = (v, d) => { const g = A.createGain(); g.gain.value = v; g.connect(d); return g; }, to = (p, v, t) => p.setTargetAtTime(v, A.currentTime, t);
  for (const k of Object.keys(RAW)) if (k !== 'rate') { const b = B[k] = A.createBuffer(1, RAW[k].length, RAW.rate[k]); b.getChannelData(0).set(RAW[k]); }
  const all = gain(0, out), F = A.createBiquadFilter(); F.type = 'lowpass'; F.frequency.value = 900; F.Q.value = 0.8; F.connect(all); const hits = gain(0.34, out), L = {}; for (const k of LAYERS) L[k] = gain(0, F);
  const vol = o.vol ?? 0.5; let take = null, t0 = 0, low = 0, lastHit = -9, on = false;
  // five loops that start in the same instant; the old ones leave within a hundredth of a second
  function begin(bar, when) { drop(0.012); const g = {}, src = []; for (const k of LAYERS) { const s = A.createBufferSource(); s.buffer = B[k]; s.loop = true; g[k] = gain(1, L[k]); s.connect(g[k]); s.start(when, bar * BAR); src.push(s); } take = { g, src }; t0 = when - bar * BAR; }
  function drop(sec) { if (!take) return; const t = A.currentTime, old = take; take = null; for (const k of LAYERS) { old.g[k].gain.setValueAtTime(1, t); old.g[k].gain.linearRampToValueAtTime(0, t + sec); } for (const s of old.src) s.stop(t + sec + 0.02); }
  const shot = (k, g, rate = 1) => { const s = A.createBufferSource(); s.buffer = B[k]; s.playbackRate.value = rate; s.connect(gain(g, hits)); s.start(); };
  const M = {
    get on() { return on; }, nodes: { all, F, L },
    set(d) {
      if (!on) { on = true; begin(0, A.currentTime + 0.03); to(all.gain, vol, 0.05); }
      const s = d.streak || 0, slow = cl(d.slow ?? 1, 0, 1), v = cl(((d.kmh ?? 60) - 12) / 48, 0, 1), sunk = slow < 0.85; if (sunk) low = A.currentTime;
      const G = { drums: 1, bass: 1, more: s >= 2 ? 1 : s >= 1 ? 0.55 : 0, riff: s >= 3 ? 1 : s >= 2 ? 0.7 : 0, lead: s >= 5 ? 1 : s >= 4 ? 0.65 : 0 }; for (const k of LAYERS) to(L[k].gain, MIX[k] * G[k], 0.12);
      to(F.frequency, sunk ? 300 + 260 * slow : 700 * Math.pow(17, v), sunk ? 0.09 : 0.14); to(all.gain, vol * (sunk ? 0.8 : d.ask ? 0.66 : 1), 0.12);
    },
    hit(k = 1) {
      if (!on) return; const t = A.currentTime, back = t - low < 0.5; if (t - lastHit < 0.35) return; lastHit = t;
      if (back) { const n = (Math.floor((t - t0) / BAR + 0.5) % BARS + BARS) % BARS; begin(n === 7 || n === 3 ? (n + 1) % BARS : n, t + 0.005); low = -9; F.frequency.cancelScheduledValues(t); F.frequency.setValueAtTime(9000, t); to(all.gain, vol, 0.02); }   /* (never into a bar that ends in a drum fill) */
      shot('crash', (back ? 0.8 : 0.34) * Math.min(1.3, k)); if (back) shot('kick', 1.1 * Math.min(1.3, k), 0.8);
    },
    end() { if (!on) return; on = false; drop(0.03); to(all.gain, 0, 0.05); shot('end', 1.5); shot('crash', 0.7); shot('kick', 1.2, 0.8); },
    stop() { if (!on) return; on = false; to(all.gain, 0, 0.09); drop(0.4); },
  };
  return M;
}
