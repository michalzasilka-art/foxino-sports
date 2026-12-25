// TINY TEAM 2 · planet 4 · SKY RAIL CITY: the place (Coder 5, 24 Dec 2026). One rail and three floors with two sides, a city under the feet of each: {a} is on top, {b} on the underside, head down.
// Models: Blender D (gecko.glb, rails.glb). The rail and everything the train does is worked out along ONE line (makeTrack); the rules are in p4.js, the two pictures at the beginning and the end in railfilm.js.
//   world: x to the left, y up, z ahead; the ground of both sides is y = 0 (top) and y = -0.7 (underside); the middle of the rail is at -0.35. Places of the underside are flat ones: F.under(x, z) of flip.js
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js?v=2';
import * as FU from '/shared/future/future.js?v=1';
import { makeFlip } from '/shared/future/flip.js?v=2';
import { line, beam, points } from '/shared/future/rail.js?v=2';
import { gecko } from '/shared/future/gecko.js?v=2';
import { city } from '/shared/future/towers.js?v=2';
import { makeMany } from '/shared/future/many.js?v=1';
import { show } from '/shared/future/show.js?v=4';
export const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, MID = -0.35, USE = 0x19f0dc, WAY = 0xffc21f, CARE = 0xff2f9a;
// the two flowers at every pair of points have a sign, not a side: what is left for one is right for the other
export const MARKS = [{ name: 'STAR', color: 0xff8a1f, css: '#ff8a1f' }, { name: 'MOON', color: 0x8b5cf6, css: '#8b5cf6' }];
export const STAR = 'M50 6l13 28 31 4-23 21 6 31-27-15-27 15 6-31L6 38l31-4z', MOON = 'M62 8A44 44 0 1 0 92 66 36 36 0 0 1 62 8z';
export const markSvg = (i, s = 30) => `<svg viewBox="0 0 100 100" style="width:${s}px;height:${s}px;vertical-align:middle"><path d="${i ? MOON : STAR}" fill="${MARKS[i].css}" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></svg>`;

// ---------- the measures. Every floor: x0, x1, z0, z1 (4 m tiles); g = where the gecko's head stands beside it; pads = where one hops on
export const P1 = { x0: -58, x1: -46, z0: -104, z1: -64, head: -68, windows: [[-52, -94], [-48, -94], [-56, -94], [-52, -90]], rowA: -86, ledgeA: -81.5, rowB: -78, ledgeB: -73.5, pins: [-55.5, -52, -48.5] };
export const P2 = { x0: 37.6, x1: 53.6, z0: -14, z1: 10, head: -8, windows: [[43.6, 0], [47.6, 0], [43.6, 4], [47.6, 4]], flap: { a: [47.6, -8], b: [39.6, -8] }, cubes: { a: [40, 43.2, 46.4, 49.6], b: [40, 43.2, 46.4, 49.6] }, cubeZ: 8.2 };
export const P3 = { x0: -24, x1: -4, z0: -98, z1: -86, head: -18, wheel: [-12, -94], windows: [[-6, -88], [-10, -88], [-14, -88]], pivot: [-36, -82], exits: [0, 30, 60], arm: 10, run: 50 };
const BACK = -PI / 2;   // (the rail comes to the third floor from the right: its direction there)

// ---------- the line of the whole journey. at(s, side, out, way) = the place s metres from the start; way = 'a' | 'b': the head's and the tail's own rails where the tail has let go
export function makeTrack() {
  const D = PI / 180, up = V(0, 1, 0), S = [], T = { S, marks: {}, took: [0, 0], spin: BACK }; let e = { p: V(-62, MID, -108), q: new THREE.Quaternion() };
  const add = (k, ways) => { const s = { k, ways }; S.push(s); return s; }, on = (k, f) => { const L = f(line(THREE, e.p, e.q)); e = L.end(); return add(k, [L]); };
  // points, two ways side by side, points again; both ways are equally long
  const fork = (k) => { const E = { p: e.p, q: e.q }, W = [1, -1].map((d) => line(THREE, e.p, e.q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(up, d * 12 * D))).go(9).go(12).turn(-12 * d, 40).go(8).turn(-12 * d, 40).go(12).go(9)), s = add(k, W); s.from = E; e = { p: W[0].end().p, q: E.q.clone() }; s.to = { p: e.p, q: e.q }; s.turns = [12, -12]; s.ends = [-12, 12]; return s; };
  on('L1', (L) => L.go(54)); fork('f0'); on('L2', (L) => L.go(3).turn(90, 24).go(3)); fork('f1'); on('L3', (L) => L.go(3).turn(90, 24).go(32.6));
  { const E = { p: e.p, q: e.q }, A = line(THREE, e.p, e.q).go(9).go(31).turn(90, 24).go(30.6).go(9), o = 31 * Math.sin(12 * D) + 40 * (1 - Math.cos(12 * D)), B = line(THREE, e.p, e.q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(up, -12 * D))).go(9).go(22).turn(12, 40).go(1.36).turn(90, 24 + o).go(0.96).turn(12, 40).go(22).go(9), s = add('tail', [A, B]); s.from = E; e = A.end(); s.to = { p: e.p, q: e.q }; s.turns = [0, -12]; s.ends = [0, 12]; }
  on('L4', (L) => L.go(e.p.x + 26));
  // the arm that turns (20 m round its middle), and the rail behind it: straight on, whatever its direction
  S.push({ k: 'arm', ways: [{ len: P3.arm + P3.run, at(s, side, out) { const o = out || { p: V(), q: new THREE.Quaternion() }, r = s - P3.arm; o.p.set(P3.pivot[0] + Math.sin(T.spin) * r, MID, P3.pivot[1] + Math.cos(T.spin) * r); o.q.setFromAxisAngle(up, T.spin); return o; } }] });
  const from = { a: [], b: [] }; for (const w of ['a', 'b']) { let s = 0; for (const x of S) { from[w].push(s); s += (x.k === 'tail' ? x.ways[w === 'a' ? 0 : 1] : x.ways[0]).len; } from[w].push(s); } T.from = from; T.idx = Object.fromEntries(S.map((x, i) => [x.k, i])); T.s0 = (k, w = 'a') => from[w][T.idx[k]]; T.s1 = (k, w = 'a') => from[w][T.idx[k] + 1]; T.len = from.a[S.length];
  const o1 = { p: V(), q: new THREE.Quaternion() }, o2 = { p: V(), q: new THREE.Quaternion() }, x = V(), y = V(), z = V(), m = new THREE.Matrix4(), half = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), PI);
  const raw = (s, o, w) => { const F = from[w]; let i = S.length - 1; while (i > 0 && s < F[i]) i--; const q = S[i], n = q.k === 'f0' ? T.took[0] : q.k === 'f1' ? T.took[1] : q.k === 'tail' ? (w === 'a' ? 0 : 1) : 0; return q.ways[n].at(s - F[i], 0, o); };
  // the middle between two places 2.4 m apart, looking from one to the other: so nothing jerks where the points bend
  T.at = (s, side = 1, out = null, w = 'a') => { const o = out || { p: V(), q: new THREE.Quaternion() }; raw(s + 1.2, o1, w); raw(s - 1.2, o2, w); z.subVectors(o1.p, o2.p).normalize(); y.set(0, 1, 0).applyQuaternion(o1.q); x.crossVectors(y, z).normalize(); y.crossVectors(z, x); o.p.addVectors(o1.p, o2.p).multiplyScalar(0.5); o.q.setFromRotationMatrix(m.makeBasis(x, y, z)); if (side) o.p.addScaledVector(y, 0.35 * side); if (side < 0) o.q.multiply(half); return o; };
  T.way = (k, i, s) => S[T.idx[k]].ways[i].at(s, 0);
  return T;
}

// ---------- the models, once for all plays of an evening
let RAW = null; const LIB = {};
export async function load(G) { if (RAW) return; const L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), u = (a) => new URL(a, import.meta.url).href, [g, r] = await Promise.all([L.loadAsync(u('/shared/future/models/gecko.glb?v=1')), L.loadAsync(u('/shared/future/models/rails.glb?v=1'))]);   // (whole addresses: ttbump.cjs must find their numbers)
  const F0 = r.scene.children.find((c) => c.name === 'Flower'); LIB.flowers = MARKS.map((m) => { const f = new THREE.Group(); f.add(F0.clone(true)); return FU.fit(f, { one: true, colours: { 1: m.color } }).children[0]; });
  FU.fit(r.scene, { one: true }); for (const c of [...r.scene.children]) LIB[c.name] = c; FU.fit(g.scene, { one: true }); LIB.gecko = g.scene;
  for (const k in LIB) if (k.startsWith('Floor4')) LIB[k].traverse((m) => { const q = m.isMesh && m.geometry.attributes.color; if (q && !m.userData.calm) { m.userData.calm = true; for (let i = 0; i < q.array.length; i += 3) if (Math.min(q.array[i], q.array[i + 1], q.array[i + 2]) > 0.5) for (let j = 0; j < 3; j++) q.array[i + j] *= 0.86; q.needsUpdate = true; } });   // (the pale floor close to the lens was too bright without shadows)
  LIB.Floor4_hole_far = LIB.Floor4;   /* (from 18 m on one does not see the edge of a hole with a pin in it) */ RAW = [g, r]; }
const piece = (n, side, x, y, z, yaw = 0) => { const c = LIB[n].clone(true); c.position.set(x, y, z); c.rotation.y = yaw; side.add(c); return c; };
const noCast = (o) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.sh = 1; m.userData.noCast = true; } }); return o; };

// ---------- a face for ANY word, sentence or picture: a round or square card. show({ item: { t } | { pic } (show.js), mark: 0 | 1 | null, no: 1, ring, text: '✕' })
const FONT = "Nunito, 'Segoe UI', sans-serif";
export function face(w = 2.3, h = 1.25, round = false, K = 200) {
  const c = document.createElement('canvas'); c.width = Math.round(Math.min(512, w * K)); c.height = Math.round(c.width * h / w); const g = c.getContext('2d', { willReadFrequently: true }), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const W = c.width, H = c.height;
  const m = new THREE.Mesh(round ? new THREE.CircleGeometry(w / 2, 40) : new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, fog: false })); m.material.name = 'Rail_face'; m.castShadow = m.receiveShadow = false; m.userData.noCast = true; m.userData.sh = 1; let no = 0;
  m.show = (o = {}) => { const k = ++no; const base = () => { g.fillStyle = o.bg || '#fff8ea'; g.fillRect(0, 0, W, H); if (o.ring) { g.lineWidth = W * 0.035; g.strokeStyle = o.ring; if (round) { g.beginPath(); g.arc(W / 2, H / 2, W * 0.478, 0, 7); g.stroke(); } else g.strokeRect(W * 0.018, W * 0.018, W * 0.964, H - W * 0.036); } }; base();
    if (o.mark != null) { const z = o.big ? W * 0.62 : round ? W * 0.2 : H * 0.3, x = W / 2, y = o.big ? H / 2 : round ? H * 0.17 : H * 0.18; g.save(); g.translate(x - z / 2, y - z / 2); g.scale(z / 100, z / 100); const p = new Path2D(o.mark ? MOON : STAR); g.fillStyle = o.big ? '#fff' : MARKS[o.mark].css; g.fill(p); g.restore(); }
    if (o.no) { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#12a99b'; g.font = `900 ${o.big ? W * 0.62 : W * 0.24}px ${FONT}`; g.fillText(o.no, W / 2, o.big ? H * 0.53 : H * 0.23); }
    if (o.item) { const top = o.mark != null || o.no, [x, y, w1, h1] = round ? (top ? [0.13, 0.28, 0.74, 0.5] : [0.12, 0.2, 0.76, 0.6]) : top ? [0.05, 0.32, 0.9, 0.62] : [0.05, 0.07, 0.9, 0.86], c2 = document.createElement('canvas'), g2 = c2.getContext('2d'); c2.width = Math.round(W * w1); c2.height = Math.round(H * h1); const put = () => { if (k !== no) return; show.paint(g2, c2.width, c2.height, o.item, { bare: true, pad: 0.02, most: H * 0.42, again: put }); g.fillStyle = o.bg || '#fff8ea'; g.fillRect(W * x, H * y, c2.width, c2.height); g.drawImage(c2, W * x, H * y); t.needsUpdate = true; }; put(); if (/[^ -~]/.test(o.item.t || '')) for (const ms of [500, 2500]) setTimeout(put, ms); }   // (letters like ě come later than the others)
    if (o.text) { let z = Math.min(H * 0.62, 190); g.font = `900 ${z}px ${FONT}`; const room = W * 0.88; while (z > 18 && g.measureText(o.text).width > room) { z -= 3; g.font = `900 ${z}px ${FONT}`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = o.ink || '#1c2350'; g.fillText(o.text, W / 2, H * (o.mark != null || o.no ? 0.6 : 0.53)); }
    t.needsUpdate = true; };
  m.show(); return m;
}
// one mesh out of several faces of a cube (0.9 m) with the same card on five sides
export function cube() { const root = new THREE.Group(), c = LIB.Cube.clone(true), f = face(0.62, 0.62, false, 380), L = []; c.position.y = 0.45; root.add(c); const at = (rx, ry, x, y, z) => { L.push(new THREE.PlaneGeometry(0.62, 0.62).rotateX(rx).rotateY(ry).translate(x, y, z)); }; at(0, 0, 0, 0.45, 0.462); at(0, PI, 0, 0.45, -0.462); at(0, PI / 2, 0.462, 0.45, 0); at(0, -PI / 2, -0.462, 0.45, 0); at(-PI / 2, PI, 0, 0.912, 0); f.geometry.dispose(); f.geometry = mergeGeometries(L); root.add(f); root.show = f.show; return root; }

// ---------- everything that is there from the beginning
export function place(G, D) {
  const F = D.F = makeFlip({ THREE, thick: 0.7 }), low = G.E.low; G.fold(F); const top = F.group(1), down = F.group(-1), side = (s) => F.group(s), T = D.track = makeTrack(), many = D.many = makeMany(LIB, { low }); D.un = (x, z, y = 0) => F.under(x, z, y); D.side = side; const HALF = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), PI), Q = new THREE.Quaternion();
  // both sides of a place: f(side, flat x, z)
  const both = (x, z, f) => [1, -1].map((s) => { const q = s > 0 ? { x, z } : F.under(x, z); return f(s, q.x, q.z); }); D.both = both;

  // ----- the floors: tiles of 4 m, mint on top, sand under it; one body on each side; fences and walls one does not see at the edges
  const hole = {}, key = (x, z) => `${x.toFixed(1)},${z.toFixed(1)}`; const special = (l, n) => { for (const [x, z] of l) hole[key(x, z)] = n; }; for (const q of [P1, P2, P3]) special(q.windows, 'Floor4_window'); special([[-56, P1.rowA], [-52, P1.rowA], [-48, P1.rowA], [-56, P1.rowB], [-52, P1.rowB], [-48, P1.rowB]], 'Floor4_hole'); special(Object.values(P2.flap), 'Floor4_hole');
  P1.pins = [-56, -52, -48]; const wh = P3.wheel; for (const [a, b] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) hole[key(wh[0] + a, wh[1] + b)] = 'none'; many.add('Floor8_hole', { x: wh[0], y: MID, z: wh[1], see: 90 });
  [P1, P2, P3].forEach((q, n) => { for (let x = q.x0 + 2; x < q.x1; x += 4) for (let z = q.z0 + 2; z < q.z1; z += 4) { const k = hole[key(x, z)] || 'Floor4'; if (k !== 'none') many.add(k, { x, y: MID, z, see: 120, far: k === 'Floor4_hole' ? 18 : 30 }); }
    const w = q.x1 - q.x0, d = q.z1 - q.z0, cx = (q.x0 + q.x1) / 2, cz = (q.z0 + q.z1) / 2; both(cx, cz, (s, x, z) => { G.box({ x, y: -1, z, w, h: 1, d, mesh: false, cam: true }); for (const [ex, ez, ew, ed] of [[-w / 2 - 0.1, 0, 0.2, d], [w / 2 + 0.1, 0, 0.2, d], [0, -d / 2 - 0.1, w, 0.2], [0, d / 2 + 0.1, w, 0.2]]) G.box({ x: x + ex, y: 0, z: z + ez, w: ew, h: 3, d: ed, mesh: false, cam: false }); });
    // the fences stand on the edges that do not look at the rail
    const rail = n === 0 ? 'x0' : n === 1 ? 'x1' : 'z1'; const put = (x, z, yaw) => { many.add('Fence4', { x, y: 0, z, yaw, see: 46 }); many.add('Fence4', { p: V(x, -0.7, z), q: Q.setFromAxisAngle(V(0, 1, 0), yaw).multiply(HALF).clone(), see: 46 }); };
    for (let z = q.z0 + 2; z < q.z1; z += 4) { if (rail !== 'x0') put(q.x0 + 0.15, z, 0); if (rail !== 'x1') put(q.x1 - 0.15, z, 0); } for (let x = q.x0 + 2; x < q.x1; x += 4) { put(x, q.z0 + 0.15, PI / 2); if (rail !== 'z1') put(x, q.z1 - 0.15, PI / 2); } });

  // ----- the rail: everything that does not move is one mesh
  const L = [], B = (l, o = {}) => { const m = beam(THREE, FU, l, { step: low ? 2 : 1, ...o }); L.push(m); return m; }, S = T.S; D.points = {};
  for (const s of S) { if (s.k === 'arm') continue; if (s.ways.length < 2) { B(s.ways[0], s.k === 'L1' ? { from: 0 } : {}); continue; } s.ways.forEach((w, i) => { const gap = s.k === 'tail' && i ? T.gaps = [[52, 62], [86, 96]] : null; if (!gap) B(w, { from: 9, to: w.len - 9 }); else { let a = 9; for (const [u, v] of gap) { B(w, { from: a, to: u }); a = v; } B(w, { from: a, to: w.len - 9 }); } });
    const back = { p: s.to.p, q: s.to.q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), PI)) }, a = points(THREE, FU, { end: () => s.from }, { len: 9, turns: s.turns }), b = points(THREE, FU, { end: () => back }, { len: 9, turns: s.ends }); for (const q of [a, b]) { top.add(noCast(q.mesh)); q.now = 0.5; q.to = 0.5; q.set(0.5); } D.points[s.k] = [a, b]; for (const w of s.ways) for (const u of [9, w.len - 9]) { const o = w.at(u, 0); many.add('Collar', { p: o.p, q: o.q, see: 90 }); } }
  D.stops = []; P3.exits.forEach((deg) => { const a = deg * PI / 180, l = line(THREE, V(P3.pivot[0] + Math.sin(a) * P3.arm, MID, P3.pivot[1] + Math.cos(a) * P3.arm), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), a)).go(P3.run - P3.arm); B(l); const e = l.at(l.len, 0); { const o = l.at(6, 0), b = many.add('Buffer', { p: o.p, q: o.q, see: 110 }); b.show(false); D.stops.push(b); } many.add('Hoop', { p: l.at(l.len - 1, 0).p, q: e.q, far: 24, shy: 12.5 }); for (const s of [10, 32]) { const o = l.at(s, 0); many.add('Holder', { p: o.p, q: o.q }); } });
  { const one = new THREE.Mesh(mergeGeometries(L.map((m) => m.geometry)), L[0].material); one.receiveShadow = true; one.name = 'rail'; one.frustumCulled = false; top.add(noCast(one)); D.rail = one; D.beam = B; }
  D.arm = new THREE.Group(); { const m = beam(THREE, FU, line(THREE, V(0, 0, -P3.arm)).go(2 * P3.arm)); D.arm.add(noCast(m)); D.arm.position.set(P3.pivot[0], MID, P3.pivot[1]); top.add(D.arm); }
  // the two pieces of light in the tail's own rail
  D.bridges = T.gaps.map(([u, v]) => { const m = beam(THREE, FU, S[T.idx.tail].ways[1], { from: u, to: v }), g = m.geometry, k = g.attributes.aK, c = g.attributes.color, C = new THREE.Color(USE); for (let i = 0; i < k.count; i++) { k.setX(i, 7); c.setXYZ(i, C.r, C.g, C.b); } m.name = 'light'; top.add(noCast(m)); m.visible = false; return { m, u, v, on: 0, open: false }; });
  // posts, hoops
  for (const s of S) { if (s.k === 'arm') continue; for (const w of s.ways) for (let u = s.k === 'L1' ? 4 : 13; u < w.len - 6; u += 22) { const o = w.at(u, 0); many.add('Holder', { p: o.p, q: o.q }); } if (s.k === 'f0' || s.k === 'f1' || s.k === 'tail') { const o = s.ways[0].at(0.2, 0), q = s.from.q; many.add('Hoop', { p: o.p, q, far: 24, shy: 12.5 }); } }

  // ----- the gecko
  let ridden = ''; const K = D.gecko = gecko(THREE, LIB.gecko, { waggons: 1 }); top.add(K.root); noCast(K.root); K.live = true; K.root.traverse((m) => { if (m.isMesh) m.receiveShadow = true; });
  { const m = noCast(new THREE.Mesh(new THREE.CircleGeometry(0.98, 28).rotateX(-PI / 2).translate(0, 0.012, 0), FU.material('matt', { color: 0xf3dfb8 }))); m.receiveShadow = true; m.name = 'bowl'; K.N.Body1_load.add(m); }   // (a light floor in the bowl: the dark one looked like water)
  { const g = K.N.Rear; down.add(g); } D.lev = new THREE.Group(); D.lev.position.set(0, 1.86, 0.62); K.N.Rear.add(D.lev);
  // the tail's rail as it is on the flat underside
  const qi = HALF.clone().invert(); D.flatRail = (w) => ({ at(s, sd, out) { const o = T.at(s, -1, out, w); F.flat(-1, o.p); o.q.premultiply(qi); return o; } }); D.topRail = { at: (s, sd, out) => T.at(s, 1, out, 'a') };
  // simple shapes for its shadow
  D.shades = [['Head', 1], ['Body1', 1], ['Rear', 1]].map(([n]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8).scale(1.5, 0.8, 1.7).translate(0, 1.1, 0), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); m.castShadow = true; m.receiveShadow = false; m.userData.sh = 1; m.name = 'shade'; K.N[n].add(m); return m; });

  // ----- the two cities
  const pts = []; for (const s of S) { if (s.k === 'arm') { for (const d of P3.exits) for (let r = 0; r <= 90; r += 6) pts.push([P3.pivot[0] + Math.sin(d * PI / 180) * r, P3.pivot[1] + Math.cos(d * PI / 180) * r]); continue; } for (const w of s.ways) for (let u = 0; u <= w.len; u += 6) { const p = w.at(u, 0).p; pts.push([p.x, p.z]); } } for (const q of [P1, P2, P3]) for (let x = q.x0; x <= q.x1; x += 5) for (let z = q.z0; z <= q.z1; z += 6) pts.push([x, z]);
  const C0 = [-3, -30]; D.city = [5, 9].map((seed, i) => { const sg = i ? -1 : 1, A = city(THREE, LIB, { seed, n: low ? 9 : 13, near: 2, low, free: (x, z) => pts.every(([a, b]) => Math.hypot(a - C0[0] - x * sg, b - C0[1] - z) > 13) }); A.group.position.set(C0[0], MID - 38 * sg, C0[1]); if (i) A.group.rotation.z = PI; A.sg = sg; top.add(A.group); return A; });
  D.near = (one) => { D.city.forEach((A, i) => { A.mine.visible = A.light.visible = true; A.mine.traverse((m) => m.layers.set(one ? 0 : i + 1)); A.light.traverse((m) => m.layers.set(one ? 3 : 2 - i)); if (one) A.light.visible = false; }); K.halves(one ? null : { Head: 'a', Body1: 'a', Rear: 'b' }); D.one = one; ridden = ''; }; D.near(false);
  const lots = [], at = V(); D.seen = (o, side, see, shy = 0) => { lots.push({ o, side, see, shy, m: -1 }); return o; };   // (shy: not there for a lens that is nearer than that)
  let aimT = 0; D.perches = []; D.look = (dt) => { const L = window.TT.view(), one = L.length < 2; for (const b of D.perches) for (const g of [b.top, b.low]) { const d = g.nose.distanceTo((L.find((q) => q.who === (g === b.top ? 'a' : 'b')) || L[0]).cam.position); g.to = b.wait ? 0.45 : b.done && d < (g.to ? 18 : 22) ? 0 : 1; g.face.visible = !b.wait; if (g.k === g.to) continue; g.k = D.one || G.T < 0.5 ? g.to : g.k < g.to ? Math.min(g.to, g.k + dt / 0.35) : Math.max(g.to, g.k - dt / 0.35); const s = Math.max(0.001, sm(g.k)) * (g.s0 = g.s0 || g.body.s); g.scale.setScalar(s); g.updateMatrix(); g.body.s = s; g.body.move(g.at0); } many.update(dt, L.map((v) => v.cam)); if ((aimT -= dt) < 0) { aimT = 0.12;
    for (const l of lots) { F.world(l.side, at.copy(l.o.position)); let m = 0; for (const v of L) { const d = at.distanceTo(v.cam.position); if (d < l.see && d > l.shy) m |= one ? 1 : v.who === 'a' ? 2 : 4; } if (m !== l.m) { l.m = m; l.o.traverse((x) => { x.layers.mask = m; }); } } for (const b of D.perches) for (const g of [b.top, b.low]) { const w = g === b.top ? 'a' : 'b'; g.face.layers.mask = g.layers.mask & (D.one ? 1 : one ? (L[0].who === w ? 1 : 0) : w === 'a' ? 2 : 4); }   // (what is on a sign is only for the one on its side: the partner has to ask)
    // the gecko in its light form for whoever is far from it
    if (!D.one) { const near = {}; for (const [n, w] of [['Head', 'a'], ['Body1', 'a'], ['Rear', 'b']]) { K.N[n].getWorldPosition(at); if (w === 'b') F.world(-1, at.copy(K.N[n].position)); const v = L.find((q) => q.who === w) || L[0]; near[n] = at.distanceTo(v.cam.position) < (low ? 0 : 17) ? w : ''; } const k = Object.values(near).join(); if (k !== ridden) { ridden = k; K.halves(near); } } for (const v of L) { const A = D.city[one && D.one ? 0 : v.who === 'a' ? 0 : 1], p = v.cam.position; A.aim((p.x - C0[0]) * A.sg, p.z - C0[1]); if (D.one) D.city[1].aim(-(p.x - C0[0]), p.z - C0[1]); } } };
  return D;
}

// ---------- the pieces that move or belong to one task
// a pin through the floor: k = 1 out on top, 0 = out on the underside
export function pin(G, D, x, z, k, i) { const m = noCast(piece('Pin', D.side(1), x, MID, z)), p = { x, z, k, to: k, i, m, S: {} }, H = 2.48 / 2 - 0.35; m.receiveShadow = true; D.both(x, z, (s, fx, fz) => { const o = G.cyl({ x: fx, y: -2, z: fz, r: 0.72, h: 2.4, mesh: false, cam: false, safe: false }); G.mover(o, () => ({ y: H + s * 0.5 * (p.k - 0.5) - 2.4 })); p.S[s] = o.solid; }); p.draw = (j = 0) => { m.position.y = MID + 0.5 * (p.k - 0.5) + j; }; p.draw(); D.seen(m, 1, 60); return p; }
// a sign on its post, with a face; side 1 | -1, flat place
export function sign(D, s, x, z, yaw = PI, k = 1) { const g = noCast(piece('Sign', D.side(s), x, 0, z, yaw)), f = face(2.24, 1.2); g.scale.setScalar(k); g.getObjectByName('Sign_face').add(f); f.position.z = 0.012; g.face = f; return D.seen(g, s, 42); }
// a flower of light: open(0 … 1)
export function flower(D, mark, at, s = 1.7) { const g = noCast(LIB.flowers[mark].clone(true)), P = g.getObjectByName('Flower_petals'), I = g.getObjectByName('Flower_light'), h = V(0, 1.9 * s, 0); g.position.copy(at); g.scale.setScalar(s); D.side(1).add(g); D.seen(g, 1, s > 2 ? 200 : 62); const f = { g, mark, k: 0, to: 0, at: h.add(at), charge: 0, off: false, open(k) { P.scale.set(0.34 + 0.66 * k, 1.5 - 0.5 * k, 0.34 + 0.66 * k); I.scale.setScalar(0.45 + 0.55 * k); }, tick(dt) { f.k += cl(f.to - f.k, -dt * 2.4, dt * 2.4); const j = f.charge > 0 && f.k < 0.5 ? 0.22 * f.charge + 0.04 * Math.sin(D.T * 30) * f.charge : 0; f.open(sm(f.k) + j); }, move(p) { g.position.copy(p); f.at.set(p.x, p.y + 1.9 * s, p.z); } }; f.open(0); return f; }
// two perches foot to foot: the upper one shows its mark, the lower one the words for {b}
// b.wait = true as long as its question has not come: small and without a face, so that nobody reads what does not count yet.   b.done = true when its question is answered: then it folds away (0.35 s) before the lens is at it, and stands up again when the lens is far. Nobody drives through a sign, none goes out like a lamp
export function perch(D, p, yaw, s = 1.7) {
  const at = LIB.Perch.getObjectByName('Perch_face').position, W = [1, -1].map((sd) => { const g = new THREE.Group(), f = noCast(face(3.0, 3.0, true)), q = sd > 0 ? { x: p.x, z: p.z } : D.F.under(p.x, p.z); g.add(f); f.position.copy(at); f.position.z += 0.02; g.face = f; g.scale.setScalar(s); g.position.set(q.x, 3.4 * s - 1.2, q.z); g.rotation.y = sd > 0 ? yaw : -yaw; D.side(sd).add(g); g.updateMatrix(); const m = new THREE.Matrix4().multiplyMatrices(D.F.mat(sd), g.matrix), P = V(), Q = new THREE.Quaternion(); m.decompose(P, Q, V()); g.body = D.many.add('Perch', { p: P, q: Q, s, far: 34, see: 105, shy: 8 }); g.at0 = { p: P, q: Q }; g.nose = at.clone().applyMatrix4(m); g.k = g.to = 1; return D.seen(g, sd, 95, 8); }); const me = { top: W[0], low: W[1], done: false, wait: false, show(on) { for (const g of W) { g.visible = on; g.body.show(on); } } }; D.perches.push(me); return me; }
// a lamp for the hop: a ring on the floor
export function pad(G, D, s, x, z) { const g = new THREE.Group(); for (const [r, w] of [[0.62, 0.07], [0.95, 0.09]]) g.add(new THREE.Mesh(new THREE.RingGeometry(r - w, r + w, 36).rotateX(-PI / 2), FU.material('glow', { color: USE }))); g.position.set(x, 0.03, z); D.side(s).add(noCast(g)); g.visible = false; g.tick = (t) => { g.children[0].scale.setScalar(1 + 0.12 * Math.sin(t * 4)); g.children[1].scale.setScalar(1 + 0.08 * Math.sin(t * 4 - 1)); }; return g; }
// the flap in a hole: a round plate that turns over with what lies on it
export function flap(D, x, z) { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.CylinderGeometry(0.76, 0.76, 0.6, 28), FU.material('colour', { color: 0xf3efec })); g.add(m); for (const s of [1, -1]) { const r = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.64, 32).rotateX(-s * PI / 2).translate(0, s * 0.31, 0), FU.material('glow', { color: USE })); g.add(r); } g.position.set(x, MID, z); D.side(1).add(noCast(g)); return { g, x, z, t: -1, id: null }; }
// the big wheel with bars, for both sides
export function wheel(D) { const g = D.seen(noCast(piece('Spinner', D.side(1), P3.wheel[0], MID, P3.wheel[1])), 1, 75), grip = (n) => g.getObjectByName('Spinner_grip' + n); return { g, grip }; }
// a bar of light across the rail: two halves that slide into their posts. set(1) = shut.   side: -1 = for the one underneath, 1 = on top
export function bar(D, s, side = -1) {
  const o = D.track.at(s, side), g = new THREE.Group(), H = [1, -1].map((e) => { const q = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.34, 3.2, 14).translate(e * 3.3, 1.6, 0), FU.material('shell', { color: 0xf3efec })), b = new THREE.Mesh(new THREE.SphereGeometry(0.36, 14, 10).translate(e * 3.3, 3.3, 0), FU.material('glow', { color: CARE })), h = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 3.0, 4, 12).rotateZ(PI / 2).translate(-e * 1.65, 0, 0), FU.material('glow', { color: CARE })); h.position.set(e * 3.3, 2.5, 0); g.add(q, b, h); return h; });
  const f = side < 0 ? D.F.flat(-1, o.p.clone()) : o.p, d = V(0, 0, 1).applyQuaternion(o.q); g.position.copy(f); g.rotation.y = Math.atan2(side * d.x, d.z); D.side(side).add(noCast(g)); return { g, s, k: 1, set(k) { for (const h of H) h.scale.x = 0.03 + 0.97 * k; } };
}
// a ledge one cannot jump: the full width of a floor
export function ledge(G, D, s, x0, z, w) { const f = D.F.flat(s, V(x0, s > 0 ? 0 : -0.7, z)), g = new THREE.Group(), box = (a, h, d, r) => { const q = G.roundBox(a, h, d, r); q.computeBoundingBox(); return q.translate(0, -q.boundingBox.min.y, 0); }, m = new THREE.Mesh(box(w, 2.15, 2.2, 0.28), FU.material('shell', { color: 0xf3efec })), b = new THREE.Mesh(box(w + 0.03, 0.3, 2.24, 0.1), FU.material('colour', { color: 0x4fb53a })); b.position.y = 1.5; m.receiveShadow = true; g.add(m, b); g.position.set(f.x, 0, f.z); D.side(s).add(noCast(g)); m.receiveShadow = true; G.box({ x: f.x, y: 0, z: f.z, w, h: 2.15, d: 2.2, mesh: false, cam: true }); G.veil(g); Object.assign(G._veil[G._veil.length - 1], { x: f.x, y: 0, z: f.z, h: 2.6 }); return g; }   // (behind it the lens looks lower, so that the boards stay under his card: then the ledge stands before his legs and is not drawn in his picture. The place is the one on the flat sheet, there the lens is worked out: the underside stands elsewhere in the world)
// small lamps on posts beside the rail: list = [{ p }]
export function buds(D, list) { const n = list.length, X = new THREE.Matrix4(), I = (g, mat) => { const m = noCast(new THREE.InstancedMesh(g, mat, n)); m.frustumCulled = false; list.forEach((b, i) => m.setMatrixAt(i, X.makeTranslation(b.p.x, b.p.y, b.p.z))); D.side(1).add(m); return m; }, C = (c) => new THREE.Color(c); I(new THREE.CylinderGeometry(0.05, 0.12, 1.9, 5, 1, true).translate(0, -0.95, 0), FU.material('metal', { color: 0xdde0e8 })); const m = I(new THREE.SphereGeometry(0.34, 9, 6), FU.material('glow', { color: 0xffffff, own: true })); list.forEach((b, i) => m.setColorAt(i, C(USE))); return { m, list, lit(i) { m.setColorAt(i, C(WAY)); m.instanceColor.needsUpdate = true; } }; }
export { LIB, FU, THREE, noCast, piece, beam, line };
