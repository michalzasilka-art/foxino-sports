// TINY TEAM · the powers as small friends made of light (23 Dec 2026, Coder 1): a fire spirit, an ice spirit, a honey spirit, a wind spirit. Each has two eyes and floats at the shoulder of its player, half asleep;
// when he uses his power it is big and awake, flies to the thing he works on and round it. The light of the level itself is G.mag (look.js).
//   const S = spirit(G, 'fire' | 'ice' | 'honey' | 'wind', { who: 'a', size: 1 });  in build()
//   S.update(rdt, on, at);  in draw(): on = he works, at = { x, y, z, r } what he works on (or null) · S.pos = where it is (flames and frost start there)
import * as THREE from '/penalty/lib/three.module.min.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js?v=2';
import { material } from './look.js?v=5';
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));

const LOOKS = {
  fire: { side: [[-0.2, -0.06, 0.6, 0.42], [0.21, -0.02, 0.5, -0.5], [0.02, 0.02, 0.62, 0, -0.16]], bend: 0.5, body: [0xffd25a, 0xff7a1c, 0xe0301c], halo: 0xff8a2a, light: 0xff8a34, eyes: 0x5a1c10, spark: 0xffc05a, pts: [[0.001, -0.3], [0.17, -0.25], [0.29, -0.1], [0.3, 0.04], [0.22, 0.2], [0.1, 0.38], [0.001, 0.56]] },
  ice: { side: [[-0.24, -0.1, 0.5, 0.6], [0.24, -0.1, 0.5, -0.6], [0, 0.1, 0.55, 0, -0.2]], body: [0x9ad4ff, 0x5aaeff, 0x2458e8], halo: 0x6fb8ff, light: 0x7fc0ff, eyes: 0x1c2a66, spark: 0xbfe4ff, pts: [[0.001, -0.42], [0.2, -0.14], [0.29, 0.06], [0.25, 0.2], [0.12, 0.32], [0.001, 0.46]] },
  honey: { side: [], body: [0xffb428, 0xff8a10, 0xd45a00], self: 1.45, halo: 0xffb02c, light: 0xffb040, eyes: 0x4a2408, spark: 0xffd06a, pts: [[0.001, -0.3], [0.22, -0.26], [0.32, -0.08], [0.28, 0.12], [0.16, 0.3], [0.05, 0.46], [0.001, 0.52]] },
  wind: { side: [[-0.2, 0.12, 0.45, 1.1], [0.2, -0.1, 0.45, -1.1]], bend: 0.7, body: [0xe0d2ff, 0xb09aff, 0x7a62f0], self: 1.2, halo: 0xa898ff, light: 0xb0a0ff, eyes: 0x2c1c5a, spark: 0xe0d4ff, pts: [[0.001, -0.34], [0.1, -0.3], [0.24, -0.12], [0.3, 0.06], [0.24, 0.24], [0.1, 0.34], [0.001, 0.36]] },
};
export function spirit(G, kind, o = {}) {
  const L = LOOKS[kind], w = o.who || 'a', side = o.side ?? (w === 'a' ? 1 : -1), g = new THREE.Group(), n = kind === 'ice' ? 6 : 14, shape = () => { const q = new THREE.LatheGeometry(L.pts.map(([r, y]) => new THREE.Vector2(r, y)), n); q.deleteAttribute('uv'); return q; }, b = mergeGeometries([shape(), ...L.side.map(([x, y, s, r, z = -0.04]) => shape().scale(s, s, s * 0.9).rotateZ(r).translate(x, y, z))]), c = new THREE.Color(), c2 = new THREE.Color(), col = [], p = b.getAttribute('position'); if (L.bend) for (let i = 0; i < p.count; i++) { const y = Math.max(0, p.getY(i) - 0.08); p.setX(i, p.getX(i) + L.bend * y * y); }
  for (let i = 0; i < p.count; i++) { const u = cl((p.getY(i) + 0.35) / 0.85); c.set(L.body[1]).lerp(c2.set(u > 0.5 ? L.body[2] : L.body[0]), Math.abs(u - 0.5) * 2 * (kind === 'fire' ? 1 : 0.8)); if (kind !== 'fire') c.set(L.body[2]).lerp(c2.set(L.body[0]), u); col.push(c.r, c.g, c.b); } b.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); 
  const paint = (q, h) => { c.set(h); const a = new Float32Array(q.getAttribute('position').count * 3); for (let i = 0; i < a.length; i += 3) a.set([c.r, c.g, c.b], i); q.setAttribute('color', new THREE.BufferAttribute(a, 3)); q.deleteAttribute('uv'); return q; }, M = material('glow', { vertexColors: true, self: L.self || 1.15 });
  const face = mergeGeometries([-1, 1].flatMap((s) => [paint(new THREE.SphereGeometry(0.058, 8, 6).scale(0.8, 1.35, 0.5).translate(s * 0.115, 0.03, 0.262), L.eyes), paint(new THREE.SphereGeometry(0.02, 6, 4).translate(s * 0.115 + 0.02, 0.07, 0.295), 0xfff4d8)]).concat([paint(new THREE.TorusGeometry(0.045, 0.014, 4, 8, Math.PI).rotateZ(Math.PI).translate(0, -0.06, 0.28), L.eyes)]));
  const body = new THREE.Mesh(b, M), eyes = new THREE.Mesh(face, M); g.add(body, eyes); for (const m of g.children) m.userData.noCast = true; g.userData.keep = true; G.add(g);
  const N = G.mag, halo = N && N.glow({ size: 2.6, color: L.halo, k: 0.8 }), pos = new THREE.Vector3(0, -99, 0), to = new THREE.Vector3(); let T = Math.random() * 9, k = 0, first = true;
  return { g, pos, get awake() { return k; }, update(dt, on, at) {
    const P = G.P[w], s = Math.sin(P.yaw), q = Math.cos(P.yaw); T += dt; k += ((on ? 1 : 0) - k) * (1 - Math.exp(-9 * dt));
    if (on && at) { const a = T * 3.4, r = (at.r ?? 0.8) * 0.75 + 0.35, dx = at.x - P.pos.x, dz = at.z - P.pos.z, d = Math.hypot(dx, dz) || 1, u = Math.max(0.5, d - r); to.set(P.pos.x + dx / d * u + Math.cos(a) * 0.35, (at.y ?? P.pos.y) + 0.75 + 0.18 * Math.sin(a * 1.7), P.pos.z + dz / d * u + Math.sin(a) * 0.35); }
    else if (on) to.set(P.pos.x + s * 1.5, P.pos.y + 1.05, P.pos.z + q * 1.5); else to.set(P.pos.x + q * 0.72 * side - s * 0.1, P.pos.y + 1.72 + 0.09 * Math.sin(T * 2.3), P.pos.z - s * 0.72 * side - q * 0.1);
    if (first || pos.distanceTo(to) > 9) { pos.copy(to); first = false; } else pos.lerp(to, 1 - Math.exp(-(on ? 8 : 6) * dt)); const z = (0.62 + 0.55 * k) * (o.size || 1), f = kind === 'fire' ? 1 + 0.07 * Math.sin(T * 13) * Math.sin(T * 7.7) : 1 + 0.03 * Math.sin(T * 4);
    g.visible = !P.out; g.position.copy(pos); g.scale.set(z * (2 - f), z * f, z * (2 - f)); g.rotation.y = on && at ? Math.atan2(at.x - pos.x, at.z - pos.z) : P.yaw + Math.PI - side * 0.5 + 0.3 * Math.sin(T * 0.7); body.rotation.y = kind === 'ice' ? T * 0.6 : 0; const wink = T % 3.7 < 0.13 && !on; eyes.scale.y = wink ? 0.15 : 1;
    if (halo) { halo.k = 0; halo.move(pos.x, pos.y + 0.05, pos.z, (2.2 + 1.7 * k) * (0.96 + 0.04 * Math.sin(T * 9))); halo.set(P.out ? 0.0001 : 0.42 + 0.45 * k); N.carry(w === 'a' ? 2 : 3, P.out ? null : { x: pos.x, y: pos.y, z: pos.z, r: 3.2 + 4.2 * k, color: L.light, k: 0.5 + 1.5 * k }); }
    if (N && Math.random() < dt * (3 + 22 * k)) N.puff(pos, { n: 1, color: L.spark, size: 0.42 + 0.3 * k, up: kind === 'fire' ? 1.5 : 0.7, out: 0.7 + 0.8 * k, secs: 0.8 });
  } };
}
