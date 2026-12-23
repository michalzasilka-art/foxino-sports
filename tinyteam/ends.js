// TINY TEAM · the endings (Coder 1, 23 Dec 2026): what happens in the 3 to 4 seconds between the last task of a level and its result card. Made only from what is in the level; built with it, hidden, and drawn once behind its card.
//   in build:  ends.l2(G, {...})      one line; the core starts it when the level is won (L1: with one star), the same on both devices and in one wide picture for both halves
// A film:  makeEnd(G, { secs: 3.6, from: 1.8, at: [x, y, z], marks: { a: [x, y, z, yaw], b: [...] }, lens: [[t, [x, y, z], [x, y, z] it looks at, fov, 'cut'?], ...], cues: [[t, f, 'sound'?], ...], play(t, dt), start(d), words: ['WE DID IT!', 'small'], wordsAt: 2.2 })
//   from = where it starts from the second time on (cues before it are done at once, but not those with 'sound') · the lens moves softly from line to line · t stands still at secs while the card is up
import * as THREE from '/penalty/lib/three.module.min.js';
export const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), soft = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, between = (t, a, b) => soft((t - a) / (b - a)), out = (t) => 1 - (1 - cl(t)) ** 3;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), WIDE = 16 / 9;

export function makeEnd(G, o) {
  const at = V(...o.at), p0 = V(), p1 = V(), q0 = V(), q1 = V(), L = o.lens; let next = 0;
  const F = { secs: o.secs ?? 3.6, from: o.from ?? 1.8, always: !!o.always, at, cues: o.cues || [], o,
    start(d) {
      next = 0; G.quiet = false; for (const w of ['a', 'b']) { const m = o.marks[w]; G.P[w].held = false; G.speed(w, 1); G.pose(w, ''); G.put(w, { x: m[0], y: m[1], z: m[2] }, m[3] ?? 0); G.P[w].ground = true; G.P[w].air = 0; G.mood(w, ''); }
      if (o.start) o.start(d); for (; next < F.cues.length && F.cues[next][0] < F.t0; next++) if (!F.cues[next][2]) F.cues[next][1](); },
    play(t, dt, cam, as) {
      for (; next < F.cues.length && F.cues[next][0] <= t; next++) F.cues[next][1](); if (o.play) o.play(t, dt);
      if (o.words && !F.said && t >= (o.wordsAt ?? F.secs - 1.5) && t < F.secs) { F.said = true; G.big(o.words[0], o.words[1] || '', (F.secs - t) * 1000 + 100); }
      // the lens: between two lines softly; on a narrow picture it opens wider, and what is still missing it goes back
      let i = 0; while (i < L.length - 1 && L[i + 1][0] <= t) i++; const a = L[i], b = L[i + 1] && L[i + 1][4] !== 'cut' ? L[i + 1] : a, k = a === b ? 0 : soft((t - a[0]) / (b[0] - a[0])); p0.fromArray(a[1]).lerp(p1.fromArray(b[1]), k); q0.fromArray(a[2]).lerp(q1.fromArray(b[2]), k);
      const f = Math.tan(((a[3] || 42) + ((b[3] || 42) - (a[3] || 42)) * k) * Math.PI / 360) * Math.max(1, WIDE * 0.86 / as), v = Math.min(f, 0.75), back = Math.min(1.5, f / v); cam.position.copy(q0).addScaledVector(p0.sub(q0), back); cam.up.set(0, 1, 0); cam.lookAt(q0); cam.fov = Math.atan(v) * 360 / Math.PI; cam.aspect = as; cam.updateProjectionMatrix(); },
  }; F.cues.sort((x, y) => x[0] - y[0]); G.film(F); return F;
}
// a hop of one of the two (each device moves both itself: nothing goes over the net during a film)
export const hop = (G, w, high = 0.8) => { const p = G.P[w]; p.vel.y = Math.sqrt(2 * G.MOVE.g * high); p.ground = false; p.on = null; };
// he turns round, softly: call it in play
export const turn = (G, w, from, to, k) => { G.P[w].yaw = from + Math.atan2(Math.sin(to - from), Math.cos(to - from)) * soft(k); };
// the two together: they look at the thing, turn to each other, HIGH FIVE, and turn to the lens. Marks 1.25 m apart; t0 = when they turn. Gives { cues, play(t) }
export const FIVE = 'throw', CLAP = 0.2, HANDS = 1.75;   /* (the move of the figures, when and how high the hands meet) */
export function friends(G, marks, t0, { lens = Math.PI, floor = marks.a[1] } = {}) {
  const [a, b] = [marks.a, marks.b], x = (a[0] + b[0]) / 2, z = (a[2] + b[2]) / 2, ya = Math.atan2(b[0] - a[0], b[2] - a[2]), yb = ya + Math.PI, hit = t0 + 0.34 + CLAP, in3 = lens + 0.42 * Math.sign(Math.sin(ya - lens) || 1), in4 = lens + 0.42 * Math.sign(Math.sin(yb - lens) || 1), star = G.mag.glow({ x, y: floor + HANDS, z, size: 2.6, color: 0xffe2a0, k: 0.0001, kind: 'spark', speed: 9 });
  return { hit, cues: [[t0 + 0.34, () => { G.act('a', FIVE); G.act('b', FIVE); }], [hit, () => { G.snd.play('slap'); G.sfx.cheer(); }, 'sound'], [hit, () => { G.mag.puff({ x, y: floor + HANDS, z }, { n: 12, color: 0xffd27a, size: 0.7, up: 1.6, out: 2.6, secs: 0.8 }); }], [hit + 0.5, () => { G.mood('a', 'win'); G.mood('b', 'win'); }]],
    play(t) { star.set(t > hit ? 1.5 * Math.exp(-5 * (t - hit)) + 0.0001 : 0.0001); if (t < hit + 0.3) { turn(G, 'a', a[3], ya, (t - t0) / 0.32); turn(G, 'b', b[3], yb, (t - t0) / 0.32); } else { turn(G, 'a', ya, in3, (t - hit - 0.3) / 0.4); turn(G, 'b', yb, in4, (t - hit - 0.3) / 0.4); } } };
}
// rings of light that run over water or floor: R.show(i, x, y, z, r, k)
export function rings(G, n, color, thin = 0.06) {
  const g = new THREE.RingGeometry(1 - thin, 1, 72).rotateX(-Math.PI / 2), L = Array.from({ length: n }, () => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.visible = false; m.frustumCulled = false; m.userData.noCast = m.userData.keep = true; m.renderOrder = 4; return G.add(m); });
  return { show(i, x, y, z, r, k) { const m = L[i]; m.visible = k > 0.004 && r > 0.01; m.position.set(x, y, z); m.scale.setScalar(Math.max(0.01, r)); m.material.opacity = k; }, hide() { for (const m of L) m.visible = false; } };
}

// ---------- level 2, HOT AND COLD: the three full glasses stand side by side and ring, one after the other; each time a ring of light runs over the dark water, and the two ducks come to look
export function l2(G, { glasses, ducks, others = [], last, y }) {
  const T0 = [0.45, 0.95, 1.45], X = [9.2, 0, -9.2], Z = [121, 123, 121], R = rings(G, 6, 0x5ff0e0, 0.05), M = G.mag, glory = M.lamp({ x: 0, z: 121, r: 34, color: 0x58f0e0, k: 1.7 }), candle = M.lamp({ x: 9.4, z: 113, r: 11, color: 0xff8c30, k: 3 }), candle2 = M.lamp({ x: -10.4, z: 113.4, r: 10, color: 0xff8c30, k: 2.2 }), marks = { a: [0.63, 0, 109.4, 0.1], b: [-0.63, 0, 109.4, -0.1] }, F = friends(G, marks, 1.75); glory.on = candle.on = candle2.on = 0;
  return makeEnd(G, { secs: 3.8, from: 1.4, at: [0, 0, 110], marks,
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

// ---------- level 6, GLUE AND WIND: the shelf is still dark. Click: the big lamp flickers and is on, the strings of lights follow, and Rob's wind lifts the leaves; they dance in a ring round the two in the golden light
export function l6(G, { last, leaves, top, light }) {
  const n = leaves.L.length, X = leaves.X, M = G.mag, marks = { a: [0.63, top, 107.2, -0.1], b: [-0.63, top, 107.2, 0.1] }, F = friends(G, marks, 1.75);
  return makeEnd(G, { secs: 3.8, from: 1.4, at: [0, top, 108], marks,
    lens: [[0, [0, top + 1.25, 101.6], [0, top + 3.6, 111], 58], [1.6, [0, top + 1.35, 101.2], [0, top + 3.4, 111], 60], [3.8, [0, top + 1.8, 101], [0, top + 2.5, 110], 58]],
    start() { last.away(); G.add(leaves.m); leaves.m.position.set(0, top, 107.6); leaves.gone = 0; leaves.set = true; leaves.t = 0; leaves.m.visible = false; },
    cues: [[0.4, () => { light(); }], [0.4, () => G.snd.play('switch'), 'sound'], [0.75, () => G.snd.play('glow'), 'sound'], [1, () => { M.puff({ x: 0, y: top + 0.4, z: 107.6 }, { n: 12, color: 0xffd27a, size: 1, up: 2.4, out: 4 }); }], ...F.cues],
    play(t) {
      const u = between(t, 0.9, 2.2); leaves.m.visible = t > 0.9; for (let i = 0; i < n; i++) { const l = leaves.L[i], a = i * 2.4 + t * (2.1 - 0.5 * (i % 3)), r = 3.1 + 1.6 * ((i * 0.618) % 1), y = (0.2 + 5.2 * ((i * 0.38 + t * 0.12) % 1)) * u; X.position.set(Math.cos(a) * r, y, 0.7 + Math.sin(a) * r * 0.62); X.rotation.set(l.b + t * 3, a + 1.6, 0.5 * Math.sin(t * 4 + i)); X.scale.setScalar(l.s * u * 0.55); X.updateMatrix(); leaves.m.setMatrixAt(i, X.matrix); } leaves.m.instanceMatrix.needsUpdate = true;
      F.play(t); },
    words: ['LIGHTS ON!', 'You are a bright team'], wordsAt: 2.4 });
}

// ---------- level 7, PAPER PLANE: the plane does not just fly away. It draws a heart of stars into the northern lights, and they wave
export function l7(G, { plane, x = 0, y = 32.5, z = 393, floor = 9, S = 0.46 }) {
  const marks = { a: [0.63, floor, 369.4, 0.1], b: [-0.63, floor, 369.4, -0.1] }, H5 = friends(G, marks, 2.55), M = G.mag, n = G.E.low ? 40 : 60, A = 0.35, B = 2.6, at = (u, v) => { const s = Math.PI + u * 6.2832; return v.set(x + S * 16 * Math.sin(s) ** 3, y + S * (13 * Math.cos(s) - 5 * Math.cos(2 * s) - 2 * Math.cos(3 * s) - Math.cos(4 * s)), z); }, p = V(), q = V(), P = Array.from({ length: n }, (_, i) => { at(i / n, p); return M.glow({ x: p.x, y: p.y, z: p.z, size: 3, color: i % 2 ? 0xffc860 : 0xff9ad8, k: 0.0001, kind: i % 3 ? 'spark' : 'halo', speed: 1.4 }); }), W = plane.userData.glow;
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
