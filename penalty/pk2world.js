// PENALTY STAR, the new look: the stadium, the pitch, the goal and the net that really bulges (22 Dec 2026, C2).
// The pieces come from models/pk2/arena.glb (Blender B); a piece that is not there yet is a plain shape from here, so the game always runs.
import * as THREE from './lib/three.module.min.js';
import { toyMaterial, roundBox, paint } from '/sports/toy/toykit.js?v=3';
import { G } from './pk2cam.js?v=1';

export const STAND = { rc: 6.5, zBack: -6, xSide: 24.5, zFar: 55, w: 6 };   // the front edge of the stands; rc = the radius of the round corners

// where every straight piece and every corner stands: { side: 'back' | 'left' | 'right' | 'far', x, z, turn, corner }
export function standPlaces() {
  const L = [], { rc, zBack, xSide, zFar, w } = STAND, cx = xSide - rc, z0 = zBack + rc, z1 = zFar - rc;
  for (let i = -2.5; i <= 2.5; i++) { L.push({ side: 'back', x: i * w, z: zBack, turn: 0 }); L.push({ side: 'far', x: i * w, z: zFar, turn: Math.PI }); }
  for (let i = 0; i < 8; i++) { const z = z0 + (i + 0.5) * w; L.push({ side: 'left', x: -xSide, z, turn: Math.PI / 2 }); L.push({ side: 'right', x: xSide, z, turn: -Math.PI / 2 }); }
  // corners: the origin is the middle of the arc, the piece spans 45 degrees, 0 = the arc's middle looks along +z
  for (const [sx, z, a, side] of [[-1, z0, Math.PI / 4, 'back'], [1, z0, -Math.PI / 4, 'back'], [-1, z1, Math.PI * 0.75, 'far'], [1, z1, -Math.PI * 0.75, 'far']]) for (const d of [-Math.PI / 8, Math.PI / 8]) L.push({ side, x: sx * cx, z, turn: a + d, corner: true });
  return L;
}

const GLOW = (c) => toyMaterial('glow', { color: c, keep: 1 });
export async function makeWorld(E, o = {}) {
  const root = new THREE.Group(); root.name = 'pk2world'; E.scene.add(root); const kit = o.kit || {}, W = { root, sides: { back: [], left: [], right: [], far: [] }, lamps: [], places: standPlaces() };
  const add = (geo, mat, x = 0, y = 0, z = 0, cast = false, rec = true, par = root) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = rec; par.add(m); return m; };

  // ---------- the pitch
  if (kit.Pitch) root.add(kit.Pitch); else {
    const A = toyMaterial('cloth', { color: 0x58b53e }), B = toyMaterial('cloth', { color: 0x489f3a }); let i = 0;
    for (let z = -5; z < 51; z += 2.25) { const h = Math.min(2.25, 51 - z), g = new THREE.PlaneGeometry(44, h); g.rotateX(-Math.PI / 2); add(g, i++ % 2 ? B : A, 0, 0, z + h / 2); }
    const g = new THREE.PlaneGeometry(90, 90); g.rotateX(-Math.PI / 2); add(g, toyMaterial('plastic', { color: 0x6a5bc0 }), 0, -0.05, 24);
    const line = toyMaterial('cloth', { color: 0xffffff }), bar = (w, d, x, z) => { const q = new THREE.PlaneGeometry(w, d); q.rotateX(-Math.PI / 2); add(q, line, x, 0.012, z); };
    bar(44, 0.14, 0, 0); bar(0.14, 4.6, -5.5, 2.3); bar(0.14, 4.6, 5.5, 2.3); bar(11.14, 0.14, 0, 4.6); bar(0.14, 13.5, -14, 6.75); bar(0.14, 13.5, 14, 6.75); bar(28.14, 0.14, 0, 13.5); bar(44, 0.14, 0, 25);
    const s = new THREE.CircleGeometry(0.16, 20); s.rotateX(-Math.PI / 2); add(s, line, 0, 0.013, G.spot); }

  // ---------- the goal
  if (kit.Goal) root.add(kit.Goal); else { const white = toyMaterial('shiny', { color: 0xfff8ea, keep: 1 }), slate = toyMaterial('plastic', { color: 0x6b7394, keep: 1 }), r = G.post, w = G.hw + r;
    const rod = (a, b, rr, m) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), q = new THREE.CylinderGeometry(rr, rr, d.length(), 14); const x = add(q, m, 0, 0, 0, true); x.position.copy(A).add(B).multiplyScalar(0.5); x.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); };
    rod([-w, 0, 0], [-w, G.h + r, 0], r, white); rod([w, 0, 0], [w, G.h + r, 0], r, white); rod([-w - r, G.h + r, 0], [w + r, G.h + r, 0], r, white);
    for (const s of [-1, 1]) { rod([s * w, G.h, 0], [s * w, G.h - 0.12, G.topZ], 0.03, slate); rod([s * w, G.h - 0.12, G.topZ], [s * w, 0.03, G.botZ], 0.03, slate); rod([s * w, 0.03, 0], [s * w, 0.03, G.botZ], 0.03, slate); } rod([-w, 0.03, G.botZ], [w, 0.03, G.botZ], 0.03, slate); }
  W.net = makeNet(E, root);

  // ---------- the stands: one instanced mesh per piece and side, so a whole side can step aside for the camera behind the goal
  const violet = toyMaterial('plastic', { color: 0x7a5bd8 }), indigo = toyMaterial('plastic', { color: 0x3a2e8c }), coral = toyMaterial('plastic', { color: 0xff6b5e }), cream = toyMaterial('plastic', { color: 0xfff3da }), warm = GLOW(0xffe9a8);
  const wedge = (w0, w1, prof) => { const s = new THREE.Shape(prof.map(([z, y]) => new THREE.Vector2(z, y))), g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false }); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const back = P.getX(i), y = P.getY(i), k = P.getZ(i) - 0.5, w = w1 ? w0 + back * w1 : w0; P.setXYZ(i, k * w, y, -back); } g.computeVertexNormals(); return g; };
  const steps = (y0, d, h, n, z0 = 0) => { const p = []; for (let i = 0; i < n; i++) p.push([z0 + i * d, y0 + i * h], [z0 + (i + 1) * d, y0 + i * h]); return p; };
  const shapes = [[[...[[0, 0], [0, 1.1], [0.25, 1.1], [0.25, 0.8]], ...steps(0.8, 0.85, 0.5, 9, 0.25), [7.9, 0]], violet], [[[6.6, 4.9], [6.6, 7.0], [6.8, 7.0], [6.8, 6.6], ...steps(6.6, 0.8, 0.65, 7, 6.8), [12.6, 10.6], [12.6, 4.9]], indigo], [[[6.62, 5.3], [6.55, 5.3], [6.55, 5.6], [6.62, 5.6]], warm], [[[3.4, 15], [3.4, 15.35], [13.5, 13.6], [13.5, 13.2]], cream]];
  for (const side of Object.keys(W.sides)) for (const cor of [false, true]) { const L = W.places.filter((p) => p.side === side && !!p.corner === cor); if (!L.length) continue;
    for (const [prof, mat] of shapes) { const g = cor ? wedge(2 * STAND.rc * Math.tan(Math.PI / 8), 2 * Math.tan(Math.PI / 8), prof) : wedge(STAND.w, 0, prof), im = new THREE.InstancedMesh(g, mat, L.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
      L.forEach((p, i) => { const off = cor ? STAND.rc : 0; q.setFromAxisAngle(up, p.turn); im.setMatrixAt(i, M.compose(new THREE.Vector3(p.x - Math.sin(p.turn) * off, 0, p.z - Math.cos(p.turn) * off), q, one)); }); im.computeBoundingSphere(); im.receiveShadow = false; root.add(im); W.sides[side].push(im); } }
  for (const sx of [-1, 1]) for (const [z, r] of [[-15, 1], [64, -1]]) { const m = new THREE.Group(); m.position.set(sx * 34, 0, z); const pole = add(new THREE.CylinderGeometry(0.35, 0.6, 24, 10), cream, 0, 12, 0, false, false, m), head = new THREE.Group(); void pole; head.position.set(0, 25, 0); head.rotation.set(0.35 * r, -sx * r * 0.75, 0, 'YXZ'); if (r < 0) head.rotation.y = Math.PI + sx * 0.75; add(roundBox(7, 5, 0.8, 0.4), indigo, 0, 0, 0, false, false, head); for (let i = 0; i < 12; i++) add(new THREE.CylinderGeometry(0.72, 0.72, 0.3, 14).rotateX(Math.PI / 2), GLOW(0xfff6d0), (i % 4 - 1.5) * 1.65, (Math.floor(i / 4) - 1) * 1.5, 0.45, false, false, head); m.add(head); root.add(m); }
  W.show = (side, on) => { for (const m of W.sides[side]) m.visible = on; };
  W.update = (dt, rdt) => { W.net.update(dt); };
  return W;
}

// ---------- the net: one thick white mesh over top, back and sides. hit(x, y, k) = the ball flies in at (x, y) with force k: the net goes out like a cone round the ball, comes back and shivers.
// at(x, y) = how deep the net is there right now (z), so the ball can stay in it.
export function makeNet(E, parent) {
  const w = G.hw + G.post, H = G.h, CELL = 0.2, S = 64, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.clearRect(0, 0, S, S); g.strokeStyle = '#fff'; g.lineWidth = 9; g.strokeRect(0, 0, S, S); g.fillStyle = '#fff'; for (const [x, y] of [[0, 0], [S, 0], [0, S], [S, S]]) { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); }
  const tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8; tex.colorSpace = THREE.SRGBColorSpace; const mat = toyMaterial('glow', { map: tex, transparent: true, opacity: 0.92, side: THREE.DoubleSide, depthWrite: false, own: true });
  const NX = 32, prof = [[H + 0.02, 0], [H - 0.12, G.topZ]], tl = Math.hypot(0.14, G.topZ), bl = Math.hypot(H - 0.12, G.botZ - G.topZ), nt = 5, nb = 14, pos = [], uv = [], idx = [], rows = [];
  for (let j = 0; j <= nt; j++) { const t = j / nt; rows.push([prof[0][0] + (prof[1][0] - prof[0][0]) * t - 0.10 * Math.sin(Math.PI * t), G.topZ * t, tl * t]); }
  for (let j = 1; j <= nb; j++) { const t = j / nb; rows.push([(H - 0.12) * (1 - t), G.topZ + (G.botZ - G.topZ) * t + 0.12 * Math.sin(Math.PI * t), tl + bl * t]); }
  rows.forEach(([y, z, l]) => { for (let i = 0; i <= NX; i++) { const x = -w + 2 * w * i / NX; pos.push(x, y, z); uv.push(x / CELL, l / CELL); } });
  for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + 1, d = a + NX + 1, e = d + 1; idx.push(a, d, b, b, d, e); }
  const nMain = pos.length / 3; for (const s of [-1, 1]) { const b = pos.length / 3, NZ = 6, NY = 12; for (let j = 0; j <= NY; j++) for (let i = 0; i <= NZ; i++) { const y = (H - 0.02) * (1 - j / NY), zb = G.botZ + (G.topZ - G.botZ) * Math.min(1, y / (H - 0.12)), z = zb * i / NZ; pos.push(s * (w + 0.05 * Math.sin(Math.PI * i / NZ) * Math.sin(Math.PI * j / NY)), y, z); uv.push(z / CELL, y / CELL); } for (let j = 0; j < NY; j++) for (let i = 0; i < NZ; i++) { const a = b + j * (NZ + 1) + i, q = a + 1, d = a + NZ + 1, e = d + 1; idx.push(a, d, q, q, d, e); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).map((v, i) => (i % 3 === 2 ? 1 : 0)), 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  const mesh = new THREE.Mesh(geo, mat); mesh.name = 'Net'; mesh.frustumCulled = false; mesh.renderOrder = 3; mesh.castShadow = false; mesh.userData.noCast = true; parent.add(mesh); const rest = Float32Array.from(pos), P = geo.attributes.position; let h = null, t = 9, idle = 0;
  const amp = (s) => { if (s < 0) return 0; const out = Math.min(1, s / 0.11), o = 1 - (1 - out) * (1 - out); return s < 0.34 ? o : Math.exp(-(s - 0.34) * 2.6) * (0.55 + 0.45 * Math.cos((s - 0.34) * 9)); };
  const base = (y) => G.botZ + (G.topZ - G.botZ) * Math.min(1, Math.max(0, y / (H - 0.12)));
  const push = (x, y, s) => { if (!h) return 0; const dx = x - h.x, dy = y - h.y, r2 = dx * dx + dy * dy, d = Math.sqrt(r2); return h.k * (amp(s - d * 0.028) * 0.95 / (1 + r2 * 2.1) + 0.05 * Math.sin(d * 5.5 - s * 24) * Math.exp(-s * 2.4) * Math.min(1, s * 6)); };
  const N = { mesh, hit(x, y, k = 1) { h = { x, y: Math.max(0.15, y), k }; t = 0; }, at: (x, y) => base(y) - push(x, y, t), reset() { h = null; t = 9; },
    update(dt) { t += dt; idle += dt; if (t > 4 && !N.dirty) return; N.dirty = t <= 4; for (let i = 0; i < nMain; i++) { const x = rest[i * 3], y = rest[i * 3 + 1], z = rest[i * 3 + 2]; if (t > 4) { P.array[i * 3 + 1] = y; P.array[i * 3 + 2] = z; continue; }
        const ex = Math.min(1, (w - Math.abs(x)) * 1.6), ey = Math.min(1, y * 2.2 + 0.12), top = y > H - 0.3 ? Math.min(1, Math.max(0, z / G.topZ)) : 1, d = push(x, y, t) * ex * ey * top; P.array[i * 3 + 2] = z - d; P.array[i * 3 + 1] = y + (y > H - 0.3 ? -d * 0.12 : d * 0.05); } P.needsUpdate = true; } };
  return N;
}
