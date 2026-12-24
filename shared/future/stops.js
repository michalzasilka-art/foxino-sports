// FUTURE KIT · the road of stops: a line of small round signs on the page, one for every level of a game: where one can go, what is new, how many stars one has, what comes later (Coder 3, 24 Dec 2026)
//   import { makeStops } from '/shared/future/stops.js?v=1';
//   const R = makeStops(el, { onPick: (id) => {} });        el = the empty box it stands in (its place and its width say the page); onPick = somebody touched a stop that can be touched. Without onPick it only shows
//   R.set([{ id: 'l1', name: 'SPACE DINER', color: 0xf0503c, state: 'done', stars: 2 }, …]);
//        color: one colour or two [left, right] · state: 'done' (stars under it) · 'new' (open, not played yet) · 'lock' (need: 12 = the stars it asks for) · 'soon' (not built yet) · of: 3 = how many stars there are
//   R.at('l1');                                             here one is now (a white ring)          R.touch(false) = it only shows (the second device of a room)
// All sizes hang on one number: --stop on el (34px when nothing is said). The number on a sign is its place in the line.
import { icon } from './icons.js?v=1';
import { sheet, FONT, INK, SMOKE } from './glass.js?v=1';

const css = (c) => '#' + (c >>> 0).toString(16).padStart(6, '0'), WORDS = { new: 'NEW', soon: 'SOON' };
const put = sheet('ftStops', `
.ft-stops { --s: var(--stop, 34px); display: flex; align-items: flex-start; justify-content: space-between; padding: calc(var(--s) * .2) calc(var(--s) * .3) calc(var(--s) * .16); border-radius: calc(var(--s) * .72); ${SMOKE} font: 700 calc(var(--s) * .53)/1 ${FONT}; }
.ft-stop { position: relative; flex: 1 1 0; min-width: 0; display: grid; justify-items: center; gap: calc(var(--s) * .1); padding: 0; margin: 0; border: 0; background: none; color: #fff; font: inherit; -webkit-tap-highlight-color: transparent; }
.ft-stop.can { pointer-events: auto; cursor: pointer; touch-action: manipulation; } .ft-stop.can::after { content: ''; position: absolute; inset: calc(var(--s) * -.2) 0; }
.ft-stop > i { position: relative; z-index: 1; width: var(--s); height: var(--s); border-radius: 50%; display: grid; place-items: center; font-style: normal; text-shadow: 0 1px 3px rgba(10,8,50,.65); background: linear-gradient(90deg, var(--c1) 50%, var(--c2) 50%); box-shadow: inset 0 calc(var(--s) * -.12) calc(var(--s) * .2) rgba(10,8,60,.34), inset 0 calc(var(--s) * .08) calc(var(--s) * .12) rgba(255,255,255,.5); transition: transform .12s; } .ft-stop.can:active > i { transform: scale(.9); }
.ft-stop::before { content: ''; position: absolute; left: calc(-50% + var(--s) / 2); right: calc(50% + var(--s) / 2); top: calc(var(--s) / 2 - 2px); height: 4px; border-radius: 2px; background: #ffd23c; } .ft-stop:first-child::before { display: none; }
.ft-stop.lock::before, .ft-stop.soon::before { background: repeating-linear-gradient(90deg, rgba(190,206,255,.5) 0 4px, transparent 4px 8px); } .ft-stop.lock > i, .ft-stop.soon > i { background: rgba(120,134,214,.42); color: #cfdaff; text-shadow: none; box-shadow: inset 0 0 0 2px rgba(190,206,255,.5); }
.ft-stop > u { display: flex; align-items: center; justify-content: center; height: calc(var(--s) * .38); text-decoration: none; font-size: calc(var(--s) * .32); letter-spacing: .02em; color: #cfdaff; white-space: nowrap; } .ft-stop.new > u { z-index: 1; padding: 0 calc(var(--s) * .14); border-radius: calc(var(--s) * .2); color: ${INK}; background: #ffd23c; } .ft-stop > u canvas { display: block; margin: 0 -.5px; }
.ft-stop.at > i::after { content: ''; position: absolute; inset: calc(var(--s) * -.11); border-radius: 50%; border: calc(var(--s) * .09) solid #fff; }
.ft-stop.new:not(.at) > i { animation: ft-stop 1.5s ease-in-out infinite; } @keyframes ft-stop { 50% { transform: translateY(calc(var(--s) * -.08)) scale(1.05); } } @media (prefers-reduced-motion: reduce) { .ft-stop.new > i { animation: none !important; } }`);

export function makeStops(el, { onPick = null } = {}) {
  put(); el.classList.add('ft-stops'); let L = [], here = '', key = '', can = !!onPick;
  const mark = () => { for (const s of L) s.b.classList.toggle('at', s.id === here); };
  const R = {
    el, get here() { return here; }, stop: (id) => L.find((s) => s.id === id) || null,
    set(list) {
      const k = JSON.stringify(list); if (k === key) return R; key = k; el.textContent = '';
      L = list.map((q, i) => {
        const b = document.createElement('button'), d = document.createElement('i'), u = document.createElement('u'), c = [].concat(q.color ?? 0x5a6cf0), px = Math.max(9, Math.round((parseFloat(getComputedStyle(el).getPropertyValue('--stop')) || 34) * 0.36)); b.type = 'button'; b.tabIndex = -1; b.className = `ft-stop ${q.state}`; b.title = q.name || ''; b.setAttribute('aria-label', `${i + 1} ${q.name || ''}`); d.style.setProperty('--c1', css(c[0])); d.style.setProperty('--c2', css(c[1] ?? c[0]));
        d.textContent = q.n ?? i + 1; if (WORDS[q.state]) u.textContent = WORDS[q.state]; else if (q.state === 'lock') u.append(String(q.need ?? ''), icon('star', px)); else for (let j = 0; j < (q.of || 3); j++) u.append(icon(j < (q.stars || 0) ? 'star' : 'starOff', px));
        b.append(d, u); b.addEventListener('click', () => { if (can && onPick) onPick(q.id); b.blur(); }); el.append(b); return { ...q, b };
      }); R.touch(can); mark(); return R;
    },
    at(id) { if (id !== here) { here = id; mark(); } return R; },
    touch(on) { can = !!(on && onPick); for (const s of L) s.b.classList.toggle('can', can); return R; },
  };
  return R;
}
