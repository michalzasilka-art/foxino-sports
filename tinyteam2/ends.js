// TINY TEAM · the endings (Coder 1, 23 Dec 2026): what happens in the 3 to 4 seconds between the last task of a level and its result card. Made only from what is in the level; built with it, hidden, and drawn once behind its card.
//   in build:  ends.l2(G, {...})      one line; the core starts it when the level is won (L1: with one star), the same on both devices and in one wide picture for both halves
// A film:  makeEnd(G, { secs: 3.6, from: 1.8, at: [x, y, z], marks: { a: [x, y, z, yaw], b: [...] }, lens: [[t, [x, y, z], [x, y, z] it looks at, fov, 'cut'?], ...], cues: [[t, f, 'sound'?], ...], play(t, dt), start(d), words: ['WE DID IT!', 'small'], wordsAt: 2.2 })
//   back: how far the lens may go back on a narrow picture (1.5 times); 1 = something stands behind it: then it only opens wider
//   held: 1 = they stand exactly on their marks (a boat, a place without a floor)
//   from = where it starts from the second time on (cues before it are done at once, but not those with 'sound') · the lens moves softly from line to line · t stands still at secs while the card is up
import * as THREE from '/penalty/lib/three.module.min.js';
import { FIVE, HUG } from '/shared/future/figs.js?v=6';
// the lamps and sparks of the old house (G.mag); on a planet it is day and there are none: then the same calls do nothing, only a puff becomes a small burst of the engine
export const magOf = (G) => { if (G.mag) return G.mag; const n = () => ({ x: 0, y: 0, z: 0, size: 1, k: 0, on: 0, c: new G.THREE.Color(), with: [], base: [], set() {}, move() {}, tone() {}, add() {}, step() {} }); return { dirty() {}, glow: n, lamp: n, trail: n, beam: n, flies() {}, dust() {}, puff(at, o = {}) { if (G.fx && G.fx.confetti) G.fx.confetti(at, Math.min(0.8, (o.size ?? 1) * 0.5), o.n ?? 6); } }; };
export const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), soft = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, between = (t, a, b) => soft((t - a) / (b - a)), out = (t) => 1 - (1 - cl(t)) ** 3;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), WIDE = 16 / 9;

export function makeEnd(G, o) {
  const at = V(...o.at), p0 = V(), p1 = V(), q0 = V(), q1 = V(), L = o.lens; let next = 0;
  const F = { secs: o.secs ?? 3.6, from: o.from ?? 1.8, always: !!o.always, at, cues: o.cues || [], o,
    start(d) {
      next = 0; G.quiet = false; for (const w of ['a', 'b']) { const m = o.marks[w]; G.P[w].held = false; G.speed(w, 1); G.pose(w, ''); G.put(w, { x: m[0], y: m[1], z: m[2] }, m[3] ?? 0); G.P[w].ground = true; G.P[w].air = 0; G.mood(w, ''); }
      for (const v of window.TT.view()) { delete v.cam.userData.turn; delete v.cam.userData.sky; }   /* (on two devices this lens still has the turn of his last wall, turned.js: the sky would hang crooked, on each device in another way) */
      if (o.start) o.start(d); for (; next < F.cues.length && F.cues[next][0] < F.t0; next++) if (!F.cues[next][2]) F.cues[next][1](); },
    play(t, dt, cam, as) {
      if (o.held) for (const w of ['a', 'b']) { const p = G.P[w], m = o.marks[w]; p.held = p.ground = true; p.on = null; p.air = 0; p.vel.set(0, 0, 0); p.pos.set(m[0], m[1], m[2]); }
      for (; next < F.cues.length && F.cues[next][0] <= t; next++) F.cues[next][1](); if (o.play) o.play(t, dt);
      if (o.words && !F.said && t >= (o.wordsAt ?? F.secs - 1.5) && t < F.secs) { F.said = true; G.big(o.words[0], o.words[1] || '', (F.secs - t) * 1000 + 100); }
      // the lens: between two lines softly; on a narrow picture it opens wider, and what is still missing it goes back
      let i = 0; while (i < L.length - 1 && L[i + 1][0] <= t) i++; const a = L[i], b = L[i + 1] && L[i + 1][4] !== 'cut' ? L[i + 1] : a, k = a === b ? 0 : soft((t - a[0]) / (b[0] - a[0])); p0.fromArray(a[1]).lerp(p1.fromArray(b[1]), k); q0.fromArray(a[2]).lerp(q1.fromArray(b[2]), k);
      const f = Math.tan(((a[3] || 42) + ((b[3] || 42) - (a[3] || 42)) * k) * Math.PI / 360) * Math.max(1, WIDE * 0.86 / as), v = Math.min(f, o.back ? 0.98 : 0.75), back = Math.min(o.back || 1.5, f / v), y = p0.y; cam.position.copy(q0).addScaledVector(p0.sub(q0), back); if (y < q0.y) cam.position.y = y;   /* (it looks up: going back it must not sink to the floor) */ cam.up.set(0, 1, 0); cam.lookAt(q0); cam.fov = Math.atan(v) * 360 / Math.PI; cam.aspect = as; cam.updateProjectionMatrix(); },
  }; F.cues.sort((x, y) => x[0] - y[0]); G.film(F); return F;
}
// a hop of one of the two (each device moves both itself: nothing goes over the net during a film)
export const hop = (G, w, high = 0.8) => { const p = G.P[w]; p.vel.y = Math.sqrt(2 * G.MOVE.g * high); p.ground = false; p.on = null; };
// he turns round, softly: call it in play
export const turn = (G, w, from, to, k) => { G.P[w].yaw = from + Math.atan2(Math.sin(to - from), Math.cos(to - from)) * soft(k); };
// the two together: they look at the thing, turn to each other, HIGH FIVE (the move is Coder 5's: figs.js, FIVE = when and where the hands meet), and turn to the lens. Marks 1.25 m apart; t0 = when they turn. Gives { hit, cues, play(t) }
//   hug: 1 = after the high five they step together and hug, and stay so
export function friends(G, marks, t0, { lens = Math.PI, floor = marks.a[1], hug = 0 } = {}) {
  const [a, b] = [marks.a, marks.b], dx = b[0] - a[0], dz = b[2] - a[2], x = a[0] + dx * FIVE.k, z = a[2] + dz * FIVE.k, y = floor + FIVE.y, ya = Math.atan2(dx, dz), yb = ya + Math.PI, hit = t0 + 0.22 + FIVE.t, rest = hit + 0.48, in3 = lens + 0.42 * Math.sign(Math.sin(ya - lens) || 1), in4 = lens + 0.42 * Math.sign(Math.sin(yb - lens) || 1), star = magOf(G).glow({ x, y, z, size: 2.2, color: 0xffe2a0, k: 0.0001, kind: 'spark', speed: 9 }), near = 0.5 - HUG.gap / 2 / Math.hypot(dx, dz);
  return { hit, cues: [[t0 + 0.22, () => { G.act('a', 'five'); G.act('b', 'five'); }], [hit, () => { G.snd.play('slap'); G.sfx.cheer(); }, 'sound'], [hit, () => { magOf(G).puff({ x, y, z }, { n: 12, color: 0xffd27a, size: 0.6, up: 1.4, out: 2.4, secs: 0.8 }); }], hug ? [rest + 0.2, () => { G.pose('a', 'hug'); G.pose('b', 'hug'); }] : [rest + 0.05, () => { G.mood('a', 'win'); G.mood('b', 'win'); }]],
    play(t) {
      star.set(t > hit ? 1.4 * Math.exp(-5 * (t - hit)) + 0.0001 : 0.0001);
      if (t < rest || hug) { turn(G, 'a', a[3], ya, (t - t0) / 0.32); turn(G, 'b', b[3], yb, (t - t0) / 0.32); } else { turn(G, 'a', ya, in3, (t - rest) / 0.4); turn(G, 'b', yb, in4, (t - rest) / 0.4); }
      if (hug && t > rest) { const u = cl((t - rest) / 0.4), k = near * soft(u), v = u < 1 ? near / 0.4 : 0; for (const [w, p, s] of [['a', a, 1], ['b', b, -1]]) { const q = G.P[w]; q.pos.x = p[0] + dx * k * s; q.pos.z = p[2] + dz * k * s; q.vel.x = dx * v * s; q.vel.z = dz * v * s; } } } };
}
// rings of light that run over water or floor: R.show(i, x, y, z, r, k)
export function rings(G, n, color, thin = 0.06) {
  const g = new THREE.RingGeometry(1 - thin, 1, 72).rotateX(-Math.PI / 2), L = Array.from({ length: n }, () => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.visible = false; m.frustumCulled = false; m.userData.noCast = m.userData.keep = true; m.renderOrder = 4; return G.add(m); });
  return { show(i, x, y, z, r, k) { const m = L[i]; m.visible = k > 0.004 && r > 0.01; m.position.set(x, y, z); m.scale.setScalar(Math.max(0.01, r)); m.material.opacity = k; }, hide() { for (const m of L) m.visible = false; } };
}

// ---------- level 1, BREAKFAST RUSH: all four guests are there. The lids jump up, it steams, and the tray flies off with the breakfast, over their heads and out into the night. (Not won and not lost: the time is over, so it also comes with one star)
export function l1(G, { tray, guests, lid, part, at: T, up = 0, ring, spot = [[4.5, 7.7, -0.3], [-1.15, 8.3, 0], [1.75, 8.3, 0.75], [-3.5, 7.3, 0.35]] }) {
  const M = magOf(G), marks = { a: [0.63, T.y || 0, 0.3, -0.1], b: [-0.63, T.y || 0, 0.3, 0.1] }, F = friends(G, marks, 1.85), all = new THREE.Group(), lids = [], X = [-1.75, 0, 1.75], p0 = tray.position.clone(), warm = M.glow({ x: T.x, y: -40, z: T.z, size: 7, color: 0xffb45c, k: 0.0001 }), lamp = M.lamp({ x: 0, z: 7.6, r: 9, color: 0xffb45c, k: 1.3 }); lamp.on = 0;
  ['cup', 'cake', 'egg'].forEach((n, i) => { const m = part(n, { size: 1, still: 1, lite: 1 }), b = new THREE.Box3().setFromObject(m), s = 1.05 / Math.max(b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z); m.scale.setScalar(s); m.position.set(X[i], 0.2, 0); const l = new THREE.Mesh(lid, G.mat('metal', { vertexColors: true })); l.scale.setScalar(1.05); l.position.set(X[i], 0.2, 0); all.add(m, l); lids.push(l); }); all.visible = false; G.add(all);
  return makeEnd(G, { secs: 3.8, from: 1.4, always: true, at: [0, 0, 1], marks,
    lens: [[0, [0.4, 2.9, -6], [0, 1.5, 5], 48], [1.7, [0.2, 2.5, -6.4], [0, 2.7, 5], 50], [3.8, [0, 2.6, -5.9], [0, 1.7, 5], 48]],
    start() { all.visible = true; lamp.on = 1; M.dirty(); if (ring) ring.visible = false; for (const it of G.items) if (Math.hypot(it.mesh.position.x - T.x, it.mesh.position.z - T.z) < 4.2 || it.held) it.show(false); },
    cues: [[0.35, () => { lids.forEach((l, i) => M.puff({ x: T.x + X[i], y: 1.1, z: T.z }, { n: 4, color: 0xfff0e0, size: 1.1, up: 2, out: 0.9, secs: 0.9 })); }], [0.3, () => G.snd.play('pop', 2), 'sound'], [0.42, () => G.snd.play('pop', 4), 'sound'], [0.54, () => G.snd.play('pop', 6), 'sound'], [0.95, () => G.snd.play('whistle', 1), 'sound'], [1, () => G.sfx.cheer(), 'sound'], ...[1, 1.12, 1.25, 1.4, 1.6].map((t) => [t, () => M.puff(tray.position, { n: 6, color: 0xfff0e0, size: 1.5, up: -1.4, out: 2.6, secs: 0.8 })]), ...F.cues],
    play(t) {
      const u = cl((t - 0.9) / 1.7), e = u * u, r = 0.9 * between(t, 0.9, 1.4); tray.position.set(p0.x - 3.5 * e, p0.y + r + 8.2 * e, p0.z + 22 * e * u); tray.rotation.set(-0.3 * soft(u * 3) * (1 - u * 0.5), 0.5 * e * 6.28 * 0.5, 0.09 * Math.sin(t * 13) * cl(r) * (1 - u)); tray.visible = all.visible = u < 1; all.position.copy(tray.position); all.rotation.copy(tray.rotation); warm.move(tray.position.x, tray.position.y + 0.4, tray.position.z, 6); warm.set(u < 1 ? 0.7 * between(t, 0.3, 0.9) : 0.0001);
      lids.forEach((l, i) => { const q = cl((t - 0.3 - i * 0.12) / 0.55); l.visible = q < 1; l.position.set(X[i] + (i - 1) * 1.1 * q, 0.2 + 3.4 * Math.sin(q * 1.9), 0.9 * q); l.rotation.set(q * 3, 0, (1 - i) * q * 2.4); l.scale.setScalar(1.05 * (1 - 0.75 * q)); });
      guests.forEach((g, i) => { const v = Math.max(0, t - 0.55 - i * 0.13), h = Math.abs(Math.sin(v * 6.2)) * (0.75 - 0.1 * i % 2) * Math.min(1, v * 3) * (t > 3.4 ? 0.7 : 1); g.g.visible = true; g.g.position.set(spot[i][0], up + h, spot[i][1]); g.g.scale.set(1, 1 + 0.08 * Math.sin(v * 12.4), 1); g.g.rotation.y = spot[i][2] + 0.12 * Math.sin(v * 6.2); });
      F.play(t); },
    words: ['BREAKFAST IS READY!', 'The guests are happy'], wordsAt: 2.5 });
}

// ---------- level 3, WHERE IS IT?: the seven pieces light up, one after the other, every one with its own note; then the whole picture shines
export function l3(G, { pieces, board, z, hues, clear }) {
  const M = magOf(G), marks = { a: [0.63, 0, z - 6.8, -0.05], b: [-0.63, 0, z - 6.8, 0.05] }, F = friends(G, marks, 1.95), p0 = pieces.map((p) => p.position.clone()), s0 = pieces.map((p) => p.scale.clone()), T0 = (i) => 0.3 + i * 0.18, W = pieces.map((p, i) => M.glow({ x: p.position.x, y: p.position.y, z: z - 0.7, size: 4.6, color: hues[i], k: 0.0001 })), sun = M.glow({ x: 0, y: 5.4, z: z - 1.4, size: 21, color: 0xffd48a, k: 0.0001, speed: 1.4 }), lamp = M.lamp({ x: 0, z: z - 4, r: 15, color: 0xffc070, k: 2.2 }), S = Array.from({ length: 14 }, () => M.glow({ x: 0, y: -40, z, size: 1.1, color: 0xffe2a0, k: 0.0001, kind: 'spark' })); lamp.on = 0;
  return makeEnd(G, { secs: 4, from: 1.5, at: [0, 0, z - 6], marks, held: 1, back: 1,
    lens: [[0, [0.5, 1.5, z - 14.2], [0, 4.7, z], 50], [1.9, [0, 1.5, z - 14.6], [0, 4.4, z], 52], [4, [-0.3, 1.7, z - 14], [0, 3.9, z], 50]],
    start() { if (clear) clear(); for (const p of pieces) p.visible = true; },
    cues: [...pieces.map((_, i) => [T0(i), () => G.snd.play('piece', i), 'sound']), [T0(7) + 0.1, () => G.snd.play('glow'), 'sound'], [T0(7) + 0.1, () => { for (const x of [-3.4, 0, 3.4]) M.puff({ x, y: 5.4, z: z - 1.6 }, { n: 8, color: 0xffd27a, size: 1.1, up: 2.2, out: 3.4 }); }], ...F.cues],
    play(t) {
      const k = between(t, T0(7), T0(7) + 0.35); if (Math.abs(k - lamp.on) > 0.02 || (k === 1 && lamp.on < 1)) { lamp.on = k; M.dirty(); } sun.set(0.0001 + 0.2 * k + 0.4 * k * Math.exp(-3 * Math.max(0, t - T0(7) - 0.3)));
      pieces.forEach((p, i) => { const q = t - T0(i), h = q > 0 ? Math.sin(Math.min(1, q / 0.42) * Math.PI) : 0, w = k * 0.05 * Math.sin(t * 5 - i); p.position.copy(p0[i]); p.position.z -= 0.75 * h; p.scale.copy(s0[i]).multiplyScalar(1 + 0.2 * h + w * 0.4); W[i].set(q > 0 ? 0.16 + 0.8 * Math.exp(-3.5 * q) : 0.0001); });
      S.forEach((g, i) => { const a = i / 14 * 6.2832 + t * 0.9, v = k * (0.6 + 0.4 * Math.sin(t * 6 + i * 2)); g.move(6.6 * Math.cos(a), 5.5 + 5.6 * Math.sin(a), z - 0.6, 1.5); g.set(v + 0.0001); });
      F.play(t); },
    words: ['THE PUZZLE IS READY!', 'You found all the pieces'], wordsAt: 2.7 });
}

// ---------- level 4, TOY TRAIN: a whistle, steam, and the night train rolls off, lifts its wheels and sails up into the stars
export function l4(G, { eng, wag, end, wagon = 5.7, first = 6.8, deck = 0.7, drive, later = [], tail }) {
  const M = magOf(G), marks = { a: [5.35, deck, end - 7.4, Math.PI - 0.5], b: [4.1, deck, end - 7.4, Math.PI - 0.2] }, F = friends(G, marks, 2.05, { lens: 0.25 }), R = [0xffd070, 0xb8a4ff].map((color) => M.trail({ color, width: 0.34, secs: 1.6, n: 60, step: 0.4 })), P = V(), Q = V(), way = (s, v) => { const u = Math.max(0, s - 17); return v.set(0.0016 * u * u, 0.17 + 0.0105 * u * u, end - 15 - s); };
  let s0 = 0;
  const put = (m, c, half) => { way(c + half, P); way(c - half, Q); m.position.addVectors(P, Q).multiplyScalar(0.5); const dx = P.x - Q.x, dy = P.y - Q.y, dz = P.z - Q.z; m.rotation.set(-Math.atan2(dy, Math.hypot(dx, dz)), Math.atan2(dx, dz), 0); m.updateMatrixWorld(); };
  return makeEnd(G, { secs: 4.2, from: 1.3, at: [4.8, 0, end - 9], marks, held: 1, back: 1,
    lens: [[0, [7.2, 2.5, end + 0.4], [1.8, 2, end - 13], 50], [1.4, [7.4, 2.3, end + 0.2], [2, 3, end - 16], 52], [2.8, [7, 2.2, end - 0.4], [3.4, 4, end - 18], 52], [4.2, [6.8, 2.2, end - 0.8], [3.6, 3.6, end - 18], 50]],
    start() { for (const m of later) m.visible = true; G.add(eng); for (const m of wag) { m.userData.left = true; m.visible = true; G.add(m); } if (tail) tail.set(0.8); s0 = 0; },
    cues: [[0.15, () => { drive(0, 1); }], [0.15, () => G.snd.play('whistle'), 'sound'], [0.55, () => G.snd.play('couple'), 'sound'], [1.5, () => { drive(12, 1); }], [1.5, () => G.snd.play('whistle'), 'sound'], ...F.cues],
    play(t, dt) {
      const q = Math.max(0, t - 0.35), s = 3.2 * q + 4.6 * q * q; drive(q > 0 ? 3.2 + 9.2 * q : 0); put(eng, s, 2); wag.forEach((m, i) => { const c = s - first - i * wagon; put(m, c, 1.6); m.visible = s < 88; }); eng.visible = s < 88;
      if (tail) { wag[3].localToWorld(P.set(0, 1.4, -2.7)); tail.move(P.x, P.y, P.z, 2.6); } R.forEach((r, i) => { eng.localToWorld(P.set(i ? 1.3 : -1.3, 0.4, -2)); if (P.y > 1.2) r.add(P.x, P.y, P.z, dt, 0.9); });
      F.play(t); },
    words: ['GOOD NIGHT, TRAIN!', 'Four wagons are home'], wordsAt: 2.8 });
}

// ---------- level 2, HOT AND COLD: the three full glasses stand side by side and ring, one after the other; each time a ring of light runs over the dark water, and the two ducks come to look
export function l2(G, { glasses, ducks, others = [], last, y }) {
  const T0 = [0.45, 0.95, 1.45], X = [9.2, 0, -9.2], Z = [121, 123, 121], R = rings(G, 6, 0x5ff0e0, 0.05), M = magOf(G), glory = M.lamp({ x: 0, z: 121, r: 34, color: 0x58f0e0, k: 1.7 }), candle = M.lamp({ x: 9.4, z: 113, r: 11, color: 0xff8c30, k: 3 }), candle2 = M.lamp({ x: -10.4, z: 113.4, r: 10, color: 0xff8c30, k: 2.2 }), marks = { a: [0.63, 0, 109.4, 0.1], b: [-0.63, 0, 109.4, -0.1] }, F = friends(G, marks, 1.75); glory.on = candle.on = candle2.on = 0;
  return makeEnd(G, { secs: 3.8, from: 1.4, at: [0, 0, 110], marks, back: 1,
    lens: [[0, [0, 1.6, 102.2], [0, 4.3, 118], 50], [2, [0, 1.8, 102.5], [0, 3.6, 118], 48], [3.8, [0, 2.1, 102.4], [0, 2.8, 117], 46]],
    start() { last.away(); candle.on = candle2.on = 1; M.dirty(); glasses.forEach((g, i) => { for (const m of [g.g, g.w]) { m.position.x += X[i] - g.x; m.position.z += Z[i] - g.z; G.add(m); m.visible = true; } g.t.visible = false; g.x = X[i]; g.z = Z[i]; g.at = Math.max(0, Math.min(g.at < 0 ? 1e9 : g.at, G.T - 9)); g.glow.move(g.x, g.y + 6, g.z, 17); }); for (const d of others) d.visible = false; ducks.forEach((d) => { d.visible = true; d.scale.setScalar(0.4); }); },
    cues: T0.flatMap((t, i) => [[t, () => G.snd.play('piece', i * 2, { vol: 0.9 }), 'sound'], [t, () => { M.puff({ x: X[i], y: y + 11, z: Z[i] }, { n: 10, color: 0x9ff5e0, size: 1.5, up: 3, out: 3, secs: 1 }); }]]).concat(F.cues),
    play(t) {
      const all = between(t, T0[2], T0[2] + 0.5); if (Math.abs(all - glory.on) > 0.02 || (all === 1 && glory.on < 1)) { glory.on = all; M.dirty(); }
      glasses.forEach((g, i) => { const q = t - T0[i], hit = q > 0 ? Math.exp(-2.4 * q) : 0, on = between(q, 0, 0.12); g.glow.set(0.12 + 0.42 * on + 0.8 * hit); const e = 0.028 * Math.exp(-3 * Math.max(0, q)) * Math.sin(q * 46) * (q > 0 ? 1 : 0); for (const m of [g.g, g.w]) { m.rotation.z = e; } R.show(i * 2, g.x, y + 0.12, g.z, 3 + 26 * out(q / 1.9), 0.75 * (q > 0 ? (1 - cl(q / 1.9)) : 0)); R.show(i * 2 + 1, g.x, y + 0.1, g.z, 3 + 22 * out((q - 0.22) / 1.9), 0.4 * (q > 0.22 ? 1 - cl((q - 0.22) / 1.9) : 0)); });
      ducks.forEach((d, i) => { const s = i ? 1 : -1, k = soft((t - 0.9 - i * 0.2) / 1.6); d.position.set(s * (14 - 7.6 * k), y - 0.68 + 0.12 * Math.sin(t * 5 + i), 115.4 - 0.7 * k); d.rotation.z = 0.06 * Math.sin(t * 5 + i + 1); d.rotation.y = Math.PI * (s > 0 ? 1 : 0) - s * 0.5 * k; });   /* (the duck's beak points along +x) */
      F.play(t); },
    words: ['WELL DONE!', 'Three full glasses'], wordsAt: 2.4 });
}

// ---------- level 5, DUCK BOAT: the water is calm again. The letters of the last word swim once round the boat as fish of light and lie down in front of it, so one can read the word; the ducks look at the two
export function l5(G, { boat, body, letters, hues, halo, ring, ducks, oars, y, at: T, word, abc, clear, bubs }) {
  const M = magOf(G), marks = { a: [T.x + 1.27, y + 0.1, T.z, 0], b: [T.x + 0.02, y + 0.1, T.z, 0] }, F = friends(G, marks, 2.2, { lens: 0.2, floor: y + 0.1 }), X = new THREE.Object3D(), o = V(), q = V(), S = Array.from({ length: 12 }, () => M.glow({ x: 0, y: -40, z: 0, size: 0.8, color: 0xffd8f0, k: 0.0001 })); let W = [...'DUCK'];
  const path = (j, t, v) => { const n = W.length, u = soft(t / 2), a = (1 - u) * -7.2 + (j - (n - 1) / 2) * (0.31 + 0.44 * (1 - u)), rx = 4.3, rz = 3.2; return v.set(T.x + rx * Math.sin(a), 0, T.z + rz * Math.cos(a) - 0.2); };
  return makeEnd(G, { secs: 4.2, from: 1.4, at: [T.x, 0, T.z], marks, held: 1,
    lens: [[0, [T.x + 2.2, 4.2, T.z + 10.6], [T.x - 0.5, 0.3, T.z], 47], [2, [T.x + 0.6, 3.6, T.z + 9.6], [T.x, 0.05, T.z], 44], [4.2, [T.x, 3.3, T.z + 9], [T.x, 0.1, T.z], 43]],
    start() { clear(); W = [...(word() || 'duck').toUpperCase()]; for (const L of letters) G.only(null, L); for (const q of oars) q.visible = false; },
    cues: [[0.1, () => G.snd.play('splash'), 'sound'], ...[0, 1, 2, 3, 4].map((i) => [1.7 + i * 0.09, () => { if (i < W.length) { G.snd.play('letter', i); path(i, 2, o); ring(o.x, o.z, 2.2); } }]), [1.2, () => G.snd.play('quack'), 'sound'], ...F.cues],
    play(t) {
      const b = 0.05 * Math.sin(t * 1.9); boat.position.set(T.x, y + b, T.z); boat.rotation.set(0.02 * Math.sin(t * 1.7), Math.PI / 2, 0.03 * Math.sin(t * 1.3)); boat.updateMatrixWorld(); for (const w of ['a', 'b']) { marks[w][1] = y + 0.1 + b; G.P[w].pos.y = marks[w][1]; }
      const c = [0, 0, 0]; W.forEach((ch, j) => { path(j, t, o); path(j, t + 0.03, q); const h = j % 3, calm = between(t, 1.7, 2.1), yaw = Math.atan2(q.x - o.x, q.z - o.z) * (1 - calm) + Math.PI / 2 * calm, up = 0.35 * Math.sin(cl((t - 1.75 - j * 0.09) / 0.4) * Math.PI); X.position.set(o.x, y + 0.14 + 0.06 * Math.sin(t * 3 + j) + up, o.z); X.rotation.set(0, yaw + 0.2 * Math.sin(t * 9 + j) * (1 - 0.6 * calm), 0); X.scale.setScalar(0.95); X.updateMatrix(); body[h].setMatrixAt(c[h]++, X.matrix); halo[j].move(o.x, X.position.y + 0.2, o.z, 3.2); halo[j].tone(hues[h]); halo[j].set(0.6 + 0.5 * up); for (const L of letters) { L.P.setXYZW(j, o.x, X.position.y + 0.86, o.z, 1.18); L.C.setX(j, abc.indexOf(ch)); } });
      body.forEach((m, i) => { m.count = c[i]; m.instanceMatrix.needsUpdate = true; }); for (const L of letters) { L.g.instanceCount = W.length; L.P.needsUpdate = L.C.needsUpdate = true; }
      let n = 0; for (let i = 0; i < 6; i++) { const u = (t * 0.3 + i * 0.37) % 1, a = i * 1.05 + 0.4, r = 5.2 + (i % 3) * 1.3, s = (0.35 + 0.16 * (i % 3)) * Math.min(1, u * 6) * (u > 0.92 ? (1 - u) / 0.08 : 1); X.position.set(T.x + r * Math.cos(a) + 0.3 * Math.sin(t * 2 + i), y + 0.3 + 5.4 * u, T.z - 2.6 - r * 0.4 * Math.abs(Math.sin(a))); X.rotation.set(0, 0, 0); X.scale.setScalar(Math.max(0.01, s)); X.updateMatrix(); bubs.setMatrixAt(n++, X.matrix); } bubs.count = n; bubs.instanceMatrix.needsUpdate = true;
      S.forEach((g, i) => { const u = (t * 0.24 + i * 0.29) % 1, a = i * 2.4; g.move(T.x + (3 + i % 5) * Math.cos(a), y + 6 * u, T.z - 2 + 3.4 * Math.sin(a), 0.5 + (i % 3) * 0.2); g.set(0.8 * Math.sin(u * Math.PI)); });
      Object.values(ducks).forEach((d, i) => { const s = i === 0 ? 1 : -1, far = i > 1; const dx = far ? 40 : s * (6.6 - 0.9 * soft(t / 1.6)), dz = -1.8; d.m.visible = !far; d.m.scale.setScalar(0.62); d.m.position.set(T.x + dx, y + 0.1 * Math.sin(t * 2.4 + i) + 0.35 * Math.max(0, Math.sin((t - 1.1) * 7 + i)) * (t > 1.1 && t < 3.4 ? 1 : 0), T.z + dz); d.m.rotation.set(0, Math.atan2(-dx, -dz + 1.5), 0.05 * Math.sin(t * 3 + i)); d.glow.move(T.x + dx, y + 1.5, T.z + dz, far ? 0 : 4); });
      F.play(t); },
    words: ['GOOD NIGHT, DUCK!', 'Six words. The water stays in.'], wordsAt: 2.9 });
}

// ---------- level 6, GLUE AND WIND: the shelf is still dark. Click: the big lamp flickers and is on, the strings of lights follow, and the wind of the right one lifts the leaves; they dance in a ring round the two in the golden light
export function l6(G, { last, leaves, top, light }) {
  const n = leaves.L.length, X = leaves.X, M = magOf(G), marks = { a: [0.63, top, 107.2, -0.1], b: [-0.63, top, 107.2, 0.1] }, F = friends(G, marks, 1.75);
  return makeEnd(G, { secs: 3.8, from: 1.4, at: [0, top, 108], marks, held: 1, back: 1,
    lens: [[0, [0, top + 1.25, 101.6], [0, top + 3.6, 111], 58], [1.6, [0, top + 1.35, 101.2], [0, top + 3.4, 111], 60], [3.8, [0, top + 1.8, 101], [0, top + 2.5, 110], 58]],
    start() { last.away(); G.add(leaves.m); leaves.m.position.set(0, top, 107.6); leaves.gone = 0; leaves.set = true; leaves.t = 0; leaves.m.visible = false; },
    cues: [[0.4, () => { light(); }], [0.4, () => G.snd.play('switch'), 'sound'], [0.75, () => G.snd.play('glow'), 'sound'], [1, () => { M.puff({ x: 0, y: top + 0.4, z: 107.6 }, { n: 12, color: 0xffd27a, size: 1, up: 2.4, out: 4 }); }], ...F.cues],
    play(t) {
      const u = between(t, 0.9, 2.2); leaves.m.visible = t > 0.9; for (let i = 0; i < n; i++) { const l = leaves.L[i], a = i * 2.4 + t * (2.1 - 0.5 * (i % 3)), r = 3.1 + 1.6 * ((i * 0.618) % 1), y = (0.2 + 5.2 * ((i * 0.38 + t * 0.12) % 1)) * u; X.position.set(Math.cos(a) * r, y, 0.7 + Math.sin(a) * r * 0.62); X.rotation.set(l.b + t * 3, a + 1.6, 0.5 * Math.sin(t * 4 + i)); X.scale.setScalar(l.s * u * 0.55); X.updateMatrix(); leaves.m.setMatrixAt(i, X.matrix); } leaves.m.instanceMatrix.needsUpdate = true;
      F.play(t); },
    words: ['LIGHTS ON!', 'You are a bright team'], wordsAt: 2.4 });
}

// ---------- level 8, THE GRUMPY CLOCK: its hands fly round to twelve, and it strikes; at every stroke it hops, a ring of light runs over the floor, and the stars dance
export function l8(G, { D, z }) {
  const M = magOf(G), marks = { a: [0.63, 0, z - 4.7, -0.05], b: [-0.63, 0, z - 4.7, 0.05] }, F = friends(G, marks, 2.05, { hug: 1 }), B = [1.15, 1.55, 1.95], R = rings(G, 6, 0xffd48a, 0.05), lamp = M.lamp({ x: 0, z: z - 4, r: 17, color: 0xffc070, k: 1.7 }); let m0 = 0; lamp.on = 0;
  return makeEnd(G, { secs: 4.2, from: 1.05, at: [0, 0, z - 4], marks,
    lens: [[0, [0, 2.4, z - 15.2], [0, 6.9, z], 60], [2, [0, 2.3, z - 15.4], [0, 6.5, z], 61], [3, [0, 2.2, z - 14.9], [0, 6.3, z], 62], [4.2, [0, 2.1, z - 12.6], [0, 5.7, z], 67]],
    start() { for (const w of ['a', 'b']) G.look(w, null); D.clock.g.position.z = z; if (D.table && D.table[2] && D.table[2].away) D.table[2].away();   /* (the bell on the table stood before the clock's face) */ m0 = ((D.h % 12) * 60 + D.m) % 720; D.clock.mood = 'glad'; D.clock.dance = 0; D.clock.dizzy = 0; },
    cues: [[0.15, () => G.snd.play('tock'), 'sound'], [0.4, () => G.snd.play('tock', 1), 'sound'], [0.65, () => G.snd.play('tock', 2), 'sound'], ...B.flatMap((b, i) => [[b, () => G.snd.play('bell'), 'sound'], [b, () => { M.puff({ x: (i - 1) * 4.5, y: 9, z: z - 3 }, { n: 12, color: [0xffd27a, 0xff9ac8, 0xa8b8ff][i], size: 1.3, up: 2, out: 4 }); }]]), [2.3, () => { D.clock.dance = 1; }], ...F.cues],
    play(t) {
      const u = soft((t - 0.1) / 1), m = m0 + (1440 - m0) * u; D.h = Math.floor((m + 30) / 60) % 12; D.m = Math.round(m) % 60; const k = between(t, B[0], B[0] + 0.2); if (Math.abs(k - lamp.on) > 0.02 || (k === 1 && lamp.on < 1)) { lamp.on = k; M.dirty(); }
      B.forEach((b, i) => { const q = t - b, h = q > 0 && q < 0.38 && !D.clock.dance ? Math.sin(q / 0.38 * Math.PI) : 0; if (h) { D.clock.g.position.y = 0.8 * h; D.clock.g.scale.set(1 - 0.03 * h, 1 + 0.05 * h, 1); } R.show(i * 2, 0, 0.09, z - 1.5, 3 + 14 * out(q / 1.5), q > 0 ? 0.6 * (1 - cl(q / 1.5)) : 0); R.show(i * 2 + 1, 0, 0.08, z - 1.5, 2 + 12 * out((q - 0.12) / 1.5), q > 0.12 ? 0.35 * (1 - cl((q - 0.12) / 1.5)) : 0); });
      F.play(t); },
    words: ['THANK YOU!', 'It is twelve o\'clock, and the clock is happy'], wordsAt: 2.9 });
}

// ---------- level 7, PAPER PLANE: the plane does not just fly away. It draws a heart of stars into the northern lights, and they wave
export function l7(G, { plane, x = 0, y = 32.5, z = 393, floor = 9, S = 0.46 }) {
  const marks = { a: [0.63, floor, 369.4, 0.1], b: [-0.63, floor, 369.4, -0.1] }, H5 = friends(G, marks, 2.55), M = magOf(G), n = G.E.low ? 40 : 60, A = 0.35, B = 2.6, at = (u, v) => { const s = Math.PI + u * 6.2832; return v.set(x + S * 16 * Math.sin(s) ** 3, y + S * (13 * Math.cos(s) - 5 * Math.cos(2 * s) - 2 * Math.cos(3 * s) - Math.cos(4 * s)), z); }, p = V(), q = V(), P = Array.from({ length: n }, (_, i) => { at(i / n, p); return M.glow({ x: p.x, y: p.y, z: p.z, size: 3, color: i % 2 ? 0xffc860 : 0xff9ad8, k: 0.0001, kind: i % 3 ? 'spark' : 'halo', speed: 1.4 }); }), W = plane.userData.glow;
  return makeEnd(G, { secs: 4, from: 1.5, at: [0, floor, 370], marks,
    lens: [[0, [0, floor + 1.3, 361.6], [0, floor + 4.4, 376], 56], [1.6, [0, floor + 1.35, 361], [0, floor + 5.6, 376], 60], [4, [0, floor + 1.45, 361.4], [0, floor + 5.4, 376], 60]],
    cues: [[0.3, () => G.snd.play('whistle', 1), 'sound'], ...[0.6, 1, 1.4, 1.8, 2.2].map((t, i) => [t, () => G.snd.play('piece', i), 'sound']), ...H5.cues],
    play(t, dt) {
      const u = (t - A) / (B - A), beat = t > B ? 0.55 * Math.max(0, Math.sin((t - B) * 7)) * Math.exp(-(t - B)) : 0; P.forEach((g, i) => { const f = cl((u - i / n) * 14); g.set(f <= 0 ? 0.0001 : (i % 3 ? 1 : 0.55) * f * (1 + 1.2 * Math.exp(-8 * Math.max(0, u - i / n)) + beat)); });
      // the plane: in from the left, along the heart, then up and away
      const s = 0.62; if (u < 0) { at(0, p); p.x += 26 * -u * 2; p.y -= 6 * u; at(0.004, q); q.x += 0; } else if (u < 1) { at(u, p); at(u + 0.012, q); } else { const e = (t - B) / 1.4; at(0, p); p.x -= 24 * e * e + 4 * e; p.y += 16 * e; q.copy(p); q.x -= 3; q.y += 1.6; }
      plane.visible = t < 4 && !(u > 1.75); plane.position.copy(p); if (u < 0) q.set(p.x - 3, p.y - 0.4, p.z); plane.up.set(0, 1, 0); plane.lookAt(q); plane.scale.setScalar(s); plane.updateMatrixWorld(); W.forEach((g, j) => { q.set((j ? 2.7 : -2.7), 0.86, -2.75).applyMatrix4(plane.matrixWorld); g.move(q.x, q.y, q.z, plane.visible ? 2.6 : 0); });
      H5.play(t); },
    words: ['WELCOME HOME!', 'What a flight'], wordsAt: 2.9 });
}
