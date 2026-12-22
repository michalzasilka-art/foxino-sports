// Night pictures without a graphics card (Blender H, Halfpipe EXTREME): floodlights with real shadows, light beams one can see, haze, glitter, bloom.
// Everything here can be done in the game: spot pools go into the vertex colours, one or two real lights, beams = additive cones, glints = points.
//   node night_look.cjs <scene.scn> <view.json> <out.png> [W=390 H=844 ss=2 grey=1]
// scene.scn = u32 length, json, then the numbers (nl_io.py writes it). Axes as in Blender: x right, y ahead (down the hill), z up. Colours are linear.
const fs = require('fs'), zlib = require('zlib');
const [, , SCN, VIEW, OUT, ...kv] = process.argv;
const arg = Object.fromEntries(kv.map((s) => { const [a, b] = s.split('='); return [a, isNaN(+b) ? b : +b]; }));
const T0 = Date.now(), buf = fs.readFileSync(SCN), n0 = buf.readUInt32LE(0), head = JSON.parse(buf.subarray(4, 4 + n0).toString()), base = Math.ceil((4 + n0) / 4) * 4;
const view = JSON.parse(fs.readFileSync(VIEW, 'utf8'));
const f32 = (o, n) => new Float32Array(buf.buffer.slice(buf.byteOffset + base + o, buf.byteOffset + base + o + n * 4)), u32 = (o, n) => new Uint32Array(buf.buffer.slice(buf.byteOffset + base + o, buf.byteOffset + base + o + n * 4));
const W1 = arg.W || view.W || 780, H1 = arg.H || view.H || 1688, SS = arg.ss || 2, W = W1 * SS, H = H1 * SS;
const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4), srgb = (l) => (l <= 0.0031308 ? 12.92 * l : 1.055 * l ** (1 / 2.4) - 0.055);
const hex = (h) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16) / 255));
const sst = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const hash = (a, b, c) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ------------------------------------------------------------------ the scene, minus what this view leaves out
const hide = (view.hide || []).map((s) => new RegExp(s)), items = head.items.filter((it) => !hide.some((r) => r.test(it.name)) && (!it.only || it.only === view.name));
for (const it of items) { it.p = f32(it.P, it.nv * 3); it.n = f32(it.N, it.nv * 3); it.c = it.C != null ? f32(it.C, it.nv * 3) : null; it.u = it.U != null ? f32(it.U, it.nv * 2) : null; it.f = u32(it.F, it.nf * 3); }
const tex = head.tex.map((t) => ({ w: t.w, h: t.h, d: new Uint8Array(buf.buffer, buf.byteOffset + base + t.off, t.w * t.h * 3) }));

// ------------------------------------------------------------------ the lens
const eye = view.eye, F = unit(sub(view.look, eye)); let R = unit(cross(F, [0, 0, 1])), U = cross(R, F);
if (view.roll) { const a = view.roll * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), r = R.map((x, i) => x * c + U[i] * s), u = U.map((x, i) => x * c - R[i] * s); R = r; U = u; }
const foc = H / 2 / Math.tan(view.fov * Math.PI / 360), NEAR = 0.15, ox = (view.shift ? view.shift[0] : 0) * W, oy = (view.shift ? view.shift[1] : 0) * H;
const Z = new Float32Array(W * H), ID = new Int32Array(W * H).fill(-1);            // 1 / depth, triangle
let nT = 0; for (const it of items) { it.t0 = nT; nT += it.nf; }
const owner = new Uint16Array(nT); items.forEach((it, i) => owner.fill(i, it.t0, it.t0 + it.nf));

function raster(px, py, iz, id, w, h, Zb, Ib) {                                      // the nearest triangle wins (iz linear on the screen, largest = nearest)
  const [xa, xb, xc] = px, [ya, yb, yc] = py, det = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc); if (Math.abs(det) < 1e-9) return 0;
  const x0 = Math.max(0, Math.ceil(Math.min(xa, xb, xc) - 0.5)), x1 = Math.min(w - 1, Math.floor(Math.max(xa, xb, xc) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ya, yb, yc) - 0.5)), y1 = Math.min(h - 1, Math.floor(Math.max(ya, yb, yc) - 0.5));
  if (x1 < x0 || y1 < y0) return 0;
  const ua = (yb - yc) / det, ub = (xc - xb) / det, va = (yc - ya) / det, vb = (xa - xc) / det, [ia, ib, ic] = iz, dzx = ua * (ia - ic) + va * (ib - ic), e = 1e-6;
  for (let y = y0; y <= y1; y++) { const qy = y + 0.5 - yc, q0 = x0 + 0.5 - xc; let u = ua * q0 + ub * qy, v = va * q0 + vb * qy, z = ic + u * (ia - ic) + v * (ib - ic), k = y * w + x0;
    for (let x = x0; x <= x1; x++, k++, u += ua, v += va, z += dzx) if (u >= -e && v >= -e && u + v <= 1 + e && z > Zb[k]) { Zb[k] = z; if (Ib) Ib[k] = id; } }
  return 1;
}
let seen = 0; const keep = new RegExp(view.keep || '^$');                            // cutx = the model is sawn open there (side picture)
for (const it of items) { const { p, f } = it, sx = new Float32Array(it.nv), sy = new Float32Array(it.nv), sz = new Float32Array(it.nv), tp = it.top ? 1.2 : 1;     // top = drawn over everything (words and measuring lines)
  for (let i = 0; i < it.nv; i++) { const d = [p[i * 3] - eye[0], p[i * 3 + 1] - eye[1], p[i * 3 + 2] - eye[2]]; sx[i] = dot(d, R); sy[i] = dot(d, U); sz[i] = dot(d, F); }
  for (let t = 0; t < it.nf; t++) { const V = [f[t * 3], f[t * 3 + 1], f[t * 3 + 2]].map((i) => [sx[i], sy[i], sz[i]]); if (V.every((v) => v[2] < NEAR)) continue; if (view.cutx && !keep.test(it.name) && (p[f[t * 3] * 3] > view.cutx || p[f[t * 3 + 1] * 3] > view.cutx || p[f[t * 3 + 2] * 3] > view.cutx || Math.min(p[f[t * 3] * 3], p[f[t * 3 + 1] * 3], p[f[t * 3 + 2] * 3]) < ((it.name.startsWith('sea') && view.cutsea) || view.cutfar || -1e9))) continue;
    let P = V; if (V.some((v) => v[2] < NEAR)) { P = []; for (let i = 0; i < 3; i++) { const a = V[i], b = V[(i + 1) % 3]; if (a[2] >= NEAR) P.push(a); if ((a[2] >= NEAR) !== (b[2] >= NEAR)) { const q = (NEAR - a[2]) / (b[2] - a[2]); P.push(a.map((x, k) => x + (b[k] - x) * q)); } } }
    const X = P.map((v) => W / 2 + ox + v[0] / v[2] * foc), Y = P.map((v) => H / 2 + oy - v[1] / v[2] * foc);
    if (!it.two) { let ar = 0; for (let i = 0; i < X.length; i++) { const j = (i + 1) % X.length; ar += X[i] * Y[j] - X[j] * Y[i]; } if (ar >= 0) continue; }   // the game shows fronts only, so do we
    let on = 0; for (let i = 1; i < P.length - 1; i++) on |= raster([X[0], X[i], X[i + 1]], [Y[0], Y[i], Y[i + 1]], [tp / P[0][2], tp / P[i][2], tp / P[i + 1][2]], it.t0 + t, W, H, Z, ID);
    seen += on; } }

// ------------------------------------------------------------------ the lamps
const lights = view.lights.map((l) => ({ ...l, col: hex(l.col).map((c) => c * l.k), dir: unit(l.to ? sub(l.to, l.p) : l.dir), ci: Math.cos((l.in || 20) * Math.PI / 180), co: Math.cos((l.out || 30) * Math.PI / 180) }));
for (const l of lights) if (l.shadow) {                                              // a picture from the lamp: what it does not see lies in the shade
  const M = l.M = l.map || 2048, a = unit(cross(l.dir, [0, 0, 1])), b = cross(a, l.dir), g = l.g = M / 2 / Math.tan((l.sh || l.out) * Math.PI / 180); l.a = a; l.b = b; l.z = new Float32Array(M * M);
  for (const it of items) { if (it.nocast) continue; const { p, f } = it;
    for (let t = 0; t < it.nf; t++) { const X = [], Y = [], I = []; let ok = 1; for (let k = 0; k < 3; k++) { const i = f[t * 3 + k] * 3, d = [p[i] - l.p[0], p[i + 1] - l.p[1], p[i + 2] - l.p[2]], z = dot(d, l.dir); if (z < 0.5) { ok = 0; break; } X.push(M / 2 + dot(d, a) / z * g); Y.push(M / 2 + dot(d, b) / z * g); I.push(1 / z); } if (ok) raster(X, Y, I, 0, M, M, l.z, null); } } }
const ring = []; for (let i = 0; i < 8; i++) { const a = i * 2.39996, r = Math.sqrt((i + 0.5) / 8); ring.push([Math.cos(a) * r, Math.sin(a) * r]); }
function shade(l, x, y, z, soft, rx) {                                               // 1 = lit
  const d = [x - l.p[0], y - l.p[1], z - l.p[2]], w = dot(d, l.dir); if (w < 0.5) return 0; const u = l.M / 2 + dot(d, l.a) / w * l.g, v = l.M / 2 + dot(d, l.b) / w * l.g, s = soft * l.g / w, lim = 1 / (w - 0.06 - w * 0.0025); let q = 0;
  const c = Math.cos(rx), sn = Math.sin(rx); for (const [i, j] of ring) { const a = (u + (i * c - j * sn) * s) | 0, b = (v + (i * sn + j * c) * s) | 0; q += a < 0 || b < 0 || a >= l.M || b >= l.M || l.z[b * l.M + a] < lim ? 1 : 0; } return q / 8;
}

// ------------------------------------------------------------------ beams: cones of light, thicker near the lamp
const beams = (view.beams || []).map((b) => { const d = unit(b.to ? sub(b.to, b.p) : b.dir); return { ...b, d, col: hex(b.col), t: Math.tan(b.ang * Math.PI / 180), c2: Math.cos(b.ang * Math.PI / 180) ** 2 }; });
const inBeam = (b, x, y, z) => { const q = [x - b.p[0], y - b.p[1], z - b.p[2]], h = dot(q, b.d); if (h <= 0 || h > b.len) return 0; const r = Math.sqrt(Math.max(0, dot(q, q) - h * h)), R0 = (b.r0 || 0.4) + h * b.t; if (r >= R0) return 0; const e = 1 - r / R0; return Math.min(1, e * 2.2) * (1 - h / b.len) ** 1.35 / (1 + h * h / (b.far || 900)); };
function beamAlong(b, D, far) {                                                       // sum of the light in the air along one line of sight
  const o = sub(eye, b.p), R1 = (b.r0 || 0.4), dv = dot(D, b.d), ov = dot(o, b.d) + R1 / b.t, k = b.c2, A = dv * dv - k, B = 2 * (dv * ov - k * (dot(D, o) + dv * R1 / b.t)), oo = dot(o, o) + 2 * dot(o, b.d) * R1 / b.t + (R1 / b.t) ** 2, C = ov * ov - k * oo, q = B * B - 4 * A * C; if (q <= 0) return 0;
  let s = Math.sqrt(q), t0 = (-B - s) / (2 * A), t1 = (-B + s) / (2 * A); if (t0 > t1) [t0, t1] = [t1, t0];
  const inside = C > 0 && ov > 0; if (A < 0) { if (inside) t0 = 0; } else { if (inside) { t1 = t0 > 0 ? t0 : (t1 > 0 && dv < 0 ? t1 : far); t0 = 0; } else if (dv > 0) { t0 = t1; t1 = far; } else { t1 = t0; t0 = 0; return 0; } }
  t0 = Math.max(t0, 0.3); t1 = Math.min(t1, far, view.reach || 400); if (t1 <= t0) return 0; let sum = 0; const n = 12, dt = (t1 - t0) / n; for (let i = 0; i < n; i++) { const t = t0 + (i + 0.5) * dt; sum += inBeam(b, eye[0] + D[0] * t, eye[1] + D[1] * t, eye[2] + D[2] * t); } return sum * dt;
}

// ------------------------------------------------------------------ the sky
const S = view.sky, skT = hex(S.top), skM = hex(S.mid), skL = hex(S.low), G = view.grade || {}, amb = view.amb, aU = hex(amb.up).map((c) => c * amb.k), aS = hex(amb.side).map((c) => c * amb.k), aD = hex(amb.down).map((c) => c * amb.k), rimC = hex(view.rim.col).map((c) => c * view.rim.k), rimD = unit(view.rim.dir), hz = view.haze;
function skyAt(D, stars) { const e = D[2], a = sst(-0.10, 0.22, e), b = sst(0.15, 0.85, e), c = [0, 1, 2].map((i) => { const x = skL[i] + (skM[i] - skL[i]) * a; return x + (skT[i] - x) * b; });
  if (stars && e > 0.02) { const k = 210, u = Math.atan2(D[0], D[1]) * k, v = Math.asin(e) * k, iu = Math.floor(u), iv = Math.floor(v), h = hash(iu, iv, 7); if (h > 0.972) { const cx = iu + 0.25 + 0.5 * hash(iu, iv, 1), cy = iv + 0.25 + 0.5 * hash(iu, iv, 2), r = Math.hypot((u - cx) * Math.cos(Math.asin(e)), v - cy), s = Math.max(0, 1 - r / (0.10 + 0.16 * hash(iu, iv, 3))) * sst(0.02, 0.2, e) * (0.35 + hash(iu, iv, 4)) * S.stars; c[0] += s * 0.8; c[1] += s * 0.88; c[2] += s; } }
  return c; }

// ------------------------------------------------------------------ every point of the picture
const pic = new Float32Array(W1 * H1 * 3), LQ = Math.max(2, Math.round(H1 / 420)), lw = Math.ceil(W1 / LQ), lh = Math.ceil(H1 / LQ), glow = new Float32Array(lw * lh * 3), kk = 1 / (SS * SS), lk = kk / (LQ * LQ), D = [0, 0, 0];
const edges = new Map();
function mips(T) { T.row = [Float32Array.from(T.d, (v) => lin(v / 255))]; for (let l = 1, n = T.w; l <= 8; l++, n >>= 1) { const a = T.row[l - 1], m = n >> 1, b = new Float32Array(m * T.h * 3); for (let y = 0; y < T.h; y++) for (let x = 0; x < m; x++) for (let c = 0; c < 3; c++) b[(y * m + x) * 3 + c] = (a[(y * n + 2 * x) * 3 + c] + a[(y * n + 2 * x + 1) * 3 + c]) / 2; T.row.push(b); } }   // (like the game: the grooves melt into one tone far away)
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
  const k = y * W + x, a = (x + 0.5 - W / 2 - ox) / foc, b = (H / 2 + oy - y - 0.5) / foc, ln = 1 / Math.sqrt(1 + a * a + b * b); for (let i = 0; i < 3; i++) D[i] = (F[i] + R[i] * a + U[i] * b) * ln;
  let r, g, bl, far = 1e9, em = 0; const id = ID[k];
  if (id < 0) { [r, g, bl] = skyAt(D, true); }
  else {
    const it = items[owner[id]], t = (id - it.t0) * 3, i0 = it.f[t] * 3, i1 = it.f[t + 1] * 3, i2 = it.f[t + 2] * 3, P = it.p, w = 1 / Z[k], dist = w / ln; far = dist;
    const X = eye[0] + D[0] * dist, Y = eye[1] + D[1] * dist, Zz = eye[2] + D[2] * dist;
    const e1x = P[i1] - P[i0], e1y = P[i1 + 1] - P[i0 + 1], e1z = P[i1 + 2] - P[i0 + 2], e2x = P[i2] - P[i0], e2y = P[i2 + 1] - P[i0 + 1], e2z = P[i2 + 2] - P[i0 + 2], qx = X - P[i0], qy = Y - P[i0 + 1], qz = Zz - P[i0 + 2];
    const d11 = e1x * e1x + e1y * e1y + e1z * e1z, d12 = e1x * e2x + e1y * e2y + e1z * e2z, d22 = e2x * e2x + e2y * e2y + e2z * e2z, q1 = qx * e1x + qy * e1y + qz * e1z, q2 = qx * e2x + qy * e2y + qz * e2z, dd = 1 / (d11 * d22 - d12 * d12 || 1e-12);
    let v = (d22 * q1 - d12 * q2) * dd, u = (d11 * q2 - d12 * q1) * dd; v = Math.min(1, Math.max(0, v)); u = Math.min(1 - v, Math.max(0, u)); const o = 1 - v - u, Nn = it.n;
    let nx = Nn[i0] * o + Nn[i1] * v + Nn[i2] * u, ny = Nn[i0 + 1] * o + Nn[i1 + 1] * v + Nn[i2 + 1] * u, nz = Nn[i0 + 2] * o + Nn[i1 + 2] * v + Nn[i2 + 2] * u; const nl = 1 / (Math.sqrt(nx * nx + ny * ny + nz * nz) || 1); nx *= nl; ny *= nl; nz *= nl;
    let cr = 1, cg = 1, cb = 1; if (it.c) { const C = it.c; cr = C[i0] * o + C[i1] * v + C[i2] * u; cg = C[i0 + 1] * o + C[i1 + 1] * v + C[i2 + 1] * u; cb = C[i0 + 2] * o + C[i1 + 2] * v + C[i2 + 2] * u; }
    let uu = 0, vv = 0; if (it.u) { const Q = it.u, j0 = it.f[t] * 2, j1 = it.f[t + 1] * 2, j2 = it.f[t + 2] * 2; uu = Q[j0] * o + Q[j1] * v + Q[j2] * u; vv = Q[j0 + 1] * o + Q[j1 + 1] * v + Q[j2 + 1] * u; }
    if (it.tex != null && it.mip) { const Tt = tex[it.tex]; if (!Tt.row) mips(Tt); const nx0 = Nn[i0] * D[0] + Nn[i0 + 1] * D[1] + Nn[i0 + 2] * D[2], lv = Math.min(8, Math.max(0, Math.log2(dist / foc * 256 / 2.5 / Math.max(0.12, Math.abs(nx0))))), l0 = Math.floor(lv), fy = Math.min(Tt.h - 1, Math.max(0, (vv * Tt.h) | 0)), S1 = (l) => { const m = Tt.row[Math.min(8, l)], n = m.length / Tt.h / 3, fx = (uu - Math.floor(uu)) * n - 0.5, ix = Math.floor(fx), ax = fx - ix, q = (p, c) => m[(fy * n + ((p % n) + n) % n) * 3 + c]; return [0, 1, 2].map((c) => q(ix, c) * (1 - ax) + q(ix + 1, c) * ax); }, A0 = S1(l0), A1 = S1(l0 + 1), tt = lv - l0; cr *= A0[0] * (1 - tt) + A1[0] * tt; cg *= A0[1] * (1 - tt) + A1[1] * tt; cb *= A0[2] * (1 - tt) + A1[2] * tt; }
    else if (it.tex != null) { const Tt = tex[it.tex], fx = (uu - Math.floor(uu)) * Tt.w - 0.5, fy = (vv - Math.floor(vv)) * Tt.h - 0.5, ix = Math.floor(fx), iy = Math.floor(fy), ax = fx - ix, ay = fy - iy, at = (p, q, c) => lin(Tt.d[(((q + Tt.h) % Tt.h) * Tt.w + (p + Tt.w) % Tt.w) * 3 + c] / 255), s = (c) => (at(ix, iy, c) * (1 - ax) + at(ix + 1, iy, c) * ax) * (1 - ay) + (at(ix, iy + 1, c) * (1 - ax) + at(ix + 1, iy + 1, c) * ax) * ay; cr *= s(0); cg *= s(1); cb *= s(2); }
    const ex = -D[0], ey = -D[1], ez = -D[2]; let ne = nx * ex + ny * ey + nz * ez; if (it.two && ne < 0) { nx = -nx; ny = -ny; nz = -nz; ne = -ne; }
    let spark = 0, gr = 1;
    if (it.mat === 'snow') {                                                          // uu = metres across the snow, vv = metres down the hill
      const px = dist / foc * SS, cutAt = (q, per, wd) => { const m = q / per, fr = Math.abs(m - Math.round(m)) * per, ww = Math.max(wd, px * 0.7); return Math.max(0, 1 - fr / ww) * wd / ww; };
      const tl = px / Math.max(0.06, Math.abs(ne)); if (it.cut) { const s = it.cut; gr -= s * 0.55 * cutAt(vv + 0.06 * Math.sin(uu * 0.8), 0.62, 0.05) * sst(0.6, 0.05, tl); gr -= s * 0.22 * cutAt(vv, 0.155, 0.03) * sst(0.10, 0.012, tl); gr += s * 0.20 * cutAt(vv + 0.10, 0.62, 0.05) * sst(0.6, 0.05, tl); }
      const n1 = Math.sin(uu * 0.9 + vv * 0.35 + 2 * Math.sin(vv * 0.21)) * 0.5 + 0.5; gr *= 0.965 + 0.05 * n1;
      const cs = 0.045, hx = Math.floor(uu / cs), hy = Math.floor(vv / cs), h = hash(hx, hy, 3); if (h > 0.985 && dist < 26) { const c0 = hash(hx, hy, 11), c1 = hash(hx, hy, 12), rr = Math.hypot(uu / cs - hx - 0.3 - 0.4 * c0, vv / cs - hy - 0.3 - 0.4 * c1), sz = Math.max(0.16, px / cs * 0.55); spark = Math.max(0, 1 - rr / sz) * (0.16 / sz) ** 1.2 * (0.4 + hash(hx, hy, 13)) * sst(26, 9, dist); }
    }
    if (it.mat === 'glow') { const gk = (it.k || 1); r = cr * gk; g = cg * gk; bl = cb * gk; em = it.bloom == null ? 1 : it.bloom; }
    else {
      const up = nz; let ar = up > 0 ? aS[0] + (aU[0] - aS[0]) * up : aS[0] + (aD[0] - aS[0]) * -up, ag = up > 0 ? aS[1] + (aU[1] - aS[1]) * up : aS[1] + (aD[1] - aS[1]) * -up, ab = up > 0 ? aS[2] + (aU[2] - aS[2]) * up : aS[2] + (aD[2] - aS[2]) * -up;
      let sr = 0, sg = 0, sb = 0, ls = 0; const rx = hash(x, y, 5) * 6.283, shiny = it.shiny || 0, wrap = it.mat === 'snow' ? 0.18 : 0.10;
      for (const l of lights) { if (l.item && !l.item.some((q) => it.name.startsWith(q))) continue; if (l.not && l.not.some((q) => it.name.startsWith(q))) continue;
        let lx = l.p[0] - X, ly = l.p[1] - Y, lz = l.p[2] - Zz; const d2 = lx * lx + ly * ly + lz * lz, id1 = 1 / Math.sqrt(d2); lx *= id1; ly *= id1; lz *= id1; const nd = (nx * lx + ny * ly + nz * lz + wrap) / (1 + wrap); if (nd <= 0) continue;
        const ca = -(lx * l.dir[0] + ly * l.dir[1] + lz * l.dir[2]); let q = l.point ? 1 : sst(l.co, l.ci, ca); if (q <= 0) continue; q *= 1 / (1 + d2 / (l.r * l.r)); if (l.shadow) { q *= shade(l, X + nx * 0.05, Y + ny * 0.05, Zz + nz * 0.05, l.soft || 0.10, rx); if (q <= 0) continue; }
        const e = q * nd; ar += l.col[0] * e; ag += l.col[1] * e; ab += l.col[2] * e; ls += q * nd * l.k;
        if (shiny) { let hx = lx + ex, hy = ly + ey, hz2 = lz + ez; const hl = 1 / Math.sqrt(hx * hx + hy * hy + hz2 * hz2), nh = Math.max(0, (nx * hx + ny * hy + nz * hz2) * hl), s = q * shiny * nh ** (it.gloss || 40); sr += l.col[0] * s; sg += l.col[1] * s; sb += l.col[2] * s; } }
      const rm = (1 - Math.max(0, ne)) ** 3 * (0.25 + 0.75 * Math.max(0, nx * rimD[0] + ny * rimD[1] + nz * rimD[2] + 0.35)) * (it.rim == null ? 1 : it.rim);
      r = cr * ar * gr + sr + rimC[0] * rm; g = cg * ag * gr + sg + rimC[1] * rm; bl = cb * ab * gr + sb + rimC[2] * rm;
      if (spark) { const s = spark * Math.min(2, 0.25 + ls) * 2.2; r += s; g += s; bl += s; em = Math.min(1, s * 0.4); }
      if (it.lum) { r += cr * it.lum; g += cg * it.lum; bl += cb * it.lum; em = Math.max(em, it.lum * 0.25); }
    }
    const hf = (1 - Math.exp(-Math.max(0, dist - hz.from) / hz.len)) * hz.max * (it.haze == null ? 1 : it.haze); if (hf > 0) { const s = skyAt(unit([D[0], D[1], Math.max(D[2], hz.up || 0.05)])); r += (s[0] * hz.k - r) * hf; g += (s[1] * hz.k - g) * hf; bl += (s[2] * hz.k - bl) * hf; }
  }
  for (const q of beams) { const s = beamAlong(q, D, far) * q.k * 0.02; if (s > 0) { r += q.col[0] * s; g += q.col[1] * s; bl += q.col[2] * s; } }
  const j = ((y / SS | 0) * W1 + (x / SS | 0)) * 3; pic[j] += Math.min(r, 3) * kk; pic[j + 1] += Math.min(g, 3) * kk; pic[j + 2] += Math.min(bl, 3) * kk;
  if (em > 0) { const m = ((y / SS / LQ | 0) * lw + (x / SS / LQ | 0)) * 3; glow[m] += Math.min(r, 2.5) * em * lk; glow[m + 1] += Math.min(g, 2.5) * em * lk; glow[m + 2] += Math.min(bl, 2.5) * em * lk; }
}
const t1 = Date.now();

// ------------------------------------------------------------------ what floats in the air
const proj = (p) => { const d = sub(p, eye), z = dot(d, F); return z < 0.25 ? null : [W1 / 2 + ox / SS + dot(d, R) / z * foc / SS, H1 / 2 + oy / SS - dot(d, U) / z * foc / SS, z, foc / SS / z]; };
const free = (x, y, z) => { let n = 0; for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) if (Z[(y * SS + j) * W + x * SS + i] < 1 / z) n++; return n * kk; };
const lightAt = (x, y, z, nx, ny, nz, wr) => { const c = aU.map((q, i) => (q + aS[i]) * 0.5); for (const l of lights) { if (l.item) continue; const d = [l.p[0] - x, l.p[1] - y, l.p[2] - z], m = Math.hypot(...d), u = d.map((q) => q / m), ca = -dot(u, l.dir); let q = l.point ? 1 : sst(l.co, l.ci, ca); if (q <= 0) continue; q *= Math.max(0, (dot(u, [nx, ny, nz]) + wr) / (1 + wr)) / (1 + m * m / (l.r * l.r)); if (l.shadow) q *= shade(l, x, y, z, 0.2, 0); for (let i = 0; i < 3; i++) c[i] += l.col[i] * q; } return c; };
const clouds = [...(head.puffs || []), ...(view.puffs || [])].map((p) => ({ p, s: proj(p) })).filter((q) => q.s).sort((a, b) => b.s[2] - a.s[2]);      // [x, y, z, radius, thickness, seed, tint?]
for (const { p, s } of clouds) { const rad = p[3] * s[3]; if (rad < 0.4 || s[0] < -rad || s[0] > W1 + rad || s[1] < -rad || s[1] > H1 + rad) continue;
  const nn = [[0, 0, 1], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]].map(([a, b, c]) => { const v = unit([0, 1, 2].map((i) => R[i] * a + U[i] * b - F[i] * (c || 0.35))); return lightAt(p[0], p[1], p[2], v[0], v[1], v[2], 0.55); });
  const x0 = Math.max(0, Math.floor(s[0] - rad)), x1 = Math.min(W1 - 1, Math.ceil(s[0] + rad)), y0 = Math.max(0, Math.floor(s[1] - rad)), y1 = Math.min(H1 - 1, Math.ceil(s[1] + rad)), sd = p[5] || 0;
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const u = (x + 0.5 - s[0]) / rad, v = -(y + 0.5 - s[1]) / rad, an = Math.atan2(v, u), wob = 1 + 0.10 * Math.sin(an * 3 + sd * 7) + 0.07 * Math.sin(an * 5 + sd * 13), q = (u * u + v * v) * wob * wob; if (q >= 1) continue; const vis = free(x, y, s[2]); if (!vis) continue;
    const al = Math.min(1, (1 - q) * (p[7] || 1.6)) ** 1.5 * p[4] * vis, j = (y * W1 + x) * 3, m = Math.sqrt(1 - q), wx = Math.max(0, u), wX = Math.max(0, -u), wy = Math.max(0, v), wY = Math.max(0, -v), sum = m + wx + wX + wy + wY;
    for (let i = 0; i < 3; i++) { const c = (nn[0][i] * m + nn[1][i] * wx + nn[2][i] * wX + nn[3][i] * wy + nn[4][i] * wY) / sum * (p[6] ? p[6][i] : 0.92) * (view.puffk || 1); pic[j + i] += (c - pic[j + i]) * al; } } }
let ng = 0;
function glint(x, y, sz, col, al, star) { const r = Math.ceil(sz * (star ? 3.4 : 1.2)); for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) { if (i < 0 || j < 0 || i >= W1 || j >= H1) continue; const u = Math.abs(i + 0.5 - x) / sz, v = Math.abs(j + 0.5 - y) / sz, d = Math.hypot(u, v); let s = Math.max(0, 1 - d) ** 1.4; if (star) s += Math.max(0, 1 - (u * 0.30 + v * 4.6)) ** 1.5 * 0.9 + Math.max(0, 1 - (v * 0.30 + u * 4.6)) ** 1.5 * 0.9; if (s <= 0) continue; const m = (j * W1 + i) * 3; for (let q = 0; q < 3; q++) pic[m + q] += col[q] * s * al; const lm = ((j / LQ | 0) * lw + (i / LQ | 0)) * 3; for (let q = 0; q < 3; q++) glow[lm + q] += col[q] * s * al * 0.5 / (LQ * LQ); } }
for (const c of view.crystals || []) { let sd = c.seed || 1; const rnd = () => { sd = (Math.imul(sd, 1664525) + 1013904223) >>> 0; return sd / 4294967296; }, col = hex(c.col || '#EAF4FF');   // snow crystals: they shine where a beam hits them
  for (let i = 0; i < c.n; i++) { const al = c.along ? rnd() : 0, p = c.along ? [0, 1, 2].map((k) => c.along[0][k] + (c.along[1][k] - c.along[0][k]) * al + (rnd() + rnd() - 1) * (c.rad[0] + (c.rad[1] - c.rad[0]) * al)) : [0, 1, 2].map((k) => c.lo[k] + (c.hi[k] - c.lo[k]) * rnd()), a = rnd(), b2 = rnd(), s = proj([p[0], p[1], p[2] + (c.sl || 0) * p[1]]); if (!s || s[0] < 0 || s[1] < 0 || s[0] >= W1 || s[1] >= H1) continue; if (s[2] < (c.near || 2.5) || free(s[0] | 0, s[1] | 0, s[2]) < 0.5) continue;
    if (view.quiet && view.quiet.some((q) => { const o = proj(q.p); return o && Math.hypot(o[0] - s[0], o[1] - s[1]) < q.r * o[3]; })) continue;
    let l = c.min || 0.03; for (const q of beams) l += inBeam(q, p[0], p[1], p[2] + (c.sl || 0) * p[1]) * q.k * (c.k || 1); const sz = Math.max(0.55, c.size * (0.5 + a * a * 1.6) * s[3]) * (W1 / 780 < 1 ? 1 : 1); l = Math.min(1.7, l * (0.3 + b2 * b2 * 1.7)); if (l < 0.04) continue; glint(s[0], s[1], Math.min(sz, 9 * W1 / 780), col, l, !c.plain && b2 > 0.80 && l > 0.45); ng++; } }

// ------------------------------------------------------------------ the shine round everything that is brighter than the picture can show
function blur(src, sg) { const r = Math.ceil(sg * 2.6), ke = []; let s = 0; for (let i = -r; i <= r; i++) { const v = Math.exp(-i * i / 2 / sg / sg); ke.push(v); s += v; } const tmp = new Float32Array(src.length), out = new Float32Array(src.length);
  for (let y = 0; y < lh; y++) for (let x = 0; x < lw; x++) for (let c = 0; c < 3; c++) { let q = 0; for (let i = -r; i <= r; i++) { const X = x + i; if (X >= 0 && X < lw) q += src[(y * lw + X) * 3 + c] * ke[i + r]; } tmp[(y * lw + x) * 3 + c] = q / s; }
  for (let y = 0; y < lh; y++) for (let x = 0; x < lw; x++) for (let c = 0; c < 3; c++) { let q = 0; for (let i = -r; i <= r; i++) { const Y = y + i; if (Y >= 0 && Y < lh) q += tmp[(Y * lw + x) * 3 + c] * ke[i + r]; } out[(y * lw + x) * 3 + c] = q / s; } return out; }
const sc = lh / 420, B = (view.bloom || [[2, 0.5], [7, 0.5], [20, 0.45]]).map(([s, k]) => [blur(glow, s * sc), k]);
const samp = (A, x, y, c) => { const fx = Math.min(lw - 1.001, Math.max(0, (x + 0.5) / LQ - 0.5)), fy = Math.min(lh - 1.001, Math.max(0, (y + 0.5) / LQ - 0.5)), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j; const a = (j * lw + i) * 3 + c; return (A[a] * (1 - u) + A[a + 3] * u) * (1 - v) + (A[a + lw * 3] * (1 - u) + A[a + lw * 3 + 3] * u) * v; };
const flares = (view.flares || []).map((f) => ({ ...f, s: proj(f.p), c: hex(f.col) })).filter((f) => f.s);          // the glare of a lamp bank: a round shine and thin rays

// ------------------------------------------------------------------ the finished picture
const png = (file, A, w, h) => { const raw = Buffer.alloc(h * (1 + w * 3)); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) raw[y * (1 + w * 3) + 1 + x * 3 + c] = A[(y * w + x) * 3 + c]; const crcT = png.t || (png.t = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; })), crc = (b) => { let c = ~0; for (const v of b) c = crcT[(c ^ v) & 255] ^ (c >>> 8); return ~c >>> 0; }, ch = (t, d) => { const l = Buffer.alloc(4), q = Buffer.concat([Buffer.from(t), d]), e = Buffer.alloc(4); l.writeUInt32BE(d.length); e.writeUInt32BE(crc(q)); return Buffer.concat([l, q, e]); }, ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 2; fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', ih), ch('IDAT', zlib.deflateSync(raw, { level: 7 })), ch('IEND', Buffer.alloc(0))])); };
const out = new Uint8Array(W1 * H1 * 3), grey = new Uint8Array(W1 * H1 * 3), ct = G.contrast == null ? 0.16 : G.contrast, st = G.sat == null ? 0.16 : G.sat, ex = G.exp || 1, piv = G.pivot || 0.42;
for (let y = 0; y < H1; y++) for (let x = 0; x < W1; x++) { const j = (y * W1 + x) * 3, c = [0, 0, 0]; for (let i = 0; i < 3; i++) { let v = pic[j + i]; for (const [A, k] of B) v += samp(A, x, y, i) * k; c[i] = v; }
  for (const f of flares) { const u = (x + 0.5 - f.s[0]) / (f.size * f.s[3]), v = (y + 0.5 - f.s[1]) / (f.size * f.s[3]), d = Math.hypot(u, v); let s = Math.exp(-d * d * 5) * 0.75 + 0.20 / (1 + d * d * 22) * Math.max(0, 1 - d / 3.2); if (f.rays && d < 3) { const an = Math.atan2(v, u) + (f.turn || 0), q = Math.abs(Math.cos(an * f.rays / 2)); s += q ** 60 * Math.max(0, 1 - d / 2.2) ** 2 * 0.5; } if (s < 0.002) continue; const hid = f.over == null ? 0.35 : f.over, vis = hid + (1 - hid) * free(x, y, f.s[2] - 1.5); s *= f.k * vis; for (let i = 0; i < 3; i++) c[i] += f.c[i] * s; }
  const vg = G.vig ? 1 - G.vig * sst(0.45, 1.05, Math.hypot((x / W1 - 0.5) * 1.1, (y / H1 - 0.5) * 1.25) * 1.25) : 1;
  let q = c.map((v) => { v *= ex * vg; return srgb(v < 0.7 ? v : 0.7 + 0.3 * (1 - Math.exp(-(v - 0.7) / 0.3))); }); q = q.map((v) => Math.min(1, Math.max(0, piv + (v - piv) * (1 + ct)))); const yy = q[0] * 0.299 + q[1] * 0.587 + q[2] * 0.114;
  for (let i = 0; i < 3; i++) { out[j + i] = Math.round(Math.min(1, Math.max(0, yy + (q[i] - yy) * (1 + st))) * 255); grey[j + i] = Math.round(yy * 255); } }
png(OUT, out, W1, H1); if (arg.grey) png(OUT.replace(/\.png$/, '-grey.png'), grey, W1, H1);
const mk = Object.fromEntries(Object.entries(view.marks || {}).map(([k, p]) => { const s = proj(p); return [k, s ? [+(s[0] / W1).toFixed(3), +(s[1] / H1).toFixed(3), 'px/m ' + s[3].toFixed(0)] : 'behind']; }));
console.log(JSON.stringify({ out: OUT, tris: nT, seen, glints: ng, sec: [(t1 - T0) / 1000, (Date.now() - T0) / 1000], marks: mk }));
