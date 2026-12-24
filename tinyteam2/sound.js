// TINY TEAM · the player of the music and the sounds (23 Dec 2026, Coder 3). The numbers come from tunes.js, worked out in a worker, so no picture waits for them.
//   import { makeSound } from './sound.js?v=3';
//   const snd = makeSound();                          at once; it begins to sound with the first tap or key
//   snd.music('map' | 'l1' … 'l8' | null, { fade })   glides over to that tune (null = silence)
//   snd.mood({ beat: 0 .. 1, quiet: 0 .. 1 })         more drums (the last thirty seconds) · quieter (somebody reads a card)
//   snd.play('pop', 3, { vol, rate })                 the number makes some of them higher (key, tock, pop, letter, piece) · names: see tunes.js
//   snd.loop('magnet', on, { vol, rate })             motor, magnet, drain, chug, torch: true, false, or a loudness 0 .. 1 every frame
//   snd.stop()                                        everything off (leaving the page's game)
// The speaker button of the page counts here too (penalty/sound.js: isMuted).
import { isMuted } from '/penalty/sound.js';
import { PITCH, SCALE, LOOPS } from './tunes.js?v=1';

export function makeSound(o = {}) {
  let A = null, tapped = false, out, mus, fx, W = null, S = null, want = null, now = null, muted = null, beat = 0.4, quiet = 0; const T = new Map(), wait = new Set(), L = {}, last = {}, MIX = { base: 0.62, beat: 0.85, tune: 0.6 };
  const cl = (v, a, b) => Math.max(a, Math.min(b, v)), to = (p, v, t = 0.1) => p.setTargetAtTime(v, A.currentTime, t), gain = (v, d) => { const g = A.createGain(); g.gain.value = v; g.connect(d); return g; };
  const got = (d) => { if (d.sounds) { S = {}; for (const k in d.sounds) if (k !== 'rate') S[k] = d.sounds[k]; S.rate = d.sounds.rate; if (A) fill(); } if (d.tune) { wait.delete(d.tune.id); T.set(d.tune.id, d.tune); if (A) begin(); } if (d.error) console.warn('sound', d.error); };
  const ask = async (m) => { try { if (!W) { W = new Worker(new URL('./tunes.js?v=1', import.meta.url), { type: 'module' }); W.onmessage = (e) => got(e.data); W.onerror = () => { W = 'none'; again(); }; } if (W !== 'none') { W.postMessage(m); return; } } catch (e) { W = 'none'; } const K = await import('./tunes.js?v=1'); setTimeout(() => got(m.sounds ? { sounds: K.renderSounds() } : { tune: K.renderTune(m.id) }), 30); };
  const again = () => { if (!S) ask({ sounds: 1 }); for (const id of wait) ask({ id }); };
  const buf = (d, rate) => { const b = A.createBuffer(1, d.length, rate); b.getChannelData(0).set(d); return b; };
  const fill = () => { if (S.ready) return; const R = S.rate, B = { ready: true, rate: R }; for (const k in S) if (S[k].length) B[k] = buf(S[k], R); S = B; };
  // the audio engine may only start with a tap; it may be MADE before (early(), behind the loading bar: making it took 80 ms and the first tap waited for it)
  const make = () => { if (!A) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; try { A = new C({ latencyHint: 'interactive' }); } catch (e) { return; } const cp = A.createDynamicsCompressor(); cp.threshold.value = -14; cp.ratio.value = 5; cp.connect(A.destination); out = gain(0, cp); mus = gain(o.music ?? 0.5, out); fx = gain(o.fx ?? 0.9, out); if (S) fill(); begin(); level(); } }, open = () => { tapped = true; make(); if (A && A.state === 'suspended' && !document.hidden) A.resume().catch(() => {}); };
  const level = () => { if (!A) return; const m = isMuted(); if (m !== muted) { muted = m; to(out.gain, m ? 0 : 1, 0.05); } };
  for (const n of ['pointerdown', 'keydown', 'touchend']) addEventListener(n, open, { capture: true, passive: true }); document.addEventListener('visibilitychange', () => { if (A) (document.hidden || !tapped ? A.suspend() : A.resume()).catch(() => {}); }); setInterval(level, 250);
  // three loops that start in the same instant (the melody is twice as long); two tunes at most stay in memory
  function begin() {
    if (!A || (now && now.id === want)) return; if (now) { const x = now; now = null; to(x.g.gain, 0, x.fade / 3); setTimeout(() => { for (const s of x.src) try { s.stop(); } catch (e) { /* not started */ } x.g.disconnect(); }, x.fade * 1000 + 300); }
    const N = want && T.get(want); if (!N) return; const t = A.currentTime + 0.06, g = gain(0, mus), P = {}, src = []; for (const k of ['base', 'beat', 'tune']) { P[k] = gain(k === 'beat' ? MIX.beat * beat : MIX[k], g); const s = A.createBufferSource(); s.buffer = N.B ? N.B[k] : ((N.B = N.B || {})[k] = buf(N[k], N.rate)); s.loop = true; s.connect(P[k]); s.start(t); src.push(s); }
    g.gain.setTargetAtTime(1, t, 0.25); now = { id: want, g, P, src, fade: 0.9 }; for (const id of T.keys()) if (T.size > 2 && id !== want) { T.delete(id); break; } }
  const M = {
    early() { make(); if (A && !tapped) A.suspend().catch(() => {}); },   // (some browsers would let it sound at once: it still waits for the first tap)
    get context() { return A; }, get fx() { return fx; }, get ready() { return !!S; }, get playing() { return now ? now.id : null; }, open,
    music(id, q = {}) { want = id === 'test' ? 'map' : id || null; id = want; if (now) now.fade = q.fade ?? 0.9; if (id && !T.has(id) && !wait.has(id)) { wait.add(id); ask({ id }); } begin(); },
    load(id) { if (!T.has(id) && !wait.has(id)) { wait.add(id); ask({ id }); } },
    mood(q) { if ((q.beat ?? beat) === beat && (q.quiet ?? quiet) === quiet) return; beat = q.beat ?? beat; quiet = q.quiet ?? quiet; if (!A) return; to(mus.gain, (o.music ?? 0.5) * (1 - 0.6 * quiet), 0.2); if (now) to(now.P.beat.gain, MIX.beat * beat, 0.6); },
    play(n, k, q = {}) { if (!A || !S || !S[n] || muted || A.state !== 'running') return; const t = A.currentTime; if (last[n] && t - last[n] < 0.03) return; last[n] = t; const s = A.createBufferSource(), i = Math.max(0, Math.round(+k || 0)); s.buffer = S[n]; s.playbackRate.value = (q.rate || 1) * (PITCH[n] ? 2 ** ((SCALE[i % SCALE.length] + 12 * Math.min(1, Math.floor(i / SCALE.length))) / 12) : 1 + (Math.random() - 0.5) * 0.05); s.connect(gain(q.vol ?? 0.7, fx)); s.start(); },
    loop(n, on, q = {}) { if (!A || !S || !S[n] || !LOOPS.includes(n)) return; const v = (on === true ? 1 : on || 0) * (q.vol ?? 0.5); let l = L[n]; if (!l) { if (v < 0.01) return; const g = gain(0, fx), s = A.createBufferSource(); s.buffer = S[n]; s.loop = true; s.connect(g); s.start(); l = L[n] = { g, s, v: 0, r: 1, off: 0 }; } if (Math.abs(v - l.v) > 0.01) { l.v = v; to(l.g.gain, v, 0.08); } const r = q.rate || 1; if (Math.abs(r - l.r) > 0.01) { l.r = r; to(l.s.playbackRate, r, 0.1); } if (v < 0.01) { l.off = l.off || A.currentTime; if (A.currentTime - l.off > 2) { l.s.stop(); l.g.disconnect(); delete L[n]; } } else l.off = 0; },
    stop() { M.music(null); for (const n in L) M.loop(n, 0); },
  };
  ask({ sounds: 1 }); return M;
}
