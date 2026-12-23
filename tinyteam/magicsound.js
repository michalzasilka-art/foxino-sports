// TINY TEAM · the magical music and sounds, worked out as plain numbers (23 Dec 2026, Coder 3). No files, nothing borrowed: celesta, small bells, harp, a soft choir and the wind at the window, all made here.
// Runs in a worker (sound.js starts it), in Node (tests/magic.test.mjs) and on the page itself when there are no module workers.
//   renderMagic('l3') -> { id, rate, len, base: [left, right], beat, tune }   base = harp, choir, wind (16 bars) · beat = the little clockwork that grows in the last thirty seconds (8 bars) · tune = the celesta (32 bars, with rests: the children talk)
//   renderMagicSounds() -> { rate, name: Float32Array, … }                    the short sounds and the loops; a name with @l3 is the sound of that room only
// How loud (measured like in television, LUFS; talking in a usual video is about -16): the music -31, small sounds about -27, the big ones -22 at their loudest moment. Everything begins softly (4 ms or more).
// The short sounds use the notes G, A and D nearly everywhere: these fit to every chord of the tunes, so nothing ever sounds wrong. KEY moves them with the room.
export const RATE = 24000; const TAU = Math.PI * 2, HZ = (m) => 440 * 2 ** ((m - 69) / 12), cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const PC = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 }, pc = (n) => (PC[n[0].toLowerCase()] + (n[1] === '#' ? 1 : n[1] === 'b' ? -1 : 0) + 12) % 12, rng = (s) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
export const midi = (n) => { const m = /^([a-g][#b]?)(\d)$/.exec(n); if (!m) throw new Error('note ' + n); return 12 * (+m[2] + 1) + pc(m[1]) + (m[1] === 'cb' ? -12 : 0); };
const KIND = { '': [0, 4, 7], m: [0, 3, 7], maj7: [0, 4, 7, 11], m7: [0, 3, 7, 10], m6: [0, 3, 7, 9], 7: [0, 4, 7, 10], sus: [0, 5, 7, 10], 6: [0, 4, 7, 9], add9: [0, 2, 4, 7] };
export const chord = (s) => { const m = /^([A-G][#b]?)(maj7|m7|m6|add9|sus|m|7|6)?(?:\/([A-G][#b]?))?$/.exec(s); if (!m) throw new Error('chord ' + s); const r = pc(m[1]); return { bass: m[3] ? pc(m[3]) : r, tones: KIND[m[2] || ''].map((t) => (r + t) % 12) }; };
export const parseBar = (s) => s.trim().split(/\s+/).map((x) => { const [n, l] = x.split(':'); return { n: n === 'r' ? null : midi(n), len: +(l || 1) }; });

// ---------- the tunes. chords: 16 bars. tune: 32 bars, a note = name:eighths (none = 1), r = rest. six eighths in a bar = a slow waltz
export const MAGIC = {
  // WHERE IS IT? the children's room at night: a waltz that asks (three notes up) and answers; bars 25 to 32 are nearly empty
  l3: { bpm: 84, n8: 6, chords: 'G Em7 Cmaj7 Cm6 G/B Am7 Dsus G Ebmaj7 Bb Fmaj7 C Am7 Bm7 C D7', tune: [
    'd5:2 g5:2 b5:2', 'a5 b5 g5:4', 'e5:2 g5:2 c6:2', 'a5 g5 eb5:4', 'd5:2 g5:2 d6:2', 'c6 b5 a5:2 e5:2', 'a5:2 g5 a5 c6:2', 'b5 a5 g5:4',
    'g5:3 bb5 d6:2', 'd6 c6 bb5:2 f5:2', 'a5:2 c6:2 e6:2', 'e6 d6 c6:2 g5:2', 'e5:2 a5:2 c6:2', 'd6:2 b5:2 f#5:2', 'g5 a5 c6:2 e6:2', 'd6:2 c6 a5 f#5:2',
    'd5:2 g5:2 b5:2', 'b5 d6 b5:2 g5:2', 'e5 g5 c6:2 e6:2', 'eb6:2 c6:2 a5:2', 'd6:2 b5:2 g5:2', 'c6 b5 a5:2 e5:2', 'g5 a5 c6:2 a5:2', 'g5:4 r:2',
    'r:4 bb5:2', 'r:6', 'r:4 c6:2', 'r:6', 'r:4 e5:2', 'r:6', 'r:2 g5:2 c6:2', 'r:6'] },
};
export const KEY = { l3: 0 };   // half tones from G, for the short sounds

// ---------- how loud is it? (the measure of television, for two speakers) and the instruments
export function loudness(chs, sec = 0) {   // whole piece, or with sec = 0.4 the loudest moment of that length
  const f1 = 1681.974, q1 = 0.70718, f2 = 38.1355, q2 = 0.50033, K = Math.tan(Math.PI * f1 / RATE), Vh = 10 ** (3.99984 / 20), Vb = Vh ** 0.49967, a0 = 1 + K / q1 + K * K, B = [(Vh + Vb * K / q1 + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / q1 + K * K) / a0], A1 = [2 * (K * K - 1) / a0, (1 - K / q1 + K * K) / a0], J = Math.tan(Math.PI * f2 / RATE), j0 = 1 + J / q2 + J * J, A2 = [2 * (J * J - 1) / j0, (1 - J / q2 + J * J) / j0];
  const list = Array.isArray(chs) ? chs : [chs, chs], n = list[0].length, w = Math.max(1, Math.round((sec || 0.4) * RATE)), hop = Math.round(w / 4), P = new Float64Array(Math.ceil(n / hop) + 1);
  for (const d of new Set(list)) { const g = list.filter((x) => x === d).length; let x1 = 0, x2 = 0, y1 = 0, y2 = 0, z1 = 0, z2 = 0; for (let i = 0; i < n; i++) { const x = d[i], y = B[0] * x + B[1] * x1 + B[2] * x2 - A1[0] * y1 - A1[1] * y2, z = y - 2 * y1 + y2 - A2[0] * z1 - A2[1] * z2; x2 = x1; x1 = x; y2 = y1; y1 = y; z2 = z1; z1 = z; P[(i / hop) | 0] += g * z * z; } }
  const L = (v) => -0.691 + 10 * Math.log10(v + 1e-12), M = []; for (let i = 0; i < Math.max(1, Math.ceil(n / hop) - 3); i++) M.push((P[i] + (P[i + 1] || 0) + (P[i + 2] || 0) + (P[i + 3] || 0)) / w); if (sec) return L(Math.max(...M)); const ok = M.filter((v) => L(v) > -70), mean = (a) => a.reduce((s, v) => s + v, 0) / (a.length || 1), r = L(mean(ok)) - 10; return L(mean(ok.filter((v) => L(v) > r)));
}
const scale = (chs, db) => { const g = 10 ** (db / 20); for (const d of Array.isArray(chs) ? chs : [chs]) for (let i = 0; i < d.length; i++) d[i] *= g; return chs; };

export function makeBand(seed = 7) {
  const rnd = rng(seed), N = () => rnd() * 2 - 1, kept = new Map(), once = (k, f) => { let a = kept.get(k); if (!a) kept.set(k, (a = f())); return a; };
  const make = (sec, f, a = 0.004) => { const n = Math.floor(sec * RATE), d = new Float32Array(n), e = Math.min(n >> 1, Math.floor(0.05 * RATE)); for (let i = 0; i < n; i++) { const t = i / RATE; d[i] = f(t, i) * cl(t / a) * cl((n - i) / e); } return d; };
  const sin = (f, t) => Math.sin(TAU * f * t);
  // a plucked string (a delay line that loses its high notes), soft like a harp: plucked in the middle, with a round body
  const harp = (m) => once('ha' + m, () => { const f = HZ(m), n = Math.floor(2 * RATE), P = RATE / f - 0.5, k = Math.floor(P), fr = P - k, o = k + 2, y = new Float32Array(n + o); let l = 0, q = 0, mean = 0; for (let i = 0; i < o; i++) { l += 0.3 * (N() - l); q += 0.55 * (l - q); y[i] = q; mean += q / o; } for (let i = 0; i < o; i++) y[i] -= mean; const g = Math.exp(-1.5 / f); for (let i = 0; i < n; i++) { const a = i + o, u = y[a - k] * (1 - fr) + y[a - k - 1] * fr, v = y[a - k - 1] * (1 - fr) + y[a - k - 2] * fr; y[a] = g * 0.5 * (u + v); } let p = 0; for (let i = 0; i < 3000; i++) p = Math.max(p, Math.abs(y[i + o])); return make(2, (t, i) => 0.62 * y[i + o] / p + 0.5 * sin(f, t) * Math.exp(-t * 3.2) + 0.1 * sin(2 * f, t) * Math.exp(-t * 6), 0.005); });
  const celesta = (m) => once('ce' + m, () => { const f = HZ(m), s = 2.2 + (m - 60) * 0.04; return make(1.9, (t) => 0.8 * sin(f, t) * Math.exp(-t * s) + 0.13 * sin(2.002 * f, t) * Math.exp(-t * s * 1.8) + 0.2 * sin(4.01 * f, t) * Math.exp(-t * 9) + 0.05 * sin(6.8 * f, t) * Math.exp(-t * 26)); });
  const bell = (m) => once('be' + m, () => { const f = HZ(m), hi = f * 2.76 < 11000 ? 1 : 0; return make(2.4, (t) => 0.5 * (sin(f, t) + sin(f * 1.0035, t)) * Math.exp(-t * 2.4) + hi * 0.16 * sin(2.76 * f, t) * Math.exp(-t * 6) + 0.12 * sin(2 * f, t) * Math.exp(-t * 4), 0.005); });
  // three singers on "oo": one wave of the voice as a table, each singer a little higher or lower, slow vibrato
  const SIZE = 1024, table = (f) => { const a = new Float32Array(SIZE + 1), H = Math.min(12, Math.floor(9000 / f)); for (let k = 1; k <= H; k++) { const x = f * k, g = (1 / (1 + ((x - 390) / 130) ** 2) + 0.2 / (1 + ((x - 820) / 190) ** 2) + 0.03 / (1 + ((x - 2500) / 350) ** 2) + 0.05) / k ** 0.35 * (k === 1 ? 1.25 : 1); for (let i = 0; i <= SIZE; i++) a[i] += g * Math.sin(TAU * k * i / SIZE + k * k); } let p = 0; for (const v of a) p = Math.max(p, Math.abs(v)); for (let i = 0; i <= SIZE; i++) a[i] /= p; return a; };
  const choir = (m, L, up = 0.55, down = 0.7) => once(`ch${m}/${L}/${up}/${down}`, () => { const f = HZ(m), T = table(f), S = [-0.0032, 0.0004, 0.0036].map((c, i) => ({ c: 1 + c, p: rnd(), v: 4.6 + i * 0.35, o: rnd() * TAU })); return make(L + down, (t) => { let s = 0; for (const x of S) { x.p += f * x.c * (1 + 0.0035 * cl(t * 1.5) * Math.sin(TAU * x.v * t + x.o)) / RATE; x.p -= x.p | 0; const q = x.p * SIZE, i = q | 0; s += T[i] + (T[i + 1] - T[i]) * (q - i); } const a = cl(t / up), z = cl((L + down - t) / down); return s / 3 * a * a * (3 - 2 * a) * z * z * (3 - 2 * z); }); });
  const wind = (sec, mid, swell) => { let a = 0, b = 0, c = 0; return make(sec, (t) => { const s = swell(t), f = mid * (0.75 + 0.6 * s), k = TAU * f / RATE, q = 0.32; c = N(); a += k * b; const h = c - a - q * b; b += k * h; return b * 0.3 * (0.25 + 0.75 * s); }, 0.05); };   // (a filter that wanders up and down)
  // an echo of the house: eight delay lines and two that blur, another set for the right ear. tail = the sound goes round (music) or rings out (short sounds)
  const echo = (d, { wet = 0.3, size = 1, damp = 0.4, side = 0, round = false, ring = 0 }) => { const n = d.length + Math.floor(ring * RATE), out = new Float32Array(n), C = [606, 647, 695, 738, 774, 811, 847, 880].map((x) => ({ b: new Float32Array(Math.round((x + side * 13) * size)), i: 0, l: 0 })), Q = [303, 186].map((x) => ({ b: new Float32Array(x + side * 7), i: 0 })), fb = 0.8, one = (x) => { let s = 0; for (const c of C) { const y = c.b[c.i]; c.l = y * (1 - damp) + c.l * damp; c.b[c.i] = x + c.l * fb; if (++c.i === c.b.length) c.i = 0; s += y; } s *= 0.125; for (const q of Q) { const y = q.b[q.i], v = s + y * 0.5; q.b[q.i] = v; if (++q.i === q.b.length) q.i = 0; s = y - v * 0.5; } return s; }; if (round) for (let i = Math.max(0, n - 3 * RATE); i < n; i++) one(d[i]); for (let i = 0; i < n; i++) { const x = i < d.length ? d[i] : 0; out[i] = x * (1 - wet * 0.35) + one(x) * wet * 2.2; } return out; };
  const mix = (sec, L) => { const d = new Float32Array(Math.floor(sec * RATE)); for (const [a, t, g] of L) { let k = Math.round(t * RATE); for (let i = 0; i < a.length && k < d.length; i++, k++) d[k] += a[i] * g; } return d; };
  return { harp, celesta, bell, choir, wind, echo, mix, make, sin, N, rnd };
}

export function renderMagic(id) {
  const S = MAGIC[id], B = makeBand(11), beat = 60 / S.bpm, e8 = beat / 2, bar = e8 * S.n8, CH = S.chords.split(' ').map(chord), n = Math.round(bar * RATE) * 16, out = (k = 1) => new Float32Array(Math.round(n * k)), T0 = (b) => b * n / 16 / RATE;
  const put = (d, a, sec, g) => { const m = d.length; let at = ((Math.round(sec * RATE) % m) + m) % m; for (let i = 0; i < a.length; i++) { d[at] += a[i] * g; if (++at === m) at = 0; } }, near = (p, lo) => lo + (((p - lo) % 12) + 12) % 12;
  const harp = [out(), out()], sing = [out(), out()], air = [out(), out()], clock = out(0.5), lead = out(2), pan = (P, a, t, g, x) => { put(P[0], a, t, g * Math.cos((x + 1) * Math.PI / 4)); put(P[1], a, t, g * Math.sin((x + 1) * Math.PI / 4)); };
  // the harp walks up and down through the chord; the low string on the first beat
  const WALK = S.n8 === 6 ? [[0, 2, 3, 4, 3, 2], [0, 1, 3, 5, 4, 3]] : [[0, 2, 3, 4, 5, 4, 3, 2], [0, 1, 3, 4, 5, 4, 3, 1]]; let V = [62, 67, 71];
  CH.forEach((c, b) => { const t = T0(b), low = near(c.bass, 38), up = []; for (let m = 50; up.length < 7; m++) if (c.tones.includes(m % 12)) up.push(m); pan(harp, B.harp(low), t, 0.8, -0.1);
    WALK[b % 2].forEach((k, e) => { if (e || b % 4 === 0) pan(harp, B.harp(up[k]), t + e * e8 + (B.rnd() - 0.5) * 0.014, (e % 2 ? 0.34 : 0.46) * (0.85 + 0.3 * B.rnd()), -0.45 + 0.1 * k); });
    if (b === 15) up.concat(up.map((m) => m + 12)).slice(1, 9).forEach((m, k) => pan(harp, B.harp(m), t + bar - (8 - k) * 0.075, 0.12 + 0.012 * k, -0.4 + 0.1 * k));   // (a small run up into the first bar)
    // three voices, each goes to the nearest note of the new chord that nobody has yet
    const used = new Set(); V = V.map((v) => { let best = 0, bd = 99; for (let m = 57; m < 75; m++) if (c.tones.includes(m % 12) && !used.has(m)) { const d = Math.abs(m - v) + (m < 60 ? 0.6 : 0); if (d < bd) { bd = d; best = m; } } used.add(best); return best; }); const g = [0.5, 0.55, 0.65, 0.75, 0.6, 0.55, 0.6, 0.65, 1, 1, 1, 0.95, 0.85, 0.85, 0.9, 0.8][b]; V.forEach((m, i) => pan(sing, B.choir(m, Math.round(bar * 50) / 50, 0.6, 0.8), t - 0.25, 0.34 * g, (i - 1) * 0.75));
    // far little bells, one or two in a bar, always notes of the chord
    for (const e of b % 2 ? [3] : [1, 4]) { const k = c.tones[Math.floor(B.rnd() * c.tones.length)]; pan(harp, B.bell(near(k, 86)), t + (e + (B.rnd() < 0.5 ? 0 : 0.5)) * e8, 0.055 + 0.03 * B.rnd(), B.rnd() < 0.5 ? -0.8 : 0.8); } });
  // the wind at the window: two slow breaths in every eight bars, its end melts into its beginning
  const len = n / RATE, over = Math.floor(1.5 * RATE); [0, 1].forEach((s) => { const w = B.wind(len + 1.6, 420, (t) => 0.5 - 0.5 * Math.cos(TAU * (4 * t / len + 0.12 * s)) * (0.75 + 0.25 * Math.sin(TAU * t / len))); for (let i = 0; i < n; i++) air[s][i] = i < over ? w[i] * Math.sqrt(i / over) + w[n + i] * Math.sqrt(1 - i / over) : w[i]; });
  // the little clockwork: a tiny bell on every beat and soft plucked eighths on two notes, a soft low string like a heart
  for (let b = 0; b < 8; b++) { const t = T0(b), c = CH[b], d = CH[b + 8].tones.filter((x) => c.tones.includes(x)), p = near(d.length ? d[0] : 7, 74); for (let e = 0; e < S.n8; e++) put(clock, B.celesta(p + (e % 2 ? 5 : 0)), t + e * e8, e % 2 ? 0.13 : 0.22); put(clock, B.harp(43), t, 0.4); put(clock, B.harp(43), t + e8 * (S.n8 - 1), 0.22); }
  S.tune.forEach((row, b) => { let e = 0; const P = parseBar(row); if (P.reduce((s, x) => s + x.len, 0) !== S.n8) throw new Error(`${id} bar ${b + 1}: ${row}`); for (const x of P) { if (x.n != null) { const t = T0(b) + e * e8 + (B.rnd() - 0.5) * 0.01, g = (e === 0 ? 0.5 : e % 2 ? 0.36 : 0.43) * (b > 23 ? 0.55 : 1); put(lead, B.celesta(x.n), t, g); if (b > 7 && b < 16 && e === 0) put(lead, B.harp(x.n - 12), t + 0.012, g * 0.5); } e += x.len; } });
  const E = (d, side, o) => B.echo(d, { side, round: true, ...o }), base = [0, 1].map((s) => { const h = scale(E(harp[s], s, { wet: 0.34, size: 1.1 }), 0), c = E(sing[s], s, { wet: 0.5, size: 1.25, damp: 0.55 }); return h.map((v, i) => v + 0.9 * c[i] + 0.16 * air[s][i]); });
  // together -31: harp, choir and wind -33.5, the celesta -34.5; the clockwork is far below them until the last half minute
  const beat1 = E(clock, 0, { wet: 0.25 }), tune = E(lead, 1, { wet: 0.42, size: 1.15 }); scale(base, -33.5 - loudness(base)); scale(tune, -34.5 - loudness(tune)); scale(beat1, -36.5 - loudness(beat1)); return { id, rate: RATE, len, bar, base, beat: beat1, tune };
}

// ---------- the short sounds
const UP = [0, 2, 7, 12, 14, 19]; export const PITCH = { star: [0, 5, 12], piece: UP, pop: UP, tock: UP, letter: UP }, VARY = { glow: [0, 5, 7, 12], hop: [0, 5, 7], tap: [0, 5] }, LOOPS = ['magnet', 'torch'];
export function renderMagicSounds() {
  const B = makeBand(5), { harp, celesta, bell, choir, make, mix, sin, N } = B, n = midi, ph = (f) => Math.sin(TAU * f), slide = (f0, f1, k) => (t) => f1 * t + (f0 - f1) * (1 - Math.exp(-k * t)) / k, lo = (c) => { let l = 0; return () => (l += c * (N() - l)); };
  const run = (I, notes, gap, g = 0.5, t0 = 0) => notes.split(' ').map((x, i) => [I(n(x)), t0 + i * gap, g]), S = {}, put = (name, lufs, d, o = {}) => { const e = o.dry ? d : B.echo(d, { wet: o.wet ?? 0.3, size: o.size ?? 0.8, ring: o.ring ?? 0.7 }), f = Math.floor(0.25 * RATE); for (let i = 0; i < f; i++) e[e.length - 1 - i] *= i / f; scale(e, lufs + 3 - loudness(e, 0.4)); let p = 0; for (const v of e) p = Math.max(p, Math.abs(v)); if (p > 0.3) scale(e, 20 * Math.log10(0.3 / p)); S[name] = e; };
  const w1 = lo(0.06), w2 = lo(0.2), w3 = lo(0.1), w4 = lo(0.03), breath = (sec, w, g) => make(sec, (t) => g * w() * Math.sin(Math.PI * cl(t / sec)) ** 2, 0.02);
  // right and wrong, soft and kind
  put('star', -28, mix(1.6, [[bell(n('a5')), 0, 0.5], [bell(n('d6')), 0.09, 0.45], [harp(n('d5')), 0, 0.35]]));
  put('found', -26, mix(2, [...run(harp, 'g4 a4 d5 g5', 0.07, 0.4), ...run(bell, 'd6 g6', 0.12, 0.42, 0.26), [choir(n('d5'), 0.7, 0.2, 0.6), 0.2, 0.18]]));
  put('wrong', -30, mix(1.5, [[choir(n('a4'), 0.22, 0.09, 0.25), 0, 0.4], [choir(n('g4'), 0.4, 0.09, 0.45), 0.3, 0.42], [harp(n('d4')), 0.3, 0.35]]), { wet: 0.25 });   // (two hummed notes, one step down: "oh-oh", never a buzzer)
  put('no', -31, mix(0.7, [[harp(n('d4')), 0, 0.5], [harp(n('c4')), 0.13, 0.45]]), { wet: 0.2, ring: 0.4 });
  put('piece', -27, mix(1.6, [[bell(n('g4')), 0, 0.45], [bell(n('g5')), 0.02, 0.2], [celesta(n('d5')), 0.08, 0.38], [breath(0.9, w1, 1.6), 0, 0.3]]), { wet: 0.4 });
  // the gate: words appear like paper that unfolds; it goes away; the start; the end
  put('open', -29, mix(1.5, [...run(harp, 'd5 g5 a5', 0.09, 0.42), [breath(0.45, w2, 1.2), 0, 0.35]]));
  put('start', -27, mix(2.2, [...run(bell, 'g5 d6', 0.22, 0.42), [bell(n('g6')), 0.48, 0.34], ...run(harp, 'g3 d4 g4', 0.22, 0.5), [choir(n('g4'), 0.9, 0.35, 0.7), 0.1, 0.26], [choir(n('d5'), 0.9, 0.35, 0.7), 0.1, 0.2]]), { wet: 0.42 });
  put('cheer', -26, mix(3.4, [...run(harp, 'g3 a3 d4 g4 a4 d5 g5 a5 d6 g6', 0.055, 0.36), ...['g4', 'b4', 'd5', 'g5'].map((x) => [choir(n(x), 1.5, 0.5, 1.1), 0.35, 0.2]), ...[[0.7, 'd7'], [0.95, 'a6'], [1.15, 'g7'], [1.5, 'd7'], [1.9, 'g6'], [2.2, 'a6']].map(([t, x]) => [bell(n(x)), t, 0.13])]), { wet: 0.45, ring: 1.2 });
  put('win', -25, mix(4.2, [...run(celesta, 'd5 g5 b5', 0.24, 0.5), [celesta(n('d6')), 0.78, 0.5], [bell(n('g6')), 1.2, 0.42], [celesta(n('b5')), 1.2, 0.4], ...run(harp, 'g3 b3 d4 g4', 0.18, 0.4), ...run(harp, 'g3 d4 g4 b4 d5 g5', 0.06, 0.36, 1.2), ...['g4', 'b4', 'd5'].map((x) => [choir(n(x), 1.6, 0.5, 1.2), 1.05, 0.22])]), { wet: 0.42, ring: 1.2 });
  put('lose', -28, mix(3.6, [[celesta(n('e5')), 0, 0.45], [celesta(n('d5')), 0.36, 0.42], [celesta(n('c5')), 0.72, 0.42], [celesta(n('b4')), 1.15, 0.46], [harp(n('c3')), 0, 0.5], [harp(n('g3')), 0.36, 0.3], [harp(n('g2')), 1.15, 0.5], [harp(n('d4')), 1.33, 0.28], [harp(n('g4')), 1.5, 0.28], [choir(n('g4'), 1.2, 0.4, 1), 1, 0.2], [choir(n('b4'), 1.2, 0.4, 1), 1, 0.16]]), { wet: 0.4, ring: 1 });   // (it ends friendly, on the home chord: "again?")
  put('fold', -28, mix(1.8, [...run(harp, 'd4 g4 a4 d5 g5', 0.11, 0.4), ...run(celesta, 'g5 d6', 0.14, 0.24, 0.5), [breath(0.8, w1, 1.8), 0, 0.4]]), { wet: 0.38 });   // (a way opens: boards fold up, a road rolls out)
  // hands and feet
  put('tap', -33, mix(0.5, [[celesta(n('d6')), 0, 0.4]]), { wet: 0.2, ring: 0.3 }); put('grab', -31, mix(0.7, run(harp, 'g4 d5', 0.07, 0.5)), { wet: 0.2, ring: 0.4 }); put('drop', -30, mix(0.8, [[make(0.3, (t) => 0.8 * ph(slide(120, 62, 14)(t)) * Math.exp(-t * 13) + 1.4 * w3() * Math.exp(-t * 24), 0.006), 0, 0.9], [harp(n('g3')), 0.01, 0.4]]), { wet: 0.2, ring: 0.4 });
  put('hop', -36, mix(0.45, [[breath(0.3, w2, 1.3), 0, 0.6], [harp(n('d5')), 0.01, 0.12]]), { wet: 0.15, ring: 0.2 }); put('land', -34, make(0.3, (t) => 0.9 * ph(slide(105, 60, 16)(t)) * Math.exp(-t * 16) + 1.2 * w3() * Math.exp(-t * 26), 0.008), { wet: 0.12, ring: 0.2 }); put('away', -30, mix(1, [...run(harp, 'd5 a4 g4', 0.08, 0.4), [breath(0.6, w1, 1.8), 0, 0.5]]));
  put('pop', -30, mix(0.6, [[make(0.12, (t) => ph(slide(300, 700, 18)(t)) * Math.exp(-t * 26), 0.005), 0, 0.5], [bell(n('g4')), 0.02, 0.3]]), { wet: 0.25, ring: 0.4 }); put('tock', -31, mix(0.4, [[harp(n('g4')), 0, 0.4], [celesta(n('g5')), 0, 0.2]]), { wet: 0.2, ring: 0.3 }); put('letter', -29, mix(0.9, [[celesta(n('g4')), 0, 0.5]]), { wet: 0.3 }); put('bell', -27, mix(1.8, [[bell(n('g5')), 0, 0.5], [bell(n('g5')), 0.24, 0.4], [bell(n('d6')), 0, 0.2]]));
  put('splash', -30, mix(1.1, [[breath(0.5, w2, 1.4), 0, 0.7], ...[[0.06, 520, 980], [0.17, 640, 1240], [0.31, 480, 900], [0.44, 760, 1400]].map(([t, a, b]) => [make(0.14, (u) => ph(slide(a, b, 16)(u)) * Math.exp(-u * 24), 0.005), t, 0.3])]), { wet: 0.35 });
  put('glow', -32, mix(1.4, [[bell(n('d6')), 0, 0.3], [bell(n('d7')), 0.05, 0.1]]), { wet: 0.5 }); put('wake', -33, mix(1.6, [[bell(n('g6')), 0, 0.2], [bell(n('d7')), 0.12, 0.13], [breath(0.9, w4, 3), 0, 0.3]]), { wet: 0.5 });
  // the children's room: the lantern (a small brass latch, then its light glimmers up), the magnet (a hum that lifts)
  put('click@l3', -30, mix(1.5, [[make(0.05, (t) => (0.4 * sin(1450, t) + 0.3 * sin(2310, t)) * Math.exp(-t * 110)), 0, 0.35], ...run(celesta, 'g5 a5 d6 g6', 0.045, 0.26, 0.05), [breath(0.7, w1, 1.5), 0.02, 0.35]]), { wet: 0.42 });
  put('lift', -29, mix(1.4, [[make(0.75, (t) => { const f = slide(196, 294, 5)(t); return (0.55 * ph(f) + 0.25 * ph(2 * f) + 0.12 * ph(3 * f)) * Math.sin(Math.PI * cl(t / 0.75)) ** 0.8 * (0.85 + 0.15 * sin(9, t)); }, 0.04), 0, 0.5], [harp(n('g4')), 0.03, 0.3], [harp(n('d5')), 0.17, 0.3], [bell(n('d6')), 0.32, 0.14]]));
  // loops without a seam: whole waves only
  const loop = (name, lufs, sec, f) => { const d = new Float32Array(Math.round(sec * RATE)); for (let i = 0; i < d.length; i++) d[i] = f(i / RATE); S[name] = scale(d, lufs + 3 - loudness(d)); };
  loop('magnet', -36, 2, (t) => (0.6 * sin(196, t) + 0.25 * sin(294, t) + 0.12 * sin(392.5, t) + 0.05 * sin(588, t)) * (0.8 + 0.2 * sin(3, t))); loop('torch', -44, 2, (t) => (0.4 * sin(1175, t) * (0.5 + 0.5 * sin(1.5, t)) + 0.3 * sin(1568, t) * (0.5 + 0.5 * sin(2, t + 0.1)) + 0.2 * sin(1760, t) * (0.5 + 0.5 * sin(2.5, t + 0.3))));
  S.rate = RATE; return S;
}

// ---------- as a worker: { id } or { sounds: 1 } in, the numbers out
if (typeof WorkerGlobalScope !== 'undefined' && typeof self !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = (e) => { const d = e.data; try { if (d.sounds) { const S = renderMagicSounds(); self.postMessage({ sounds: S, magic: 1 }, Object.values(S).filter((x) => x.buffer).map((x) => x.buffer)); } else { const T = renderMagic(d.id); self.postMessage({ tune: T, magic: 1 }, [T.base[0].buffer, T.base[1].buffer, T.beat.buffer, T.tune.buffer]); } } catch (x) { self.postMessage({ error: String(x), of: d }); } };
