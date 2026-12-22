// TOY TRAIL (the new Mountain Bike): the screens in Michal's "Polished toy" style (22 Dec 2026, C3): thick rounded cream panels, ink text, one gold button.
// The engine keeps its own start and end screens (PLAY, the package button, best score, the learned sentences, the lobby's messages); this file gives them
// the toy look and adds what is missing. Only pages with body.toyui change, so no older game is touched.
//   import { makeUI } from './mtb2ui.js?v=1';
//   const UI = makeUI(E, { name });                          // build(). name = the title on the menu (none: the engine's)
//   UI.ride({ place, of, pts, streak, p, others: [{ p, c }], marks: [0..1] });      // every frame while he rides: the line at the top. p = how far, 0..1; marks = the questions
//   UI.ride(null);                                           // menu, podium: gone
//   UI.part('Pine forest');                                  // a label for two seconds, held back while a question is up
//   UI.result({ place, of, time, tricks });                  // just before E.finish(): the three tiles and the ribbon on the end screen
const ORD = ['st', 'nd', 'rd'], ord = (n) => `${n}<small>${ORD[n - 1] || 'th'}</small>`, cl = (v, a, b) => Math.max(a, Math.min(b, v)), esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const RIVAL = ['#ff5a4e', '#2f9e4f', '#e84fb5', '#2f6bff'];   // (Rob, Bruno, Holly, a friend: the mini map's colours)
const FLAME = '<svg viewBox="0 0 24 28" aria-hidden="true"><path d="M12 1.5c1 5 7.5 8 7.5 15.2A7.6 7.6 0 0 1 12 25a7.6 7.6 0 0 1-7.5-8.3c0-3.600 1.900-5.600 3-8 .9 1.400 1.300 2.600 1.600 3.900C11 9.800 12.300 6 12 1.500z" fill="#ff9130" stroke="#221c46" stroke-width="2.600" stroke-linejoin="round"/><path d="M12 13.500c.7 2.300 3 3.500 3 6.300a3 3 0 0 1-6 0c0-2.600 2.300-3.600 3-6.300z" fill="#ffe08a"/></svg>';
const MEDAL = { 3: ['#ffc928', '#c98a12', '#ffe68f'], 2: ['#cfd6ea', '#8d96b8', '#f4f7ff'], 1: ['#e39a5e', '#a8623a', '#ffcfa3'] };
const medalSVG = (m) => { const c = MEDAL[m]; return c ? `<svg viewBox="0 0 120 124" role="img" aria-label="${['', 'bronze', 'silver', 'gold'][m]} medal"><path d="M30 4h24l14 40-22 10zM90 4H66L52 44l22 10z" fill="#ff6b5e" stroke="#221c46" stroke-width="5" stroke-linejoin="round"/><path d="M42 4h12l11 32-9 6z" fill="#fff3da"/><circle cx="60" cy="78" r="41" fill="${c[1]}" stroke="#221c46" stroke-width="5.500"/><circle cx="60" cy="75" r="37" fill="${c[0]}"/><path d="M29 66a33 33 0 0 1 44-21" fill="none" stroke="${c[2]}" stroke-width="6" stroke-linecap="round"/><path d="M60 52l7.300 14.600 16.200 2.400-11.700 11.400 2.800 16.100L60 88.900l-14.600 7.600 2.800-16.100L36.500 69l16.200-2.400z" fill="#fff" stroke="${c[1]}" stroke-width="4" stroke-linejoin="round"/></svg>` : ''; };

export function makeUI(E, o = {}) {
  const $ = (id) => document.getElementById(id), B = document.body; B.classList.add('toyui');
  if (!$('toyUiCss')) { const st = document.createElement('style'); st.id = 'toyUiCss'; st.textContent = CSS; document.head.appendChild(st); }
  const line = document.createElement('div'); line.id = 'tuLine'; line.innerHTML = `<b class="pl"></b><span class="pt"><i>0</i></span><span class="st">${FLAME}<i></i></span><div class="bar"><u></u><em></em></div>`;
  const lab = document.createElement('div'); lab.id = 'tuPart'; B.append(line, lab);
  const pl = line.querySelector('.pl'), pt = line.querySelector('.pt i'), sEl = line.querySelector('.st'), sN = sEl.querySelector('i'), bar = line.querySelector('.bar'), me = bar.querySelector('em'), fill = bar.querySelector('u'); let on = false, L = {}, dots = [], marks = null, res = null, partT = null, shownPts = 0;

  const UI = {
    ride(d) {
      if (!d) { if (on) { on = false; line.classList.remove('on'); B.classList.remove('tu-ride'); L = {}; } return; } if (!on) { on = true; line.classList.add('on'); B.classList.add('tu-ride'); shownPts = d.pts || 0; }
      if (d.place !== L.place) { const up = L.place && d.place < L.place; L.place = d.place; pl.innerHTML = d.place ? ord(d.place) : ''; pl.className = 'pl' + (d.place === 1 ? ' one' : ''); if (up) bump(pl); }
      const pts = d.pts || 0; if (pts !== L.pts) { if (L.pts != null && pts > L.pts) bump(pt); L.pts = pts; } if (shownPts !== pts) { shownPts += Math.sign(pts - shownPts) * Math.max(1, Math.ceil(Math.abs(pts - shownPts) * 0.14)); pt.textContent = shownPts; } else if (L.ptT !== pts) { L.ptT = pts; pt.textContent = pts; }
      const s = d.streak >= 2 ? d.streak : 0; if (s !== L.s) { L.s = s; sEl.classList.toggle('on', !!s); if (s) { sN.textContent = s; bump(sEl); } }
      const p = cl(d.p || 0, 0, 1); if (Math.abs(p - (L.p ?? -1)) > 0.001) { L.p = p; me.style.left = `${p * 100}%`; fill.style.transform = `scaleX(${p.toFixed(3)})`; }
      if (d.marks && d.marks !== marks) { marks = d.marks; bar.querySelectorAll('s').forEach((x) => x.remove()); for (const m of marks) { const x = document.createElement('s'); x.style.left = `${m * 100}%`; bar.insertBefore(x, me); } }
      const O = d.others || []; while (dots.length < O.length) { const x = document.createElement('q'); x.style.background = RIVAL[dots.length % 4]; bar.insertBefore(x, me); dots.push(x); } dots.forEach((x, i) => { const r = O[i]; x.hidden = r == null; if (r == null) return; const q = cl(typeof r === 'number' ? r : r.p || 0, 0, 1); if (Math.abs(q - (x._p ?? -1)) > 0.002) { x._p = q; x.style.left = `${q * 100}%`; } if (r.c && x._c !== r.c) { x._c = r.c; x.style.background = r.c; } });
    },
    part(name) { clearTimeout(partT); const go = (n) => { if (B.classList.contains('ta-open') && n < 40) { partT = setTimeout(() => go(n + 1), 250); return; } lab.textContent = name; lab.classList.remove('on'); void lab.offsetWidth; lab.classList.add('on'); }; go(0); },
    result(d) { res = d || {}; },
    remove() { line.remove(); lab.remove(); B.classList.remove('toyui'); obs.disconnect(); },
  };
  function bump(el) { el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); }

  // the menu's title, and the end screen each time the engine shows it
  const kick = document.querySelector('#start .kicker'); if (kick) kick.textContent = 'FOXINO SPORTS'; const title = $('startTitle'), setT = () => { if (o.name && title && title.textContent !== o.name) title.textContent = o.name; }; setT(); const end = $('end'), start = $('start'); let shown = false;
  const obs = new MutationObserver(() => { setT(); const v = end && !end.classList.contains('hidden'); if (v && !shown) { shown = true; showEnd(); } else if (!v) shown = false; if (start && !start.classList.contains('hidden')) UI.ride(null); }); if (end) obs.observe(end, { attributes: true, attributeFilter: ['class'] }); if (start) obs.observe(start, { attributes: true, attributeFilter: ['class'] }); if (title) obs.observe(title, { childList: true, characterData: true, subtree: true });
  function showEnd() {
    UI.ride(null); const m = { '🥇': 3, '🥈': 2, '🥉': 1 }[($('endMedal').textContent || '').trim()] || 0; $('endMedal').innerHTML = medalSVG(m); $('endMedal').hidden = !m; const R = res || {}, panel = end.querySelector('.panel'); let t = $('tuTiles'); if (!t) { t = document.createElement('div'); t.id = 'tuTiles'; $('endLine').after(t); }
    const first = $('endLine').innerHTML.split(/<br/i)[0].replace(/<[^>]*>/g, ''), best = /new best/i.test(first) ? 'NEW BEST!' : (/best ([^·]+)/i.exec(first) || [])[1], right = R.right ?? E.right, total = R.total ?? E.asked, T = [[`${right}<small>/${total}</small>`, 'right words']]; if (R.time != null) T.push([esc(typeof R.time === 'number' ? E.fmtTime(R.time) : R.time), 'time']); if (R.tricks != null) T.push([R.tricks, R.tricks === 1 ? 'trick' : 'tricks']);
    $('endLine').innerHTML = best === 'NEW BEST!' ? '<b>NEW BEST!</b>' : best ? `Your best: ${esc(best.trim())}` : ''; t.innerHTML = T.map(([a, b]) => `<div><b>${a}</b><span>${b}</span></div>`).join(''); let rb = $('tuPlace'); if (!rb) { rb = document.createElement('div'); rb.id = 'tuPlace'; panel.appendChild(rb); } rb.hidden = !R.place; if (R.place) rb.innerHTML = `${ord(R.place)} <i>of ${R.of || 4}</i>`; rb.className = R.place === 1 ? 'one' : '';
    // the points count up in 0.6 s with a small bounce at the end
    const el = $('endScore'), to = parseInt(el.textContent, 10); if (to > 0 && !matchMedia('(prefers-reduced-motion: reduce)').matches) { const t0 = performance.now(), f = (n) => { const k = cl((n - t0) / 600, 0, 1); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1 && shown) requestAnimationFrame(f); else { el.textContent = to; bump(el); } }; requestAnimationFrame(f); }
  }
  window.TOYUI = UI; return UI;
}

const INK = '#221c46', CREAM = '#fff3da';
const CSS = `
body.toyui { --t-ink: ${INK}; --t-cream: ${CREAM}; }
body.toyui #hudMain, body.toyui #prog, body.toyui #combo { display: none !important; }
body.toyui #ta { --foot: 24px; }
@keyframes tu-bump { 35% { transform: scale(1.22); } 100% { transform: scale(1); } }
@keyframes tu-open { 0% { transform: scale(.85); opacity: 0; } 65% { transform: scale(1.03); opacity: 1; } 100% { transform: none; } }

/* the two round buttons in the corners: quiet toy buttons */
body.toyui .topbtn { height: 40px; background: #e9e6fa; color: var(--t-ink); border-radius: 14px; font-size: 15px; letter-spacing: .5px; box-shadow: inset 0 2px 0 #fff, inset 0 -4px 0 #bdb6e0, 0 0 0 3px var(--t-ink); padding: 0 12px 3px; }
body.toyui #muteBtn { padding: 0 0 3px; }
body.toyui.tu-ride #leaveBtn { width: 40px; padding: 0 0 3px; justify-content: center; font-size: 0; gap: 0; }   /* (while he rides LEAVE is only its arrow: room for the line) */
body.toyui .topbtn:active { transform: translateY(3px); box-shadow: inset 0 2px 0 #fff, inset 0 -1px 0 #bdb6e0, 0 0 0 3px var(--t-ink); }

/* the line at the top while he rides: place, points, streak, and the way in its foot */
#tuLine { position: fixed; z-index: 2; left: 50%; top: calc(8px + var(--safe-t, 0px)); height: 46px; min-width: 190px; padding: 0 13px 10px; box-sizing: border-box; display: flex; align-items: center; justify-content: center; gap: 11px; color: var(--t-ink); background: var(--t-cream); border-radius: 16px;
  box-shadow: inset 0 2px 0 #fffdf6, 0 0 0 3px var(--t-ink), 0 7px 0 -1px rgba(34, 28, 70, .26); opacity: 0; transform: translate(-50%, -64px); transition: transform .25s cubic-bezier(.3, 1.4, .5, 1), opacity .15s; pointer-events: none; font: 400 22px/1 'Lilita One', sans-serif; }
#tuLine.on { opacity: 1; transform: translate(-50%, 0); } body.toypod #tuLine { opacity: 0; }
#tuLine i { font-style: normal; display: inline-block; } #tuLine small { font-size: .62em; }
#tuLine .pl { font-weight: 400; min-width: 38px; text-align: center; padding: 3px 8px 4px; border-radius: 9px; background: #e9e6fa; font-size: 18px; } #tuLine .pl.one { background: #ffc928; } #tuLine .pl:empty { display: none; }
#tuLine .pt { min-width: 52px; text-align: center; font-variant-numeric: tabular-nums; }
#tuLine .st { display: none; align-items: center; gap: 2px; font-size: 18px; } #tuLine .st.on { display: inline-flex; } #tuLine .st svg { width: 17px; height: 20px; }
#tuLine .bump { animation: tu-bump .32s ease-out; }
#tuLine .bar { position: absolute; left: 13px; right: 13px; bottom: 6px; height: 7px; border-radius: 7px; background: rgba(34, 28, 70, .17); }
#tuLine .bar u { position: absolute; inset: 0; border-radius: 7px; background: #ff9130; transform-origin: 0 50%; transform: scaleX(0); }
#tuLine .bar s { position: absolute; top: 1.5px; width: 4px; height: 4px; margin-left: -2px; border-radius: 50%; background: #fff; opacity: .9; }
#tuLine .bar q { position: absolute; top: 50%; width: 9px; height: 9px; margin: -4.5px 0 0 -4.5px; border-radius: 50%; box-shadow: 0 0 0 2px var(--t-ink); quotes: none; } #tuLine .bar q::before, #tuLine .bar q::after { content: none; }
#tuLine .bar em { position: absolute; top: 50%; width: 20px; height: 20px; margin: -10px 0 0 -10px; border-radius: 50%; background: #fff url(/sports/snow/ui/mtb/head-foxino.webp) center 40% / 94% no-repeat; box-shadow: 0 0 0 2.5px var(--t-ink); }

/* the words that pop up (TABLE TOP!, WOBBLE!, GO!): the title's lettering instead of the purple comic one */
html[data-fx] body.toyui .ptext, html[data-fx] body.toyui #banner, html[data-fx] body.toyui .ptext small, html[data-fx] body.toyui #banner small { font-family: 'Lilita One', sans-serif !important; letter-spacing: .02em; background: none; color: var(--t-cream); -webkit-text-fill-color: currentColor; -webkit-text-stroke: .2em var(--t-ink); paint-order: stroke fill; filter: none; text-shadow: 0 .09em 0 var(--t-ink), 0 .13em 0 var(--t-ink) !important; }
html[data-fx] body.toyui .ptext.perfect, html[data-fx] body.toyui #banner { color: #ffc928; } html[data-fx] body.toyui .ptext.bad, html[data-fx] body.toyui .ptext.bad small, html[data-fx] body.toyui #banner.cm-bad { color: #ff8f7a; } html[data-fx] body.toyui #banner { padding: .2em .4em .3em; }
html[data-fx] body.toyui #banner small, html[data-fx] body.toyui .ptext small { color: var(--t-cream); }

/* a new part of the forest */
#tuPart { position: fixed; z-index: 2; left: 50%; top: 20%; opacity: 0; transform: translate(-50%, 0) scale(.85); padding: 10px 22px 14px; border-radius: 18px; background: var(--t-cream); color: var(--t-ink); font: 400 25px/1 'Lilita One', sans-serif; white-space: nowrap; box-shadow: inset 0 2px 0 #fffdf6, inset 0 -5px 0 #e8cfa0, 0 0 0 3px var(--t-ink); pointer-events: none; }
#tuPart.on { animation: tu-part 2s ease-out; }
@keyframes tu-part { 0% { opacity: 0; transform: translate(-50%, 0) scale(.85); } 8% { opacity: 1; transform: translate(-50%, 0) scale(1.03); } 13%, 88% { opacity: 1; transform: translate(-50%, 0) scale(1); } 100% { opacity: 0; transform: translate(-50%, 0) scale(.95); } }

/* the menu: the title, one gold button, the words, the small graphics button */
body.toyui #start { padding-top: calc(64px + var(--safe-t, 0px)); padding-bottom: calc(22px + var(--safe-b, 0px)); }
body.toyui #start .kicker { display: inline-block; margin: 0 0 10px; padding: 5px 13px 6px; border-radius: 99px; background: var(--t-ink); color: #fff; font-size: 13px; letter-spacing: 1.2px; text-shadow: none; }
body.toyui #start .title { font-size: clamp(50px, 15.5vw, 92px); line-height: .9; letter-spacing: .5px; color: var(--t-cream); -webkit-text-stroke: 12px var(--t-ink); paint-order: stroke fill; text-shadow: 0 7px 0 var(--t-ink), 0 9px 0 var(--t-ink); }
body.toyui #start .subtitle { text-shadow: none; } body.toyui #start .subtitle:not(:empty) { display: inline-block; padding: 8px 14px; border-radius: 14px; background: var(--t-cream); color: var(--t-ink); }
body.toyui .start-panel { gap: 13px; } body.toyui .best-line { min-height: 0; color: var(--t-ink); text-shadow: none; } body.toyui .best-line:not(:empty) { align-self: center; padding: 6px 14px 7px; border-radius: 99px; background: var(--t-cream); font-size: 15px; letter-spacing: .3px; box-shadow: 0 0 0 2px var(--t-ink); }
body.toyui .bigbtn { height: 66px; padding: 0 20px 6px; border-radius: 18px; background: #ffc928; color: var(--t-ink); font-size: 30px; letter-spacing: 1px; text-shadow: none; box-shadow: inset 0 2px 0 #ffe68f, inset 0 -6px 0 #c98a12, 0 0 0 3px var(--t-ink), 0 10px 0 -2px rgba(34, 28, 70, .28); transition: transform .06s; }
body.toyui .bigbtn:active { transform: translateY(4px); box-shadow: inset 0 2px 0 #ffe68f, inset 0 -2px 0 #c98a12, 0 0 0 3px var(--t-ink); }
body.toyui #start .bigbtn { animation: tu-wait 3s ease-in-out infinite; } @keyframes tu-wait { 0%, 82%, 100% { transform: none; } 91% { transform: scale(1.035); } }
body.toyui .packcard { min-height: 52px; padding: 8px 14px 12px; border-radius: 16px; background: #e9e6fa; color: var(--t-ink); font: 800 16px/1.2 Nunito, system-ui, sans-serif; box-shadow: inset 0 2px 0 #fff, inset 0 -5px 0 #bdb6e0, 0 0 0 3px var(--t-ink); }
body.toyui .packcard small { color: #5a527f; font-size: 12.5px; } body.toyui .packcard:active { transform: translateY(4px); box-shadow: inset 0 2px 0 #fff, inset 0 -1px 0 #bdb6e0, 0 0 0 3px var(--t-ink); }
body.toyui .fsq > button { background: #e9e6fa; color: var(--t-ink); border-radius: 13px; padding: 8px 11px 11px; min-height: 0; font-size: 12.5px; box-shadow: inset 0 2px 0 #fff, inset 0 -4px 0 #bdb6e0, 0 0 0 3px var(--t-ink); } body.toyui .fsq menu { border-radius: 18px; background: var(--t-cream); box-shadow: 0 0 0 3px var(--t-ink); color: var(--t-ink); } body.toyui .fsq menu button[aria-checked=true] { background: #ffe08a; }

/* the end: one cream panel with the medal, the points, three tiles, the sentences to learn, one gold button */
body.toyui #end { background: rgba(34, 28, 70, .42); }
body.toyui #end .panel { position: relative; width: min(390px, 100%); margin-top: 46px; padding: 58px 20px 18px; border-radius: 24px; background: var(--t-cream); color: var(--t-ink); box-shadow: inset 0 3px 0 #fffdf6, inset 0 -7px 0 #e8cfa0, 0 0 0 4px var(--t-ink), 0 14px 0 -3px rgba(34, 28, 70, .35); animation: tu-open .25s ease-out; }
body.toyui #end .kicker { display: none; }
body.toyui #end .medal { position: absolute; left: 50%; top: -58px; width: 104px; height: 108px; margin-left: -52px; font-size: 0; min-height: 0; animation: tu-medal .5s .12s backwards cubic-bezier(.3, 1.6, .5, 1); } @keyframes tu-medal { from { transform: scale(.2) rotate(-25deg); opacity: 0; } }
body.toyui #end .medal[hidden] { display: none; } body.toyui #end .panel:has(.medal[hidden]) { padding-top: 24px; margin-top: 18px; }
body.toyui #end h2 { margin: 0 0 4px; font-size: 31px; color: var(--t-ink); }
body.toyui .endscore b { display: inline-block; font-size: 54px; color: var(--t-ink); font-variant-numeric: tabular-nums; } body.toyui .endscore b.bump { animation: tu-bump .32s ease-out; } body.toyui .endscore span { color: #5a527f; font-size: 18px; }
body.toyui .endline { margin: 0 0 10px; color: #5a527f; font: 800 15px/1.2 Nunito, system-ui, sans-serif; } body.toyui .endline:empty { display: none; } body.toyui .endline b { display: inline-block; padding: 4px 12px 5px; border-radius: 99px; background: #ff9130; color: var(--t-ink); font: 400 16px/1 'Lilita One', sans-serif; }
#tuTiles { display: flex; gap: 9px; margin: 4px 0 12px; } #tuTiles div { flex: 1 1 0; min-width: 0; padding: 9px 4px 8px; border-radius: 14px; background: #fff; box-shadow: inset 0 0 0 2px #ecd9b2; } #tuTiles b { display: block; font: 400 24px/1 'Lilita One', sans-serif; } #tuTiles small { font-size: .7em; color: #5a527f; } #tuTiles span { display: block; margin-top: 4px; font: 800 13px/1 Nunito, system-ui, sans-serif; color: #5a527f; }
#tuPlace { position: absolute; right: -7px; top: -19px; padding: 7px 13px 9px; border-radius: 13px; background: #2f6bff; color: #fff; font: 400 21px/1 'Lilita One', sans-serif; transform: rotate(5deg); box-shadow: inset 0 -4px 0 #2347b8, 0 0 0 3px var(--t-ink); } #tuPlace.one { background: #ffc928; color: var(--t-ink); box-shadow: inset 0 -4px 0 #c98a12, 0 0 0 3px var(--t-ink); } #tuPlace[hidden] { display: none; } #tuPlace small { font-size: .6em; } #tuPlace i { font-style: normal; font-size: .66em; opacity: .9; }
body.toyui .missed { background: #fff; border-radius: 16px; padding: 10px 14px 8px; margin: 0 0 14px; max-height: 24vh; box-shadow: inset 0 0 0 2px #ecd9b2; } body.toyui .missed small { color: var(--t-ink); font: 400 15px/1 'Lilita One', sans-serif; } body.toyui .missed ol { font-size: 15px; line-height: 1.35; } body.toyui .missed b { color: #1b7a48; } body.toyui .missed i { font-style: normal; color: #6a5bc0; }
body.toyui .endbtns { gap: 12px; margin-top: 0; } body.toyui .endbtns .bigbtn { height: 60px; font-size: 26px; } body.toyui .endbtns .linkbtn { height: 48px; padding: 0 0 4px; border-radius: 16px; background: #e9e6fa; color: var(--t-ink); font: 400 20px/1 'Lilita One', sans-serif; text-decoration: none; box-shadow: inset 0 2px 0 #fff, inset 0 -5px 0 #bdb6e0, 0 0 0 3px var(--t-ink); } body.toyui .endbtns .linkbtn:active { transform: translateY(4px); box-shadow: inset 0 2px 0 #fff, inset 0 -1px 0 #bdb6e0, 0 0 0 3px var(--t-ink); }

@media (max-width: 379px) { body.toyui .fsq > button i { display: none; } }
@media (max-height: 700px) { body.toyui .missed { max-height: 19vh; } }
@media (min-width: 700px) and (min-height: 560px) { #tuLine { height: 58px; min-width: 240px; padding-bottom: 13px; font-size: 28px; gap: 15px; border-radius: 18px; } #tuLine .pl, #tuLine .st { font-size: 23px; } #tuLine .st svg { width: 21px; height: 25px; } #tuLine .bar { height: 9px; bottom: 7px; } #tuLine .bar em { width: 26px; height: 26px; margin: -13px 0 0 -13px; } #tuPart { font-size: 34px; } body.toyui #ta { --top: 86px; --foot: 34px; } body.toyui .start-panel { width: 420px; } }
/* a phone on its side */
@media (max-height: 520px) and (min-aspect-ratio: 1/1) {
  body.ta-open #tuLine { opacity: 0; } #tuPart { top: 26%; }
  body.toyui #start { padding: calc(10px + var(--safe-t, 0px)) max(16px, var(--safe-r, 0px)) calc(12px + var(--safe-b, 0px)) max(16px, var(--safe-l, 0px)); } body.toyui #start .kicker { margin-bottom: 5px; } body.toyui #start .title { font-size: 46px; -webkit-text-stroke-width: 10px; } body.toyui .start-panel { gap: 9px; } body.toyui #start .bigbtn { height: 56px; } body.toyui .packcard { min-height: 46px; }
  body.toyui .fsq.top { left: auto; right: calc(62px + var(--safe-r, 0px)); transform: none; } body.toyui .fsq.top menu { left: auto; right: 0; transform: none; }
  body.toyui #end { justify-content: flex-start; padding-top: calc(12px + var(--safe-t, 0px)); padding-bottom: calc(12px + var(--safe-b, 0px)); } body.toyui #end .panel { width: min(660px, 100%); margin: auto 0; padding: 14px 20px 15px 150px; } #tuPlace { top: 10px; right: 12px; transform: none; } body.toyui #end .panel:has(.medal[hidden]) { padding: 16px 20px; margin: auto 0; } body.toyui #end .medal { left: 76px; top: 50%; margin-top: -54px; } body.toyui #end h2 { font-size: 26px; } body.toyui .endscore b { font-size: 40px; } body.toyui .missed { max-height: 25vh; margin-bottom: 11px; } #tuTiles { margin-bottom: 9px; } #tuTiles div { padding: 6px 4px; } body.toyui .endbtns { flex-direction: row; } body.toyui .endbtns button { flex: 1; height: 50px !important; font-size: 20px !important; } }
@media (prefers-reduced-motion: reduce) { #tuLine *, #tuPart.on, body.toyui #start .bigbtn, body.toyui #end .panel, body.toyui #end .medal { animation-duration: .01s !important; } #tuPart.on { animation: tu-part 2s step-end; } }
`;
