// TINY TEAM · the van map (23 Dec 2026, Coder 3): the floor of the giant house from above. A toy van with both of them drives from mat to mat; at a sign everybody presses PLAY; when there
// are enough stars, the next road folds out: a ruler falls, a book opens, dominoes tumble, a roll of paper runs, a folding rule stretches, stones pop up, piano keys rise.
//   const M = await makeMap({ E, levels, low, onPlay, snd, onTap });
//     levels: the level files (id, name, powers), missing ones come from LEVELS below · onPlay(id) only on the host · onTap(): somebody touched the PLAY button of the card (= jump of this device)
//   M.show({ stars: { l1: 2 }, wins: { a: 1, b: 0 }, at: 'l1', mode: 'solo' | 'split' | 'room', me: 'a' });   M.hide();
//   M.update(dt, { a: { x, y, jump, power }, b: { … } });     host, alone, one computer. y up = away from the camera
//   M.state() -> small object, 15 times a second;   on the guest: M.apply(state), then every frame M.update(rdt, null)
//   M.near = the level at whose sign the van stands (or null) · M.root = everything · M.items = how the map is laid out (tests)
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeBlobs } from '/sports/toy/toykit.js?v=4';
import { material as toyMaterial } from './tone.js?v=1';
import { makeToyFx } from '/sports/toy/toyfx.js?v=5';
import { loadFoxino } from '/sports/models/fox2/fox2.js?v=2';
import { POSES } from '/penalty/foxino.js';
import { makeClay, picture } from './clay.js?v=1';
import { icon, drawIcon } from './icons.js?v=1';
import { scenery } from './mapworld.js?v=1';
import { MOODS } from '/sports/mood.js?v=4';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), PI = Math.PI, sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;
const wrap = (a) => { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; };

// ---------- the eight places: middle of the mat, its size, the stars it takes, its colours (mat, its side, its pattern)
const P2 = (a, an, b, bn) => ({ a: { id: a, name: an, icon: a }, b: { id: b, name: bn, icon: b } });
export const LEVELS = [
  { id: 'l1', name: 'BREAKFAST RUSH', icon: 'breakfast', need: 0, x: 0, z: 0, w: 34, d: 24, c: [0xffc24a, 0xe8901e, 0xfff0cc], hot: 0xff9a1f, powers: P2('rope', 'ROPE', 'spring', 'SPRING') },
  { id: 'l2', name: 'HOT AND COLD', icon: 'sink', need: 1, x: 48, z: 0, sx: -9.5, w: 32, d: 24, c: [0x3fcfc4, 0x1e8f9c, 0x8fece0], hot: 0x19c3c8, powers: P2('hot', 'HOT', 'cold', 'COLD') },
  { id: 'l3', name: 'WHERE IS IT?', icon: 'search', need: 3, x: 48, z: -42, w: 32, d: 24, c: [0xff9a3c, 0xd9602a, 0xffc070], hot: 0xff7d22, powers: P2('torch', 'TORCH', 'magnet', 'MAGNET') },
  { id: 'l4', name: 'TOY TRAIN', icon: 'train', need: 5, x: 0, z: -42, sx: 10, w: 36, d: 24, c: [0xffb04a, 0xd9702a, 0xffd48a], hot: 0xf2542c, powers: P2('switch', 'SWITCHES', 'speed', 'SPEED') },
  { id: 'l5', name: 'DUCK BOAT', icon: 'duck', need: 7, x: 0, z: -84, w: 34, d: 24, c: [0xff8fb8, 0xd9558c, 0xffc4da], hot: 0xff5f9e, powers: P2('net', 'NET', 'bubble', 'BUBBLES') },
  { id: 'l6', name: 'GLUE AND WIND', icon: 'fan', need: 9, x: 48, z: -84, sx: -9.5, w: 32, d: 24, c: [0xc8653f, 0x8a3a2a, 0xe08a5c], hot: 0xe8552c, powers: P2('glue', 'GLUE', 'wind', 'WIND') },
  { id: 'l7', name: 'PAPER PLANE', icon: 'plane', need: 12, x: 48, z: -126, w: 34, d: 24, c: [0x8fd94f, 0x3f9a4c, 0xb8ec74], hot: 0x4fbf4a, powers: P2('steer', 'LEFT, RIGHT', 'updown', 'UP, DOWN') },
  { id: 'l8', name: 'THE GRUMPY CLOCK', icon: 'clock', need: 15, x: 0, z: -126, w: 36, d: 24, c: [0x9a6cf2, 0x5b34b0, 0xc0a0ff], hot: 0x8b4fe8, powers: P2('all', 'ALL', 'all', 'ALL') },
];
export const TOTAL = LEVELS.length * 3, FLOOR = -2.2;
const ROAD = 5.4, OVER = 1.7;   // how wide a road is, how far it lies on a mat
export const LINKS = LEVELS.slice(1).map((B, i) => { const A = LEVELS[i], dx = Math.sign(B.x - A.x), dz = Math.sign(B.z - A.z), a = V(A.x + dx * (A.w / 2 - OVER), 0, A.z + dz * (A.d / 2 - OVER)), b = V(B.x - dx * (B.w / 2 - OVER), 0, B.z - dz * (B.d / 2 - OVER)); return { i: i + 1, a, b, dx, dz, L: a.distanceTo(b), yaw: Math.atan2(-dz, dx), kind: ['ruler', 'book', 'domino', 'paper', 'rule', 'stones', 'keys'][i] }; });
const box2 = (px, pz, x, z, hw, hd, r) => { const qx = Math.abs(px - x) - hw + r, qz = Math.abs(pz - z) - hd + r; return Math.min(Math.max(qx, qz), 0) + Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) - r; };

const CSS = `
#ttui { position: fixed; inset: 0; z-index: 4; pointer-events: none; font-family: 'Lilita One', Nunito, system-ui, sans-serif; color: #4a2a22; --st: env(safe-area-inset-top, 0px); --sb: env(safe-area-inset-bottom, 0px); }
#ttmap { position: absolute; inset: 0; } #ttmap[hidden] { display: none; } .tt-ic { display: block; flex: none; }
.ttm-top { position: absolute; left: 0; right: 0; top: calc(10px + var(--st)); display: flex; justify-content: space-between; padding: 0 12px; gap: 10px; }
.ttm-pill { display: flex; align-items: center; gap: 7px; height: 46px; padding: 0 16px 0 8px; border-radius: 23px; background: #fff6e4; box-shadow: 0 4px 0 #d99a55, 0 8px 18px rgba(74, 32, 20, .28); font-size: 23px; line-height: 1; white-space: nowrap; }
.ttm-pill small { font-size: 15px; color: #a5714c; } .ttm-pill.w { padding: 0 8px; } .ttm-pill.w b { min-width: 17px; text-align: center; font-weight: 400; } .ttm-pill.w i { font-style: normal; color: #d9a26a; margin: 0 -2px; } .ttm-pill.up { animation: ttmUp .5s; } @keyframes ttmUp { 40% { transform: scale(1.18); } }
.ttm-card { position: absolute; left: 50%; bottom: calc(14px + var(--sb)); width: min(430px, calc(100vw - 24px)); box-sizing: border-box; padding: 14px 16px 16px; border-radius: 26px; background: #fff6e4; box-shadow: 0 6px 0 #d99a55, 0 14px 34px rgba(74, 32, 20, .34); transform: translate(-50%, 130%); opacity: 0; transition: transform .28s cubic-bezier(.2, 1.3, .4, 1), opacity .18s; }
.ttm-card.on { transform: translate(-50%, 0); opacity: 1; pointer-events: auto; } .ttm-h { display: flex; align-items: center; gap: 10px; } .ttm-h > div { flex: 1; min-width: 0; } .ttm-n { font-size: clamp(22px, 6.4vw, 29px); line-height: 1.02; } .ttm-s { display: flex; gap: 2px; margin-top: 4px; }
.ttm-p { display: flex; gap: 8px; margin: 11px 0 12px; } .ttm-p > div { flex: 1 1 0; min-width: 0; display: flex; align-items: center; gap: 6px; padding: 6px 8px; border-radius: 16px; background: #ffe6bf; font-size: clamp(13px, 3.9vw, 17px); line-height: 1; } .ttm-p > div:last-child { background: #cdf1f0; } .ttm-p span { flex: 1; min-width: 0; }
.ttm-b { display: flex; align-items: center; justify-content: center; gap: 12px; width: 100%; height: 56px; border: 0; border-radius: 28px; background: linear-gradient(#ffb43a, #ff7d22); box-shadow: 0 5px 0 #c04f12, inset 0 3px 0 rgba(255, 255, 255, .45); color: #fff; font: 400 28px/1 'Lilita One', Nunito, sans-serif; letter-spacing: .5px; text-shadow: 0 2px 0 rgba(140, 50, 10, .55); cursor: pointer; } .ttm-b:active { transform: translateY(3px); box-shadow: 0 2px 0 #c04f12, inset 0 3px 0 rgba(255, 255, 255, .45); }
.ttm-b .pip { position: relative; width: 38px; height: 38px; opacity: .45; } .ttm-b .pip.on { opacity: 1; transform: scale(1.12); } .ttm-b .pip.on::after { content: ''; position: absolute; right: -4px; bottom: -3px; width: 15px; height: 15px; border-radius: 50%; background: #4fbf5f; box-shadow: 0 0 0 2px #fff; }
.ttm-l { display: flex; align-items: center; justify-content: center; gap: 8px; height: 52px; border-radius: 26px; background: #ecd9bd; color: #8a6048; font-size: 21px; } .ttm-card.lock .ttm-b, .ttm-card:not(.lock) .ttm-l { display: none; }
.ttm-k { margin-top: 8px; text-align: center; font: 800 13px/1.2 Nunito, sans-serif; color: #a5714c; } .ttm-k:empty { display: none; }
.ttm-msg { position: absolute; left: 50%; top: 19%; transform: translate(-50%, 0) scale(.6); opacity: 0; padding: 10px 24px 12px; border-radius: 24px; background: #fff6e4; box-shadow: 0 5px 0 #d99a55, 0 12px 30px rgba(74, 32, 20, .3); font-size: clamp(24px, 6vw, 36px); white-space: nowrap; transition: transform .25s cubic-bezier(.2, 1.4, .4, 1), opacity .2s; } .ttm-msg.on { transform: translate(-50%, 0) scale(1); opacity: 1; }
@media (min-aspect-ratio: 6/5) { .ttm-card { left: auto; right: calc(max(18px, 50vw - 620px) + env(safe-area-inset-right, 0px)); width: 380px; bottom: calc(22px + var(--sb)); transform: translate(0, 130%); } .ttm-card.on { transform: none; } }
@media (max-height: 460px) and (orientation: landscape) { .ttm-card { right: calc(12px + env(safe-area-inset-right, 0px)); bottom: calc(10px + var(--sb)); width: 300px; padding: 10px 12px 13px; } .ttm-n { font-size: 21px; } .ttm-p { margin: 7px 0 9px; } .ttm-b, .ttm-l { height: 46px; font-size: 23px; } }`;

export async function makeMap({ E, levels = [], low = E.low, onPlay = () => {}, snd = null, onTap = null }) {
  const LV = LEVELS.map((d) => { const o = levels.find((l) => l && l.id === d.id) || {}; return { ...d, name: o.name || d.name, need: o.need ?? d.need, powers: { a: { ...d.powers.a, ...((o.powers || {}).a || {}) }, b: { ...d.powers.b, ...((o.powers || {}).b || {}) } } }; });
  if (MOODS['toy-tt-map']) MOODS['toy-tt-map'].sunAz = -1.36;   // (the sun stands half left behind the lens, so signs and faces are lit)
  const root = new THREE.Group(); root.name = 'ttmap'; const play = (n, k) => { if (snd) snd.play(n, k); };
  try { await document.fonts.load("400 40px 'Lilita One'"); } catch (e) { /* the page's own font then */ }

  // ---------- the house: floors, mats, things (mapworld.js), then what moves
  const W = scenery({ LV, LINKS, FLOOR, ROAD, low }); root.add(W.root);
  const FX = makeToyFx(E, { low }), fxKids = E.scene.children.slice(-1);

  // ---------- the signs: a board with the level's picture and name, three stars on top, a ring on the mat
  const STAR = (() => { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = PI / 2 + i * PI / 5, r = i % 2 ? 0.44 : 0.92; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const g = new THREE.ExtrudeGeometry(s, { depth: 0.18, bevelEnabled: true, bevelThickness: 0.16, bevelSize: 0.14, bevelSegments: 1, curveSegments: 1 }); g.translate(0, 0, -0.09); g.deleteAttribute('uv'); return g; })();
  const stars = new THREE.InstancedMesh(STAR, toyMaterial('shiny', { keep: 1 }), LV.length * 3); stars.name = 'signStars'; stars.castShadow = !low; root.add(stars);
  const signs = LV.map((l, i) => {
    const g = new THREE.Group(), C = makeClay(); g.position.set(l.x + (l.sx ?? 0), 0, l.z - l.d / 2 + 1.5); g.userData.i = i;
    for (const s of [-1, 1]) C.cyl({ x: s * 2.6, y: 0, z: -0.3, r: 0.34, r2: 0.28, h: 3.4, n: 10, color: 0x9a5a34 });
    C.in({ y: 2.1, pitch: -0.26 }, () => { C.box({ w: 8.6, h: 5.1, d: 0.6, r: 0.3, seg: 2, color: l.hot }); C.box({ y: 0.32, z: 0.14, w: 8, h: 4.46, d: 0.5, r: 0.2, color: 0xfff6e4 }); });
    const m = C.mesh({ name: 'sign_' + l.id }); g.add(m); const cv = document.createElement('canvas'); cv.width = 512; cv.height = 288; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    const face = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 4.275), toyMaterial('plastic', { map: t, own: true, keep: 1, cap: 0.04, rim: 0 })); face.rotation.x = -0.26; face.position.set(0, 2.1 + 2.56 * Math.cos(0.26) + 0.42 * Math.sin(0.26), 0.42 * Math.cos(0.26) - 2.56 * Math.sin(0.26)); face.userData.noCast = true; g.add(face); root.add(g);
    return { l, g, cv, t, face, key: '' }; });
  const drawSign = (s, open) => { const key = open ? 'open' : 'lock' + SAVE.total; if (s.key === key) return; s.key = key; const g = s.cv.getContext('2d'), w = 512; g.fillStyle = '#fff6e4'; g.fillRect(0, 0, w, 288); g.globalAlpha = open ? 1 : 0.35; drawIcon(g, s.l.icon, w / 2, 104, 176); g.globalAlpha = 1; g.fillStyle = open ? '#4a2a22' : '#a08672'; g.textAlign = 'center'; g.textBaseline = 'middle'; let px = 58; do { g.font = `400 ${px}px 'Lilita One', Nunito, sans-serif`; px -= 2; } while (g.measureText(s.l.name).width > 474); g.fillText(s.l.name, w / 2, 246);
    if (!open) { drawIcon(g, 'lock', w / 2, 100, 116); g.font = "400 58px 'Lilita One', Nunito, sans-serif"; g.textAlign = 'left'; g.fillStyle = '#4a2a22'; g.fillText(String(s.l.need), 366, 62); drawIcon(g, 'star', 444, 58, 58); } s.t.needsUpdate = true; };
  const ringGeo = new THREE.RingGeometry(3.1, 3.55, 44); ringGeo.rotateX(-PI / 2); const rings = new THREE.InstancedMesh(ringGeo, toyMaterial('glow', { keep: 1 }), LV.length); rings.userData.noCast = true; root.add(rings); const pad = (l) => ({ x: l.x + (l.sx || 0) * 0.72, z: l.z + 1.6 });

  // the board of the little contests, on the first mat
  const contest = (() => { const g = new THREE.Group(), C = makeClay(); g.position.set(-12.6, 0, -8.4); g.rotation.y = 0.28; for (const s of [-1, 1]) C.cyl({ x: s * 1.7, z: -0.3, r: 0.22, h: 2.4, n: 8, color: 0x9a5a34 }); C.in({ y: 1.5, pitch: -0.26 }, () => { C.box({ w: 6, h: 3.6, d: 0.5, r: 0.25, color: 0x7a3f22 }); }); g.add(C.mesh({ name: 'contest' }));
    const cv = document.createElement('canvas'); cv.width = 320; cv.height = 184; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const f = new THREE.Mesh(new THREE.PlaneGeometry(5.3, 3.05), toyMaterial('plastic', { map: t, own: true, keep: 1, cap: 0.03, rim: 0 })); f.rotation.x = -0.26; f.position.set(0, 1.5 + 1.8 * Math.cos(0.26) + 0.28 * Math.sin(0.26), 0.28 * Math.cos(0.26) - 1.8 * Math.sin(0.26)); f.userData.noCast = true; g.add(f); root.add(g);
    return { draw(a, b) { const c = cv.getContext('2d'); c.fillStyle = '#2f5a4a'; c.fillRect(0, 0, 320, 184); drawIcon(c, 'fox', 82, 62, 92); drawIcon(c, 'rob', 238, 62, 92); c.fillStyle = '#fff6e4'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = "400 60px 'Lilita One', Nunito, sans-serif"; c.fillText(String(a), 82, 148); c.fillText(String(b), 238, 148); drawIcon(c, 'bell', 160, 92, 50); t.needsUpdate = true; } }; })();

  // ---------- the van: a wind-up toy bus with two round hatches in the roof; +z is its front
  const van = new THREE.Group(), body = new THREE.Group(), wheels = [], VAN = { x: 0, z: 0, y: 0, vy: 0, yaw: 0, v: 0, st: 0, roll: 0, pitch: 0, hop: 0, squash: 0 }; van.name = 'van'; van.add(body); root.add(van);
  { const C = makeClay();
    C.box({ y: 0.42, w: 2.3, h: 0.5, d: 4.3, r: 0.18, color: 0x5a3226 }); C.box({ y: 0.56, w: 2.5, h: 1.05, d: 4.4, r: 0.34, seg: 2, color: 0xff7d22 }); C.box({ y: 1.36, z: -0.2, w: 2.34, h: 1.06, d: 3.72, r: 0.36, seg: 2, color: 0xfff1d8 }); C.box({ y: 1.22, w: 2.56, h: 0.2, d: 4.3, r: 0.09, color: 0xfff1d8 });
    for (const z of [2.18, -2.18]) C.box({ y: 0.56, z, w: 2.36, h: 0.3, d: 0.24, r: 0.12, color: 0xfff1d8 }); for (const s of [-1, 1]) { C.ball({ x: s * 0.8, y: 0.86, z: 2.12, r: 0.23, sz: 0.5, n: 10, color: 0xfff3b0, grad: 0 }); C.ball({ x: s * 0.92, y: 0.94, z: -2.2, r: 0.16, sz: 0.5, n: 8, color: 0xe8352c, grad: 0 }); C.box({ x: s * 1.36, y: 1.5, z: 1.35, w: 0.24, h: 0.36, d: 0.14, r: 0.06, color: 0xff7d22 });
      for (const z of [0.72, -0.3, -1.32]) C.box({ x: s * 1.13, y: 1.52, z, w: 0.14, h: 0.6, d: 0.84, r: 0.06, color: 0x3a3a78, grad: 0.6 }); for (const z of [1.32, -1.32]) C.box({ x: s * 1.18, y: 0.62, z, w: 0.22, h: 0.62, d: 1.24, r: 0.1, color: 0xd9541a }); }
    C.in({ y: 1.5, z: 1.62, pitch: -0.16 }, () => C.box({ w: 1.86, h: 0.66, d: 0.14, r: 0.06, color: 0x3a3a78, grad: 0.6 })); C.box({ y: 1.54, z: -2.04, w: 1.7, h: 0.56, d: 0.12, r: 0.05, color: 0x3a3a78, grad: 0.6 });
    for (const s of [-1, 1]) { C.add(new THREE.TorusGeometry(0.55, 0.09, 6, 20).rotateX(PI / 2), { x: s * 0.6, y: 2.42, z: -0.1, color: 0xff7d22 }); C.spot({ x: s * 0.6, y: 2.425, z: -0.1, r: 0.52, n: 16, color: 0x4a2a3a }); }
    C.box({ y: 2.4, z: -1.55, w: 1.5, h: 0.12, d: 0.7, r: 0.05, color: 0x9a5a34 }); C.in({ x: 0.7, y: 2.6, z: -1.55, roll: PI / 2 }, () => { C.cyl({ r: 0.13, h: 1.35, n: 6, color: 0xffc21c }); C.cyl({ y: -0.16, r: 0.02, r2: 0.13, h: 0.17, n: 6, color: 0xffe3b8 }); C.cyl({ y: 1.33, r: 0.13, h: 0.18, n: 6, color: 0xff7aa8 }); });
    body.add(C.mesh({ name: 'vanBody' }));
    C.cyl({ r: 0.52, h: 0.4, n: 16, b: 0.12, color: 0x3a2636 }); C.cyl({ y: 0.36, r: 0.27, h: 0.09, n: 12, color: 0xffe3a8 }); C.box({ y: 0.42, w: 0.12, h: 0.06, d: 0.44, r: 0.02, color: 0xff7d22 }); C.cyl({ y: -0.04, r: 0.27, h: 0.09, n: 12, color: 0xffe3a8 }); const wg = C.geo(), wm = toyMaterial('plastic', { vertexColors: true });
    for (const [x, z] of [[1, 1.32], [-1, 1.32], [1, -1.32], [-1, -1.32]]) { const a = new THREE.Group(), m = new THREE.Mesh(wg, wm); a.position.set(x * 1.02, 0.52, z); m.rotation.z = -x * PI / 2; m.castShadow = true; const s = new THREE.Group(); s.add(m); a.add(s); van.add(a); wheels.push({ a, s, front: z > 0 }); } }
  const key = new THREE.Group(); { const C = makeClay(); C.in({ pitch: -PI / 2 }, () => { C.cyl({ r: 0.09, h: 0.5, n: 8, color: 0xffc21c }); for (const s of [-1, 1]) C.add(new THREE.TorusGeometry(0.24, 0.085, 6, 16), { x: s * 0.24, y: 0.62, color: 0xffc21c }); }); const m = C.mesh({ kind: 'shiny', name: 'key' }); key.add(m); key.position.set(0, 1.12, -2.2); body.add(key); }

  // the two in the hatches
  const FOXY = 1.22, ROBY = 1.18, fox = await loadFoxino({ THREE, toyMaterial, low: true, sport: 'ball' }); fox.root.scale.setScalar(1.85); fox.root.position.set(0.6, FOXY, -0.1); body.add(fox.root); fox.root.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = false; o.userData.noCast = true; } });
  const rob = new THREE.Group(); let robMix = null; const robN = {}; { const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/sports/models/rob2/rob.glb?v=2'), KD = { M_ToyShiny: 'shiny', M_ToyMetal: 'metal', M_Toy: 'plastic', M_ToyCloth: 'cloth', M_ToyGlow: 'glow' }; g.scene.traverse((o) => { if (o.name) robN[o.name] = o; }); g.scene.traverse((o) => { if (!o.isMesh) return; let n = ''; for (let p = o; p; p = p.parent) if (/^(Body|Screen|Hatch|Heart|Face)/.test(p.name)) { n = p.name; break; } o.material = toyMaterial(KD[o.material.name] || 'plastic', { vertexColors: true, keep: 1 }); o.frustumCulled = false; o.visible = /^Face/.test(n) ? n.startsWith('Face_happy') : /_LOD1/.test(n); o.castShadow = false; o.userData.noCast = true; });
    rob.add(g.scene); rob.scale.setScalar(1.36); rob.position.set(-0.6, ROBY, -0.1); body.add(rob); robMix = new THREE.AnimationMixer(g.scene); const c = g.animations.find((a) => a.name === 'idle'); if (c) robMix.clipAction(c).play(); }

  // ---------- small things to push about: balls and blocks (only for fun, every device for itself)
  const TOYS = W.toys.map((o) => { root.add(o.mesh); return { ...o, vx: 0, vz: 0, x0: o.x, z0: o.z, y: 0, vy: 0, spin: V(1, 0, 0) }; });
  const blobs = makeBlobs(root, 4 + TOYS.length, { opacity: 0.36 });

  // ---------- the page's part: stars, contest wins, the card of a level
  if (!document.getElementById('ttmCss')) { const s = document.createElement('style'); s.id = 'ttmCss'; s.textContent = CSS; document.head.appendChild(s); }
  let ui = document.getElementById('ttui'); if (!ui) { ui = document.createElement('div'); ui.id = 'ttui'; document.body.appendChild(ui); }
  const D = document.createElement('div'); D.id = 'ttmap'; D.hidden = true; D.innerHTML = '<div class="ttm-top"><div class="ttm-pill s"></div><div class="ttm-pill w"></div></div><div class="ttm-msg"></div><div class="ttm-card" role="dialog"><div class="ttm-h"><div><div class="ttm-n"></div><div class="ttm-s"></div></div></div><div class="ttm-p"></div><button class="ttm-b" type="button"></button><div class="ttm-l"></div><div class="ttm-k"></div></div>'; ui.appendChild(D);
  const q = (s) => D.querySelector(s), card = q('.ttm-card'); let cardId = '', tap = false;
  q('.ttm-b').addEventListener('click', () => { if (onTap) onTap(); else tap = true; });
  const SAVE = { stars: {}, wins: { a: 0, b: 0 }, total: 0, mode: 'solo', me: 'a' };
  const drawTop = () => { const s = q('.ttm-pill.s'); s.textContent = ''; s.append(icon('star', 32), String(SAVE.total)); const t = document.createElement('small'); t.textContent = `/ ${TOTAL}`; s.append(t); const w = q('.ttm-pill.w'), a = document.createElement('b'), b = document.createElement('b'), i = document.createElement('i'); w.textContent = ''; a.textContent = SAVE.wins.a || 0; b.textContent = SAVE.wins.b || 0; i.textContent = ':'; w.append(icon('fox', 32), a, i, b, icon('rob', 32)); };
  const drawCard = (l) => { const id = l ? `${l.id}|${open(l)}` : ''; if (id === cardId) return; cardId = id; card.classList.toggle('on', !!l); if (!l) return; const ok = open(l), best = SAVE.stars[l.id] || 0; card.classList.toggle('lock', !ok); q('.ttm-n').textContent = l.name; const h = q('.ttm-h'); const old = h.querySelector('.tt-ic'); if (old && old.parentNode === h) old.remove(); h.prepend(icon(l.icon, 58)); const s = q('.ttm-s'); s.textContent = ''; for (let i = 0; i < 3; i++) s.append(icon(i < best ? 'star' : 'starOff', 24));
    const p = q('.ttm-p'); p.textContent = ''; for (const w of ['a', 'b']) { const d = document.createElement('div'), n = document.createElement('span'); n.textContent = l.powers[w].name; d.append(icon(w === 'a' ? 'fox' : 'rob', 34), n, icon(l.powers[w].icon, 34)); p.append(d); }
    const b = q('.ttm-b'); b.textContent = ''; const A = document.createElement('span'), B = document.createElement('span'); A.className = 'pip a'; B.className = 'pip b'; A.append(icon('fox', 38)); B.append(icon('rob', 38)); if (SAVE.mode === 'solo') b.append('PLAY'); else b.append(A, 'PLAY', B); const L = q('.ttm-l'); L.textContent = ''; L.append(icon('lock', 28), `${SAVE.total} / ${l.need}`, icon('star', 28));
    q('.ttm-k').textContent = ok && SAVE.mode === 'split' ? 'Left: SPACE · Right: ENTER' : ok && !matchMedia('(pointer: coarse)').matches ? 'SPACE' : ''; };
  let msgT = 0; const say = (t, s = 2) => { const m = q('.ttm-msg'); m.textContent = t; m.classList.add('on'); msgT = s; };

  // ---------- where the van can be: the mats that are open and the roads that lie
  const R = 1.45, road = LINKS.map(() => 0), pips = { a: false, b: false }; let near = null, T = 0, driver = 'a', held = { a: false, b: false }, was = { a: {}, b: {} }, shown = false, fold = null, target = null, horn = 0, still = 0;
  const open = (l) => SAVE.total >= l.need && LV.slice(0, LV.indexOf(l) + 1).every((x) => SAVE.total >= x.need);
  const dist = (x, z) => { let d = 1e9; LV.forEach((l, i) => { if (!i || road[i - 1] >= 1) d = Math.min(d, box2(x, z, l.x, l.z, l.w / 2, l.d / 2, 2.4)); }); LINKS.forEach((k, i) => { if (road[i] < 1) return; const hx = k.dx ? k.L / 2 + 2 : ROAD / 2 + 0.25, hz = k.dz ? k.L / 2 + 2 : ROAD / 2 + 0.25; d = Math.min(d, box2(x, z, (k.a.x + k.b.x) / 2, (k.a.z + k.b.z) / 2, hx, hz, 0.4)); }); return d; };
  const keepIn = (o, r) => { let hit = 0; for (let n = 0; n < 4; n++) { const d = dist(o.x, o.z); if (d <= -r) break; const e = 0.05, gx = dist(o.x + e, o.z) - dist(o.x - e, o.z), gz = dist(o.x, o.z + e) - dist(o.x, o.z - e), l = Math.hypot(gx, gz) || 1; o.x -= gx / l * (d + r) * 1.02; o.z -= gz / l * (d + r) * 1.02; hit = 1; o.nx = -gx / l; o.nz = -gz / l; } for (const c of W.solid) { const dx = o.x - c.x, dz = o.z - c.z, l = Math.hypot(dx, dz), m = r * 0.86 + c.r; if (l < m && l > 1e-4) { o.x += dx / l * (m - l); o.z += dz / l * (m - l); o.nx = dx / l; o.nz = dz / l; hit = 1; } } return hit; };
  const heightAt = (x, z) => { for (let i = 0; i < LINKS.length; i++) { if (road[i] < 1) continue; const k = LINKS[i], u = k.dx ? (x - k.a.x) * k.dx : (z - k.a.z) * k.dz, s = k.dx ? Math.abs(z - k.a.z) : Math.abs(x - k.a.x); if (s < ROAD / 2 + 0.4 && u > -1.2 && u < k.L + 1.2) return W.roads[i].top * sm(Math.min((u + 1.2) / 1.6, (k.L + 1.2 - u) / 1.6)); } return 0; };

  const mt = new THREE.Matrix4(), qt = new THREE.Quaternion(), et = new THREE.Euler(), vt = V(), st = V(), col = new THREE.Color(), camP = V(), camL = V(), lookAhead = V();
  const setStars = () => { LV.forEach((l, i) => { const n = SAVE.stars[l.id] || 0, s = signs[i].g.position; for (let k = 0; k < 3; k++) { const up = k < n; qt.setFromEuler(et.set(-0.26, 0, (1 - k) * 0.16)); mt.compose(vt.set(s.x + (k - 1) * 2.05, 7.7 + (k === 1 ? 0.45 : 0), s.z - 1.5), qt, st.setScalar(up ? 1.06 : 0.8)); stars.setMatrixAt(i * 3 + k, mt); stars.setColorAt(i * 3 + k, col.set(up ? 0xffc21c : 0xc9a27e)); } drawSign(signs[i], open(l)); }); stars.instanceMatrix.needsUpdate = true; stars.instanceColor.needsUpdate = true; stars.computeBoundingSphere(); };
  const setRings = () => { LV.forEach((l, i) => { const p = pad(l), on = near === l, ok = open(l), k = on ? 1.06 + Math.sin(T * 7) * 0.03 : ok ? 1 + Math.sin(T * 2.4 + i) * 0.025 : 0.9; mt.compose(vt.set(p.x, 0.1, p.z), qt.identity(), st.set(k, 1, k)); rings.setMatrixAt(i, mt); rings.setColorAt(i, col.set(ok ? (on ? 0xffe27a : l.hot) : 0xb09a86)); }); rings.instanceMatrix.needsUpdate = true; rings.instanceColor.needsUpdate = true; };
  setRings(); rings.computeBoundingSphere(); rings.frustumCulled = false; stars.frustumCulled = false;

  const place = (l) => { const p = pad(l); Object.assign(VAN, { x: p.x, z: p.z + 1, v: 0, yaw: 0.42, y: 0, vy: 0, st: 0 }); };
  const M = { root, LV, LINKS, VAN, get near() { return near; }, get folding() { return !!fold; },
    show(o = {}) {
      Object.assign(SAVE, { mode: o.mode || SAVE.mode, me: o.me || SAVE.me, stars: { ...(o.stars || {}) }, wins: { a: 0, b: 0, ...(o.wins || {}) } }); SAVE.total = LV.reduce((s, l) => s + (SAVE.stars[l.id] || 0), 0); if (!root.parent) E.scene.add(root); for (const k of fxKids) k.visible = true; if (E.room) E.room('map');
      // roads he has seen fold out lie there; the first new one folds out now
      let seen = 0; try { seen = +localStorage.getItem('tt-roads') || 0; } catch (e) { /* private window */ } const can = LINKS.filter((k) => open(LV[k.i])).length; if (o.roads != null) seen = o.roads; seen = Math.min(seen, can); LINKS.forEach((k, i) => { road[i] = i < seen ? 1 : 0; W.roads[i].set(road[i]); }); fold = can > seen ? { i: seen, end: can, t: -0.9 } : null;
      pips.a = pips.b = false; held.a = held.b = true; { const at = LV.find((l) => l.id === o.at); place(at && open(at) ? at : LV[0]); } setStars(); contest.draw(SAVE.wins.a, SAVE.wins.b); drawTop(); D.hidden = false; cardId = '-'; near = null; shown = true; target = null; cam(1, true); return M; },
    hide() { shown = false; msgT = 0; q('.ttm-msg').classList.remove('on'); D.hidden = true; card.classList.remove('on'); root.removeFromParent(); for (const k of fxKids) k.visible = false; },
    state() { const r = (v) => Math.round(v * 100) / 100; return { x: r(VAN.x), z: r(VAN.z), w: r(VAN.yaw), v: r(VAN.v), s: r(VAN.st), d: driver, r: road.map((v) => r(v)), p: (pips.a ? 1 : 0) + (pips.b ? 2 : 0), f: fold ? fold.i + 1 : 0, h: horn }; },
    apply(s) { if (!s) return; if (!target) Object.assign(VAN, { x: s.x, z: s.z, yaw: s.w }); target = s; driver = s.d; pips.a = !!(s.p & 1); pips.b = !!(s.p & 2); if (s.h !== horn) { horn = s.h; beep(); } },
    update(dt, input) { if (!shown) return; dt = Math.min(dt, 0.05); T += dt; if (input) drive(dt, input); else if (target) follow(dt); show(dt); cam(dt); } };

  const beep = () => { VAN.hop = 1; play('horn'); };
  function drive(dt, input) {
    const on = { a: 0, b: 0 }; for (const w of ['a', 'b']) { const i = input[w] || {}; on[w] = Math.hypot(i.x || 0, i.y || 0); if (on[w] > 0.25 && !(was[w].m > 0.25)) driver = w; if (i.power && !was[w].p) { horn++; beep(); } }
    if (on[driver] <= 0.25) { const o = driver === 'a' ? 'b' : 'a'; if (on[o] > 0.25) driver = o; } const I = input[driver] || {}, m = fold ? 0 : cl(on[driver]); let want = 0;
    if (m > 0.2) { const to = Math.atan2(I.x, -I.y), df = wrap(to - VAN.yaw), turn = 5.2 * dt; VAN.st = lerp(VAN.st, cl(df * 1.4, -1, 1), 1 - Math.exp(-dt * 12)); VAN.yaw = wrap(VAN.yaw + cl(df, -turn, turn)); want = 13.5 * m * (Math.abs(df) > 1.7 ? 0.3 : 1 - 0.4 * cl(Math.abs(df) / 1.7)); } else VAN.st *= Math.exp(-dt * 8);
    VAN.v += (want - VAN.v) * (1 - Math.exp(-dt * (want > VAN.v ? 2.6 : 5))); const sx = Math.sin(VAN.yaw), sz = Math.cos(VAN.yaw), v0 = VAN.v; VAN.x += sx * VAN.v * dt; VAN.z += sz * VAN.v * dt; VAN.nx = 0; VAN.nz = 0;
    if (keepIn(VAN, R)) { const into = -(sx * VAN.nx + sz * VAN.nz); if (into > 0.05) { VAN.v *= Math.exp(-dt * 9 * into); if (v0 > 7 && into > 0.55) { VAN.squash = 1; VAN.v *= 0.35; play('bump'); FX.dust(vt.set(VAN.x + sx * 2, 0.5, VAN.z + sz * 2)); } } }
    // at a sign: everybody presses
    near = null; if (!fold) for (const l of LV) { const p = pad(l); if (Math.hypot(VAN.x - p.x, VAN.z - p.z) < 3.9) near = l; } if (!near || !open(near)) pips.a = pips.b = false;
    for (const w of ['a', 'b']) { const j = !!(input[w] || {}).jump || (w === SAVE.me && tap); if (j && !held[w] && near) { if (open(near)) { pips[w] = SAVE.mode === 'solo' ? true : !pips[w]; play('press'); } else { play('no'); card.animate([{ marginLeft: 0 }, { marginLeft: '-12px' }, { marginLeft: '12px' }, { marginLeft: 0 }], 260); } } held[w] = j; was[w] = { m: on[w], p: !!(input[w] || {}).power }; } tap = false;
    if (near && open(near) && (SAVE.mode === 'solo' ? pips.a || pips.b : pips.a && pips.b)) { const id = near.id; pips.a = pips.b = false; held.a = held.b = true; play('go'); onPlay(id); }
    // the next road
    if (fold) { const k = W.roads[fold.i], t0 = fold.t; fold.t += dt; if (t0 < 0 && fold.t >= 0) { play('fold', fold.i); say('A NEW ROAD!', 2.4); } road[fold.i] = Math.min(0.999, cl(fold.t / k.secs)); if (fold.t > k.secs + 0.9) { road[fold.i] = 1; k.set(1); try { localStorage.setItem('tt-roads', fold.i + 1); } catch (e) { /* private window */ } fold = fold.i + 1 < fold.end ? { i: fold.i + 1, end: fold.end, t: -0.5 } : null; } }
  }
  function follow(dt) {   // the guest: glide to what the host said, a little ahead
    const s = target, k = 1 - Math.exp(-dt * 11), sx = Math.sin(s.w), sz = Math.cos(s.w); VAN.x = lerp(VAN.x, s.x + sx * s.v * 0.05, k); VAN.z = lerp(VAN.z, s.z + sz * s.v * 0.05, k); VAN.yaw = wrap(VAN.yaw + wrap(s.w - VAN.yaw) * k); VAN.v = lerp(VAN.v, s.v, k); VAN.st = lerp(VAN.st, s.s, k);
    s.r.forEach((v, i) => { if (v > road[i]) road[i] = Math.min(v, road[i] + dt / W.roads[i].secs * 1.4); }); const f = s.f ? s.f - 1 : -1; if (f >= 0 && (!fold || fold.i !== f)) { say('A NEW ROAD!', 2.4); play('fold', f); } fold = f >= 0 ? { i: f, t: 0 } : null; near = null; if (!fold) for (const l of LV) { const p = pad(l); if (Math.hypot(s.x - p.x, s.z - p.z) < 3.9) near = l; } if (tap) tap = false; }

  function show(dt) {
    LINKS.forEach((k, i) => W.roads[i].set(road[i], T, (n) => play(n, i), FX)); const sx = Math.sin(VAN.yaw), sz = Math.cos(VAN.yaw), h = heightAt(VAN.x, VAN.z);
    // springs: the body leans in bends, nods at the start, hops at the horn and over edges
    VAN.vy += (h - VAN.y) * 160 * dt - VAN.vy * 15 * dt; VAN.y += VAN.vy * dt; VAN.roll = lerp(VAN.roll, -VAN.st * VAN.v * 0.011, 1 - Math.exp(-dt * 9)); VAN.pitch = lerp(VAN.pitch, cl((VAN.last ?? 0) - VAN.v, -1, 1) * 0.25, 1 - Math.exp(-dt * 7)); VAN.last = VAN.v; VAN.hop = Math.max(0, VAN.hop - dt * 3.4); VAN.squash = Math.max(0, VAN.squash - dt * 4);
    const hp = Math.sin((1 - VAN.hop) * PI) * (VAN.hop > 0 ? 0.55 : 0), jig = Math.sin(T * 26) * 0.012 * cl(VAN.v / 6 + 0.25); van.position.set(VAN.x, VAN.y + hp, VAN.z); van.rotation.y = VAN.yaw; body.rotation.set(VAN.pitch * 0.5, 0, VAN.roll); body.position.y = jig; const sq = Math.sin(VAN.squash * PI) * 0.12; body.scale.set(1 + sq * 0.5, 1 + sq * 0.4, 1 - sq);
    for (const w of wheels) { w.s.rotation.x += VAN.v * dt / 0.52; w.a.rotation.y = w.front ? VAN.st * 0.42 : 0; } key.rotation.z += dt * (0.6 + VAN.v * 0.7);
    // the two: the driver looks where it goes, the other one looks about; hair and ears follow by themselves
    robMix.update(dt); fox.apply(POSES.stand(T), Infinity, dt); still = VAN.v < 0.6 ? Math.min(1, still + dt * 1.6) : Math.max(0, still - dt * 4); const turn = VAN.st * 0.7, fb = fox.bones, home = cl(wrap(-VAN.yaw), -1.15, 1.15) * sm(still), nod = sm(still) * 0.34 * Math.cos(home), look = (d, w) => lerp(driver === d ? turn : turn * 0.5 + Math.sin(T * 0.85 + w) * 0.3, home + Math.sin(T * 0.7 + w) * 0.1, sm(still)); if (fb.Head) { fb.Head.rotateY(look('a', 0)); fb.Head.rotateX(-0.08 - nod); } if (robN.Head) { robN.Head.rotateY(look('b', 2)); robN.Head.rotateX(-nod); } fox.root.rotation.z = -VAN.roll * 0.8; rob.rotation.z = -VAN.roll * 0.8; fox.root.position.y = FOXY + Math.abs(Math.sin(T * 9)) * 0.03 * cl(VAN.v / 5) + hp * 0.35; rob.position.y = ROBY + Math.abs(Math.sin(T * 9 + 1)) * 0.03 * cl(VAN.v / 5) + hp * 0.35;
    if (VAN.v > 4 && Math.random() < dt * VAN.v * 0.9) FX.dust(vt.set(VAN.x - sx * 2 + (Math.random() - 0.5) * 1.6, VAN.y + 0.2, VAN.z - sz * 2), 0.5); FX.update(dt); blobs.set(0, VAN.x + sx * 0.9, VAN.y, VAN.z + sz * 0.9, 1.75, hp); blobs.set(1, VAN.x - sx * 0.9, VAN.y, VAN.z - sz * 0.9, 1.75, hp);
    TOYS.forEach((o, i) => { const dx = o.x - VAN.x, dz = o.z - VAN.z, l = Math.hypot(dx, dz), m = o.r + 1.7; if (l < m && l > 1e-3) { const push = Math.max(2, Math.abs(VAN.v) * 1.15); o.vx = dx / l * push; o.vz = dz / l * push; o.x = VAN.x + dx / l * m; o.z = VAN.z + dz / l * m; if (VAN.v > 3 && !(o.hush > 0)) { play(o.sound || 'tock'); o.hush = 0.25; } o.vy = Math.min(5, VAN.v * 0.35); } o.hush = (o.hush || 0) - dt; o.vy -= 22 * dt; o.y = Math.max(0, o.y + o.vy * dt); if (!o.y) o.vy = 0;
      const sp = Math.hypot(o.vx, o.vz); if (sp > 0.02 || o.y) { const f = Math.exp(-dt * (o.ball ? 0.75 : 3)); o.x += o.vx * dt; o.z += o.vz * dt; if (keepIn(o, o.r)) { const d = o.vx * o.nx + o.vz * o.nz; if (d < 0) { o.vx -= 1.7 * d * o.nx; o.vz -= 1.7 * d * o.nz; } } o.vx *= f; o.vz *= f; if (sp > 0.02) { st.set(o.vz / sp, 0, -o.vx / sp); o.mesh.quaternion.premultiply(qt.setFromAxisAngle(st, o.ball ? sp * dt / o.r : 0)); if (!o.ball) o.mesh.rotation.y += sp * dt * 0.5; } } o.mesh.position.set(o.x, o.y + (o.ball ? o.r : 0), o.z); blobs.set(4 + i, o.x, 0, o.z, o.r * 1.15, o.y); });
    W.update(T, dt, VAN, camL, play); setRings(); drawCard(near); const a = q('.pip.a'), b = q('.pip.b'); if (a) { a.classList.toggle('on', pips.a); b.classList.toggle('on', pips.b); } if (msgT > 0) { msgT -= dt; if (msgT <= 0) q('.ttm-msg').classList.remove('on'); }
  }
  function cam(dt, cut) {   // always from the south: the house keeps its directions, as on a real map
    const a = innerWidth / innerHeight, k = a < 1 ? 1.5 : a < 1.5 ? 1.36 : 1.26, sx = Math.sin(VAN.yaw), sz = Math.cos(VAN.yaw), f = cl(VAN.v / 13); lookAhead.lerp(vt.set(sx * f * 3.4, 0, sz * f * 2.6), cut ? 1 : 1 - Math.exp(-dt * 2.2));
    camL.set(VAN.x, 0, VAN.z - 2.4).add(lookAhead); if (near) camL.z += a < 1.2 ? 4.4 : -1.4; let h = 20 * k, b = 21.5 * k; if (fold) { const r = LINKS[fold.i]; camL.set((r.a.x + r.b.x) / 2, 0, (r.a.z + r.b.z) / 2 - 1); h *= 0.92; b *= 0.98; }
    camP.set(camL.x, h, camL.z + b); E.cam(camP, camL, fold ? 2.6 : 5, 36); if (cut) E.snapCam(); if (E.focusAt) E.focusAt.copy(camL); E.focus = Math.hypot(h, b); }
  M.dist = dist; M.road = road; M.open = open; return M;
}
