// FOXINO SPORTS · the hearts HUD (Jungle Climb, 18 Dec 2026; owner C2). Three glossy red hearts, top right, under the question strip.
// DOM + CSS only (inline SVG, no canvas, no CSS filters: the animated layers move by transform/opacity only, each on its own layer).
//
//   import { makeHearts } from './hearts.js?v=1';
//   const H = makeHearts(3);                    // once, in build(); options: { top: '140px' | 140 | 'auto' (default: under the strip's 2-line maximum), sound: fn(kind) | false,
//                                               //   sfx: fn(name) (C3's hook: 'heart' on a loss, 'refill' per refilled heart; replaces the built-in sounds), parent }
//   H.lose();                                   // a wrong pick: the rightmost full heart cracks, pops into shards (sound 'crack', then 'pop'); returns the hearts left
//   H.reset();                                  // refill to full, one by one (sound 'refill' each); H.reset(false) at once, no animation
//   H.set(n);                                   // n full hearts at once (no animation)
//   H.count (= H.left) / H.max                  // full hearts now / how many slots
//   H.show(on);                                 // show or hide the row (hidden in the menu and the result screen)
//   H.destroy(); (= H.dispose())                // remove the row and its style
//
// Sound: by default a tiny synthesized crack/pop/refill (Web Audio, quiet, muted with the game's mute). Pass sound: (kind) => … to use the
// game's own sounds instead, or sound: false for none. kinds: 'crack', 'pop', 'refill'.
import { isMuted } from '/penalty/sound.js';

const CSS = `
#hrtRow { position: fixed; right: calc(10px + var(--safe-r, 0px)); top: var(--hrt-top, calc(var(--safe-t, 0px) + 64px + max(48px, 11.5vh))); z-index: 4; display: flex; gap: 4px;
  pointer-events: none; transition: opacity .25s; }
#hrtRow.off { opacity: 0; }
.hrt { position: relative; width: var(--hrt-w, clamp(28px, 8.7vw, 40px)); aspect-ratio: 1 / 0.92; }
.hrt > * { position: absolute; inset: 0; }
.hrt svg { width: 100%; height: 100%; display: block; overflow: visible; }
.hrtFull, .hrtHalf, .hrtShard, .hrtCrack { will-change: transform, opacity; }
.hrtFull { transform-origin: 50% 60%; }
.hrt.full .hrtFull { animation: hrtBeat 2.6s ease-in-out infinite; animation-delay: var(--d, 0s); }
.hrt:not(.full) .hrtFull { opacity: 0; transform: scale(.2); }
.hrt.fill .hrtFull { animation: hrtFill .55s cubic-bezier(.3,1.6,.5,1) both; }
.hrtEmpty { opacity: .9; }
.hrtCrack { opacity: 0; }
.hrt.crack .hrtCrack { animation: hrtCrackIn .3s ease-out both; }
.hrt.crack .hrtFull { animation: hrtShake .3s linear both; }
.hrtHalf { opacity: 0; }
.hrtHalf.l { clip-path: polygon(0 0, 52% 0, 44% 30%, 56% 52%, 46% 72%, 50% 100%, 0 100%); transform-origin: 30% 90%; }
.hrtHalf.r { clip-path: polygon(52% 0, 100% 0, 100% 100%, 50% 100%, 46% 72%, 56% 52%, 44% 30%); transform-origin: 70% 90%; }
.hrt.pop .hrtHalf.l { animation: hrtHalfL .75s cubic-bezier(.4,0,.8,.6) both; }
.hrt.pop .hrtHalf.r { animation: hrtHalfR .75s cubic-bezier(.4,0,.8,.6) both; }
.hrtShard { left: 50%; top: 45%; right: auto; bottom: auto; width: 18%; height: 18%; margin: -9% 0 0 -9%; background: #ff3b4e; border-radius: 2px 6px 1px 5px; opacity: 0; }
.hrt.pop .hrtShard { animation: hrtShard .6s cubic-bezier(.2,.7,.4,1) both; }
@keyframes hrtBeat { 0%, 70%, 100% { transform: scale(1); } 78% { transform: scale(1.09); } 86% { transform: scale(.98); } }
@keyframes hrtFill { 0% { opacity: 0; transform: scale(.2); } 100% { opacity: 1; transform: scale(1); } }
@keyframes hrtShake { 0% { transform: translateX(0) rotate(0); } 25% { transform: translateX(-2px) rotate(-6deg); } 50% { transform: translateX(2px) rotate(5deg); } 75% { transform: translateX(-1px) rotate(-3deg); } 100% { transform: scale(1.06); } }
@keyframes hrtCrackIn { from { opacity: 0; transform: scale(.6); } to { opacity: 1; transform: scale(1); } }
@keyframes hrtHalfL { 0% { opacity: 1; transform: none; } 100% { opacity: 0; transform: translate(-34%, 70%) rotate(-38deg); } }
@keyframes hrtHalfR { 0% { opacity: 1; transform: none; } 100% { opacity: 0; transform: translate(34%, 80%) rotate(34deg); } }
@keyframes hrtShard { 0% { opacity: 1; transform: translate(0, 0) rotate(0) scale(1); } 100% { opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--rt)) scale(.5); } }
@media (prefers-reduced-motion: reduce) { .hrt.full .hrtFull { animation: none; } }
`;
let uid = 0;
// one heart: a soft shadow copy, the red body with a radial shine, a dark rim and a white gloss highlight (all vector)
function heartSVG(id, kind) {
  const P = 'M50 88 C 20 66, 4 50, 4 30 C 4 14, 16 4, 29 4 C 39 4, 46 10, 50 18 C 54 10, 61 4, 71 4 C 84 4, 96 14, 96 30 C 96 50, 80 66, 50 88 Z';
  if (kind === 'empty') return `<svg viewBox="0 0 100 92" aria-hidden="true"><path d="${P}" fill="rgba(40,12,30,.35)" stroke="rgba(255,255,255,.75)" stroke-width="5" stroke-dasharray="1 0"/></svg>`;
  if (kind === 'crack') return `<svg viewBox="0 0 100 92" aria-hidden="true"><path d="M50 16 L45 31 L55 44 L44 58 L51 72 L48 86" fill="none" stroke="#3a0612" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><path d="M55 44 L66 46 M44 58 L35 61" fill="none" stroke="#3a0612" stroke-width="3.5" stroke-linecap="round"/><path d="M50 16 L45 31 L55 44 L44 58 L51 72" fill="none" stroke="#ffd1d6" stroke-width="1.6" stroke-linejoin="round" transform="translate(1.5 0)"/></svg>`;
  return `<svg viewBox="0 0 100 92" aria-hidden="true"><defs><radialGradient id="hg${id}" cx="36%" cy="30%" r="78%"><stop offset="0" stop-color="#ff7a86"/><stop offset=".45" stop-color="#f2122e"/><stop offset="1" stop-color="#a1001a"/></radialGradient></defs>
    <path d="${P}" fill="rgba(60,0,20,.35)" transform="translate(0 4)"/><path d="${P}" fill="url(#hg${id})" stroke="#7a0016" stroke-width="3.5"/>
    <ellipse cx="29" cy="24" rx="13" ry="8" fill="rgba(255,255,255,.85)" transform="rotate(-28 29 24)"/><ellipse cx="73" cy="22" rx="5" ry="3" fill="rgba(255,255,255,.55)" transform="rotate(20 73 22)"/></svg>`;
}

let actx = null;
function synth(kind) {   // a quiet crack / pop / refill blip; nothing when the game is muted or audio isn't unlocked yet
  try { if (isMuted && isMuted()) return; actx = actx || new (window.AudioContext || window.webkitAudioContext)(); if (actx.state !== 'running') return;
    const t = actx.currentTime, g = actx.createGain(); g.connect(actx.destination);
    if (kind === 'crack') { const n = Math.floor(actx.sampleRate * 0.12), b = actx.createBuffer(1, n, actx.sampleRate), d = b.getChannelData(0);
      for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 3) * (i % 97 < 30 ? 1 : 0.35);
      const s = actx.createBufferSource(), f = actx.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 1400; s.buffer = b; s.connect(f); f.connect(g); g.gain.value = 0.22; s.start(t); return; }
    const o = actx.createOscillator(); o.type = kind === 'pop' ? 'triangle' : 'sine'; o.connect(g);
    if (kind === 'pop') { o.frequency.setValueAtTime(620, t); o.frequency.exponentialRampToValueAtTime(140, t + 0.14); g.gain.setValueAtTime(0.2, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.16); o.start(t); o.stop(t + 0.17); }
    else { o.frequency.setValueAtTime(520, t); o.frequency.exponentialRampToValueAtTime(1040, t + 0.12); g.gain.setValueAtTime(0.001, t); g.gain.linearRampToValueAtTime(0.12, t + 0.03); g.gain.exponentialRampToValueAtTime(0.001, t + 0.2); o.start(t); o.stop(t + 0.21); }
  } catch (e) { /* no audio: fine */ }
}

export function makeHearts(n = 3, opts = {}) {
  if (!document.getElementById('hrtCss')) { const st = document.createElement('style'); st.id = 'hrtCss'; st.textContent = CSS; document.head.appendChild(st); }
  const row = document.createElement('div'); row.id = 'hrtRow'; if (typeof opts.top === 'number') row.style.setProperty('--hrt-top', opts.top + 'px'); else if (opts.top && opts.top !== 'auto') row.style.setProperty('--hrt-top', opts.top); (opts.parent || document.body).appendChild(row);
  const play = typeof opts.sfx === 'function' ? (k) => { if (k === 'pop') return; try { opts.sfx(k === 'crack' ? 'heart' : k); } catch (e) { /* the game's sound */ } } : opts.sound === false ? () => {} : typeof opts.sound === 'function' ? (k) => { try { opts.sound(k); } catch (e) { /* the game's sound */ } } : synth;
  const slots = [], timers = new Set(), later = (ms, fn) => { const id = setTimeout(() => { timers.delete(id); fn(); }, ms); timers.add(id); };
  for (let i = 0; i < n; i++) { const s = document.createElement('div'), id = ++uid; s.className = 'hrt full'; s.style.setProperty('--d', (i * 0.18).toFixed(2) + 's');
    let shards = ''; for (let k = 0; k < 6; k++) { const a = -2.6 + k * 1.05 + (k % 2) * 0.3, r = 70 + 40 * ((k * 37) % 5) / 4; shards += `<i class="hrtShard" style="--dx:${(Math.cos(a) * r).toFixed(0)}%;--dy:${(Math.sin(a) * r + 60).toFixed(0)}%;--rt:${(k % 2 ? 1 : -1) * (90 + k * 40)}deg;${k % 3 === 2 ? 'background:#ff9aa6;' : ''}"></i>`; }
    s.innerHTML = `<div class="hrtEmpty">${heartSVG(id, 'empty')}</div><div class="hrtFull">${heartSVG(id, 'full')}</div><div class="hrtCrack">${heartSVG(id, 'crack')}</div>`
      + `<div class="hrtHalf l">${heartSVG(id + 'l', 'full')}</div><div class="hrtHalf r">${heartSVG(id + 'r', 'full')}</div>${shards}`;
    row.appendChild(s); slots.push(s); }
  const H = {
    el: row, max: n, count: n,
    lose() {
      if (H.count <= 0) return 0; const s = slots[--H.count]; timers.forEach((t) => clearTimeout(t)); timers.clear();
      for (let i = 0; i < n; i++) if (i !== H.count) slots[i].className = 'hrt' + (i < H.count ? ' full' : '');
      s.className = 'hrt full crack'; play('crack');
      later(320, () => { s.className = 'hrt pop'; play('pop'); });   // (the body hides at once; the two halves and the shards fly)
      later(1150, () => { if (s.classList.contains('pop')) s.className = 'hrt'; });
      return H.count;
    },
    reset(anim = true) {
      timers.forEach((t) => clearTimeout(t)); timers.clear();
      if (!anim) return H.set(n);
      const from = H.count; H.count = n; for (let i = 0; i < from; i++) slots[i].className = 'hrt full';
      for (let i = from; i < n; i++) { slots[i].className = 'hrt'; later(250 + (i - from) * 220, () => { slots[i].className = 'hrt full fill'; play('refill'); later(600, () => { if (slots[i].classList.contains('fill')) slots[i].className = 'hrt full'; }); }); }
      return n;
    },
    set(k) { timers.forEach((t) => clearTimeout(t)); timers.clear(); H.count = Math.max(0, Math.min(n, k | 0)); slots.forEach((s, i) => { s.className = 'hrt' + (i < H.count ? ' full' : ''); }); return H.count; },
    show(on = true) { row.classList.toggle('off', !on); },
    get left() { return H.count; },
    dispose() { H.destroy(); },
    destroy() { timers.forEach((t) => clearTimeout(t)); timers.clear(); row.remove(); if (!document.getElementById('hrtRow')) { const st = document.getElementById('hrtCss'); if (st) st.remove(); } },
  };
  return H;
}
export const make = makeHearts;
