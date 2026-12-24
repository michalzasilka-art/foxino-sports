// TINY TEAM 2 · small helpers for the first visit of a planet (Coder 1, 24 Dec 2026): one thing at a time on the screen
//   import { says, faceKey } from './calm.js?v=1';
//   says('b', 'PIX SAYS')      the line over a card with the small round face of the one who speaks
//   faceKey(G, false)          in every picture, ALONE: the button "be the other one" is away as long as nobody needs it (it comes back by itself half a second after the last call, so it can never be lost on another planet)
import { FACE } from '/shared/future/heroes.js?v=1';
const put = () => { if (document.getElementById('cmCss')) return; const s = document.createElement('style'); s.id = 'cmCss'; s.textContent = 'html body.cm-one #ttui .ttv .swap:not(.tc-lit):not(.new) { opacity: 0 !important; pointer-events: none !important; } html body #ttui .ttc small i.cm-f { display: inline-block; width: 30px; height: 30px; margin: -4px 7px -2px -4px; vertical-align: middle; border-radius: 50%; background: #eef3ff center 40% / 94% no-repeat; box-shadow: 0 0 0 2px #fff, 0 0 0 4px var(--tc, #2a62f0); }'; s.textContent += ' html body #ttui .ttc .cm-s { display: block; font-size: .74em; line-height: 1.25; opacity: .86; margin-top: 2px; }'; document.head.appendChild(s); };
export const says = (w, text) => { put(); return `<i class="cm-f" style="background-image:url(${FACE[w]});--tc:var(--w${w}, #2a62f0)"></i>${text}`; };
// a second, smaller line in a card: what to press
export const small = (t) => { put(); return `<span class="cm-s">${t}</span>`; };
let last = 0, timer = 0;
// ALONE nobody has to change over only to read (the partner says the question): the face does not shine because he has got a card
export const noNudge = (G) => { if (G.mode === 'solo') for (const w of ['a', 'b']) G.HUD.nudge(w, false); };
export function faceKey(G, on) { if (on || G.mode !== 'solo') { if (timer) last = 0; return; } noNudge(G); put(); last = performance.now(); if (timer) return; document.body.classList.add('cm-one'); timer = setInterval(() => { if (performance.now() - last < 500) return; clearInterval(timer); timer = 0; document.body.classList.remove('cm-one'); }, 120); }
