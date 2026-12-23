// The extreme Halfpipe: its screens (22 Dec 2026, C3). The same slanted plates, big speed and hard words as the Mountain Bike (mtb2ui.js does the work), in the colours of the
// night over the snow: deep blue with a rim of fresh snow on every plate, ice instead of coral. The question panel and the three answer cards stay exactly as they are.
// Michal's wish: only the total score. The small "+points" under a word are never shown here.
//   import { makeUI } from './hp3ui.js?v=1';     // the same calls as mtb2ui.js: UI.ride({ place, of, pts, streak, kmh, p, others, marks }), UI.ride(null), UI.part(name), UI.result({ place, of, time, tricks })
import { makeUI as slanted } from './mtb2ui.js?v=4';

export function makeUI(E, o = {}) {
  document.body.classList.add('snowui'); if (!document.getElementById('snowUiCss')) { const s = document.createElement('style'); s.id = 'snowUiCss'; s.textContent = CSS; document.head.appendChild(s); }
  const UI = slanted(E, { name: 'HALFPIPE', ...o }), css = document.getElementById('snowUiCss'); document.head.appendChild(css);   // (after the other sheet, so these colours win)
  const gone = UI.remove; UI.remove = () => { gone.call(UI); document.body.classList.remove('snowui'); }; return UI;
}

// the rim of snow: soft and uneven, drawn once as a mask-free picture that repeats along the upper edge
const RIM = `url("data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="96" height="9" preserveAspectRatio="none"><path d="M0 0h96v4c-4 2.600-8 1-12 .6s-7 3.700-12 3.700-8-3.300-13-3-6 1.700-10 1.500-7-2.300-12-1.900-7 3.300-12 3-7-3-12-2.900S4 6.500 0 4z" fill="#f2f8ff"/></svg>')}")`;
const CSS = `
body.toyui.snowui { --t-ink: #0b1238; --t-dark: #142459; --t-mid: #2a4cb4; --t-cream: #eaf4ff; --t-pale: #a9c4ff; --hot: #2fb4ff; --ice: #8fe4ff; --t-face: ${RIM} top left / 76px 7px repeat-x, linear-gradient(180deg, #3560cf 0%, #21409a 44%, #16295f 100%); }
/* the question panel keeps its own look: nothing here touches #ta */
.snowui #tuLine .pl::before { background: #2f7bff; } .snowui #tuLine .pl.one::before { background: var(--gold); } .snowui #tuLine .bar u { background: linear-gradient(90deg, #45c8ff, #dff6ff); } .snowui #tuLine .st { color: #ffc85c; } .snowui #tuLine .st.big { color: #ffe08a; }
.snowui #tuKmh div i.l { background: #dff1ff; } .snowui #tuKmh div i.l:nth-child(n+5) { background: #7fdcff; } .snowui #tuKmh div i.l:nth-child(n+8) { background: var(--gold); } .snowui #tuKmh.hot b { color: #8fe4ff; } .snowui #tuKmh.max b { color: var(--gold); }
.snowui #tuPart::before { border-left-color: #45c8ff; }
html[data-fx] body.toyui.snowui .ptext, html[data-fx] body.toyui.snowui #banner { color: #fff; } html[data-fx] body.toyui.snowui .ptext.perfect, html[data-fx] body.toyui.snowui #banner { color: var(--gold); } html[data-fx] body.toyui.snowui .ptext.good { color: #9fe9ff; } html[data-fx] body.toyui.snowui .ptext.bad, html[data-fx] body.toyui.snowui #banner.cm-bad { color: #ff6a52; }
html[data-fx] body.toyui.snowui .ptext small { display: none; }   /* (only the total score) */
body.toyui.snowui #start .title { text-shadow: 3px 7px 0 var(--t-ink), 5px 11px 0 #2f9dff; }
body.toyui.snowui #end { background: rgba(8, 14, 46, .52); } body.toyui.snowui #end .panel::before { background: linear-gradient(135deg, #f2f9ff, #57c6ff 48%, #2c54d8); } body.toyui.snowui #end .panel::after { background: linear-gradient(180deg, #3560cf 0%, #1d3888 32%, #111f52 100%); }
body.toyui.snowui .endline b { color: var(--t-ink); } body.toyui.snowui .endline b::before { background: #8fe4ff; } .snowui #tuTiles div::before { box-shadow: inset 0 -3px 0 #57c6ff; } .snowui #tuPlace::before { background: #2f7bff; } .snowui #tuPlace.one::before { background: var(--gold); }
body.toyui.snowui .bigbtn::before { background: linear-gradient(180deg, #ffe07a 0%, #ffc928 45%, #ffb01f 100%); }
.snowui #podBoard::before { background: linear-gradient(135deg, #f2f9ff, #57c6ff 48%, #2c54d8); } .snowui #podBoard::after { background: linear-gradient(180deg, #3560cf 0%, #1d3888 38%, #111f52 100%); } .snowui #podBoard b { background: #a9c4ff; color: #0b1238; box-shadow: 0 0 0 2.5px #0b1238; } .snowui #podBoard .r1 b { background: #ffc928; } .snowui #podBoard .r2 b { background: #dbe5f7; } .snowui #podBoard .r3 b { background: #e39a5e; } .snowui #podBoard .me::before { background: linear-gradient(90deg, #ffc928, #ffe07a); }
`;
