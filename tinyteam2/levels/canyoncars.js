// TINY TEAM 2 · planet 7 · NEON CANYON: everything that drives and flies there (Coder 4, 24 Dec 2026). Models and the idea of the living ones: Blender A (neon.glb, shared/future/traffic.js). WHERE they are is decided by mothride.js and canyonstops.js; here they only get their look
//   const F = fleet(G, H, low)            H = makeKit with neon.glb. Every kind is one drawing, however many there are; the two nearest are real ones: they blink, look and hoot
//   const c = F.add('car' | 'bus' | 'lorry' | 'snail', colour, size = 1)      before H.done().   c.r, c.l, c.h = half its width, half its length, half its height
//   F.put(c, x, y, z, pitch, yaw, roll)   it is here now (it looks to +z)      F.hide(c)
//   c.room = 0 .. 1                       wide awake: it makes room            c.honk = 0.7: it hoots
//   F.draw(dt, t, lenses)                 once in every picture, after all places are set, before H.update
import * as THREE from '/penalty/lib/three.module.min.js';
import { TINT } from './canyonland.js?v=1';
const D = Math.PI / 180, SIZE = { car: [1.3, 1.8, 1.0], bus: [1.7, 4.6, 1.7], lorry: [1.7, 3.6, 1.6], snail: [1.5, 2.3, 1.7] }, OUT = -900;
export const HUES = [TINT.honey, TINT.violet, TINT.rose, TINT.mint, TINT.lime];   // (red and blue belong to the two)
export function fleet(G, H, low) {
  const L = [], REAL = new Map(), e = new THREE.Euler(0, 0, 0, 'YXZ'), q = new THREE.Quaternion(), one = new THREE.Vector3(), v = new THREE.Vector3(), best = [];
  const write = (h, c, on) => { h.x = c.p.x; h.y = on ? c.p.y : OUT; h.z = c.p.z; h.m.compose(v.set(h.x, h.y, h.z), c.q, one.setScalar(c.size)); for (const [m, i] of h.in) { m.setMatrixAt(i, h.m); m.instanceMatrix.needsUpdate = true; } };   // (the kit turns its pieces only round the upright axis; a vehicle in a bend leans too)
  const real = (c) => { const k = c.kind + c.tint; if (!REAL.has(k)) { const g = H.thing(c.kind, { colour: c.tint, far: false }), n = (x) => { let r = null; g.traverse((o) => { if (o.name === `${c.kind}-${x}`) r = o; }); return r; }; g.visible = false; g.traverse((o) => { o.castShadow = false; }); /* (up in the air: nobody sees its shadow) */ G.add(g); REAL.set(k, { g, of: null, lid: [1, 2, 3].map((i) => [n('lid-' + i), i > 2 ? -1 : 1]).filter((a) => a[0]).map(([o, s]) => ({ o, s, q: o.quaternion.clone() })), horn: n('horn') }); } };
  const F = { list: L,
    add(kind, tint = HUES[L.length % 5], size = 1) { const [r, l, h] = SIZE[kind], c = { kind, tint, size, r: r * size, l: l * size, h: h * size, i: L.length, p: new THREE.Vector3(0, OUT, 0), q: new THREE.Quaternion(), on: false, room: 0, honk: 0, at: H.add(kind, { y: OUT, color: tint, s: size }) }; L.push(c); if (!low) real(c); return c; },
    put(c, x, y, z, pitch = 0, yaw = 0, roll = 0) { c.p.set(x, y, z); c.q.setFromEuler(e.set(pitch, yaw, roll)); c.on = true; }, hide(c) { c.on = false; },
    draw(dt, t, cams) {
      best.length = 0; if (!low) for (const c of L) { if (!c.on) continue; let d = 99; for (const k of cams) { const m = v.copy(c.p).sub(k.position), n = m.length(); k.getWorldDirection(one); if (n < 34 && m.dot(one) > -2) d = Math.min(d, n); } if (d < 99) best.push([d - (REAL.get(c.kind + c.tint).of === c ? 4 : 0), c]); } best.sort((a, b) => a[0] - b[0]);
      let n = 0; for (const N of REAL.values()) N.use = null; for (const [, c] of best) { if (n >= 2) break; const N = REAL.get(c.kind + c.tint); if (!N.use) { N.use = c; n++; } } for (const N of REAL.values()) { N.of = N.use; N.g.visible = !!N.of; }
      for (const c of L) { c.honk = Math.max(0, c.honk - dt); const N = low ? null : REAL.get(c.kind + c.tint), mine = N && N.of === c; if (c.on || c.was) write(c.at, c, c.on && !mine); c.was = c.on; if (!mine) continue;
        N.g.position.copy(c.p); N.g.quaternion.copy(c.q); N.g.scale.setScalar(c.size); const bl = (t + c.i * 1.7) % 3.7, shut = bl < 0.16 ? Math.sin(bl / 0.16 * Math.PI) : 0, a = 12 + 68 * shut - 26 * c.room; for (const l of N.lid) l.o.quaternion.copy(l.q).multiply(q.setFromEuler(e.set(a * D * l.s, 0, 0))); if (N.horn) { const h = c.honk > 0 ? Math.abs(Math.sin(c.honk * 18)) : 0; N.horn.scale.set(1 + 0.25 * h, 1 + 0.25 * h, 1 - 0.35 * h); } } } };
  return F;
}
