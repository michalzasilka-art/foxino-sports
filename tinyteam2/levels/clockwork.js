// TINY TEAM 2 · planet 8 · THE GRUMPY CLOCKWORK: the PLACE and HIM (Coder 1, 24 Dec 2026). The rules are in p8.js, the questions in clockwords.js, the films in clockfilm.js. He himself and all the pieces of the book: Blender D (clock.glb with shared/future/grump.js, clockset.glb).
// Both walk to +z. +x = left in the picture = {a} = RED = his short hand; -x = right = {b} = BLUE = his long hand.
//   z -76 .. -64  start      -62 .. -42  three loose wheels that turn the wrong way round      -41 .. -26  the platform with the word gate (-31)
//      -26 .. -2  THE BOOK: a floor in two halves (fold.js)      -2 .. 14  his round stand; he stands on (0, 0, 6) and looks to -z. The wheel round his waist (y 4.55) is the place before his face
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import * as FUTURE from '/shared/future/future.js?v=1';
import { loadKit, makeKit } from '/shared/future/kit.js?v=2';
import { makeFold } from '/shared/future/fold.js?v=2';
import { grump } from '/shared/future/grump.js?v=1';
import { makeSide } from './clockside.js?v=2';
import { makeFireworks } from '/shared/future/fireworks.js?v=1';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, k) => a + (b - a) * k, here = (f) => new URL(f, import.meta.url).href, no = { mesh: false, cam: false };
export const RED = 0xe0342a, BLUE = 0x2f62e0, GOLD = 0xf2b632, PEARL = 0xf4efe4, NIGHT = 0x26308f;
export const COL = { green: 0x2fae62, orange: 0xff8a1e, purple: 0x7d55e0, pink: 0xff6fb0 };
export const PLACES = {
  start: { a: { x: 3, y: 0, z: -71.6 }, b: { x: -3, y: 0, z: -71.6 }, yaw: 0 }, loose: [[0.9, -59.9, -0.42], [-0.9, -52.65, 0.5], [0.3, -45.35, -0.55]],   /* loose = the three wheels on the way: x, z, how fast */
  van: { x: 8.6, y: 1.2, z: -68, yaw: -2.2 }, z0: -26, z1: -2, gate: -31, bell: { x: 4.6, y: 0, z: -38.4 },
  him: { x: 0, y: 0, z: 6 }, deck: { y: 4.55, r: 3.75, wheel: 2.2, z: 3.95, stand: 3.05 }, page: { x: 5, z: -5.2, gong: 2 }, side: 4.5, fence: -8.6, box: -12.6, jelly: { x: 3.2, z: -0.4 },
  bips: [{ x: -5, y: 0, z: -67, yaw: 0.6 }, { x: -5.4, y: 0, z: -38, yaw: PI / 2 }, { x: 5.6, y: 0, z: -28.4, yaw: -PI / 2 }, { x: 12.2, y: 0, z: -17, yaw: -PI / 2 }, { x: -12.2, y: 0, z: -9, yaw: PI / 2 }],
};
const P0 = PLACES; let RAW = null, KITS = null, SET = null, SIDE = null;
export async function load(G) { const low = G.E.low, gl = (f) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(here(f)), [g, s, d, k] = await Promise.all([RAW || gl('../models/clock.glb?v=1'), SET || gl('../models/clockset.glb?v=1'), SIDE || gl('../models/clockside.glb?v=1'), loadKit({ low, accent: GOLD, ground: 0xe6def2 })]); RAW = g; SET = s; SIDE = d; KITS = [makeKit(s.scene, { low, accent: GOLD, ground: 0xf6e4c1 }), k, makeKit(d.scene, { low, accent: GOLD, ground: 0xf6e4c1 })]; }

// ---------- HIM. b.mood = one of FEEL; b.clock = null (his moustache does what the feeling says) or { h, m } (what the two have set); b.act('stamp') …; b.update(dt, T) once in every picture
// While the sheet is folded every lens sees him upright at the end of its own page (b.folds)
export function makeHim(G, D) {
  const s = RAW.scene.clone(true); FUTURE.fit(s, { one: true }); const g = grump(THREE, s), low = G.E.low, H = new THREE.Group(); H.position.set(P0.him.x, P0.him.y, P0.him.z); H.rotation.y = PI; H.add(g.root); G.add(H);
  const clean = JSON.parse(JSON.stringify(g.p)), copy = (a, b) => { for (const n in b) if (Array.isArray(b[n])) for (let i = 0; i < b[n].length; i++) a[n][i] = b[n][i]; else a[n] = b[n]; }, A = {}, L = []; g.root.traverse((m) => { if (m.isMesh) L.push({ m, own: new THREE.Matrix4(), cast: m.castShadow }); });
  const b = { g, H, mood: 'grumpy', rate: 6, clock: null, H1: 8.33, M1: 20, h: 8.33, m: 20, look: null, hop: 0, laugh: 0, dance: 0, bend: 0, bow: 0, A, act(n, o = {}) { A[n] = { t0: G.T, ...o }; }, age: (n) => (A[n] ? G.T - A[n].t0 : 1e9),
    // the hands run to this time: back = the wrong way round (when he shakes his head and makes a mess of it)
    set(h, m, back = false) { const mod = (a, n) => ((a % n) + n) % n, H0 = h + m / 60; b.clock = true; if (back) { b.H1 = b.h - mod(b.h - H0, 12) - 12; b.M1 = b.m - mod(b.m - m, 60) - 60; } else { let d = mod(H0 - b.H1, 12); if (d > 9) d -= 12; b.H1 += d; b.M1 += mod(m - b.M1, 60); } },
    spot: (n) => g.spot(n), at: (n, v) => g.joint(n).localToWorld(v), folds: null, extra: [] };
  const X = new THREE.Matrix4(), R = new THREE.Matrix4(), S = new THREE.Matrix4();
  // everything that stands with him (his stand too) looks upright in both pictures
  const upright = (q, live = false) => { const m = q.m, was = m.onBeforeRender; m.onBeforeRender = (r, sc, cam, ...z) => { const F = b.folds, a = F && F.k > 0.001 ? cam.userData.turn ?? 0 : 0; if (a) m.matrixWorld.multiplyMatrices(X.multiplyMatrices(R.makeRotationZ(a), S.makeTranslation(Math.sign(a) * P0.side * F.k, 0, 0)), q.own); else if (!live) m.matrixWorld.copy(q.own); was.call(m, r, sc, cam, ...z); }; }; for (const q of L) upright(q);
  b.with = (o) => { o.updateMatrixWorld(true); o.traverse((m) => { if (m.isMesh) { const q = { m, own: m.matrixWorld.clone(), cast: m.castShadow, still: true }; upright(q); L.push(q); m.matrixAutoUpdate = false; } }); return o; };
  // the same for a whole tree with things in it that move
  const LIVE = []; b.live = (o) => { const l = []; o.traverse((m) => { if (m.isMesh) { const q = { m, own: new THREE.Matrix4(), cast: m.castShadow, still: true, wide: !m.frustumCulled }; upright(q, true); L.push(q); l.push(q); } }); LIVE.push({ o, l }); return o; };
  let folded = false;
  b.update = (dt, T) => {
    const p = g.p, k = 1 - Math.exp(-dt * b.rate); copy(p, clean); g.feel(b.mood, k); p.skirt = 0; copy(clean, p);
    // the time
    const e = 1 - Math.exp(-dt * 7); b.h += (b.H1 - b.h) * e; b.m += (b.M1 - b.m) * e; if (b.clock) { p.m = ((b.m % 60) + 60) % 60; p.h = b.h - p.m / 60; } else { b.H1 = b.h = p.h + p.m / 60; b.M1 = b.m = p.m; }
    if (b.mood === 'dizzy') { p.swirl += T * 200; p.stars = T * 160; } p.cog = -T * 30; p.key = -T * 14;
    // he breathes, he sleeps, he stamps, he hops, he laughs, he dances
    const br = Math.sin(T * (b.mood === 'sleepy' ? 1.5 : 2.4)); p.y += 0.03 * br; p.neck += 0.02 * br; if (b.mood === 'sleepy') p.nod += 3 * br;
    { const t = b.age('stamp'), s = (A.stamp || {}).side || 'L'; if (t < 1.4) { const u = t < 0.55 ? sm(t / 0.4) : t < 0.68 ? 1 - (t - 0.55) / 0.13 : 0, d = t > 0.68 ? Math.exp(-(t - 0.68) * 5) * Math.cos((t - 0.68) * 22) : 0, f = p['foot' + s]; f[1] += 2.1 * u; f[2] += 0.8 * u; p['toe' + s] += 14 * u; p.roll += (s === 'L' ? -1 : 1) * 5 * u; p.y -= 0.28 * d; p.neck -= 0.12 * d; for (let i = 0; i < 2; i++) p.bell[i] += 14 * d; } }
    { const t = b.age('throw'); if (t < 0.9) { const u = Math.sin(PI * cl(t / 0.9)); p.door = Math.max(p.door, sm(t / 0.15)); p.lean += -5 + 10 * sm(t / 0.35) * u; p.bell[0] += 10 * u; p.bell[1] += 10 * u; } }
    { const t = b.age('no'); if (t < 1.1) p.turn += 24 * Math.sin(t * 15) * (1 - t / 1.1); } { const t = b.age('yes'); if (t < 1) p.nod += 12 * Math.sin(t * 13) * (1 - t); }
    { const t = b.age('hit'); if (t < 0.8) { const d = Math.exp(-t * 5) * Math.sin(t * 24); p.lean -= 5 * d; p.y -= 0.1 * Math.abs(d); p.door = Math.max(p.door, 1 - t); } }
    { const t = b.age('ring'); if (t < 1.6) { const d = Math.exp(-t * 2.2); p.ham += 38 * Math.sin(t * 34) * d; p.bell[0] += 9 * Math.sin(t * 40) * d; p.bell[1] -= 9 * Math.sin(t * 40) * d; } }
    if (b.hop > 0) { const w = b.hop, q = b.feet(T); ['L', 'R'].forEach((k, i) => { const f = p['foot' + k], u = q[i] * w; f[1] += 1.35 * u; f[2] += 0.4 * u; p['toe' + k] += 18 * u; p.roll += (i ? 1 : -1) * 5 * u; }); p.y += 0.22 * Math.abs(Math.sin(T * PI / 1.3)) * w; p.bell[0] += 8 * Math.sin(T * 9) * w; p.bell[1] += 8 * Math.sin(T * 9 + 1) * w; }
    if (b.laugh > 0) { const w = b.laugh, d = Math.sin(T * 21); p.y += 0.12 * d * w; p.nod += (-7 + 4 * d) * w; p.tilt += 7 * Math.sin(T * 5) * w; p.neck += 0.06 * d * w; p.bell[0] += 12 * Math.sin(T * 26) * w; p.bell[1] += 12 * Math.sin(T * 26 + 2) * w; for (const k of ['L', 'R']) p['hand' + k][1] += 0.5 * d * w; }
    if (b.dance > 0) { const w = b.dance, t = T * PI * (b.beat || 1), s = Math.sin(t), c = Math.abs(Math.cos(t)); p.x += 0.5 * s * w; p.roll += 6 * s * w; p.tilt -= 8 * s * w; p.y += 0.3 * c * w; p.wing = 40 + 32 * Math.sin(T * 9); p.handL[1] += 1.3 * s * w; p.handR[1] -= 1.3 * s * w; p.footL[1] = 0.8 * Math.max(0, s) * w; p.footR[1] = 0.8 * Math.max(0, -s) * w; p.toeL = 26 * Math.max(0, s) * w; p.toeR = 26 * Math.max(0, -s) * w; p.skirt = 14 * s * w; }
    /* he bends down over them (b.bow = how far he shall, b.bend = how far he is) */ b.bend += cl(b.bow - b.bend, -dt / 0.7, dt / 0.5); if (b.bend > 0.001) { const w = sm(b.bend); p.lean += 14 * w; p.z += 2.7 * w; p.y -= 0.45 * w; p.nod += 6 * w; for (const k of ['L', 'R']) { p['foot' + k][2] += 2 * w; p['hand' + k][2] += 2.6 * w; } }
    if (b.look) { p.look[0] = mix(p.look[0], b.look[0], 0.8); p.look[1] = mix(p.look[1], b.look[1], 0.8); }
    if (b.pose) b.pose(p, T);   /* (a film has the last word) */
    H.updateMatrixWorld(true); g.set(); for (const q of L) if (!q.still) q.own.copy(q.m.matrixWorld); if (b.folds && b.folds.k > 0.001) for (const { o, l } of LIVE) { o.updateMatrixWorld(true); for (const q of l) q.own.copy(q.m.matrixWorld); }
    const f = !!(b.folds && b.folds.k > 0.001); if (f !== folded) { folded = f; for (const q of L) { q.m.frustumCulled = !f && !q.wide; q.m.castShadow = q.cast && !f; } }
  };
  for (const q of L) { q.wide = !q.m.frustumCulled; }
  // help: the figures of a time glow softly on his face, red for the short hand, blue for the long one:  b.hint([h, m])  h = figure 1 .. 12, m = minutes · b.hint(null)
  const soft = (r0, r1, r2) => { const n = 28, P = [], C = [], I = []; for (const [r, a] of [[r0, r0 ? 0 : 0.95], [r1, 0.95], [r2, 0]]) for (let i = 0; i <= n; i++) { const u = i / n * 2 * PI; P.push(r * Math.cos(u), r * Math.sin(u), 0); C.push(1, 1, 1, a); } for (let k = 0; k < 2; k++) for (let i = 0; i < n; i++) { const a = k * (n + 1) + i, c = a + n + 1; I.push(a, c, a + 1, a + 1, c, c + 1); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); o.setIndex(I); return o; };
  const HINT = [[soft(0, 0.42, 0.95), 0xff3b2e], [soft(0.62, 0.86, 1.2), 0x2f6bff]].map(([o, color], i) => { const m = new THREE.Mesh(o, new THREE.MeshBasicMaterial({ color, vertexColors: true, transparent: true, opacity: 0, depthWrite: false })); m.visible = false; m.renderOrder = 2 + i; m.userData.noCast = true; g.joint('at_12').add(m); const q = { m, own: new THREE.Matrix4(), cast: false }; upright(q); L.push(q); return m; }); let hint = null, hk = 0;
  b.hint = (t) => { if (t) { hint = t; const f = [t[0], t[1] / 5 || 12]; HINT.forEach((m, i) => { const at = g.joint('at_' + f[i]); if (m.parent !== at) at.add(m); m.scale.setScalar(i && f[0] !== f[1] ? 0.9 : 1); }); } b.hinted = !!t; }; b.hinted = false;
  b.glow = (dt, T) => { hk += cl((b.hinted ? 1 : 0) - hk, -dt / 0.5, dt / 0.9); HINT.forEach((m) => { m.visible = hk > 0.01; m.material.opacity = sm(hk) * (0.72 + 0.28 * Math.sin(T * 3.2)); }); };
  // hopping from foot to foot: [how far the left one is up, the right one] (glued ones stay down)
  b.glued = [false, false]; b.feet = (T) => { const u = (T / 1.3) % 2, f = (v) => (v > 0 && v < 0.62 ? Math.sin(PI * v / 0.62) : 0); return [b.glued[0] ? 0 : f(u), b.glued[1] ? 0 : f(u - 1)]; };
  let far = -1; b.far = (cams) => { let d = 1e9; for (const c of cams) d = Math.min(d, Math.hypot(c.position.x, c.position.z - 6)); const f = d > (low ? 34 : 46) + (far === 2 ? -3 : 0) ? 2 : d > (low ? 9 : cams.length > 1 ? 17 : 24) + (far === 1 ? -1.5 : 0) ? 1 : 0; if (f !== far) { far = f; g.far(f); } };
  return b;
}

// all things that move are trees of their own (K.thing); each hangs in the half of the book it stands on
export function place(G, D) {
  const low = G.E.low, [K, K2, K3] = KITS, F = D.F = makeFold({ THREE, K, z0: P0.z0, z1: P0.z1, tape: false, flaps: false }); D.K = K; D.K2 = K2; const len = P0.z1 - P0.z0, mid = (P0.z1 + P0.z0) / 2, half = (o, s) => { F.group(s).add(o); return o; }, far = (n, cast = false) => { const o = SET.scene.getObjectByName(n).clone(true); o.position.set(0, 0, 0); return FUTURE.fit(o, { one: true, cast }); }, put = (o, x, y, z, s = 0) => { o.position.set(x, y, z); return s ? half(o, s) : G.add(o); }; G.add(F.group(1)); G.add(F.group(-1));
  const slab = (x, z, w, d) => { K2.floor({ x, y: 0, z, w, d }); G.box({ x, y: -1, z, w, h: 1, d, ...no }); };
  slab(0, -70, 14, 12); slab(0, -33.5, 14, 15);
  // the book: solid, with walls nobody sees; at its end his round stand
  G.box({ x: 0, y: -1, z: mid, w: 29, h: 1, d: len + 0.4, ...no }); for (const s of [1, -1]) { G.box({ x: s * 14.3, y: 0, z: mid, w: 0.8, h: 7, d: len, ...no }); G.box({ x: s * 10.7, y: 0, z: P0.z0 - 0.4, w: 7.4, h: 7, d: 0.8, ...no }); }
  G.cyl({ x: 0, y: -1, z: P0.him.z, r: 8.4, h: 1, ...no }); G.cyl({ x: 0, y: 0, z: P0.him.z, r: 3.1, h: 4.1, ...no }); G.cyl({ x: 0, y: 4.25, z: P0.him.z, r: 3.95, h: 0.3, ...no }); G.box({ x: 0, y: 4.9, z: P0.him.z, w: 7.4, h: 7.6, d: 2.9, ...no });
  const him = D.him = makeHim(G, D); him.folds = F; { const m = D.stand = far('stand'); m.position.set(P0.him.x, 0, P0.him.z); G.add(m); him.with(m); }
  // the loose wheels on the way: they turn the wrong way round, who stands on one goes along
  const big = him.g.wheels[2]; D.loose = P0.loose.map(([x, z, v], i) => { const n = big.clone(true); n.position.set(x, 0, z); G.add(n); return G.ride(n, { w: 6.2, d: 6.2, oval: true, move(t) { n.position.set(x, 0.1 * Math.sin(t * 1.3 + i * 2), z); n.rotation.y = v * t; } }); }); for (const w of him.g.wheels) if (w.parent) w.removeFromParent();
  // the two wheels for his hands: one pair on his waist, one pair on the pages; the gongs
  const make = (k, x, y, z, side) => { const g = new THREE.Group(), c = k === 'h' ? RED : BLUE, p = K.thing('crank', { colour: c }), w = K.thing('lost-wheel', { colour: c }); w.position.set(0, 0.8, 0); p.position.y = -0.25; for (const n of ['crank-step', 'crank-far-step']) { const q = p.getObjectByName(n); if (q) q.visible = false; } g.add(p, w); put(g, x, y, z, side); return { k, x, y, z, g, w, p, spin: 0, a: 0 }; }, bell = (x, y, z, side) => { const g = K.thing('gong', {}); put(g, x, y, z, side); return { x, y, z, g, top: g.getObjectByName('gong-bell'), t: 9 }; };
  { const d = P0.deck, p = P0.page; D.deck = { h: make('h', d.wheel, d.y, d.z), m: make('m', -d.wheel, d.y, d.z), bells: [bell(0, d.y, d.z - 0.35)], y: d.y }; D.page = { h: make('h', p.x, 0, p.z, 1), m: make('m', -p.x, 0, p.z, -1), bells: [bell(p.gong, 0, p.z, 1), bell(-p.gong, 0, p.z, -1)], y: 0 }; for (const q of [D.page.h, D.page.m]) G.cyl({ x: q.x, y: 0, z: q.z + 0.1, r: 0.35, h: 1.1, ...no }); }
  // the golden fences over both pages, three cuckoo boxes before each (clockwords.js puts them there)
  D.fence = [1, -1].map((s) => { const m = K.thing('fence', {}); if (s < 0) m.rotation.y = PI; put(m, 0, -3, P0.fence, s); const b = G.box({ x: s * 7, y: -9, z: P0.fence, w: 14, h: 3, d: 0.5, ...no }); return { s, m, b, up: 0, to: 0 }; });
  // the ring of the sky behind him: the sun and the moon run on it, backwards as long as he is grumpy
  { const g = D.sky = new THREE.Group(), r = D.skyRun = new THREE.Group(), one = (n, x, y, z, s, to = g) => { const m = far(n); m.position.set(x, y, z); m.scale.setScalar(s); to.add(m); return m; }; one('sky-ring', 0, 0, 0, 1); one('sky-sun', 0, 20, -0.8, 1, r); const mo = one('sky-moon', 0, -20, -0.8, 1.15, r); mo.rotation.z = PI; g.add(r); D.cogs = [one('sky-wheel-1', 23, -9, 3, 1), one('sky-wheel-2', -26, -14, 6, 1), one('sky-wheel-1', -20, 15, 5, 0.8)]; g.scale.setScalar(1.35); g.position.set(0, 10, 62); G.add(g); D.skyV = -0.12; D.skyA = 0.7; }
  // the pages are the face of a giant clock: rings and minutes round him, painted a hair above the paper
  { const R = [[13.2, 13.5, 'gold'], [15.4, 15.52, 'gold'], [22.4, 22.7, 'gold'], [24.6, 24.72, 'gold'], [31.6, 31.9, 'gold'], [33.8, 33.92, 'gold']], quad = (L, a) => { for (const i of [0, 1, 2, 0, 2, 3]) L.push(a[i][0], 0.014, a[i][1]); }, inside = (x, z) => z > P0.z0 + 0.1 && z < P0.z1 - 0.1 && Math.abs(x) < 13.3 && Math.abs(x) > 0.62;
    const H = { 1: { gold: [], blue: [] }, '-1': { gold: [], blue: [] } }, at = (r, a) => [r * Math.sin(a), P0.him.z - r * Math.cos(a)];
    const add = (c, p) => { const s = Math.sign(p[0][0]); if (p.every((q) => inside(q[0], q[1]) && Math.sign(q[0]) === s)) quad(H[s][c], p); };
    for (const [r0, r1, c] of R) for (let i = -48; i < 48; i++) { const a = i * PI / 96, b = (i + 1) * PI / 96; add(c, [at(r0, a), at(r0, b), at(r1, b), at(r1, a)]); }
    for (const r of [13.5, 22.7, 31.9]) for (let i = -14; i <= 14; i++) { const a = i * PI / 30, big = i % 5 === 0, w = (big ? 0.17 : 0.07) / r, l = big ? 1.5 : 0.9; add(big ? 'blue' : 'gold', [at(r + 0.2, a - w), at(r + 0.2, a + w), at(r + 0.2 + l, a + w), at(r + 0.2 + l, a - w)]); }
    for (const s of [1, -1]) for (const c of ['gold', 'blue']) { const L = H[s][c]; if (!L.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(L, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(L.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); const m = new THREE.Mesh(g, FUTURE.material('matt', { color: c === 'gold' ? 0xf0b840 : 0x6f7fe0 })); m.userData.noCast = true; m.receiveShadow = true; half(m, s); } }
  D.side = makeSide(G, D, K3, SET);
  // the fireworks: one drawing for all of them
  D.fw = makeFireworks({ low }); G.add(D.fw.mesh);
  return F;
}
