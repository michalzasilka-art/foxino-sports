// TOY TRAIL (the new Mountain Bike): the sound of a friendly forest, made in code, no downloads (22 Dec 2026, C3). Wind in the leaves, four kinds of birds, the
// brook, the tyres on earth, wood and in water, the freewheel, the air at speed, a soft thump on landings. All quiet: the words and the game's own sounds
// stay in front. The mute button silences everything at once; a hidden tab too.
//   import { makeSound } from './mtb2snd.js?v=1';
//   const SND = makeSound(E);                       // build(): makes the noise once (a few milliseconds)
//   SND.start();                                    // in run(), so right after the tap on PLAY (phones allow sound only then); the menu may call it too
//   SND.ride({ v, on: 'earth' | 'wood' | 'water' | 'air', brook: 0..1, leaves: 0..1, slow: E.timeScale });   // every frame. brook = how near, leaves = how thick the trees
//   SND.takeoff(); SND.land(k); SND.boost(); SND.splash(); SND.rustle();      // k: 1 = a normal landing, 1.6 = the big one
//   SND.stop();                                     // fades out in half a second (leave, end screen: the birds may stay: SND.stop(true) keeps them)
import { isMuted } from '/penalty/sound.js';

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), RATE = 32000;

export function makeSound(E, o = {}) {
  let A = null, N = null, on = false, birds = false, nextBird = 0, last = null, quiet = 1; const rnd = o.rnd || Math.random, R = (a, b) => a + rnd() * (b - a);
  // ---- the raw material, as plain numbers (the audio engine itself may only start after a touch)
  const noise = (sec, pink) => { const n = Math.floor(sec * RATE), d = new Float32Array(n); let a = 0, b = 0, c = 0; for (let i = 0; i < n; i++) { const w = rnd() * 2 - 1; if (pink) { a = 0.997 * a + 0.029 * w; b = 0.985 * b + 0.032 * w; c = 0.95 * c + 0.048 * w; d[i] = (a + b + c + w * 0.05) * 1.6; } else d[i] = w; } const f = Math.floor(0.06 * RATE); for (let i = 0; i < f; i++) { const k = i / f; d[n - f + i] = d[n - f + i] * (1 - k) + d[i] * k; } return d.subarray(f); };   // (the end melts into the start: no click when it repeats)
  const RAW = { pink: noise(5.3, true), white: noise(2.1, false), planks: (() => { const n = RATE, d = new Float32Array(n), K = 16; for (let k = 0; k < K; k++) { const at = Math.floor((k + R(-0.12, 0.12)) / K * n), f = R(150, 215), g = R(0.55, 1); for (let i = 0; i < 1500; i++) { const t = i / RATE, j = (at + i + n) % n; d[j] += g * Math.exp(-t * 95) * (Math.sin(6.283 * f * t) + 0.35 * Math.sin(6.283 * f * 2.7 * t) + (rnd() * 2 - 1) * 0.25 * Math.exp(-t * 400)); } } return d; })(),
    hub: (() => { const n = RATE, d = new Float32Array(n), K = 24; for (let k = 0; k < K; k++) { const at = Math.floor(k / K * n), g = R(0.7, 1); for (let i = 0; i < 160; i++) { const t = i / RATE; d[at + i] += g * Math.exp(-t * 1500) * Math.sin(6.283 * 3900 * t); } } return d; })() };
  const buf = (d) => { const b = A.createBuffer(1, d.length, RATE); b.copyToChannel ? b.copyToChannel(d, 0) : b.getChannelData(0).set(d); return b; };
  const loop = (b, dest, rate = 1) => { const s = A.createBufferSource(); s.buffer = b; s.loop = true; s.playbackRate.value = rate; s.connect(dest); s.start(0, rnd() * b.duration); return s; }, gain = (v, dest) => { const g = A.createGain(); g.gain.value = v; g.connect(dest); return g; }, filt = (type, f, q, dest) => { const x = A.createBiquadFilter(); x.type = type; x.frequency.value = f; x.Q.value = q; x.connect(dest); return x; };
  const to = (p, v, t = 0.12) => { p.setTargetAtTime(v, A.currentTime, t); };
  function build() {
    N = {}; const lim = A.createDynamicsCompressor(); lim.threshold.value = -12; lim.ratio.value = 8; lim.knee.value = 8; lim.attack.value = 0.003; lim.release.value = 0.12; lim.connect(gain(o.vol ?? 0.55, A.destination)); N.out = gain(0, lim);   // (a soft ceiling: a landing on top of a boost never cracks a small speaker)
    N.fx = gain(1, N.out); N.b = { pink: buf(RAW.pink), white: buf(RAW.white), planks: buf(RAW.planks), hub: buf(RAW.hub) };
    // leaves: soft noise in the middle, two slow gusts that never meet
    N.leaves = gain(0, N.out); const lv = gain(0.7, N.leaves); loop(N.b.pink, filt('bandpass', 1500, 0.5, lv), 1.15); const hi = gain(0.4, N.leaves); loop(N.b.white, filt('bandpass', 4200, 0.7, hi), 0.7); for (const [f, d, g] of [[0.11, 0.3, lv], [0.17, 0.2, hi], [0.063, 0.22, lv]]) { const q = A.createOscillator(), a = gain(d, g.gain); q.frequency.value = f; q.connect(a); q.start(); }
    // the brook: three narrow bands that wander, like water over stones
    N.brook = gain(0, N.out); for (const [f, q, g, w] of [[420, 1.6, 0.9, 0.7], [980, 2.6, 0.55, 1.3], [2100, 3.2, 0.3, 2.1]]) { const x = filt('bandpass', f, q, gain(g, N.brook)); loop(N.b.white, x, R(0.8, 1.1)); const l = A.createOscillator(), a = gain(f * 0.28, x.frequency); l.frequency.value = w; l.connect(a); l.start(); const l2 = A.createOscillator(), a2 = gain(f * 0.16, x.frequency); l2.frequency.value = w * 2.7; l2.connect(a2); l2.start(); }
    // tyres and air
    N.earth = gain(0, N.out); N.earthF = filt('lowpass', 420, 0.6, N.earth); loop(N.b.pink, N.earthF, 1); N.grit = gain(0, N.out); loop(N.b.white, filt('bandpass', 2600, 0.9, N.grit), 0.5);
    N.wood = gain(0, N.out); N.woodS = loop(N.b.planks, filt('lowpass', 1100, 0.7, N.wood), 1); N.wet = gain(0, N.out); loop(N.b.white, filt('bandpass', 1700, 0.5, N.wet), 0.8); N.hub = gain(0, N.out); N.hubS = loop(N.b.hub, N.hub, 1); N.air = gain(0, N.out); N.airF = filt('bandpass', 500, 0.5, N.air); loop(N.b.pink, N.airF, 0.9);
  }
  // ---- one bird call: notes [start, from Hz, to Hz, length, loudness]; far away = quieter and duller, somewhere left or right
  function call(notes, vol, type = 'sine') { const pan = A.createStereoPanner ? A.createStereoPanner() : null, far = R(0.35, 1), g = gain(vol * far, pan || N.fx), f = filt('lowpass', 2600 + 5200 * far, 0.4, g); if (pan) { pan.pan.value = R(-0.8, 0.8); pan.connect(N.fx); } const t0 = A.currentTime + 0.03; let end = 0;
    for (const [t, a, b, d, k] of notes) { const q = A.createOscillator(), e = A.createGain(); q.type = type; q.frequency.setValueAtTime(a, t0 + t); q.frequency.exponentialRampToValueAtTime(b, t0 + t + d); e.gain.setValueAtTime(0.0001, t0 + t); e.gain.linearRampToValueAtTime(k, t0 + t + Math.min(0.012, d * 0.3)); e.gain.setValueAtTime(k, t0 + t + d * 0.55); e.gain.exponentialRampToValueAtTime(0.0001, t0 + t + d); q.connect(e).connect(f); q.start(t0 + t); q.stop(t0 + t + d + 0.02); end = Math.max(end, t + d); } return end; }
  const BIRDS = [
    () => { const n = 6 + (rnd() * 4 | 0), f = R(3900, 4600), L = []; for (let i = 0; i < n; i++) { const h = f * (1 - 0.045 * i); L.push([i * R(0.105, 0.125), h * 1.12, h * 0.9, 0.075, 0.7 + 0.3 * (i / n)]); } L.push([n * 0.12 + 0.03, f * 0.72, f * 0.98, 0.16, 1]); return call(L, 0.05); },                    // (a finch: a falling row and a flick up)
    () => { const f = R(3300, 3900), L = [], n = 3 + (rnd() * 2 | 0); for (let i = 0; i < n; i++) { L.push([i * 0.34, f * 1.27, f * 1.24, 0.11, 1], [i * 0.34 + 0.15, f, f * 0.98, 0.13, 0.85]); } return call(L, 0.04); },                                                                              // (a tit: tea-cher, tea-cher)
    () => { const L = []; let t = 0; for (let i = 0; i < 5; i++) { const f = R(2100, 3000), d = R(0.1, 0.2); L.push([t, f, f * R(0.75, 1.3), d, R(0.6, 1)]); t += d + R(0.03, 0.13); } return call(L, 0.045); },                                                                                                    // (a blackbird: slow, round, never twice the same)
    () => call([[0, 690, 672, 0.2, 1], [0.36, 548, 532, 0.3, 0.9], [1.35, 690, 672, 0.2, 1], [1.71, 548, 532, 0.3, 0.9]], 0.055, 'triangle'),                                                                                                                                                                         // (a cuckoo, far away)
  ];
  function drum() { const t0 = A.currentTime + 0.03, g = gain(0.09, N.fx); for (let i = 0; i < 13; i++) { const t = t0 + i * 0.052 * (1 - i * 0.012), q = A.createOscillator(), e = gain(0, g); q.type = 'triangle'; q.frequency.value = 760; e.gain.setValueAtTime(0.0001, t); e.gain.linearRampToValueAtTime(0.4 + 0.6 * Math.sin(3.14 * (i + 2) / 16), t + 0.002); e.gain.exponentialRampToValueAtTime(0.0001, t + 0.032); q.connect(e); q.start(t); q.stop(t + 0.04); } }   // (a woodpecker)
  function bird() { if (!birds || !A || A.currentTime < nextBird) return; const w = rnd(), end = w < 0.3 ? BIRDS[0]() : w < 0.58 ? BIRDS[1]() : w < 0.86 ? BIRDS[2]() : w < 0.94 ? BIRDS[3]() : (drum(), 0.8); nextBird = A.currentTime + end + R(1.2, 4.6); }
  // ---- the short sounds
  function puff(b, type, f0, f1, dur, vol, q = 0.8, at = 0) { if (!live()) return; const t = A.currentTime + at, s = A.createBufferSource(), g = gain(0, N.fx), f = filt(type, f0, q, g); s.buffer = N.b[b]; s.connect(f); f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(40, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + Math.min(0.03, dur * 0.2)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.start(t, rnd()); s.stop(t + dur + 0.03); }
  const live = () => on && A && N && !isMuted();

  const SND = {
    get ctx() { return A; }, get nodes() { return N; }, RAW,
    start(ctx) { try { if (!A) { A = ctx || new (window.AudioContext || window.webkitAudioContext)(); build(); if (!ctx) document.addEventListener('visibilitychange', () => { if (!A) return; if (document.hidden) A.suspend(); else if (on || birds) A.resume(); }); } if (A.state === 'suspended' && A.resume) A.resume(); on = birds = true; nextBird = A.currentTime + 0.8; last = null; to(N.out.gain, isMuted() ? 0 : 1, 0.4); to(N.leaves.gain, 0.05, 0.6); } catch (e) { /* no sound */ } },
    stop(keepBirds) { if (!A || !N) return; on = false; birds = !!keepBirds; for (const k of ['earth', 'grit', 'wood', 'wet', 'hub', 'air', 'brook']) to(N[k].gain, 0, 0.15); if (!keepBirds) to(N.out.gain, 0, 0.18); },
    ride(d) {
      if (!A || !N) return; const m = isMuted() ? 0 : 1; if (m !== quiet || last == null) { quiet = m; to(N.out.gain, m && (on || birds) ? 1 : 0, 0.05); } last = d; if (m) bird(); if (!on) return;
      const v = cl((d.v || 0) / 14, 0, 1.3), g = d.on || 'earth', sl = cl(d.slow ?? 1, 0.25, 1), T = 0.06, ground = g !== 'air' && (d.v || 0) > 0.4;   // (slow motion: everything sinks a little)
      to(N.leaves.gain, 0.03 + 0.07 * cl(d.leaves ?? 0.6, 0, 1), 0.5); to(N.brook.gain, 0.3 * Math.pow(cl(d.brook || 0, 0, 1), 1.5), 0.25);
      to(N.earth.gain, ground && g === 'earth' ? 0.085 * v : 0, T); to(N.earthF.frequency, (260 + 380 * v) * sl, 0.1); to(N.grit.gain, ground && g === 'earth' ? 0.018 * v * v : 0, T);
      to(N.wood.gain, ground && g === 'wood' ? 0.14 + 0.12 * v : 0, 0.03); N.woodS.playbackRate.setTargetAtTime(cl(v * 1.05, 0.15, 1.5) * (0.5 + 0.5 * sl), A.currentTime, 0.05); to(N.wet.gain, ground && g === 'water' ? 0.12 * v : 0, T);
      to(N.hub.gain, (d.v || 0) > 1.5 ? (g === 'air' ? 0.02 : 0.009) : 0, 0.05); N.hubS.playbackRate.setTargetAtTime(cl(v * 0.95, 0.2, 1.3) * sl, A.currentTime, 0.08); to(N.air.gain, (g === 'air' ? 0.2 : 0.1) * v * v * (0.12 + 0.88 * sl), 0.12);   /* (he hangs in the air and reads: only the birds and a breath of wind) */ to(N.airF.frequency, (330 + 520 * v) * (0.6 + 0.4 * sl), 0.15);
    },
    takeoff() { puff('pink', 'bandpass', 380, 1500, 0.42, 0.34, 0.9); },
    // a soft thump: a deep round knock, the tyres' short scrub, a few leaves
    land(k = 1) { if (!live()) return; const t = A.currentTime, q = A.createOscillator(), g = gain(0, N.fx); q.frequency.setValueAtTime(128, t); q.frequency.exponentialRampToValueAtTime(46, t + 0.16); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.42 * Math.min(1.5, k), t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.26); q.connect(g); q.start(t); q.stop(t + 0.3); puff('pink', 'lowpass', 900, 240, 0.2, 0.3 * k); puff('white', 'bandpass', 3200, 1900, 0.16, 0.035 * k, 0.7, 0.03); },
    boost() { puff('pink', 'bandpass', 420, 2600, 0.6, 0.36, 1.1); }, splash() { puff('white', 'bandpass', 1500, 500, 0.5, 0.2, 0.6); puff('white', 'highpass', 3000, 5200, 0.28, 0.06, 0.5, 0.05); }, rustle() { puff('white', 'bandpass', 3600, 2500, 0.34, 0.07, 0.6); puff('white', 'bandpass', 4600, 3000, 0.26, 0.05, 0.6, 0.12); },
  };
  return SND;
}
