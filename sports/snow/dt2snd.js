// DARTS, the show hall: its sounds (23 Dec 2026, C5), made in code, no downloads. Coder 3's stadium (toy/toystad.js) brings the crowd, the clapping, the heartbeat and the music;
// here is only what belongs to a dart: it leaves the hand, it flies, it bites into the board, it bounces off, it droops and falls; the lines that lock.
//   const SND = makeSound();  SND.start() after the tap on PLAY; everything of toystad.js is there too (SND.crowd, cheer, ooh, aww, clap, heart, music, hit, finish, stop)
import { isMuted } from '/penalty/sound.js';
import { makeStadium } from '../toy/toystad.js?v=1';

export function makeSound() {
  const B = makeStadium(), live = () => B.ctx && B.nodes && !isMuted(), R = (a, b) => a + Math.random() * (b - a);
  const gain = (v, d) => { const g = B.ctx.createGain(); g.gain.value = v; g.connect(d); return g; };
  function tone(type, f0, f1, dur, vol, at = 0, att = 0.003) { if (!live()) return; const A = B.ctx, t = A.currentTime + at, q = A.createOscillator(), g = gain(0, B.nodes.fx); q.type = type; q.frequency.setValueAtTime(f0, t); q.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + att); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); q.connect(g); q.start(t); q.stop(t + dur + 0.03); }
  function puff(b, type, f0, f1, dur, vol, q = 0.8, at = 0, peak = 0.2) { if (!live()) return; const A = B.ctx, t = A.currentTime + at, s = A.createBufferSource(), g = gain(0, B.nodes.fx), f = A.createBiquadFilter(); f.type = type; f.Q.value = q; f.connect(g); s.buffer = B.nodes.b[b]; s.connect(f); f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(40, f1), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + dur * peak); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.start(t, Math.random()); s.stop(t + dur + 0.03); }
  // a wobbling note: a ruler on the edge of a table
  function boing(f, dur, vol) { if (!live()) return; const A = B.ctx, t = A.currentTime, q = A.createOscillator(), l = A.createOscillator(), g = gain(0, B.nodes.fx), d = gain(f * 0.42, q.frequency); q.type = 'triangle'; q.frequency.setValueAtTime(f, t); q.frequency.linearRampToValueAtTime(f * 1.7, t + dur); l.frequency.setValueAtTime(26, t); l.frequency.linearRampToValueAtTime(11, t + dur); d.gain.setValueAtTime(f * 0.42, t); d.gain.linearRampToValueAtTime(0.01, t + dur); l.connect(d); q.connect(g); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); q.start(t); l.start(t); q.stop(t + dur); l.stop(t + dur); }
  return Object.assign(Object.create(B), {
    lock(second) { const f = second ? 880 : 587; tone('square', f, f, 0.05, 0.10); tone('sine', f, f * 1.01, 0.22, 0.34, 0.01); tone('sine', 120, 70, 0.09, 0.5); },   // (the two locks are the two notes of a door bell, upwards)
    throwIt() { puff('pink', 'bandpass', 500, 2300, 0.26, 0.85, 1.1, 0, 0.35); }, fly(k = 1) { puff('white', 'bandpass', 3200, 900, 0.7, 0.16 * k, 2.4, 0, 0.3); },
    // the hit: a deep knock, the bristle that gives way, the shaft that hums
    thunk(k = 1) { tone('sine', 190, 48, 0.2, 1.0 * k); tone('triangle', 420, 160, 0.06, 0.5 * k); puff('white', 'lowpass', 2600, 500, 0.06, 0.9 * k, 0.7, 0, 0.05); tone('sine', 310, 296, 0.36, 0.10 * k, 0.02); },
    small(i = 0) { const p = [1, 1.12, 0.9][i % 3]; tone('sine', 230 * p, 80 * p, 0.12, 0.6); puff('white', 'lowpass', 2200, 600, 0.045, 0.5, 0.7, 0, 0.05); },
    bull() { for (const [i, f] of [784, 988, 1175, 1568].entries()) tone('triangle', f, f, 0.34, 0.2, 0.06 + i * 0.065); }, good() { for (const [i, f] of [659, 880].entries()) tone('triangle', f, f, 0.26, 0.17, 0.05 + i * 0.07); },
    boing() { boing(R(165, 190), 0.75, 0.42); tone('sine', 260, 120, 0.09, 0.6); }, clonk() { tone('sine', 640, 600, 0.3, 0.34); tone('triangle', 1290, 1210, 0.16, 0.16); tone('sine', 160, 90, 0.09, 0.6); }, droop() { tone('sine', 620, 170, 0.5, 0.2, 0, 0.05); tone('triangle', 900, 240, 0.5, 0.06, 0, 0.05); }, floor() { B.bounce(0.7); },
    lamps() { tone('sine', 70, 38, 0.5, 0.9); puff('pink', 'lowpass', 500, 90, 0.5, 0.6, 0.6, 0, 0.05); }, steps(i) { puff('pink', 'lowpass', i % 2 ? 520 : 440, 150, 0.09, 0.34, 0.6, 0, 0.1); },
  });
}
