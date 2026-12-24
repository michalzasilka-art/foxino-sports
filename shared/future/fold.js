// FUTURE KIT · the folding sheet: a floor in two halves that fold up along the line x = 0, so for each player his own wall is the floor (Blender C, 24 Dec 2026)
// The pieces come out of a GLB of yours: panel (8 m long, 14 m wide, from the line to the side), hinge, tape, panel-flap (16 m long), panel-end-1, panel-end-2, hinge-end, each also as …-far. How such a set is built: blender/tf-c/planet3/PARCELS.md
// Nothing here knows a game or a planet. Everything is placed and played FLAT (x > 0 = the left half, side 1; x < 0 = the right half, side -1); only the pictures are turned.
//   import { makeFold } from '/shared/future/fold.js?v=1';
//   const F = makeFold({ THREE, K, z0: -8, z1: 88 });        K = makeKit(the scene of your GLB) (kit.js). Lays panels, hinges, flaps, tape and ends from z0 to z1 (steps of 16 m)
//   F.add('block', { x: 7, z: 12, color })                   like K.add; its half comes from x (or side: 1 | -1). More: tilt (radians, round its own hinge), sy, slide: { x, y, tilt } = where it lies when the sheet is folded. F.add(name, o, K2) takes it from another kit, F.floor(o, K2) a whole platform
//   F.group(1).add(thing)                                    trees with moving parts (K.thing), figures, shadows, words: put them where they are flat, the group turns them
//   scene.add(K.done());  F.to(1);  F.to(0);                 fold up, lay flat, in F.secs seconds (both stand still meanwhile). F.set(0.4) = at once. F.k = how far, 0 .. 1
//   F.update(dt)  -> true while it moves                     in every picture, before K.update(dt, flat places, lenses)
//   F.mat(1), F.mat(-1)                                      always the same two Matrix4: flat -> world. The lens, the figures and everything they carry are multiplied by the matrix of their half
//   F.asFlat(() => FIG.a.update(...))                          everything that works with places in the world (figures, both hands on a thing, rays) is worked out while both halves lie flat for a moment; nobody sees it
//   F.calm(DAY.sky), F.calm(planet)                          the sky and what hangs in it turn with every lens: the horizon stays still, only the other half rises. (cam.userData.turn = the turn of this lens in radians; without it, it is read from the lens)
//   play(root, moves, 'carton-wall', 0.5)                    moving nodes of a thing: moves = its list [node, 'position' | 'rotation' | 'scale', axis, from, to], 0 = as in the file, 1 = the other end
export const SHEET = { angle: 45, flap: [6, 30], wide: 14, road: 5, secs: 2.6, step: 8 };
const D = Math.PI / 180, ease = (t) => t * t * t * (t * (6 * t - 15) + 10), mix = (a, b, k) => a + (b - a) * k;

export function play(root, moves, name, k) { for (const [n, how, ax, a, b] of moves) if (n.startsWith(name)) { const o = root.getObjectByName(n); if (o) o[how][ax] = mix(a, b, k); } return root; }

export function makeFold({ THREE, K, z0 = -8, z1 = 56, angle = SHEET.angle, flap = SHEET.flap, secs = SHEET.secs, tape = true, ends = true, flaps = true } = {}) {
  const M = { 1: new THREE.Matrix4(), '-1': new THREE.Matrix4(), 0: new THREE.Matrix4() }, G = {}, L = [], q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new THREE.Vector3(), s = new THREE.Vector3(), m = new THREE.Matrix4(), PI = Math.PI;
  for (const i of [1, -1]) { const g = G[i] = new THREE.Group(); g.name = i > 0 ? 'fold-left' : 'fold-right'; g.matrixAutoUpdate = false; g.matrix = M[i]; }
  const F = { k: 0, secs, kits: new Set(), list: L, get turn() { return F.k * angle * D; }, get flap() { return mix(flap[0], flap[1], F.k) * D + F.shut * (PI / 2 - mix(flap[0], flap[1], F.k) * D); }, shut: 0, angle: (side) => side * F.k * angle * D,
    mat: (side) => M[side > 0 ? 1 : side < 0 ? -1 : 0], group: (side) => G[side > 0 ? 1 : -1],
    world: (side, v) => v.applyMatrix4(F.mat(side)), flat: (side, v) => v.applyMatrix4(m.copy(F.mat(side)).invert()),
    // a piece of a kit that belongs to one half: kit.js draws it with the turned matrix, near and far form as always
    put(h, o = {}) { const f = h.fold = { x: h.x, y: h.y, z: h.z, yaw: h.yaw, side: o.side ?? (h.x < 0 ? -1 : 1), tilt: o.tilt || 0, sy: o.sy ?? 1, slide: o.slide || null, hinge: !!o.hinge };
      h.move = (x, y, z, yaw = f.yaw) => { f.x = x; f.y = y; f.z = z; f.yaw = yaw; if (o.side == null && !o.part) f.side = x < 0 ? -1 : 1; set(h); return h; }; h.lean = (t) => { f.tilt = t; set(h); return h; }; h.half = (side) => { f.side = side; set(h); return h; }; L.push(h); set(h); return h; },
    add(name, o = {}, kit = K) { know(kit); return F.put(kit.add(name, o), o); },
    floor(o, kit = K) { const r = kit.floor(o), side = o.side ?? (r.x < 0 ? -1 : 1); know(kit); for (const h of r.pieces) F.put(h, { side, part: true }); return r.move(r.x, r.y, r.z, r.yaw); },
    to(k, t = F.secs) { go = { a: F.k, b: k, t: 0, T: Math.max(0.01, t) }; return F; }, get moving() { return !!go; },
    set(k) { go = null; F.k = k; turn(); return F; },
    update(dt) { if (!go) return false; go.t = Math.min(go.T, go.t + dt); F.k = mix(go.a, go.b, ease(go.t / go.T)); if (go.t >= go.T) { F.k = go.b; go = null; } turn(); return true; },
    close(k) { F.shut = k; turn(); return F; },                                   // the two outer walls come up until the box is shut (for an ending; the sheet has to be folded)
    asFlat(fn) { if (!F.k) return fn(); const a = M[1].clone(), b = M[-1].clone(), on = () => { for (const i of [1, -1]) G[i].updateMatrixWorld(true); }; M[1].identity(); M[-1].identity(); on(); try { return fn(); } finally { M[1].copy(a); M[-1].copy(b); on(); } },
    // for a page without the core of the game: a lens that is worked out flat goes to its half
    lens(cam, side) { cam.updateMatrix(); cam.matrix.premultiply(F.mat(side)); cam.matrix.decompose(cam.position, cam.quaternion, cam.scale); cam.userData.turn = F.angle(side); cam.updateMatrixWorld(true); return cam; },
    calm(o) { o.traverse((x) => { if (!x.isMesh && !x.isSprite) return; const own = x.matrixWorld.clone(), t = new THREE.Matrix4(); x.updateMatrixWorld(true); own.copy(x.matrixWorld); x.frustumCulled = false; const S = x.material;
        if (S.vertexShader && S.vertexShader.includes('mat3(viewMatrix) * position')) { S.vertexShader = S.vertexShader.replace('mat3(viewMatrix) * position', 'mat3(viewMatrix) * mat3(modelMatrix) * position'); S.needsUpdate = true; }
        const was = x.onBeforeRender; x.onBeforeRender = (r, sc, c, ...z) => { const a = c.userData.turn ?? lean(c); x.matrixWorld.multiplyMatrices(t.makeRotationZ(a), own); was.call(x, r, sc, c, ...z); }; }); return o; } };
  // the numbered floors (K.at): asked with flat places, whatever the sheet does
  const know = (kit) => { if (F.kits.has(kit)) return; F.kits.add(kit); const at = kit.at; kit.at = (x, y, z) => { const S = kit.all.filter((h) => h.fold && h.way >= 0 && !h.part), W = S.map((h) => [h.x, h.y, h.z]); for (const h of S) { h.x = h.fold.x; h.y = h.fold.y; h.z = h.fold.z; } const r = at(x, y, z); S.forEach((h, i) => { [h.x, h.y, h.z] = W[i]; }); return r; }; };
  let go = null; const cx = new THREE.Vector3(), cz = new THREE.Vector3();
  // how far a lens leans round z: its own "to the right" has no height when it is upright in its half
  function lean(c) { c.matrixWorld.extractBasis(cx, p, cz); return Math.abs(cz.z) > 0.2 ? Math.atan2(cx.y, Math.abs(cx.x)) * (cx.x < 0 ? -1 : 1) : 0; }
  function set(h) { const f = h.fold, k = f.slide ? ease(Math.min(1, Math.max(0, F.k * 1.25 - 0.25 * (f.slide.late ?? 0.5)))) : 0; let x = f.x, y = f.y, t = f.hinge ? F.flap : f.tilt; if (k) { x = mix(x, f.slide.x ?? x, k); y = mix(y, f.slide.y ?? y, k); t = mix(t, f.slide.tilt ?? t, k); }
    h.m.compose(p.set(x, y, f.z), q.setFromEuler(e.set(0, f.yaw, t)), s.set(h.sx, f.sy, h.sz)).premultiply(F.mat(f.side)); h.x = h.m.elements[12]; h.y = h.m.elements[13]; h.z = h.m.elements[14]; h.yaw = f.yaw; for (const [im, i] of h.in) { im.setMatrixAt(i, h.m); im.instanceMatrix.needsUpdate = true; } }
  function turn() { M[1].makeRotationZ(F.angle(1)); M[-1].makeRotationZ(F.angle(-1)); for (const i of [1, -1]) G[i].matrixWorldNeedsUpdate = true; for (const h of L) set(h); }
  // the sheet
  const n = flaps ? Math.max(1, Math.round((z1 - z0) / 16)) : Math.max(1, Math.round((z1 - z0) / 8)) / 2, W = SHEET.wide;   /* (without the outer walls it goes in steps of 8 m) */
  for (let i = 0; i < n * 2; i++) { const z = z0 + 8 * i + 4; F.put(K.add('hinge', { x: 0, z }), { side: 0 }); for (const sd of [1, -1]) { const yaw = sd > 0 ? 0 : PI; F.add('panel', { x: 0, z, yaw, side: sd }); if (flaps) F.add('hinge', { x: sd * W, z, yaw, side: sd }); if (tape) for (const d of [-2, 2]) F.add('tape', { x: 0, z: z + d, yaw, side: sd }); } }
  if (flaps) for (let i = 0; i < n; i++) for (const sd of [1, -1]) F.add('panel-flap', { x: sd * W, z: z0 + 16 * i + 8, yaw: sd > 0 ? 0 : PI, side: sd, hinge: true });
  if (ends) for (const [z, a] of [[z0, 0], [z0 + 16 * n, 1]]) { for (const sd of [1, -1]) { F.add((sd > 0) === !a ? 'panel-end-1' : 'panel-end-2', { x: 0, z, yaw: sd > 0 ? 0 : PI, side: sd }); if (flaps) F.add('hinge-end', { x: sd * W, z: z + (a ? -0.03 : 0.03), yaw: a ? PI : 0, side: sd }); } F.put(K.add('hinge-end', { x: 0, z: z + (a ? -0.03 : 0.03), yaw: a ? PI : 0 }), { side: 0 }); }
  F.z0 = z0; F.z1 = z0 + 16 * n; turn(); return F;
}
