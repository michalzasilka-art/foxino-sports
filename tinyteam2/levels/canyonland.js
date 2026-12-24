// TINY TEAM 2 · planet 7 · NEON CANYON: the place (Coder 4, 24 Dec 2026). Where the way runs (path, frame, at), where everything stands (P7), and what it is made of. Models: neon.glb and four helpers (canyon, moth, traffic, aurora) by Blender A, guide: blender/tf-a/neon/NEON.md; platforms: shared/future/kit.js (Blender C).
// THE WAY is one curve through a winding canyon. s = metres along it; at every s it has a place, a direction (h, 0 = +z) and a bend (k). Whoever flies has a place BESIDE it: x metres to the left (+), y metres up. At the stops the way is straight (h = 0), so the pads are plain boxes.
//   at(s, x, y, out)  the place in the world       frame(s) -> { x, y, z, h, k, up }       local(pos, s) -> { s, x, y }  the way back: what x and y somebody has whose s is about this
// +x is on the LEFT of the players, they go to +z.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { loadKit, makeKit } from '/shared/future/kit.js?v=2';
import { lowForms } from '/shared/future/zip.js?v=1';
import { canyon, dress } from '/shared/future/canyon.js?v=2';
import { lowSet } from '/shared/future/moth.js?v=2';
import * as FUTURE from '/shared/future/future.js?v=1';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); };
export const TINT = { mint: 0xa9efc6, honey: 0xffb06a, violet: 0x9a6ce0, rose: 0xff9ab8, lime: 0x8fd86a, berry: 0xc42a68, rock: 0xa84a80, rock2: 0x7f4f9c, pearl: 0xf5ecec, ground: 0xe8b0b8 }, USE = FUTURE.USE, WAY = FUTURE.WAY;
const day = (fog) => FUTURE.addDays({ canyon: { light: 3, sky: [0x2b1268, 0x8a44c4, 0xff9cb4, 0xffd2c4], stars: 0.8, sun: [0xffe8cc, 2.55, 142, 46], shade: [0xbcaaff, 0xffc4c4], fog, ground: TINT.rock, strong: TINT.berry, big: { ...FUTURE.LIGHTS[3].big, at: [0, -80], r: 0.5 }, moons: [] } }); day([40, 250]);   // (the light Blender A made the kit in: neon7 in scenes_n.js)

// ---------- the numbers of the level. leg = a flight: from where the moth waits to where it lands
const T1 = 1060, T2 = 2150, HOLD = 39;
export const P7 = {
  wide: 12.8, high: 8.2, wall: 17, sit: 0.60, legs: 1.25,
  legs3: [{ from: 4, to: T1, words: 250, until: 930 }, { from: T1 + HOLD, to: T2, words: T1 + HOLD + 170, until: T2 - 150 }, { from: T2 + 69, to: T2 + 520 }],
  // stop 1: z = metres from the middle of the first pad      (the moth lands at z = 0)
  one: { s: T1, a: [-9, 9.5], b: [18.5, 41], lamp: [-8.2, 6.6], switch: [-6, -2.5], lantern: { a: [6, -2.5], b: [-6, 25] }, rim: { a: 8.1, b: 19.9 }, posts: [4.4, 0, -4.4], lane: 14, wait: HOLD, bell: [8, 27.5] },
  // stop 2: two pads with a road of buses between them, a lorry with a cushion, the high pad with the words, the bridge of boards, the last pad
  two: { s: T2, a: [-9, 8.4], road: [10.6, 15, 19.4], b: [21.6, 28], lorry: 31.6, c: [36, 50], bridge: [50, 62], d: [62, 76], up: 4, light: { a: [6, 5.4], b: [-6, 24.8] }, plates: { a: [7, 4.6, 2.2], b: [-2.2, -4.6, -7] }, z: 43.6, wait: 69 },
  start: { a: { x: 2.2, y: 0, z: -9 }, b: { x: -2.2, y: 0, z: -9 }, yaw: 0 }, pad: [-15, 9.5], lamp: 5.6, van: { x: 0, y: 0, z: -18 },
};
// the bends [from, to, degrees to the left], never tighter than 109 m; and the hills [from, to, metres up]
const B2 = T1 + HOLD, B3 = T2 + 69;
const BENDS = [[110, 280, 45], [310, 550, -85], [585, 790, 70], [815, 930, -30], [B2 + 80, B2 + 250, -50], [B2 + 280, B2 + 510, 80], [B2 + 545, B2 + 760, -75], [B2 + 790, B2 + 960, 45], [B3 + 60, B3 + 200, 30], [B3 + 215, B3 + 355, -30]];
const HILLS = [[50, 200, -14], [300, 480, 9], [560, 730, -12], [790, 970, 13], [B2 + 40, B2 + 190, -16], [B2 + 300, B2 + 480, 12], [B2 + 540, B2 + 700, -10], [B2 + 800, B2 + 980, 12], [T2 + 30, T2 + 50, 4], [B3 + 25, B3 + 420, 105]];
const S0 = -80, N = 2900, X = new Float64Array(N), Y = new Float64Array(N), Z = new Float64Array(N), H = new Float64Array(N);
{ let x = 0, z = S0; for (let i = 0; i < N; i++) { const s = S0 + i; let h = 0, y = P7.legs; for (const [a, b, d] of BENDS) h += d * PI / 180 * sm((s - a) / (b - a)); for (const [a, b, d] of HILLS) y += d * sm((s - a) / (b - a)); H[i] = h; Y[i] = y; X[i] = x; Z[i] = z; x += Math.sin(h); z += Math.cos(h); } }
const lerp = (A, i, u) => A[i] + (A[i + 1] - A[i]) * u;
export function frame(s, o = {}) { const q = cl(s - S0, 1, N - 3), i = Math.floor(q), u = q - i; o.x = lerp(X, i, u); o.y = lerp(Y, i, u); o.z = lerp(Z, i, u); o.h = lerp(H, i, u); o.k = lerp(H, i + 1, u) - lerp(H, i, u); o.up = Math.atan(lerp(Y, i + 1, u) - lerp(Y, i, u)); return o; }
const F0 = {};
export function at(s, x, y, out = V()) { const f = frame(s, F0); return out.set(f.x + Math.cos(f.h) * x, f.y + y, f.z - Math.sin(f.h) * x); }
export function local(p, s, o = {}) { for (let i = 0; i < 3; i++) { const f = frame(s, F0); s += (p.x - f.x) * Math.sin(f.h) + (p.z - f.z) * Math.cos(f.h); } const f = frame(s, F0); o.s = s; o.x = (p.x - f.x) * Math.cos(f.h) - (p.z - f.z) * Math.sin(f.h); o.y = p.y - f.y; return o; }
// a stop: its zero point in the world (the way is straight there), y = the top of its floor
const stopAt = (s) => { const f = frame(s); return { x: f.x, y: f.y - P7.legs, z: f.z }; };
P7.one.o = stopAt(T1); P7.two.o = stopAt(T2);

// ---------- small helpers
export const noCast = (m) => { m.traverse((q) => { q.castShadow = false; q.userData.noCast = true; }); return m; };
export const glow = (g, color, own = 0) => noCast(new THREE.Mesh(g, FUTURE.material('glow', { color, own })));
export const part = (g, name) => { let r = null; g.traverse((q) => { if (q.name === name) r = q; }); return r; };
// both forms of a part (near and far): f(mesh)
export const each = (g, thing, name, f) => { for (const n of [`${thing}-${name}`, `${thing}-far-${name}`]) { const p = part(g, n); if (p) p.traverse((q) => { if (q.isMesh) f(q); }); } };
// a board with a word: dark letters on light, for the lens that comes from -z. face: 1 = only its material is used, on a face of a model
const FONT = "Nunito, 'Segoe UI', sans-serif";
export function board(w, h, o = {}) {
  const px = o.px || 128, c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(h * px); const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (o.face) t.flipY = false;
  const m = noCast(new THREE.Mesh(new THREE.PlaneGeometry(w, h).rotateY(PI), new THREE.MeshBasicMaterial({ map: t, transparent: true, fog: false, toneMapped: false, side: o.both ? THREE.DoubleSide : THREE.FrontSide }))); let was = null;
  m.say = (s, back = o.back || '#f8f5ff', ink = '#251a4a') => { const key = s + back + ink; if (key === was) return m; was = key; g.clearRect(0, 0, c.width, c.height); const r = c.height * 0.24, e = c.height * 0.05; g.fillStyle = back; if (o.face) g.fillRect(0, 0, c.width, c.height); else { g.beginPath(); g.roundRect(e, e, c.width - 2 * e, c.height - 2 * e, r); g.fill(); } if (o.rim) { g.lineWidth = e * 1.6; g.strokeStyle = o.rim; g.stroke(); }
    const words = String(s).split(' '); let z = c.height * (o.face ? 0.92 : 0.6), L = []; for (; z > 12; z *= 0.93) { g.font = `900 ${z}px ${FONT}`; L = []; let l = ''; for (const q of words) { const n = l ? `${l} ${q}` : q; if (l && g.measureText(n).width > c.width * 0.86) { L.push(l); l = q; } else l = n; } L.push(l); if (L.length * z * 1.06 < c.height * (o.face ? 1.02 : 0.86) && Math.max(...L.map((q) => g.measureText(q).width)) < c.width * 0.86) break; }
    g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle'; L.forEach((q, i) => g.fillText(q, c.width / 2, c.height / 2 + (i - (L.length - 1) / 2) * z * 1.04 + z * 0.05)); t.needsUpdate = true; return m; };
  if (o.text != null) m.say(o.text); return m;
}

// ---------- THE KIT. D.H = what belongs to this planet (neon.glb), D.K = the platforms all planets share
let RAW = null, KIT = null;
export async function load(G) {
  const low = G.E.low, [g, k] = await Promise.all([RAW || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(new URL('../models/neon.glb?v=2', import.meta.url).href), loadKit({ low, accent: TINT.berry, ground: TINT.ground })]);
  if (!RAW) { RAW = g; if (low) lowSet(lowForms(g.scene), ['ring', 'lamp', 'lamp-post', 'signal', 'board']) /* (the moth stays fine) */; } KIT = k; if (low) day([32, 180]); }

// the canyon, everything in it, and the pads. D.near(places of the flyers in metres) in every picture
export function place(G, D) {
  const low = G.E.low, H = D.H = makeKit(RAW.scene, { low, accent: TINT.mint, ground: TINT.rock }), K = D.K = KIT, A = P7.one, B = P7.two, FIN = P7.legs3[2].from, END = FIN + 190, RIM = frame(FIN + 70).y, up = V(0, 1, 0), f1 = {}; G.add(H.root); G.add(K.root);
  D.thing = (name, v, o = {}) => { const g = (o.K || H).thing(name, o); g.rotation.order = 'YXZ'; if (v) g.position.copy(v); G.add(g); return g; };
  // one line, walls out of it. (At the end she climbs out of the canyon: its walls stay where they are and go apart)
  const L = { len: END, at(s) { const f = frame(s, f1); return { p: V(f.x, Math.min(f.y, RIM), f.z), q: new THREE.Quaternion().setFromAxisAngle(up, f.h) }; } }, C = D.C = canyon(THREE, FUTURE, L, { low, from: -72, to: END, half: 19, rock: [TINT.rock, TINT.rock2], wide: (s) => 1 + 0.7 * sm((s - FIN - 60) / 130) }); G.add(C.root);
  const stop = (s, m = 0) => [[-40, 14], [A.s - 16 - m, A.s + 44 + m], [B.s - 16 - m, B.s + 80 + m]].some(([a, b]) => s > a && s < b), Y = dress(H, C, { from: -20, to: END - 20, low, free: (s) => stop(s), rock: [TINT.rock, TINT.rock2], see: 200 }), over = (name, s, y, sx, color) => { const p = C.at(s, 1, 0, y); Y.list.push({ s, on: true, h: H.add(name, { x: p.x, y: p.y, z: p.z, yaw: p.yaw, sx, color }) }); };
  for (let s = 66, i = 0; s < FIN + 60; s += 82, i++) if (!stop(s, 26)) { if (i % 2) over('lanterns', s, 15, 1.22, TINT.berry); else over('arch', s, 0, 1.42, TINT.rock2); }
  // a landing place has houses round it too, but nothing that comes near the pads
  for (const [s0, n] of [[A.s - 6, 3], [B.s - 2, 4]]) for (let i = 0; i < n; i++) for (const e of [1, -1]) { const s = s0 + i * 21 + (e > 0 ? 0 : 9), up1 = 4.5 + 3 * ((i + (e > 0 ? 1 : 0)) % 2), out = C.wall(s, e, up1 - 1), p = C.at(s, e, out + 2.5, up1), q = C.at(s, e, out, up1); Y.list.push({ s, on: true, h: H.add('shelf', { ...p, color: TINT.rock2 }) }, { s, on: true, h: H.add('house-1', { ...q, yaw: q.yaw + i * 1.3 + e, color: [TINT.honey, TINT.mint, TINT.violet][(i + (e > 0 ? 0 : 1)) % 3] }) }); }
  const see = low ? 140 : 210, walls = C.root.children.map((m, i) => ({ m, s: -72 + 64 * i + 32 })); D.near = (s) => { const on = (c) => c.s > s - 60 && c.s < s + see + 60; for (const c of walls) c.m.visible = on(c); for (const q of Y.list) { const v = q.s > s - 30 && q.s < s + (low ? 130 : 190); if (v !== q.on) { q.on = v; q.h.show(v); } } };

  // the pads
  const pad = (o, z0, z1, w, y = 0, color = TINT.berry) => { K.floor({ x: o.x, y: o.y + y, z: o.z + (z0 + z1) / 2, w, d: z1 - z0, color }); G.box({ x: o.x, y: o.y + y - 0.6, z: o.z + (z0 + z1) / 2, w, h: 0.6, d: z1 - z0, mesh: false }); }, rail = (o, z0, z1, w, y = 0) => { for (const e of [1, -1]) G.box({ x: o.x + e * (w / 2 + 0.15), y: o.y + y, z: o.z + (z0 + z1) / 2, w: 0.3, h: 8, d: z1 - z0, mesh: false, cam: false }); };
  const Z0 = { x: 0, y: 0, z: 0 }, W = 18;
  pad(Z0, P7.pad[0], P7.pad[1], W); rail(Z0, P7.pad[0], P7.pad[1], W); G.box({ x: 0, y: 0, z: P7.pad[0] - 0.2, w: W, h: 8, d: 0.4, mesh: false, cam: false });
  pad(A.o, ...A.a, W); pad(A.o, ...A.b, W); rail(A.o, A.a[0], A.b[1], W); G.box({ x: A.o.x, y: A.o.y, z: A.o.z + A.a[0] - 0.2, w: W, h: 8, d: 0.4, mesh: false, cam: false });
  pad(B.o, ...B.a, W); pad(B.o, ...B.b, W); pad(B.o, ...B.c, W, B.up); pad(B.o, ...B.d, W, B.up); for (const [z0, z1] of [B.a, B.b]) rail(B.o, z0, z1, W); rail(B.o, B.c[0], B.d[1], W, B.up); G.box({ x: B.o.x, y: B.o.y, z: B.o.z + B.a[0] - 0.2, w: W, h: 8, d: 0.4, mesh: false, cam: false });
}
