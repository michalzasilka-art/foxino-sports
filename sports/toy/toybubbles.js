// FOXINO SPORTS · toy kit: the shiny answer bubbles that hang in the world (22 Dec 2026, C2; for Penalties and Tennis; the look of Michal's posters).
// Each answer is a glass bubble with a coloured ring and a thick word plate; the plate has the same colour AND shape as the cards of the other games:
//   0 magenta triangle · 1 gold circle · 2 blue square · 3 turquoise star (the same four as in toyask.js)
//   import { makeBubbles } from '/sports/toy/toybubbles.js?v=1';
//   const B = makeBubbles(E, { n: 4, onPick: (k) => … });      // a tap on the bubble or its plate, or the keys 1 2 3 4
//   B.show([{ text, x, y, z, r }]);                            // they pop up one after the other
//   B.pick(k);                                                 // tapped: bigger, with a white ring, no verdict yet
//   B.right(k); B.wrong(k); B.burst(k); B.fade(k); B.hide();   // tick, cross, pop, quietly away, all away at once
//   B.update(rdt, camera);                                     // every frame, after the camera stands: the plates follow their bubbles, never leave the screen, never cover each other
//   B.top = 220;  B.rect(k)                                    // px: no plate above this line (the question's foot)
import * as THREE from '/penalty/lib/three.module.min.js';
import { toyMaterial } from './toykit.js?v=4';
import { COLORS, SHAPES, INK, shapeSVG as svg, fitWord } from './toyask.js?v=3';
const TICK = `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#3db66b" stroke="${INK}" stroke-width="5"/><path d="M13.5 25l7.5 7.5L35 17" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const CROSS = `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#ff6b5e" stroke="${INK}" stroke-width="5"/><path d="M16 16l16 16M32 16L16 32" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>`;
const CSS = `
#tb { position: fixed; inset: 0; z-index: 3; pointer-events: none; -webkit-user-select: none; user-select: none; }
.tb-c { position: absolute; left: 0; top: 0; margin: 0; padding: 0; border: 0; background: none; pointer-events: auto; cursor: pointer; touch-action: manipulation; -webkit-tap-highlight-color: transparent; will-change: transform; display: block; }
.tb-c[hidden] { display: none; }
.tb-p { position: relative; display: flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 74px; height: var(--ph, 42px); padding: 0 13px 3px; border-radius: 15px; background: var(--face); color: var(--txt); font: 400 25px/1.02 'Lilita One', Nunito, sans-serif; letter-spacing: .2px; white-space: pre; text-align: center;
  box-shadow: inset 0 2px 0 var(--hi), inset 0 -5px 0 var(--edge), 0 0 0 3px ${INK}, 0 7px 0 -1px rgba(34, 28, 70, .3); transform: scale(0); transition: transform .2s cubic-bezier(.3, 1.6, .5, 1), opacity .14s; }
.tb-c.on .tb-p { transform: none; }
.tb-c.k0 { --face: #e84fb5; --edge: #a92f86; --hi: #ff8fd6; --txt: #fff; } .tb-c.k1 { --face: #ffc928; --edge: #c98a12; --hi: #ffe68f; --txt: ${INK}; }
.tb-c.k2 { --face: #2f6bff; --edge: #2347b8; --hi: #7ea5ff; --txt: #fff; } .tb-c.k3 { --face: #19c9be; --edge: #0e857f; --hi: #8ff5ea; --txt: #fff; }
.tb-s { position: absolute; left: 50%; top: -17px; width: 26px; height: 26px; margin-left: -13px; } .tb-s svg, .tb-m svg { display: block; width: 100%; height: 100%; overflow: visible; }
.tb-m { position: absolute; left: 50%; top: -27px; width: 42px; height: 42px; margin-left: -21px; transform: scale(0); transition: transform .18s cubic-bezier(.3, 1.8, .5, 1); }
.tb-c.right .tb-p { transform: scale(1.12); box-shadow: inset 0 2px 0 var(--hi), inset 0 -5px 0 var(--edge), 0 0 0 4px ${INK}, 0 0 0 9px #7df0a4; } .tb-c.right .tb-m, .tb-c.wrong .tb-m { transform: none; } .tb-c.right .tb-s, .tb-c.wrong .tb-s { opacity: 0; }
.tb-c.pick .tb-p { transform: scale(1.14); box-shadow: inset 0 2px 0 var(--hi), inset 0 -5px 0 var(--edge), 0 0 0 4px ${INK}, 0 0 0 8px #fff; }
.tb-c.wrong .tb-p { background: #d9d5ea; color: #5a527f; text-decoration: line-through; text-decoration-thickness: .12em; box-shadow: inset 0 -5px 0 #a9a3c8, 0 0 0 3px ${INK}; }
.tb-c.gone { pointer-events: none; } .tb-c.gone .tb-p { transform: scale(0); opacity: 0; transition: transform .15s ease-in, opacity .15s; } .tb-c.shut { pointer-events: none; }
.tb-c:active .tb-p { filter: brightness(1.08); }
@media (min-width: 700px) and (min-height: 560px) { .tb-p { font-size: 34px; border-radius: 19px; padding: 0 20px 4px; } .tb-s { width: 34px; height: 34px; margin-left: -17px; top: -22px; } }
@media (prefers-reduced-motion: reduce) { .tb-p, .tb-m { transition: none; } }`;
let mc = null; const widthOf = (t, fs) => { if (!mc) mc = document.createElement('canvas').getContext('2d'); mc.font = `400 ${fs}px "Lilita One", sans-serif`; return mc.measureText(t).width + t.length * 0.2; };
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), back = (t) => { const c = 1.9; t -= 1; return 1 + (c + 1) * t * t * t + c * t * t; };

export function makeBubbles(E, o = {}) {
  const n = o.n || 4; if (!document.getElementById('tbCss')) { const s = document.createElement('style'); s.id = 'tbCss'; s.textContent = CSS; document.head.appendChild(s); }
  const root = document.createElement('div'); root.id = 'tb'; document.body.appendChild(root); const grp = new THREE.Group(); grp.name = 'toyBubbles'; (o.parent || E.scene).add(grp);
  const ball = new THREE.SphereGeometry(1, 28, 18), ringG = new THREE.TorusGeometry(1, 0.075, 10, 40), glint = new THREE.SphereGeometry(1, 10, 8), glintM = toyMaterial('glow', { color: 0xffffff, keep: 1 });
  let t = 0, up = false; const V = new THREE.Vector3(), W = new THREE.Vector3(), L = [];
  for (let k = 0; k < n; k++) {
    const g = new THREE.Group(), glass = new THREE.Mesh(ball, toyMaterial('glass', { color: COLORS[k], opacity: 0.3, keep: 1 })), ring = new THREE.Mesh(ringG, toyMaterial('shiny', { color: COLORS[k], keep: 1 })), hi = new THREE.Mesh(glint, glintM), hi2 = new THREE.Mesh(glint, glintM);
    hi.scale.set(0.17, 0.1, 0.05); hi.position.set(-0.5, 0.62, 0.55); hi.rotation.z = 0.7; hi2.scale.set(0.06, 0.045, 0.03); hi2.position.set(-0.7, 0.36, 0.55); for (const m of [glass, ring, hi, hi2]) { m.userData.noCast = true; m.castShadow = false; } glass.renderOrder = 5; g.add(glass, ring, hi, hi2); g.visible = false; grp.add(g);
    const b = document.createElement('button'); b.type = 'button'; b.className = `tb-c k${k}`; b.hidden = true; b.innerHTML = `<span class="tb-p"><span class="tb-w"></span><span class="tb-s">${svg(k)}</span><span class="tb-m"></span></span>`; root.appendChild(b);
    b.addEventListener('pointerdown', (e) => { e.stopPropagation(); pick(k); }); L.push({ k, g, glass, b, p: b.firstChild, w: b.querySelector('.tb-w'), m: b.querySelector('.tb-m'), s: 0, to: 0, at: 0, state: '', it: null, x: 0, y: 0, pw: 0, ph: 0 });
  }
  function pick(k) { const c = L[k]; if (!up || !c || !c.it || c.state || t < c.at + 0.12) return; if (o.onPick) o.onPick(k); }
  addEventListener('keydown', (e) => { const k = +e.key - 1; if (k >= 0 && k < n && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey) pick(k); });
  const B = { root: grp, el: root, list: L, top: 0, COLORS, SHAPES,
    show(items, gap = 0.08) { up = true; items.forEach((it, i) => { const c = L[i]; c.it = it; c.state = ''; c.at = t + i * gap; c.s = 0; c.to = 1; c.g.visible = false; c.w.textContent = it.text; c.m.innerHTML = ''; c.b.className = `tb-c k${i}`; c.b.hidden = false; c.b.setAttribute('aria-label', it.text); }); for (let i = items.length; i < n; i++) { L[i].it = null; L[i].b.hidden = true; L[i].g.visible = false; } B.fit(); },
    // one size for all words, as big as the longest allows
    fit() { const big = innerWidth >= 700 && innerHeight >= 560, side = innerHeight <= 520 && innerWidth > innerHeight, max = big ? Math.round(Math.max(40, Math.min(60, innerHeight * 0.06))) : side ? 28 : 27, min = big ? 22 : side ? 19 : 17, live = L.filter((c) => c.it); if (!live.length) return; const room = o.room ? o.room() : innerWidth * 0.43, pad = big ? 40 : 26;
      let fs = max; const wide = (f) => Math.max(...live.map((c) => widthOf(c.it.text, f))); while (fs > min && wide(fs) + pad > room) fs -= 0.5; for (const c of live) { let two = c.it.text; if (widthOf(two, fs) + pad > room && / /.test(two)) { const cuts = [...two.matchAll(/ /g)].map((m) => m.index); let bi = cuts[0], bm = 1e9; for (const i of cuts) { const m = Math.max(widthOf(two.slice(0, i), fs), widthOf(two.slice(i + 1), fs)); if (m < bm) { bm = m; bi = i; } } two = two.slice(0, bi) + '\n' + two.slice(bi + 1); }
        c.w.textContent = two; c.p.style.fontSize = fs + 'px'; c.p.style.setProperty('--ph', Math.round(fs * (two.includes('\n') ? 2.45 : 1.62)) + 'px'); c.pw = c.p.offsetWidth; c.ph = c.p.offsetHeight; } },
    // the one he has tapped: bigger, a white ring; nothing says yet whether it is right
    pick(k) { const c = L[k]; if (c && c.it) { c.b.classList.add('pick'); c.kick = 1; } },
    right(k) { mark(k, 'right', TICK); }, wrong(k) { mark(k, 'wrong', CROSS); },
    burst(k) { const c = L[k]; if (c && c.it) { c.to = 0; c.s = Math.min(c.s, 1); c.pop = 1; c.g.visible = false; } }, fade(k) { const c = L[k]; if (c && c.it) { c.to = 0; c.b.classList.add('gone'); c.state = c.state || 'gone'; } }, plateOff(k) { const c = L[k]; if (c) c.b.classList.add('gone'); },
    lock() { up = false; for (const c of L) c.b.classList.add('shut'); }, hide() { up = false; for (const c of L) { c.it = null; c.to = 0; c.g.visible = false; c.b.hidden = true; } }, get open() { return up; },
    rect(k) { return L[k].b.getBoundingClientRect(); }, pos(k, out = new THREE.Vector3()) { return out.copy(L[k].g.position); },
    update(rdt, cam = E.camera) { t += rdt; const Wd = innerWidth, H = innerHeight; for (const c of L) { if (!c.it) continue; if (t < c.at) continue; const it = c.it, r = it.r || 0.6;
        if (!c.b.classList.contains('on')) c.b.classList.add('on'); c.s += ((c.to ? 1 : 0) - c.s) * Math.min(1, rdt * (c.to ? 9 : 16)); const e = c.to ? back(cl((t - c.at) / 0.34, 0, 1)) : c.s; c.g.visible = !c.pop && e > 0.02; if (c.to) c.pop = 0;
        const bob = Math.sin(t * 1.7 + c.k * 1.9) * 0.035; c.g.position.set(it.x + Math.sin(t * 1.1 + c.k) * 0.02, it.y + bob, it.z); c.g.quaternion.copy(cam.quaternion); c.g.scale.setScalar(Math.max(0.001, r * e));
        V.copy(c.g.position).project(cam); W.copy(c.g.position).addScaledVector(cam.up, 0); W.y += r; W.project(cam); const px = (V.x * 0.5 + 0.5) * Wd, py = (0.5 - V.y * 0.5) * H, rp = Math.abs((W.y - V.y) * 0.5 * H); c.px = px; c.py = py; c.rp = rp; c.x = cl(px, c.pw / 2 + 7, Wd - c.pw / 2 - 7); c.y = Math.max(py, B.top + c.ph / 2 + 20); }
      // two plates in one row that would touch: pushed apart evenly
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const a = L[i], b = L[j]; if (!a.it || !b.it) continue; const dx = b.x - a.x, need = (a.pw + b.pw) / 2 + 8; if (Math.abs(b.y - a.y) < (a.ph + b.ph) / 2 + 16 && Math.abs(dx) < need && Math.abs(dx) > 1) { const s = (need - Math.abs(dx)) / 2 * Math.sign(dx); a.x -= s; b.x += s; } }
      for (const c of L) if (c.it && t >= c.at) c.b.style.transform = `translate(${(c.x - c.pw / 2).toFixed(1)}px, ${(c.y - c.ph / 2).toFixed(1)}px)`; },
  };
  function mark(k, cls, html) { const c = L[k]; if (!c || !c.it) return; c.state = cls; c.m.innerHTML = html; void c.b.offsetWidth; c.b.classList.add(cls); }
  addEventListener('resize', () => B.fit()); if (document.fonts) { document.fonts.ready.then(() => B.fit()); document.fonts.addEventListener && document.fonts.addEventListener('loadingdone', () => B.fit()); }
  return B;
}
