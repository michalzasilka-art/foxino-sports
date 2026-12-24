// TINY TEAM 2 · planet 8 · the clockwork at the SIDES of the book and of the way (Coder 1, 24 Dec 2026). Towers with wheels that bite into each other, weights on chains, pendulums, cuckoo clocks on posts, and golden fog between them. The pieces: Blender D (clockside.glb, clockset.glb).
//   const S = makeSide(G, D, KIT, SET);      S.draw(dt, T, cams)  once in every picture      S.call()  all birds come out (the bells)
// Everything stands where no player gets to; it is there to look at. While the book is folded it stays upright in both pictures (him.live).
import * as THREE from '/penalty/lib/three.module.min.js';
import * as FUTURE from '/shared/future/future.js?v=1';
import { inTheWay } from '/shared/future/seethrough.js?v=2';
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); };
const COG = { s: { n: 8, r: 1.664 }, m: { n: 12, r: 2.496 }, l: { n: 17, r: 3.536 } }, BLUE = 0x3f5be0, PINK = 0xff6fb0, GREEN = 0x2fae62, ORANGE = 0xff8a1e, PURPLE = 0x7d55e0;
// a train of wheels: the first one stands at x, y; every other one bites into the one before it, in the direction of so many degrees (0 = +x, 90 = up)
const TRAINS = [
  { x: 13.6, y: 9.4, z: 11.2, v: 0.34, list: [['l', ORANGE], ['s', PINK, -90], ['m', GREEN, -28]] }, { x: -13.6, y: 4.2, z: 11.2, v: -0.34, list: [['l', PURPLE], ['s', GREEN, 90], ['m', ORANGE, 205]] },
  { x: 19.5, y: 1, z: 1.5, v: 0.4, list: [['m', PURPLE], ['s', ORANGE, 118]] }, { x: -19.5, y: 1, z: 1.5, v: -0.4, list: [['m', GREEN], ['s', PINK, 62]] },
  // beside the way
  { x: 13.4, y: 0.4, z: -52, v: 0.36, list: [['l', GREEN], ['m', PINK, 48]] }, { x: -13, y: -0.2, z: -46, v: -0.36, list: [['l', ORANGE], ['s', PURPLE, 122]] }, { x: 14.6, y: 0.6, z: -27, v: -0.36, list: [['l', PURPLE], ['s', ORANGE, 100]] }, { x: -14.6, y: 0.6, z: -27, v: 0.36, list: [['l', PINK], ['s', GREEN, 80]] },
];
const TOWERS = [[13.6, 13], [-13.6, 13]], WEIGHTS = [[10.06, 9.4, 11.4, 0], [17.14, 9.4, 11.4, 1]];
const CUCKOOS = [[10.6, -0.6, 17.5, BLUE], [-10.6, -0.6, 17.5, ORANGE], [18.6, 0, 7, PINK], [-18.6, 0, 7, GREEN], [9.4, -0.4, -44, ORANGE], [-9.2, -0.4, -56, PINK], [-9.4, -0.4, -34, BLUE]];

export function makeSide(G, D, K, SET) {
  const low = G.E.low, root = new THREE.Group(), rnd = (i) => ((i * 0.61803) % 1), far = (n) => FUTURE.fit(SET.scene.getObjectByName(n).clone(true), { one: true, cast: false }), W = [], C = [], P = [], L = []; G.add(root);
  const thing = (n, x, y, z, o) => { const g = K.thing(n, o); g.position.set(x, y, z); g.traverse((m) => { if (m.isMesh) m.castShadow = false; }); root.add(g); return g; };
  for (const [x, z] of TOWERS) { const g = thing('tower', x, 0, z); P.push({ o: g.getObjectByName('tower-bell'), a: 0.16, w: 2.1, p: x }); }
  for (const t of TRAINS) { let b = null; for (const [k, colour, deg = 0] of t.list) { const c = COG[k], q = { o: null, n: c.n, r: c.r, from: b, f: deg * PI / 180, v: t.v, x: t.x, y: t.y }; if (b) { q.x = b.x + (b.r + c.r) * Math.cos(q.f); q.y = b.y + (b.r + c.r) * Math.sin(q.f); } q.o = thing('cog-' + k, q.x, q.y, t.z, { colour }); W.push(q); b = q; } }
  WEIGHTS.forEach(([x, y, z, i]) => L.push({ o: thing('weight', x, y, z), y, i }));
  for (const [x, y, z, colour] of CUCKOOS) { const g = thing('cuckoo', x, y, z, { colour }), n = (s) => g.getObjectByName('cuckoo-' + s); g.rotation.y = -Math.sign(x) * 0.28; C.push({ g, door: n('door'), bird: n('bird'), spring: n('spring'), pen: n('pendulum'), h: n('hour'), m: n('minute'), i: C.length, t: 9, z0: n('bird').position.z }); }
  // far behind: great wheels with a pendulum on their axle, an hourglass on each side
  const back = [[25, 15, 34, 1], [-25, 15, 34, -1]].map(([x, y, z, s]) => { const w = far('sky-wheel-2'), p = far('pendulum'); w.position.set(x, y, z); p.position.set(x, y, z - 1); root.add(w, p); P.push({ o: p, a: 0.3, w: PI / 2, p: s > 0 ? 0 : PI }); return { w, s }; }); for (const [x, z] of [[20.5, 21], [-20.5, 21]]) { const h = far('hourglass'); h.position.set(x, -1.6, z); root.add(h); }
  // the fog of gold: soft walls, thick below and nothing above. They take the colour of the light behind him
  const fog = []; { const band = (z, w, y0, y1, a) => { const n = 12, q = [], c = [], I = []; for (const [y, k] of [[y0, a], [y0 + (y1 - y0) * 0.4, a * 0.62], [y1, 0]]) for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1, e = sm((1 - Math.abs(u)) / 0.3); q.push(u * w, y, z - 5 * u * u); c.push(1, 1, 1, k * e); } for (let r = 0; r < 2; r++) for (let i = 0; i < n; i++) { const s = r * (n + 1) + i, t = s + n + 1; I.push(s, s + 1, t, t, s + 1, t + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 4)); g.setIndex(I); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffdc96, vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide })); m.userData.noCast = true; m.renderOrder = 1; root.add(m); fog.push(m); };
    band(28, 60, -8, 10, 0.85); band(15.5, 44, -7, 4.6, 0.7); }
  D.him.live(root);
  // what nobody can see costs nothing: the way behind them, the small pieces while they are still far away, and the other side while the book is folded (it hides behind the other page)
  const ALL = root.children.filter((o) => !fog.includes(o)), WAY = ALL.filter((o) => o.position.z < -20), HERE = ALL.filter((o) => o.position.z >= -20), SMALL = HERE.filter((o) => !/^(tower|cog-l)/.test(o.name) && !back.some((b) => b.w === o)); let lens = [];
  // beside the way before the book (the platform with the bell): a clock or a wheel that comes between a lens and its hero is left out of that picture
  const spot = (x, z) => `${Math.round(x * 50)} ${Math.round(z * 50)}`; let way = null; const before = (pos, x, z) => { const v = window.TT.S.film || S.down ? null : window.TT.view().find((q) => q.cam.position === pos); if (!v) return false; if (!way) way = new Map(WAY.map((o) => [spot(o.position.x, o.position.z), inTheWay(new THREE.Box3().setFromObject(o))])); const f = way.get(spot(x, z)); return !!f && f(pos, pos, G.P[v.who].pos); };
  K.hides = (pos, x, y, z) => { if (z < -20) return before(pos, x, z); if (D.F.k < 0.5) return false; const c = lens.find((q) => q.position === pos), a = c ? c.userData.turn || 0 : 0; return a * x < 0; };
  const S = { root, fog, down: 0,   /* down 0 .. 1 = all of it sinks into the fog (the end: the sky belongs to the planets) */ call() { for (const c of C) c.t = 0; },
    draw(dt, T, cams, on) {
      lens = cams; for (const o of HERE) o.visible = S.down < 1; if (S.down !== S.was) { S.was = S.down; root.position.y = -26 * sm(S.down); for (const f of fog) f.position.y = 26 * sm(S.down); } for (const o of WAY) o.visible = on.way; if (on.far || S.down >= 1) for (const o of SMALL) o.visible = false;
      const v = D.skyV != null ? cl(D.skyV * 8, -1, 2.4) : -1; S.a = (S.a || 0) + dt * v;   // (they turn the wrong way round as long as he is grumpy, like the sky)
      for (const q of W) { if (!q.from) q.a = S.a * q.v; else { const b = q.from, pa = (q.f - PI / 2 - b.a) * b.n / (2 * PI); q.a = q.f + PI / 2 - (0.5 - pa) * 2 * PI / q.n; } q.o.rotation.z = q.a; }
      for (const b of back) b.w.rotation.z = S.a * 0.12 * b.s; for (const p of P) if (p.o) p.o.rotation.z = p.a * Math.sin(T * p.w + p.p); for (const l of L) l.o.position.y = l.y + (l.i ? 1 : -1) * 0.55 * Math.sin(T * 0.5) + 0.5;
      for (const c of C) { c.t += dt; const u = (T + c.i * 3.7) % 13; if (u < dt && c.t > 3) c.t = 0; const o = c.t < 2.2 ? sm(c.t / 0.22) * (1 - sm((c.t - 1.8) / 0.35)) : 0; c.door.rotation.y = -2.1 * o; const z = c.z0 - 1.21 * o * (1 + 0.1 * Math.sin(c.t * 16) * Math.exp(-c.t * 2)); c.bird.position.z = z; c.spring.scale.z = 1 + 9.83 * (c.z0 - z) / 1.21; c.pen.rotation.z = 0.32 * Math.sin(T * 3 + c.i); c.m.rotation.z = -S.a * 0.8 - c.i; c.h.rotation.z = c.m.rotation.z / 12 - c.i * 1.3; }
      K.update(dt, [G.P.a.pos, G.P.b.pos], cams); } };
  return S;
}
