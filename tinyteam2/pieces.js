// TINY TEAM 2 · the big models of a planet (Coder 1, 23 Dec 2026): a GLB with pieces "Name" and their far form "Name_LOD1", moving parts "Name_Part" and "Name_LOD1_Part" (Blender B's diner.glb, food.glb)
//   const P = await loadPieces(url, { low, colour, near: 24 });     near (also for one piece) = up to how many metres from its edge the fine form is drawn (Low: a third of it)
//   const p = P.make('Door', { x, y, z, yaw, s, root, cast });       -> { g (the group), each('Door_L', (node) => …) for a part of both forms }      P.has('Door')
//   from: 0 = who stands inside it sees the simple form (a hall whose hull only shows from outside)
//   (a picture that is too full, future.js full(): the fine form only half as far)
//   P.update(rdt, lenses);                                           in every picture. Each half of the split screen gets its own form (layers 1 and 2 of the core); one lens = one form
// One drawing for every node. The shapes are shared by all copies and stay when a level is closed.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { fit, full } from './future.js?v=2';
const FILES = new Map(), v = new THREE.Vector3();
// is a thing that stands upright (o = { x, z, yaw, w: its width, lo, hi: from which height to which }) between a lens and the one it looks at?
export function between(eye, at, o) { const c = Math.cos(o.yaw || 0), s = Math.sin(o.yaw || 0), z = (p) => (p.x - o.x) * s + (p.z - o.z) * c, a = z(eye), b = z(at); if (a * b >= 0) return false; const u = a / (a - b), x = eye.x + (at.x - eye.x) * u - o.x, w = eye.z + (at.z - eye.z) * u - o.z, y = eye.y + (at.y + 0.5 - eye.y) * u, l = x * c - w * s; return Math.abs(l) < o.w / 2 + 0.3 && y > (o.lo || 0) - 0.4 && y < (o.hi || 3) + 0.4; }
export function loadPieces(url, o = {}) { if (!FILES.has(url)) FILES.set(url, new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url).then((g) => { const r = fit(g.scene, { one: true, colour: o.colour }); r.traverse((m) => { if (m.isMesh) m.userData.shared = true; }); return r; })); return FILES.get(url).then((s) => pieces(s, o)); }
function pieces(scene, { low = false, near = 24 } = {}) {
  const L = [], find = (n) => scene.getObjectByName(n), D = low ? near / 3 : near; let wait = 0, fuller = false;
  const P = { list: L, has: (n) => !!find(n),
    make(n, o = {}) {
      const one = (name) => { const s = find(name); if (!s) return null; const c = s.clone(true); c.position.set(0, 0, 0); c.traverse((m) => { if (m.isMesh) m.userData = { ...m.userData, shared: true }; }); return c; }, a = one(n), b = one(n + '_LOD1'), g = new THREE.Group(); if (!a) throw new Error('no piece ' + n); g.name = n; g.add(a); if (b) g.add(b);
      const box = new THREE.Box3().setFromObject(a), r = box.getSize(new THREE.Vector3()).length() / 2, c = box.getCenter(new THREE.Vector3()), s = o.s || 1; g.position.set(o.x || 0, o.y || 0, o.z || 0); g.rotation.y = o.yaw || 0; g.scale.setScalar(s); if (o.cast === false) g.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.noCast = true; } });
      const A = [], B = []; a.traverse((m) => { if (m.isMesh) A.push(m); }); if (b) b.traverse((m) => { if (m.isMesh) B.push(m); });
      const p = { name: n, g, a, b, r: r * s, c: c.multiplyScalar(s), key: '', only: 0, pairs: new Map(), dead: false,
        each(part, f) { let q = p.pairs.get(part); if (!q) { q = [a.name === part ? a : a.getObjectByName(part), b && b.getObjectByName(part.replace(n, n + '_LOD1'))].filter(Boolean); p.pairs.set(part, q); } q.forEach(f); return p; }, A, B, near: low ? Math.min(D, o.near ?? D) : o.near ?? D, from: o.from ?? -1e9 };
      if (o.root) o.root.add(g); L.push(p); g.userData.piece = p; wait = 0; return p; },
    update(dt, lenses) { if (full() !== fuller) { fuller = !fuller; wait = 0; } if ((wait -= dt) > 0) return; wait = 0.14; const two = lenses.length > 1, fu = full(), k = fu ? 0.5 : 1;
      for (const p of L) { if (!p.b) continue; v.copy(p.c).applyQuaternion(p.g.quaternion).add(p.g.getWorldPosition(P.v)); let key = ''; for (let i = 0; i < (two ? 2 : 1); i++) { const d = v.distanceTo(lenses[i].position) - p.r, was = p.key[i]; key += d > (low && two && p.r > 2.4 ? -1e9 : p.near * k) + (was === 'f' ? -1 : 1) * 0.6 || d < p.from + (fu ? 2 : 0) ? 'f' : 'n'; }
        if (key + p.only === p.last) continue; p.key = key; p.last = key + p.only; apply(p, two); } },
    // lenses that must not see it now, because it stands between them and their player: bits, 1 = the first lens, 2 = the second one
    veil(p, bits, two) { if (!two && bits) bits = 3; if ((p.hide || 0) === bits) return; p.hide = bits; if (p.key) apply(p, two); },
    see(p, who) { p.only = who === 'a' ? 1 : who === 'b' ? 2 : 0; wait = 0; },   // (only one player sees it; null = both)
    v: new THREE.Vector3() };
  const apply = (p, two) => { const key = p.key, na = key[0] === 'n', nb = two ? key[1] === 'n' : na, h = p.hide || 0, put = (l, x, y) => { x = x && p.only !== 2 && !(h & 1); y = y && p.only !== 1 && !(h & 2); for (const m of l) { m.visible = x || y; if (x || y) m.layers.set(x && y ? 0 : x ? 1 : 2); } }; put(p.A, na, nb); if (p.b) put(p.B, !na, !nb); };
  return P;
}
