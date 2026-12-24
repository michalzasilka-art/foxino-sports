// TINY TEAM 2 · how everything on top of the picture looks (Coder 3, 23 Dec 2026): one style sheet that lies over the ones of ui.js and toyui.js. No page is built here, only colours, shapes, letters.
//   import { skin } from './skin.js?v=1';  skin();      once at the start; call it again after another style sheet came in (it goes to the end of the list)
// THE RULE, everywhere: WHITE GLASS = read this (words, tasks, panels) · DARK GLASS = how it stands (time, points, names) · YELLOW = go on · TURQUOISE = use it now · white round buttons that go down like real ones.
// Every gradient has at most four colours and every kind of shadow is used by many things: a new kind costs the browser 70 ms the first time.
const INK = '#1c2350', F = "Fredoka, Nunito, system-ui, sans-serif";
const GLASS = 'background: linear-gradient(180deg, rgba(255,255,255,.96), rgba(234,241,255,.92)); box-shadow: 0 0 0 2px #fff, 0 0 0 6px rgba(150,190,255,.38), 0 12px 28px rgba(24,20,90,.28), inset 0 -8px 18px rgba(120,150,255,.16);';
const SMOKE = 'background: linear-gradient(180deg, rgba(44,50,112,.90), rgba(24,26,74,.92)); box-shadow: 0 0 0 1.5px rgba(176,206,255,.65), 0 0 0 5px rgba(30,28,96,.20), 0 9px 22px rgba(16,12,70,.30);';
const GO = 'color: #3a1c00; background: linear-gradient(180deg, #ffe680, #ffc825 58%, #ffb21a); box-shadow: 0 6px 0 #cf7f10, 0 14px 22px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.75);', GOD = 'transform: translateY(5px); box-shadow: 0 1px 0 #cf7f10, 0 4px 8px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.4); filter: none;';
const USE = 'color: #00333a; background: linear-gradient(180deg, #b4fff6, #2af2df 58%, #12d6c8); box-shadow: 0 6px 0 #0b8f92, 0 14px 22px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.75);', USED = 'transform: translateY(5px); box-shadow: 0 1px 0 #0b8f92, 0 4px 8px rgba(24,20,90,.28), inset 0 2.5px 0 rgba(255,255,255,.4); filter: none;';
const KEY = `color: ${INK}; background: linear-gradient(180deg, #ffffff, #dde6ff); box-shadow: 0 6px 0 #a3b2e6, 0 14px 22px rgba(24,20,90,.28), inset 0 2.5px 0 #fff;`, KEYD = 'transform: translateY(5px); box-shadow: 0 1px 0 #a3b2e6, 0 4px 8px rgba(24,20,90,.28), inset 0 2.5px 0 #fff; filter: none;';
const T = 'html body.toyui.tg.tg-tiny.tg-tiny', U = 'html body #ttui';

export const SKIN = `
${U} { --ink: #262b78; --cream: #fff; --gold2: #ffd23c; font: 600 18px/1.15 ${F}; color: #fff; }
/* how it stands */
${U} #ttTop { font-family: ${F}; font-weight: 600; letter-spacing: .01em; } ${U} #ttTop::before { ${SMOKE} } ${U} #ttTop.low .t { color: #ff9ab8; } ${U} #ttTop .p { color: #ffd23c; } ${U} #ttTop .s i.on svg, ${T} .stars i.on svg { fill: #ffd23c; stroke: #fff3b0; } ${U} #ttTop .s svg { fill: rgba(16,16,60,.55); stroke: #8f9ae0; } ${U} #ttTop .s u { background: #ffd23c; }
${U} .ttv .chip { font-weight: 600; -webkit-text-stroke: 5px var(--ink); } ${U} .ttv .chip b { font-weight: 600; } ${U} .ttv em, ${U} #ttDuel em, ${T} #ttCard .pw em { background-color: #eef3ff; box-shadow: 0 0 0 3px #fff, 0 0 0 6px var(--wa); } ${U} .ttv.vb .chip em, ${U} .ttv.va .swap em, ${U} #ttDuel em:nth-of-type(2), ${T} #ttCard .pw div:nth-child(2) em { box-shadow: 0 0 0 3px #fff, 0 0 0 6px var(--wb); }
/* read this */
${U} .ttc { color: ${INK}; ${GLASS} border-radius: 20px; font: 600 22px/1.28 ${F}; padding: 9px 20px 12px; } ${U} .ttc small { color: #4a5aa8; font: 600 14px/1.15 ${F}; letter-spacing: .03em; } ${U} .ttc.warn small { color: #c81e63; } ${U} .ttc i { color: #4d598f; font-weight: 500; } ${U} .ttc b { color: #2a34d0; font-weight: 700; } ${U} .ttc u { border-bottom: 4px solid #ffb21a; }
${U} .ttc .l1 i { border: 2.5px dashed #8f9ee0; border-radius: 11px; color: #4a5aa8; font: 600 22px/29px ${F}; } ${U} .ttc .ways span { border-radius: 13px; padding: 5px 14px 6px; font: 600 19px/1.1 ${F}; box-shadow: 0 0 0 2px #fff, 0 3px 8px rgba(24,20,90,.30); text-shadow: 0 1px 2px rgba(20,10,60,.45); }
${U} .ttv .lab { color: ${INK}; ${GLASS} border-radius: 15px; font: 600 21px/1.1 ${F}; padding: 6px 15px 7px; } ${U} .ttv .lab::after { content: ''; position: absolute; left: 50%; top: 100%; margin: 1px 0 0 -7px; border: 7px solid transparent; border-top-color: #fff; border-bottom: 0; }
/* one question at a time: while a word gate or a lost Bip asks, the order under it is only a small line */
${U} .ttc.gate.on + .ttc.tell { padding: 5px 15px 7px; font-size: 18px; opacity: .94; } ${U} .ttc.gate.on + .ttc.tell small { display: none; }
/* the round buttons */
${U} .ttv button { ${KEY} transition: transform .06s; } ${U} .ttv button.dn { ${KEYD} } ${U} .ttv button.hot { ${USE} } ${U} .ttv button.hot.dn { ${USED} } ${U} .b-power small { color: #fff; ${SMOKE} border-radius: 11px; font: 600 16px/1 ${F}; padding: 4px 10px 5px; top: calc(100% - 7px); } ${U} .ttv button.hot small { color: #fff; }
${U} .ttv .swap svg { ${GO} box-shadow: 0 3px 0 #cf7f10, inset 0 2px 0 rgba(255,255,255,.7); } ${U} .ttv .swap u { background: #ff3d8b; } body.tt-keys:not(.tt-touch) #ttui .ttv kbd { color: #fff; background: #30378c; border-radius: 8px; font: 600 12px/1 ${F}; box-shadow: 0 0 0 2px #fff; bottom: -13px; }
body #ttStick::before { background: rgba(70,84,190,.26); box-shadow: inset 0 0 0 3px rgba(255,255,255,.85); } body #ttStick i { background: linear-gradient(180deg, #fff, #dde6ff); box-shadow: 0 4px 0 #a3b2e6, 0 8px 16px rgba(24,20,90,.3); }
/* the line between the two pictures: a tube of light */
${U} #ttCut { background: linear-gradient(90deg, #b9cdff, #fff 50%, #b9cdff); box-shadow: 0 0 14px rgba(190,215,255,.9); } ${U} #ttCut.flat { background: linear-gradient(180deg, #b9cdff, #fff 50%, #b9cdff); }
/* words that fly */
${U} .ttv .say, ${U} .ttpop { font-family: ${F}; font-weight: 700; } ${U} .ttpop.bad { color: #ff9ab8; } ${U} #ttDuel { ${SMOKE} font-family: ${F}; } ${U} #ttDuel b, ${U} #ttWait b { font-weight: 700; } ${U} #ttDuel small { color: ${INK}; ${GLASS} border-radius: 14px; font: 600 17px/1.2 ${F}; }
${U} #ttWait { ${SMOKE} border-radius: 26px; font-family: ${F}; } ${U} #ttWait button { ${GO} border-radius: 20px; font: 700 20px/1 ${F}; } ${U} #ttWait button:active { ${GOD} }
html[data-fx] ${T.slice(5)} #banner { font-family: ${F} !important; font-weight: 700 !important; color: #fff; -webkit-text-stroke: .13em #3034a4; text-shadow: 0 .06em 0 #1a1c6e, 0 0 .5em rgba(120,220,255,.9) !important; } html[data-fx] ${T.slice(5)} #banner small { font: 600 clamp(20px, .3em, 30px)/1.15 ${F} !important; color: #ffe680; -webkit-text-stroke: 6px #3034a4; }
/* panels: before a level, two devices, the result, the list */
${T} .ttpanel { color: ${INK} !important; ${GLASS.replace(/;/g, ' !important;')} border-radius: 34px !important; padding: 24px 26px 24px !important; } ${T} .ttpanel h2 { color: ${INK} !important; font: 700 34px/1.05 ${F} !important; } ${T} .ttpanel p { color: #44508c; font: 500 16px/1.3 ${F}; } ${T} .ttpanel .kicker { color: #5a55e0 !important; font: 600 16px/1 ${F}; letter-spacing: .12em; }
${T} #ttRoom, ${T} #ttEnd { background: rgba(60,70,190,.28); } ${T} #ttCard { background: rgba(60,70,190,.20); } ${T} #ttRoom label { color: #44508c; font: 600 16px/1 ${F}; } ${T} #ttRoom input { color: ${INK}; background: #fff; border-radius: 16px; box-shadow: inset 0 0 0 2.5px #b3c1f0, inset 0 4px 8px rgba(60,80,180,.12); font: 600 21px/1 ${F}; } ${T} #ttRoom input:focus { box-shadow: inset 0 0 0 3.5px #14d8ca; } ${T} #ttRoom .code { color: #2a34d0; font: 700 48px/1 ${F}; } ${T} #ttRoom .err { color: #c81e63; } ${T} #ttRoom .qr { box-shadow: 0 0 0 6px #fff, 0 0 0 9px #b3c1f0; border-radius: 6px; }
${T} #ttCard .pw div { color: ${INK}; font: 600 19px/1.1 ${F}; } ${T} #ttCard .pw span { color: #0a7f86; } ${T} #ttCard .how { color: ${INK}; font: 500 18px/1.3 ${F}; }
${T} #ttEnd .stars i svg { fill: #dfe6fb; stroke: #b3c1f0; } ${T} #ttEnd .stars i.on svg { fill: #ffcb2b; stroke: #f09a12; } ${T} #ttEnd .score, ${T} #ttEnd .tiles div { color: #44508c; font-family: ${F}; font-weight: 500; } ${T} #ttEnd .score b, ${T} #ttEnd .tiles b { color: ${INK}; font-family: ${F}; font-weight: 700; } ${T} #ttEnd .tiles div { background: rgba(130,160,255,.18); border-radius: 16px; } ${T} #ttEnd .miss { color: ${INK}; font: 500 16px/1.35 ${F}; } ${T} #ttEnd .miss small { color: #5a55e0; font-weight: 600; } ${T} #ttEnd .miss b { color: #0a7f4c; }
${T} #ttList .cards button { color: ${INK}; ${GLASS} border-radius: 22px; font: 600 19px/1.1 ${F}; } ${T} #ttList .cards small { color: #44508c; }
/* the page round the game */
html body.tg-tiny.tg-tiny .topbtn, html body.tg-tiny.tg-tiny #muteBtn { color: #fff !important; ${SMOKE.replace(/;/g, ' !important;')} border-radius: 22px !important; font: 600 16px/1 ${F} !important; }
${T} .packcard, ${T} .tu-side, ${T} .best-line:not(:empty), ${T} .fsq > button { ${KEY} border-radius: 22px; font-family: ${F}; font-weight: 600; } ${T} :is(.packcard, .tu-side, .fsq > button):active { ${KEYD} } ${T} .packcard small { color: #44508c; } ${T} .best-line:not(:empty) { color: #fff; ${SMOKE} } ${T} .fsq > button[aria-pressed="true"], ${T} .fsq > button.on { ${USE} }
${T} .bigbtn { ${GO} border-radius: 28px; font-family: ${F}; font-weight: 700; letter-spacing: .01em; } ${T} .bigbtn:active { ${GOD} } ${T} .bigbtn .tt-sub, ${T} .tt-sub { font: 500 14px/1.2 ${F}; }
${T} #start .title, ${T} #ttList .title { font-family: ${F}; font-weight: 700; letter-spacing: .01em; color: #fff; -webkit-text-stroke: .15em #3034a4; paint-order: stroke fill; text-shadow: 0 .07em 0 #1a1c6e, 0 0 .5em rgba(150,225,255,.85); } ${T} #start .title b { font-weight: 700; color: #ffd63e; }
${T} #start .subtitle { color: #fff; font: 600 18px/1.3 ${F}; -webkit-text-stroke: 5px #3034a4; paint-order: stroke fill; text-shadow: none; }
@media (max-height: 520px) { ${U} .ttc { font-size: 19px; padding: 5px 16px 8px; } ${T} .ttpanel { padding: 14px 20px 18px !important; border-radius: 26px !important; } ${T} .ttpanel h2 { font-size: 26px !important; } }
@media (min-width: 900px) and (min-height: 560px) { ${U} .ttc { font-size: 26px; padding: 11px 26px 14px; border-radius: 24px; } ${U} .ttc small { font-size: 16px; } ${U} .ttv .lab { font-size: 23px; } }
`;

let st = null;
export function skin() {
  if (!st) { st = document.createElement('style'); st.id = 'ttSkin'; st.textContent = SKIN; if (!document.querySelector('link[href*="Fredoka"]')) document.head.appendChild(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: 'https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&display=swap' })); }
  if (document.head.lastElementChild !== st) document.head.appendChild(st);
}
