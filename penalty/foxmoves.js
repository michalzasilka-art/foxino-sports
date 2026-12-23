// Foxino's moves for his football body (models/foxino-football.glb, unchanged): football (models/pk2/foxino-ball.bin) and tennis (sports/tennis/models2/foxino-tennis.bin) use the same player.
//   import { loadMoves, mend } from './foxmoves.js';
//   const MV = await loadMoves(new URL('models/pk2/foxino-ball.bin?v=1', import.meta.url).href);
//   const P = MV.on(fox);                 // fox = makeFoxinoGLB(...) / loadFoxino(): needs fox.bones. From now on do NOT call fox.apply() or settle(): this writes the bones itself
//   P.play('p_kick', 0.08);               // name, seconds of soft change from the pose he has now;  P.play(name, fade, { at: 0.2, speed: 1.1 })
//   P.update(dt);                         // every frame                       P.set('p_kick', t, dt)  = "show him at second t" when the game keeps the time itself
//   P.name, P.t, P.done, P.info           // info = the row of the json: T, loop, hit (seconds), ball ...
// The clips stand on the ground at y = 0 of fox.root, he looks along +z of the root; nothing sinks and nothing floats, so the root needs no height of its own (only extra height in a dive: diveRoot).
import * as THREE from './lib/three.module.min.js';

export async function loadMoves(url) {
  const r = await fetch(url); if (!r.ok) throw new Error('moves did not load: ' + url); const b = await r.arrayBuffer(), n = new DataView(b).getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n)));
  return { list: H.moves, head: H, on: (fox) => player(H, b, 8 + n, fox) };
}

const Q = 32767 / Math.SQRT1_2 * 0.999, ss = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };

function player(H, buf, base, fox) {
  const V = new DataView(buf), B = H.bones.map((n) => fox.bones[n]), hips = B[0], N = B.length, q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), ax = new THREE.Vector3();
  const F = Object.entries({ ...H.fingers, ...fox.fingers }).map(([n, [x, y, z, most]]) => ({ b: fox.bones[n], rest: fox.bones[n].quaternion.clone(), ax: new THREE.Vector3(x, y, z), most: most * Math.PI / 180, k: (n[0] === 'L' ? 0 : 1) + (n.includes('Index') ? 2 : 0) }));
  const from = B.map(() => new THREE.Quaternion()), fromP = new THREE.Vector3(), now = B.map((b) => b.quaternion.clone()), nowP = hips.position.clone(), curl = [0.25, 0.25, 0.25, 0.25], fromC = [...curl], ballP = new THREE.Vector3(), SC = 1.3 / 1.55;
  const quat = (o, q) => { const a = V.getInt16(o, true), b = V.getInt16(o + 2, true), c = V.getInt16(o + 4, true), k = (a & 1) + 2 * (b & 1), x = (a & ~1) / Q, y = (b & ~1) / Q, z = c / Q, w = Math.sqrt(Math.max(0, 1 - x * x - y * y - z * z)); return k === 0 ? q.set(w, x, y, z) : k === 1 ? q.set(x, w, y, z) : k === 2 ? q.set(x, y, w, z) : q.set(x, y, z, w); };
  const P = {
    fox, name: '', t: 0, speed: 1, done: false, info: null, fade: 0, ft: 0,
    has: (name) => !!H.moves[name],
    play(name, fade = 0.12, o = {}) { const m = H.moves[name]; if (!m) { console.warn('no move', name); return P; } for (let i = 0; i < N; i++) from[i].copy(now[i]); fromP.copy(nowP); for (let k = 0; k < 4; k++) fromC[k] = curl[k]; P.name = name; P.info = m; P.t = o.at || 0; P.speed = o.speed ?? 1; P.done = false; P.fade = P.first ? fade : 0; P.first = true; P.ft = 0; P.pose(); return P; },
    update(dt) { if (!P.info) return; P.t += dt * P.speed; P.ft += dt; if (!P.info.loop && P.t >= P.info.T) { P.t = P.info.T; P.done = true; } P.pose(); },
    // the game keeps the time: a new name starts a soft change by itself
    set(name, t, dt = 0, fade = 0.12) { if (name !== P.name) P.play(name, fade, { at: t }); P.t = t; P.ft += dt; P.done = !P.info.loop && t >= P.info.T; P.pose(); },
    // the middle of the ball while he has it (seconds P.info.held[0] .. [1]), in the world; null = he does not have it now
    ball(out) { const h = P.info && P.info.held; return h && P.t >= h[0] - 1e-3 && P.t <= h[1] + 1e-3 ? fox.root.localToWorld(out.copy(ballP).multiplyScalar(SC)) : null; },
    // tennis: puts the racket (origin in the grip, head along +Y, strings facing +-Z; a child of the scene) into his right hand; its size stays yours
    racket(o) { const g = fox.grip || H.grip /* (the new body, sports/models/fox2, brings the grip of his own hand) */, b = fox.bones.RightHand; if (!g) return o; b.updateWorldMatrix(true, false); b.localToWorld(o.position.set(g[0], g[1], g[2])); b.getWorldQuaternion(o.quaternion).multiply(q1.set(g[3], g[4], g[5], g[6])); return o; },
    // for a mover that mixes moves itself (sports/tennis/tennis2move.js): read(name, t, o) fills o.q (22 x 4, order P.bones), o.p (hips), o.x (4 x fingers, ball) and touches no bone; put(o, name, t) writes them
    bones: B, dur: (name) => H.moves[name].T,
    read(name, t, o) {
      const m = H.moves[name], last = m.n - 1; let x = t / m.T * last; x = m.loop ? ((x % last) + last) % last : Math.max(0, Math.min(last, x)); const f = Math.min(Math.floor(x), last - 1), u = x - f, a = base + m.at + f * H.step, b = a + H.step;
      for (let k = 0; k < 3; k++) o.p[k] = (V.getInt16(a + 2 * k, true) * (1 - u) + V.getInt16(b + 2 * k, true) * u) / 16384; for (let i = 0; i < N; i++) { quat(a + 6 + 6 * i, q0); quat(b + 6 + 6 * i, q1); const s = q0.dot(q1) < 0 ? -u : u, w = 1 - u, X = q0.x * w + q1.x * s, Y = q0.y * w + q1.y * s, Z = q0.z * w + q1.z * s, W = q0.w * w + q1.w * s, l = 1 / Math.sqrt(X * X + Y * Y + Z * Z + W * W), j = 4 * i; o.q[j] = X * l; o.q[j + 1] = Y * l; o.q[j + 2] = Z * l; o.q[j + 3] = W * l; }   // (two pictures of a clip are close together: the straight way is the round one)
      const e = H.step - 10; for (let k = 0; k < 4; k++) o.x[k] = (V.getUint8(a + e + 6 + k) * (1 - u) + V.getUint8(b + e + 6 + k) * u) / 200; for (let k = 0; k < 3; k++) o.x[4 + k] = (V.getInt16(a + e + 2 * k, true) * (1 - u) + V.getInt16(b + e + 2 * k, true) * u) / 8192; return o;
    },
    put(o, name, t) {
      P.name = name; P.info = H.moves[name]; P.t = P.info.loop ? ((t % P.info.T) + P.info.T) % P.info.T : t; hips.position.fromArray(o.p); nowP.copy(hips.position); for (let i = 0; i < N; i++) { B[i].quaternion.fromArray(o.q, 4 * i); now[i].copy(B[i].quaternion); } for (let k = 0; k < 4; k++) curl[k] = o.x[k]; ballP.fromArray(o.x, 4);
      for (const g of F) { const c = curl[g.k]; if (g.at === c) continue; g.at = c; q1.copy(g.rest).multiply(q0.setFromAxisAngle(ax.copy(g.ax), g.most * c)); g.b.quaternion.copy(q1); }
    },
    pose() {
      const m = P.info, last = m.n - 1; let x = P.t / m.T * last; x = m.loop ? ((x % last) + last) % last : Math.max(0, Math.min(last, x)); const f = Math.min(Math.floor(x), last - 1), u = x - f, a = base + m.at + f * H.step, b = a + H.step, w = P.fade > 0 ? ss(P.ft / P.fade) : 1;
      p0.set(V.getInt16(a, true), V.getInt16(a + 2, true), V.getInt16(a + 4, true)); p1.set(V.getInt16(b, true), V.getInt16(b + 2, true), V.getInt16(b + 4, true)); nowP.copy(p0.lerp(p1, u).multiplyScalar(1 / 16384)); if (w < 1) nowP.lerp(fromP, 1 - w); hips.position.copy(nowP);
      for (let i = 0; i < N; i++) { quat(a + 6 + 6 * i, q0).slerp(quat(b + 6 + 6 * i, q1), u); if (w < 1) q0.slerp(from[i], 1 - w); now[i].copy(q0); B[i].quaternion.copy(q0); }
      const o = H.step - 10; p0.set(V.getInt16(a + o, true), V.getInt16(a + o + 2, true), V.getInt16(a + o + 4, true)); p1.set(V.getInt16(b + o, true), V.getInt16(b + o + 2, true), V.getInt16(b + o + 4, true)); ballP.copy(p0.lerp(p1, u).multiplyScalar(1 / 8192));
      for (let k = 0; k < 4; k++) { const o = H.step - 4 + k, c = (V.getUint8(a + o) * (1 - u) + V.getUint8(b + o) * u) / 200; curl[k] = fromC[k] + (c - fromC[k]) * w; }
      for (const g of F) { g.at = null; g.b.quaternion.copy(g.rest).multiply(q0.setFromAxisAngle(ax.copy(g.ax), g.most * curl[g.k])); }
    },
  };
  return P;
}

// Where fox.root has to be at second t of a dive, so that the ball is between his palms exactly at the contact: out = place of the root (metres, the game's scale 1).
// home = where he stood, ball = the middle of the ball at the contact. Before the push he stands, in the air he flies to the ball, after the landing he slides on a little (`more`).
export function diveRoot(m, t, home, ball, out, more = 0.3) {
  const t0 = 0.13, s = Math.max(0, (t - t0) / (m.hit - t0)), u = Math.max(0, Math.min(1, (t - m.hit) / (m.land + 0.25 - m.hit))), go = s < 1 ? s ** 1.5 : 1 + more * (1 - (1 - u) ** 3), t1 = 0.17, y = t <= t1 || t >= m.land ? 0 : ((t - t1) * (m.land - t)) / ((m.hit - t1) * (m.land - m.hit));
  const dx = ball.x - m.ball[0] - home.x, dy = ball.y - m.ball[1] - home.y, dz = ball.z - m.ball[2] - home.z; return out.set(home.x + dx * go, home.y + Math.max(0, dy) * y, home.z + dz * Math.min(1, s));
}

// Two small repairs of the body as it comes from the file (the file itself stays as it is). Call it INSTEAD of the tail rule in foxino-glb.js: mend(mesh.geometry)
// 1. That rule (z < 0.095 and y < 0.44) leaves 19 torn triangles of the old tail hanging behind the shorts. The tail is a part of its own: every part that reaches behind z = 0 goes, nothing else.
// 2. One point of the shorts hangs by mistake on the little finger of his right hand: with the arm up it came through the back of the shirt as an orange spike.
export function mend(g) {
  const P = g.attributes.position, I = g.index.array, n = P.count, id = new Int32Array(n), key = new Map(), up = []; for (let i = 0; i < n; i++) { const k = `${Math.round(P.getX(i) * 1e4)},${Math.round(P.getY(i) * 1e4)},${Math.round(P.getZ(i) * 1e4)}`; let v = key.get(k); if (v === undefined) { v = up.length; key.set(k, v); up.push(v); } id[i] = v; }
  const find = (a) => { while (up[a] !== a) a = up[a] = up[up[a]]; return a; }; for (let t = 0; t < I.length; t += 3) { const a = find(id[I[t]]); up[find(id[I[t + 1]])] = a; up[find(id[I[t + 2]])] = a; }
  const back = new Set(); for (let t = 0; t < I.length; t++) if (P.getZ(I[t]) < 0) back.add(find(id[I[t]]));
  const keep = []; for (let t = 0; t < I.length; t += 3) if (!back.has(find(id[I[t]]))) keep.push(I[t], I[t + 1], I[t + 2]); g.setIndex(keep);
  const S = g.attributes.skinIndex, W = g.attributes.skinWeight, FINGER = 55; for (let i = 0; i < n; i++) if (Math.hypot(P.getX(i) - 0.0667, P.getY(i) - 0.3994, P.getZ(i) - 0.1287) < 0.002) { const w = [0, 1, 2, 3].map((k) => (S.getComponent(i, k) === FINGER ? 0 : W.getComponent(i, k))), a = w[0] + w[1] + w[2] + w[3]; w.forEach((x, k) => W.setComponent(i, k, x / a)); }
  W.needsUpdate = true; return g;
}
