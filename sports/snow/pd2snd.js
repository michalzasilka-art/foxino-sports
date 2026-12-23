// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the sound. The drum in the bow IS the music: a groove made in code that runs as fast as the crew paddles (66 to 170 beats a minute),
// locked to the strokes, so the better they pull together the faster and fuller it gets. Layers: big drum · rim and shaker · bass · marimba (3 in a row) · brass (5 in a row, final sprint).
// Water, birds, wind and people come from Coder 3's sound file (mtb2snd.js), without its bicycle.
//   const SND = makePdSound(E);  SND.start();  SND.update({ v, rough, ph, c, streak, ask, slow, sprint, crowd }, rdt);  SND.blade(k)  SND.slam(k)  SND.crack()  SND.boom()  SND.wave()  SND.finish(place)  SND.stop()
import { isMuted } from '/penalty/sound.js';
import { makeSound } from './mtb2snd.js?v=2';
import { rateOf } from './pd2course.js?v=1';

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), RATE = 32000, TAU = 6.283185307, semi = (n) => Math.pow(2, n / 12);

export function makePdSound(E, o = {}) {
  const base = makeSound(E, { music: false, vol: o.vol }), rnd = Math.random, make = (sec, f) => { const n = Math.floor(sec * RATE), d = new Float32Array(n), e = 0.005 * RATE; for (let i = 0; i < n; i++) d[i] = f(i / RATE, i) * Math.min(1, (n - i) / e); return d; };
  let lp = 0, hp = 0; const low = (c) => { lp += c * (rnd() * 2 - 1 - lp); return lp; }, high = (c) => { const w = rnd() * 2 - 1; hp += c * (w - hp); return w - hp; };
  // ---- the instruments, as plain numbers: one note each, other notes by speed
  const RAW = {
    don: make(0.9, (t) => Math.tanh(1.9 * Math.sin(TAU * (58 * t + 1.15 * (1 - Math.exp(-26 * t)))) * Math.exp(-t * 5.2)) * 0.9 + 0.5 * low(0.12) * Math.exp(-t * 26) + 0.22 * Math.sin(TAU * 121 * t) * Math.exp(-t * 9)),   // (a big skin drum: a deep round boom and the stick's knock)
    tom: make(0.5, (t) => Math.sin(TAU * (104 * t + 0.8 * (1 - Math.exp(-34 * t)))) * Math.exp(-t * 9) + 0.35 * low(0.2) * Math.exp(-t * 40)),
    ka: make(0.09, (t) => (0.7 * Math.sin(TAU * 1180 * t) + 0.5 * Math.sin(TAU * 1870 * t)) * Math.exp(-t * 75) + 0.4 * high(0.5) * Math.exp(-t * 130)),     // (the stick on the rim)
    shk: make(0.08, (t) => high(0.72) * Math.exp(-t * 48) * Math.min(1, t * 160)),
    mar: make(0.8, (t) => (Math.sin(TAU * 293.66 * t) * Math.exp(-t * 6.5) + 0.42 * Math.sin(TAU * 1174.6 * t) * Math.exp(-t * 17) + 0.12 * Math.sin(TAU * 2936 * t) * Math.exp(-t * 40)) * 0.8),                    // (D4)
    bas: make(0.6, (t) => { let s = 0; for (let k = 1; k < 9; k++) s += Math.sin(TAU * 73.42 * k * t) / k * Math.exp(-t * (2.4 + k * 2.1)); return Math.tanh(1.3 * s) * 0.8 * Math.min(1, t * 260); }),                   // (D2)
    bra: make(1.1, (t) => { let s = 0; for (const f of [1, 1.004, 0.997]) for (let k = 1; k < 12; k++) s += Math.sin(TAU * 293.66 * f * k * t + k) / k * Math.exp(-Math.pow(Math.max(0, k - 2 - 7 * Math.min(1, t * 9)), 2) * 0.12); return s * 0.26 * Math.min(1, t * 45) * Math.exp(-t * 2.6); }),
  };
  let A = null, B = null, G = null, ready = false, on = false, step = 0, next = 0, mph = 0, lvl = 0; const D = { c: 0.5, streak: 0, ask: false, slow: 1, sprint: 1, ph: 0, race: false };
  const gain = (v, d) => { const g = A.createGain(); g.gain.value = v; g.connect(d); return g; }, to = (p, v, t = 0.1) => p.setTargetAtTime(v, A.currentTime, t);
  function build() { A = base.ctx; const N = base.nodes; if (!A || !N) return; B = {}; for (const k in RAW) { const b = A.createBuffer(1, RAW[k].length, RATE); b.getChannelData(0).set(RAW[k]); B[k] = b; } try { N.hub.disconnect(); N.wood.disconnect(); } catch (e) { /* old */ } G = { all: gain(0, N.out) }; G.dr = gain(0.95, G.all); G.hi = gain(0.5, G.all); G.ba = gain(0.5, G.all); G.ma = gain(0, G.all); G.br = gain(0, G.all); ready = true; }
  const play = (b, dest, t, k = 1, st = 0) => { const s = A.createBufferSource(), g = A.createGain(); s.buffer = B[b]; s.playbackRate.value = semi(st); g.gain.value = k; s.connect(g); g.connect(dest); s.start(t); };
  // ---- the groove: 8 steps a stroke, 4 strokes a line, 4 lines. D major with a turn to B minor and G
  const DON = 'x.......x...x...x.......x..xx.x.', TOM = '......x.......x.......x....x..xx', KA = '..x...x...x.x.x...x...x...x.x.xx', ROOT = [0, -3, 5, -5], MAR = [[0, 7, 12, 14, 16, 14, 12, 7], [-3, 4, 9, 12, 16, 12, 9, 4], [5, 9, 12, 17, 21, 17, 12, 9], [7, 11, 14, 19, 16, 14, 11, 7]], LEAD = [[0, 16], [3, 14], [6, 12], [8, 14], [12, 19], [16, 16], [19, 14], [22, 9], [24, 12], [28, 7]];
  function note(i, t) { const s = i % 32, bar = Math.floor(i / 32) % 4, r = ROOT[bar], hard = D.sprint > 1.1, k = 0.9 + 0.1 * rnd();
    if (DON[s] === 'x') play('don', G.dr, t, (s % 16 ? 0.72 : 1) * k); if (hard && s % 4 === 2) play('don', G.dr, t, 0.5 * k, 3); if (TOM[s] === 'x') play('tom', G.dr, t, 0.5 * k, s > 26 ? -3 : 0); if (KA[s] === 'x') play('ka', G.hi, t, 0.35 * k); play('shk', G.hi, t, (s % 4 === 2 ? 0.55 : 0.26) * k);
    if ('x..x..x.x..x.x..'[s % 16] === 'x') play('bas', G.ba, t, 0.8 * k, r > 4 ? r - 12 : r); play('mar', G.ma, t, (s % 8 ? 0.34 : 0.5) * k, MAR[bar][s % 8]); if (s % 8 === 4) play('mar', G.ma, t, 0.2, MAR[bar][(s >> 3) + 2] + 12);
    if (bar % 2 === 0 || hard) for (const [q, n] of LEAD) if (q === s) play('bra', G.br, t, 0.5, n - 12 + (bar === 2 ? 5 : 0)); if (s === 0) for (const n of [0, 7, 12]) play('bra', G.br, t, 0.32, r + n - 12); }
  const noise = (b, type, f0, f1, dur, vol, at = 0, q = 0.8) => { const N = base.nodes; if (!ready || isMuted() || !N) return; const t = A.currentTime + at, s = A.createBufferSource(), f = A.createBiquadFilter(), g = A.createGain(); s.buffer = N.b[b]; s.loop = true; f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(40, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + Math.min(0.05, dur * 0.2)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.connect(f); f.connect(g); g.connect(N.fx); s.start(t, rnd()); s.stop(t + dur + 0.03); };
  const thump = (f0, f1, dur, vol, at = 0) => { if (!ready || isMuted()) return; const t = A.currentTime + at, q = A.createOscillator(), g = A.createGain(); q.frequency.setValueAtTime(f0, t); q.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); q.connect(g); g.connect(base.nodes.fx); q.start(t); q.stop(t + dur + 0.03); };
  const S = { base, D,
    start() { try { base.start(); if (!ready) build(); on = true; next = 0; } catch (e) { /* no sound */ } },
    stop() { on = false; if (ready) to(G.all.gain, 0, 0.25); base.stop(false); },
    // every frame. ph = his boat's strokes so far, c = how well together, ask = he reads, slow = the world's speed
    update(d, rdt) {
      if (!ready) return; Object.assign(D, d); base.ride({ v: D.v || 0, on: 'water', brook: cl(0.42 + 0.14 * (D.rough || 1), 0, 1), leaves: 0.5, slow: D.slow }); if (!on || isMuted() || A.state !== 'running') { next = 0; return; }
      const race = D.race, want = race ? (D.ask ? 0.42 : 0.74) : 0.0; to(G.all.gain, want, D.ask ? 0.12 : 0.3); lvl = D.streak; to(G.ma.gain, race && !D.ask && (lvl >= 1 || D.sprint > 1.1) ? 0.55 : 0.0, 0.25); to(G.br.gain, race && !D.ask && (lvl >= 3 || D.sprint > 1.1) ? 0.5 : 0, 0.3); to(G.ba.gain, race && !D.ask ? 0.62 : 0.2, 0.2); if (!race) { next = 0; return; }
      const now = A.currentTime; if (!next || next < now - 0.3) { next = now + 0.05; step = Math.round((D.ph % 16) * 8) & ~3; }
      // the music's own clock: as fast as the strokes in real time; when the world is slow it keeps its pace, else it slides onto the strokes
      const rate = rateOf(D.c) * (D.sprint || 1); let k = 1; if (D.slow > 0.95) { const e = ((D.ph + (next - now) * rate) * 8 - step) % 4, w = e > 2 ? e - 4 : e < -2 ? e + 4 : e; k = cl(1 - w * 0.06, 0.92, 1.08); }
      const dur = k / (rate * 8); let n = 0; while (next < now + 0.13 && n++ < 6) { note(step, next); step++; next += dur; } mph += rate * rdt; },
    blade(k = 1) { noise('white', 'bandpass', 900 + 500 * rnd(), 420, 0.2, 0.075 * k, 0, 0.9); noise('pink', 'lowpass', 700, 240, 0.16, 0.12 * k); },
    out(k = 1) { noise('white', 'highpass', 2400, 4200, 0.14, 0.018 * k, 0, 0.5); },
    slam(k = 1) { thump(120, 38, 0.36, 0.6 * k); noise('white', 'bandpass', 1500, 420, 0.75, 0.3 * k, 0, 0.5); noise('pink', 'lowpass', 1200, 160, 0.6, 0.5 * k); },
    crack(k = 1) { for (const [t, f, g] of [[0, 2600, 0.5], [0.06, 1700, 0.4], [0.19, 3200, 0.34], [0.33, 1300, 0.42], [0.41, 2100, 0.28]]) noise('white', 'bandpass', f, f * 0.4, 0.11, g * k, t, 1.2); thump(190, 60, 0.2, 0.5 * k, 0.05); thump(150, 44, 0.3, 0.5 * k, 0.34); noise('pink', 'lowpass', 220, 90, 1.6, 0.5 * k, 0.2); },
    boom(k = 1) { thump(80, 26, 1.1, 0.95 * k); noise('pink', 'lowpass', 900, 70, 1.6, 0.8 * k); noise('white', 'bandpass', 1300, 380, 1.3, 0.34 * k, 0.06, 0.5); },
    wave(k = 1) { noise('pink', 'bandpass', 220, 900, 1.5, 0.5 * k, 0, 0.5); noise('white', 'bandpass', 800, 2300, 1.7, 0.16 * k, 0.4, 0.5); },
    oops() { for (const [t, n] of [[0, 4], [0.13, 1], [0.26, -3]]) if (ready && !isMuted()) play('mar', base.nodes.fx, A.currentTime + t, 0.5, n); noise('white', 'bandpass', 1300, 420, 0.5, 0.2, 0.05, 0.6); },
    good(n = 1) { if (!ready || isMuted()) return; const t = A.currentTime; [12, 16, 19, 24].forEach((s, i) => play('mar', base.nodes.fx, t + i * 0.06, 0.42, s + Math.min(5, n) - 1)); },
    count(go) { if (!ready || isMuted()) return; const t = A.currentTime + 0.01; play('don', base.nodes.fx, t, go ? 1.1 : 0.8); if (go) { play('don', base.nodes.fx, t + 0.11, 0.8, 3); for (const n of [0, 7, 12, 16]) play('bra', base.nodes.fx, t, 0.3, n - 12); } else play('ka', base.nodes.fx, t, 0.5); },
    crowd(k) { base.crowd(k); },
    finish(place) { if (!ready) return; base.finish(place); on = true; D.race = false; to(G.all.gain, 0, 0.2); if (isMuted()) return; const t = A.currentTime + 0.05, L = place <= 1 ? [[0, 0], [0.16, 4], [0.32, 7], [0.5, 12], [0.95, 9], [1.12, 12], [1.3, 16]] : [[0, 0], [0.2, 4], [0.4, 7], [0.7, 12]]; for (const [q, n] of L) { play('bra', base.nodes.fx, t + q, 0.5, n - 12); play('bra', base.nodes.fx, t + q, 0.3, n - 5); play('don', base.nodes.fx, t + q, 0.5); } },
  };
  return S;
}
