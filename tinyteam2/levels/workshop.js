// TINY TEAM 2 · planet 6 · GIANT'S WORKSHOP, THE LAMP CORD: the PLACE (Coder 1, 24 Dec 2026). The rules are in p6.js.
// A brass giant sits on his bench and sleeps (Blender C: giant.glb, shared/future/giant.js). He looks to -z, both players walk to +z and climb up on him. +x = left on the screen = {a}, -x = right = {b}.
//
//   z -78 .. -36, y 0       the bench: the van, the bell, two boots like two gates          y 2.5 .. 17.4   seven ledges on each sole (jelly throws them up), toe 20
//   z -28 .. 0,   y 10      his two legs: four things on each, a cog that closes the way, the big jelly          belly 15.5 (he breathes: up to 19.5) · pocket 19.4 · hem 25.2 · shoulders 32.1 · hat 41 to 43
//   the cord of his lamp hangs before him in the middle, its ball at 20
// What stands still is solid by a plain number; what breathes with him (belly, palm, hat, ball) is a G.ride.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { loadKit, makeKit } from '/shared/future/kit.js?v=1';
import { lowForms } from '/shared/future/zip.js?v=1';
import { makeGiant, makeCord, jellyBeat } from '/shared/future/giant.js?v=2';
const PI = Math.PI, here = (f) => new URL(f, import.meta.url).href, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), WHO = ['a', 'b'];
export const COL = { yellow: 0xffd21c, green: 0x2fae55, pink: 0xff6fb0, orange: 0xff8a1e }, GOO = 0x8b45f0, AIR = 0xd8f6ff;
export const PLACES = { start: { a: { x: 2, y: 0, z: -72 }, b: { x: -2, y: 0, z: -72 }, yaw: 0 }, bell: { x: 3.4, y: 0, z: -57 }, van: { x: -8.6, y: 0, z: -65, yaw: 0.35 }, lung: { x: 0, y: 0, z: 90 }, cog: -15.8, big: { x: 9.1, z: -12.7 }, feet: { x: -3.2, z: -11.6 },
  bips: [{ x: 12, y: 0, z: -66, yaw: -PI / 2 }, { x: -12, y: 0, z: -58, yaw: PI / 2 }, { x: 0, y: 0, z: -41, yaw: PI }, { x: 0, y: 0, z: -25, yaw: PI }, { x: 0, y: 0, z: 96.4, yaw: PI }] };   // three on the bench, one deep between his boots, one in his lungs
// the orders he mumbles. who hears it, who has the things, where they stand, the four things [kind, colour]
export const ORDERS = [
  { reader: 'a', doer: 'b', at: 'leg-2', list: [['wheel', 'yellow'], ['wheel', 'green'], ['button', 'yellow'], ['button', 'green']] },
  { reader: 'b', doer: 'a', at: 'leg-1', list: [['rope', 'pink'], ['rope', 'yellow'], ['wheel', 'pink'], ['wheel', 'yellow']] },
  { reader: 'a', doer: 'b', at: 'pocket', list: [['button', 'green'], ['button', 'pink'], ['rope', 'green'], ['rope', 'pink']] },
  { reader: 'b', doer: 'a', at: 'hem', list: [['lamp', 'pink'], ['lamp', 'yellow'], ['button', 'pink'], ['button', 'yellow']] },
  { reader: 'b', doer: 'a', at: 'brim-2', list: [['lamp', 'yellow'], ['lamp', 'green'], ['button', 'yellow'], ['button', 'green']] },
  { reader: 'a', doer: 'b', at: 'brim-8', list: [['lamp', 'pink'], ['lamp', 'yellow'], ['wheel', 'pink'], ['wheel', 'yellow']] },
];
export const VERB = { wheel: 'turn', button: 'push', rope: 'pull', lamp: 'switch on' };
let RAW = null, JS = null, KIT = null;
export async function load(G) { const low = G.E.low, [g, j, k] = await Promise.all([RAW || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(here('/shared/future/models/giant.glb?v=1')), JS || fetch(here('/shared/future/models/giant.json?v=1')).then((r) => r.json()), loadKit({ low, accent: COL.yellow, ground: 0xe6d2bb })]); if (!RAW) { RAW = g; if (low) lowForms(g.scene); } JS = j; KIT = k; }

// a piece in another colour: only the corners that hang on these nodes (null = all)
const dye = (g, nodes, color) => { const c = new THREE.Color(color); g.traverse((m) => { if (!m.isMesh || !m.geometry.attributes.color) return; if (nodes) { let q = m; for (; q && q !== g; q = q.parent) if (nodes.some((n) => q.name === n || q.name === n.replace(/^([a-z]+-[a-z]+)/, '$1-far'))) break; if (!q || q === g) return; } const q = m.geometry = m.geometry.clone(), a = q.attributes.color, l = []; for (let i = 0; i < a.count; i++) l.push(Math.max(a.getX(i), a.getY(i), a.getZ(i))); const top = Math.max(...l) || 1; for (let i = 0; i < a.count; i++) { const k = 0.82 + 0.18 * l[i] / top; a.setXYZ(i, c.r * k, c.g * k, c.b * k); } a.needsUpdate = true; }); return g; };

export function place(G, D) {
  const low = G.E.low, K = D.K = makeKit(RAW.scene, { low, accent: COL.yellow, ground: 0xe2b777 }); D.K2 = KIT; D.JS = JS; const GI = D.GI = makeGiant({ THREE, K, J: JS, low }), no = { mesh: false, cam: false }; G.add(GI.root); GI.auto = false; GI.update(0);
  // his nodes sit in a tree that is hidden when only his far form is drawn: what stands on him hangs on a twin of the node in the world
  const twins = [], pw = V(), qw = new THREE.Quaternion(), sw = V(), twin = (m, H) => { H.updateWorldMatrix(true, false); H.matrixWorld.decompose(pw, qw, sw); m.position.copy(pw); m.quaternion.copy(qw); };
  // his clock is the clock of the level, so he breathes the same on both devices. This ground is asked first of all: then everything on him is where it is now
  const first = new THREE.Object3D(); G.root.add(first); G.ride(first, { w: 0.01, d: 0.01, y: -50, move: (t, dt) => { GI.t = t - dt; GI.update(dt); for (const [m, H] of twins) twin(m, H); } }); D.goo = GOO;
  const field = (x, y, z, w, d, yaw = 0, o = {}) => G.W.add({ kind: 'field', x, y, z, w, d, h: 0, yaw, top: null, solid: true, cam: false, tx: 0, tz: 0, sy: 1, ...o }), still = (id, o = {}) => { const g = GI.ground(id), s = field(g.at.x, g.at.y, g.at.z, (o.w ?? g.w), (o.d ?? g.d), Math.abs(g.yaw) > PI / 2 ? g.yaw - PI : g.yaw); return { id, x: g.at.x, y: g.at.y, z: g.at.z, w: g.w, d: g.d, s }; };
  const on = (L, u, v = 0) => { const c = Math.cos(L.s.yaw), s = Math.sin(L.s.yaw); return { x: L.x + u * c + v * s, y: L.y, z: L.z - u * s + v * c }; }, of = (L, x) => on(L, (x - L.x) / Math.cos(L.s.yaw));   /* (a ledge is a little turned: a place on its middle line) */
  const node = (id) => { const q = JS.walk.find((w) => w.id === id), [a, b, c, d] = q.corners.map((p) => V(...p)), H = new THREE.Object3D(), x = b.clone().sub(a).add(c).sub(d), z = d.clone().sub(a).add(c).sub(b); H.position.copy(a).add(b).add(c).add(d).multiplyScalar(0.25); H.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x.clone().normalize(), V().crossVectors(z, x).normalize(), z.clone().normalize())); GI.node(q.node).add(H); H.name = 'on-' + id; const m = new THREE.Group(); G.root.add(m); twins.push([m, H]); twin(m, H); return { src: H, H: m, w: b.distanceTo(a), d: z.length() / 2 }; }, ride = (id, o = {}) => { const n = node(id), R = G.ride(n.src, { w: n.w, d: n.d, ...o }); R.H = n.H; R.w = n.w; R.d = n.d; return R; };
  // ---------- the bench: one floor, a wall that nobody sees round it and under his knees
  G.box({ x: 0, y: -1, z: -53, w: 48, h: 1, d: 66, ...no }); for (const s of [1, -1]) G.box({ x: s * 17.5, y: 0, z: -58, w: 1, h: 9, d: 56, ...no }); G.box({ x: 0, y: 0, z: -83, w: 40, h: 9, d: 1, ...no }); G.box({ x: 0, y: 0, z: -21.4, w: 48, h: 2.2, d: 1.2, ...no }); for (const s of [1, -1]) { G.box({ x: s * 16.6, y: 0, z: -32.4, w: 3, h: 2.2, d: 1.2, ...no }); G.box({ x: s * 6.3, y: 0, z: -26.6, w: 1, h: 6, d: 11, ...no }); }   /* (between the boots one may go in: a Bip sits there) */
  // the wood of the bench, its front edge and what lies about on it (all of it big: they are 1.5 m, a nut is a table)
  { const B = K, put = (n, x, z, o = {}) => B.add(n, { x, y: 0, z, ...o }), hard = (x, z, r, h) => G.cyl({ x, y: 0, z, r, h, ...no }); for (let x = -30; x <= 30; x += 12) { for (let z = -78; z <= 18; z += 12) put('bench-12', x, z); put('bench-edge-12', x, -84); }
    put('spool', 14.4, -47, { color: COL.pink }); hard(14.4, -47, 1.75, 2.7); put('nut-2', 14.2, -57); hard(14.2, -57, 2.1, 1.1); put('nut-1', -14.6, -72); put('nut-1', 13.4, -72.5, { yaw: 0.4 }); put('shaving', -14.6, -46, { yaw: 0.5 }); put('pencil', -22, -50, { yaw: 0.35, color: COL.yellow }); put('spanner', 23, -56, { yaw: -0.35 }); put('screw', 20.5, -36); put('screw', -20.5, -33); put('coat-button-2', -21, -67, { color: COL.green }); if (!low) { put('nut-1', 21, -70); put('shaving', 21, -44, { yaw: 2 }); put('spool', -26, -40, { color: COL.orange }); } put('toolbox', 34, 48, { yaw: 0.25 }); }
  { const v = PLACES.van; G.box({ x: v.x, y: 0, z: v.z, w: 3, h: 2.6, d: 4.4, yaw: v.yaw, ...no }); }
  // ---------- his two soles, laces and legs
  D.sole = {}; for (const [s, n] of [[1, 1], [-1, 2]]) { const L = []; for (let i = 1; i <= 7; i++) L.push(still(`tread-${n}-${i}`)); L.push(still('toe-' + n)); D.sole[s] = L; for (let i = 1; i <= 3; i++) still(`lace-${n}-${i}`, { d: 1.9 }); const t = L[7]; G.box({ x: t.x, y: 0, z: -31.6, w: 9.4, h: 19.6, d: 1.6, ...no });
    G.ramp({ x: t.x - s * 0.5, y: 15.8, z: -29.5, w: 5.4, h: 4.2, d: 3.5, yaw: PI, slide: true, ...no }); const a = still('shin-' + n), b = still('thigh-' + n); field(a.x + s * 0.35, a.y, -23.6, 5.4, 2.6); a.s.yaw = b.s.yaw = 0; D['leg' + n] = { x: 8.1 * s, y: a.y }; }
  for (const s of G.W.S) if (s.kind === 'field' && !s.path) G.W.place(s, s.x, s.y, s.z, s.yaw + 1e-9);
  // ---------- pocket, hem, shoulders; what moves with him
  D.pocket = still('pocket'); D.hem = still('hem', { d: 1.9 }); G.box({ x: 0, y: 13, z: -9.35, w: 11.2, h: D.pocket.y - 13.12, d: 2.1, ...no }); G.box({ x: 0, y: D.pocket.y, z: -7.9, w: 13, h: 4.6, d: 0.8, ...no }); G.box({ x: 0, y: D.hem.y, z: -7.35, w: 9, h: 3, d: 0.8, ...no }); D.sh = { 1: still('shoulder-1'), '-1': still('shoulder-2') }; D.R = { belly: ride('belly'), palm: ride('palm-1', { w: 5, d: 4.7 })   /* (as wide as the whole hand: no gap between it and the pocket or the hem) */, hat: G.ride(GI.node('hat'), { x: 0, y: -2.554, z: 0, w: 31.8, d: 31.8, oval: true }) }; D.R.hat.cyl({ x: 0, y: -4, z: 0, r: 13.2, h: 12, cam: false });   /* (his brim is one ring, the crown stands in the middle) */
  for (const id of ['brim-1', 'brim-2', 'brim-8']) { const n = node(id); D.R[id] = { ...n, at: (x, z, y = 0, v = V()) => n.src.localToWorld(v.set(x, y, z)) }; }
  // ---------- the cord: the goal, from the first second
  const top = JS.spots.find((q) => q.id === 'cord'); D.cord = makeCord({ THREE, K, J: JS, length: 21 }); G.add(D.cord.root); D.cordTop = () => GI.at(top.node, top.at); D.cord.update(0, D.cordTop()); D.R.ball = G.ride(D.cord.ball, { w: 3.9, d: 3.9, oval: true, move: (t, dt) => D.cord.update(dt, D.cordTop()) });
  // ---------- the lungs: a round room far away from him, two bellows
  { const L = PLACES.lung, r = D.lung = K.thing('lung-room', {}); r.position.set(L.x, L.y, L.z); G.add(r); r.visible = false; field(L.x, L.y, L.z, 17, 17, 0, { oval: true }); for (let i = 0; i < 12; i++) { const a = i / 12 * PI * 2; G.box({ x: L.x + Math.sin(a) * 9, y: L.y, z: L.z + Math.cos(a) * 9, w: 5.4, h: 8, d: 1, yaw: a, ...no }); }
    D.bel = [1, -1].map((s) => { const g = K.thing('bellows', {}), n = {}; g.traverse((q) => { const m = /^bellows(?:-far)?-(fold|top)$/.exec(q.name); if (m) (n[m[1]] = n[m[1]] || []).push(q); }); g.position.set(L.x + s * 2.7, L.y, L.z + 1.5); G.add(g); g.visible = false; const b = { s, g, h: 1, to: 1, set(h) { b.h = h; for (const q of n.fold || []) q.scale.y = h; for (const q of n.top || []) q.position.y = 0.33 + h; } }, H = new THREE.Object3D(); G.root.add(H); b.R = G.ride(H, { w: 3.4, d: 2.7, move: (t, dt) => { b.set(b.h + (b.to - b.h) * (1 - Math.exp(-9 * dt))); H.position.set(g.position.x, L.y + 0.33 + b.h + 0.12, g.position.z); } }); return b; }); }

  // ---------- the jelly: a puddle of goo that somebody blows air into. state 0 = nothing, 1 = puddle, 2 = jelly. on = the ground it lies on (null: the world), at = its middle there, to() = where it throws him, high = how high
  D.jelly = []; const ringG = new THREE.TorusGeometry(0.62, 0.075, 5, 26).rotateX(PI / 2);
  const jelly = (o) => { const g = K.thing(o.piece || 'jelly-1', {}); (o.on || G.root).add(g); g.position.set(o.x, o.y, o.z); g.visible = false; g.traverse((q) => { if (q.isMesh) q.castShadow = false; }); const j = { i: D.jelly.length, r: 0.85, high: 3.15, g, state: 0, k: 0, t: 9, was: {}, p: V(), ...o }; j.at = () => (o.on ? g.getWorldPosition(j.p) : j.p.set(o.x, o.y, o.z)); D.jelly.push(j); return j; };
  for (const s of [1, -1]) { const L = D.sole[s], n = s > 0 ? 1 : 2, J = L.slice(0, 7).map((l, i) => { const q = JS.spots.find((x) => x.id === `tread-${n}-${i + 1}-jelly`), p = GI.at(q.node, q.at); return { p: of(l, p.x) }; }), mid = (i, k) => of(L[i], J[i] ? L[i].x + (L[i].x - J[i].p.x) * k : L[i].x); for (const l of L) l.s.rim = true; jelly({ piece: 'jelly-2', r: 1.25, sole: s, step: -1, x: L[0].x, y: 0, z: -36.6, high: 3.4, bow: 1, to: () => mid(0, 0.8), up: { high: 6.2, to: () => mid(1, 0.6) } }); J.forEach((q, i) => jelly({ sole: s, step: i, x: q.p.x, y: L[i].y, z: q.p.z, high: i === 6 ? 3.6 : 3.15, bow: 1.1, to: () => mid(i + 1, 0.5), up: i < 6 ? { high: 5.9, to: () => mid(i + 2, 0.5) } : null })); }
  for (const s of [1, -1]) D['thigh' + s] = jelly({ piece: 'jelly-3', r: 1.7, x: s * PLACES.big.x, y: 10.08, z: PLACES.big.z, high: 7.2, to: () => { const q = D.R.belly.at(s * 3.6, -0.5); return { x: q.x, y: q.y, z: q.z }; } });
  D.jb = jelly({ piece: 'jelly-2', r: 1.25, on: D.R.belly.H, x: 2.4, y: 0, z: 0, high: 5.4, to: () => ({ x: 1.6, y: D.pocket.y, z: D.pocket.z }) }); D.feet = jelly({ piece: 'jelly-2', r: 1.3, on: D.R.belly.H, x: PLACES.feet.x, y: 0, z: PLACES.feet.z + 10.6, high: 0, flat: true, to: () => null });
  D.jp = jelly({ piece: 'jelly-1', r: 0.95, x: -4.2, y: D.pocket.y, z: D.pocket.z, high: 6.9, bow: 1.9, to: () => ({ x: -1.6, y: D.hem.y, z: D.hem.z }) }); D.jh = jelly({ piece: 'jelly-1', r: 0.95, x: -3.2, y: D.hem.y, z: D.hem.z, high: 8.2, bow: 2.2, to: () => ({ x: -6.86, y: D.sh[-1].y, z: -2.6 }) });
  // what the tools can hit: need = whose turn it is (0: goo, 1: air)
  D.T = []; const target = (id, list, o = {}) => { const m = new THREE.Mesh(ringG, G.mat('glow', { color: 0x2fd8d0 })); m.userData.noCast = true; m.visible = false; G.add(m); const t = { id, i: D.T.length, L: list, m, on: false, far: 15, s: 1, ...o, get state() { const s = list[0].state; return s === 1 && list[0].flat ? 2 : s; }, at: () => list[0].at() }; D.T.push(t); return t; };
  target('sole-1', D.jelly.filter((j) => j.sole === 1), { far: 27, s: 1.5 }); target('sole-2', D.jelly.filter((j) => j.sole === -1), { far: 27, s: 1.5 }); target('leg-1', [D['thigh1']], { far: 24, s: 2.2 }); target('leg-2', [D['thigh-1']], { far: 24, s: 2.2 }); target('feet', [D.feet], { s: 1.7 }); target('belly', [D.jb], { s: 1.7 }); target('pocket', [D.jp], { far: 18 }); target('hem', [D.jh], { far: 18 });

  // ---------- the things of the orders
  const post = (g, h) => { const m = new THREE.Mesh(G.paint(G.roundBox(0.5, h, 0.42, 0.1).translate(0, h / 2, 0), 0x6a4560), G.mat('matt', { vertexColors: true })); m.castShadow = m.receiveShadow = true; g.add(m); }, find = (g, n) => { const r = []; g.traverse((q) => { if (q.name === n || q.name === n.replace(/^([a-z]+-[a-z]+)/, '$1-far')) r.push(q); }); return r; };
  const things = (o, i) => { const L = G.shuffle(o.list), leg = /^leg-(\d)$/.exec(o.at), brim = D.R[o.at], S = [];
    L.forEach(([kind, color], n) => { const g = new THREE.Group(), c = COL[color], wall = o.at === 'pocket' || o.at === 'hem' ? D[o.at] : null, sc = brim ? 0.72 : wall ? (o.at === 'hem' ? 0.78 : 0.86) : 1; let m, base = 0, solid = 0.5; if (kind === 'wheel') { m = K.thing('cog-1', { colour: c }); base = 1.45; if (!wall) post(g, 1.5); m.position.set(0, base, wall ? 0 : -0.25); solid = 0.8; } else if (kind === 'button') { m = K.thing('coat-button-1', { colour: c }); if (wall) { m.rotation.x = -PI / 2; m.position.y = 1.45; } solid = 0; } else if (kind === 'rope') { m = dye(K.thing('lace-pull', {}), ['lace-pull-rope', 'lace-pull-bar'], c); if (!wall) post(g, 1.9); m.position.set(0, 1.45, wall ? 0 : -0.25); solid = 0.4; } else { m = dye(K.thing('bulb-lamp', {}), null, c); m.scale.setScalar(0.72); solid = 0.45; for (const q of find(m, 'bulb-lamp-on')) q.scale.setScalar(0.001); }
      const h = new THREE.Group(); h.add(m); if (kind === 'button' && !wall) m.position.y = 0; g.add(h); g.scale.setScalar(sc); const t = { n, kind, color, g, m, at: -9, no: 0, tried: false, big: 0, parts: kind === 'rope' ? [find(m, 'lace-pull-rope'), find(m, 'lace-pull-bar')] : kind === 'lamp' ? [find(m, 'bulb-lamp-on'), find(m, 'bulb-lamp-off')] : null, p: V() };
      if (leg) { const s = leg[1] === '1' ? 1 : -1, x = s * (n % 2 ? 7.1 : 10.6) + s * 0.1, z = n < 2 ? -20.1 : -17.3; g.position.set(x, 10.08, z); G.root.add(g); if (solid) G.cyl({ x, y: 10.08, z, r: solid, h: 2, ...no }); t.at3 = () => t.p.set(x, 10.08, z); }
      else if (wall) { const x = (n - 1.5) * (o.at === 'hem' ? -1.95 : -2.7); g.position.set(x, wall.y, wall.z + wall.d / 2 + (kind === 'lamp' ? -0.25 : 0.05)); G.root.add(g); t.at3 = () => t.p.set(x, wall.y, wall.z + 0.3); }
      else { const x = (n - 1.5) * 2.6 * (o.at === 'brim-2' ? 1 : 1), z = 0.86; g.position.set(x, 0, z); brim.H.add(g); t.at3 = () => brim.at(x, z, 0, t.p); }
      S.push(t); });
    return { ...o, i, S, state: 'idle', right: G.pick([0, 1, 2, 3]), tries: 0, t0: 0, end: 0 }; };
  D.O = ORDERS.map(things);
  // the two cogs that close the legs
  D.cog = [1, -1].map((s) => { const g = K.thing('cog-3', { colour: 0xb9793f }); g.position.set(s * 8.2, 13.5, PLACES.cog); G.add(g); const b = G.box({ x: s * 8.2, y: 10, z: PLACES.cog + 0.3, w: 7, h: 6.4, d: 1, ...no }); return { s, g, b, open: null }; });
  // the feather
  { const g = D.feather = new THREE.Group(), m = K.thing('feather', { colour: 0xff8a3a }); g.add(m); g.visible = false; G.add(g); D.feX = (t) => (D.hs < 1 ? -3.3 + 1.9 * Math.sin(t * 0.75) : -2.5 + 1.3 * Math.sin(t * 0.75)); }
  G.add(K.root); return D;
}
export { jellyBeat };
