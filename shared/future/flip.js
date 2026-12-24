// FUTURE KIT · a floor with two sides: one runs on top of it, the other on its underside, head down (Coder 2, 24 Dec 2026)
//   const F = makeFlip({ THREE, thick: 0.7 });   G.fold(F);        in build, before the first box (turned.js does the rest: lens, figures, things, light)
// The world of the underside is played FLAT and upright, far away to the side (x = F.apart): walking, walls, zones, things and words know nothing of head down. Only the picture is turned by half a turn, so for him the floor is under his feet and his partner hangs from it.
//   F.under(x, z, y = 0)       the flat place on the underside that lies right under (x, z) of the top side: G.box({ ...F.under(3, 8), w: 2, h: 1, d: 2 }), G.put('b', F.under(0, -6)), G.item({ ...F.under(1, 4), … }). Boxes and movers with such a place go to that side by themselves
//   F.group(-1).add(mesh)      your own pictures of the underside: flat places again (F.group(1) = the top side, the same as the world)
//   F.window(x, z, w, d)       here is a hole or glass in the floor, w x d wide (flat place on the top side; it counts for both): when the partner is near it and it lies in front of him, his lens looks down a little more, so he sees him through it
//   F.world(side, v), F.flat(side, v)      flat place → world and back. y = 0 is the ground on both sides; between them the floor is F.thick high
//   G.put(w, { ...F.under(x, z), turn: true })     he goes over to the other side: his picture turns round him once, softly, in 2 s (a number = so many seconds, not less than 1.8; without turn: at once)
//   G.headdown(w, true)        only on a ride or in a great moment, never on foot (one steers badly head down). the other way: HIS picture is turned round, now he hangs head down in it and the world is as the other one sees it. For the moments when both pictures shall fit together at the line; the sky stays still meanwhile. Left on the stick is left in the picture
// The same for both: left is left of the one who runs. Whoever shares a word or a picture through a window: it is mirrored for nobody, but it stands on its head for the other one.
export function makeFlip({ THREE, thick = 0.7, apart = 200 } = {}) {
  const PI = Math.PI, down = () => new THREE.Matrix4().makeRotationZ(PI).setPosition(apart, -thick, 0), M = { 1: new THREE.Matrix4(), '-1': down() }, U = down(), T = new THREE.Matrix4(), R = new THREE.Matrix4(), G = {}, v = new THREE.Vector3();
  for (const i of [1, -1]) { const g = G[i] = new THREE.Group(); g.name = i > 0 ? 'side-top' : 'side-under'; g.matrixAutoUpdate = false; g.matrix = M[i]; }
  const F = { flip: true, windows: [], window(x, z, w = 4, d = 4) { F.windows.push({ x, z, w, d }); return F; }, k: 1, turn: 0, moving: false, thick, apart, side: (p) => (p.x > apart / 2 ? -1 : 1), group: (i) => G[i > 0 ? 1 : -1], mat: (i) => (i > 0 ? M[1] : U),
    under: (x, z, y = 0) => ({ x: apart - x, y, z }), world: (i, p) => (i > 0 ? p : p.applyMatrix4(U)), flat: (i, p) => (i > 0 ? p : p.applyMatrix4(T.copy(U).invert())),
    lean: (k) => -PI * (1 - k) / 2,
    // k = 1 on top, -1 under it; between them he turns round the middle of the floor where he is
    at(k, o, p = null, side = k < 0 ? -1 : 1) { if (side < 0) o.copy(U); else o.identity(); if (Math.abs(k) >= 1 && Math.sign(k) === side) return o; const a = side < 0 ? PI * (1 + k) / 2 : -PI * (1 - k) / 2, x = p ? v.copy(p).applyMatrix4(o).x : 0, y = -thick / 2; return o.premultiply(R.makeTranslation(-x, -y, 0)).premultiply(R.makeRotationZ(a)).premultiply(R.makeTranslation(x, y, 0)); },
    asFlat(fn) { M[-1].identity(); G[-1].updateMatrixWorld(true); try { return fn(); } finally { M[-1].copy(U); G[-1].updateMatrixWorld(true); } } };
  return F;
}
