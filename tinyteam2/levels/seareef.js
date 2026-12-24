// TINY TEAM 2 · planet 5 · BUBBLE OCEAN: what one sees of the reef (Coder 4, 24 Dec 2026). Models: ocean.glb (Blender A). Nothing here is a solid and nothing decides about the game: the place itself (what one stands on, walls, letters) is in sealand.js
// Two stretches of sand between hills in round steps (rose and violet: coral would turn red in the shade), corals and weeds at their feet, lamps beside the way; between them the deep valley for the boat, behind the last quay the deep sea of the whale.
import * as THREE from '/penalty/lib/three.module.min.js';
import { seaLight } from '/shared/future/sealight.js?v=1';
import { lightShade, thingShade } from './ziplook.js?v=4';
const PI = Math.PI, VIO = 0xa080f2, ROSE = 0xf9a2bc, COR = 0xff8a76, SUN = 0xffbe52, GRN = 0x2fae86, DEEP = -9;
export function land(G, D, H, K, P5) {
  const low = G.E.low; let n = 11; const R = () => { n = (n * 16807) % 2147483647; return n / 2147483647; }, pick = (L) => L[Math.floor(R() * L.length)], add = (name, x, y, z, o = {}) => H.add(name, { x, y, z, yaw: R() * 2 * PI, ...o });
  // what must stay free: letters, shells, platforms, lost Bips, the bell, gates, decks
  const FREE = [...P5.reefs.flatMap((r) => [...r.jelly.map(([x, , z]) => [x, z, 2.4]), ...r.clam.map(([x, z]) => [x, z, 2.6]), ...r.pads.map(([x, , z, w]) => [x, z, w * 0.8]), ...r.lifts.map(([x, z]) => [x, z, 2.2]), [0, r.organ, 6]]), ...P5.bips.map((b) => [b.x, b.z, 4.2]), [P5.bell.x, P5.bell.z, 2.6], ...P5.toys.map((t) => [t[1], t[2], 2.8])], free = (x, z, r = 0) => FREE.every(([a, b, c]) => Math.hypot(a - x, b - z) > c + r);
  // ---------- the sand: flat where one walks, waves beside it
  const sand = (z0, z1) => { for (let z = z0 + 8; z < z1 + 7; z += 16) { for (const x of [-8, 8]) H.add('seabed-flat', { x, z }); for (const s of [1, -1]) { H.add('seabed', { x: s * 24, z, yaw: s > 0 ? 0 : PI }); if (!low) H.add('seabed', { x: s * 40, z, yaw: s > 0 ? PI : 0 }); } } };
  sand(-38, 58); sand(152, 247); const way = (z0, z1) => { const m = Math.round((z1 - z0) / 8), e = (z1 - z0) / m; for (let i = 0; i < m; i++) H.add('sand-way', { x: 0, z: z0 + e * (i + 0.5), sz: e / 8 }); }; way(-2, 34); way(46.5, 49.5); way(158.5, 187); way(199, 233.5);
  // the deep: the valley of the boat, the sea of the whale
  const deep = (z0, z1) => { for (let z = z0 + 8; z < z1 + 7; z += 16) { for (const x of [-8, 8]) H.add('seabed', { x, y: DEEP, z, yaw: R() < 0.5 ? 0 : PI }); H.add('seabed-rise', { x: 16, y: DEEP, z }); H.add('seabed-rise', { x: -16, y: DEEP, z, yaw: PI }); } }; deep(58, 154); deep(247, low ? 300 : 327);
  // the steep sides of the harbours (one sees them from the boat and from the whale)
  for (const x of [-29, -14.6, 0, 14.6, 29]) { add('terrace-2', x, DEEP + 1.05, 159.2, { yaw: 0.1 * (R() - 0.5), color: Math.round(x / 14) % 2 ? ROSE : VIO }); add('terrace-2', x, DEEP + 1.05, 240.2, { yaw: PI + 0.1 * (R() - 0.5), color: Math.round(x / 14) % 2 ? VIO : ROSE }); }
  // ---------- the hills on both sides: a low one, a high one, never two of the same kind side by side
  const HILL = { 1: [7.2, 5.3], 2: [7.5, 7], 3: [8, 8], 4: [8.4, 11.6] }, side = (s, z0, z1, L) => { let z = z0, i = 0; while (z < z1) { const k = L[i % L.length], [hx, hz] = HILL[k]; z += hz; add('terrace-' + k, s * (14.1 + hx), -1.2 - 0.5 * R(), z, { yaw: (k === 4 ? PI / 2 : 0) + (R() < 0.5 ? 0 : PI) + 0.3 * (R() - 0.5), color: i % 2 ? ROSE : VIO }); z += hz - 1.6; i++; } };
  side(1, -26, 60, [2, 1, 3, 1, 4]); side(-1, -22, 62, [3, 1, 2, 4, 1]); side(1, 153, 246, [1, 3, 2, 1, 4]); side(-1, 153, 246, [2, 4, 1, 3, 1]);
  if (!low) for (const s of [1, -1]) for (let z = -16; z < 262; z += 25) { const v = z > 62 && z < 148; add(R() < 0.5 ? 'terrace-4' : 'terrace-3', s * (39 + 5 * R()), v ? -3 : -1.4, z + 6 * R(), { color: R() < 0.5 ? VIO : ROSE }); }
  for (const s of [1, -1]) for (let z = 0; z < 320; z += low ? 60 : 44) H.add(R() < 0.5 ? 'ridge-1' : 'ridge-2', { x: s * 64, y: -2, z, yaw: -s * PI / 2, color: s > 0 ? VIO : ROSE }); H.add('ridge-1', { x: 0, y: DEEP, z: 338, color: VIO, s: 1.4 });
  // the pillars in the valley, a coral on top of each
  P5.rocks.forEach(([x, , z, r, h], i) => { const k = h > 12 ? 4 : h > 8 ? 3 : 2, top = { 2: 7.8, 3: 10.4, 4: 15.6 }[k]; add('terrace-' + k, x, DEEP, z, { s: (r + 0.5) / (k === 4 ? 10 : 7.4), color: i % 2 ? ROSE : VIO }); add(['coral-dome', 'grass', 'coral-table-2'][i % 3], x, DEEP + top - 0.05, z, { s: i % 3 === 1 ? 1 : 0.42, color: [SUN, GRN, COR][i % 3] }); });
  // ---------- gates of coral one walks through: at the beginning, before the third reef
  H.add('coral-arch', { x: 0, y: 0, z: 2.5, color: ROSE }); H.add('coral-arch', { x: 0, y: 0, z: 204, color: SUN, yaw: PI });
  // ---------- at the feet of the hills
  const FOOT = [['coral-pipes-1', SUN], ['kelp-1', GRN], ['coral-table-1', COR], ['coral-fan', ROSE], ['kelp-2', GRN], ['coral-pipes-2', COR], ['coral-table-2', SUN], ['coral-dome', VIO], ['coral-pipes-3', ROSE], ['flower', SUN]], feet = (z0, z1, gap) => { for (const s of [1, -1]) { let i = s > 0 ? 0 : 4; for (let z = z0 + (s > 0 ? 0 : gap / 2); z < z1; z += gap * (0.8 + 0.4 * R())) { const [m, c] = FOOT[i++ % FOOT.length], x = s * (13.3 + 1.2 * R()); add(m, x, 0, z, { color: c, s: 0.85 + 0.3 * R(), yaw: m === 'coral-fan' ? s * PI / 2 + 0.4 * (R() - 0.5) : R() * 2 * PI }); if (R() < 0.75) add(R() < 0.5 ? 'stones-1' : 'stones-2', x - s * 0.6, 0, z + 2.2, { color: VIO, s: 0.6 + 0.4 * R() }); for (let j = 0; j < (low ? 1 : 3); j++) { const gx = s * (11.7 + 1.6 * R()), gz = z + gap * (R() - 0.5); if (free(gx, gz, -1.4)) add('grass', gx, 0, gz, { color: j ? GRN : SUN, s: 0.7 + 0.5 * R() }); } } } };
  feet(-14, 56, low ? 4.8 : 4.1); feet(158, 245, low ? 4.8 : 4.1);
  // islands of coral beside the way, where nothing else stands
  for (let z = -8, i = 0; z < 240; z += low ? 9 : 7, i++) { if (z > 44 && z < 160) continue; const s = i % 2 ? 1 : -1, x = s * (9.6 + 1.6 * R()); if (!free(x, z, 0.6)) continue; const [m, c] = FOOT[(i * 7 + 3) % FOOT.length]; add(m, x, 0, z, { color: c, s: 0.55 + 0.2 * R(), yaw: m === 'coral-fan' ? s * PI / 2 : R() * 6 }); add('grass', x - s * 0.8, 0, z + 1, { color: GRN }); add('stones-1', x + s * 0.4, 0, z - 1, { color: ROSE, s: 0.5 }); }
  // in the deep, below the boat: big soft shapes
  for (let z = 64, i = 0; z < 150; z += low ? 10 : 8, i++) { const s = i % 2 ? 1 : -1; add(FOOT[(i * 3) % 9][0], s * (11 + 5 * R()), DEEP, z, { color: FOOT[(i * 3) % 9][1], s: 1.5 + 0.5 * R() }); if (!low) add('kelp-' + (1 + i % 2), -s * (12 + 4 * R()), DEEP, z + 3, { color: GRN, s: 1.4 }); }
  // lamps beside the way, never right before a letter
  const LET = P5.reefs.flatMap((r) => [...r.jelly.map(([x, , z]) => [x, z]), ...r.clam]), before = (x, z) => LET.some(([a, b]) => Math.abs(a - x) < 2 && z < b + 1 && z > b - 7.5);
  const lamps = (z0, z1) => { for (let z = z0, i = 0; z < z1; z += 8.5, i++) { const s = i % 2 ? 1 : -1; for (const x of [s * 4.7, s * 5.6, s * 6.4, s * 10.8, -s * 4.7, -s * 5.6]) if (free(x, z, -0.9) && !before(x, z)) { add('lampweed', x, 0, z, { yaw: s > 0 ? PI : 0, color: SUN }); break; } } }; lamps(1, 40); lamps(159, 238);
  // small things that roll away from the feet
  if (G.scatter) for (const [z, d] of [[14, 30], [172, 30], [220, 26]]) { const S = G.scatter({ shapes: ['star', 'ball'], colors: [0xffbe52, 0xf9a2bc, 0xfff1dc, 0xa080f2], r: 0.13 }); S.fill({ x: 0, y: 0.02, z, w: 21, d, n: low ? 24 : 46, h: 0.1 }); }
  // far away the lightest form is enough, and in the blue nobody sees the small things: from how many metres on
  const TWIN = [[/^terrace/, 38], [/^(coral|kelp|flower)/, 30], [/^(seabed|sand)/, 44]], twins = []; for (const h of [...H.all]) { const t = TWIN.find(([r]) => r.test(h.name)); if (!t || low || !H.scene.getObjectByName(h.name + '-low')) continue; const l = H.add(h.name + '-low', { x: h.x, y: h.y, z: h.z, yaw: h.yaw, sx: h.sx, sz: h.sz, color: h.color }).show(false); twins.push([h, l, t[1]]); }
  lightShade(H, 1, 0.02, /^(coral|kelp|flower|terrace)/); thingShade(H); sight(H, twins, low);
  // the light: a net that creeps over the sand, the bright roof, rays
  D.sea = seaLight({ roof: 26, y: 0.1, x: 0, w: 15.6, z: [[-30, 57], [153, 246]], low }); G.add(D.sea.root);
}
// what no lens sees is not drawn (the kit measures with a ball round the whole piece, here it is his real box), what is too far for its size neither
const GONE = [[/^grass/, 27], [/^stones/, 44], [/^flower/, 52], [/^lampweed/, 62], [/^(coral|kelp)/, 74], [/^sand/, 74], [/^(terrace|seabed)/, 100], [/^ridge/, 150]];
export function sight(H, twins, low) {
  const s0 = H.sort, fr = [new THREE.Frustum(), new THREE.Frustum()], m4 = new THREE.Matrix4(), T = new Map(twins.map(([h, l, at]) => [h, { l, at }])), L = H.all.filter((h) => !/-low$/.test(h.name) && h.name !== 'fish').map((h) => ({ h, b: new THREE.Box3().copy(h.p.box).applyMatrix4(h.m).expandByScalar(2), t: T.get(h), gone: (GONE.find(([r]) => r.test(h.name)) || [0, 90])[1] * (low ? 0.9 : 1), was: true, off: false, lite: false }));
  H.sort = (cams) => { const n = Math.min(2, cams.length); if (!n) return s0(cams); for (let i = 0; i < n; i++) { cams[i].updateMatrixWorld(); fr[i].setFromProjectionMatrix(m4.multiplyMatrices(cams[i].projectionMatrix, cams[i].matrixWorldInverse)); }
    for (const q of L) { const h = q.h; q.was = h.seen; if (!h.seen) continue; let d = 1e9, on = false; for (let i = 0; i < n; i++) { const e = q.b.distanceToPoint(cams[i].position); if (e < d) d = e; on = on || fr[i].intersectsBox(q.b); } q.off = d > q.gone + (q.off ? -2 : 0); on = on && !q.off; if (q.t) { q.lite = d > q.t.at + (q.lite ? -2 : 0); q.t.l.seen = on && q.lite; on = on && !q.lite; } h.seen = on; }
    s0(cams); for (const q of L) { q.h.seen = q.was; if (q.t) q.t.l.seen = false; } };
}
// (the light shadow shape lies behind the fine one in the same geometry: ziplook.js. New drawings of the kit learn it here, call it after every H.update)
export function shade(H) { if (H.nHook === H.root.children.length) return; H.nHook = H.root.children.length; for (const m of H.root.children) { const g = m.geometry, c = g && g.userData.cut; if (/kit_(sand|seabed|ridge|grass)|-low/.test(m.name)) m.castShadow = false; if (!c || m.userData.cut) continue; m.userData.cut = c; const a = m.onBeforeShadow, r = m.onBeforeRender; m.onBeforeShadow = () => { a(); g.setDrawRange(c, 1e9); }; m.onBeforeRender = () => { r(); g.setDrawRange(0, c); }; } }
