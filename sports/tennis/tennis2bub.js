// TENNIS 2 · the three bubbles with the answers in them (Coder 3, 23 Dec 2026; Michal: "in tenis make the answers appear in the bubbles"). Each bubble is a glass ball over the net with its word
// big inside, its lane's shape as a small sign on the rim. The bubble is what he taps (or the keys 1 2 3); the three cards of the question panel are not shown in Tennis.
//   const GT = makeBubbles(E, { low, parent, FA: () => FA, pick: (k) => FA.pass(k) });
//   GT.show(words, { top, bottom })   while he reads they stand still on the SCREEN, between these two lines (pixels): the lens may follow Foxino, the words never move
//   GT.hit(k)      right: a tick; the other two go, this one floats down to the net and waits for the ball there (GT.goal(k) = where the ball has to fly through)     GT.pop() the ball is there
//   GT.right(r, k) wrong: a cross on bubble k, bubble r lights up (k = -1: no answer in time)     GT.hide()   GT.at(k) its place in the world   GT.over(x, y, r) does a circle on the screen touch one?
//   GT.lay({ top, bottom }) places them anew (the screen was turned)     GT.update(dt, T) moves, GT.place(on) puts bubbles and words together for the camera as it stands now: last thing before a picture is drawn
// One size of letters for all three words, as big as the longest one allows; two lines where that is bigger. Three round bubbles side by side; long words make them wider, and on a phone held
// upright the middle one then rises between the other two, so that all three may be wider than a third of the screen.
import * as THREE from '/penalty/lib/three.module.min.js';
import { toyMaterial } from '../toy/toykit.js?v=4';
import { COLORS, INK, shapeSVG } from '../toy/toyask.js?v=3';

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, back = (t) => { t = cl(t, 0, 1) - 1; return t * t * (2.7 * t + 1.7) + 1; };
const NAT = [[-1.8, 2.1], [0, 2.1], [1.8, 2.1]], GAP = 8, RIM = 0.055, FONT = '"Lilita One", sans-serif', SIDE = ['left', 'middle', 'right'];
const TICK = `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#3db66b" stroke="${INK}" stroke-width="5"/><path d="M13.500 25l7.500 7.500L35 17" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const CROSS = `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="#ff6b5e" stroke="${INK}" stroke-width="5"/><path d="M16 16l16 16M32 16L16 32" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>`;
const CSS = `
#ta.tap .ta-row { left: 0; right: 0; top: 0; bottom: 0; width: auto; max-width: none; margin: 0; visibility: hidden; } #ta.tap .ta-c.ta-c { position: absolute; margin: 0; pointer-events: none; transform: none; transition: none; animation: none; }
#tw { position: fixed; inset: 0; z-index: 3; pointer-events: none; -webkit-user-select: none; user-select: none; -webkit-tap-highlight-color: transparent; }
.tw-b { position: absolute; left: 0; top: 0; margin: 0; padding: 0; border: 0; background: none; border-radius: 50%; display: grid; place-items: center; pointer-events: none; will-change: transform; font: 400 24px/1 'Lilita One', Nunito, sans-serif; visibility: hidden; touch-action: manipulation; }
.tw-b.see { visibility: visible; } #tw.read .tw-b { pointer-events: auto; cursor: pointer; } #tw.read .tw-b:focus-visible { outline: 4px solid #fff; outline-offset: 3px; }
.tw-w { display: block; white-space: pre; text-align: center; letter-spacing: .01em; color: #fff; -webkit-text-stroke: .2em ${INK}; paint-order: stroke fill; } .tw-b.k1 .tw-w { color: ${INK}; -webkit-text-stroke: .2em #ffe98e; }
.tw-s, .tw-m { position: absolute; display: block; } .tw-s svg, .tw-m svg { display: block; width: 100%; height: 100%; overflow: visible; } .tw-m { opacity: 0; transform: scale(.2); transition: transform .16s cubic-bezier(.3, 1.8, .5, 1), opacity .08s; } .tw-b.yes .tw-m, .tw-b.no .tw-m { opacity: 1; transform: none; } .tw-b.yes .tw-s, .tw-b.no .tw-s { opacity: 0; }
.tw-b.no .tw-w { color: #efecf9; text-decoration: line-through; text-decoration-thickness: .13em; }`;

let mc = null; const wide = (t) => { if (!mc) mc = document.createElement('canvas').getContext('2d'); mc.font = `400 40px ${FONT}`; return mc.measureText(t).width / 40 + t.length * 0.01 + 0.08; };   // (in letter heights, with half the outline)
// every way to set a word: in one line or broken once: { t, a, b } = half its width and half its height in letter heights
const waysOf = (t) => [{ t, a: wide(t) / 2, b: 0.43 }, ...[...t.matchAll(/[ -]/g)].map((m) => m.index + 1).filter((i) => i < t.length).map((i) => { const x = t.slice(0, i).trimEnd(), y = t.slice(i); return { t: `${x}\n${y}`, a: Math.max(wide(x), wide(y)) / 2, b: 0.93 }; })];
// the places and the sizes: { fs, rx, ry, words, at: [[x, y] …] } in pixels, for a band w x h whose middle is at (0, 0)
export function layout(words, w, h, { max, min = 13, r0, stag, gap = GAP, apart = 0 }) {
  const W = words.map(waysOf), n = words.length; let last = null;
  const best = (at) => { for (let fs = max; fs >= min; fs -= 0.5) for (const q of [1, 1.12, 1.25, 1.4, 1.55, 1.7, 1.85]) {   // (q: how much wider than high)
    let ry = 0; const pick = W.map((o) => { let b = null; for (const s of o) { const r = Math.hypot(s.a * fs / q, s.b * fs); if (!b || r < b.r - 0.5) b = { r, t: s.t }; } ry = Math.max(ry, b.r); return b.t; });
    ry = Math.max(ry / (1 - RIM * 1.6) + 2, r0 / Math.sqrt(q)); const rx = ry * q, p = 2 * ry <= h && at(rx, ry); last = { fs, rx, ry, words: pick }; if (p) return { ...last, at: p }; } return null; };
  const row = best((rx) => { if (2 * n * rx + (n - 1) * gap > w) return null; const d = Math.min(Math.max(2 * rx + gap, apart), (w - 2 * rx) / 2); return [[-d, 0], [0, 0], [d, 0]]; }); if (row && row.fs >= stag) return row;
  const tri = stag ? best((rx, ry) => { if (4 * rx + gap > w) return null; const d = (w - 2 * rx) / 2, y = (2 * ry + gap) * Math.sqrt(Math.max(0, 1 - (d / (2 * rx + gap)) ** 2)); return 2 * ry + y <= h ? [[-d, y / 2], [0, -y / 2], [d, y / 2]] : null; }) : null; if (tri && (!row || tri.fs > row.fs * 1.08)) return tri; if (row) return row;
  const k = Math.min(1, (w - (n - 1) * gap) / (2 * n * last.rx), h / (2 * last.ry)), rx = last.rx * k, d = 2 * rx + gap; return { ...last, fs: last.fs * k, rx, ry: last.ry * k, at: [[-d, 0], [0, 0], [d, 0]] };   // (never yet: a word that fits nowhere gets smaller letters)
}

export function makeBubbles(E, { low = false, parent, FA = () => null, pick = () => {} } = {}) {
  { const s = document.createElement('style'); s.textContent = CSS; document.head.appendChild(s); }
  const root = document.createElement('div'); root.id = 'tw'; root.setAttribute('role', 'group'); root.setAttribute('aria-label', 'Answers'); root.innerHTML = [0, 1, 2].map((k) => `<button type="button" class="tw-b k${k}" tabindex="-1"><span class="tw-w"></span><span class="tw-s">${shapeSVG(k)}</span><span class="tw-m"></span></button>`).join(''); document.body.appendChild(root);
  const ballG = new THREE.SphereGeometry(1, low ? 18 : 28, low ? 12 : 18), ringG = new THREE.TorusGeometry(1 - RIM, RIM, low ? 5 : 8, low ? 30 : 48), dot = new THREE.SphereGeometry(1, 8, 6), white = toyMaterial('glow', { color: 0xffffff, keep: 1 }), cam = E.camera;
  const list = [0, 1, 2].map((k) => {
    const g = new THREE.Group(), glass = new THREE.Mesh(ballG, toyMaterial('glass', { color: COLORS[k], opacity: 0.88, keep: 1 })), ring = new THREE.Mesh(ringG, toyMaterial('shiny', { color: COLORS[k], keep: 1 })), hi = new THREE.Mesh(dot, white), h2 = new THREE.Mesh(dot, white);
    glass.renderOrder = 5; hi.scale.set(0.2, 0.075, 0.05); hi.position.set(0.42, 0.74, 0.5); hi.rotation.z = -0.5; h2.scale.set(0.055, 0.045, 0.03); h2.position.set(0.7, 0.5, 0.5); g.add(glass, ring, hi, h2); g.traverse((m) => { m.castShadow = m.receiveShadow = false; m.userData.noCast = true; }); g.visible = false; parent.add(g);
    const el = root.children[k]; const b = { k, m: g, glass, ring, el, w: el.children[0], s: el.children[1], mk: el.children[2], st: 'off', t: 0, px: 0, py: 0, vis: false, css: '', from: new THREE.Vector3(), goal: new THREE.Vector3(NAT[k][0], NAT[k][1], 0), sx: 1, sy: 1 };
    el.addEventListener('pointerdown', (e) => { e.stopPropagation(); tap(k); }); el.addEventListener('click', (e) => { e.stopPropagation(); if (e.detail === 0) tap(k); }); return b; });
  const grey = toyMaterial('glass', { color: 0x8f89ad, opacity: 0.88, keep: 1 }), greyR = toyMaterial('shiny', { color: 0xb9b3d6, keep: 1 }), glassOf = list.map((b) => b.glass.material), ringOf = list.map((b) => b.ring.material);
  const tap = (k) => { const f = FA(); if (GT.on && f && f.open && f.openFor() > 0.25) pick(k); };   // (a tap in the first quarter second was meant for the game)
  let L = null, words = ['', '', ''], T = 0; const ray = new THREE.Vector3(), v = new THREE.Vector3(), fw = new THREE.Vector3();
  const set = (b, st) => { b.st = st; b.t = 0; }, all = (f) => list.forEach((b) => { if (b.st !== 'off') { const s = f(b); if (s !== b.st) { b.from.copy(b.m.position); b.s0x = b.sx; b.s0y = b.sy; set(b, s); } } });
  const down = (k) => { const r = Math.tan(cam.fov / 114.59156) * cam.aspect * Math.abs(cam.position.z) * 0.6; return cl(cl(list[k].m.position.x, NAT[k][0] - 0.5, NAT[k][0] + 0.5), cam.position.x - r, cam.position.x + r); };   // (where the right one waits over the net: near its own place, and always in the picture)
  const mark = (b, yes) => { b.mk.innerHTML = yes ? TICK : CROSS; void b.mk.offsetWidth; b.el.classList.add(yes ? 'yes' : 'no'); };

  const GT = { on: false, list, armed: -1, at: (k) => list[k].m.position, goal: (k) => list[k].goal, get lay0() { return L; },
    lay({ top, bottom } = {}) {
      const W = innerWidth, H = innerHeight, up = H > W, sh = H <= 520 && !up, ts = cl(parseFloat(getComputedStyle(document.documentElement).fontSize) / 16 || 1, 1, 1.35), big = !up && !sh, css = getComputedStyle(document.documentElement), sl = parseFloat(css.getPropertyValue('--safe-l')) || 0, sr = parseFloat(css.getPropertyValue('--safe-r')) || 0;
      const h = bottom - top, w = Math.min(W - 12 - sl - sr, up ? 760 : H * 1.5), max = Math.round((up ? cl(W * 0.112, 34, 64) : sh ? 40 : cl(H * 0.082, 46, 80)) * ts); L = layout(words, w, h, { max, r0: up ? cl(W * 0.148, 42, 104) : sh ? 49 : cl(H * 0.108, 66, 116), stag: up ? Math.round(W * 0.075) : 0, gap: up ? 6 : 12, apart: up ? 0 : H * (sh ? 0.38 : 0.3) });
      const cx = W / 2 + (sl - sr) / 2, cy = (top + bottom) / 2, sg = cl(L.ry * 0.5, 22, 42), mk = cl(L.ry * 0.7, 32, 62), ang = 0.76;
      list.forEach((b, k) => { b.px = cx + L.at[k][0]; b.py = cy + L.at[k][1]; const s = b.el.style, q = (e, z, x, y) => { e.style.width = e.style.height = `${z.toFixed(1)}px`; e.style.left = `${(x - z / 2).toFixed(1)}px`; e.style.top = `${(y - z / 2).toFixed(1)}px`; };
        s.width = `${(2 * L.rx).toFixed(1)}px`; s.height = `${(2 * L.ry).toFixed(1)}px`; b.w.textContent = L.words[k]; b.w.style.fontSize = `${L.fs.toFixed(1)}px`; q(b.s, sg, L.rx * (1 - ang), L.ry * (1 - ang * 0.92)); q(b.mk, mk, L.rx, mk * 0.34); b.css = '';
        const c = document.querySelector(`#ta .ta-c.k${k}`); if (c) { c.style.left = `${(b.px - L.rx).toFixed(0)}px`; c.style.top = `${(b.py - L.ry).toFixed(0)}px`; c.style.width = `${(2 * L.rx).toFixed(0)}px`; c.style.height = `${(2 * L.ry).toFixed(0)}px`; } }); },   // (the hidden card lies on its bubble: the small balls of a right answer burst out there)
    show(q, band) { words = q ? q.words.map((x) => x.text) : ['', '', '']; GT.lay(band); GT.on = true; GT.armed = -1; root.className = 'read'; list.forEach((b) => { set(b, 'in'); b.t = -b.k * 0.05; b.goal.set(NAT[b.k][0], NAT[b.k][1], 0); b.glass.material = glassOf[b.k]; b.ring.material = ringOf[b.k]; b.el.className = `tw-b k${b.k}`; b.vis = false; b.el.setAttribute('aria-label', `${SIDE[b.k]}: ${words[b.k]}`); b.mk.innerHTML = ''; }); },
    hide() { GT.on = false; GT.armed = -1; root.className = ''; all(() => 'out'); },
    hit(k) { all((b) => (b.k === k ? 'wait' : 'out')); GT.armed = k; GT.on = false; root.className = ''; const b = list[k]; b.goal.set(down(k), Math.min(NAT[k][1], b.m.position.y), 0); mark(b, true); },
    right(r, k = -1) { all((b) => (b.k === r ? 'right' : b.k === k ? 'wrong' : 'out')); GT.on = false; GT.armed = -1; root.className = ''; mark(list[r], true); if (k >= 0 && k !== r) { const b = list[k]; mark(b, false); b.glass.material = grey; b.ring.material = greyR; } },
    pop(k = GT.armed) { GT.armed = -1; const b = list[k]; if (!b || b.st === 'off') return null; b.from.copy(b.m.position); b.s0x = b.sx; b.s0y = b.sy; set(b, 'pop'); return b.m.position; },
    under(k, o, low2) { const b = list[k]; return low2 ? o.set(down(k), NAT[k][1] - 1.45, 0) : o.copy(b.m.position).setY(b.m.position.y - b.sy - 0.6); },   // (a place for a word: under the bubble; low2 = under the place it floats down to)
    over(x, y, r) { if (GT.on && L) for (const b of list) if (((x - b.px) / (L.rx + r)) ** 2 + ((y - b.py) / (L.ry + r)) ** 2 < 1) return true; return false; },
    update(dt, t) { T = t; for (const b of list) { if (b.st === 'off') continue; b.t += dt; if ((b.st === 'out' && b.t > 0.16) || (b.st === 'pop' && b.t > 0.09)) set(b, 'off'); else if ((b.st === 'wait' && b.t > 3) || ((b.st === 'right' || b.st === 'wrong') && b.t > (b.st === 'right' ? 1.5 : 1.1))) { b.from.copy(b.m.position); b.s0x = b.sx; b.s0y = b.sy; set(b, 'out'); } } },
    // while he reads: from the screen into the world, onto the plane of the net; afterwards: from the world onto the screen
    place(words3 = true) {
      let any = false; for (const b of list) if (b.st !== 'off') any = true; else if (b.vis || b.m.visible) { b.m.visible = b.vis = false; b.el.classList.remove('see'); } if (!any) return;
      const W = innerWidth, H = innerHeight, tan = Math.tan(cam.fov / 114.59156); cam.updateMatrixWorld(); cam.getWorldDirection(fw);
      for (const b of list) { if (b.st === 'off') continue; const m = b.m, p = m.position, g = b.t; let k = 1, x, y, z = 1, ok = true;
        if (b.st === 'in' || b.st === 'right' || b.st === 'wrong') {   // (they keep their place on the screen until he has seen what was right)
          x = b.px + (b.st === 'wrong' ? 7 * Math.sin(g * 46) * Math.exp(-g * 7) : 0); y = b.py + (b.st === 'in' ? 2.2 * Math.sin(T * 1.7 + b.k * 1.9) : 0); if (b.st === 'in') k = Math.max(0.001, back(g / 0.32)); else if (b.st === 'right') k = 1 + 0.07 * Math.abs(Math.sin(g * 6)); else k = 0.94;
          ray.set(x / W * 2 - 1, 1 - y / H * 2, 0.5).unproject(cam).sub(cam.position); const d = -cam.position.z / ray.z; ok = d > 0 && ray.z < -0.001; if (ok) { p.copy(cam.position).addScaledVector(ray, d); const u = v.subVectors(p, cam.position).dot(fw) * tan * 2 / H; b.sx = L.rx * u; b.sy = L.ry * u; } z = k;
        } else {
          if (b.st === 'wait') { const u = sm(g / 0.38), q = Math.min(1, 0.62 / b.s0y); p.lerpVectors(b.from, b.goal, u); b.sx = lerp(b.s0x, b.s0x * q, u); b.sy = lerp(b.s0y, b.s0y * q, u); k = 1 + 0.12 * Math.sin(Math.min(1, g / 0.2) * Math.PI); } else k = b.st === 'out' ? 1 - sm(g / 0.16) : g < 0.08 ? 1.1 + 0.5 * sm(g / 0.07) : 0;
          v.subVectors(p, cam.position); const d = v.dot(fw); ok = d > 2; if (ok) { v.copy(p).project(cam); x = (v.x * 0.5 + 0.5) * W; y = (0.5 - v.y * 0.5) * H; z = b.sy * H / (2 * tan * d) / L.ry * k; ok = x > -200 && x < W + 200 && y > -200 && y < H + 200; } }
        m.visible = k > 0.002 && (ok || b.st === 'wait'); m.scale.set(Math.max(0.001, b.sx * k), Math.max(0.001, b.sy * k), Math.max(0.001, Math.min(b.sx, b.sy) * k)); m.quaternion.copy(cam.quaternion);
        const see = ok && words3 && z > 0.02 && b.st !== 'pop'; if (see !== b.vis) { b.vis = see; b.el.classList.toggle('see', see); } if (see) { const c = `translate(${(x - L.rx).toFixed(1)}px,${(y - L.ry).toFixed(1)}px) scale(${z.toFixed(3)})`; if (c !== b.css) b.el.style.transform = b.css = c; } } } };
  return GT;
}
