// TINY TEAM · the player of the music and the sounds (23 Dec 2026, Coder 3). The numbers come from magicsound.js (the magical ones) and tunes.js (the first ones), worked out in workers, so no picture waits for them.
//   import { makeSound } from './sound.js?v=4';
//   const snd = makeSound();                          at once; it begins to sound with the first tap or key
//   snd.music('map' | 'l1' … 'l8' | null, { fade })   glides over to that tune (null = silence)
//   snd.load('l3')                                    works that tune out before it is needed (the van stands at its sign)
//   snd.mood({ beat: 0 .. 1, quiet: 0 .. 1 })         more clockwork (the last thirty seconds) · quieter (somebody reads a card)
//   snd.play('pop', 3, { vol, rate })                 the number makes some of them higher (key, tock, pop, letter, piece) · names: see magicsound.js and tunes.js
//   snd.loop('magnet', on, { vol, rate })             motor, magnet, drain, chug, torch: true, false, or a loudness 0 .. 1 every frame
//   snd.stop()                                        everything off (leaving the page's game)
// ROOMS THAT ARE MAGICAL ALREADY are the ones in MAGIC (magicsound.js): there the music, all sounds and also the sounds of the sport games (sfx.pop, sfx.star …) are the new ones. The other rooms sound as before.
// The speaker button of the page counts here too (penalty/sound.js: isMuted).
import { isMuted, sfx } from '/penalty/sound.js';
import { PITCH, SCALE, LOOPS } from './tunes.js?v=1';
import { MAGIC, KEY, PITCH as STEPS, VARY, LOOPS as HUMS } from './magicsound.js?v=1';

// a sound of the sport games -> the magical one. pop = the words of a gate appear; right after a splash it is the one who fell and comes back
const SPORT = { click: () => ['tap'], pick: () => ['grab'], step: () => ['hop'], thud: () => ['land'], pop: (good = true) => [good ? 'open' : 'no'], star: (k = 0) => ['star', k], aww: () => ['wrong'], whistle: () => ['start'], cheer: () => ['cheer'] };
const BIG = { star: 1, found: 1, piece: 1, win: 1, cheer: 1, start: 1, bell: 1 };

export function makeSound(o = {}) {
  let A = null, tapped = false, out, mus, fx, outM, musM, want = null, room = null, now = null, muted = null, beat = 0.4, quiet = 0, talk = 0, big = -9, splash = -9; const S = {}, W = {}, T = new Map(), wait = new Set(), L = {}, last = {}, MIX = { base: 0.62, beat: 0.85, tune: 0.6 };
  const cl = (v, a, b) => Math.max(a, Math.min(b, v)), to = (p, v, t = 0.1) => p.setTargetAtTime(v, A.currentTime, t), gain = (v, d) => { const g = A.createGain(); g.gain.value = v; g.connect(d); return g; }, isNew = (id) => !!MAGIC[id], FILE = { new: './magicsound.js?v=1', old: './tunes.js?v=1' };
  const got = (d, kind) => { if (d.sounds) { S[kind] = d.sounds; if (A) fill(kind); } if (d.tune) { wait.delete(d.tune.id); T.set(d.tune.id, d.tune); if (T.size > 3) for (const id of T.keys()) if (id !== want && id !== d.tune.id && !(now && now.id === id)) { T.delete(id); break; } if (A) begin(); } if (d.error) console.warn('sound', d.error); };
  const ask = async (m, kind = isNew(m.id) ? 'new' : 'old') => { try { if (!W[kind]) { const w = W[kind] = new Worker(new URL(FILE[kind], import.meta.url), { type: 'module' }); w.onmessage = (e) => got(e.data, kind); w.onerror = () => { W[kind] = 'none'; if (!S[kind]) ask({ sounds: 1 }, kind); for (const id of wait) if (isNew(id) === (kind === 'new')) ask({ id }); }; } if (W[kind] !== 'none') { W[kind].postMessage(m); return; } } catch (e) { W[kind] = 'none'; } const K = await import(FILE[kind]); setTimeout(() => got(m.sounds ? { sounds: (K.renderMagicSounds || K.renderSounds)() } : { tune: (K.renderMagic || K.renderTune)(m.id) }, kind), 30); };
  const buf = (d, rate) => { const C = Array.isArray(d) ? d : [d], b = A.createBuffer(C.length, C[0].length, rate); C.forEach((x, i) => b.getChannelData(i).set(x)); return b; };
  const fill = (kind) => { const s = S[kind]; if (!s || s.ready) return; const R = s.rate, B = { ready: true, rate: R }; for (const k in s) if (s[k].length) B[k] = buf(s[k], R); S[kind] = B; };
  // the audio engine may only start with a tap; it may be MADE before (early(), behind the loading bar: making it took 80 ms and the first tap waited for it). The magical sounds need no compressor (they are quiet), so nothing pumps
  const make = () => { if (!A) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; try { A = new C({ latencyHint: 'interactive' }); } catch (e) { return; } const cp = A.createDynamicsCompressor(); cp.threshold.value = -14; cp.ratio.value = 5; cp.connect(A.destination); out = gain(0, cp); mus = gain(o.music ?? 0.5, out); fx = gain(o.fx ?? 0.9, out); outM = gain(0, A.destination); musM = gain(1, outM); fill('old'); fill('new'); begin(); level(); } }, open = () => { tapped = true; make(); if (A && A.state !== 'running' && !document.hidden) A.resume().catch(() => {}); };   // (an iPhone says "interrupted" after a phone call: the next tap wakes it)
  const level = () => { if (!A) return; const m = isMuted(); if (m !== muted) { muted = m; to(out.gain, m ? 0 : 1, 0.05); to(outM.gain, m ? 0 : 1, 0.05); } if (talk && A.currentTime > talk) speak(false); };
  for (const n of ['pointerdown', 'keydown', 'touchend']) addEventListener(n, open, { capture: true, passive: true }); document.addEventListener('visibilitychange', () => { if (A) (document.hidden || !tapped ? A.suspend() : A.resume()).catch(() => {}); }); setInterval(level, 250);
  // three loops that start in the same instant (the melody is twice as long); two tunes at most stay in memory. Their numbers go to the audio engine in small steps, one in a picture
  const ready = (N) => { if (N.B && N.B.ok) return true; if (N.B) return false; const B = N.B = {}, K = ['base', 'beat', 'tune'], step = () => { const k = K.shift(); if (!k) { B.ok = true; begin(); return; } B[k] = buf(N[k], N.rate); N[k] = null; setTimeout(step, 20); }; step(); return false; };
  const ticks = (id, b) => (isNew(id) ? 0.28 + 1.2 * Math.max(0, b - 0.4) : MIX.beat * b), song = () => (talk ? 0.3 : 1);
  function begin() {
    if (!A || (now && now.id === want)) return; const N = want && T.get(want); if (N && !ready(N) && !now) return; if (now) { const x = now; now = null; to(x.g.gain, 0, x.fade / 3); setTimeout(() => { for (const s of x.src) try { s.stop(); } catch (e) { /* not started */ } x.g.disconnect(); }, x.fade * 1000 + 300); }
    if (!N || !N.B.ok) return; const t = A.currentTime + 0.06, M = isNew(want), g = gain(0, M ? musM : mus), P = {}, src = []; for (const k of ['base', 'beat', 'tune']) { P[k] = gain(k === 'beat' ? ticks(want, beat) : M ? (k === 'tune' ? song() : 1) : MIX[k], g); const s = A.createBufferSource(); s.buffer = N.B[k]; s.loop = true; s.connect(P[k]); s.start(t); src.push(s); }
    g.gain.setTargetAtTime(1, t, M ? 0.7 : 0.25); now = { id: want, g, P, src, fade: 0.9 }; for (const id of T.keys()) if (T.size > 2 && id !== want) { T.delete(id); break; } }
  // the words of a gate are there: the celesta steps back while the two children talk, harp and choir stay. It comes back with the answer, or after half a minute
  const speak = (on) => { if (!A) return; const v = !!talk; talk = on ? A.currentTime + 30 : 0; if (v !== on && now && isNew(now.id)) to(now.P.tune.gain, song(), on ? 0.4 : 1.2); };
  const magic = (n, k, q) => { const B = S.new, t = A.currentTime; if (n === 'open') { if (t - splash < 0.4) n = 'away'; else speak(true); } else if (talk && (n === 'star' || n === 'wrong')) speak(false); if (n === 'splash') splash = t;
    const b = B[`${n}@${room}`] || B[n]; if (!b) return false; if (last[n] && t - last[n] < 0.03) return true; last[n] = t; const up = STEPS[n], some = VARY[n], i = Math.max(0, Math.round(+k || 0)), half = (KEY[room] || 0) + (up ? up[Math.min(i, up.length - 1)] : some ? some[Math.floor(Math.random() * some.length)] : 0); let v = q.vol != null ? q.vol / 0.7 : 1; if (BIG[n]) { if (t - big < 0.15) v *= 0.4; big = t; }   // (two big ones at the same time: the second one stays small)
    const s = A.createBufferSource(); s.buffer = b; s.playbackRate.value = (q.rate || 1) * 2 ** (half / 12); s.connect(v === 1 ? outM : gain(v, outM)); s.start(); return true; };
  const awake = () => A && !muted && A.state === 'running';
  const M = {
    early() { make(); if (A && !tapped) A.suspend().catch(() => {}); },   // (some browsers would let it sound at once: it still waits for the first tap)
    get context() { return A; }, get ready() { return !!S.old && !!S.new; }, get playing() { return now ? now.id : null; }, get magic() { return isNew(room); }, get out() { return outM; }, open,
    music(id, q = {}) { want = id === 'test' ? 'map' : id || null; id = want; if (id) { room = id; if (talk) speak(false); } if (now) now.fade = q.fade ?? 0.9; if (id) M.load(id); begin(); },
    load(id) { if (!T.has(id) && !wait.has(id)) { wait.add(id); ask({ id }); } },
    mood(q) { if ((q.beat ?? beat) === beat && (q.quiet ?? quiet) === quiet) return; beat = q.beat ?? beat; quiet = q.quiet ?? quiet; if (!A) return; to(mus.gain, (o.music ?? 0.5) * (1 - 0.6 * quiet), 0.2); to(musM.gain, 1 - 0.6 * quiet, 0.3); if (now) to(now.P.beat.gain, ticks(now.id, beat), isNew(now.id) ? 2 : 0.6); },
    play(n, k, q = {}) { if (!awake()) return; if (isNew(room) && S.new && S.new.ready && magic(n, k, q)) return; const B = S.old; if (!B || !B[n]) return; const t = A.currentTime; if (last[n] && t - last[n] < 0.03) return; last[n] = t; const s = A.createBufferSource(), i = Math.max(0, Math.round(+k || 0)); s.buffer = B[n]; s.playbackRate.value = (q.rate || 1) * (PITCH[n] ? 2 ** ((SCALE[i % SCALE.length] + 12 * Math.min(1, Math.floor(i / SCALE.length))) / 12) : 1 + (Math.random() - 0.5) * 0.05); s.connect(gain(q.vol ?? 0.7, fx)); s.start(); },
    loop(n, on, q = {}) { if (!A) return; const m = isNew(room) && HUMS.includes(n), B = m ? S.new : S.old; if (!B || !B.ready || !B[n] || !(m || LOOPS.includes(n))) return; const v = (on === true ? 1 : on || 0) * (m ? 1 : q.vol ?? 0.5); let l = L[n]; if (!l) { if (v < 0.01) return; const g = gain(0, m ? outM : fx), s = A.createBufferSource(); s.buffer = B[n]; s.loop = true; if (m) s.playbackRate.value = 2 ** ((KEY[room] || 0) / 12); s.connect(g); s.start(); l = L[n] = { g, s, v: 0, r: 1, off: 0 }; } if (Math.abs(v - l.v) > 0.01) { l.v = v; to(l.g.gain, v, m ? 0.2 : 0.08); } const r = q.rate || 1; if (Math.abs(r - l.r) > 0.01) { l.r = r; to(l.s.playbackRate, r, 0.1); } if (v < 0.01) { l.off = l.off || A.currentTime; if (A.currentTime - l.off > 2) { l.s.stop(); l.g.disconnect(); delete L[n]; } } else l.off = 0; },
    stop() { M.music(null); for (const n in L) M.loop(n, 0); },
  };
  // this page's own copy of the sport sounds: in a magical room they are the magical ones (this page only, the other games have their own copy)
  for (const k in SPORT) { const old = sfx[k]; sfx[k] = (...a) => { if (isNew(room) && S.new && S.new.ready) { M.play(...SPORT[k](...a)); return; } return old && old.apply(sfx, a); }; }
  ask({ sounds: 1 }, 'old'); ask({ sounds: 1 }, 'new'); return M;
}
