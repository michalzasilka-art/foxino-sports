// FUTURE KIT · the page on top of the picture: glass panels, buttons that go down, letters (Coder 3, 23 Dec 2026). Only the recipes: which part of a page wears which one says the game (one file of recipes on top: sheet(id, text)).
//   import { GLASS, SMOKE, GO, GOD, USE, USED, KEY, KEYD, INK, FONT, sheet, CSS } from '/shared/future/glass.js?v=1';
//   const put = sheet('mySkin', `#card { ${GLASS} } #play { ${GO} } #play:active { ${GOD} }`);  put();     one style sheet of yours at the end of the list (call it again after another one came in); it also fetches the letters
//   or without a sheet of your own: sheet('ft', CSS)() and the classes  ft-glass (read this) · ft-smoke (how it stands) · ft-btn (go on) · ft-btn use (use it now) · ft-btn key (a white one)
// THE RULE, everywhere: WHITE GLASS = read this (words, tasks, panels) · DARK GLASS = how it stands (time, points, names) · YELLOW = go on · TURQUOISE = use it now · white round buttons that go down like real ones. The words of a task stay dark on light.
// Every gradient has at most four colours and every kind of shadow is used by many things: a new kind costs the browser 70 ms the first time.
export const INK = '#1c2350', FONT = "Fredoka, Nunito, system-ui, sans-serif";
export const GLASS = 'background: linear-gradient(180deg, rgba(255,255,255,.96), rgba(234,241,255,.92)); box-shadow: 0 0 0 2px #fff, 0 0 0 6px rgba(150,190,255,.38), 0 12px 28px rgba(24,20,90,.28), inset 0 -8px 18px rgba(120,150,255,.16);';
export const SMOKE = 'background: linear-gradient(180deg, rgba(44,50,112,.90), rgba(24,26,74,.92)); box-shadow: 0 0 0 1.5px rgba(176,206,255,.65), 0 0 0 5px rgba(30,28,96,.20), 0 9px 22px rgba(16,12,70,.30);';
export const GO = 'color: #3a1c00; background: linear-gradient(180deg, #ffe680, #ffc825 58%, #ffb21a); box-shadow: 0 6px 0 #cf7f10, 0 14px 22px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.75);', GOD = 'transform: translateY(5px); box-shadow: 0 1px 0 #cf7f10, 0 4px 8px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.4); filter: none;';
export const USE = 'color: #00333a; background: linear-gradient(180deg, #b4fff6, #2af2df 58%, #12d6c8); box-shadow: 0 6px 0 #0b8f92, 0 14px 22px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.75);', USED = 'transform: translateY(5px); box-shadow: 0 1px 0 #0b8f92, 0 4px 8px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.4); filter: none;';
export const KEY = `color: ${INK}; background: linear-gradient(180deg, #ffffff, #dde6ff); box-shadow: 0 6px 0 #a3b2e6, 0 14px 22px rgba(24,20,90,.28), inset 0 2.5px 0 #fff;`, KEYD = 'transform: translateY(5px); box-shadow: 0 1px 0 #a3b2e6, 0 4px 8px rgba(24,20,90,.28), inset 0 2.5px 0 #fff; filter: none;';

const LETTERS = 'https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&display=swap';
export function sheet(id, text) {
  let st = null; return () => {
    if (!st) { st = document.createElement('style'); st.id = id; st.textContent = text; if (!document.querySelector('link[href*="Fredoka"]')) document.head.appendChild(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: LETTERS })); }
    if (document.head.lastElementChild !== st) document.head.appendChild(st);
  };
}
export const CSS = `
.ft-glass { color: #1c2350; background: linear-gradient(180deg, rgba(255,255,255,.94), rgba(236,243,255,.88)); border: 2px solid rgba(255,255,255,.95); border-radius: 26px; box-shadow: 0 0 0 5px rgba(150,190,255,.30), 0 0 34px rgba(140,190,255,.45), 0 14px 34px rgba(24,20,90,.30), inset 0 2px 0 #fff, inset 0 -10px 24px rgba(120,150,255,.16); }
.ft-smoke { color: #f4f7ff; background: linear-gradient(180deg, rgba(38,44,96,.82), rgba(22,24,64,.86)); border: 1.5px solid rgba(170,200,255,.55); border-radius: 22px; box-shadow: 0 0 0 4px rgba(20,18,70,.18), 0 10px 26px rgba(16,12,70,.32), inset 0 1.5px 0 rgba(255,255,255,.35); }
.ft-btn { color: #3a1c00; border: 0; border-radius: 22px; background: linear-gradient(180deg, #ffe27a, #ffc21f 58%, #ffae12); box-shadow: 0 7px 0 #c9760a, 0 14px 22px rgba(24,20,90,.30), inset 0 2.5px 0 rgba(255,255,255,.75), inset 0 -6px 12px rgba(255,120,0,.22); cursor: pointer; transition: transform .07s, box-shadow .07s; } .ft-btn:active { transform: translateY(6px); box-shadow: 0 1px 0 #c9760a, 0 4px 8px rgba(24,20,90,.30), inset 0 3px 8px rgba(160,70,0,.35); }
.ft-btn.use { color: #00333a; background: linear-gradient(180deg, #a6fff4, #19f0dc 58%, #0fd4c6); box-shadow: 0 7px 0 #0a8f93, 0 14px 22px rgba(24,20,90,.30), inset 0 2.5px 0 rgba(255,255,255,.8); } .ft-btn.use:active { box-shadow: 0 1px 0 #0a8f93, 0 4px 8px rgba(24,20,90,.3), inset 0 3px 8px rgba(0,90,90,.35); }
.ft-btn.key { ${KEY} } .ft-btn.key:active { ${KEYD} }`;
