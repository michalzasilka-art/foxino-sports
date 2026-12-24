// TINY TEAM · clay: shapes in code, painted in the toy kit's way and joined into ONE mesh (23 Dec 2026, Coder 3). A whole room = one or two drawings.
//   (forms.js, 23 Dec 2026: clay.js in the look of the space future. More shapes: C.capsule, C.dome, C.pipe, C.band = a strip of light round a block, C.block = a block in pieces; k = 'shell' colour dark metal glow matt soft)
//   import { makeClay } from './forms.js?v=2';
//   const C = makeClay();                                            1 metre = 1 centimetre of the house; every shape stands with its foot at y (not its middle)
//   C.box({ x, y, z, w, h, d, r, color, yaw })                       rounded box (r = how round, seg: 2 = finer for things near the lens)
//   C.cyl({ x, y, z, r, r2, h, n, color })                           a can, a leg, a coin: r at the foot, r2 at the top, soft edges
//   C.turn({ x, y, z, pts: [[radius, height], …], n, color })        a turned shape (cup, bottle, bell). The same point twice = a sharp edge
//   C.tube({ pts: [[x, y, z], …], r, seg, n, color, closed })        a cable, a handle
//   C.ball({ x, y, z, r, sx, sy, sz, color })                        a ball or an egg (here y = its foot too)
//   C.slab({ x, y, z, w, d, h, r, color })                           a flat plate with round corners (mat, tray, board), seen from above
//   C.rect({ x, y, z, w, d, color }) · C.spot({ x, y, z, r, color }) · C.ring({ x, y, z, r, r2, color }) · C.flat({ pts: [[x, z], …], y, color }) · C.road({ pts: [[x, z], …], w, y, color, dash: [2, 1.5] })     flat, for floors (lay them 0.02 above)
//   C.add(geometry, { x, y, z, yaw, pitch, roll, s, color })         any other geometry; one that is painted already keeps its colours (no color)
//   C.in({ x, y, z, yaw, pitch, roll, s }, () => { … })              everything inside is moved together
//   every shape takes k = what it is made of: 'shell' colour dark metal glow matt (future.js), so one mesh = one drawing, whatever is in it; without k it is the mesh's own kind
//   every shape also takes yaw (round), pitch (nods), roll (leans), in radians; grad: 0 = one flat colour instead of light above, dark below
//   const m = C.mesh({ kind: 'plastic', cast: true, receive: true, name });     joined; C is empty again.  C.geo() = only the geometry
//   roundRect(w, d, r, n) = the outline, picture(w, h, draw, o) = a texture drawn by code
import * as THREE from '/penalty/lib/three.module.min.js';
import { material, kindOf, roundRect, sweepGeo } from './future.js?v=2';
import { roundBox } from '/sports/toy/toykit.js?v=4';
export { roundRect };
// a soft change of light from its foot (a little darker and bluer) to its top, written into the corners
function paint(geo, color, { y0, y1 }) { const p = geo.getAttribute('position'), b = new THREE.Color(color), a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const t = Math.min(1, Math.max(0, (p.getY(i) - y0) / Math.max(1e-6, y1 - y0))), s = Math.min(1, t * 3); a[i * 3] = b.r * (0.80 + 0.20 * s); a[i * 3 + 1] = b.g * (0.82 + 0.18 * s); a[i * 3 + 2] = b.b * (0.90 + 0.10 * s); } geo.setAttribute('color', new THREE.BufferAttribute(a, 3)); return geo; }

export function slabGeo(w, d, h, r, b = Math.min(0.35, h * 0.4), n = 5) {
  const O = roundRect(w, d, r, n), N = O.length, P = [], M = [], I = [], ring = (inset, y, nh, ny) => { for (const [x, z, c, s] of O) { P.push(x - c * inset, y, z - s * inset); M.push(c * nh, ny, s * nh); } };
  ring(0, 0, 1, 0); ring(0, h - b, 1, 0); ring(b * 0.3, h - b * 0.3, 0.71, 0.71); ring(b, h, 0, 1);
  for (let k = 0; k < 3; k++) for (let i = 0; i < N; i++) { const j = (i + 1) % N, a = k * N + i, c = k * N + j; I.push(a, a + N, c, c, a + N, c + N); }
  const mid = P.length / 3; P.push(0, h, 0); M.push(0, 1, 0); for (let i = 0; i < N; i++) I.push(mid, 3 * N + (i + 1) % N, 3 * N + i);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(M, 3)); g.setIndex(I); return g;
}
// the top of a slab alone, with a picture on it (uv 0 .. 1 over the whole plate)
export function topGeo(w, d, r, n = 5) {
  const O = roundRect(w, d, r, n), P = [0, 0, 0], M = [0, 1, 0], U = [0.5, 0.5], I = []; for (const [x, z] of O) { P.push(x, 0, z); M.push(0, 1, 0); U.push(x / w + 0.5, 0.5 - z / d); } for (let i = 0; i < O.length; i++) I.push(0, 1 + (i + 1) % O.length, 1 + i);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(M, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g;
}
export function picture(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = o.sharp ?? 4; if (o.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.repeat); } return t;
}

export function makeClay({ hard = 0, thin = 1 } = {}) {   // thin: 0.75 = three quarters of the segments of round things   // hard: 0.2 = boxes with a rounding up to 0.2 m get sharp edges (12 triangles instead of 108), for things that stand far from the lens
  let L = [], M = new THREE.Matrix4(); const e = new THREE.Euler(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), col = new THREE.Color();
  const mat = (o) => new THREE.Matrix4().compose(p.set(o.x || 0, o.y || 0, o.z || 0), q.setFromEuler(e.set(o.pitch || 0, o.yaw || 0, o.roll || 0, 'YXZ')), Array.isArray(o.s) ? s.fromArray(o.s) : s.setScalar(o.s ?? 1));
  const put = (g, o) => {
    if (o.color != null) { g.computeBoundingBox(); const h = g.boundingBox.max.y - g.boundingBox.min.y; if (o.grad === 0) { const n = g.getAttribute('position').count, a = new Float32Array(n * 3); col.set(o.color); for (let i = 0; i < n; i++) col.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); } else { const k = (1 - (o.grad ?? 1)) * h * 2; paint(g, o.color, { y0: g.boundingBox.min.y - k, y1: g.boundingBox.max.y + k }); } }
    if (o.k) g.userData = { kd: kindOf(o.k) }; g.applyMatrix4(mat(o)); g.applyMatrix4(M); L.push(g); return C; };
  const fixUp = (P, I) => { for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3]; if ((P[b + 2] - P[a + 2]) * (P[c] - P[a]) - (P[b] - P[a]) * (P[c + 2] - P[a + 2]) < 0) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; } } };
  const flatPut = (P, N, I, o) => { fixUp(P, I); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); return put(g, { grad: 0, ...o }); };
  const C = {
    box: (o) => put(!o.seg && (o.hard || (o.r != null && o.r <= hard)) ? new THREE.BoxGeometry(o.w, o.h, o.d).translate(0, o.h / 2, 0) : roundBox(o.w, o.h, o.d, o.r ?? Math.min(o.w, o.h, o.d) * 0.16, o.seg || 1), o),
    cyl(o) { const r = o.r, t = o.r2 ?? r, h = o.h, b = Math.min(o.b ?? Math.min(r, t || r, h) * 0.18, h * 0.45); return C.turn({ ...o, pts: [[0, 0], [Math.max(0, r - b * 1.5), 0], [r - b * 0.35, b * 0.3], [r, b], [r + (t - r) * b * 1.5 / h, b * 1.5], [t + (r - t) * b * 1.5 / h, h - b * 1.5], [t, h - b], [Math.max(0, t - b * 0.35), h - b * 0.3], [Math.max(0, t - b * 1.5), h], [0, h]] }); },
    turn: (o) => put(new THREE.LatheGeometry(o.pts.map(([a, b]) => new THREE.Vector2(a, b)), Math.max(5, Math.round((o.n || 14) * thin))), o),
    tube: (o) => put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(o.pts.map((a) => new THREE.Vector3(...a)), !!o.closed), o.seg || o.pts.length * 4, o.r, o.n || 7, !!o.closed), { ...o, x: 0, y: 0, z: 0, ...(o.at ? { x: o.at[0], y: o.at[1], z: o.at[2] } : {}) }),
    ball(o) { const g = new THREE.SphereGeometry(o.r, Math.round((o.n || 14) * thin), Math.ceil((o.n || 14) * thin * 0.7)); g.scale(o.sx || 1, o.sy || 1, o.sz || 1); g.translate(0, o.r * (o.sy || 1), 0); if (o.sx || o.sy || o.sz) g.computeVertexNormals(); return put(g, o); },
    slab: (o) => put(slabGeo(o.w, o.d, o.h, o.r ?? 1, o.b, o.n || 5), o),
    // flat things on a floor, seen from above only: a convex patch, a grid of tiles, a road (dash: [length, gap]), a round spot
    flat(o) { const n = o.pts.length, P = [], N = [], I = []; for (const [x, z] of o.pts) { P.push(x, 0, z); N.push(0, 1, 0); } let a = 0; for (let i = 0; i < n; i++) { const [x0, z0] = o.pts[i], [x1, z1] = o.pts[(i + 1) % n]; a += x0 * z1 - x1 * z0; } for (let i = 1; i < n - 1; i++) I.push(0, ...(a > 0 ? [i + 1, i] : [i, i + 1])); return flatPut(P, N, I, o); },
    rect: (o) => C.flat({ ...o, pts: [[-o.w / 2, -o.d / 2], [o.w / 2, -o.d / 2], [o.w / 2, o.d / 2], [-o.w / 2, o.d / 2]] }),
    spot(o) { const n = o.n || 24; return C.flat({ ...o, pts: Array.from({ length: n }, (_, i) => [Math.cos(i / n * 6.28319) * o.r, Math.sin(i / n * 6.28319) * (o.r2 || o.r)]) }); },
    ring(o) { const n = o.n || 40, P = [], N = [], I = []; for (let i = 0; i < n; i++) { const c = Math.cos(i / n * 6.28319), d = Math.sin(i / n * 6.28319), j = (i + 1) % n; P.push(c * o.r, 0, d * o.r, c * o.r2, 0, d * o.r2); N.push(0, 1, 0, 0, 1, 0); I.push(2 * i, 2 * j, 2 * i + 1, 2 * j, 2 * j + 1, 2 * i + 1); } return flatPut(P, N, I, o); },
    road(o) { const c = new THREE.CatmullRomCurve3(o.pts.map(([x, z]) => new THREE.Vector3(x, 0, z)), false, 'catmullrom', o.bend ?? 0.5), len = c.getLength(), parts = []; if (o.dash) for (let a = o.dash[1] / 2; a + o.dash[0] < len; a += o.dash[0] + o.dash[1]) parts.push([a / len, (a + o.dash[0]) / len]); else parts.push([0, 1]);
      for (const [a, b] of parts) { const n = Math.max(1, Math.round((b - a) * len / 0.9)), P = [], N = [], I = []; for (let i = 0; i <= n; i++) { const u = a + (b - a) * i / n, q0 = c.getPointAt(u), t = c.getTangentAt(u); P.push(q0.x + t.z * o.w / 2, 0, q0.z - t.x * o.w / 2, q0.x - t.z * o.w / 2, 0, q0.z + t.x * o.w / 2); N.push(0, 1, 0, 0, 1, 0); if (i < n) { const k = i * 2; I.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); } } fixUp(P, I); flatPut(P, N, I, o); } return C; },
    add: (g, o = {}) => put(g.clone(), o),
    // round machines: a capsule (r, h = all of it), a dome (r, h), a pipe with collars where it begins, ends and (rings: [0.3, 0.6]) between, a strip of light or colour round a rounded block
    capsule: (o) => { const r = o.r, h = Math.max(o.h, 2 * r), n = o.seg || (thin < 0.9 ? 3 : 5), P = []; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + i / n * Math.PI / 2; P.push([Math.max(0, Math.cos(a) * r), r + Math.sin(a) * r]); } for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; P.push([Math.max(0, Math.cos(a) * r), h - r + Math.sin(a) * r]); } return C.turn({ n: 16, ...o, pts: P }); },
    dome: (o) => { const n = o.seg || (thin < 0.9 ? 4 : 6), P = []; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; P.push([Math.max(0, Math.cos(a) * o.r), Math.sin(a) * (o.h ?? o.r)]); } return C.turn({ n: 18, ...o, pts: P }); },
    pipe(o) { const q = new THREE.CatmullRomCurve3(o.pts.map((a) => new THREE.Vector3(...a)), false, 'catmullrom', o.bend ?? 0.35), up = new THREE.Vector3(0, 1, 0); C.tube({ ...o, n: Math.max(6, Math.round((o.n || 12) * thin)), seg: Math.round((o.seg || o.pts.length * 4) * Math.max(thin, 0.8)) }); const k = o.ringK || 'metal', rc = o.ringColor ?? 0xc9d2e0; for (const t of [...(o.ends === false ? [] : [0, 1]), ...(o.rings || [])]) { const p0 = q.getPointAt(t), g = new THREE.CylinderGeometry(o.r * 1.24, o.r * 1.24, o.r * 0.62, o.n || 12, 1); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, q.getTangentAt(t))); g.translate(p0.x, p0.y, p0.z); put(g, { color: rc, grad: 0, k }); } return C; },
    band: (o) => { const h = o.h ?? 0.06, t = o.t ?? 0.012; return put(sweepGeo(o.w, o.d, o.r ?? 0.3, o.n || 4, [{ a: [-t, h], b: [-t, 0], k: o.k || 'glow', color: o.color }]), { ...o, color: null }); },
    // a rounded block that is not a box of one piece: S as in sweepGeo (future.js); top = its lid
    block: (o) => put(sweepGeo(o.w, o.d, o.r ?? 0.3, Math.max(3, Math.round((o.n || 5) * thin)), o.S, { top: o.top, foot: o.foot }), { ...o, color: null, k: null }),
    in(o, fn) { const old = M; M = old.clone().multiply(mat(o)); fn(C); M = old; return C; },
    get empty() { return !L.length; },
    geo(kind = 'matt') {
      let n = 0, k = 0; for (const g of L) { n += g.getAttribute('position').count; k += g.index ? g.index.count : g.getAttribute('position').count; }
      const P = new Float32Array(n * 3), N = new Float32Array(n * 3), K = new Float32Array(n * 3), D = new Float32Array(n), d0 = kindOf(kind), I = n > 65535 ? new Uint32Array(k) : new Uint16Array(k); let a = 0, b = 0;
      for (const g of L) { const c = g.getAttribute('position').count; P.set(g.getAttribute('position').array.subarray(0, c * 3), a * 3); N.set(g.getAttribute('normal').array.subarray(0, c * 3), a * 3); const own = g.getAttribute('aK'); if (own && g.userData.kd == null) D.set(own.array.subarray(0, c), a); else D.fill(g.userData.kd ?? d0, a, a + c); const v = g.getAttribute('color'); if (v) K.set(v.array.subarray(0, c * 3), a * 3); else K.fill(1, a * 3, (a + c) * 3); if (g.index) for (let i = 0; i < g.index.count; i++) I[b++] = g.index.getX(i) + a; else for (let i = 0; i < c; i++) I[b++] = i + a; a += c; g.dispose(); }
      L = []; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(K, 3)); g.setAttribute('aK', new THREE.BufferAttribute(D, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g; },
    mesh(o = {}) { const m = new THREE.Mesh(C.geo(o.kind || 'matt'), material('matt', { vertexColors: true, mixed: true, ...(o.mat || {}) })); m.castShadow = o.cast ?? true; m.receiveShadow = o.receive ?? true; m.userData.sh = 1; if (o.cast === false) m.userData.noCast = true; m.name = o.name || 'clay'; return m; },
  };
  return C;
}
