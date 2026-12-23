// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the rhythm bar. Michal's five parts stay: RED 15 | YELLOW 20 | GREEN 30 | YELLOW 20 | RED 15 of the six seconds, and his salmon:
// it swims along the bar like up a river in Alaska. The bar hangs in the question panel (toyask.js) where its own thin line was, so eyes go question → bar → answers.
//   const B = makeBar(); B.show(); B.set(u); B.beat(k); B.stop(zone, ok); B.hide();
const FISH = '<svg viewBox="0 0 64 34" aria-hidden="true"><path d="M3 6c5 1 9 5 12 9C20 6 32 1 44 4c9 2 15 8 17 13-3 6-9 11-18 13-12 2-23-3-28-11-3 4-7 8-12 9 3-7 3-15 0-22z" fill="#ff7a55" stroke="#221c46" stroke-width="3" stroke-linejoin="round"/><path d="M20 19c6 6 16 9 26 6 6-2 10-5 12-8-10 3-26 5-38 2z" fill="#ffd9c4"/><path d="M29 4c2-3 7-5 11-3-1 2-2 3-3 4" fill="#e2543c" stroke="#221c46" stroke-width="2.400" stroke-linejoin="round"/><circle cx="50" cy="13" r="3.600" fill="#fff" stroke="#221c46" stroke-width="2"/><circle cx="51" cy="13" r="1.600" fill="#221c46"/></svg>';
const CSS = `
body.pd2 .ta-bar { display: none; }
body.pd2 .ta-q { padding-bottom: 13px; }
#pdBar { position: relative; display: flex; height: 28px; margin: 9px 0 3px; border-radius: 14px; border: 3px solid #221c46; background: #221c46; font: 400 13px/22px 'Lilita One', sans-serif; letter-spacing: .4px; color: #221c46; }
#pdBar s { text-decoration: none; text-align: center; white-space: nowrap; overflow: hidden; position: relative; }
#pdBar s::after { content: ''; position: absolute; left: 0; right: 0; top: 0; height: 38%; background: rgba(255, 255, 255, .28); }
#pdBar s.r { flex: 0 0 15%; background: #f0566a; } #pdBar s.y { flex: 0 0 20%; background: #ffc928; } #pdBar s.g { flex: 0 0 30%; background: #3ddc6e; box-shadow: inset 2px 0 0 #221c46, inset -2px 0 0 #221c46; }
#pdBar s:first-child { border-radius: 11px 0 0 11px; } #pdBar s:nth-child(5) { border-radius: 0 11px 11px 0; }
#pdBar u { position: absolute; left: 0; top: 50%; width: 52px; height: 28px; margin: -17px 0 0 -30px; will-change: transform; filter: drop-shadow(0 2px 0 rgba(34, 28, 70, .5)); } #pdBar u svg { display: block; width: 100%; height: 100%; }
#pdBar.now s.g { background: #7dff9f; }
#pdBar em { display: none; font-style: normal; } #pdBar em svg { width: 15px; height: 12px; margin-left: 4px; vertical-align: -1px; animation: pdArr .7s ease-in-out infinite alternate; } @keyframes pdArr { to { transform: translateX(4px); } }
#pdBar.early s:nth-child(2) i, #pdBar.early s.g i, #pdBar.late s.g i { display: none; } #pdBar.early s:nth-child(2) em, #pdBar.early s.g em, #pdBar.late s.g em { display: inline; } #pdBar i { font-style: normal; }
#pdBar.early s.g, #pdBar.late s.g { animation: pdGlow .7s ease-in-out infinite alternate; } @keyframes pdGlow { to { background: #a6ffbd; } }
#pdBar.good { box-shadow: 0 0 0 4px rgba(61, 220, 110, .55); } #pdBar.bad { box-shadow: 0 0 0 4px rgba(240, 86, 106, .5); }
@media (min-width: 700px) and (min-height: 560px) { #pdBar { height: 34px; line-height: 28px; font-size: 16px; border-radius: 17px; } #pdBar u { width: 62px; height: 33px; margin: -20px 0 0 -36px; } }
@media (max-height: 520px) and (min-aspect-ratio: 1/1) { #pdBar { height: 30px; line-height: 24px; font-size: 15px; margin: 6px 0 1px; } #pdBar u { width: 58px; height: 31px; margin: -18px 0 0 -34px; } body.pd2 .ta-q { padding-bottom: 9px; } }
`;

export function makeBar() {
  if (!document.getElementById('pdBarCss')) { const st = document.createElement('style'); st.id = 'pdBarCss'; st.textContent = CSS; document.head.appendChild(st); }
  const el = document.createElement('div'); el.id = 'pdBar'; el.setAttribute('aria-hidden', 'true'); el.innerHTML = `<s class="r"></s><s class="y"><i>FAST</i><em>WAIT<svg viewBox="0 0 15 12"><path d="M1 6h10M7 1.500l5 4.500-5 4.500" fill="none" stroke="#221c46" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></svg></em></s><s class="g"><i>IN RHYTHM</i><em>TAP NOW</em></s><s class="y">LATE</s><s class="r"></s><u>${FISH}</u>`;
  const fish = el.querySelector('u'), q = document.querySelector('#ta .ta-q'); q.appendChild(el); let u = 0, hop = 0, dead = false, hint = '';
  const B = { el,
    // hint('early' | 'late' | ''): after two early (late) taps in a row the bar says WAIT → and TAP NOW
    hint(k) { hint = k; },
    show() { u = 0; dead = false; el.className = hint; B.set(0, 0); },
    // u = how much of the time is gone (0 .. 1); beat = -1 .. 1, the drum: the fish swims with it
    set(v, beat = 0) { if (dead) return; u = v; hop = beat; fish.style.transform = `translateX(${(u * (el.clientWidth || 300)).toFixed(1)}px) translateY(${(-3 * Math.max(0, hop)).toFixed(1)}px) rotate(${(-9 * hop).toFixed(1)}deg)`; el.classList.toggle('now', u >= 0.35 && u <= 0.65 && hop > 0); },
    stop(good) { dead = true; el.classList.remove('now'); el.classList.add(good ? 'good' : 'bad'); },
  };
  return B;
}
