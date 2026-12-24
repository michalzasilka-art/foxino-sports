// FUTURE KIT · nothing stands between the lens and the hero (Coder 4, 24 Dec 2026)
// The lens stops at solid things, but it can pass behind big scenery that is not solid: a gate of coral, a hill, a tall plant. What hides the hero or fills the picture there is left out of HIS picture for that moment; the partner still sees it, and its shadow stays.
//   D.clear = seeThrough(H, /^(coral|kelp|hill)/)            H = a kit (kit.js), the names = the pieces it may leave out. After every piece is placed
//   D.clear.update(dt, [{ cam, at }, …])                     before H.update, in every picture: the lens and the place of the feet of each half. [] = everything is drawn (films, rides)
// For a few single things (K.thing of a kit) that stand beside the way there is the small form, it asks only their box:
//   const way = inTheWay(box)      K.hides = (lens) => way(lens, lens, feet)      box = a THREE.Box3 in the world; lens = cam.position, feet = the place of the hero of that lens. true = leave it out of that picture
// It asks real triangles (the far form of the piece), one half after the other, about seven times a second. H.root needs no turn or size of its own.
import * as THREE from '/penalty/lib/three.module.min.js';
export function seeThrough(H, names, { every = 0.14, keep = 0.35 } = {}) {
  const MAT = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), R = new THREE.Raycaster(), v = new THREE.Vector3(), o = new THREE.Vector2(), GRID = [], out = []; for (let a = 0; a < 4; a++) for (let b = 0; b < 5; b++) GRID.push([(a + 0.5) / 2 - 1, (b + 0.5) / 2.5 - 1]);
  const L = H.all.filter((h) => names.test(h.name) && !/-low$/.test(h.name)).map((h) => { const m = new THREE.Mesh(h.p.far || h.p.near, MAT); m.matrixAutoUpdate = false; h.gone = [false, false]; return { h, m, r: h.p.r * Math.max(1, h.sx, h.sz), t: [0, 0] }; }); let wait = 0, turn = 0, was = 0;
  const hit = (q, far) => { R.far = far; out.length = 0; q.m.raycast(R, out); return out.length > 0; };
  H.skip = (h, i) => !!h.gone && h.gone[i];
  return { all: L, update(dt, looks) {
    const n = looks.length; let news = false; if (n !== was) { was = n; for (const q of L) for (const i of [0, 1]) if (q.h.gone[i]) { q.h.gone[i] = false; q.t[i] = 0; news = true; } }
    if (n && (wait -= dt) <= 0) { wait = every / n; const i = turn = (turn + 1) % n, { cam, at } = looks[i], e = cam.position, far = Math.hypot(at.x - e.x, at.y + 0.9 - e.y, at.z - e.z); cam.updateMatrixWorld();
      for (const q of L) { const h = q.h; let a = 0, b = 0;
        if (h.seen && Math.hypot(h.x - e.x, h.y - e.y, h.z - e.z) < far + q.r) { q.m.matrixWorld.copy(h.m);
          for (const y of [0.35, 0.9, 1.5]) { v.set(at.x, at.y + y, at.z).sub(e); const d = v.length(); R.set(e, v.divideScalar(d)); if (hit(q, d - 0.35)) a++; }
          for (const [x, y] of GRID) { R.setFromCamera(o.set(x, y), cam); const y1 = R.ray.direction.y; if (hit(q, Math.min(far * 0.7, y1 < -0.01 ? Math.max(0, e.y - at.y) / -y1 : 1e3))) b++;   /* (not through the ground he stands on) */ } }
        if (a >= 2 || b >= 6 || (a && b >= 4)) q.t[i] = keep; else if (!a && b < 3) q.t[i] -= every; const gone = q.t[i] > 0; if (gone !== h.gone[i]) { h.gone[i] = gone; news = true; } } }
    if (news) H.sort(looks.map((l) => l.cam)); } };
}
// key = whose picture (anything that stays the same). It is left out when it hides two of three points of the hero, or fills the picture from nearer than `near` metres; it comes back a little later than it went, so it never flickers
export function inTheWay(box, { near = 2.6 } = {}) {
  const gone = new Set(), q = new THREE.Box3(), R = new THREE.Ray(), p = new THREE.Vector3(), d = new THREE.Vector3();
  return (key, e, at) => {
    const more = gone.has(key) ? 0.6 : 0; let n = 0; q.copy(box).expandByScalar(more / 2);
    for (const y of [0.35, 0.9, 1.5]) { d.set(at.x - e.x, at.y + y - e.y, at.z - e.z); const l = d.length(); R.set(e, d.divideScalar(l)); if (R.intersectBox(q, p) && p.distanceTo(e) < l - 0.3) n++; }
    q.clampPoint(e, p).sub(e); const l = p.length(); d.set(at.x - e.x, at.y + 0.9 - e.y, at.z - e.z).normalize(); const yes = n >= 2 || l < 1e-3 || (l < near + more && p.dot(d) > 0.3 * l);
    if (yes) gone.add(key); else gone.delete(key); return yes; };
}
