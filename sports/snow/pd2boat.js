// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the five dragon boats with their crews. A boat lies on the waves (bow and stern each on its own piece of water), surges with
// every stroke, leans with its crew. Foxino sits at the back in the middle, his six in front of him, the drummer in the bow looks back at them, before him the dragon's head.
// Models: Blender D (models/paddling2/boats.glb). As long as one is missing, a grey-box shape takes its place.
import { toyMaterial, roundBox, paint } from '../toy/toykit.js?v=3';
import { makeRower, CREW, PULL } from './pd2row.js?v=1';
import { hullHalf } from './pd2water.js?v=1';

export const TEAMS = {
  fox: { name: 'FOXINO', hull: 0x7a3fe0, deep: 0x4a2a9c, trim: 0xffc22e, coat: 0xff8a1a, fur: 0x8d55e0 },
  bear: { name: 'BEAR CREW', hull: 0xff5f57, deep: 0xb22f4a, trim: 0xffd98a, coat: 0xf2413f, fur: 0x9a5a34 },
  hare: { name: 'HARE FORCE', hull: 0x3fc463, deep: 0x1f7d55, trim: 0xffe07a, coat: 0x2fae5a, fur: 0xf3e6d8 },
  rob: { name: 'ROB-OTS', hull: 0x9fe4ff, deep: 0x3f8fd0, trim: 0xffffff, coat: 0x3a7fe0, fur: 0xd9e4f2 },
  owl: { name: 'OWL STARS', hull: 0x2f3fa8, deep: 0x161d56, trim: 0xdfe8fa, coat: 0x25b4dc, fur: 0xdcc39a },
  friend: { name: 'FRIEND', hull: 0xff9130, deep: 0xb4530a, trim: 0xfff0c8, coat: 0x7b3fd1, fur: 0xff9b45 },
};
// where they sit, in the boat's metres (z ahead, x > 0 left, y over the water): 6 paddlers, the drummer, and the seat at the back
export const SEAT = { y: 0.34, rows: [1.75, 0.35, -1.05], x: 0.33, drum: { y: 0.72, z: 3.15 }, back: { y: 0.42, z: -2.75 }, bow: 4.9 };
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
export const PADDLE = { len: 1.6, over: 0.09 };   // (top grip → tip of the blade; the part over the top hand)

// ---- the grey boxes: eleven bones with boxes on them, all boxes of all crews in one draw call
const BOX = [['Hips', 0, 0.06, 0, 0.36, 0.2, 0.3, 'pants'], ['Hips', 0.1, 0.02, 0.26, 0.15, 0.15, 0.44, 'pants'], ['Hips', -0.1, 0.02, 0.26, 0.15, 0.15, 0.44, 'pants'], ['Spine', 0, 0.1, 0, 0.36, 0.26, 0.24, 'coat'], ['Chest', 0, 0.1, 0, 0.42, 0.28, 0.27, 'coat'], ['Head', 0, 0.2, 0.01, 0.42, 0.4, 0.4, 'fur'], ['Head', 0, 0.12, 0.23, 0.18, 0.13, 0.12, 'light'], ['Head', 0.14, 0.46, 0, 0.13, 0.2, 0.08, 'fur'], ['Head', -0.14, 0.46, 0, 0.13, 0.2, 0.08, 'fur'],
  ['ArmL', 0.15, 0, 0, 0.31, 0.12, 0.12, 'coat'], ['ForeL', 0.14, 0, 0, 0.3, 0.1, 0.1, 'fur'], ['HandL', 0.03, 0, 0, 0.12, 0.12, 0.12, 'fur'], ['ArmR', -0.15, 0, 0, 0.31, 0.12, 0.12, 'coat'], ['ForeR', -0.14, 0, 0, 0.3, 0.1, 0.1, 'fur'], ['HandR', -0.03, 0, 0, 0.12, 0.12, 0.12, 'fur']];
export const SKELETON = { Hips: [null, 0, 0, 0], Spine: ['Hips', 0, 0.14, 0], Chest: ['Spine', 0, 0.2, 0], Neck: ['Chest', 0, 0.24, 0], Head: ['Neck', 0, 0.07, 0], ArmL: ['Chest', 0.18, 0.17, 0], ForeL: ['ArmL', 0.29, 0, 0], HandL: ['ForeL', 0.28, 0, 0], ArmR: ['Chest', -0.18, 0.17, 0], ForeR: ['ArmR', -0.29, 0, 0], HandR: ['ForeR', -0.28, 0, 0] };
function bones(THREE) { const g = new THREE.Group(), B = {}; for (const [n, [p, x, y, z]] of Object.entries(SKELETON)) { const b = new THREE.Bone(); b.name = n; b.position.set(x, y, z); (p ? B[p] : g).add(b); B[n] = b; } return g; }

function greyHull(THREE, T) {
  const nz = 30, na = 8, P = [], I = [], C = [], c = new THREE.Color(), hull = new THREE.Color(T.hull), deep = new THREE.Color(T.deep), trim = new THREE.Color(T.trim);
  for (let i = 0; i <= nz; i++) { const z = -4.98 + 9.96 * i / nz, w = Math.max(0.03, hullHalf(z) * 1.04), u = Math.abs(z) / 4.98, top = 0.44 + 0.62 * Math.pow(u, 4), bot = -0.28 + 0.4 * Math.pow(u, 5); for (let a = 0; a <= na; a++) { const f = a / na * Math.PI, x = -Math.cos(f) * w, y = top + (bot - top) * Math.pow(Math.sin(f), 0.55); P.push(x, y, z); c.copy(a === 0 || a === na ? trim : y < 0.02 ? deep : hull); C.push(c.r, c.g, c.b); } }
  for (let i = 0; i < nz; i++) for (let a = 0; a < na; a++) { const k = i * (na + 1) + a; I.push(k, k + na + 1, k + 1, k + 1, k + na + 1, k + na + 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals();
  const G = new THREE.Group(), m = toyMaterial('shiny', { vertexColors: true, side: THREE.DoubleSide }), add = (geo, col, x, y, z, rx = 0) => { const o = new THREE.Mesh(paint(geo, col), toyMaterial('plastic', { vertexColors: true })); o.position.set(x, y, z); o.rotation.x = rx; G.add(o); return o; }; G.add(new THREE.Mesh(g, m));
  add(roundBox(0.8, 0.05, 6.2, 0.02), 0xb9814a, 0, 0.1, 0.2); for (const z of SEAT.rows) add(roundBox(1.12, 0.07, 0.3, 0.03), 0xd9a25c, 0, SEAT.y - 0.07, z); add(roundBox(0.86, 0.07, 0.34, 0.03), 0xd9a25c, 0, SEAT.back.y - 0.07, SEAT.back.z); add(roundBox(0.5, 0.4, 0.4, 0.05), T.deep, 0, 0.3, SEAT.drum.z); add(new THREE.CylinderGeometry(0.3, 0.26, 0.4, 14), T.trim, 0, 0.86, SEAT.drum.z - 0.55);
  add(roundBox(0.34, 1.0, 0.42, 0.12), T.hull, 0, 0.8, 5.0, 0.35); add(roundBox(0.56, 0.5, 0.95, 0.16), T.hull, 0, 1.6, 5.55); add(roundBox(0.62, 0.16, 0.5, 0.06), T.trim, 0, 1.62, 5.95); add(roundBox(0.18, 0.55, 0.26, 0.08), T.trim, 0, 0.8, -4.95, -0.7); return G;
}

export function makeFleet(E, C, W, o = {}) {
  const { THREE } = E, V = (x, y, z) => new THREE.Vector3(x, y, z), boats = [], teams = o.teams, kit = o.kit || null, have = (kit && kit.have) || {}, grey = !have.crew, box = new THREE.InstancedMesh(roundBox(1, 1, 1, 0.16), toyMaterial('plastic', { kick: 0.9 }), 8 * BOX.length * teams.length); box.frustumCulled = false; box.count = 0; box.castShadow = true;
  // all paddles of all boats: one draw call, the blades in the boat's colour
  const PM = teams.map((team) => { const m = new THREE.InstancedMesh((have.paddles && kit.paddle(team)) || paddleGeo(THREE), toyMaterial('wood', { vertexColors: true, kick: 0.6 }), 7); m.frustumCulled = false; m.castShadow = true; m.name = 'pdPaddles_' + team; E.scene.add(m); return m; }); if (grey) E.scene.add(box);
  const SG = have.paddles && kit.piece('Stick'), SM = SG ? new THREE.InstancedMesh(SG, toyMaterial('wood', { vertexColors: true, kick: 0.6 }), 2 * teams.length) : null, dv = V(), dh = V(), UP = V(0, 1, 0), dq = new THREE.Quaternion(), FR = new THREE.Frustum(), SPH = new THREE.Sphere(V(), 1.9); if (SM) { SM.frustumCulled = false; SM.name = 'pdSticks'; SM.userData.noCast = true; E.scene.add(SM); }   // (the drummers' sticks: from the hand to the drum's skin)
  const m4 = new THREE.Matrix4(), mB = new THREE.Matrix4(), q = new THREE.Quaternion(), X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), p = V(), s = V(1, 1, 1), up = V(), right = V(), fwd = V(), col = new THREE.Color(), O = {}, H0 = {};
  teams.forEach((team, i) => {
    const T = TEAMS[team], g = new THREE.Group(), body = new THREE.Group(); g.add(body); g.name = 'boat_' + team; const M = (have.boats && kit.boat(team)) || null; if (M) { body.add(M.near); if (M.far) body.add(M.far); } else body.add(greyHull(THREE, T)); E.scene.add(g); const crew = [];
    SEAT.rows.forEach((z, r) => { for (const side of [1, -1]) { const f = bones(THREE); f.position.set(side * SEAT.x, SEAT.y, z); body.add(f); crew.push({ f, side, r, R: makeRower(THREE, f, CREW), off: 0, n: crew.length }); } });
    if (i) { const f = bones(THREE); f.position.set(0, SEAT.back.y, SEAT.back.z); body.add(f); crew.push({ f, side: -1, r: 3, R: makeRower(THREE, f, CREW), off: 0, n: 6 }); }   // (in every other boat one of the crew sits where Foxino sits)
    const d = bones(THREE); d.position.set(0, SEAT.drum.y, SEAT.drum.z); d.rotation.y = Math.PI; body.add(d); let near = null, far = null;
    if (have.crew) { const n = team === 'friend' ? 'fox' : team, list = [...crew.map((c, k) => ({ root: c.f, kind: n === 'fox' ? `Crew_fox_${k % 2 ? 'b' : 'a'}` : `Crew_${n}` })), { root: d, kind: `Crew_${n}_d` }], of = (r) => { const B = {}; r.traverse((b) => { if (b.isBone) B[b.name] = b; }); return B; }; near = kit.crew(list, of); far = kit.crew(list, of, true); for (const m of [near, far]) { E.scene.add(m); } }
    const b = { team, T, i, g, body, M, near, far, crew, drummer: { f: d, R: makeRower(THREE, d, CREW) }, hero: null, s: 0, d: C.LANES[i], lane: C.LANES[i], v: 0, c: 0.6, ph: 0, y: 0, pitch: 0, roll: 0, x: 0, z: 0, a: 0, on: true, blades: [], fin: false, finT: 0, cheer: 0, power: 1, rock: 0 };
    crew.forEach((c, k) => { c.off = [0.62, -0.7, 0.35, -0.3, 0.95, -0.9, 0.5][k] * (i % 2 ? -1 : 1); }); b.drummer.off = 0; for (let k = 0; k < 7; k++) b.blades.push({ in: false, p: V(), v: V(), top: V(), low: V(), side: k < 6 ? crew[k].side : -1 }); boats.push(b); W.boats[i] = b;
  });
  // where a paddle is: top = the top hand, low = the low hand, both in the boat's metres
  const place = (b, k, top, low) => { const B = b.blades[k]; B.top.copy(top); B.low.copy(low); up.copy(top).sub(low).normalize(); right.crossVectors(up, Z).normalize(); fwd.crossVectors(right, up); m4.makeBasis(right, up, fwd).setPosition(p.copy(top).addScaledVector(up, PADDLE.over)); m4.premultiply(mB); p.copy(low).applyMatrix4(mB); if (p.distanceToSquared(E.camera.position) < 2.2) m4.makeScale(0, 0, 0);   /* (a blade right in front of the lens is only a stripe across the picture) */ PM[b.i].setMatrixAt(k, m4); B.p.copy(low).addScaledVector(up, -(PADDLE.len - PADDLE.over - low.distanceTo(top) - 0.18)).applyMatrix4(mB); };
  // the light models cast the shadows, also of the boat whose fine model is on screen: in the picture they draw nothing then, in the shadow map everything
  const caster = (r, b) => r && r.traverse((m) => { if (!m.isMesh) return; m.castShadow = true; m.userData.noCast = false; const g = m.geometry, n = g.index ? g.index.count : g.attributes.position.count; m.onBeforeRender = () => { g.setDrawRange(0, b.isNear || !b.seen ? 0 : n); }; m.onBeforeShadow = () => { g.setDrawRange(0, b.castFar ? n : 0); }; });
  for (const b of boats) { if (b !== boats[0]) PM[b.i].userData.noCast = true; if (b.M && b.M.far) { b.M.near.traverse((m) => { m.castShadow = false; m.userData.noCast = true; }); caster(b.M.far, b); } if (b.near) { b.near.castShadow = false; b.near.userData.noCast = true; caster(b.far, b); } }
  const F = { boats, box, paddles: PM, me: boats[0], lod: o.low ? 0 : 12,
    update(dt, t) {
      E.camera.updateMatrixWorld(); FR.setFromProjectionMatrix(mB.multiplyMatrices(E.camera.projectionMatrix, E.camera.matrixWorldInverse)); let n = 0, best = null, bd = 1e9; for (const b of boats) { const d = E.camera.position.distanceTo(b.g.position) - (b.isNear ? 1.5 : 0); if (b !== boats[0] && b.seen && d < bd) { bd = d; best = b; } }
      for (const b of boats) {   // (the fine models: his own boat and the one rival who is nearest; everybody else is drawn light)
        const c = b.c, still = b.v < 0.4; b.ph += dt * C.rateOf(c) * (b.sprint || 1) * (still && !b.cheer ? 0.35 : 1); C.at(b.s + (b.so || 0), b.d + (b.dd || 0), O); b.x = O.x; b.z = O.z; b.a = O.a + (b.yaw || 0); const f = Math.sin(b.a), h = Math.cos(b.a), beat = Math.sin(b.ph * Math.PI * 2);
        const surge = still ? 0 : 0.16 * Math.sin(b.ph * Math.PI * 2 - 0.9) * (0.5 + 0.5 * c); b.surge = surge; const bow = W.wave(b.x + f * 3.4, b.z + h * 3.4, b.s), stern = W.wave(b.x - f * 3.4, b.z - h * 3.4, b.s), lf = W.wave(b.x + h * 0.7, b.z - f * 0.7, b.s), rt = W.wave(b.x - h * 0.7, b.z + f * 0.7, b.s), k = 1 - Math.exp(-9 * dt);
        b.wy = (b.wy || 0) + ((bow + stern) / 2 - (b.wy || 0)) * k; b.wp = (b.wp || 0) + (Math.atan2(stern - bow, 6.8) - 0.005 * b.v - (b.wp || 0)) * k; C.hop(b.s + (b.so || 0), H0); b.airY = H0.y; b.y = b.wy + H0.y; b.pitch = b.wp + H0.pitch; b.roll += ((lf - rt) / 1.4 * 0.6 + (b.lean || 0) + b.rock * 0.2 * Math.sin(t * 9) - b.roll) * k; b.rock = Math.max(0, b.rock - dt * 0.7); b.mess = Math.max(0, (b.mess || 0) - dt * 0.75);
        b.g.position.set(b.x + f * surge, b.y, b.z + h * surge); b.g.rotation.set(0, b.a, 0); b.body.rotation.set(b.pitch + (still ? 0 : 0.012 * beat), 0, b.roll); b.g.visible = b.on !== false; b.g.updateMatrixWorld(); mB.copy(b.body.matrixWorld);
        for (const w of b.crew) { const mess = b.mess || 0, ph = b.ph + w.off * ((1 - c) * 0.42 + mess * 1.3), amp = still && !b.cheer ? 0.35 : 1; w.R.pose(ph, { side: w.side, power: b.power, cheer: b.cheer, amp, look: mess * 0.7 * Math.sin(t * 7 + w.n), nod: mess * 0.12 * Math.sin(t * 11 + w.n * 2) }); w.ph = ph; up.copy(w.R.top).add(w.f.position); right.copy(w.R.low).add(w.f.position); place(b, w.n, up.clone(), right.clone()); }
        b.drummer.R.drum(b.ph, { power: b.power, cheer: Math.max(b.cheer, Math.min(1, (b.mess || 0) * 1.6)), look: (b.mess || 0) * 0.5 * Math.sin(t * 9) }); if (b.hero) { b.hero.R.pose(b.ph + (b.hero.off || 0), { solo: -1, side: b.hero.side, power: b.power, cheer: b.cheer, look: b.hero.look || 0, nod: b.hero.nod || 0, amp: still && !b.cheer ? 0.35 : 1 }); b.hero.ph = b.ph; place(b, 6, up.copy(b.hero.R.top).add(b.hero.g.position).clone(), right.copy(b.hero.R.low).add(b.hero.g.position).clone()); } 
        // near or far model; the dragon nods with every stroke and roars in the sprint
        const dc = E.camera.position.distanceTo(b.g.position), seen = b.on !== false && [-3.4, 0, 3.4].some((z) => FR.intersectsSphere((SPH.center.set(b.x + f * z, b.y + 0.9, b.z + h * z), SPH))), nr = b === boats[0] ? dc < 60 : b === best && dc < F.lod + (b.isNear ? 1.5 : 0); b.isNear = nr; b.seen = seen; if (b.M) { b.M.near.visible = nr || !b.M.far; b.castFar = b === boats[0]; const { head, jaw, tail, drum } = b.M, open = Math.max(b.cheer * (0.6 + 0.4 * Math.sin(t * 6)), (b.power - 1) * 2, Math.min(1, (b.mess || 0) * 1.5)); if (head) head.rotation.x = head.userData.r0 + (still ? 0.02 : 0.055) * beat - 0.12 * b.cheer; if (jaw) jaw.rotation.x = jaw.userData.r0 + 0.32 * cl(open, 0, 1); if (tail) tail.rotation.y = 0.09 * Math.sin(t * 2.1 + b.i); if (drum) drum.position.y = drum.userData.y0 - 0.012 * Math.pow(0.5 + 0.5 * Math.cos(b.ph * Math.PI * 4), 4); } if (b.near) { b.near.visible = nr && seen; b.far.visible = seen || b.castFar; } PM[b.i].visible = seen; PM[b.i].castShadow = b === boats[0]; PM[b.i].instanceMatrix.needsUpdate = true;
        if (SM) { const D = b.drummer, T = b.M && b.M.drum; D.f.updateMatrixWorld(true); if (T && !b.skin) { const B = new THREE.Box3(), M1 = new THREE.Matrix4().copy(b.g.matrixWorld).invert(); T.updateMatrixWorld(true); T.traverse((m) => { if (m.isMesh) { m.geometry.computeBoundingBox(); B.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld).applyMatrix4(M1)); } }); b.skin = [(B.min.x + B.max.x) / 2, B.max.y, (B.min.z + B.max.z) / 2, (B.max.x - B.min.x) / 2]; }
          for (let j = 0; j < 2; j++) { D.R.bones[j ? 'HandR' : 'HandL'].getWorldPosition(dh); if (b.skin && nr) { const [x, y, z, r] = b.skin; dv.copy(dh); b.g.worldToLocal(dv); const up2 = Math.max(0, dv.y - y - 0.16), sx = Math.sign(dv.x - x || 1); p.set(x + sx * r * 0.3, y + up2 * 1.7, z); b.g.localToWorld(p); dv.copy(p).sub(dh).normalize(); m4.compose(dh.addScaledVector(dv, -0.05), dq.setFromUnitVectors(UP, dv), s.set(1, 1, 1)); } else m4.makeScale(0, 0, 0); SM.setMatrixAt(b.i * 2 + j, m4); } SM.instanceMatrix.needsUpdate = true; }
        if (grey) for (const w of [...b.crew, b.drummer]) { w.f.updateMatrixWorld(true); for (const [bn, x, y, z, sx, sy, sz, kind] of BOX) { m4.compose(p.set(x, y - sy / 2, z), q.identity(), s.set(sx, sy, sz)).premultiply(w.R.bones[bn].matrixWorld); box.setMatrixAt(n, m4); box.setColorAt(n, col.set(kind === 'coat' ? b.T.coat : kind === 'fur' ? b.T.fur : kind === 'light' ? 0xfff0dd : b.T.deep)); n++; } }
      }
      if (grey) { box.count = n; box.instanceMatrix.needsUpdate = true; if (box.instanceColor) box.instanceColor.needsUpdate = true; }
    },
  };
  return F;
}

// the paddle: origin at the top grip, the shaft goes down (−y), a T-handle, a broad flat blade that faces ahead
function paddleGeo(THREE) {
  const L = PADDLE.len, parts = [[roundBox(0.17, 0.05, 0.05, 0.02), 0x5a3a24, -0.03], [new THREE.CylinderGeometry(0.021, 0.021, L - 0.42, 7), 0xd8a860, -(L - 0.42) / 2 - 0.02], [roundBox(0.2, 0.44, 0.035, 0.016), 0xffc22e, -L]], P = [], N = [], C = [], I = []; let b = 0;
  for (const [g, c, y] of parts) { paint(g, c); g.translate(0, y, 0); const p = g.attributes.position, n = g.attributes.normal, k = g.attributes.color; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); C.push(k.getX(i), k.getY(i), k.getZ(i)); } for (const i of g.index.array) I.push(i + b); b += p.count; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}
export { PULL };
