// FUTURE KIT · the one wide picture of a great moment (Coder 4, 23 Dec 2026): both players in one lens, a house whose roof opens and which drifts through space
//   const w = makeWide(G, { x: 0, z: 3, r: 7.6, y0: 0, y1: 7.6, yaw: 0, cut: -4.4, sky: [sky], also: () => [item.pos, …] });
//   w.start()   w.play(t, dt, cam)   every picture, t = seconds since the start (the same three numbers as in G.film)   w.stop()   the sky comes to rest
// First it stands low and looks up while the roof opens, then it rises back until everything fits; after 3 s it goes as near as both players (and the things of also()) allow. It hardly turns: up on the stick stays "into the picture".
//   cut   the line (along its own way of looking) before which nothing is drawn: walls and doors in front of the hall are taken away as in a doll's house. null = nothing is cut
//   sky   things that turn slowly round the house, so it is the house that seems to drift: a mesh, or { turn(q) } for a painted sky (skyOf). axis, speed = round what and how fast (radians a second)
//   shake(k)   a bump: when everything falls down again
import * as THREE from '/penalty/lib/three.module.min.js';
const cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t, V = () => new THREE.Vector3();
// the painted sky of future.js: its planet with the ring and its moons wander, from where they stand to `to` = [degrees to the right of the lens, degrees high] in `secs`. Gives { sky, axis, speed } for makeWide
export function skyOf(day, { yaw = 0, to = [-14, 13], secs = 22 } = {}) {
  const U = day.sky.material.uniforms, L = [U.uBig.value, U.uRN.value, U.uSunB.value, ...U.uMoon.value], was = L.map((v) => new THREE.Vector3(v.x, v.y, v.z)), v = V(), a = to[0] * Math.PI / 180, h = to[1] * Math.PI / 180, end = new THREE.Vector3(Math.sin(yaw - a) * Math.cos(h), Math.sin(h), Math.cos(yaw - a) * Math.cos(h));
  return { sky: [{ turn(q) { L.forEach((u, i) => { v.copy(was[i]).applyQuaternion(q); u.x = v.x; u.y = v.y; u.z = v.z; }); } }], axis: was[0].clone().cross(end).normalize(), speed: was[0].angleTo(end) / secs };
}
export function makeWide(G, o = {}) {
  const Q = { x: 0, z: 0, r: 7.6, y0: 0, y1: 7.6, yaw: 0, fov: 44, cut: null, sky: [], also: null, min: [4.6, 2.7], near: 1, full: 3.0, axis: new THREE.Vector3(0.35, 1, 0.12).normalize(), speed: 0.055, top: 0.8, low: 0.93, side: 0.94, ...o }, R = V(), U = V(), F = V(), O = V(), p = V(), out = { d: 0, x: 0, y: 0 }, A1 = { ...out }, A2 = { ...out }, L = [], turned = [], was = [], q = new THREE.Quaternion();
  let now = null, k = 0, bump = 0, bumpV = 0, seen = null;
  // the nearest place from which all points of L are inside the picture: exact, no searching. top, low, side = how much of the half picture they may use (above is the card with the word)
  const fit = (n, tx, ty, r) => { let a = -1e9, b = -1e9, c = -1e9, d = -1e9; const s = tx * Q.side, t = ty * Q.top, l = ty * Q.low; for (let i = 0; i < n; i++) { p.copy(L[i]).sub(O); const x = p.dot(R), y = p.dot(U), z = p.dot(F); a = Math.max(a, x - z * s); b = Math.max(b, -x - z * s); c = Math.max(c, y - z * t); d = Math.max(d, -y - z * l); } r.d = Math.max((a + b) / (2 * s), (c + d) / (t + l)); r.x = (a - b) / 2; r.y = (c - r.d * t + r.d * l - d) / 2; return r; };
  const pt = (i, x, y, z) => { (L[i] = L[i] || V()).set(x, y, z); return i + 1; };
  const W = {
    on: false, get d() { return now ? now.d : 0; },
    start() { W.on = true; now = null; k = 0; bump = bumpV = 0; if (!turned.length) for (const s of Q.sky) { turned.push(s); was.push(s.turn ? null : { q: s.quaternion.clone(), p: s.position.clone() }); } return W; },
    stop() { W.on = false; if (seen) { seen.near = 0.1; seen.updateProjectionMatrix(); seen = null; } return W; },
    shake(f = 1) { bumpV -= 5 * f; return W; },
    play(t, dt, cam, as) {
      if (as && Math.abs(cam.aspect - as) > 1e-3) { cam.aspect = as; cam.updateProjectionMatrix(); }
      const P = G.P, yaw = Q.yaw, up = 1 - sm((t - 0.2) / 2.4), pitch = mix(0.15, -0.13, up), asp = cam.aspect, fov = Q.fov + (asp < 1.2 ? 12 * cl((1.2 - asp) / 0.6) : 0), ty = Math.tan(fov * Math.PI / 360), tx = ty * asp;
      F.set(Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)); R.set(-Math.cos(yaw), 0, Math.sin(yaw)); U.crossVectors(R, F); O.set(Q.x, (Q.y0 + Q.y1) / 2, Q.z);
      // everything: the floor all round, the far half of the roof's rim
      let n = 0; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, x = Q.x + Math.sin(a) * Q.r, z = Q.z + Math.cos(a) * Q.r; n = pt(n, x, Q.y0, z); if ((x - Q.x) * Math.sin(yaw) + (z - Q.z) * Math.cos(yaw) > -0.1) n = pt(n, x, Q.y1, z); } fit(n, tx, ty, A1);
      // the two (and what they look for), never nearer than a small room round them
      n = 0; let mx = 0, my = 0, mz = 0, m = 0; for (const w of ['a', 'b']) { const c = P[w]; if (c.out) continue; mx += c.pos.x; my += c.pos.y; mz += c.pos.z; m++; n = pt(n, c.pos.x + R.x * Q.near, c.pos.y + 1.9, c.pos.z + R.z * Q.near); n = pt(n, c.pos.x - R.x * Q.near, c.pos.y - 0.4, c.pos.z - R.z * Q.near); } if (!m) { mx = Q.x; my = 2; mz = Q.z; m = 1; } mx /= m; my = my / m + 0.8; mz /= m; for (const s of [-1, 1]) n = pt(n, mx + R.x * s * Q.min[0], my + s * Q.min[1], mz + R.z * s * Q.min[0]);
      if (Q.also) for (const c of Q.also()) { n = pt(n, c.x + R.x * 0.6, c.y + 0.6, c.z + R.z * 0.6); n = pt(n, c.x - R.x * 0.6, c.y - 0.5, c.z - R.z * 0.6); } fit(n, tx, ty, A2);
      const g = sm((t - Q.full) / 2.2), d = Math.min(A1.d, mix(A1.d, A2.d, g)), x = mix(A1.x, A2.x, g), y = mix(A1.y, A2.y, g);
      // it follows softly: back at once when somebody would leave the picture, nearer only slowly
      if (!now) now = { d: d * 0.8, x, y: y - 0.6 }; const f = (r) => 1 - Math.exp(-r * dt); now.d += (d - now.d) * f(d > now.d ? 3.4 : 1.1); now.x += (x - now.x) * f(2.4); now.y += (y - now.y) * f(2.4);
      { const s = Math.max(1, Math.ceil(dt / 0.012)), h = dt / s; for (let i = 0; i < s; i++) { bumpV += (-bump * 190 - 9 * bumpV) * h; bump += bumpV * h; } }
      const e = sm(t / 4), dx = 0.22 * Math.sin(t * 0.43) * e, dy = 0.16 * Math.sin(t * 0.31 + 1) * e; cam.position.copy(O).addScaledVector(R, now.x + dx).addScaledVector(U, now.y + dy + bump * 0.5).addScaledVector(F, -now.d); cam.up.set(0, 1, 0); p.copy(cam.position).add(F); cam.lookAt(p); cam.rotateZ(0.035 * Math.sin(t * 0.37) * e + bump * 0.02);
      const nr = Q.cut == null ? 0.1 : Math.max(0.1, Q.cut - (cam.position.x * Math.sin(yaw) + cam.position.z * Math.cos(yaw))); if (Math.abs(cam.fov - fov) > 0.01 || Math.abs(cam.near - nr) > 0.02) { cam.fov = fov; cam.near = nr; cam.updateProjectionMatrix(); } seen = cam;
      // the house drifts: the sky goes round it, slowly at first
      k += dt * Q.speed * sm(t / 5); q.setFromAxisAngle(Q.axis, k); turned.forEach((s, i) => { if (s.turn) { s.turn(q); return; } s.quaternion.copy(was[i].q).premultiply(q); s.position.copy(was[i].p).applyQuaternion(q); }); return W;
    },
    // is a place in the picture? (tests)
    sees(cam, x, y, z) { cam.updateMatrixWorld(); p.set(x, y, z).project(cam); return Math.abs(p.x) < 1 && Math.abs(p.y) < 1 ? [+p.x.toFixed(2), +p.y.toFixed(2)] : null; },
  };
  return W;
}
