// The first paint (23 Dec 2026, C3). The first time the browser itself draws a big outlined word, a plate with a colour gradient, or repaints a part of one when a number changes, it builds a
// shader for it on the graphics card: 0.1 to 0.6 s, and the game stood still for that long at "GO!", at the first point, at the first answer. This shows all of it once behind the loading screen.
//   import { firstPaint } from '/sports/firstpaint.js?v=1';
//   await firstPaint({ E });          // last thing before the loading screen goes; about 0.5 s. engine.js does it for every game of the snow engine, Tennis and Penalties by themselves
//   o: ask = 'steer' | 'tap' (which question panel first), extra(step 0..2) = what else a game wants painted
// Two things it needs, or nothing is painted at all: the loading screen a breath see-through (behind a closed one the browser skips the work), and time (the words fly in from nothing: two pictures are too short).
import { burst } from './burst.js?v=2';
const $ = (id) => document.getElementById(id), see = (ms) => new Promise((r) => setTimeout(r, ms));
const TICK = '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="20" fill="#3DB66B" stroke="#221C46" stroke-width="5"/><path d="M14.500 25l6.500 6.500 13-14" fill="none" stroke="#fff" stroke-width="6.500" stroke-linecap="round" stroke-linejoin="round"/></svg>', CROSS = '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="20" fill="#FF6B5E" stroke="#221C46" stroke-width="5"/><path d="M16.500 16.500l15 15M31.500 16.500l-15 15" fill="none" stroke="#fff" stroke-width="6.500" stroke-linecap="round"/></svg>';

export async function firstPaint({ E = null, loading = $('loading'), UI = window.TOYUI, ask = 'steer', extra = null, ms = 160 } = {}) {
  if (document.hidden) return 0; const t0 = performance.now(), B = document.body, keep = [], put = (el, k, v) => { if (!el) return; keep.push([el, k, el[k]]); el[k] = v; }, step = (k) => { if (extra) { try { extra(k); } catch (e) { console.warn('firstPaint', e); } } };
  if (loading) loading.style.opacity = '.985'; const fx = $('fxText'), ban = $('banner'), end = $('end'), ta = $('ta'), n0 = fx ? fx.children.length : 0, ride0 = UI && UI.ride, ride = (d) => { if (ride0) ride0.call(UI, d); }; let at = null; if (ride0) UI.ride = () => {};   // (in its menu a game says ride(null) at every picture: not now)
  try {
    if (E && E.camera) { const c = E.camera; at = c.position.clone(); c.getWorldDirection(at); at.multiplyScalar(9).add(c.position); }
    // 1. the words, the plate at the top with a place and points, the label of a part, the question with its cards
    if (E && E.banner) E.banner('READY? GO!', 'WORLD 1 OF 4', 9000); if (E && E.pop && at) for (const k of ['perfect', 'good', 'bad']) E.pop(k === 'bad' ? 'OOPS!' : 'PERFECT!', at, k, '+100 x2');
    ride({ place: 2, of: 4, pts: 0, streak: 0, p: 0.1, others: [0.2, 0.3, 0.4], marks: [0.25, 0.5, 0.75], kmh: 24 }); if (UI && UI.part) UI.part('First part');
    const S = ta && ta.querySelector('.ta-s'), cards = ta ? [...ta.querySelectorAll('.ta-c')] : [], tag = ta && ta.querySelector('.ta-tag');
    if (ta) { put(ta, 'className', `${ask} on`); put(S, 'innerHTML', 'My dog <i>(be)</i> <span class="ta-gap"></span> big and old.'); put(tag, 'textContent', '1 / 12'); ta.style.opacity = ''; ta.style.visibility = 'visible'; cards.forEach((c, i) => { put(c, 'className', `ta-c k${i}`); put(c.firstElementChild, 'textContent', ['is', 'are', 'am', 'be'][i]); put(c.lastElementChild, 'innerHTML', ''); }); }
    step(0); await see(ms); if (ta) { ta.classList.add('set', 'lit'); if (cards[1]) cards[1].classList.add('me'); }
    // 2. the numbers change, the answer is there: right, wrong, the burst
    ride({ place: 1, of: 4, pts: 250, streak: 3, p: 0.3, others: [0.2, 0.3, 0.4], marks: [0.25, 0.5, 0.75], kmh: 66 });
    if (ta) { S.innerHTML = 'My dog <span class="ta-gap ok">is</span> big and old.'; ta.className = `${ask} on shut yes`; cards.forEach((c, i) => { c.classList.remove('me'); if (i < 2) { c.lastElementChild.innerHTML = i ? CROSS : TICK; c.classList.add(i ? 'wrong' : 'right'); } }); } try { burst('drops', innerWidth / 2, innerHeight / 2, { n: 8 }); } catch (e) { /* no canvas */ }
    if (E && E.flash) E.flash('rgba(120,255,170,.4)'); step(1); await see(ms);
    // 3. the numbers change again (now only a part of the plate is painted), the other question panel, the end screen with its medal
    ride({ place: 3, of: 4, pts: 1350, streak: 6, p: 0.6, others: [0.2, 0.5, 0.7], marks: [0.25, 0.5, 0.75], kmh: 84 }); if (ta) { ta.className = `${ask === 'tap' ? 'steer' : 'tap'} on set`; cards.forEach((c, i) => { c.className = `ta-c k${i}`; c.lastElementChild.innerHTML = ''; }); }
    if (end && end.classList.contains('hidden')) { put($('endTitle'), 'textContent', 'Gold medal!'); put($('endMedal'), 'textContent', '🥇'); put($('endScore'), 'textContent', '\u200b1350');   /* (with a zero-width space it is no number for the end screen, which would count it up and write it again later) */ put($('endUnit'), 'textContent', 'points'); put($('endLine'), 'innerHTML', 'new best'); if (UI && UI.result) UI.result({ place: 1, of: 4, time: 61.2 }); end.classList.remove('hidden'); }
    step(2); await see(ms);
  } catch (e) { console.warn('firstPaint', e); }
  // nothing of it is left
  if (end) end.classList.add('hidden'); if (UI && UI.result) UI.result(null); ride(null); if (ride0) UI.ride = ride0; const lab = $('tuPart'); if (lab) lab.className = ''; for (const [el, k, v] of keep.reverse()) el[k] = v; const pl = $('tuPlace'), ti = $('tuTiles'); if (pl) pl.hidden = true; if (ti) ti.innerHTML = '';
  if (ta) ta.style.visibility = 'hidden'; B.classList.remove('ta-open'); if (fx) while (fx.children.length > n0) fx.lastElementChild.remove(); if (ban) { clearTimeout(ban._t); ban.hidden = true; ban.classList.remove('pop'); ban.innerHTML = ''; } const fl = $('flash'); if (fl) { fl.style.transition = 'none'; fl.style.opacity = '0'; } if (E) E._popUntil = 0; if (loading) loading.style.opacity = ''; return Math.round(performance.now() - t0);
}
