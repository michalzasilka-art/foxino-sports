// FUTURE KIT · THE FIRST PAGE (Coder 4, 24 Dec 2026): who you are and what you do, in three small pictures, only on somebody's FIRST visit to a level.
// It takes the place of the loading card (no screen more than before): the pictures stand there while the level is made behind them, then ONE big GO lights up. A tap anywhere = go. Nothing else is to be seen meanwhile.
// THE CORE DOES IT. A level only says in its export (nothing in load, build or start: they run as always, start(G) and the clock begin after the tap, on two devices at the same moment):
//   pics: [{ face: 'me' }, { img: '/tinyteam2/pics/l2-1.webp', say: 'Melt the ice!', b: { say: 'Freeze the fire!' } }, { img: '/tinyteam2/pics/l2-2.webp', say: 'Pull together!' }]
//     img   a small real photo of the game (about 420 x 300, webp, under 20 KB) or  pic = html, for example an svg
//     say   AT MOST FOUR WORDS. {a} {b} = the names
//     face  'me' = "You are VOLT" (the friend looks over the shoulder; two at one computer: both), 'a' | 'b' = this one, with your own say
//     a, b  what is different for this one of the two: { img, pic, say }.  Alone one begins as 'a'
// THREE pictures. A child of 8 who reads little English has to know it in 3 seconds.
// For another game:  const p = firstPage({ name, me: 'a' | 'b' | 'ab', solo, pics });  … later p.fill(pics) if they were not known yet;  await p.go(two);  p.close();
//   isFirst(id, known)  = the same question the teacher asks (teach.js): known = { l1: 1, … } as he keeps it.  ?teach=1 always, ?teach=0 never, never with ?fast=1 (the bots)
import { INK, FONT, GLASS, GO, GOD, sheet } from './glass.js?v=1';
import { FACE, named } from './heroes.js?v=1';

const put = sheet('fpCss', `
#fpUi { position: fixed; inset: 0; z-index: 40; box-sizing: border-box; padding: calc(14px + env(safe-area-inset-top, 0px)) 16px calc(18px + env(safe-area-inset-bottom, 0px)); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px; color: ${INK}; font: 700 27px/1.1 ${FONT}; background: linear-gradient(180deg, #2b2f86, #4a4fc4 60%, #7a7ae6); touch-action: none; user-select: none; -webkit-user-select: none; }
#fpUi * { box-sizing: border-box; } #fpUi h2 { margin: 0; color: #fff; font: 700 32px/1 ${FONT}; letter-spacing: .02em; text-align: center; }
#fpUi .l { flex: 0 1 560px; min-height: 0; width: 100%; max-width: 430px; display: grid; grid-template-rows: repeat(3, minmax(0, 1fr)); gap: 12px; } #fpUi .c { min-height: 0; display: grid; grid-template-columns: 54% 1fr; grid-template-rows: minmax(0, 1fr); align-items: center; gap: 12px; padding: 7px 14px 7px 7px; border-radius: 26px; ${GLASS} } #fpUi .c.new { animation: fp-in .34s cubic-bezier(.2, 1.4, .4, 1) backwards; }
#fpUi .c:nth-child(2) { animation-delay: .16s; } #fpUi .c:nth-child(3) { animation-delay: .32s; } @keyframes fp-in { from { transform: translateY(26px) scale(.92); opacity: 0; } }
#fpUi .p { position: relative; height: 100%; min-height: 0; border-radius: 20px; background: #cfdcff; overflow: hidden; } #fpUi .p > img, #fpUi .p > svg { position: absolute; inset: 0; display: block; width: 100%; height: 100%; object-fit: cover; } #fpUi .c b { font-weight: 700; text-align: center; text-wrap: balance; }
#fpUi .p i { position: absolute; border-radius: 50%; background: #fff center 40% / 96% no-repeat; box-shadow: 0 0 0 4px #fff, 0 0 0 9px var(--c), 0 8px 18px rgba(20,24,90,.3); }
#fpUi .p .big { height: 78%; aspect-ratio: 1; left: 50%; top: 50%; transform: translate(-50%, -50%); } #fpUi .p .big.with { left: 40%; } #fpUi .p .pal { height: 44%; aspect-ratio: 1; right: 7%; top: 11%; --c: #aab6e6 !important; } #fpUi .p .two { height: 62%; aspect-ratio: 1; top: 50%; transform: translate(-50%, -50%); left: 27%; } #fpUi .p .two + .two { left: 73%; }
#fpUi button { flex: none; width: 100%; max-width: 430px; height: 84px; border: 0; border-radius: 26px; font: 700 42px/1 ${FONT}; } #fpUi.ready, #fpUi.ready button { cursor: pointer; } #fpUi.ready button { ${GO} animation: fp-go 1.1s ease-in-out infinite; } #fpUi.ready button:active { ${GOD} } @keyframes fp-go { 50% { transform: scale(1.035); } }
#fpUi:not(.ready) button { display: flex; align-items: center; justify-content: center; gap: 12px; background: rgba(255,255,255,.16); color: #fff; font-size: 26px; } #fpUi button em { width: 52px; height: 52px; border-radius: 50%; background: #fff center 40% / 96% no-repeat; box-shadow: 0 0 0 3px #fff, 0 0 0 6px var(--c); } #fpUi button u { width: 13px; height: 13px; border-radius: 50%; background: #fff; animation: fp-dot 1.1s ease-in-out infinite; } #fpUi button u:nth-of-type(2) { animation-delay: .16s; } #fpUi button u:nth-of-type(3) { animation-delay: .32s; } @keyframes fp-dot { 0%, 60%, 100% { transform: none; opacity: .5; } 30% { transform: translateY(-9px); opacity: 1; } }
#fpUi.off { opacity: 0; transition: opacity .22s; pointer-events: none; }
@media (max-width: 350px), (max-height: 640px) { #fpUi { font-size: 23px; gap: 10px; } #fpUi h2 { font-size: 27px; } #fpUi button { height: 68px; font-size: 34px; } }
@media (min-aspect-ratio: 1/1) { #fpUi .l { flex: 0 1 330px; max-width: 980px; grid-template-columns: repeat(3, minmax(0, 1fr)); grid-template-rows: minmax(0, 1fr); } #fpUi .c { grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto; padding: 8px 8px 14px; } }
@media (min-aspect-ratio: 1/1) and (max-height: 470px) { #fpUi { font-size: 21px; gap: 9px; } #fpUi h2 { font-size: 23px; } #fpUi button { height: 56px; font-size: 30px; max-width: 300px; } #fpUi .c { padding: 6px 6px 9px; gap: 6px; } #fpUi button em { width: 38px; height: 38px; } }
@media (min-width: 900px) and (min-height: 600px) { #fpUi { font-size: 32px; gap: 22px; } #fpUi h2 { font-size: 46px; } }
`);
const HUE = { a: '#f0402f', b: '#1f7cf0' }, DOTS = '<u></u><u></u><u></u>', other = (w) => (w === 'a' ? 'b' : 'a'), pic = (w, cls) => `<i class="${cls}" style="--c:${HUE[w]};background-image:url(${FACE[w]})"></i>`;

export const isFirst = (id, known) => { const Q = new URLSearchParams(location.search); return Q.get('teach') ? Q.get('teach') !== '0' : Q.get('fast') !== '1' && !(known || {})[id]; };

export function firstPage(o) {
  put(); document.getElementById('fpUi')?.remove(); const R = document.createElement('div'), me = o.me || 'a', one = me === 'ab' ? 'a' : me; R.id = 'fpUi'; R.setAttribute('role', 'dialog'); R.innerHTML = `<h2></h2><div class="l"></div><button type="button" aria-label="Go">${DOTS}</button>`; R.querySelector('h2').textContent = o.name || ''; document.body.appendChild(R);
  const btn = R.querySelector('button'), both = me === 'ab' && !o.solo; let ready = false, gone = false, tapped = null;
  const card = (q0) => { const q = q0 ? { ...q0, ...(both ? {} : q0[one] || {}) } : {}, w = q.face === 'me' ? one : q.face, say = q.say || (q.face === 'me' ? (both ? '{a} and {b}' : `You are {${one}}`) : ''); return `<div class="c${q0 ? ' new' : ''}"><div class="p">${w ? (q.face === 'me' && both ? pic('a', 'two') + pic('b', 'two') : pic(w, 'big' + (q.face === 'me' ? ' with' : '')) + (q.face === 'me' ? pic(other(w), 'pal') : '')) : q.img ? `<img src="${q.img}" alt="" draggable="false">` : q.pic || ''}</div><b>${named(say)}</b></div>`; };
  const fill = (pics) => { R.querySelector('.l').innerHTML = (pics || [null, null, null]).map(card).join(''); };
  const tap = () => { if (!ready || gone) return; ready = false; R.classList.remove('ready'); if (o.tap) o.tap(); if (tapped) tapped(); }, keys = (e) => { e.stopPropagation(); if (!e.repeat && /^(Enter|NumpadEnter|Space)$/.test(e.code)) { e.preventDefault(); tap(); } };
  for (const n of ['pointerdown', 'pointermove', 'touchstart', 'touchmove']) R.addEventListener(n, (e) => e.stopPropagation());   // (the game below must not feel the finger: his stick would start under the page)
  R.addEventListener('click', tap); addEventListener('keydown', keys, true); fill(o.pics);
  return {
    fill, get open() { return !gone; },
    // the level is made: GO lights up. The promise comes back when he has tapped. two = the other one has to tap on his own device as well: his face stands there until close()
    go(two) { if (gone) return Promise.resolve(); ready = true; R.classList.add('ready'); btn.textContent = 'GO!'; return new Promise((f) => { tapped = () => { tapped = null; if (two) btn.innerHTML = `<em style="--c:${HUE[other(one)]};background-image:url(${FACE[other(one)]})"></em>${DOTS}`; f(); }; }); },
    close() { if (gone) return; gone = true; removeEventListener('keydown', keys, true); R.classList.add('off'); setTimeout(() => R.remove(), 260); if (tapped) tapped(); },
  };
}
