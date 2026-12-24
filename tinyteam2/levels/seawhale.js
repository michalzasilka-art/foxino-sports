// TINY TEAM 2 · planet 5 · BUBBLE OCEAN: THE WHALE IS THE RED THREAD (Coder 4, 24 Dec 2026). After every word he comes nearer and does something he has not done before, so one wants the next word because of him:
//   1 he answers with rings of sound · 2 he looks over the wall and winks · 3 he blows bubbles, and both float up in them · 4 he bows and shows the two places on his back · 5 he turns a somersault and lies down at the quay
// While the pipes play the word he is already on his way; then the two halves are one picture for ACT seconds (G.wide) and he has it for himself. In between he waits at his place (REST), a little nearer each time.
//   const A = makeActs(G, D, from);      from() = where he is now { x, y, z, yaw }
//   A.start(n, wait)      act n begins in `wait` seconds (the way there takes that long)      A.pose(T) -> his pose, or null when he is free      A.fx(dt)      A.ended = when the last one was over
import * as THREE from '/penalty/lib/three.module.min.js';
import { P5 } from './sealand.js?v=3';
import * as FUTURE from '/shared/future/future.js?v=1';
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, turn = (a, b) => { let d = b - a; while (d > PI) d -= 2 * PI; while (d < -PI) d += 2 * PI; return d; }, bump = (s, a, b, c, d) => sm((s - a) / (b - a)) * (1 - sm((s - c) / (d - c)));
export const ACT = 3.1;   // (seconds)
// where he waits after n words: x, height, metres behind the pipes
export const REST = [[-15, 10, 55], [12, 9, 42], [-11, 8, 35], [12, 8, 27], [-11, 7.5, 25], [0, 0, 0]];
// pose(s, o): s = seconds since he began (he arrives with s = 0), o = z of the pipes      lens(s, o) -> [from, to, angle, never further back than this z (the arch)]
const ACTS = {
  1: { say: 'Listen! The whale answers.', pose: (s, o) => ({ x: -3 + 0.5 * Math.sin(s * 2), y: 8.2 + 0.3 * Math.sin(s * 3), z: o + 21, yaw: PI + 0.22 + 0.06 * Math.sin(s * 3), roll: 0.13 * Math.sin(s * 3.6), look: 0.6 }), lens: (s, o) => [[3.4 - 0.5 * s, 3.1, o - 9 + 0.5 * s], [-0.6, 5.6, o + 12], 50] },
  2: { say: 'Look! He says hello.', pose: (s, o) => ({ x: 6.4 - 2.2 * sm(s / 0.9), y: 7.4 + 0.25 * Math.sin(s * 2.6), z: o + 15.6 - 1.6 * sm(s / 0.9), yaw: PI + 0.5 - 0.95 * sm((s - 1.3) / 0.8), roll: -0.26 * bump(s, 0.3, 0.9, 1.4, 1.9) + 0.24 * bump(s, 1.6, 2.1, 2.6, 3.1), look: 1, wow: bump(s, 0.4, 0.8, 1, 1.3), glad: 1.5 * bump(s, 1.05, 1.2, 1.35, 1.5) + 1.5 * bump(s, 2.2, 2.35, 2.5, 2.65) }), lens: (s, o) => [[-1.2, 3.2, o - 10.6 + 0.5 * s], [0.8, 4.9, o + 7], 52] },
  3: { say: 'Bubbles! Up you go!', pose: (s, o) => ({ x: 0, y: 4.5 + 0.5 * bump(s, 0, 0.7, 0.8, 1.1), z: o + 21.4 + 1.4 * bump(s, 0, 0.7, 0.8, 1), yaw: PI, pitch: -0.2 * bump(s, 0, 0.7, 0.8, 1) + 0.08 * bump(s, 0.8, 1, 2.4, 3), roll: 0.05 * Math.sin(s * 9) * bump(s, 0.8, 1, 2.3, 2.7), look: 0.4, wow: bump(s, 0, 0.6, 2.4, 2.9) }), lens: (s, o) => [[1 - 0.3 * s, 6.2, o - 5.5 + 0.4 * s], [0, 4.7, o + 11], 54] },
  4: { say: 'Look! There is room for two.', pose: (s, o) => ({ x: 1.4 * Math.sin(s * 0.8), y: 9 - 0.9 * bump(s, 0.1, 1, 2.2, 3), z: o + 36, yaw: PI + 0.34 * Math.sin(s * 0.9 + 0.3), pitch: 0.62 * bump(s, 0.1, 0.9, 2.3, 3.1), roll: 0.1 * Math.sin(s * 2.2), look: 0.5, glad: 0.4 }), lens: (s, o) => [[-5 + 0.9 * s, 11.6, o + 15.5 + 0.8 * s], [0.4, 7.4, o + 33], 54, o + 15.6] },
  5: { say: 'He is so happy!', pose: (s) => { const u = sm(s / 2.3), a = 2 * PI * u, d = sm((s - 1.9) / 1.2), W = P5.whale; return { x: 0, y: (6.5 + 5 * (1 - Math.cos(a))) * (1 - d) + W.y * d, z: 258 + 4.6 * Math.sin(a) + (W.z - 258) * d, yaw: PI, pitch: -a, look: 0.8 * d, glad: 0.4, wow: 1 - d }; }, lens: (s) => [[4.2 - 0.6 * s, 3, 222.6 + 0.6 * s], [0, 8.4 - 2.8 * sm((s - 1.6) / 1.4), 256], 60] },
};
export function makeActs(G, D, from) {
  const S = { n: 0, o: 0, t: 0, ta: -99, on: false, f: null, ended: -99, k: 0, blew: false, at: new THREE.Vector3() }, p = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, look: 0, glad: 0, wow: 0, swim: 0.5 }, L = [], eye = new THREE.Vector3();
  // the rings of sound: four, always there, so nothing is made while one plays
  for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.045, 6, 34), FUTURE.material('glow', { color: [0xffd76a, 0xff9fc6, 0xb7a4ff, 0x9fe8ff][i], own: 1 })); m.visible = false; m.userData.noCast = true; G.add(m); L.push({ m, t: -9, x: 0, y: 0, z: 0 }); }
  const mouth = (d = 10.5, up = 0) => ({ x: p.x + Math.sin(p.yaw) * d * Math.cos(p.pitch), y: p.y + up - Math.sin(p.pitch) * d, z: p.z + Math.cos(p.yaw) * d * Math.cos(p.pitch) });
  const A = { get on() { return S.on; }, get ended() { return S.ended; }, get n() { return S.n; }, get s() { return G.T - S.ta; }, rings: L,
    start(n, wait) { const a = ACTS[n]; if (!a) return; Object.assign(S, { n, o: P5.reefs[D.r].organ, t: G.T, ta: G.T + wait, on: true, f: { ...from() }, k: 0, blew: false });
      G.after(wait - 0.45, () => G.wide({ at: S.at, come: 0.6, go: 0.6, play: (t, dt, cam, as) => A.lens(cam, as) })); G.after(wait + 0.1, () => G.say('ab', a.say, 2300)); G.after(wait + ACT - 0.5, () => { if (D.step < 8) G.wide(null); }); },
    // a tall picture opens the lens wider first (he must not get lost in the haze), then it stands a little further back
    lens(cam, as) { const s = Math.max(0, G.T - S.ta), [f, t, w0, near = -99] = ACTS[S.n].lens(Math.min(s, ACT + 0.5), S.o), h = Math.tan(w0 * PI / 360) * Math.max(1, 1.05 / as), w = Math.atan(Math.min(0.8, h)) * 360 / PI, k = Math.max(1, h / 0.8); eye.set(f[0], f[1], f[2]); cam.position.set(t[0] + (f[0] - t[0]) * k, Math.max(2.2, t[1] + (f[1] - t[1]) * k), Math.max(near, t[2] + (f[2] - t[2]) * k)); cam.up.set(0, 1, 0); cam.lookAt(t[0], t[1], t[2]); if (Math.abs(cam.fov - w) > 0.01) { cam.fov = w; cam.updateProjectionMatrix(); } S.at.set(p.x, Math.max(0, p.y - 3), p.z - 6); },
    pose(T) {
      if (!S.on) return null; const s = T - S.ta, a = ACTS[S.n]; if (s > ACT) { S.on = false; S.ended = T; return null; }
      Object.assign(p, { pitch: 0, roll: 0, look: 0, glad: 0, wow: 0, swim: 0.45 }, a.pose(Math.max(0, s), S.o)); if (s < 0) { const u = sm((T - S.t) / Math.max(0.1, S.ta - S.t)), f = S.f; for (const k of ['x', 'y', 'z']) p[k] = f[k] + (p[k] - f[k]) * u; p.yaw = f.yaw + turn(f.yaw, p.yaw) * sm(u * 1.4); p.pitch = (f.pitch || 0) * (1 - u) + p.pitch * u; p.roll = (f.roll || 0) * (1 - u) + p.roll * u + 0.2 * Math.sin(u * PI) * Math.sign(p.x - f.x); p.swim = 1; } return p; },
    fx(dt) {
      const T = G.T, s = T - S.ta; for (const r of L) { const u = (T - r.t) / 1.5; r.m.visible = u >= 0 && u < 1; if (!r.m.visible) continue; const e = 0.94 * u; r.m.position.set(r.x + (eye.x - r.x) * e, r.y + (eye.y - r.y) * e, r.z + (eye.z - r.z) * e); r.m.lookAt(eye); r.m.scale.setScalar((0.8 + 2.4 * u) * (1 - sm((u - 0.8) / 0.2)) + 0.01); } if (!S.on || s < 0) return; const n = S.n;
      if (n === 1 && S.k < 4 && s > 0.1 + S.k * 0.42) { const m = mouth(9.6, 0.6); Object.assign(L[S.k], { t: T, ...m }); S.k++; D.B.puff(m.x, m.y, m.z, { n: 7, r: 0.3, wide: 1.6, up: 1.4, push: { x: 0, y: 0, z: -7 } }); }
      if (n === 2 && !S.blew && s > 1.05) { S.blew = true; G.snd.play('bubble'); const m = mouth(7, 4.4); D.B.puff(m.x, m.y, m.z, { n: 16, r: 0.24, wide: 0.7, up: 3.4, secs: 1.8 }); }
      if (n === 3 && s > 0.85 && s < 2.5) { if (!S.blew) { S.blew = true; G.snd.play('splash'); G.snd.play('bubble'); D.blown = T + 0.35; } const m = mouth(10, 0.2); if (Math.random() < dt * 34) D.B.puff(m.x, m.y, m.z, { n: 3, r: 0.55, wide: 2.2, up: 1.2, secs: 2.2, push: { x: (Math.random() - 0.5) * 16, y: -2, z: -26 } }); }
      if (n === 5 && s < 2.2 && Math.random() < dt * 40) D.B.puff(p.x + (Math.random() - 0.5) * 6, p.y, p.z, { n: 3, r: 0.34, wide: 3, up: 1.6, secs: 2 }); if (n === 5 && !S.blew && s > 0.2) { S.blew = true; G.snd.play('whistle'); }
    } };
  return A;
}
