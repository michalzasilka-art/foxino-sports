// Rob in the toy look, drawn without a graphics card (toykit.js's shader sum for sum: shiny, soft, metal, glow; skin and clips worked out here).
//   node rob_view.cjs <rob.glb> <out.png> shots.json            a sheet of pictures
// shots: { w, h, cols, ss, shots: [{ clip, t, lod, face, yaw (deg, 0 = from the front), pitch, dist, look: [x,y,z], fov, black, size, show: "regex", hide: "regex", at: [x,y,z], turn }] }
const fs = require('fs'), zlib = require('zlib');
const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4), srgb = (l) => (l <= 0.0031308 ? 12.92 * l : 1.055 * l ** (1 / 2.4) - 0.055), sst = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const hex = (h) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16) / 255));
const mul = (a, b) => { const r = new Float64Array(16); for (let i = 0; i < 4; i++) for (let k = 0; k < 4; k++) { let s = 0; for (let q = 0; q < 4; q++) s += a[q * 4 + k] * b[i * 4 + q]; r[i * 4 + k] = s; } return r; };
const trs = (t = [0, 0, 0], q = [0, 0, 0, 1], s = [1, 1, 1]) => { const [x, y, z, w] = q; return [(1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y + z * w) * s[0], 2 * (x * z - y * w) * s[0], 0, 2 * (x * y - z * w) * s[1], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z + x * w) * s[1], 0, 2 * (x * z + y * w) * s[2], 2 * (y * z - x * w) * s[2], (1 - 2 * (x * x + y * y)) * s[2], 0, t[0], t[1], t[2], 1]; };
class Model {
  constructor(file) {
    const b = fs.readFileSync(file), n = b.readUInt32LE(12), j = this.j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n); this.cache = {};
    this.get = (i) => { if (this.cache[i]) return this.cache[i]; const a = j.accessors[i], v = j.bufferViews[a.bufferView], k = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }[a.type], T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array, 5121: Uint8Array, 5122: Int16Array, 5120: Int8Array }[a.componentType], o = (v.byteOffset || 0) + (a.byteOffset || 0), s = v.byteStride || k * T.BYTES_PER_ELEMENT, m = a.normalized ? { 5123: 1 / 65535, 5121: 1 / 255, 5122: 1 / 32767, 5120: 1 / 127 }[a.componentType] : 1, r = new Float64Array(a.count * k);
      for (let q = 0; q < a.count; q++) { const t = new T(bin.buffer.slice(bin.byteOffset + o + q * s, bin.byteOffset + o + q * s + k * T.BYTES_PER_ELEMENT)); for (let e = 0; e < k; e++) r[q * k + e] = t[e] * m; } return (this.cache[i] = { r, k }); };
    this.par = {}; j.nodes.forEach((nd, i) => (nd.children || []).forEach((c) => (this.par[c] = i)));
  }
  clip(name) { return (this.j.animations || []).find((a) => a.name === name); }
  length(name) { const a = this.clip(name); return Math.max(...a.samplers.map((s) => { const q = this.get(s.input).r; return q[q.length - 1]; })); }
  world(name, t) {
    const L = this.j.nodes.map((n) => ({ t: n.translation, q: n.rotation, s: n.scale })), a = name && this.clip(name); if (name && !a) throw new Error('no clip ' + name);
    if (a) for (const c of a.channels) { const s = a.samplers[c.sampler], T = this.get(s.input).r, V = this.get(s.output), k = V.k; let i = 0; while (i < T.length - 2 && T[i + 1] < t) i++; const u = T.length < 2 ? 0 : Math.min(1, Math.max(0, (t - T[i]) / (T[i + 1] - T[i] || 1))), A = V.r.slice(i * k, i * k + k), B = V.r.slice(Math.min(T.length - 1, i + 1) * k, Math.min(T.length - 1, i + 1) * k + k); let o;
      if (c.target.path === 'rotation') { const d = A[0] * B[0] + A[1] * B[1] + A[2] * B[2] + A[3] * B[3] < 0 ? -1 : 1; o = Array.from(A, (x, e) => x + (B[e] * d - x) * u); const l = Math.hypot(...o); o = o.map((x) => x / l); L[c.target.node].q = o; } else L[c.target.node][c.target.path === 'scale' ? 's' : 't'] = Array.from(A, (x, e) => x + (B[e] - x) * u); }
    const W = {}, w = (i) => W[i] || (W[i] = this.par[i] != null ? mul(w(this.par[i]), trs(L[i].t, L[i].q, L[i].s)) : trs(L[i].t, L[i].q, L[i].s)); this.j.nodes.forEach((_, i) => w(i)); return W;
  }
  // where a joint is in the picture asked for last
  where(name) { return this.W[this.j.nodes.findIndex((n) => n.name === name)]; }
  // -> [{ P, N, C, I, kind }] in the world
  pose(o) {
    const W = (this.W = this.world(o.clip, o.t || 0)), out = [], suf = o.lod ? '_LOD' + o.lod : '', KIND = { M_ToyShiny: 1, M_Toy: 0, M_ToyMetal: 2, M_ToyGlow: 3, M_ToyCloth: 4 };
    this.j.nodes.forEach((nd, i) => {
      if (nd.mesh == null) return; const lod = (nd.name.match(/_LOD\d/) || [''])[0], base = nd.name.replace(lod, '');
      if (/^Face_/.test(base)) { if (base !== 'Face_' + (o.face || 'happy')) return; } else if (lod !== suf) return; if (o.show && !new RegExp(o.show).test(base)) return; if (o.hide && new RegExp(o.hide).test(base)) return;
      const sk = nd.skin != null && this.j.skins[nd.skin], ib = sk && this.get(sk.inverseBindMatrices).r, JM = sk && sk.joints.map((q, e) => mul(W[q], ib.slice(e * 16, e * 16 + 16)));
      for (const p of this.j.meshes[nd.mesh].primitives) {
        const P = this.get(p.attributes.POSITION).r, Nn = this.get(p.attributes.NORMAL).r, C = p.attributes.COLOR_0 != null && this.get(p.attributes.COLOR_0), J = sk && this.get(p.attributes.JOINTS_0).r, c = P.length / 3, P2 = new Float64Array(c * 3), N2 = new Float64Array(c * 3), C2 = new Float64Array(c * 3).fill(0.5);
        for (let v = 0; v < c; v++) { const m = sk ? JM[J[v * 4]] : W[i], x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2], a = Nn[v * 3], b = Nn[v * 3 + 1], d = Nn[v * 3 + 2]; for (let e = 0; e < 3; e++) { P2[v * 3 + e] = m[e] * x + m[4 + e] * y + m[8 + e] * z + m[12 + e]; N2[v * 3 + e] = m[e] * a + m[4 + e] * b + m[8 + e] * d; } if (C) for (let e = 0; e < 3; e++) C2[v * 3 + e] = C.r[v * C.k + e]; }
        if (o.at || o.turn) { const q = (o.turn || 0) * Math.PI / 180, cs = Math.cos(q), sn = Math.sin(q), at = o.at || [0, 0, 0]; for (let v = 0; v < c; v++) for (const [A, k] of [[P2, 1], [N2, 0]]) { const x = A[v * 3], z = A[v * 3 + 2]; A[v * 3] = x * cs + z * sn + at[0] * k; A[v * 3 + 1] += at[1] * k; A[v * 3 + 2] = -x * sn + z * cs + at[2] * k; } }
        out.push({ P: P2, N: N2, C: C2, I: this.get(p.indices).r, kind: KIND[this.j.materials[p.material].name] ?? 0, node: nd.name });
      }
    });
    return out;
  }
}
const CAPS = ['soft', 'candy', 'metal', 'none', 'cloth'], CAPK = [0.2, 0.42, 0.6, 0, 0.03], RIMK = [0.25, 0.3, 0.2, 0, 0.34];
const spot = (u, v, x, y, r, a, soft = 0, sy = 1) => a * Math.min(1, Math.max(0, (1 - Math.hypot(u - x, (1 - v - y) / sy) / r) / (1 - soft)));
function cap(kind, u, v) {
  if (kind === 1) { const a = spot(u, v, 0.34, 0.24, 0.17, 1, 0.55, 0.72), b = spot(u, v, 0.64, 0.72, 0.09, 0.75, 0.4), c = spot(u, v, 0.4, 0.2, 0.46, 0.34), e = sst(0.4, 0.5, Math.hypot(u - 0.5, v - 0.5)) * 0.5; return [a + b + c + e * 0.84, a + b + c * 0.925 + e * 0.886, a + b + c * 0.784 + e].map((q) => lin(Math.min(1, q))); }
  if (kind === 2) { const K = [[0, '#e9eeff'], [0.24, '#ffffff'], [0.4, '#c3c9ec'], [0.5, '#51508c'], [0.58, '#6d6ab0'], [0.8, '#a9a4dc'], [1, '#7d74c4']], y = 1 - v; let i = 0; while (i < 5 && K[i + 1][0] < y) i++; const t = Math.min(1, Math.max(0, (y - K[i][0]) / (K[i + 1][0] - K[i][0]))), A = [1, 3, 5].map((q) => parseInt(K[i][1].slice(q, q + 2), 16) / 255), B = [1, 3, 5].map((q) => parseInt(K[i + 1][1].slice(q, q + 2), 16) / 255), s = spot(u, v, 0.33, 0.26, 0.2, 0.9, 0.3, 0.5); return A.map((a, e) => lin(Math.min(1, a + (B[e] - a) * t + s))); }
  const s1 = spot(u, v, 0.36, 0.25, 0.3, 0.95, 0.12, 0.8), s2 = spot(u, v, 0.42, 0.2, 0.5, 0.28), s3 = spot(u, v, 0.5, 1.0, 0.44, 0.34, 0, 0.6); return [s1 + s2 + s3 * 0.47, s1 * 0.96 + s2 * 0.886 + s3 * 0.376, s1 * 0.88 + s2 * 0.667 + s3 * 0.9].map((q) => lin(Math.min(1, q)));
}
function picture(parts, S, W, H) {
  const n = W * H, zb = new Float32Array(n).fill(1e9), g = new Float32Array(n * 6), kd = new Uint8Array(n), yaw = (S.yaw || 0) * Math.PI / 180, pit = (S.pitch ?? 8) * Math.PI / 180, look = S.look || [0, 0.95, 0], fov = (S.fov || 26) * Math.PI / 180, D = S.dist || 4.6;
  const cp = S.cam || [look[0] + Math.sin(yaw) * Math.cos(pit) * D, look[1] + Math.sin(pit) * D, look[2] + Math.cos(yaw) * Math.cos(pit) * D], d = look.map((v, i) => v - cp[i]), dl = Math.hypot(...d), F = d.map((v) => v / dl); let R = Math.hypot(F[0], F[2]) < 1e-3 ? [Math.cos(yaw), 0, -Math.sin(yaw)] : [-F[2], 0, F[0]]; const rl = Math.hypot(...R); R = R.map((v) => v / rl); const U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]], f = 1 / Math.tan(fov / 2), as = W / H;
  const sun = S.sun || [-0.5, 0.62, 0.6], sl = Math.hypot(...sun), L = sun.map((v) => v / sl);
  // the shadow on the floor and on himself: a picture from the sun's side
  const SM = 640, sr = S.span || 1.6, sc = S.at0 || [look[0], 0.9, look[2]], sm = new Float32Array(SM * SM).fill(-1e9), A1 = (() => { const a = [L[2], 0, -L[0]], l = Math.hypot(...a); return a.map((v) => v / l); })(), A2 = [L[1] * A1[2] - L[2] * A1[1], L[2] * A1[0] - L[0] * A1[2], L[0] * A1[1] - L[1] * A1[0]], sp = (x, y, z) => { const p = [x - sc[0], y - sc[1], z - sc[2]]; return [((p[0] * A1[0] + p[1] * A1[1] + p[2] * A1[2]) / sr * 0.5 + 0.5) * SM, ((p[0] * A2[0] + p[1] * A2[1] + p[2] * A2[2]) / sr * 0.5 + 0.5) * SM, p[0] * L[0] + p[1] * L[1] + p[2] * L[2]]; };
  let tris = 0;
  for (const q of parts) {
    if (!/Face|Screen/.test(q.node || '')) for (let t = 0; t < q.I.length; t += 3) { const [a, b, c] = [0, 1, 2].map((e) => { const i = q.I[t + e] * 3; return sp(q.P[i], q.P[i + 1], q.P[i + 2]); }), ar = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(ar) < 1e-9) continue; for (let y = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]) - 0.5)); y <= Math.min(SM - 1, Math.max(a[1], b[1], c[1])); y++) for (let x = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]) - 0.5)); x <= Math.min(SM - 1, Math.max(a[0], b[0], c[0])); x++) { const u = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / ar, v = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / ar, w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue; const z = a[2] * u + b[2] * v + c[2] * w; if (z > sm[y * SM + x]) sm[y * SM + x] = z; } }
  }
  const all = S.nofloor ? parts : [...parts, { P: [-9, 0, -9, 9, 0, -9, 9, 0, 9, -9, 0, 9], N: [0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], C: Array(4).fill(hex(S.floor || '#5FC46A')).flat(), I: [0, 2, 1, 0, 3, 2], kind: 5 }];
  for (const q of all) {
    const c = q.P.length / 3, V = []; for (let i = 0; i < c; i++) { const w = [0, 1, 2].map((e) => q.P[i * 3 + e] - cp[e]); V.push([(R[0] * w[0] + R[1] * w[1] + R[2] * w[2]) * f / as, (U[0] * w[0] + U[1] * w[1] + U[2] * w[2]) * f, F[0] * w[0] + F[1] * w[1] + F[2] * w[2], q.N[i * 3], q.N[i * 3 + 1], q.N[i * 3 + 2], q.C[i * 3], q.C[i * 3 + 1], q.C[i * 3 + 2]]); }
    if (q.kind !== 5) tris += q.I.length / 3;
    for (let t = 0; t < q.I.length; t += 3) {
      let T = [V[q.I[t]], V[q.I[t + 1]], V[q.I[t + 2]]]; const NZ = 0.08, inn = T.map((a) => a[2] > NZ), k = inn[0] + inn[1] + inn[2]; if (!k) continue; const out = []; if (k === 3) out.push(T); else { const o = [], cut = (A, B) => { const s = (NZ - A[2]) / (B[2] - A[2]); return A.map((a, i) => a + (B[i] - a) * s); }; for (let i = 0; i < 3; i++) { const A = T[i], B = T[(i + 1) % 3]; if (inn[i]) o.push(A); if (inn[i] !== inn[(i + 1) % 3]) o.push(cut(A, B)); } for (let i = 1; i < o.length - 1; i++) out.push([o[0], o[i], o[i + 1]]); }
      for (const [A, B, C] of out) {
        const ax = (A[0] / A[2] * 0.5 + 0.5) * W, ay = (0.5 - A[1] / A[2] * 0.5) * H, bx = (B[0] / B[2] * 0.5 + 0.5) * W, by = (0.5 - B[1] / B[2] * 0.5) * H, cx = (C[0] / C[2] * 0.5 + 0.5) * W, cy = (0.5 - C[1] / C[2] * 0.5) * H, ar = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (ar >= -1e-9) continue;
        const ia = 1 / A[2], ib = 1 / B[2], ic = 1 / C[2]; for (let y = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)); y <= Math.min(H - 1, Math.floor(Math.max(ay, by, cy) - 0.5)); y++) for (let x = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)); x <= Math.min(W - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)); x++) { const px = x + 0.5, py = y + 0.5, a = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / ar, b = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / ar, c2 = 1 - a - b; if (a < 0 || b < 0 || c2 < 0) continue; const z = 1 / (a * ia + b * ib + c2 * ic), i = y * W + x; if (z >= zb[i]) continue; zb[i] = z; kd[i] = q.kind; const pa = a * ia * z, pb = b * ib * z, pc = c2 * ic * z; for (let e = 0; e < 6; e++) g[i * 6 + e] = A[3 + e] * pa + B[3 + e] * pb + C[3 + e] * pc; }
      }
    }
  }
  const o = new Float32Array(n * 3), rim = hex('#ffedc7'), M = [0.535, 0.429, 0.518], A = [0, 0, 0.0727], SC = [1.03, 1, 0.93], sk0 = hex(S.sky || '#CFE9FF').map(srgb), sk1 = hex(S.sky1 || '#8CC8F6').map(srgb);
  for (let i = 0; i < n; i++) {
    const K = kd[i], u0 = ((i % W + 0.5) / W * 2 - 1) / f * as, v0 = (1 - (Math.floor(i / W) + 0.5) / H * 2) / f; if (zb[i] > 1e8) { for (let c = 0; c < 3; c++) o[i * 3 + c] = S.black ? 1 : sk0[c] + (sk1[c] - sk0[c]) * Math.min(1, Math.max(0, 1 - Math.floor(i / W) / H)); continue; }
    if (S.black) { for (let c = 0; c < 3; c++) o[i * 3 + c] = K === 5 ? 1 : 0.05; continue; }
    const ry = [F[0] + R[0] * u0 + U[0] * v0, F[1] + R[1] * u0 + U[1] * v0, F[2] + R[2] * u0 + U[2] * v0], yl = Math.hypot(...ry), V = ry.map((v) => -v / yl), w = [0, 1, 2].map((e) => cp[e] + ry[e] * zb[i]); let N = [g[i * 6], g[i * 6 + 1], g[i * 6 + 2]]; const nn = Math.hypot(...N) || 1; N = N.map((v) => v / nn); const b = [g[i * 6 + 3], g[i * 6 + 4], g[i * 6 + 5]];
    if (K === 3) { for (let c = 0; c < 3; c++) o[i * 3 + c] = srgb(b[c]); continue; }
    const nl = N[0] * L[0] + N[1] * L[1] + N[2] * L[2]; let sh = 0; { const off = 0.012, q = sp(w[0] + N[0] * off, w[1] + N[1] * off, w[2] + N[2] * off); let a = 0; for (const [dx, dy] of [[0, 0], [1.6, 0.6], [-1.3, 1.2], [0.4, -1.7], [-1.5, -0.8]]) { const x = Math.round(q[0] + dx), y = Math.round(q[1] + dy); if (x >= 0 && y >= 0 && x < SM && y < SM && sm[y * SM + x] > q[2] + 0.006) a++; } sh = a / 5; }
    const lit = sst(-0.15, 0.55, nl) * (1 - sh), gx = Math.max(0, b[1] - Math.max(b[0], b[2])), rx = Math.max(0, b[0] - Math.max(b[1], b[2])), wl = Math.min(...b) * Math.min(1, Math.max(0, (b[0] - b[2]) * 3)), hi = 0.22 * sst(0.8, 1, nl), rk = Math.min(1, b[0] * 1.6 - 0.35), G = [-0.22, 0.18, 0.08], Q = [0.13 * rk, -0.035, -0.02], WL = [0.11, 0.085, -0.17], AD = [0.154, 0.17, 0.07];
    const v3 = [V[0] * R[0] + V[1] * R[1] + V[2] * R[2], V[0] * U[0] + V[1] * U[1] + V[2] * U[2], -(V[0] * F[0] + V[1] * F[1] + V[2] * F[2])], n3 = [N[0] * R[0] + N[1] * R[1] + N[2] * R[2], N[0] * U[0] + N[1] * U[1] + N[2] * U[2], -(N[0] * F[0] + N[1] * F[1] + N[2] * F[2])], ml = Math.hypot(v3[2], v3[0]) || 1, mx = [v3[2] / ml, 0, -v3[0] / ml], my = [v3[1] * mx[2] - v3[2] * mx[1], v3[2] * mx[0] - v3[0] * mx[2], v3[0] * mx[1] - v3[1] * mx[0]], cu = (mx[0] * n3[0] + mx[2] * n3[2]) * 0.495 + 0.5, cv = (my[0] * n3[0] + my[1] * n3[1] + my[2] * n3[2]) * 0.495 + 0.5, cc = K === 5 ? [0, 0, 0] : cap(K, cu, cv);
    const fr = 1 - Math.min(1, Math.max(0, N[0] * V[0] + N[1] * V[1] + N[2] * V[2])), rr = sst(0.52, 1, fr) ** 2; const col = [0, 0, 0];
    for (let c = 0; c < 3; c++) { const s = Math.max(0, b[c] * M[c] + A[c] + gx * G[c] + rx * Q[c] + wl * WL[c]) * (0.93 + 0.12 * N[1]), y = (b[c] + (b[c] * 0.92 + AD[c] - b[c]) * hi) * SC[c]; col[c] = s + (y - s) * lit; if (K === 2) col[c] += ((b[c] * 0.75 + 0.12) * cc[c] * 1.35 - col[c]) * 0.6; else if (K !== 5) col[c] += cc[c] * CAPK[K] * (0.35 + 0.65 * lit); if (K !== 5) col[c] += rr * Math.min(1, Math.max(0, N[1] + 0.4)) * rim[c] * RIMK[K] * (0.35 + 0.65 * sst(0, 0.5, b[c])); }
    for (let c = 0; c < 3; c++) o[i * 3 + c] = srgb(Math.max(0, Math.min(1, col[c])));
  }
  return { o, tris };
}
function png(file, W, H, rgb) {
  const T = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; }), crc = (b) => { let c = 0xffffffff; for (const x of b) c = T[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }, ch = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), c = Buffer.alloc(4); l.writeUInt32BE(d.length); c.writeUInt32BE(crc(b)); return Buffer.concat([l, b, c]); };
  const h = Buffer.alloc(13); h.writeUInt32BE(W, 0); h.writeUInt32BE(H, 4); h[8] = 8; h[9] = 2; const raw = Buffer.alloc((W * 3 + 1) * H); for (let y = 0; y < H; y++) for (let x = 0; x < W * 3; x++) raw[y * (W * 3 + 1) + 1 + x] = Math.round(255 * Math.max(0, Math.min(1, rgb[y * W * 3 + x])));
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', h), ch('IDAT', zlib.deflateSync(raw)), ch('IEND', Buffer.alloc(0))]));
}
module.exports = { Model, picture, png, mul };
if (require.main === module) {
  const [, , file, out, spec] = process.argv, Q = JSON.parse(fs.readFileSync(spec, 'utf8')), M = new Model(file), w = Q.w || 420, h = Q.h || 560, SS = Q.ss || 2, cols = Q.cols || 4, rows = Math.ceil(Q.shots.length / cols), g = 4, TW = cols * (w + g), TH = rows * (h + g), O = new Float32Array(TW * TH * 3).fill(1); let t0 = [];
  Q.shots.forEach((s0, i) => { const s = { ...Q.all, ...s0 }, parts = s.models ? s.models.flatMap((m) => M.pose({ ...s, ...m })) : M.pose(s), p = picture(parts, s, w * SS, h * SS); t0.push(p.tris); const ox = (i % cols) * (w + g), oy = Math.floor(i / cols) * (h + g); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) { let v = 0; for (let a = 0; a < SS; a++) for (let b = 0; b < SS; b++) v += p.o[((y * SS + a) * w * SS + x * SS + b) * 3 + c]; O[((oy + y) * TW + ox + x) * 3 + c] = v / SS / SS; } });
  png(out, TW, TH, O); console.log(out, TW + 'x' + TH, 'tris', [...new Set(t0)].join(' '));
}
