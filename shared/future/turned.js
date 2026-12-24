// FUTURE KIT · a world whose two halves are turned in the picture (Coder 2, 24 Dec 2026): the folding sheet (fold.js), a floor with somebody on its underside (flip.js)
// Everything is worked out FLAT: walking, floors, zones, walls, the lens, words. Only what is drawn is turned: the lens and the figure of a player with the matrix of the half he is in, so everybody sees himself upright and the other half as a wall or a ceiling.
//   const T = makeTurned({ scene });
//   T.open(F, P, FIG);  T.close();       F = { k, turn, group(side), asFlat(fn), update(dt), moving } as makeFold gives it. A sheet of another kind also gives: side(place, was) → 1 | -1 (else x > 0 = 1), at(s, matrix) → the matrix for s = -1 .. 1 (else round z by F.turn * s), lean(s) → its angle
//   T.update(dt)                         once a picture, after the players have moved: moves the sheet, says who is in which half. Who goes over the line is turned in 0.4 s
//   T.m.a, T.m.b                         flat → world, for each player;  T.wp.a, T.wp.b his place in the world;  T.angle(w)
//   T.lens(cam, w, flat)                 the lens has been worked out flat: flat keeps that place, the lens goes to its half; cam.userData.turn = its angle (for a sky that stays still: F.calm)
//   T.wall(w, from, dir, far)            how far a line runs in his flat world before it meets the other half (it stands there like a wall)
//   T.flat(fn)                           both figures are worked out while all lies flat;  T.cams(w, lenses, fn) = the lenses as the figure w sees them, flat
//   T.item(it, P)                        a thing (pos, yaw, by, fly, weight): it.tm = its matrix: its half, the half of who holds it, or upright in the middle between two.   T.mesh(it) after the figures: puts it.mesh there
//   T.put(place, it?)                    a flat place → the world (changes the vector);  T.blob(instanced mesh, i, matrix), T.jets(mesh of jets.js) turn what has been set flat
//   T.sync(k)                            the partner's device says how far its sheet is: a sheet that stays behind for more than 0.7 s follows
import * as THREE from '/penalty/lib/three.module.min.js';
const M4 = () => new THREE.Matrix4(), V = () => new THREE.Vector3(), cl = (v, a, b) => Math.max(a, Math.min(b, v)), ID = M4();

export function makeTurned({ scene, people = ['a', 'b'], secs = 0.4 }) {
  const hold = {}, m = {}, wp = {}, s = {}, side = {}, a = V(), b = V(), c = V(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), M = M4(), I = M4(), half = { 1: M4(), '-1': M4() }, keep = []; let F = null, who = null, figs = null, late = 0, ran = false;
  for (const w of people) { m[w] = M4(); wp[w] = V(); s[w] = 1; side[w] = 1; const g = hold[w] = new THREE.Group(); g.name = 'turned-' + w; g.matrixAutoUpdate = false; }
  const sideOf = (p, was = 0) => (F.side ? F.side(p, was) : was && p.x * was > -0.3 ? was : p.x < 0 ? -1 : 1), lean = (k) => (F.lean ? F.lean(k) : F.turn * k), at = (k, o) => (F.at ? F.at(k, o) : o.makeRotationZ(lean(k))), set = (w, x) => { const g = hold[w]; g.matrix.copy(x); g.matrixWorldNeedsUpdate = true; };
  const T = { m, wp, get on() { return !!F; }, get F() { return F; }, get moving() { return !!F && !!F.moving; }, side: (w) => side[w], angle: (w) => (F ? lean(s[w]) : 0), sideOf: (p) => (F ? sideOf(p) : 1),
    open(f, P, FIG) { T.close(); F = f; who = P; figs = FIG; late = 0; for (const w of people) { side[w] = s[w] = sideOf(P[w].pos); const g = hold[w]; (FIG[w].root.parent || scene).add(g); g.add(FIG[w].root); } T.update(0); return f; },
    close() { if (!F) return; for (const w of people) { const g = hold[w]; if (g.parent) g.parent.add(figs[w].root); g.removeFromParent(); m[w].identity(); } for (const k of keep) delete k.userData.turn; keep.length = 0; F = null; },
    update(dt) { if (!F) return; if (F.update) F.update(dt); at(1, half[1]); at(-1, half[-1]); for (const w of people) { const p = who[w].pos; side[w] = sideOf(p, side[w]); s[w] += cl(side[w] - s[w], -2 * dt / secs, 2 * dt / secs); at(Math.abs(s[w]) >= 1 ? s[w] : Math.sin(s[w] * Math.PI / 2), m[w]); set(w, m[w]); wp[w].copy(p).applyMatrix4(m[w]); } },
    lens(cam, w, flat) { if (flat) flat.copy(cam.position); cam.position.applyMatrix4(m[w]); cam.quaternion.premultiply(q.setFromRotationMatrix(m[w])); if (cam.userData.turn == null) keep.push(cam); cam.userData.turn = lean(Math.abs(s[w]) >= 1 ? s[w] : Math.sin(s[w] * Math.PI / 2)); cam.updateMatrixWorld(true); return cam; },
    wall(w, from, dir, far) { if (!F || F.side || F.k < 0.02) return far; const e = 2 * F.turn, nx = side[w] * Math.sin(e), ny = Math.cos(e), h = nx * from.x + ny * from.y, v = nx * dir.x + ny * dir.y; return v < -1e-4 && h > 0 ? Math.min(far, Math.max(0, (h - Math.min(0.4, h * 0.5)) / -v)) : far; },
    flat(fn) { if (!F) return fn(); const go = () => { for (const w of people) { set(w, ID); hold[w].updateMatrixWorld(true); } try { fn(); } finally { for (const w of people) set(w, m[w]); } }; if (F.asFlat) F.asFlat(go); else go(); },
    cams(w, l, fn) { if (!F) return fn(); I.copy(m[w]).invert(); q2.setFromRotationMatrix(I); const old = l.map((k) => [k.position.x, k.position.y, k.position.z, k.quaternion.x, k.quaternion.y, k.quaternion.z, k.quaternion.w]); for (const k of l) { k.position.applyMatrix4(I); k.quaternion.premultiply(q2); k.updateMatrixWorld(true); } try { return fn(); } finally { l.forEach((k, i) => { const o = old[i]; k.position.set(o[0], o[1], o[2]); k.quaternion.set(o[3], o[4], o[5], o[6]); k.updateMatrixWorld(true); }); } },
    put(p, it = null) { return F ? p.applyMatrix4(it && it.tm ? it.tm : half[sideOf(p)]) : p; },
    item(it, P) { const t = it.tm || (it.tm = M4()), n = it.by.length; if (n > 1) { const x = P.b.pos.x - P.a.pos.x, z = P.b.pos.z - P.a.pos.z, l = 0.6 / Math.max(0.6, Math.hypot(x, z)); /* (where their hands are) */ a.set(P.a.pos.x + x * l, it.pos.y, P.a.pos.z + z * l).applyMatrix4(m.a); b.set(P.b.pos.x - x * l, it.pos.y, P.b.pos.z - z * l).applyMatrix4(m.b); const u = Math.min(1, it.hk ?? 1); c.copy(it.pos).applyMatrix4(M.copy(half[it.sd || sideOf(it.pos)])); a.add(b).multiplyScalar(0.5).lerp(c, 1 - u).sub(it.pos); t.makeTranslation(a.x, a.y, a.z); }
      else if (n && it.weight < 2) t.copy(m[it.by[0]]); else if (it.fly && !F.side) at(cl(it.pos.x / 0.6, -1, 1), t); else { it.sd = sideOf(it.pos, it.sd || 0); t.copy(half[it.sd]); } },
    // after the figures: both hands have found the thing where it is flat (and may have moved it a little), now it goes where it is seen
    mesh(it) { const o = it.mesh; if (!it.tm || !o.visible) return; M.compose(o.position, o.quaternion, o.scale).premultiply(it.tm); if (o.parent && o.parent !== scene) { o.parent.updateWorldMatrix(true, false); M.premultiply(I.copy(o.parent.matrixWorld).invert()); } M.decompose(o.position, o.quaternion, c); },
    blob(im, i, x) { im.getMatrixAt(i, M); im.setMatrixAt(i, M.premultiply(x)); im.instanceMatrix.needsUpdate = true; },
    jets(o) { const g = o.geometry, p = g.attributes.iP, d = g.attributes.iD; for (let i = 0; i < Math.min(p.count, g.instanceCount); i++) { a.fromBufferAttribute(p, i); const x = near(a); a.applyMatrix4(x); p.setXYZ(i, a.x, a.y, a.z); a.fromBufferAttribute(d, i).transformDirection(x); d.setXYZ(i, a.x, a.y, a.z); } },
    sync(k) { if (!F || !F.to || F.moving || Math.abs(F.k - k) < 0.04) { late = 0; return; } const t = performance.now(); if (!late) late = t; else if (t - late > 700) { late = 0; F.to(k, 0.5); } } };
  // light under a shoe belongs to the player it is near to (while he is being turned it turns with him)
  const near = (p) => { for (const w of people) { const o = who[w].pos; if (Math.abs(p.x - o.x) < 1.2 && Math.abs(p.z - o.z) < 1.2 && Math.abs(p.y - o.y) < 2.6) return m[w]; } return half[sideOf(p)]; };
  return T;
}
