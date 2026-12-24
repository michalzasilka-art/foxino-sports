// TINY TEAM 2 · choosing a planet (Coder 3, 24 Dec 2026, after Michal played on a phone: "choosing levels is chaotic"). One planet at a time, big in the middle, the van with the two parked beside it, one PLAY.
// Left and right (big arrows, a swipe, the arrow keys, a dot below) and the van flies by itself along the one road to the next planet, in about a second. The next new planet is chosen already. Nothing else is in the picture.
//   const M = await makeMap({ E, levels, low, onPlay, onTap, onGo, snd, DAY, figs });
//     levels: [{ id, name, need, level: { sky, does } }] (does = one short line: what one does there; need = stars it asks for) · onPlay(id) only on the host · onTap(): somebody touched PLAY (= jump of this device)
//     onGo(n): the guest touched an arrow or a dot: send n to the host, who calls M.go(n) · DAY = the light (future.js) · figs = the two (else window.TT.FIG)
//   M.show({ stars: { l1: 2 }, at: 'l1', mode: 'solo' | 'split' | 'room', me: 'a' });   M.hide();
//   M.update(dt, { a: { x, jump }, b: { … } });     host, alone, one computer: x = the arrow keys, jump = PLAY.     On the guest: M.apply(state), then every frame M.update(dt, null)
//   M.state() -> small object, 15 times a second     M.near = the chosen planet (null while the van flies)     M.go(n) / M.fly('l4') = fly there
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeBlobs } from '/sports/toy/toykit.js?v=4';
import { WAY, material, LIGHT } from '/shared/future/future.js?v=1';
import { CSS as GLASS } from '/shared/future/glass.js?v=1';
import { loadPlanets } from './planets.js?v=3';
import './days.js?v=3';
import { makeJets } from '/shared/future/jets.js?v=1';
import { PAIR } from '/shared/future/heroes.js?v=1';
import { icon } from '/shared/future/icons.js?v=1';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), PI = Math.PI, sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;

// the eight planets in the order of the road. color = the round sign with the number
export const LEVELS = [
  { id: 'l1', name: 'SPACE DINER', color: 0xf0503c }, { id: 'l2', name: 'HOT & COLD', color: [0xff7426, 0x3aa4f4] }, { id: 'l3', name: 'CARGO MOON', color: 0xf2a81c }, { id: 'l4', name: 'SKY RAIL CITY', color: 0x27ae5a },
  { id: 'l5', name: 'BUBBLE OCEAN', color: 0x2a8df0 }, { id: 'l6', name: "GIANT'S WORKSHOP", color: 0xb4743a }, { id: 'l7', name: 'NEON CANYON', color: 0xc04a86 }, { id: 'l8', name: 'THE GRUMPY CLOCKWORK', color: 0x5560d8 },
];
const STEP = 34, BACK = 30, FOV = 44, PITCH = 0.15, PARKS = { tall: { x: -3.3, y: -5.8, z: 6.5, yaw: 0.62 }, wide: { x: -3.7, y: -5.7, z: 8.2, yaw: 0.7 } }, FONT = 'Fredoka, Nunito, system-ui, sans-serif';   // STEP = the way from planet to planet · BACK = so far behind stand the neighbours · PARKS = where the van stands, seen from the middle of the planet, on an upright and on a wide screen

const CSS = GLASS + `
#ttui.ttm-own { position: fixed; inset: 0; z-index: 4; pointer-events: none; }
#ttmap { position: absolute; inset: 0; overflow: hidden; font: 600 16px/1.2 ${FONT}; color: #fff; --st: env(safe-area-inset-top, 0px); --sb: env(safe-area-inset-bottom, 0px); touch-action: none; } #ttmap[hidden] { display: none; } .tt-ic { display: block; flex: none; }
body:has(#ttmap:not([hidden])) #ttStick { display: none !important; }
.ttm-swipe { position: absolute; inset: 0; pointer-events: auto; touch-action: none; }
.ttm-ar { position: absolute; left: 0; top: 0; width: 68px; height: 68px; margin: -34px 0 0 -34px; padding: 0; border: 0; border-radius: 50%; pointer-events: auto; cursor: pointer; scale: var(--z, 1); background: linear-gradient(180deg, #fff, #dfe7ff); box-shadow: 0 5px 0 #a9b6ea, 0 10px 22px rgba(20,16,80,.35); transition: opacity .2s; } .ttm-ar:active { translate: 0 4px; box-shadow: 0 1px 0 #a9b6ea, 0 4px 10px rgba(20,16,80,.35); } .ttm-ar::before { content: ''; position: absolute; left: 50%; top: 50%; width: 18px; height: 18px; border: solid #1c2350; border-width: 7px 7px 0 0; border-radius: 4px; } .ttm-ar.r::before { transform: translate(-66%, -50%) rotate(45deg); } .ttm-ar.l::before { transform: translate(-34%, -50%) rotate(-135deg); } .ttm-ar.off { opacity: 0; pointer-events: none; }
.ttm-card { position: absolute; left: 50%; bottom: calc(12px + 46px * var(--z, 1) + var(--sb)); scale: var(--z, 1); transform-origin: 50% 100%; width: min(400px, calc(100vw - 28px)); box-sizing: border-box; padding: 15px 18px 21px; translate: -50% 0; transform: translateY(26px); opacity: 0; text-align: center; transition: transform .3s cubic-bezier(.2, .8, .3, 1), opacity .2s; }
.ttm-card.on { transform: none; opacity: 1; pointer-events: auto; } .ttm-h { display: flex; align-items: center; justify-content: center; gap: 11px; } .ttm-n { font: 700 clamp(22px, 6.4vw, 28px)/1.05 ${FONT}; } .ttm-n.long { font-size: clamp(18px, 5.2vw, 23px); } .ttm-num { flex: none; width: 46px; height: 46px; border-radius: 50%; display: grid; place-items: center; color: #fff; font: 700 27px/1 ${FONT}; text-shadow: 0 1px 4px rgba(10,8,50,.6); background: radial-gradient(circle at 36% 28%, rgba(255,255,255,.55), rgba(255,255,255,0) 46%), linear-gradient(90deg, var(--c1) 50%, var(--c2) 50%); box-shadow: inset 0 -5px 10px rgba(10,8,60,.3), 0 3px 8px rgba(24,20,90,.3); }
.ttm-s { display: flex; justify-content: center; gap: 5px; margin-top: 8px; } .ttm-does { margin: 8px 0 14px; font: 600 clamp(17px, 4.9vw, 20px)/1.15 ${FONT}; }
.ttm-b { display: flex; align-items: center; justify-content: center; gap: 14px; width: 100%; height: 64px; font: 700 31px/1 ${FONT}; letter-spacing: .05em; } .ttm-b.new { animation: ttmGo 1.15s ease-in-out infinite; } @keyframes ttmGo { 50% { transform: scale(1.055); } } @media (prefers-reduced-motion: reduce) { .ttm-b.new { animation: none; } } .ttm-b.wait { font-size: 20px; letter-spacing: .02em; } .ttm-b[disabled] { filter: grayscale(.8); opacity: .75; }
.ttm-b .pip { position: relative; width: 40px; height: 40px; opacity: .4; } .ttm-b .pip.on { opacity: 1; scale: 1.14; } .ttm-b .pip.on::after { content: ''; position: absolute; right: -3px; bottom: -2px; width: 13px; height: 13px; border-radius: 50%; background: #17c86a; box-shadow: 0 0 0 2.5px #fff; }
.ttm-k { position: absolute; left: 0; right: 0; bottom: 3px; font: 600 12px/1.2 ${FONT}; color: #5b66a8; } .ttm-k:empty { display: none; }
.ttm-dots { position: absolute; left: 50%; bottom: calc(6px + var(--sb)); translate: -50% 0; scale: var(--z, 1); transform-origin: 50% 100%; display: flex; } .ttm-dots button { width: clamp(34px, 10.6vw, 44px); height: 46px; padding: 0; border: 0; background: none; pointer-events: auto; cursor: pointer; display: grid; place-items: center; } .ttm-dots i { width: 13px; height: 13px; border-radius: 9px; background: rgba(255,255,255,.62); box-shadow: 0 2px 6px rgba(20,16,80,.4); transition: width .25s, height .25s, background .25s; } .ttm-dots .done i { background: #ffd23c; } .ttm-dots .at i { width: 28px; height: 17px; background: #fff; box-shadow: 0 0 0 3px #1c2350, 0 3px 8px rgba(20,16,80,.5); } .ttm-dots .at.done i { background: #ffd23c; }
#ttmap .veil { position: absolute; inset: 0; background: #eef4ff; opacity: 0; }
@media (min-aspect-ratio: 6/5) { .ttm-card { left: auto; right: calc(var(--m, 14px) + env(safe-area-inset-right, 0px)); bottom: auto; top: 50%; width: 320px; translate: 0 -50%; scale: var(--z, 1); transform-origin: 100% 50%; padding: 13px 15px 19px; } .ttm-n { font-size: 22px; } .ttm-n.long { font-size: 18px; } .ttm-num { width: 40px; height: 40px; font-size: 23px; } .ttm-s { margin-top: 5px; } .ttm-does { margin: 5px 0 11px; font-size: 17px; } .ttm-b { height: 56px; font-size: 27px; } .ttm-k { bottom: 2px; font-size: 10px; } .ttm-dots { left: var(--c, 50%); bottom: calc(2px + var(--sb)); } .ttm-dots button { height: 40px; width: 38px; } }`;

export async function makeMap({ E, levels = [], low = E.low, onPlay = () => {}, snd = null, onTap = null, onGo = null, DAY = null, figs = null }) {
  // only planets that can be played stand on the road
  const LV = LEVELS.map((d, i) => { const o = levels.find((l) => l && l.id === d.id), L = o && (o.level || o); if (!o || !(L.sky || d.open)) return null; if (o.need == null) console.error(`map.js: ${o.id} came without need (levels.js): it opens from the start now`); return { ...d, n: i + 1, name: o.name || d.name, need: o.need || 0, does: L.does || '' }; }).filter(Boolean), N = LV.length;
  const root = new THREE.Group(); root.name = 'ttmap'; const play = (n, k, o) => { if (snd) snd.play(n, k, o); }, SP = await loadPlanets({ low });

  // ---------- the planets, the road of small lights, the van with its lines of light
  const planets = LV.map((l) => { const p = SP.planet(l.id); p.root.rotation.y = l.id === 'l1' ? 0.42 : 0; p.root.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.userData.noCast = true; } }); root.add(p.root); return p; });
  const van = SP.van(), VAN = { x: 0, y: 0, z: 0, yaw: PARKS.tall.yaw }; root.add(van.root); const lines = [0xffd2a0, 0xb8dcff].map((color) => { const l = SP.line({ width: 0.5, color, secs: 0.9, n: low ? 22 : 34 }); root.add(l.mesh); return l; }), JT = makeJets(root, { low }), TH = V(), blobs = makeBlobs(root, 1, { opacity: 0.4, color: 0x4a4f9a });
  const EACH = 9, roadM = new THREE.InstancedMesh(new THREE.SphereGeometry(0.24, low ? 7 : 10, low ? 5 : 7), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), Math.max(1, (N - 1) * EACH)); roadM.name = 'road'; roadM.frustumCulled = false; roadM.userData.noCast = true; for (let i = 0; i < roadM.count; i++) roadM.setColorAt(i, new THREE.Color(0xffffff)); root.add(roadM);

  // ---------- the page's part: two arrows, one card, eight dots
  if (!document.getElementById('ttmCss')) { const s = document.createElement('style'); s.id = 'ttmCss'; s.textContent = CSS; document.head.appendChild(s); }
  let ui = document.getElementById('ttui'); if (!ui) { ui = document.createElement('div'); ui.id = 'ttui'; ui.className = 'ttm-own'; document.body.appendChild(ui); }
  const D = document.createElement('div'); D.id = 'ttmap'; D.hidden = true; D.innerHTML = `<div class="ttm-swipe" data-own></div><button class="ttm-ar l" type="button" aria-label="Planet before"></button><button class="ttm-ar r" type="button" aria-label="Next planet"></button><div class="ttm-card ft-glass" role="dialog"><div class="ttm-h"><div class="ttm-num"></div><div class="ttm-n"></div></div><div class="ttm-s"></div><div class="ttm-does"></div><button class="ttm-b ft-btn" type="button"></button><div class="ttm-k"></div></div><div class="ttm-dots">${LV.map((l) => `<button class="ft-stop" type="button" data-id="${l.id}" aria-label="${l.n}: ${l.name.replace(/&/g, '&amp;')}"><i></i></button>`).join('')}</div><div class="veil"></div>`; ui.appendChild(D);
  const q = (s) => D.querySelector(s), card = q('.ttm-card'), veil = q('.veil'), AR = { l: q('.ttm-ar.l'), r: q('.ttm-ar.r') }, DOT = [...D.querySelectorAll('.ttm-dots button')], PB = q('.ttm-b');
  const SAVE = { stars: {}, total: 0, mode: 'solo', me: 'a' }, open = (l) => SAVE.total >= l.need;
  let T = 0, cur = 0, to = 0, fl = null, going = null, auto = null, shown = false, guest = false, tap = false, idle = 0, size = '', mine = null;   /* (mine = the guest's own arrow: it counts at once here, before the host has answered) */ const pips = { a: false, b: false }, held = { a: true, b: true }, side = { a: 1, b: 1 };
  const ask = (n) => { if (!shown || going || n < 0 || n >= N) return; auto = null; if (guest) { if (onGo) onGo(n); mine = { n, t: 0.8 }; } go(n); };
  AR.l.addEventListener('click', () => ask(to - 1)); AR.r.addEventListener('click', () => ask(to + 1)); DOT.forEach((b, i) => b.addEventListener('click', () => ask(i))); PB.addEventListener('click', () => { if (onTap) onTap(); else tap = true; });
  { const s = q('.ttm-swipe'); let id = null, x0 = 0; s.addEventListener('pointerdown', (e) => { if (id == null) { id = e.pointerId; x0 = e.clientX; } }); addEventListener('pointermove', (e) => { if (e.pointerId !== id) return; const d = e.clientX - x0; if (Math.abs(d) > 34) { id = -1; ask(to + (d < 0 ? 1 : -1)); } }); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { id = null; }); }
  function drawCard() {
    const l = LV[to], best = SAVE.stars[l.id] || 0, ok = open(l), other = SAVE.me === 'a' ? 'b' : 'a', room = SAVE.mode === 'room', c = [].concat(l.color).map((v) => '#' + v.toString(16).padStart(6, '0')), n = q('.ttm-num'); n.textContent = l.n; n.style.setProperty('--c1', c[0]); n.style.setProperty('--c2', c[1] || c[0]); q('.ttm-n').textContent = l.name; q('.ttm-n').classList.toggle('long', l.name.length > 14); q('.ttm-does').textContent = l.does;
    const s = q('.ttm-s'); s.textContent = ''; for (let i = 0; i < 3; i++) s.append(icon(i < best ? 'star' : 'starOff', 34));
    const wait = room && pips[SAVE.me] && !pips[other]; PB.textContent = ''; PB.disabled = !ok; PB.classList.toggle('new', ok && !best && !wait); PB.classList.toggle('wait', wait); const pip = (w) => { const e = document.createElement('span'); e.className = `pip ${w}${pips[w] ? ' on' : ''}`; e.append(icon(PAIR[w].icon, 40)); return e; };
    if (!ok) PB.append(icon('lock', 30), `${SAVE.total} / ${l.need}`, icon('star', 32)); else if (room) PB.append(pip('a'), wait ? `WAIT FOR ${PAIR[other].name}` : 'PLAY', pip('b')); else PB.append('PLAY');
    q('.ttm-k').textContent = ok && !matchMedia('(pointer: coarse)').matches && !document.body.classList.contains('tt-touch') ? (SAVE.mode === 'split' ? 'SPACE or ENTER' : 'SPACE') : ''; AR.l.classList.toggle('off', to <= 0); AR.r.classList.toggle('off', to >= N - 1); DOT.forEach((b, i) => { b.classList.toggle('at', i === to); b.classList.toggle('done', !!SAVE.stars[LV[i].id]); });
  }

  // ---------- flying to another planet, and PLAY
  function go(n) { n = cl(Math.round(n), 0, N - 1); if (!shown || going || n === to) return false; const far = Math.abs(n - cur); fl = { from: cur, t: 0, secs: 0.95 + 0.14 * Math.max(0, far - 1), dir: n > cur ? 1 : -1 }; to = n; pips.a = pips.b = false; idle = 0; play('key', n, { vol: 0.42 }); drawCard(); return true; }   /* (every planet has its own soft note, higher and higher along the road) */
  function press(w) { if (going) return; if (!open(LV[to])) { play('no'); return; } play('press'); if (SAVE.mode === 'room') { pips[w] = !pips[w]; drawCard(); if (!(pips.a && pips.b)) return; } start(true); }
  function start(host) { going = { l: LV[to], t: 0, host }; held.a = held.b = true; auto = null; play('go'); card.classList.remove('on'); AR.l.classList.add('off'); AR.r.classList.add('off'); }

  // the two sit in the van: their figures hang in its body, so they lean and bob with it
  const FIGS = () => figs || (window.TT && window.TT.FIG) || {}, home = {}, SEAT = { a: van.seatIn('a'), b: van.seatIn('b') }; for (const w of ['a', 'b']) { const [x, y, z] = PAIR[w].seat; SEAT[w].x += x; SEAT[w].y += y; SEAT[w].z += z; }   /* (heroes.js: a wide head sits lower) */ const aboard = (on) => { const F = FIGS(); for (const w of ['a', 'b']) { const f = F[w]; if (!f || !f.root) continue; if (on) { if (f.root.parent !== van.body) { home[w] = f.root.parent; van.body.add(f.root); } if (f.cut) f.cut(); f.visible(true); f.pose = 'sit'; } else if (f.root.parent === van.body) { (home[w] || E.scene).add(f.root); f.pose = ''; if (f.cut) f.cut(); } } };

  const M = { root, LV, van, VAN, open, go, get near() { return shown && !fl && !auto ? LV[to] : null; }, get at() { return to; }, get going() { return going; }, get trip() { return fl ? LV[to].id : null; }, fly: (id) => go(LV.findIndex((l) => l.id === id)),
    show(o = {}) {
      Object.assign(SAVE, { mode: o.mode || SAVE.mode, me: o.me || SAVE.me, stars: { ...(o.stars || {}) } }); SAVE.total = LV.reduce((s, l) => s + (SAVE.stars[l.id] || 0), 0); if (!root.parent) E.scene.add(root); if (DAY) DAY.open('galaxy'); planets.forEach((p, i) => { if (p.solve) p.solve(!!SAVE.stars[LV[i].id]); p.whole = !!p.close; });
      // he comes from a planet with stars: the van stands there for a moment and flies on to the next new one by itself
      const at = LV.findIndex((l) => l.id === o.at), fresh = (i) => i < N && open(LV[i]) && !SAVE.stars[LV[i].id]; let next = -1; for (let k = 0; k < N && next < 0; k++) { const i = (Math.max(0, at) + k) % N; if (fresh(i)) next = i; }
      const won = at >= 0 && SAVE.stars[o.at]; to = cur = at >= 0 && (won || next < 0) ? at : Math.max(0, next); auto = won && next >= 0 && next !== at ? { n: next, t: 0.8 } : null;
      fl = going = null; pips.a = pips.b = false; held.a = held.b = true; side.a = side.b = 1; idle = 0; tap = false; for (const l of lines) l.clear(); D.hidden = false; card.classList.add('on'); veil.style.opacity = 0; shown = true; aboard(true); van.S.fly = van.fly = 1; LIGHT.uCur.value = -99; drawCard(); size = ''; view(0); return M; },
    hide() { if (shown) { aboard(false); if (DAY) DAY.close(); } shown = false; D.hidden = true; card.classList.remove('on'); root.removeFromParent(); if (snd && snd.loop) snd.loop('motor', false); },
    state() { return { i: to, p: (pips.a ? 1 : 0) + (pips.b ? 2 : 0), g: going ? 1 : 0 }; },
    apply(s) { if (!s || !shown) return; if (mine && s.i === mine.n) mine = null; if (!going && s.i !== to && !mine) go(s.i); const p = !!(s.p & 1) + 2 * !!(s.p & 2); if (p !== (pips.a ? 1 : 0) + (pips.b ? 2 : 0)) { pips.a = !!(s.p & 1); pips.b = !!(s.p & 2); if (p) play('press'); drawCard(); } if (s.g && !going) start(false); },
    update(dt, input) {
      if (!shown) return; dt = Math.min(dt, 0.05); T += dt; idle += dt; guest = !input; if (mine && (mine.t -= dt) <= 0) mine = null;
      if (input) { for (const w of ['a', 'b']) { const i = input[w] || {}, x = i.x || 0, d = Math.abs(x) > 0.5 ? Math.sign(x) : 0, j = !!i.jump || (w === SAVE.me && tap); if (d && d !== side[w]) { auto = null; go(to + d); } side[w] = d; if (j && !held[w]) press(w); held[w] = j; } if (auto && (auto.t -= dt) <= 0) { const n = auto.n; auto = null; go(n); } } else auto = null; tap = false; view(dt); } };

  // ---------- one picture: where everything stands. u = how far from the chosen planet (0 = it, 1 = the next one: behind and to the side, small and pale)
  const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), st = V(), vt = V(), C = V(), L = V(), gold = new THREE.Color(WAY).lerp(new THREE.Color(0xffffff), 0.25), pale = new THREE.Color(0xc9d6ff); let F = [], Q = { d: 30, e: 0, x: 0, nx: 16 };
  const place = (u, out) => { const s = Math.abs(u), d = Math.sign(u), k = Math.min(1, s); return out.set(cur * STEP + d * (Q.nx * k + Math.max(0, s - 1) * Q.nx * 1.15), 0, -BACK * Math.pow(k, 1.3) - Math.max(0, s - 1) * 14); };
  // the free place beside or above the card: there the planet and the van stand, as big as they can. For every planet the lens is worked out from its own height: B = from .. to over its middle
  const B = planets.map((p) => { const b = new THREE.Box3().setFromObject(p.near || p.root); return { lo: Math.max(-6, b.min.y), hi: Math.min(9.5, b.max.y) }; }), S0 = Math.sin(PITCH), C0 = Math.cos(PITCH); let PARK = PARKS.tall;
  function fit() {
    const w = innerWidth, h = innerHeight, k = `${w}x${h}`; if (k === size) return; size = k; const wide = w / h >= 1.2, z = wide ? cl(Math.min(w / 3 / 320, h * 0.6 / 215), 1, 2.4) : cl(Math.min(w * 0.72 / 400, h / 800), 1, 1.7), m = wide ? Math.max(14, w * 0.03) : 0; D.style.setProperty('--z', z.toFixed(3)); D.style.setProperty('--m', `${m}px`); PARK = wide ? PARKS.wide : PARKS.tall;
    const W = wide ? w - 320 * z - m - 10 : w, top = wide ? 10 : 56, H = (wide ? h - 40 * z - 6 : h - 12 - 46 * z - (card.offsetHeight || 240) * z - 6) - top, f = h / (2 * Math.tan(FOV * PI / 360)), mid = h / 2 - (top + H / 2); D.style.setProperty('--c', `${W / 2}px`);
    // a point (y up, z to us) as the lens sees it: how high, how far
    const hi = (y, z) => y * C0 - z * S0, near = (y, z) => y * S0 + z * C0, van = [PARK.y - 1.3, PARK.z];
    F = B.map((b) => { let d = 90, e = 0; for (let a = 16, c = 90, i = 0; i < 18; i++) { d = (a + c) / 2; e = Math.min(hi(b.lo, 2) - (d - near(b.lo, 2)) * (mid - H / 2) / f, hi(...van) - (d - near(...van)) * (mid - H / 2) / f); const up = (hi(b.hi, 0) - e) / (d - near(b.hi, 0)) * f, dv = d - near(PARK.y, PARK.z), side = Math.max(6.3 / d, (3.7 - PARK.x) / dv + (w - W) / 2 / f * (d / dv - 1)) * f;   /* (the lens stands beside the planet, so what is nearer moves further to the left) */ if (up <= mid + H / 2 && side <= W / 2) c = d; else a = d; } return { d, e, x: (w / 2 - W / 2) * d / f, nx: cl((d + BACK) / f * W / 2 - 0.5, 13, 27), py: mid - (hi(0, 0) - e) / d * f }; });
    const y = h / 2 - mid + F.reduce((s, q) => s + q.py, 0) / F.length, far = Math.min(W / 2 - 42 * z, H * 0.62); for (const [b, s] of [[AR.l, -1], [AR.r, 1]]) { b.style.left = `${W / 2 + s * far}px`; b.style.top = `${wide ? top + H * 0.47 : y}px`; } }
  const lens = (c) => { const i = Math.floor(cl(c, 0, N - 1)), a = F[i], b = F[Math.min(N - 1, i + 1)], k = c - i; return { d: lerp(a.d, b.d, k), e: lerp(a.e, b.e, k), x: lerp(a.x, b.x, k), nx: lerp(a.nx, b.nx, k) }; };
  function view(dt) {
    fit(); let b = 0, k = 0; if (fl) { fl.t += dt; k = cl(fl.t / fl.secs); cur = lerp(fl.from, to, sm(k)); b = sm(k / 0.22) * (1 - sm((k - 0.62) / 0.38)); if (k >= 1) { cur = to; fl = null; } } const dir = fl ? fl.dir : 0, X = cur * STEP; Q = lens(cur);
    planets.forEach((p, i) => { const u = i - cur, s = Math.abs(u); p.root.visible = s < 1.6; if (!p.root.visible) return; place(u, p.root.position); p.root.position.y = Math.sin(T * 0.8 + i) * 0.12; p.close = p.whole || s < 0.5; p.update(dt, T); p.look(E.camera); });
    { let n = 0; for (let i = 0; i < N - 1; i++) for (let j = 0; j < EACH; j++) { const u = i + (j + 0.5) / EACH - cur, s = Math.abs(u); if (s > 1.5) continue; place(u, vt); vt.y = -7.4 - 0.5 * Math.sin((j + 0.5) / EACH * PI); vt.z += 3; roadM.setMatrixAt(n, m4.compose(vt, qt, st.setScalar(1 + 0.25 * Math.sin(T * 4 - j * 0.7)))); roadM.setColorAt(n++, SAVE.stars[LV[i].id] ? gold : pale); } roadM.count = n; roadM.instanceMatrix.needsUpdate = true; roadM.instanceColor.needsUpdate = true; }
    // the van: parked beside the planet, looking at us; on the way she turns, rises and comes a little nearer
    let g = 0; if (going) { going.t += fl ? 0 : dt; g = sm(going.t / 0.7); veil.style.opacity = sm((going.t - 0.34) / 0.3).toFixed(3); if (going.host && going.t > 0.7) { going.host = false; onPlay(going.l.id); } }
    const up = Math.sin(k * PI); VAN.x = X + PARK.x + dir * up * 2.4 + g * 3.6; VAN.y = PARK.y + up * 2.6 + g * 4; VAN.z = PARK.z + up * 1.5 - g * 2; VAN.yaw = lerp(PARK.yaw, dir * 1.35, b) + g * 1.9; van.gas = Math.max(b, g); van.steer = -dir * b * 0.5; van.glad = b; van.mood = fl || going ? 'wow' : idle > 20 ? 'sleepy' : 'happy'; van.root.position.set(VAN.x, VAN.y, VAN.z); van.root.rotation.set(0, VAN.yaw, 0); van.update(dt, T); van.root.updateMatrixWorld(true);
    { const G = FIGS(); for (const w of ['a', 'b']) { const f = G[w]; if (f && f.root && f.root.parent === van.body) { f.pose = 'sit'; f.update(dt, { pos: SEAT[w], yaw: 0, vx: 0, vz: 0, ground: true, vy: 0, carry: 0, look: null, hold: 0.7, cams: [E.camera] }); if (f.choose) f.choose(E.camera); } } }
    van.jets(JT, 1); JT.update(dt); for (const i of [0, 1]) { van.tail(i ? 1 : -1, TH); lines[i].add(TH.x, TH.y - 0.1, TH.z, dt, b); lines[i].update(dt, E.camera); } blobs.hide(0);
    // the lens looks straight at the chosen planet and is moved so that it stands in the free place
    const d = Q.d * (1 - 0.3 * g) * (1 + 0.06 * up), y0 = Q.e * C0, z0 = -Q.e * S0; L.set(X + Q.x, y0, z0); C.set(X + Q.x, y0 + d * S0, z0 + d * C0); E.cam(C, L, 30, FOV); E.snapCam(); if (E.focusAt) E.focusAt.set(X, 0, 0); E.focus = d; if (E.scene.fog) { E.scene.fog.near = d + 7; E.scene.fog.far = d + 78; }
    if (snd && snd.loop) snd.loop('motor', b > 0.02 ? 0.10 + 0.22 * b : 0); if (DAY) DAY.update(dt, null);
  }
  return M;
}
