// SUMMIT CLUB, the new one: its screens (23 Dec 2026, C3). The kit's dark slanted plates (../toy/toyui.js, game 'climb') round what the climb already has: the race bar up the left edge, the hearts, the board
// with the question on the rock. climb5world.js makes it and calls it:
//   const UI = makeClimbUI(E, S)          the menu wears it at once; E.hud("12 m", "2nd · 8.4") goes to the plate at the top
//   UI.tick(rdt)                          once a frame
//   UI.phase(name)                        'menu' 'ready' 'climb' 'summit' 'podium'
//   UI.board(list)  UI.board(null)        the four of them under the podium (upright): [{ name, pic, val, me }] by place
import { makeScreens } from '../toy/toyui.js?v=1';
import { nameHTML } from '../toy/toyname.js?v=1';
import { podCss } from '../toy/toypodium.js?v=2';
const $ = (id) => document.getElementById(id), esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export function makeClimbUI(E, S) {
  const UI = makeScreens(E, { game: 'climb' }), st = document.createElement('style'); st.id = 'climb5Css'; st.textContent = CSS; document.head.appendChild(st); if (!$('podCss')) { const s = document.createElement('style'); s.id = 'podCss'; s.textContent = podCss; document.head.appendChild(s); }
  let H = null, ph = ''; E.hud = (big, small) => { const p = parseInt(small, 10); H = { m: parseInt(big, 10) || 0, place: p || 0 }; };
  const fin = E.finish; E.finish = (o) => { UI.result({ place: S.place, of: 4 }); return fin.call(E, { ...o, shown: `\u200b${o.shown}` }); };   // (a time is not counted up like points)
  let bd = $('podBoard'); if (!bd) { bd = document.createElement('div'); bd.id = 'podBoard'; document.body.appendChild(bd); }
  return Object.assign(UI, {
    tick() { if (ph === 'climb' && H) UI.ride({ place: H.place, of: 4, pts: H.m, streak: E.combo, p: 0 }); },
    phase(n) { ph = n; if (n !== 'climb') { UI.ride(null); H = null; } if (n !== 'podium') UI.board(null); document.body.classList.toggle('toypod', n === 'podium'); },
    board(L) { if (!L) { bd.className = ''; return; } bd.innerHTML = L.slice(0, 4).map((e, i) => `<div class="r${i + 1}${e.me ? ' me' : ''}"><b>${i + 1}</b><img alt="" src="${esc(e.pic || 'ui/climb/face-max.webp?v=1')}"><span>${nameHTML(e.name)}</span>${e.val != null ? `<i>${esc(e.val)}</i>` : ''}</div>`).join(''); bd.className = 'on'; },
  });
}

const CSS = `
.tg-climb #tuLine { min-width: 0; padding: 0 17px 2px 13px; gap: 10px; } .tg-climb #tuLine .bar { display: none; } .tg-climb #tuLine .pt { min-width: 62px; } .tg-climb #tuLine .pt::after { content: ' m'; font-size: .72em; color: var(--t-pale); }   /* (how far up everybody is shows the bar at the edge) */
body.tg-climb.tu-ride #combo { display: none !important; }
/* the race up the left edge: the mountain in its four colours, let into a dark plate; the flag on top */
body.tg-climb #clRace .trk { left: 13px; width: 16px; border-radius: 5px; gap: 0; box-shadow: 0 0 0 3px #4a3fa0, 0 0 0 6px var(--t-ink), 0 6px 0 5px rgba(20, 16, 46, .34); }
body.tg-climb #clRace .trk i + i { border-bottom: 3px solid var(--t-ink); }
body.tg-climb #clRace .trk::after { content: ''; position: absolute; inset: 0; background: linear-gradient(90deg, rgba(255, 255, 255, .34) 0 28%, rgba(255, 255, 255, 0) 29% 68%, rgba(20, 16, 46, .26) 69%); }
body.tg-climb #clRace .flg { left: 17px; top: -31px; width: 26px; height: 27px; filter: none; }
body.tg-climb #clRace .mk { box-shadow: 0 0 0 2.5px var(--t-ink), 0 0 0 4.5px var(--c), 0 3px 0 5px rgba(20, 16, 46, .3); } body.tg-climb #clRace .mk.me { box-shadow: 0 0 0 3px #fff, 0 0 0 6px var(--t-ink), 0 4px 0 6px rgba(20, 16, 46, .3); }
body.tg-climb #clRace .mk b { right: -9px; bottom: -7px; border-radius: 3px; transform: skewX(-9deg); background: #5a4cc0; color: #fff; box-shadow: 0 0 0 2px var(--t-ink); font: 400 11px/15px 'Lilita One', Nunito, sans-serif; } body.tg-climb #clRace .mk.me b { border-radius: 4px; font-size: 14px; background: var(--gold); color: var(--t-ink); }
/* which question: a small dark label under the plate at the top */
html[data-fx] body.tg-climb.clQS:not(.clQSt) #faStrip { background: none !important; box-shadow: none !important; border: 0 !important; padding: 0 !important; top: calc(61px + var(--safe-t, 0px)); overflow: visible; }
html[data-fx] body.tg-climb.clQS:not(.clQSt) #faBar { display: none; }
html[data-fx] body.tg-climb.clQS:not(.clQSt) #faTag { position: relative; isolation: isolate; display: block; margin: 0; padding: 3px 13px 4px; background: none; color: var(--t-pale); font: 400 15px/1.1 'Lilita One', Nunito, sans-serif; letter-spacing: .4px; }
html[data-fx] body.tg-climb.clQS:not(.clQSt) #faTag::before { content: ''; position: absolute; inset: 0; z-index: -1; transform: skewX(var(--sk)); border-radius: 4px; background: var(--f2); box-shadow: 0 0 0 2.5px var(--t-ink), 0 4px 0 rgba(20, 16, 46, .34); }
/* the words that pop up: under him, never as big as in a race */
html[data-fx] body.toyui.tg-climb .ptext { font-size: clamp(30px, 9.2vw, 46px); }
.tg-climb #clPod { display: none; }
.tg-climb #clFriend { border-radius: 5px !important; transform-origin: 50% 50%; box-shadow: 0 0 0 3px var(--t-ink), 0 5px 0 rgba(20, 16, 46, .34) !important; }
`;
