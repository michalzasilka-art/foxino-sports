// FUTURE KIT · A TASK OF THE LESSON IN A PLACE (Coder 1, 24 Dec 2026). No planet has words of its own: it asks for a shape (G.task: pick, build, match, share; lesson.js), hangs the answers at its things and shows the question on a card. How a word looks: show.js.
//   const L = giveOf(task)            the answers (pick) or the pieces (build, share) as items for show.js: { t } | { pic } | { sound }
//   G.tell(w, askHtml(task, { small: 'Take it: <b>GRAB</b>' }), { tag })      the question as a card: picture, text with the gap, translation, loudspeaker. row = i: that line of a share task. fill = the word in the gap, done = [texts]: what is built already (green), the rest as empty boxes
//   waysHtml(task)                    the answers of a pick as coloured words in a card
//   sayTo(G, who, task) / sayAsk(task)     a task for the ear is spoken (call it when the card comes, again when somebody asks)
//   showRight(task) / showRight('text')     after the right answer: the whole sentence in green for 1.5 s, and it is spoken. Nothing waits for it
//   rightIndex(task) = which one of give is right (pick)       want(task) = the pieces in the right order, as texts (build)       fits(task, i, text) = may this piece come as number i?  (never compare numbers of pieces: the same word can be there twice)
//   const TG = makeTags(G, { min: 0.03 })      LABELS in the world: they always look into the lens, stay in the picture and are never too small to be read (one for each thing)
//     const t = TG.add({ at: (v) => v.set(…) | a thing with .pos, up: 0.9 })      up = metres over that place;  k = a size of its own;  most = how wide before it takes a second line (2.4 m);  clamp: false = it may leave the picture
//     t.set(item, who)   who = 'a' | 'b' sees it, null = both       t.mark('right' | 'wrong' | 'off' | '')       t.near = true (bigger)       t.hide()   t.show()   t.look(who)       TG.clear()       TG.draw(rdt) in every picture
import * as THREE from '/penalty/lib/three.module.min.js';
import { INK, FONT, sheet } from './glass.js?v=1';
import { show } from './show.js?v=1';
import { fits as fit } from './lesson.js?v=1';
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), GAP = /_{4,}/, isAddress = (p) => /^(data:|https?:|blob:|\/|\.\/)/.test(p);
export const fits = fit, rightIndex = (q) => Math.max(0, (q.give || []).findIndex((g) => g.ok)), want = (q) => q.want || [];
export const itemOf = (q, g) => (q.as === 'pic' ? { pic: show.pic(g.pic || g.t) || null, t: show.pic(g.pic || g.t) ? '' : g.t } : q.as === 'sound' ? { sound: g.t } : { t: g.t });
export const giveOf = (q) => (q.give ? q.give.map((g) => itemOf(q, g)) : (q.parts || []).map((p) => ({ t: p.t })));

const put = sheet('tkCss', `
html body #ttui .ttc .tk { display: flex; align-items: center; justify-content: center; gap: 10px; color: ${INK}; font: 600 26px/1.18 ${FONT}; text-wrap: balance; } html body #ttui .ttc .tk.m { font-size: 21px; } html body #ttui .ttc .tk.l { font-size: 17.5px; line-height: 1.2; } html body #ttui .ttc .tk > span:not(.tk-e) { min-width: 0; overflow-wrap: anywhere; }
html body #ttui .ttc .tk u { display: inline-block; min-width: 2em; padding: 0 .3em; box-sizing: border-box; margin: 0 .1em; border: 2.5px solid #f2a900; border-radius: 9px; background: #fff; color: #9a6a00; text-decoration: none; letter-spacing: .06em; } html body #ttui .ttc .tk u.in { border-color: #18b85a; background: #d6ffe2; color: #0c4a26; letter-spacing: 0; }
.tk-e { display: inline-block; flex: none; font: 2em/1.05 "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif !important; } .tk-e.n { font: 700 1.7em/1.05 ${FONT} !important; } img.tk-e { height: 1em; width: 1em; object-fit: contain; vertical-align: middle; } html body #ttui .ttc .ways .tk-e { font-size: 1.35em !important; } html body #ttui .ttc .ways svg { width: 1.3em; height: 1.3em; vertical-align: middle; } html body #ttui .ttc .tk svg { flex: none; width: 1.7em; height: 1.7em; color: #0b8f92; }
html body #ttui .ttc .tk small, html body #ttui .ttc .tk-s { display: block; margin: 2px 0 0; font: 600 15px/1.25 ${FONT}; letter-spacing: 0; text-transform: none; color: #5b6390; }
html body #ttui .ttc .tk-row { display: flex; flex-wrap: wrap; gap: 4px; justify-content: center; margin-top: 5px; color: ${INK}; font: 600 20px/1.15 ${FONT}; } html body #ttui .ttc .tk-row.m { font-size: 16px; } html body #ttui .ttc .tk-row span { padding: 2px 9px 3px; border-radius: 9px; background: #d6ffe2; box-shadow: inset 0 0 0 2px #18b85a; color: #0c4a26; } html body #ttui .ttc .tk-row span.q { background: #fff; box-shadow: inset 0 0 0 2.5px #f2a900; color: #9a6a00; min-width: 1.5em; } html body #ttui .ttc .tk-row span.g { color: #a9afcb; }`);
const EAR = '<svg viewBox="-50 -50 100 100"><path d="M-40-15h18L2-36v72l-24-21h-18z" fill="currentColor" stroke="currentColor" stroke-width="9" stroke-linejoin="round"/><path d="M17-15a20 20 0 0 1 0 30M29-28a38 38 0 0 1 0 56" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round"/></svg>';
const picHtml = (word) => { const p = word && show.pic(word); return !p ? '' : isAddress(p) ? `<img class="tk-e" src="${esc(p)}" alt="">` : `<span class="tk-e${/^\d+$/.test(p) ? ' n' : ''}">${esc(p)}</span>`; }, size = (n) => (n > 46 ? ' l' : n > 22 ? ' m' : '');
export function askHtml(q, o = {}) {
  put(); const R = o.row != null ? q.rows[o.row] : null, a = R ? { ...R, text: R.before || R.after ? `${R.before}____${R.after}` : '' } : q.ask || {}, L = a.letters || '', fill = o.fill ? `<u class="in">${esc(o.fill)}</u>` : `<u>${L ? esc(L) : '&nbsp;'}</u>`, P = picHtml(a.pic), ear = a.sound && show.hasVoice() ? EAR : '', build = q.shape === 'build' && !R;
  // what is to be copied: "ghost" = the word is there to be seen, 2 = only for a moment
  let main = a.text || a.tr || (!P && !ear ? a.sound || (L ? '____' : a.pic) : '') || '', sub = [a.text ? a.tr : '', a.hint].filter((x) => x && x !== main).join(' · '); if (!GAP.test(main) && !build && !R && !P && !main) main = '____'; if ((R || q.shape === 'pick') && P && L && !main) main = '____';
  const t = esc(main).replace(GAP, fill), row = o.done || build ? `<div class="tk-row${(q.full || '').length > 26 ? ' m' : ''}">${(o.done || []).map((x) => `<span>${esc(x)}</span>`).join('')}${want(q).slice((o.done || []).length).map((x) => `<span class="q">${'&nbsp;'.repeat(cl(x.length, 1, 5))}</span>`).join('')}</div>` : '';
  return `<div class="tk${size(main.length)}">${ear}${P}${main || sub ? `<span>${t}${sub ? `<small>${esc(sub)}</small>` : ''}</span>` : ''}</div>${row}${o.small ? `<span class="tk-s">${o.small}</span>` : ''}`;
}
export const sayAsk = (q) => { const s = q.ask && q.ask.sound; if (s) show.say(s); };
// the same for one of the two: on two devices only his own speaks
export const sayTo = (G, who, q) => { if (G.mode !== 'room' || G.mine(who)) sayAsk(q); };
// the answers of a pick in one card, each in its colour: red, orange, blue, violet (plates, buttons or doors of the same colours stand in the room)
export const WAYS = ['#a8322a', '#a8650c', '#235f9e', '#6b3fa0'], waysHtml = (q) => `<div class="ways">${giveOf(q).map((g, j) => `<span style="background:${WAYS[j % 4]}">${g.pic ? picHtml(q.give[j].pic || q.give[j].t) || esc(q.give[j].t) : g.sound && show.hasVoice() ? EAR : esc(q.give[j].t)}</span>`).join('')}</div>`;
export function showRight(q, o = {}) { const t = typeof q === 'string' ? q : q.full || q.right; if (t) show.full(t, o); }

// ---------- the labels
export function makeTags(G, o = {}) {
  const L = [], e = new THREE.Vector3(), q0 = new THREE.Quaternion(), sc = new THREE.Vector3(), plane = new THREE.PlaneGeometry(1, 1), PX = G.E && G.E.low ? 130 : 180, T = { list: L };
  T.add = (a = {}) => {
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 64; c.height = 32; let tex = null; const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, depthTest: false, fog: false, alphaTest: 0.02 }), m = new THREE.Mesh(plane, mat);
    const t = { m, at: a.at, up: a.up ?? 0.9, k: a.k || 1, near: false, big: 0, on: false, w: 1, h: 0.5, row: 0.3, p: new THREE.Vector3(), item: null, who: null, state: '' }; m.visible = false; m.frustumCulled = false; m.renderOrder = 7; m.name = 'tag'; m.userData.noCast = m.userData.own = true;
    m.onBeforeRender = (r, s, cam) => { const E = cam.projectionMatrix.elements; e.copy(t.p).applyMatrix4(cam.matrixWorldInverse); const d = Math.max(0.5, -e.z), tall = 2 * d / E[5], wide = 2 * d / E[0], k = Math.min(cl(tall * (o.min || 0.03) / t.row, 1, 2.8), wide * (o.wide || 0.44) / t.w) * t.k * (1 + 0.14 * t.big);   /* (a letter is never smaller than 3 hundredths of the picture, no label wider than 44 of it) */
      const hx = wide / 2 - t.w * k * 0.52; if (a.clamp !== false && hx > 0 && Math.abs(e.x) < wide * 0.56) e.x = cl(e.x, -hx, hx); e.y += t.up + t.h * k / 2; q0.setFromRotationMatrix(cam.matrixWorld); e.applyMatrix4(cam.matrixWorld); m.matrixWorld.compose(e, q0, sc.set(t.w * k, t.h * k, 1)); };
    const draw = () => { const q = show.read(t.item), text = q.t, most = a.most || (text.length > 44 ? 3 : 2.4), fs = text.length > 44 ? 0.24 : text.length > 14 ? 0.3 : 0.4; g.font = `600 ${fs * PX}px ${FONT}`; const W1 = text.split(' ').filter(Boolean).map((x) => Math.max(g.measureText(x).width / PX, /__/.test(x) ? fs * 2.2 : 0)), sp = g.measureText(' ').width / PX, all = W1.reduce((n, x) => n + x + sp, -sp), cut = W1.some((x) => x > most);
      // how many lines: a word too long for the label goes on in the next line (show.js puts the hyphen)
      let rows = text ? 1 : 0, x = 0, tw = 0; const goal = all > most ? Math.max(...W1.map((v) => Math.min(v, most)), Math.min(most, all / Math.ceil(all / most) * 1.12)) : all; for (const v of W1) { if (v > goal + 0.01) { if (x) rows++; const n = Math.ceil(v * 1.12 / goal); rows += n - 1; x = v - (n - 1) * goal * 0.9; tw = goal; continue; } if (x && x + sp + v > goal + 0.01) { rows++; x = 0; } x += (x ? sp : 0) + v; tw = Math.max(tw, x); }
      const P = q.pic || (q.sound && !text) ? 0.95 : 0, beside = P && text;
      t.w = Math.max(0.62, tw + 0.36, P ? P * 0.98 : 0); t.h = beside ? P + rows * fs * 1.16 + 0.12 : P ? P * 0.92 : rows * fs * 1.2 + 0.24; const W = Math.round(t.w * PX), H = Math.round(t.h * PX); if (!tex || c.width !== W || c.height !== H) { c.width = W; c.height = H; if (tex) tex.dispose(); tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter; if (!mat.map) mat.needsUpdate = true; mat.map = tex; }
      const now = t.item, again = () => { if (t.item !== now) return; g.clearRect(0, 0, W, H); const l = show.paint(g, W, H, now, { mark: t.state, color: a.color, most: fs * PX, pad: 0.07, again, round: 0.2, ...(cut ? { least: fs * PX * 0.92 } : {}) }); g.globalCompositeOperation = 'destination-in'; g.fillStyle = '#000'; g.beginPath(); g.roundRect(0, 0, W, H, Math.min(W, H) * 0.24); g.fill(); g.globalCompositeOperation = 'source-over'; if (l) t.row = l * 2 / PX; tex.needsUpdate = true; }; again(); };
    t.set = (item, who = null) => { const i = typeof item === 'string' ? { t: item } : item, key = JSON.stringify(i); if (key !== t.key || t.state) { t.key = key; t.item = i; t.state = ''; draw(); } t.on = true; t.near = false; t.look(who); m.visible = true; return t; };
    t.mark = (s) => { if (t.state === (s || '')) return t; t.state = s || ''; draw(); return t; }; t.look = (who) => { t.who = who; G.only(who, m); }; t.hide = () => { t.on = m.visible = false; }; t.show = (on = true) => { t.on = m.visible = !!on; };
    t.item = { t: 'word' }; draw(); G.add(m); L.push(t); return t;
  };
  T.draw = (rdt) => { for (const t of L) { if (!t.on) continue; if (typeof t.at === 'function') t.at(t.p); else if (t.at) t.p.copy(t.at.pos || t.at.position || t.at); t.m.position.copy(t.p); t.big += ((t.near ? 1 : 0) - t.big) * (1 - Math.exp(-12 * rdt)); } };
  T.clear = () => { for (const t of L) t.hide(); }; return T;
}
// for a step of the teacher (teach.js): { say, pic } = the question in his one line
export function askStep(q, row) { const R = row != null ? q.rows[row] : null, a = R ? { ...R, text: R.before || R.after ? `${R.before}____${R.after}` : '' } : q.ask || {}, P = picHtml(a.pic), L = a.letters; put(); return { pic: (a.sound && show.hasVoice() ? `<span class="ico">${EAR}</span>` : '') + (P ? `<span style="font-size:22px;flex:none" class="tk-p">${P}</span>` : ''), say: (a.text || a.tr || (P ? '?' : a.sound || L || '?')).replace(GAP, L || '____') }; }
