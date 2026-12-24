// TINY TEAM 2 · planet 4 · SKY RAIL CITY: the first picture (one rail, two sides: {a} stands on it, {b} hangs from it, the gecko does not know where to look) and the last one, the same turned round:
// the rail ends, the gecko jumps, turns over in the air and lands on the rail of the other city; both sit on its head, and their old city hangs above them (Coder 5, 24 Dec 2026).
//   const F = makeFilms(G, D);   F.first() in start (true = it runs), F.tick(dt) in draw, G.film(F.end) in build
// The stage lies outside the island: a rail along the edge, behind it both cities, in front of it only air. So no tower ever stands before the lens. The lens stays still while the gecko turns over: who looks does not get dizzy.
//   u = metres along the stage (0 = the rail ends), y = up, w = metres from the rail towards the lens
import * as THREE from '/penalty/lib/three.module.min.js';
import { LIB, FU, noCast, beam, line, V, cl, sm, PI } from './railland.js?v=10';
const FAST = /[?&]fast=1/.test(location.search), FILM = /[?&]film/.test(location.search), WHO = ['a', 'b'], MID = -0.35, LEN = 3.42, WIDE = 16 / 9;
const GAP = 22, HIGH = 16, OFF = 1.15, RUN = 13.5, STOP = 32, SECS = 7.8;   // (the gap, the other rail; it jumps at OFF, runs and flies at RUN metres a second, stands at STOP metres)
// the way through the air: up at once, slow in the middle, up again; ARC = [u, y, slope] every 0.25 m of its length
const ARC = []; { const n = 400, H = HIGH - MID, s = (k) => (1 + 0.35 * Math.cos(2 * PI * k)) * sm(k / 0.16) * sm((1 - k) / 0.16); let sum = 0; for (let i = 0; i < n; i++) sum += s((i + 0.5) / n); const a = H / (sum * GAP / n); let y = 0, l = 0, next = 0; for (let i = 0; i < n; i++) { const g = a * s((i + 0.5) / n), d = GAP / n; while (l >= next) { ARC.push([i * d, y, g]); next += 0.25; } y += g * d; l += d * Math.hypot(1, g); } ARC.push([GAP, H, 0]); }
const FLY = (ARC.length - 1) * 0.25, AIR = FLY / RUN;
let SEEN = false;

export function makeFilms(G, D) {
  const K = D.gecko, N = K.N, sun = G.E.sunDir.clone().setY(0).normalize(), a35 = 0.62, up = V(0, 1, 0), S = new THREE.Group(); let n = V(), f = V();
  for (const s of [1, -1]) { n.copy(sun).applyAxisAngle(up, s * a35); f.set(n.z, 0, -n.x); if (f.dot(sun) > 0) break; }   // (the light comes from behind the lens and falls on its face)
  const O = V(-3, 0, -30).addScaledVector(n, 100), at = (u, y, w, o = V()) => o.copy(O).addScaledVector(f, u).addScaledVector(n, w).setY(y), Q0 = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), f), HALF = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), PI);
  { const y = Math.atan2(f.x, f.z); Q0.setFromAxisAngle(up, y); }
  S.name = 'stage'; S.visible = false; D.side(1).add(S); const rail = (u0, u1, y) => { const m = beam(THREE, FU, line(THREE, at(u0, y, 0), Q0).go(u1 - u0)); m.frustumCulled = false; S.add(noCast(m)); m.receiveShadow = true; return m; }; rail(-90, 0, MID); rail(GAP, 110, HIGH);
  const put = (name, u, y, q) => { const c = noCast(LIB[name].clone(true)); at(u, y, 0, c.position); c.quaternion.copy(q); S.add(c); return c; }, Q1 = Q0.clone().multiply(HALF); put('Hoop', -19, MID, Q0); for (const u of [-14, -36, -58]) put('Holder', u, MID, Q0); for (const u of [GAP + 24, GAP + 46, GAP + 68]) put('Holder', u, HIGH, Q1);
  // the cubes on the train, only for the film (they are things of the game and cannot lie on their side)
  const boxes = D.cubes.map((c) => { const m = c.it.mesh.clone(true); m.visible = false; m.scale.setScalar(0.72); return { c, m }; });

  // ---------- the way of the gecko: along the rail, over the gap, along the other one. mode 1 = it turns over in the air, -1 = it has always hung head down (the tail)
  // (each part turns round the middle of its rail, so the joints hold)
  const qx = new THREE.Quaternion(), qz = new THREE.Quaternion(), X = V(1), Z = V(0, 0, 1), upv = V(), qi = HALF.clone().invert();
  const way = (s, mode, o) => { let u = s, y = MID, g = 0; if (s >= FLY) { u = GAP + s - FLY; y = HIGH; } else if (s > 0) { const i = Math.min(ARC.length - 2, Math.floor(s / 0.25)), k = Math.min(1, s / 0.25 - i), p = ARC[i], q = ARC[i + 1]; u = p[0] + (q[0] - p[0]) * k; y = MID + p[1] + (q[1] - p[1]) * k; g = p[2] + (q[2] - p[2]) * k; }
    const r = mode > 0 ? PI * sm((s / FLY - 0.1) / 0.72) : PI; o.q.copy(Q0).multiply(qx.setFromAxisAngle(X, -Math.atan(g))).multiply(qz.setFromAxisAngle(Z, r)); at(u, y, 0, o.p); o.p.addScaledVector(upv.set(0, 1, 0).applyQuaternion(o.q), 0.35); return o; };
  const mk = () => ({ p: V(), q: new THREE.Quaternion() }), top = { at: (s, side, out) => way(s, 1, out || mk()) }, tail = { at(s, side, out) { const o = way(s, -1, out || mk()); D.F.flat(-1, o.p); o.q.premultiply(qi); return o; } };
  const train = (u, v, dt) => { K.on(top, u, 1, 'Head', 'Body1'); K.on(tail, u - 2 * LEN, 1, 'Rear'); K.go(v); K.update(dt); for (const x of ['Head', 'Body1', 'Rear']) N[x].updateWorldMatrix(true, true); };
  const look = (p) => { const v = N.Head.worldToLocal(upv.copy(p)); K.p.look[0] = cl(Math.atan2(v.x, v.z), -0.5, 0.5) || 0.01; K.p.look[1] = cl(Math.atan2(v.y - 2.4, Math.hypot(v.x, v.z)), -0.35, 0.35); K.p.turn = K.p.look[0] * 24; };

  // ---------- where the two are: any place, any way round. The figure is worked out where he stands in the game, only its picture goes on the stage
  const X2 = { a: null, b: null }, M = { a: new THREE.Matrix4(), b: new THREE.Matrix4() }, B = new THREE.Matrix4(), at0 = D.F.at, x1 = V(), y1 = V(), z1 = V(), one = V(1, 1, 1), up3 = V(0, 1, 0);
  D.F.at = (k, o, p = null, side) => { for (const w of WHO) if (X2[w] && p && p === G.P[w].pos) return o.copy(M[w]); return at0(k, o, p, side); };
  const show = (w, m) => { const p = G.P[w]; X2[w] = m; M[w].copy(m).multiply(B.compose(p.pos, qx.setFromAxisAngle(up3, p.yaw), one).invert()); const g = G.FIG[w].root.parent; g.matrix.copy(M[w]); g.updateMatrixWorld(true); };
  const frame = (pos, fwd, u, o) => { z1.copy(fwd).addScaledVector(u, -fwd.dot(u)).normalize(); x1.crossVectors(u, z1); return o.makeBasis(x1, u, z1).setPosition(pos); }, spot = (name, o, dy = 0) => { const q = K.spot(name); q.updateWorldMatrix(true, false); q.matrixWorld.decompose(x1, qx, y1); y1.set(0, dy, 0).applyQuaternion(qx); return o.compose(x1.add(y1), qx, one); }, F1 = { a: new THREE.Matrix4(), b: new THREE.Matrix4() };

  // ---------- the light for a lens that stands on its head: the sun from the other side
  const flipLight = (L, sunD) => { const vs = [sunD, ...['uSunD', 'uSX', 'uSY', 'uLampD', 'uPlD'].map((x) => L[x].value)], old = vs.map((v) => v.y), cs = [['uSkyL', 'uGndL'], ['uPicS', 'uPicG']].map(([x, y]) => [L[x].value, L[y].value, L[x].value.clone(), L[y].value.clone()]); for (const v of vs) v.y = -v.y; for (const [x, y, x0, y0] of cs) { x.copy(y0); y.copy(x0); } return () => { vs.forEach((v, i) => { v.y = old[i]; }); for (const [x, y, x0, y0] of cs) { x.copy(x0); y.copy(y0); } }; };
  // the lens: [u, y, w] it stands, [u, y, w] it looks at, how wide; on a narrow picture it opens wider and goes back
  const c0 = V(), c1 = V(), lens = (cam, as, from, to, fov, down) => { at(...from, c0); at(...to, c1); const g = Math.tan(fov * PI / 360) * Math.max(1, WIDE * 0.8 / as), v = Math.min(g, 0.78); cam.position.copy(c1).addScaledVector(c0.sub(c1), Math.min(1.7, g / v)); cam.up.set(0, down ? -1 : 1, 0); cam.lookAt(c1); cam.up.set(0, 1, 0); cam.fov = Math.atan(v) * 360 / PI; cam.aspect = as; cam.updateProjectionMatrix(); cam.userData.turn = down ? PI : 0; };
  const mix = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k), shadow = V();
  const open = (on) => { S.visible = on; D.near(on); D.beam3.visible = false; if (!on) { delete G.E.camera.userData.turn; for (const w of WHO) X2[w] = null; } };

  const F = { stage: S, on: null, get seen() { return SEEN; } };
  // ---------- the first picture: 3.4 s, once on every page; both stand still in the game meanwhile
  const TOP = { from: [9.5, 3.9, 16.5], to: [-3.2, 3.3, 0], fov: 44 };
  F.first = () => { if (SEEN || (FAST && !FILM)) return false; SEEN = true; open(true); const g = { secs: 3.4, t: 0, t0: 0, at: at(-4, 0, 0, shadow), start() {}, play(t, dt, cam, as) {
    train(-7.6, 0, dt); const who = t < 1.15 ? 1 : t < 2.1 ? -1 : 0; look(who ? at(-2.4, who * 2.6, 0.4, c0) : at(15, 5, 25, c0)); z1.copy(n).multiplyScalar(0.8).addScaledVector(f, 0.45); const z = c1.copy(z1).clone(); for (const w of WHO) show(w, frame(at(-2.4, w === 'a' ? 0 : -0.7, 0), z, V(0, w === 'a' ? 1 : -1, 0), F1[w]));
    const k = sm(t / 3.4); lens(cam, as, mix([14, 6.2, 27], TOP.from, k), TOP.to, TOP.fov); } };
    G.S.film = g; G.HUD.show(false); dispatchEvent(new Event('resize')); for (const w of WHO) { G.freeze(w, true); G.after(0.9, () => G.act(w, 'yay')); } G.big('SKY RAIL CITY', 'One rail, two sides!', 2700); G.snd.play('whistle'); F.on = g; return true; };
  F.tick = (dt) => { const g = F.on; if (!g) return; G.S.left += dt; if (g.t < g.secs - 0.02) return; F.on = null; open(false); if (G.S.film === g) G.S.film = null; G.HUD.show(true); dispatchEvent(new Event('resize')); for (const w of WHO) { G.freeze(w, false); if (G.FIG[w].cut) G.FIG[w].cut(); } };

  // ---------- the last one
  const brake = RUN * RUN / (2 * (STOP - GAP)), speed = (t) => Math.max(0, RUN - Math.max(0, t - OFF - AIR) * brake), where = (t) => { if (t < OFF + AIR) return RUN * (t - OFF); const y = Math.min(t - OFF - AIR, RUN / brake); return FLY + RUN * y - brake * y * y / 2; };   // (metres of its way: 0 = the rail ends, FLY = it lands)
  const LAND = OFF + AIR, HOP = LAND + 0.75, SIT = HOP + 0.85, BOT = { from: [STOP + 11, HIGH - 5, 13.5], to: [STOP - 0.4, HIGH - 3.6, 0], fov: 44 }, base = { a: V(), b: V() }; let next = 0, said = false, lastT = 0;
  const cues = [[0.1, () => { K.p.low = 0.5; }], [0.25, () => G.sfx.aww(), 1], [OFF, () => { G.snd.play('whistle', 3); G.snd.play('lift'); }, 1], [OFF + 0.05, () => { for (const w of WHO) G.act(w, 'yay'); }], [LAND, () => { G.snd.play('slap'); G.sfx.thud(); }, 1], [LAND + 0.3, () => { G.sfx.cheer(); G.snd.play('found', 1); }, 1], [HOP, () => G.snd.play('lift'), 1], [SIT, () => { G.sfx.thud(); }, 1], [SIT + 0.15, () => { for (const w of WHO) G.mood(w, 'win'); }]].sort((p, q) => p[0] - q[0]);
  F.end = { secs: SECS, from: LAND - 0.35, always: false, at: V(), light: null,
    start() { next = 0; said = false; G.quiet = true; open(true); lastT = 0; for (const b of D.bridges) b.m.visible = false; for (const { c, m } of boxes) { c.it.show(false); const seat = c.state === 'on' ? (c.of === 'a' ? N.Body1_load : N['Rear_seat' + (c.on + 1)]) : null; m.visible = !!seat; if (seat) { seat.add(m); m.position.set(c.of === 'a' ? (c.on ? -0.42 : 0.42) : 0, 0, 0); m.quaternion.identity(); m.traverse((o) => o.layers.set(0)); } } for (const w of WHO) { const p = G.P[w]; base[w].copy(p.pos); p.held = p.ride = true; G.pose(w, ''); G.mood(w, ''); } for (; next < cues.length && cues[next][0] < F.end.t0; next++) if (!cues[next][2]) cues[next][1](); },
    play(t, dt, cam, as) {
      for (; next < cues.length && cues[next][0] <= t; next++) cues[next][1]();
      const s = where(t), u = s < 0 ? s : s < FLY ? ARC[Math.floor(s / 0.25)][0] : GAP + s - FLY, v = speed(t), air = t > OFF && t < LAND; K.p.low = t < OFF ? 0.55 * sm((t - 0.35) / 0.5) : t < LAND ? 0 : 0.95 * Math.exp(-3.4 * (t - LAND)) * sm((t - LAND) / 0.09); K.p.jaw = t < OFF ? 0.25 : air ? 0.75 : Math.max(0.35 * sm((t - LAND) / 0.5), 0.9 * Math.exp(-4 * (t - LAND))); K.p.lid = t < OFF ? 0.3 : 0; K.p.jet = air ? 1 : t < OFF ? 0.9 : Math.max(0, 0.8 - (t - LAND) * 2); K.p.lever = t < LAND ? 1 : 0; K.p.lamp[0] *= 0.9; K.p.lamp[1] *= 0.9; const li = (t - SIT - 0.55) / 1.25; K.p.lick = li > 0 && li < 1 ? sm(li * 4) * sm((1 - li) * 4) : 0; K.p.tip = t > SIT + 0.1 && li < 0 ? 6 * Math.sin(t * 11) : 0;
      train(s, air ? 11 : v, dt); look(t < OFF ? at(6, 14, 4, c0) : air ? at(GAP + 6, HIGH, 0, c0) : c0.copy(cam.position)); lastT = t;
      // both: on the train where they were; then {b} hops over the waggon to {a}, now that up is the same for both
      for (const w of WHO) { const p = G.P[w], hopT = (t - HOP) / (SIT - HOP), sit = w === 'a' ? t > LAND + 0.25 : hopT >= 1, name = sit || (w === 'b' && hopT > 0) ? (w === 'a' ? 'Head_seat1' : 'Head_seat2') : w === 'a' ? 'Head_stand' : 'Rear_stand'; p.pos.copy(base[w]); p.vel.set(0, 0, 0); p.held = true; p.ground = true; p.air = 0; p.on = null; G.pose(w, sit ? 'sit' : ''); spot(name, F1[w]);
        if (w === 'b' && hopT > 0 && hopT < 1) { const o = spot('Rear_stand', B2), k = sm(hopT); F1.b.decompose(p0, q0, y1); o.decompose(p1, q1, y1); p0.lerpVectors(p1, p0, k).addScaledVector(up3, -3.1 * 4 * k * (1 - k)); F1.b.compose(p0, q1.slerp(q0, k), one); p.ground = false; p.air = 0.3; p.vel.y = 5 * (1 - 2 * hopT); } show(w, F1[w]); }
      // the lenses: beside the end of the rail · still, from the side, while it turns over · on its head beside the other rail, back to the last picture
      const hu = Math.min(u, 4); at(cl(u, -4, STOP), t < LAND - 0.35 ? cl(MID + u * 0.8, 0, HIGH) : HIGH, 0, F.end.at);
      if (t < OFF - 0.2) { F.end.light = null; lens(cam, as, [8.5, 2.6, 7.5], [hu - 0.5, 2.0, 0], 40, false); } else if (t < LAND - 0.35) { F.end.light = null; lens(cam, as, [GAP / 2 - 2.5, HIGH / 2 - 1, 29], [GAP / 2 - 4, HIGH / 2 - 0.4, 0], 46, false); }
      else { F.end.light = flipLight; const k = sm((t - LAND + 0.35) / 3.1); lens(cam, as, mix([STOP + 9, HIGH - 3.4, 11], BOT.from, k), mix([STOP - 6, HIGH - 2.2, 0], BOT.to, k), BOT.fov, true); }
      if (!said && t >= SIT + 0.35) { said = true; G.big('THE OTHER SIDE!', 'Now it is one side for both.', (SECS - t) * 1000 + 200); } } };
  const B2 = new THREE.Matrix4(), p0 = V(), p1 = V(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(); return F;
}
