// hpui.js — the Snowboard text and score look (2026-11-28, Michal: "redesign the whole text and score tabs in snowboard, same colours" as his
// IN RHYTHM! / STROKE 6 OF 10 pictures): fat lilac-to-violet letters with a thick indigo outline, snow caps on top and faint mountains and pines
// inside; icy panels with a violet rim and snow drifts (ChatGPT art in ui/). Dynamic words (sentences, trick names, points) are drawn here on
// canvases in that style; the fixed words (PERFECT!, GREAT!, GOOD!, OOPS!, WIPEOUT!, TOO SLOW!) are ChatGPT lettering pictures.
const UI = './ui/';
export const PAL = {
  violet: { a: '#efd2ff', b: '#cf96fb', c: '#9552ef', d: '#6630d6', ink: '#24125e', mt: 'rgba(255,255,255,.30)', pine: 'rgba(84,36,176,.38)' },
  red: { a: '#ffd3da', b: '#ff8796', c: '#e2405b', d: '#b01f3c', ink: '#3d0f2a', mt: 'rgba(255,255,255,.30)', pine: 'rgba(140,20,60,.35)' },
  green: { a: '#d6ffe6', b: '#8eebb4', c: '#2fb868', d: '#1a8648', ink: '#0f3a2a', mt: 'rgba(255,255,255,.30)', pine: 'rgba(20,100,60,.35)' },
  white: { a: '#ffffff', b: '#ffffff', c: '#eef2ff', d: '#dfe4ff', ink: '#24125e', mt: 'rgba(160,130,230,.0)', pine: 'rgba(84,36,176,.0)' },
};
export const FONT = "'Lilita One', 'Arial Black', sans-serif";
const imgs = {};
export function uiImg(name) { if (!imgs[name]) { const i = new Image(); i.decoding = 'async'; i.src = `${UI}${name}.png?v=1`; imgs[name] = i; } return imgs[name]; }
export function uiReady(names) { return Promise.all(names.map((n) => { const i = uiImg(n); return i.complete && i.naturalWidth ? null : new Promise((r) => { i.onload = i.onerror = r; }); })); }

// one word run in the snowy lettering, drawn on g at (x, baseline y), left aligned; returns its width
export function snowRun(g, text, x, y, px, pal = PAL.violet, o = {}) {
  g.save(); g.font = `400 ${px}px ${FONT}`; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const m = g.measureText(text), w = m.width, asc = m.actualBoundingBoxAscent || px * 0.74, desc = m.actualBoundingBoxDescent || px * 0.2, ol = Math.max(3, px * (o.ol ?? 0.2));
  // the outline and its drop (one indigo body under the letters)
  g.lineJoin = 'round'; g.miterLimit = 2; g.strokeStyle = pal.ink; g.fillStyle = pal.ink; g.lineWidth = ol;
  if (!o.flat) { g.strokeText(text, x, y + px * 0.07); g.fillText(text, x, y + px * 0.07); }
  g.strokeText(text, x, y);
  // the letters on their own layer: gradient, mountains and pines inside, a gloss, snow caps on top
  const pad = Math.ceil(ol), L = document.createElement('canvas'); L.width = Math.ceil(w + pad * 2); L.height = Math.ceil(asc + desc + pad * 2); const l = L.getContext('2d');
  const by = pad + asc; l.font = g.font; l.textBaseline = 'alphabetic';
  const gr = l.createLinearGradient(0, by - asc, 0, by + desc); gr.addColorStop(0, pal.a); gr.addColorStop(0.3, pal.b); gr.addColorStop(0.72, pal.c); gr.addColorStop(1, pal.d);
  l.fillStyle = gr; l.fillText(text, pad, by); l.globalCompositeOperation = 'source-atop';
  if (!o.plain) {
    const H = asc; let s = 0; for (const ch of text) s = (s * 31 + ch.charCodeAt(0)) >>> 0; const rnd = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
    // far mountains: pale peaks across the lower half
    l.fillStyle = pal.mt; l.beginPath(); l.moveTo(0, by + desc + 2); let mx = -H * 0.2;
    while (mx < L.width + H) { const pw = H * (0.55 + rnd() * 0.5), ph = H * (0.28 + rnd() * 0.22); l.lineTo(mx + pw / 2, by - ph); l.lineTo(mx + pw, by - H * 0.06); mx += pw * 0.8; }
    l.lineTo(L.width, by + desc + 2); l.closePath(); l.fill();
    // little pines along the foot
    l.fillStyle = pal.pine; for (let px2 = rnd() * H * 0.3; px2 < L.width; px2 += H * (0.22 + rnd() * 0.3)) { const th = H * (0.16 + rnd() * 0.14), tw = th * 0.5, b0 = by + desc * 0.2;
      l.beginPath(); l.moveTo(px2, b0 - th); l.lineTo(px2 + tw / 2, b0); l.lineTo(px2 - tw / 2, b0); l.closePath(); l.fill(); }
    // gloss
    const gl = l.createLinearGradient(0, by - asc, 0, by - asc * 0.45); gl.addColorStop(0, 'rgba(255,255,255,.55)'); gl.addColorStop(1, 'rgba(255,255,255,0)'); l.fillStyle = gl; l.fillRect(0, by - asc - 2, L.width, asc * 0.6);
    // snow caps: a wavy white band over the tops, with a few drips
    if (!o.noSnow) { const top = by - asc - 1, cap = Math.max(3, asc * 0.24); l.beginPath(); l.moveTo(0, top - 4); l.lineTo(L.width, top - 4);
      for (let xx = L.width; xx >= -4; xx -= cap * 0.9) { const d = cap * (0.75 + 0.45 * Math.sin(xx * 0.37 + s % 7)) + (rnd() < 0.18 ? cap * 0.9 : 0); l.lineTo(xx, top + d); }
      l.closePath(); const sg = l.createLinearGradient(0, top, 0, top + cap * 1.8); sg.addColorStop(0, '#ffffff'); sg.addColorStop(0.75, '#f7faff'); sg.addColorStop(1, '#d7e6ff'); l.fillStyle = sg; l.shadowColor = 'rgba(60,40,160,.45)'; l.shadowBlur = Math.max(1, cap * 0.25); l.shadowOffsetY = Math.max(1, cap * 0.18); l.fill(); l.shadowColor = 'transparent'; } }
  g.drawImage(L, x - pad, y - asc - pad); g.restore(); return w;
}
export function snowMeasure(g, text, px) { g.save(); g.font = `400 ${px}px ${FONT}`; const w = g.measureText(text).width; g.restore(); return w; }

// a canvas with one line of snowy text, sized for CSS pixels (dpr sharp); used for DOM pop-ups, the trick name and the score
export function snowCanvas(text, px, pal = PAL.violet, o = {}) {
  const dpr = Math.min(2, devicePixelRatio || 1), c = document.createElement('canvas'), g = c.getContext('2d'); const w = snowMeasure(g, text, px), ol = px * 0.2;
  const W = Math.ceil(w + ol * 2 + 4), H = Math.ceil(px * 1.28 + ol * 2); c.width = Math.ceil(W * dpr); c.height = Math.ceil(H * dpr); c.style.width = W + 'px'; c.style.height = H + 'px';
  g.scale(dpr, dpr); snowRun(g, text, ol + 2, ol + px * 0.98, px, pal, o); return c;
}
export function setSnowText(el, text, px, pal, o) { if (el._st === text + '|' + px) return; el._st = text + '|' + px; el.replaceChildren(snowCanvas(text, px, pal, o)); }

// a 9-slice draw of a ChatGPT panel picture onto a canvas (the corners keep their shape, the middle stretches)
export function slice9(g, img, x, y, w, h, ins, scale = 1) {
  if (!img || !img.naturalWidth) return false; const [t, r, b, l] = ins, W = img.naturalWidth, H = img.naturalHeight, T = t * scale, R = r * scale, B = b * scale, Lf = l * scale;
  const sx = [0, l, W - r, W], sy = [0, t, H - b, H], dx = [x, x + Lf, x + w - R, x + w], dy = [y, y + T, y + h - B, y + h];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const sw = sx[i + 1] - sx[i], sh = sy[j + 1] - sy[j], dw = dx[i + 1] - dx[i], dh = dy[j + 1] - dy[j]; if (sw > 0 && sh > 0 && dw > 0 && dh > 0) g.drawImage(img, sx[i], sy[j], sw, sh, dx[i], dy[j], dw, dh); }
  return true;
}

// the Snowboard skin for the DOM parts: answer tabs, the time bar, the score plaque, the streak pill, the big call-outs and the words over Foxino
const WORDS = { 'PERFECT!': 'w-perfect', 'GREAT!': 'w-great', 'GOOD!': 'w-good', 'OOPS!': 'w-oops', 'WIPEOUT!': 'w-wipeout', 'TOO SLOW!': 'w-tooslow' };
export const BAD = /WIPEOUT|OOPS|TOO SLOW|WEAK|LEFT/i;
export function wordImg(t, h) { const k = WORDS[String(t).trim().toUpperCase()]; if (!k) return null; const i = new Image(); i.src = `${UI}${k}.png?v=1`; i.alt = t; i.draggable = false; i.style.height = h + 'px'; i.style.width = 'auto'; i.style.display = 'block'; i.style.margin = '0 auto'; return i; }
export function hpuiInstall(E) {
  if (document.body.classList.contains('hpui')) return; document.body.classList.add('hpui');
  uiReady(['panel', 'tab', 'score', 'banner', ...Object.values(WORDS)]);
  const st = document.createElement('style'); st.id = 'hpuiCss'; st.textContent = `
body.hpui.tabs .blabel span{background:none!important;border-style:solid!important;border-width:13px 30px 11px 30px!important;border-color:transparent!important;border-image:url(${UI}tab.png?v=1) 62 150 52 150 fill / 13px 30px 11px 30px!important;border-radius:0!important;box-shadow:none!important;padding:2px 2px!important;color:#fff;-webkit-text-stroke:7px #24125e;paint-order:stroke fill;text-shadow:0 3px 0 #24125e;letter-spacing:.5px;filter:drop-shadow(0 4px 6px rgba(20,8,70,.35))}
body.hpui.tabs .blabel.right span{filter:hue-rotate(-125deg) saturate(1.1) drop-shadow(0 0 14px rgba(77,255,138,.85))!important}
body.hpui .hpClock{height:14px!important;border-radius:99px!important;background:rgba(36,18,94,.6)!important;border:3px solid #24125e;box-shadow:0 0 0 2px rgba(255,255,255,.75),0 3px 0 #24125e;overflow:hidden}
body.hpui .hpClock i{border-radius:99px}
@media (min-aspect-ratio:3/2) and (max-height:560px){body.hpui .hpClock{bottom:calc(env(safe-area-inset-bottom,0px) + 252px)!important} body.hpui.tabs .blabel span{min-height:44px!important}}
body.hpui #hudMain{flex-direction:row;gap:10px;align-items:center;text-shadow:none;border-style:solid;border-width:16px 34px 14px 70px;border-color:transparent;border-image:url(${UI}score.png?v=1) 70 190 60 270 fill / 16px 34px 14px 70px;padding:0 2px;min-width:118px;justify-content:center;filter:drop-shadow(0 4px 8px rgba(20,8,70,.35))}
body.hpui #hudBig{display:block;line-height:0} body.hpui #hudBig canvas{display:block}
body.hpui #hudSmall{position:absolute;left:50%;top:100%;transform:translateX(-50%);margin-top:16px;white-space:nowrap;color:#fff;font-size:12px;-webkit-text-stroke:4px #24125e;paint-order:stroke fill}
body.hpui #combo{background:linear-gradient(180deg,#b57bff,#7b3fe4 55%,#5b2fd6);border:3px solid #24125e;box-shadow:0 4px 0 #24125e,0 8px 16px rgba(20,8,70,.3);-webkit-text-stroke:5px #24125e;paint-order:stroke fill;top:calc(84px + var(--safe-t))}
body.hpui #banner{text-shadow:none;line-height:0} body.hpui #banner canvas,body.hpui #banner img{display:block;margin:0 auto}
body.hpui #banner small{line-height:1.1;margin-top:.25em;color:#fff;font-size:clamp(14px,3.6vw,22px);-webkit-text-stroke:5px #24125e;paint-order:stroke fill;text-shadow:0 3px 0 #24125e}
body.hpui .ptext{text-shadow:none;line-height:0} body.hpui .ptext small{line-height:1.1;margin-top:4px;color:#fff;font-size:15px;-webkit-text-stroke:4px #24125e;paint-order:stroke fill}
body.hpui #trickCard{border-style:solid;border-width:20px 58px 22px 58px;border-color:transparent;border-image:url(${UI}banner.png?v=1) 92 200 72 200 fill / 20px 58px 22px 58px;padding:0 4px;filter:drop-shadow(0 6px 10px rgba(20,8,70,.35))}
body.hpui #trickCard.oops{border-image:none;border-color:transparent;filter:drop-shadow(0 6px 10px rgba(60,8,40,.35))}
body.hpui #trickCard b{line-height:0;text-shadow:none;-webkit-text-stroke:0;animation:none} body.hpui #trickCard b canvas,body.hpui #trickCard b img{display:block;margin:0 auto}
body.hpui #trickCard.lv9 b{animation:tcShake .12s linear infinite}
body.hpui #trickCard i{background:linear-gradient(180deg,#b57bff,#7b3fe4);border:2px solid #24125e;box-shadow:0 3px 0 #24125e;-webkit-text-stroke:4px #24125e;paint-order:stroke fill;margin-top:6px} body.hpui #trickCard i.x{background:linear-gradient(180deg,#6fe39d,#2fbf6a)}
html[data-fx] body.hpui #banner,html[data-fx] body.hpui #trickCard b,html[data-fx] body.hpui .scoreFly,html[data-fx] body.hpui .ptext{background:none!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;padding:0!important;rotate:0deg!important;-webkit-text-stroke:0!important;filter:drop-shadow(0 4px 8px rgba(20,8,70,.35))!important}
html[data-fx] body.hpui #trickCard b{display:block!important;margin:0 auto!important}
html[data-fx] body.hpui #banner small,html[data-fx] body.hpui .ptext small{display:table;margin:.35em auto 0;padding:5px 14px 6px;max-width:86vw;white-space:normal;text-align:center;border-radius:99px;background:linear-gradient(180deg,#b57bff,#7b3fe4 55%,#5b2fd6)!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;border:3px solid #24125e;box-shadow:0 3px 0 #24125e;color:#fff!important;-webkit-text-fill-color:#fff!important;-webkit-text-stroke:4px #24125e!important;paint-order:stroke fill;font:400 clamp(12px,min(3.4vw,3.6vh),18px)/1.15 'Lilita One',sans-serif!important;letter-spacing:.5px;rotate:0deg}
html[data-fx] body.hpui #trickCard i{font-family:'Lilita One',sans-serif;rotate:0deg!important;background:linear-gradient(180deg,#b57bff,#7b3fe4)!important;box-shadow:0 3px 0 #24125e!important;border:2px solid #24125e;-webkit-text-stroke:4px #24125e;paint-order:stroke fill;color:#fff}
html[data-fx] body.hpui #trickCard i.x{background:linear-gradient(180deg,#6fe39d,#2fbf6a)!important}
html[data-fx] body.hpui #trickCard{top:calc(env(safe-area-inset-top,0px) + 92px)!important}
@media (max-height:560px){html[data-fx] body.hpui #trickCard{top:calc(env(safe-area-inset-top,0px) + 80px)!important}}
body.hpui .scoreFly{line-height:0;text-shadow:none;-webkit-text-stroke:0;filter:drop-shadow(0 0 12px rgba(200,150,255,.7))}
`; document.head.appendChild(st);
  // the score: the number in snowy letters on the plaque
  const hud0 = E.hud; E.hud = (big, small = '') => { const b = document.getElementById('hudBig'), s = document.getElementById('hudSmall'); if (!b) return hud0(big, small); setSnowText(b, String(big), innerHeight < 560 ? 26 : 32, PAL.violet, { noSnow: 0 }); if (s.textContent !== small) s.textContent = small; };
  // the words over Foxino: ChatGPT lettering for the fixed words, snowy letters for the rest
  const pop0 = E.pop; E.pop = (text, at, cls = 'perfect', small = '') => { const r = pop0(text, at, cls, small); const fx = document.getElementById('fxText'), d = fx && fx.lastElementChild; if (d) { const sm = d.querySelector('small'), h = Math.max(36, Math.min(64, innerWidth * 0.1)); const w = wordImg(text, h) || snowCanvas(String(text), Math.round(h * 0.62), cls === 'bad' ? PAL.red : PAL.violet); d.replaceChildren(w); if (sm) d.appendChild(sm); } return r; };
  // the big call-outs (3, 2, 1, GO!, the points at the finish)
  const ban0 = E.banner; E.banner = (txt, small = '', ms = 1400) => { ban0(txt, small, ms); const b = document.getElementById('banner'); if (!b || b.hidden) return; const sm = b.querySelector('small'), px = Math.round(Math.max(44, Math.min(96, innerWidth * 0.16, innerHeight * 0.16)) * (String(txt).length > 6 ? 0.7 : 1));
    const w = wordImg(txt, px * 1.1) || snowCanvas(String(txt), px, BAD.test(`${txt} ${small}`) ? PAL.red : PAL.violet); b.replaceChildren(w); if (sm) b.appendChild(sm); };
}
// a trick name for the ribbon: ChatGPT lettering for WIPEOUT! / TOO SLOW!, snowy letters for the trick names
export function trickName(el, name, lv, oops) { const n = String(name), maxW = Math.min(innerWidth - 150, 640), short = innerHeight < 560, base = Math.max(20, Math.min(short ? 30 : lv >= 6 ? 46 : 40, maxW / Math.max(4, n.length * 0.56)));
  const w = wordImg(n, Math.min(base * 1.5, short ? 46 : 70)) || snowCanvas(n, Math.round(base), oops ? PAL.red : PAL.violet);
  if (w.tagName === 'CANVAS') { const cw = parseFloat(w.style.width), ch = parseFloat(w.style.height); if (cw > maxW) { w.style.width = maxW + 'px'; w.style.height = (ch * maxW / cw) + 'px'; } } el.replaceChildren(w); }
