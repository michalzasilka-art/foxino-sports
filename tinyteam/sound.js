// TINY TEAM · the player of the music and the sounds (23 Dec 2026, Coder 3). The numbers come from magicsound.js, worked out in a worker, so no picture waits for them.
//   import { makeSound } from './sound.js?v=4';
//   const snd = makeSound();                          at once; it begins to sound with the first tap or key
//   snd.music('map' | 'l1' … 'l8' | null, { fade })   glides over to that tune (null = silence)
//   snd.load('l3')                                    works that tune out before it is needed (the van stands at its sign)
//   snd.mood({ beat: 0 .. 1, quiet: 0 .. 1 })         more clockwork (the last thirty seconds) · quieter
//   snd.play('pop', 3, { vol, rate })                 the number makes some of them higher (star, piece, pop, tock, letter, key) · names: see renderMagicSounds in magicsound.js; vol 0.7 = as written
//   snd.power('hot', on, who)                         a power that is held: hot, cold, glue, wind, slow. Its beginning and a quiet hum as long as one of the two holds it
//   snd.loop('magnet', on, { rate })                  magnet, torch, chug, drain: true, false, or a loudness 0 .. 1 every frame
//   snd.stop()                                        everything off (leaving the page's game)
// The sounds of the sport games (sfx.pop, sfx.star … in penalty/sound.js) are exchanged for magical ones too, on this page only.
// HOW LOUD, HOW FAST, WHICH INSTRUMENTS: all numbers stand at the top of magicsound.js (ALL, TONE, ROOMS). The speaker button of the page counts here too (isMuted).
import { isMuted, sfx } from '/penalty/sound.js';
import { ALL, ROOMS, OWN, PITCH, VARY, LOOPS, POWERS, homeOf } from './magicsound.js?v=1';

// a sound of the sport games -> the magical one. pop with words to read = the words of a gate or of a machine appear; without = a small plop, and right after a splash it is the one who fell and comes back
let asks = false; const calm = () => !!(window.TT && window.TT.G && window.TT.G.quiet), card = () => !!document.querySelector('.ttc.gate.on');   // (card: the paper with the words of a gate; asks: a machine asks, G.quiet lasts until the answer)
const words = () => { if (asks && !calm()) asks = false; return asks || card(); };
const SPORT = { click: () => ['tap'], pick: () => ['grab'], step: () => ['hop'], thud: () => ['land'], pop: (good = true) => { if (!good) return ['no']; if (!card() && calm()) asks = true; return [words() ? 'open' : 'pop']; }, star: (k = 0) => ['star', k], aww: () => ['wrong'], whistle: () => ['start'], cheer: () => ['cheer'] };
const BIG = { star: 1, found: 1, piece: 1, win: 1, bravo: 1, cheer: 1, start: 1, bell: 1, fold: 1 };

export function makeSound() {
  let A = null, tapped = false, out, mus, W = null, S = null, want = null, room = 'map', now = null, muted = null, beat = 0.4, quiet = 0, talk = false, since = 0, big = -9, splash = -9; const T = new Map(), wait = new Set(), L = {}, last = {}, held = {};
  const to = (p, v, t = 0.1) => p.setTargetAtTime(v, A.currentTime, t), gain = (v, d) => { const g = A.createGain(); g.gain.value = v; g.connect(d); return g; };
  const got = (d) => { if (d.sounds) { S = d.sounds; if (A) fill(); } if (d.tune) { wait.delete(d.tune.id); T.set(d.tune.id, d.tune); if (T.size > 2) for (const id of T.keys()) if (id !== 'map' && id !== want && id !== d.tune.id && !(now && now.id === id)) { T.delete(id); break; } if (A) begin(); } if (d.error) console.warn('sound', d.error); };
  const again = () => { W = 'none'; if (!S) ask({ sounds: 1 }); for (const id of wait) ask({ id }); };
  const ask = async (m) => { try { if (!W) { W = new Worker(new URL('./magicsound.js?v=1', import.meta.url), { type: 'module' }); W.onmessage = (e) => got(e.data); W.onerror = again; } if (W !== 'none') { W.postMessage(m); return; } } catch (e) { W = 'none'; } const K = await import('./magicsound.js?v=1'); setTimeout(() => got(m.sounds ? { sounds: K.renderMagicSounds() } : { tune: K.renderMagic(m.id) }), 30); };
  const buf = (d, rate) => { const C = Array.isArray(d) ? d : [d], b = A.createBuffer(C.length, C[0].length, rate); C.forEach((x, i) => b.getChannelData(i).set(x)); return b; };
  const fill = () => { if (!S || S.ready) return; const R = S.rate, B = { ready: true, rate: R }; for (const k in S) if (S[k].length) B[k] = buf(S[k], R); S = B; };
  // the audio engine may only start with a tap; it may be MADE before (early(), behind the loading bar: making it took 80 ms and the first tap waited for it). Everything is quiet enough to need no compressor, so nothing pumps
  const make = () => { if (!A) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; try { A = new C({ latencyHint: 'interactive' }); } catch (e) { return; } out = gain(0, A.destination); mus = gain(1, out); fill(); begin(); level(); } }, open = () => { tapped = true; make(); if (A && A.state !== 'running' && !document.hidden) A.resume().catch(() => {}); };   // (an iPhone says "interrupted" after a phone call: the next tap wakes it)
  const level = () => { if (!A) return; const m = isMuted(); if (m !== muted) { muted = m; to(out.gain, m ? 0 : 1, 0.05); } if (!now) return; const w = words(); if (w && !talk) since = A.currentTime; talk = w; const v = song(); if (v !== now.v) { to(now.P.tune.gain, v, v < now.v ? 0.4 : 1.5); now.v = v; } };
  for (const n of ['pointerdown', 'keydown', 'touchend']) addEventListener(n, open, { capture: true, passive: true }); document.addEventListener('visibilitychange', () => { if (A) (document.hidden || !tapped ? A.suspend() : A.resume()).catch(() => {}); }); setInterval(level, 250);   // (level: the speaker button; and while the words of a gate are there the melody steps back, so that the two children can talk: harp and choir stay)
  // three loops that start in the same instant (harp and choir 16 bars, the clockwork 8, the melody 32); two tunes stay in memory, the map's and the last level's. Their numbers go to the audio engine in small steps, one in a picture
  const ready = (N) => { if (N.B) return !!N.B.ok; const B = N.B = {}, K = ['base', 'beat', 'tune'], step = () => { const k = K.shift(); if (!k) { B.ok = true; begin(); return; } B[k] = buf(N[k], N.rate); N[k] = null; setTimeout(step, 20); }; step(); return false; };
  const ticks = () => ALL.calm + (1 - ALL.calm) * Math.max(0, (beat - 0.4) / 0.6), song = () => (!talk ? 1 : A.currentTime - since < ALL.talkFor ? ALL.talk : ALL.talkLong);   // (words that stay longer, as in the boat: the melody comes back half way)
  function begin() {
    if (!A || (now && now.id === want)) return; const N = want && T.get(want); if (N && !ready(N) && !now) return; if (now) { const x = now; now = null; to(x.g.gain, 0, x.fade / 3); setTimeout(() => { for (const s of x.src) try { s.stop(); } catch (e) { /* not started */ } x.g.disconnect(); }, x.fade * 1000 + 300); }
    if (!N || !N.B.ok) return; const t = A.currentTime + 0.06, g = gain(0, mus), P = {}, src = []; for (const [k, v] of [['base', 1], ['beat', ticks()], ['tune', song()]]) { P[k] = gain(v, g); const s = A.createBufferSource(); s.buffer = N.B[k]; s.loop = true; s.connect(P[k]); s.start(t); src.push(s); }
    g.gain.setTargetAtTime(1, t, 0.7); now = { id: want, g, P, src, fade: 0.9, v: song() }; }
  const M = {
    early() { make(); if (A && !tapped) A.suspend().catch(() => {}); },   // (some browsers would let it sound at once: it still waits for the first tap)
    get context() { return A; }, get ready() { return !!S; }, get playing() { return now ? now.id : null; }, get out() { return out; }, open,
    music(id, q = {}) { want = id ? (ROOMS[id] ? id : 'map') : null; for (const n of POWERS) { held[n] = null; if (L[n]) M.loop(n, 0); } if (want) room = want; if (now) now.fade = q.fade ?? 0.9; if (want) M.load(want); begin(); },
    load(id) { if (ROOMS[id] && !T.has(id) && !wait.has(id)) { wait.add(id); ask({ id }); } },
    mood(q) { if ((q.beat ?? beat) === beat && (q.quiet ?? quiet) === quiet) return; beat = q.beat ?? beat; quiet = q.quiet ?? quiet; if (!A) return; to(mus.gain, 1 - 0.6 * quiet, 0.3); if (now) to(now.P.beat.gain, ticks(), 2); },
    play(n, k, q = {}) {
      if (!A || muted || A.state !== 'running' || !S || !S.ready) return; const t = A.currentTime, own = OWN[room]; if (own && own[n]) n = own[n]; if (want) n = n === 'win' ? 'bravo' : n === 'lose' ? 'down' : n;   // (while the level's music plays these two are small ones in the middle of it: a guest is fed, down the plughole; the long ones come at the end, when the music has gone)
      if (n === 'pop' && t - splash < 0.4) n = 'away'; if (n === 'splash') splash = t;
      const b = S[n]; if (!b || (last[n] && t - last[n] < 0.03)) return; last[n] = t; const up = PITCH[n], some = VARY[n], i = Math.max(0, Math.round(+k || 0)), half = homeOf(room) + (up ? up[Math.min(i, up.length - 1)] : some ? some[Math.floor(Math.random() * some.length)] : 0); let v = q.vol != null ? q.vol / 0.7 : 1; if (BIG[n]) { if (t - big < 0.15) v *= 0.4; big = t; }   // (two big ones at the same time: the second one stays small)
      const s = A.createBufferSource(); s.buffer = b; s.playbackRate.value = (q.rate || 1) * 2 ** (half / 12); s.connect(v === 1 ? out : gain(v, out)); s.start(); },
    power(n, on, who = 'a') { if (!POWERS.includes(n)) return; const h = held[n] = held[n] || {}, was = h.a || h.b; h[who] = !!on; const is = h.a || h.b; if (on) M.play('on-' + n); if (!!was !== !!is) M.loop(n, is ? 1 : 0); },
    loop(n, on, q = {}) { if (!A || !S || !S.ready || !S[n] || !LOOPS.includes(n)) return; const v = on === true ? 1 : on || 0; let l = L[n]; if (!l) { if (v < 0.01) return; const g = gain(0, out), s = A.createBufferSource(); s.buffer = S[n]; s.loop = true; s.connect(g); s.start(); l = L[n] = { g, s, v: 0, r: 0 }; } if (l.end && v >= 0.01) { clearTimeout(l.end); l.end = 0; }
      if (Math.abs(v - l.v) > 0.01) { l.v = v; to(l.g.gain, v, 0.2); } const r = (q.rate || 1) * 2 ** (homeOf(room) / 12); if (Math.abs(r - l.r) > 0.01) { if (l.r) to(l.s.playbackRate, r, 0.1); else l.s.playbackRate.value = r; l.r = r; } if (v < 0.01 && !l.end) l.end = setTimeout(() => { if (L[n] === l) { to(l.g.gain, 0, 0.05); l.s.stop(A.currentTime + 0.3); delete L[n]; } }, 1500); },
    stop() { M.music(null); for (const n in L) M.loop(n, 0); },
  };
  for (const k in SPORT) sfx[k] = (...a) => M.play(...SPORT[k](...a));   // (this page's own copy: the other games are other pages)
  ask({ sounds: 1 }); return M;
}
