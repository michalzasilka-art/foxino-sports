// hpui.js — the drawn text and score skins (ChatGPT art in ui/ and ui/river/; the words that change are drawn here on canvases in the same style)
// (2026-12-02, perf audit: the pictures are WebP copies of the PNGs, a quarter of the bytes; ext says which, the PNGs stay as the originals)
// SNOW (2026-11-28, Snowboard; Michal: "redesign the whole text and score tabs in snowboard, same colours" as his IN RHYTHM! / STROKE 6 OF 10
//   pictures): fat lilac-to-violet letters, thick indigo outline, snow caps, faint mountains and pines inside; icy panels with a violet rim.
// RIVER (2026-11-30, Paddling; Michal: "for the paddling do it in different style like river alaskan look salmon and stuff like that"):
//   salmon letters with salmon scales, teal river waves and white foam inside, a dark river-navy outline; cedar-log frames with rope ties.
// 2026-11-30 (Michal: "fix deforming issues ... in score bar and some tricks it deforms and extends the height of the tab"): the plaque, the
//   ribbon and the answer tabs now have a FIXED height that matches their picture, and only their plain middle stretches (sideways only);
//   the trick's chips sit under the ribbon, not inside it; a long answer gets a smaller font, never a taller tab.
export const PAL = {
  violet: { a: '#efd2ff', b: '#cf96fb', c: '#9552ef', d: '#6630d6', ink: '#24125e', mt: 'rgba(255,255,255,.30)', pine: 'rgba(84,36,176,.38)' },
  red: { a: '#ffd3da', b: '#ff8796', c: '#e2405b', d: '#b01f3c', ink: '#3d0f2a', mt: 'rgba(255,255,255,.30)', pine: 'rgba(140,20,60,.35)' },
  green: { a: '#d6ffe6', b: '#8eebb4', c: '#2fb868', d: '#1a8648', ink: '#0f3a2a', mt: 'rgba(255,255,255,.30)', pine: 'rgba(20,100,60,.35)' },
  white: { a: '#ffffff', b: '#ffffff', c: '#eef2ff', d: '#dfe4ff', ink: '#24125e', mt: 'rgba(160,130,230,.0)', pine: 'rgba(84,36,176,.0)' },
  salmon: { a: '#ffe6d2', b: '#ffa476', c: '#f36a45', d: '#c9452c', ink: '#10313d', mt: 'rgba(255,255,255,.26)', pine: 'rgba(28,150,170,.9)', motif: 'river' },
  amber: { a: '#fff3b8', b: '#ffd45c', c: '#f5a623', d: '#cf7612', ink: '#10313d', mt: 'rgba(255,255,255,.22)', pine: 'rgba(28,150,170,.9)', motif: 'river' },
  rred: { a: '#ffd6dc', b: '#ff8f9c', c: '#e2465f', d: '#b2233f', ink: '#10313d', mt: 'rgba(255,255,255,.24)', pine: 'rgba(28,150,170,.9)', motif: 'river' },
  rgreen: { a: '#dcffe9', b: '#8eebb4', c: '#2fb868', d: '#1a8648', ink: '#10313d', mt: 'rgba(255,255,255,.22)', pine: 'rgba(28,150,170,.0)', motif: 'river' },
  cream: { a: '#ffffff', b: '#fffaf0', c: '#f3eee2', d: '#e6dfcf', ink: '#10313d', mt: 'rgba(0,0,0,0)', pine: 'rgba(0,0,0,0)' },
};
export const FONT = "'Lilita One', 'Arial Black', sans-serif";

// the two skins: where the pictures are, which colours, and where the parts of each picture are (the caps keep their shape; the middle stretches)
export const SNOW = { cls: 'hpui', dir: './ui/', v: 2, ext: 'webp', ink: '#24125e', main: PAL.violet, meh: PAL.violet, bad: PAL.red, good: PAL.green, white: PAL.white,
  chip: 'linear-gradient(180deg,#b57bff,#7b3fe4 55%,#5b2fd6)', chipX: 'linear-gradient(180deg,#6fe39d,#2fbf6a)', shade: 'rgba(20,8,70,.35)', glow: 'rgba(200,150,255,.7)', note: '#4b25b8',
  gap: ['#fff6b8', '#ffd84a', '#f0a81e'], panel: { t: 110, b: 112, top: 112, hx: 510, hy: 49, hw: 440, hc: PAL.white },
  score: { h: 254, L: 390, R: 290, pl: 175, pr: 44 }, ribbon: { h: 250, L: 270, R: 280, p: 104, f: 'banner' }, tab: { h: 257, L: 230, R: 230 },
  words: { 'PERFECT!': 'w-perfect', 'GREAT!': 'w-great', 'GOOD!': 'w-good', 'OOPS!': 'w-oops', 'WIPEOUT!': 'w-wipeout', 'TOO SLOW!': 'w-tooslow' } };
export const RIVER = { cls: 'rvui', dir: './ui/river/', v: 2, ext: 'webp', ink: '#10313d', main: PAL.salmon, meh: PAL.amber, bad: PAL.rred, good: PAL.rgreen, white: PAL.cream,
  chip: 'linear-gradient(180deg,#5fd0dc,#2a9bb0 55%,#1d7f95)', chipX: 'linear-gradient(180deg,#ffb48c,#f36a45)', shade: 'rgba(8,30,40,.38)', glow: 'rgba(255,170,120,.75)', note: '#1d6f84',
  gap: ['#fff1c4', '#ffc45a', '#e98a2a'], panel: { t: 112, b: 116, top: 120, hx: 512, hy: 52, hw: 320, hc: PAL.cream },
  score: { h: 253, L: 290, R: 220, pl: 255, pr: 40 }, ribbon: null, tab: { h: 261, L: 210, R: 210 },
  words: { 'IN RHYTHM!': 'w-inrhythm', 'TOO FAST!': 'w-toofast', 'TOO LATE!': 'w-toolate', 'TOO SLOW!': 'w-tooslow', 'OUT OF TIME!': 'w-outoftime', 'GO!': 'w-go' } };

const imgs = {};
export function uiImg(name, T = SNOW) { const k = T.dir + name; if (!imgs[k]) { const i = new Image(); i.decoding = 'async'; i.src = `${T.dir}${name}.${T.ext}?v=${T.v}`; imgs[k] = i; } return imgs[k]; }
export function uiReady(names, T = SNOW) { return Promise.all(names.map((n) => { const i = uiImg(n, T); return i.complete && i.naturalWidth ? null : new Promise((r) => { i.onload = i.onerror = r; }); })); }

// one word run in the skin's lettering, drawn on g at (x, baseline y), left aligned; returns its width
export function snowRun(g, text, x, y, px, pal = PAL.violet, o = {}) {
  g.save(); g.font = `400 ${px}px ${FONT}`; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const m = g.measureText(text), w = m.width, asc = m.actualBoundingBoxAscent || px * 0.74, desc = m.actualBoundingBoxDescent || px * 0.2, ol = Math.max(3, px * (o.ol ?? 0.2));
  // the outline and its drop (one dark body under the letters)
  g.lineJoin = 'round'; g.miterLimit = 2; g.strokeStyle = pal.ink; g.fillStyle = pal.ink; g.lineWidth = ol;
  if (!o.flat) { g.strokeText(text, x, y + px * 0.07); g.fillText(text, x, y + px * 0.07); }
  g.strokeText(text, x, y);
  // the letters on their own layer: gradient, the pattern inside, a gloss, the caps on top
  const pad = Math.ceil(ol), L = document.createElement('canvas'); L.width = Math.ceil(w + pad * 2); L.height = Math.ceil(asc + desc + pad * 2); const l = L.getContext('2d');
  const by = pad + asc; l.font = g.font; l.textBaseline = 'alphabetic';
  const gr = l.createLinearGradient(0, by - asc, 0, by + desc); gr.addColorStop(0, pal.a); gr.addColorStop(0.3, pal.b); gr.addColorStop(0.72, pal.c); gr.addColorStop(1, pal.d);
  l.fillStyle = gr; l.fillText(text, pad, by); l.globalCompositeOperation = 'source-atop';
  const H = asc; let s = 0; for (const ch of text) s = (s * 31 + ch.charCodeAt(0)) >>> 0; const rnd = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
  if (!o.plain && pal.motif === 'river') {
    // salmon scales: rows of small arcs, every other row offset
    const r0 = Math.max(2.5, H * 0.11); l.strokeStyle = pal.mt; l.lineWidth = Math.max(1, r0 * 0.28);
    for (let row = 0, yy = by - asc + r0; yy < by - H * 0.22; row++, yy += r0 * 0.95) for (let xx = (row % 2) * r0 - r0; xx < L.width + r0; xx += r0 * 2) { l.beginPath(); l.arc(xx, yy, r0, 0.15 * Math.PI, 0.85 * Math.PI); l.stroke(); }
    // the river across the foot: a teal wave band with a white foam crest
    const wy = by - H * 0.24, amp = Math.max(1.5, H * 0.06), wl = Math.max(8, H * 0.42), ph = (s % 13) * 0.4;
    const wave = (y0) => { l.moveTo(-2, y0); for (let xx = -2; xx <= L.width + 2; xx += 2) l.lineTo(xx, y0 + Math.sin(xx / wl * Math.PI * 2 + ph) * amp); };
    l.beginPath(); wave(wy); l.lineTo(L.width + 2, by + desc + 4); l.lineTo(-2, by + desc + 4); l.closePath(); const wg = l.createLinearGradient(0, wy, 0, by + desc); wg.addColorStop(0, pal.pine); wg.addColorStop(1, 'rgba(16,80,110,.95)'); l.fillStyle = wg; l.fill();
    l.beginPath(); wave(wy); l.strokeStyle = 'rgba(255,255,255,.95)'; l.lineWidth = Math.max(1.5, H * 0.07); l.stroke();
    l.beginPath(); wave(wy + H * 0.14); l.strokeStyle = 'rgba(255,255,255,.35)'; l.lineWidth = Math.max(1, H * 0.035); l.stroke();
  } else if (!o.plain) {
    // far mountains: pale peaks across the lower half
    l.fillStyle = pal.mt; l.beginPath(); l.moveTo(0, by + desc + 2); let mx = -H * 0.2;
    while (mx < L.width + H) { const pw = H * (0.55 + rnd() * 0.5), ph = H * (0.28 + rnd() * 0.22); l.lineTo(mx + pw / 2, by - ph); l.lineTo(mx + pw, by - H * 0.06); mx += pw * 0.8; }
    l.lineTo(L.width, by + desc + 2); l.closePath(); l.fill();
    // little pines along the foot
    l.fillStyle = pal.pine; for (let px2 = rnd() * H * 0.3; px2 < L.width; px2 += H * (0.22 + rnd() * 0.3)) { const th = H * (0.16 + rnd() * 0.14), tw = th * 0.5, b0 = by + desc * 0.2;
      l.beginPath(); l.moveTo(px2, b0 - th); l.lineTo(px2 + tw / 2, b0); l.lineTo(px2 - tw / 2, b0); l.closePath(); l.fill(); }
  }
  if (!o.plain) {
    // gloss
    const gl = l.createLinearGradient(0, by - asc, 0, by - asc * 0.45); gl.addColorStop(0, 'rgba(255,255,255,.55)'); gl.addColorStop(1, 'rgba(255,255,255,0)'); l.fillStyle = gl; l.fillRect(0, by - asc - 2, L.width, asc * 0.6);
    // the caps: a wavy white band over the tops (snow with drips; on the river a lighter, bubblier foam)
    if (!o.noSnow) { const rv = pal.motif === 'river', top = by - asc - 1, cap = Math.max(3, asc * (rv ? 0.17 : 0.24)); l.beginPath(); l.moveTo(0, top - 4); l.lineTo(L.width, top - 4);
      for (let xx = L.width; xx >= -4; xx -= cap * (rv ? 0.6 : 0.9)) { const d = cap * (0.75 + 0.45 * Math.sin(xx * 0.37 + s % 7)) + (!rv && rnd() < 0.18 ? cap * 0.9 : 0); l.lineTo(xx, top + d); }
      l.closePath(); const sg = l.createLinearGradient(0, top, 0, top + cap * 1.8); sg.addColorStop(0, '#ffffff'); sg.addColorStop(0.75, '#f7faff'); sg.addColorStop(1, rv ? '#d4f1f3' : '#d7e6ff'); l.fillStyle = sg;
      l.shadowColor = rv ? 'rgba(16,49,61,.4)' : 'rgba(60,40,160,.45)'; l.shadowBlur = Math.max(1, cap * 0.25); l.shadowOffsetY = Math.max(1, cap * 0.18); l.fill(); l.shadowColor = 'transparent';
      if (rv) { l.fillStyle = '#ffffff'; for (let xx = cap; xx < L.width; xx += cap * (2.2 + rnd() * 2)) { l.beginPath(); l.arc(xx, top - cap * 0.15, cap * (0.28 + rnd() * 0.2), 0, Math.PI * 2); l.fill(); } } } }
  g.drawImage(L, x - pad, y - asc - pad); g.restore(); return w;
}
export function snowMeasure(g, text, px) { g.save(); g.font = `400 ${px}px ${FONT}`; const w = g.measureText(text).width; g.restore(); return w; }

// a canvas with one line of the lettering, sized for CSS pixels (dpr sharp); used for DOM pop-ups, the trick name and the score
export function snowCanvas(text, px, pal = PAL.violet, o = {}) {
  const dpr = Math.min(2, devicePixelRatio || 1), c = document.createElement('canvas'), g = c.getContext('2d'); const w = snowMeasure(g, text, px), ol = px * 0.2;
  const W = Math.ceil(w + ol * 2 + 4), H = Math.ceil(px * 1.28 + ol * 2); c.width = Math.ceil(W * dpr); c.height = Math.ceil(H * dpr); c.style.width = W + 'px'; c.style.height = H + 'px';
  g.scale(dpr, dpr); snowRun(g, text, ol + 2, ol + px * 0.98, px, pal, o); return c;
}
export function setSnowText(el, text, px, pal, o) { const k = `${text}|${px}|${pal ? pal.a : ''}`; if (el._st === k) return; el._st = k; el.replaceChildren(snowCanvas(text, px, pal, o)); }

// a 9-slice draw of a ChatGPT panel picture onto a canvas (the corners keep their shape, the middle stretches)
export function slice9(g, img, x, y, w, h, ins, scale = 1) {
  if (!img || !img.naturalWidth) return false; const [t, r, b, l] = ins, W = img.naturalWidth, H = img.naturalHeight, T = t * scale, R = r * scale, B = b * scale, Lf = l * scale;
  const sx = [0, l, W - r, W], sy = [0, t, H - b, H], dx = [x, x + Lf, x + w - R, x + w], dy = [y, y + T, y + h - B, y + h];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const sw = sx[i + 1] - sx[i], sh = sy[j + 1] - sy[j], dw = dx[i + 1] - dx[i], dh = dy[j + 1] - dy[j]; if (sw > 0 && sh > 0 && dw > 0 && dh > 0) g.drawImage(img, sx[i], sy[j], sw, sh, dx[i], dy[j], dw, dh); }
  return true;
}

// the question sign on a 1024-wide canvas: the skin's panel (only its plain middle band stretches, downwards), the header in its pill or plank,
// the sentence in the lettering, the gap as a gold bar (a green chip with the word after the answer), a note under it. Sets cv's size.
export function drawSign(cv, who, q, r, T, ask = 'Tap the right word') {
  const g = cv.getContext('2d'), W = 1024, maxW = 900, P = T.panel, fill = r ? q.right : null, ok = r && r.ok;
  const toks = []; const add = (t) => { for (const part of String(t).split(/(\([^)]*\))/)) { if (!part) continue; if (/^\(.*\)$/.test(part)) toks.push({ t: part, hint: 1 }); else for (const w of part.split(/(\s+)/)) if (w && !/^\s+$/.test(w)) toks.push({ t: w }); } };
  add(q.before || ''); toks.push({ gap: 1 }); add(q.after || '');
  let fs = 84, lines = []; const hfs = (f) => Math.round(f * 0.6);
  const width = (tk, f) => tk.gap ? (fill ? snowMeasure(g, fill, f) + f * 0.6 : f * 2.6) : snowMeasure(g, tk.t, tk.hint ? hfs(f) : f);
  for (; fs >= 44; fs -= 4) { lines = [[]]; let x = 0; const sp = fs * 0.3;
    for (const tk of toks) { const w = width(tk, fs); if (x > 0 && x + sp + w > maxW) { lines.push([]); x = 0; } lines[lines.length - 1].push({ tk, w }); x += (x > 0 ? sp : 0) + w; }
    if (lines.length <= 3) break; }
  const pan = uiImg('panel', T), ph = pan.naturalHeight || 292, top = P.top, lh = fs * 1.24, noteH = 60, H = Math.max(ph, Math.round(top + lines.length * lh + noteH + 40));
  cv.width = W; cv.height = H; g.clearRect(0, 0, W, H);
  if (!(pan.naturalWidth && slice9(g, pan, 0, 0, W, H, [P.t, 0, P.b, 0]))) { g.fillStyle = '#eef6f6'; g.strokeStyle = T.ink; g.lineWidth = 14; g.beginPath(); g.roundRect(10, 40, W - 20, H - 50, 44); g.fill(); g.stroke(); }
  { const t = String(who || '').toUpperCase(); let f = 44; while (f > 24 && snowMeasure(g, t, f) > P.hw) f -= 2; snowRun(g, t, P.hx - snowMeasure(g, t, f) / 2, P.hy + f * 0.36, f, P.hc, { plain: 1, ol: 0.22 }); }
  let y = top + lh * 0.78; const sp = fs * 0.3;
  for (const ln of lines) { const tw = ln.reduce((t, it, i) => t + it.w + (i ? sp : 0), 0); let x = (W - tw) / 2;
    for (const { tk, w } of ln) {
      if (tk.gap) {
        if (fill) { g.save(); g.beginPath(); g.roundRect(x, y - fs * 0.86, w, fs * 1.08, 22); g.fillStyle = '#2fbf6a'; g.fill(); g.lineWidth = 7; g.strokeStyle = '#0f3a2a'; g.stroke(); g.restore(); snowRun(g, fill, x + fs * 0.3, y - fs * 0.04, fs, PAL.white, { plain: 1, ol: 0.18 }); }
        else { g.save(); const bh = Math.max(16, fs * 0.24), by = y - bh * 0.6; g.beginPath(); g.roundRect(x, by, w, bh, bh / 2); const gg = g.createLinearGradient(0, by, 0, by + bh); gg.addColorStop(0, T.gap[0]); gg.addColorStop(0.5, T.gap[1]); gg.addColorStop(1, T.gap[2]); g.fillStyle = gg; g.fill(); g.lineWidth = 7; g.strokeStyle = T.ink; g.stroke(); g.restore(); } }
      else if (tk.hint) snowRun(g, tk.t, x, y - fs * 0.12, hfs(fs), T.main, { plain: 1, ol: 0.16 });
      else snowRun(g, tk.t, x, y, fs, T.main);
      x += w + sp; }
    y += lh; }
  { const t = !r ? ask : ok ? 'Yes!' : `${r.timeout ? 'Too slow! ' : ''}The right word: ${q.right}`; g.save(); let f = 40; g.font = `400 ${f}px ${FONT}`; while (f > 26 && g.measureText(t).width > 900) { f -= 2; g.font = `400 ${f}px ${FONT}`; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; const ny = H - 40 - noteH / 2;
    g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = 'rgba(255,255,255,.95)'; g.strokeText(t, W / 2, ny); g.fillStyle = !r ? T.note : ok ? '#178a48' : '#c42a45'; g.fillText(t, W / 2, ny); g.restore(); }
  return { W, H };
}

// a DOM strip in the skin's picture with a FIXED height h: the two end caps keep their shape (same scale as the height), only the middle
// stretches, and only sideways (border-image with no top/bottom slice: the picture is never stretched up or down)
function strip(T, k, h, pl, pr) { const a = T[k], s = h / a.h, L = a.L * s, R = a.R * s;
  return `box-sizing:border-box;height:${h}px;min-width:${Math.ceil(L + R + 6)}px;border-style:solid;border-color:transparent;border-width:0 ${Math.round(pr * s)}px 0 ${Math.round(pl * s)}px;border-image-source:url(${T.dir}${a.f || k}.${T.ext}?v=${T.v});border-image-slice:0 ${a.R} 0 ${a.L} fill;border-image-width:0 ${R.toFixed(1)}px 0 ${L.toFixed(1)}px;border-image-outset:0;border-image-repeat:stretch;`; }
// the answer tabs: their height follows their width (so both caps always fit), and a long answer gets a smaller font
function fitTabs(T) { const L = document.getElementById('labels'); if (!L || !document.body.classList.contains('tabs')) return; const sp = [...L.querySelectorAll('.blabel:not([hidden]) span')]; if (!sp.length) return;
  const land = innerWidth > innerHeight, short = land && innerHeight < 560, w = sp[0].parentElement.getBoundingClientRect().width; if (!w) return;
  const th = Math.max(34, Math.min(short ? 50 : land ? 56 : 64, Math.floor(w * T.tab.h / (T.tab.L + T.tab.R + 10)))); L.style.setProperty('--th', th + 'px');
  for (const s of sp) { s.style.fontSize = ''; let f = parseFloat(getComputedStyle(s).fontSize) || 20, k = 0; while ((s.scrollHeight > s.clientHeight + 1 || s.scrollWidth > s.clientWidth + 1) && f > 11 && k++ < 24) { f -= 1; s.style.fontSize = f + 'px'; } } }

export const BAD = /WIPEOUT|OOPS|TOO SLOW|WEAK|LEFT|OUT OF TIME/i;
export function wordImg(t, h, T = SNOW) { const k = T.words[String(t).trim().toUpperCase()]; if (!k) return null; const i = new Image(); i.src = `${T.dir}${k}.${T.ext}?v=${T.v}`; i.alt = t; i.draggable = false; i.style.height = h + 'px'; i.style.width = 'auto'; i.style.maxWidth = 'calc(100vw - 24px)'; i.style.objectFit = 'contain'; i.style.display = 'block'; i.style.margin = '0 auto'; return i; }
let SK = null;
export function hpuiInstall(E) { skinInstall(E, SNOW); }
export function skinInstall(E, T, extraCss = '') {
  if (SK) return; SK = T; const C = `body.${T.cls}`, ink = T.ink; document.body.classList.add(T.cls);
  uiReady(['panel', 'tab', 'score', ...(T.ribbon ? [T.ribbon.f || 'ribbon'] : []), ...Object.values(T.words)], T);
  const tabW = `calc(var(--th,62px) * ${(T.tab.R / T.tab.h).toFixed(4)}) `, tabL = `calc(var(--th,62px) * ${(T.tab.L / T.tab.h).toFixed(4)})`;
  const st = document.createElement('style'); st.id = 'skinCss'; st.textContent = `
${C}.tabs .blabel span{background:none!important;box-shadow:none!important;border-radius:0!important;box-sizing:border-box!important;height:var(--th,62px)!important;min-height:0!important;border-style:solid!important;border-color:transparent!important;border-width:0 calc(var(--th,62px) * .16)!important;border-image-source:url(${T.dir}tab.${T.ext}?v=${T.v})!important;border-image-slice:0 ${T.tab.R} 0 ${T.tab.L} fill!important;border-image-width:0 ${tabW}0 ${tabL}!important;border-image-repeat:stretch!important;padding:0 2px 2px!important;overflow:hidden;line-height:1.02;text-align:center;color:#fff;-webkit-text-stroke:6px ${ink};paint-order:stroke fill;text-shadow:0 3px 0 ${ink};letter-spacing:.4px;filter:drop-shadow(0 4px 6px ${T.shade})}
${C}.tabs .blabel{align-self:flex-end}
${C}.tabs .blabel.right span{filter:hue-rotate(${T === SNOW ? -125 : -55}deg) saturate(1.15) drop-shadow(0 0 14px rgba(77,255,138,.85))!important}
${T === SNOW ? `${C} .hpClock{height:14px!important;border-radius:99px!important;background:rgba(36,18,94,.6)!important;border:3px solid #24125e;box-shadow:0 0 0 2px rgba(255,255,255,.75),0 3px 0 #24125e;overflow:hidden}
${C} .hpClock i{border-radius:99px}
@media (min-aspect-ratio:3/2) and (max-height:560px){${C} .hpClock{bottom:calc(env(safe-area-inset-bottom,0px) + 252px)!important}}` : ''}
${C} #hudMain{flex-direction:row;gap:10px;align-items:center;justify-content:center;text-shadow:none;${strip(T, 'score', 58, T.score.pl, T.score.pr)}padding:0;filter:drop-shadow(0 4px 8px ${T.shade})}
@media (max-height:560px){${C} #hudMain{${strip(T, 'score', 46, T.score.pl, T.score.pr)}}}
${C} #hudBig{display:block;line-height:0;margin-top:2px} ${C} #hudBig canvas{display:block}
${C} #hudSmall{position:absolute;left:50%;top:100%;transform:translateX(-50%);margin-top:4px;white-space:nowrap;color:#fff;font-size:12px;-webkit-text-stroke:4px ${ink};paint-order:stroke fill}
${C} #combo{background:${T.chip};border:3px solid ${ink};box-shadow:0 4px 0 ${ink},0 8px 16px ${T.shade};-webkit-text-stroke:5px ${ink};paint-order:stroke fill;top:calc(84px + var(--safe-t))}
${C} #banner{text-shadow:none;line-height:0} ${C} #banner canvas,${C} #banner img{display:block;margin:0 auto}
${C} #banner small{line-height:1.1;margin-top:.25em;color:#fff;font-size:clamp(14px,3.6vw,22px);-webkit-text-stroke:5px ${ink};paint-order:stroke fill;text-shadow:0 3px 0 ${ink}}
${C} .ptext{text-shadow:none;line-height:0} ${C} .ptext small{line-height:1.1;margin-top:4px;color:#fff;font-size:15px;-webkit-text-stroke:4px ${ink};paint-order:stroke fill}
${C} #trickCard{border:0!important;border-image:none!important;padding:0!important;filter:drop-shadow(0 6px 10px ${T.shade})}
${C} #trickCard b{line-height:0;text-shadow:none;-webkit-text-stroke:0;animation:none;display:flex!important;align-items:center;justify-content:center;width:max-content!important;max-width:calc(100vw - 16px);margin:0 auto!important;padding:0!important;${T.ribbon ? strip(T, 'ribbon', 80, T.ribbon.p, T.ribbon.p) + 'padding-top:5px!important;' : ''}}
${T.ribbon ? `@media (max-height:560px){${C} #trickCard b{${strip(T, 'ribbon', 60, T.ribbon.p, T.ribbon.p)}}}` : ''}
${C} #trickCard b.word{border-image:none!important;border-width:0!important;height:auto!important;min-width:0!important;padding:0!important}
${C} #trickCard b canvas,${C} #trickCard b img{display:block;margin:0 auto;flex:none}
${C} #trickCard.lv9 b{animation:tcShake .12s linear infinite}
${C} #trickCard i{font-family:'Lilita One',sans-serif;font-style:normal;color:#fff;background:${T.chip}!important;border:2px solid ${ink};box-shadow:0 3px 0 ${ink}!important;-webkit-text-stroke:4px ${ink};paint-order:stroke fill;margin-top:6px;rotate:0deg!important} ${C} #trickCard i.x{background:${T.chipX}!important}
html[data-fx] ${C} #banner,html[data-fx] ${C} #trickCard b,html[data-fx] ${C} .scoreFly,html[data-fx] ${C} .ptext{background:none!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;rotate:0deg!important;-webkit-text-stroke:0!important;filter:drop-shadow(0 4px 8px ${T.shade})!important}
html[data-fx] ${C} #banner,html[data-fx] ${C} .scoreFly,html[data-fx] ${C} .ptext{padding:0!important}
html[data-fx] ${C} #banner small,html[data-fx] ${C} .ptext small{display:table;margin:.35em auto 0;padding:5px 14px 6px;max-width:86vw;white-space:normal;text-align:center;border-radius:99px;background:${T.chip}!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;border:3px solid ${ink};box-shadow:0 3px 0 ${ink};color:#fff!important;-webkit-text-fill-color:#fff!important;-webkit-text-stroke:4px ${ink}!important;paint-order:stroke fill;font:400 clamp(12px,min(3.4vw,3.6vh),18px)/1.15 'Lilita One',sans-serif!important;letter-spacing:.5px;rotate:0deg}
html[data-fx] ${C} #trickCard{top:calc(env(safe-area-inset-top,0px) + 92px)!important}
@media (max-height:560px){html[data-fx] ${C} #trickCard{top:calc(env(safe-area-inset-top,0px) + 76px)!important}}
${C} .scoreFly{line-height:0;text-shadow:none;-webkit-text-stroke:0;filter:drop-shadow(0 0 12px ${T.glow})}
${extraCss}`; document.head.appendChild(st);
  // the score: the number in the lettering on the plaque
  const hud0 = E.hud; E.hud = (big, small = '') => { const b = document.getElementById('hudBig'), s = document.getElementById('hudSmall'); if (!b) return hud0(big, small); setSnowText(b, String(big), innerHeight < 560 ? 22 : 28, T.main); if (s.textContent !== small) s.textContent = small; };
  // the words over Foxino: ChatGPT lettering for the fixed words, drawn letters for the rest
  const pop0 = E.pop; E.pop = (text, at, cls = 'perfect', small = '') => { const r = pop0(text, at, cls, small); const fx = document.getElementById('fxText'), d = fx && fx.lastElementChild; if (d) { const sm = d.querySelector('small'), h = Math.max(36, Math.min(64, innerWidth * 0.1)); const w = wordImg(text, h, T) || snowCanvas(String(text), Math.round(h * 0.62), cls === 'bad' ? T.bad : T.main); d.replaceChildren(w); if (sm) d.appendChild(sm); } return r; };
  // the big call-outs (3, 2, 1, GO!, the points or the place at the finish)
  const ban0 = E.banner; E.banner = (txt, small = '', ms = 1400) => { ban0(txt, small, ms); const b = document.getElementById('banner'); if (!b || b.hidden) return; const sm = b.querySelector('small'), px = Math.round(Math.max(44, Math.min(96, innerWidth * 0.16, innerHeight * 0.16)) * (String(txt).length > 6 ? 0.7 : 1));
    const w = wordImg(txt, px * 1.1, T) || snowCanvas(String(txt), px, BAD.test(`${txt} ${small}`) ? T.bad : T.main); b.replaceChildren(w); if (sm) b.appendChild(sm); };
  // the answer tabs: fit them whenever new answers come in, and on a turn of the phone
  const go = () => requestAnimationFrame(() => fitTabs(T)); const L = document.getElementById('labels'); if (L) new MutationObserver(go).observe(L, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['class', 'hidden'] });
  new MutationObserver(go).observe(document.body, { attributes: true, attributeFilter: ['class'] }); addEventListener('resize', go);
}
// a trick name for the card: ChatGPT lettering for the fixed words (no ribbon), else the drawn letters on the ribbon (fixed height, the
// letters sized to fit inside it); chips stay under it
export function trickName(el, name, lv, oops, T = SK || SNOW, pal = null) { const n = String(name), short = innerHeight < 560;
  const wi = wordImg(n, Math.min(short ? 50 : 72, innerWidth * 0.17), T); el.classList.toggle('word', !!wi || !T.ribbon); if (wi) { el.replaceChildren(wi); return; }
  const P = pal || (oops ? T.bad : T.main), g = document.createElement('canvas').getContext('2d');
  if (!T.ribbon) { const maxW = innerWidth - 32; let px = short ? 40 : 54; while (px > 20 && snowMeasure(g, n, px) + px * 0.5 > maxW) px -= 2; el.replaceChildren(snowCanvas(n, px, P)); return; }
  const h = short ? 60 : 80, s = h / T.ribbon.h, pad = T.ribbon.p * s, maxW = Math.min(innerWidth - 16, 640) - pad * 2 - 6;
  let px = Math.round(h * (lv >= 6 ? 0.46 : 0.42)); while (px > 14 && snowMeasure(g, n, px) + px * 0.44 > maxW) px -= 1;
  el.replaceChildren(snowCanvas(n, px, P)); }
// Paddling's trick card (askfx): the word, the "N in rhythm" chip under it
export function skinTrick(c, name, streak, kind) { const b = c.querySelector('b'); if (!b || !SK) return; trickName(b, name, streak, kind === 'oops', SK, kind === 'meh' ? SK.meh : kind === 'oops' ? SK.bad : SK.main); }
export function skin() { return SK; }
