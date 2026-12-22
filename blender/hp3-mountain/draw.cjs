// The summit pictures without a graphics card (no render turn needed). The shading sums are toykit.js's (shade = colour x M + A, light = smoothstep of N.L,
// rim, highlight, haze), after Blender C's preview/soft.cjs on toy/c; new here: the sun's own shadow map, haze by height, lit snow clouds.
//   node draw.cjs <folder with scene.json> <out.png> <W> <H> [supersample] [key=value ...]      grey=1 also writes <out>-grey.png
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4), srgb = (l) => (l <= 0.0031308 ? 12.92 * Math.max(0, l) : 1.055 * l ** (1 / 2.4) - 0.055);
const hexs = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255), hex = (h) => hexs(h).map(lin);
const cl = (x) => (x < 0 ? 0 : x > 1 ? 1 : x), sst = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = (a) => { const l = Math.hypot(...a) || 1; return a.map((q) => q / l); };

function bin(f) { const b = fs.readFileSync(f), n = b.readUInt32LE(4), m = b.readUInt32LE(8), uv = b.readUInt32LE(12); let o = 16; const get = (T, k) => { const r = new T(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + k * 4)); o += k * 4; return r; }; const r = { n, P: get(Float32Array, n * 3), N: get(Float32Array, n * 3), C: get(Float32Array, n * 3) }; if (uv) r.U = get(Float32Array, n * 2); r.I = get(Uint32Array, m); return r; }
function mat(i) {                                                  // turn (y), pitch (x), roll (z), size, place; or rows = 3 x 3 given
  const s = i.size || 1; if (i.R) return { R: i.R.map((r) => r.map((q) => q * s)), T: i.p, s };
  const y = i.turn || 0, x = i.pitch || 0, z = i.roll || 0, a = Math.cos(x), b = Math.sin(x), c = Math.cos(y), d = Math.sin(y), e = Math.cos(z), f = Math.sin(z);
  return { R: [[(c * e + d * f * b) * s, (d * e * b - c * f) * s, a * d * s], [a * f * s, a * e * s, -b * s], [(c * f * b - d * e) * s, (d * f + c * e * b) * s, a * c * s]], T: i.p || [0, 0, 0], s };
}
const move = (m) => { if (!m.at) return m; const { R, T, s } = mat(m.at), P = new Float32Array(m.P.length), N = new Float32Array(m.N.length); for (let i = 0; i < m.n; i++) for (let k = 0; k < 3; k++) { P[i * 3 + k] = R[k][0] * m.P[i * 3] + R[k][1] * m.P[i * 3 + 1] + R[k][2] * m.P[i * 3 + 2] + T[k]; N[i * 3 + k] = (R[k][0] * m.N[i * 3] + R[k][1] * m.N[i * 3 + 1] + R[k][2] * m.N[i * 3 + 2]) / s; } return { ...m, P, N }; };

// ---------- the sun's shadow: three maps, fine round him, coarse far away
class Shadow {
  constructor(sun, c, r, S) { this.d = sun; this.r = r; this.S = S; const a = norm(cross([0, 1, 0], sun)), b = cross(sun, a); this.a = a; this.b = b; this.c = c; this.z = new Float32Array(S * S).fill(-1e9); }
  add(m) { const { a, b, d, c, r, S, z } = this, k = S / 2 / r, q = new Float32Array(m.n * 3);
    for (let i = 0; i < m.n; i++) { const x = m.P[i * 3] - c[0], y = m.P[i * 3 + 1] - c[1], w = m.P[i * 3 + 2] - c[2]; q[i * 3] = (a[0] * x + a[1] * y + a[2] * w) * k + S / 2; q[i * 3 + 1] = (b[0] * x + b[1] * y + b[2] * w) * k + S / 2; q[i * 3 + 2] = d[0] * x + d[1] * y + d[2] * w; }
    for (let t = 0; t < m.I.length; t += 3) { const A = m.I[t] * 3, B = m.I[t + 1] * 3, C = m.I[t + 2] * 3, ax = q[A], ay = q[A + 1], bx = q[B], by = q[B + 1], cx = q[C], cy = q[C + 1], ar = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (Math.abs(ar) < 1e-9) continue;
      const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(S - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(S - 1, Math.floor(Math.max(ay, by, cy) - 0.5)); if (x1 < x0 || y1 < y0) continue;
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const px = x + 0.5, py = y + 0.5, u = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / ar, v = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / ar, w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue; const h = u * q[A + 2] + v * q[B + 2] + w * q[C + 2], i = y * S + x; if (h > z[i]) z[i] = h; } } }
  at(x, y, w, bias) {                                             // -> 0 shade .. 1 sun, soft; -1 = not on this map. The edge gets softer the farther the thing that throws it
    const { a, b, d, c, r, S, z } = this; x -= c[0]; y -= c[1]; w -= c[2]; const k = S / 2 / r, u = (a[0] * x + a[1] * y + a[2] * w) * k + S / 2, v = (b[0] * x + b[1] * y + b[2] * w) * k + S / 2, h = d[0] * x + d[1] * y + d[2] * w + bias; if (u < 14 || v < 14 || u > S - 15 || v > S - 15) return -1;
    let far = 0, nf = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const q = z[(Math.floor(v) + j * 3) * S + Math.floor(u) + i * 3] - h; if (q > 0) { far += q; nf++; } } if (!nf) return 1; far /= nf;
    const R = Math.min(12, Math.max(1.4, (0.03 + far * 0.022) * k)); let s = 0, n = 0; for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) { if (i * i + j * j > 10) continue; const X = u + i * R / 3 - 0.5, Y = v + j * R / 3 - 0.5, X0 = Math.floor(X), Y0 = Math.floor(Y), fx = X - X0, fy = Y - Y0, t = (p, o) => (z[(Y0 + o) * S + X0 + p] > h ? 0 : 1); s += (t(0, 0) * (1 - fx) + t(1, 0) * fx) * (1 - fy) + (t(0, 1) * (1 - fx) + t(1, 1) * fx) * fy; n++; } return s / n; }
}

// ---------- noise for the clouds
const NS = 256, NT = (() => { const o = new Float32Array(NS * NS); let sd = 7; const rnd = () => ((sd = (sd * 16807) % 2147483647) / 2147483647); let amp = 1, tot = 0; for (let f = 4; f <= 64; f *= 2) { const g = Array.from({ length: f * f }, rnd); for (let y = 0; y < NS; y++) for (let x = 0; x < NS; x++) { const X = x / NS * f, Y = y / NS * f, i = Math.floor(X), j = Math.floor(Y), a = X - i, b = Y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), G = (p, q) => g[((j + q) % f) * f + ((i + p) % f)]; o[y * NS + x] += amp * ((G(0, 0) * (1 - u) + G(1, 0) * u) * (1 - v) + (G(0, 1) * (1 - u) + G(1, 1) * u) * v); } tot += amp; amp *= 0.55; } let lo = 9, hi = -9; for (const v of o) { lo = Math.min(lo, v); hi = Math.max(hi, v); } return o.map((v) => (v - lo) / (hi - lo)); })();
const nt = (x, y) => { x = ((x % 1) + 1) % 1 * NS; y = ((y % 1) + 1) % 1 * NS; const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, g = (p, q) => NT[((j + q) % NS) * NS + (i + p) % NS]; return (g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b; };

const KIND = { snow: 0, rock: 1, body: 2, far: 3, ice: 4, cloud: 5 };
function main() {
  const [, , src, file, W0, H0, SS = '1', ...A] = process.argv, opt = Object.fromEntries(A.map((q) => q.split('='))), W = +W0, H = +H0, S = +SS;
  const sc = JSON.parse(fs.readFileSync(path.join(src, opt.scene || 'scene.json'), 'utf8')), L = sc.light, cam = { ...sc.cam }; for (const q of ['pitch', 'yaw', 'roll', 'fov']) if (opt[q] != null) cam[q] = +opt[q];
  const D2 = Math.PI / 180, cy = Math.cos(cam.yaw * D2), sy = Math.sin(cam.yaw * D2), cp = Math.cos(cam.pitch * D2), sp = Math.sin(cam.pitch * D2), F = [sy * cp, -sp, cy * cp]; let R = [-cy, 0, sy], U = cross(R, F); { const c = Math.cos(cam.roll * D2), s = Math.sin(cam.roll * D2), R2 = R.map((r, i) => r * c + U[i] * s); U = U.map((u, i) => u * c - R[i] * s); R = R2; }
  const f = 1 / Math.tan(cam.fov * D2 / 2), E = cam.p, sun = norm(L.sun), as = W / H;
  const only = opt.only && new RegExp(opt.only), hide = opt.hide && new RegExp(opt.hide);
  const ms = sc.meshes.filter((m) => (!only || only.test(m.file)) && (!hide || !hide.test(m.file))).map((m) => move({ ...bin(path.join(src, m.file)), ...m, k: KIND[m.kind] })); let tris = {}; for (const m of ms) { const g = m.group || m.file; tris[g] = (tris[g] || 0) + m.I.length / 3; }
  const T = sc.tex && (() => { const b = fs.readFileSync(path.join(src, sc.tex)), w = b.readUInt32LE(0), h = b.readUInt32LE(4), t = new Float32Array(256).map((_, i) => lin(i / 255)); return { w, h, b, t }; })();
  const maps = (sc.shadow || []).map((q) => { const s = new Shadow(sun, q.c, q.r, q.S); for (const m of ms) if (m.shadow !== false && m.k !== 3) s.add(m); return s; });
  // the haze: its colour depends on how high the look goes and how near the sun it is
  const HZ = L.haze.map(([e, c]) => [e, hex(c)]), glow = hex(L.glow || '#ffd894'), hz = (e, q) => { let i = 0; while (i < HZ.length - 2 && e > HZ[i + 1][0]) i++; const t = sst(HZ[i][0], HZ[i + 1][0], e), g = (L.glowK || 0) * Math.max(0, q) ** (L.glowP || 6); return [0, 1, 2].map((c) => { const v = HZ[i][1][c] + (HZ[i + 1][1][c] - HZ[i][1][c]) * t; return v + (glow[c] - v) * Math.min(1, g); }); };
  const rim = hex('#ffedc7'), sunC = L.sunC, M = L.M, AA = L.A, rose = L.rose || [0, 0, 0], FL = norm(L.fill || [0, 1, 0]), FK = L.fillK || 0;
  const CR = (L.cloudRamp || ['#fff1d4', '#e6d2d6', '#9793d0', '#5a55a6']).map(hex), cramp = (t) => { t = cl(t) * 3; const i = Math.min(2, Math.floor(t)), k = t - i, a = CR[3 - i], b = CR[2 - i]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; };
  const out = new Float32Array(W * H * 3), zd = new Float32Array(W * H), BH = Math.max(64, Math.ceil(H / (S > 1 ? 6 : 1)));
  const vs = ms.map((m) => { const V = new Float32Array(m.n * 3); for (let i = 0; i < m.n; i++) { const x = m.P[i * 3] - E[0], y = m.P[i * 3 + 1] - E[1], z = m.P[i * 3 + 2] - E[2]; V[i * 3] = (R[0] * x + R[1] * y + R[2] * z) * f / as; V[i * 3 + 1] = (U[0] * x + U[1] * y + U[2] * z) * f; V[i * 3 + 2] = F[0] * x + F[1] * y + F[2] * z; } return V; });
  for (let band = 0; band < H; band += BH) {
    const h0 = band * S, hh = Math.min(BH, H - band) * S, w = W * S, zb = new Float32Array(w * hh).fill(1e9), g = new Float32Array(w * hh * 6), kb = new Uint8Array(w * hh), NZ = 0.15, FH = H * S, hasC = ms.some((m) => m.k === 5), z2 = hasC && new Float32Array(w * hh).fill(1e9), g2 = hasC && new Float32Array(w * hh * 4);
    ms.forEach((m, mi) => { const V = vs[mi], { N, C, I, U: UV, k } = m, tint = m.tint || [1, 1, 1];
      const at = (i) => { const r = [V[i * 3], V[i * 3 + 1], V[i * 3 + 2], N[i * 3], N[i * 3 + 1], N[i * 3 + 2], C[i * 3] * tint[0], C[i * 3 + 1] * tint[1], C[i * 3 + 2] * tint[2]]; if (UV) r.push(UV[i * 2], UV[i * 2 + 1]); return r; }, cut = (a, b) => { const t = (NZ - a[2]) / (b[2] - a[2]); return a.map((q, i) => q + (b[i] - q) * t); };
      for (let t = 0; t < I.length; t += 3) { const za = V[I[t] * 3 + 2], z1 = V[I[t + 1] * 3 + 2], z2 = V[I[t + 2] * 3 + 2]; if (za < NZ && z1 < NZ && z2 < NZ) continue;
        if (za > NZ && z1 > NZ && z2 > NZ) { const ya = V[I[t] * 3 + 1] / za, yb = V[I[t + 1] * 3 + 1] / z1, yc = V[I[t + 2] * 3 + 1] / z2, top = (0.5 - Math.max(ya, yb, yc) * 0.5) * FH, bot = (0.5 - Math.min(ya, yb, yc) * 0.5) * FH; if (bot < h0 || top > h0 + hh) continue; tri(at(I[t]), at(I[t + 1]), at(I[t + 2])); continue; }
        const q = [at(I[t]), at(I[t + 1]), at(I[t + 2])], o = []; for (let i = 0; i < 3; i++) { const a = q[i], b = q[(i + 1) % 3]; if (a[2] > NZ) o.push(a); if ((a[2] > NZ) !== (b[2] > NZ)) o.push(cut(a, b)); } for (let i = 1; i < o.length - 1; i++) tri(o[0], o[i], o[i + 1]); }
      function tri(a, b, c) {
        const ax = (a[0] / a[2] * 0.5 + 0.5) * w, ay = (0.5 - a[1] / a[2] * 0.5) * FH - h0, bx = (b[0] / b[2] * 0.5 + 0.5) * w, by = (0.5 - b[1] / b[2] * 0.5) * FH - h0, cx = (c[0] / c[2] * 0.5 + 0.5) * w, cy = (0.5 - c[1] / c[2] * 0.5) * FH - h0, ar = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (ar >= -1e-9) return;
        const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(w - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(hh - 1, Math.floor(Math.max(ay, by, cy) - 0.5)), ia = 1 / a[2], ib = 1 / b[2], ic = 1 / c[2];
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const px = x + 0.5, py = y + 0.5, u = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / ar, v = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / ar, q = 1 - u - v; if (u < 0 || v < 0 || q < 0) continue; const z = 1 / (u * ia + v * ib + q * ic), i = y * w + x; if (k === 5) { if (z >= z2[i]) continue; z2[i] = z; const pa = u * ia * z, pb = v * ib * z, pc = q * ic * z; for (let e = 0; e < 4; e++) g2[i * 4 + e] = a[3 + e] * pa + b[3 + e] * pb + c[3 + e] * pc; continue; } if (z >= zb[i]) continue; zb[i] = z; kb[i] = k; const pa = u * ia * z, pb = v * ib * z, pc = q * ic * z, j = i * 6;
          g[j] = a[3] * pa + b[3] * pb + c[3] * pc; g[j + 1] = a[4] * pa + b[4] * pb + c[4] * pc; g[j + 2] = a[5] * pa + b[5] * pb + c[5] * pc;
          if (UV && T) { const X = cl(a[9] * pa + b[9] * pb + c[9] * pc) * (T.w - 1), Y = cl(a[10] * pa + b[10] * pb + c[10] * pc) * (T.h - 1), o = 8 + (Math.round(Y) * T.w + Math.round(X)) * 3; for (let e = 0; e < 3; e++) g[j + 3 + e] = T.t[T.b[o + e]] * tint[e]; }
          else { g[j + 3] = a[6] * pa + b[6] * pb + c[6] * pc; g[j + 4] = a[7] * pa + b[7] * pb + c[7] * pc; g[j + 5] = a[8] * pa + b[8] * pb + c[8] * pc; } }
      } });
    for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x, u = ((x + 0.5) / w * 2 - 1) / f * as, v = (1 - (y + h0 + 0.5) / FH * 2) / f, rx = F[0] + R[0] * u + U[0] * v, ry = F[1] + R[1] * u + U[1] * v, rz = F[2] + R[2] * u + U[2] * v, rl = Math.hypot(rx, ry, rz), D = zb[i], e = ry / rl, q = (rx * sun[0] + ry * sun[1] + rz * sun[2]) / rl, hc = hz(e, q), o = (Math.floor(y / S) + band) * W + Math.floor(x / S), W2 = 1 / S / S; let col;
      zd[o] += Math.min(D, 1e5) * W2;
      if (D > 1e8) col = hc;
      else {
        let nx = g[i * 6], ny = g[i * 6 + 1], nz = g[i * 6 + 2]; const nl0 = Math.hypot(nx, ny, nz) || 1; nx /= nl0; ny /= nl0; nz /= nl0; const b0 = g[i * 6 + 3], b1 = g[i * 6 + 4], b2 = g[i * 6 + 5], b = [b0, b1, b2], K = kb[i], X = E[0] + rx * D, Y = E[1] + ry * D, Z = E[2] + rz * D, Vx = -rx / rl, Vy = -ry / rl, Vz = -rz / rl;
        if (K === 3) col = [b0, b1, b2];                                       // (the far world is painted: its light is already in its colours)
        else {
          const nl = nx * sun[0] + ny * sun[1] + nz * sun[2]; let sh = 1; if (nl > -0.25) { for (const s of maps) { const o = 0.02 + s.r / s.S * 5, r = s.at(X + nx * o, Y + ny * o, Z + nz * o, o * 0.6); if (r >= 0) { sh = r; break; } } }
          const wrap = K === 0 ? sst(-0.22, 0.62, nl) : sst(-0.15, 0.55, nl); let lit = wrap * sh; const fr = 1 - cl(nx * Vx + ny * Vy + nz * Vz), up = (0.90 + 0.14 * ny) * (K === 1 ? 1 - FK * 0.5 + FK * Math.max(0, nx * FL[0] + ny * FL[1] + nz * FL[2]) * 1.5 : 1); col = [0, 0, 0];
          const gx = Math.max(0, b1 - Math.max(b0, b2)), rr = Math.max(0, b0 - Math.max(b1, b2)), wl = Math.min(b0, b1, b2) * cl((b0 - b2) * 3), G = [-0.22, 0.18, 0.08], Q = [0.13 * Math.min(1, b0 * 1.6 - 0.35), -0.035, -0.02], WL = K === 2 ? [0.11, 0.085, -0.17] : [0, 0, 0], hi = 0.22 * sst(0.8, 1, nl), rk = [0.05, 0.16, 0.30, 0, 0.3][K] * sst(0.5, 1, fr) ** 2 * cl(ny + 0.4);
          const hx = sun[0] + Vx, hy = sun[1] + Vy, hzz = sun[2] + Vz, hl = Math.hypot(hx, hy, hzz), nh = Math.max(0, (nx * hx + ny * hy + nz * hzz) / hl), spc = K === 0 ? 0.10 * nh ** 26 : K === 1 ? 0.10 * nh ** 14 : K === 4 ? 0.6 * nh ** 60 : 0.10 * nh ** 18;
          for (let c = 0; c < 3; c++) { const s = Math.max(0, b[c] * M[c] + AA[c] * (K === 1 ? 0.45 : 1) + gx * G[c] + rr * Q[c] + wl * WL[c]) * up, su = (b[c] + (b[c] * 0.92 + [0.154, 0.17, 0.07][c] - b[c]) * hi) * sunC[c]; col[c] = s + (su - s) * lit; if (K === 0) col[c] += rose[c] * 4 * lit * (1 - lit) * b[c]; col[c] += rk * rim[c] * (0.35 + 0.65 * sst(0, 0.5, b[c])) * (0.4 + 0.6 * sh) + spc * lit * sunC[c]; }
          if (K === 0 && D < 14 && lit > 0.4) { const s = 0.021, a = Math.floor(X / s), c = Math.floor(Z / s), d = Math.floor(Y / s), r = Math.sin(a * 127.1 + c * 311.7 + d * 74.7) * 43758.5453, t = r - Math.floor(r); if (t > 0.9975) for (let q = 0; q < 3; q++) col[q] += 0.35 * lit; }
        }
        const tt = (L.fogK || 1) * (1 - Math.exp(-Math.max(0, D * rl - L.fog[0]) / L.fog[1] * (L.mist ? 1 + L.mist[2] * sst(L.mist[0], L.mist[1], Y) : 1))); for (let c = 0; c < 3; c++) col[c] += (hc[c] - col[c]) * tt;
      }
      if (hasC && z2[i] < 1e8 && z2[i] < D) {                          // the powder cloud: light sinks into it, its rim is thin
        const D3 = z2[i]; let nx = g2[i * 4], ny = g2[i * 4 + 1], nz = g2[i * 4 + 2]; const A = g2[i * 4 + 3], l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const X = E[0] + rx * D3, Y = E[1] + ry * D3, Z = E[2] + rz * D3, nl = nx * sun[0] + ny * sun[1] + nz * sun[2], ndv = -(nx * rx + ny * ry + nz * rz) / rl;
        let sh = 1; for (const s of maps) { const r = s.at(X + nx * 0.12, Y + ny * 0.12, Z + nz * 0.12, 0.05); if (r >= 0) { sh = r; break; } }
        const lit = sst(-0.35, 0.75, nl) * (0.25 + 0.75 * sh), c5 = cramp(0.10 + 0.12 * ny + 0.34 * A + 0.62 * lit * (0.45 + 0.55 * A) + 0.22 * sst(0.55, 0, ndv) * Math.max(0, q + 0.3)), al = sst(0.03, 0.42, ndv) * sst(0, 0.45, (D - D3) * rl) * sst(0.4, 1.4, D3), t = (L.fogK || 1) * (1 - Math.exp(-Math.max(0, D3 * rl - L.fog[0]) / L.fog[1])); for (let c = 0; c < 3; c++) col[c] += (c5[c] + (hc[c] - c5[c]) * t - col[c]) * al; if (al > 0.5) zd[o] += (D3 - Math.min(D, 1e5)) * W2;
      }
      for (let c = 0; c < 3; c++) out[o * 3 + c] += srgb(Math.min(1.2, col[c])) * W2;
    }
  }
  // ---------- clouds of snow: soft lit balls with a torn edge, far ones first. sh = how much sun reaches this one (0..1)
  const pr = (p) => { const d = [p[0] - E[0], p[1] - E[1], p[2] - E[2]]; return [dot(R, d), dot(U, d), dot(F, d)]; }, PC = (L.cloud || ['#fff1d6', '#e6d3d8', '#9f9ad4', '#6661b0']).map(hexs), ramp = (t) => { t = cl(t) * 3; const i = Math.min(2, Math.floor(t)), k = sst(0, 1, t - i), a = PC[3 - i], b = PC[2 - i]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; };
  const sv = [dot(R, sun), dot(U, sun), dot(F, sun)], uv = [R[1], U[1], F[1]], PF = opt.puffs === '0' ? [] : (sc.puffs || []).map((b) => ({ ...b, v: pr(b.p) })).filter((b) => b.v[2] > 0.35).sort((a, b) => b.v[2] - a.v[2]);
  for (const b of PF) {
    const [px, py, z] = b.v, sx = (px * f / as / z * 0.5 + 0.5) * W, syy = (0.5 - py * f / z * 0.5) * H, Rr = b.r * f / z * H / 2, st = b.st || 1; if (sx + Rr * st < 0 || sx - Rr * st > W || syy + Rr * st < 0 || syy - Rr * st > H || Rr < 0.3) continue;
    let ca = Math.cos(b.a || 0), sa = Math.sin(b.a || 0); if (b.d) { const q = pr([b.p[0] + b.d[0] * 0.05, b.p[1] + b.d[1] * 0.05, b.p[2] + b.d[2] * 0.05]), dx = q[0] / q[2] - px / z, dy = -(q[1] / q[2] - py / z), l = Math.hypot(dx, dy) || 1; ca = dx / l; sa = dy / l; }
    const near = sst(0.35, 1.1, z), X0 = Math.max(0, Math.floor(sx - Rr * st)), X1 = Math.min(W - 1, Math.ceil(sx + Rr * st)), Y0 = Math.max(0, Math.floor(syy - Rr * st)), Y1 = Math.min(H - 1, Math.ceil(syy + Rr * st)), seed = b.seed || 0, nf = b.nf || 0.42, er = b.er ?? 0.55, C1 = b.c && hexs(b.c), C2 = b.c2 && hexs(b.c2);
    for (let y = Y0; y <= Y1; y++) for (let x = X0; x <= X1; x++) { const dx = (x + 0.5 - sx) / Rr, dy = (y + 0.5 - syy) / Rr, u = (dx * ca + dy * sa) / st, v = -dx * sa + dy * ca, r2 = u * u + v * v; if (r2 >= 1) continue; const n = y * W + x, soft = cl((zd[n] - z + b.r * 0.55) / (b.r * 0.8)); if (soft <= 0) continue;
      const tx = u * nf + seed * 0.371, ty = v * nf + seed * 0.713, n0 = nt(tx, ty), r = Math.sqrt(r2), al = b.k * sst(0, b.sf || 0.42, 1 - r - er * (n0 - 0.18) * (0.25 + r)) * soft * near; if (al <= 0.003) continue; let c;
      if (C1) { const t = cl(0.5 + 0.5 * (-dy)); c = [0, 1, 2].map((q) => C2[q] + (C1[q] - C2[q]) * t); }
      else { const ee = 0.012, bx = (nt(tx + ee, ty) - n0) / ee, by = (nt(tx, ty + ee) - n0) / ee, h = Math.sqrt(1 - r2) + 0.12, gx = u - bx * 0.16, gy = v - by * 0.16, wx = gx * ca - gy * sa, wy = gx * sa + gy * ca, l = Math.hypot(wx, wy, h), N3 = [wx / l, -wy / l, -h / l], d = N3[0] * sv[0] + N3[1] * sv[1] + N3[2] * sv[2], up = N3[0] * uv[0] + N3[1] * uv[1] + N3[2] * uv[2]; const crease = 0.75 + 0.5 * (n0 - 0.4);
        c = ramp((b.sh ?? 1) * (0.62 * sst(-0.45, 0.75, d) + 0.30 * sst(0.5, 1, r) * Math.max(0, sv[2] + 0.35)) * crease * 1.05 + 0.20 + 0.13 * up + (b.lift || 0)); const D = Math.hypot(px, py, z), tt = (L.fogK || 1) * (1 - Math.exp(-Math.max(0, D - L.fog[0]) / L.fog[1])); if (tt > 0.01) { const hc = hz(-0.4, 0).map(srgb); c = c.map((q, i) => q + (hc[i] - q) * tt); } }
      for (let q = 0; q < 3; q++) out[n * 3 + q] += (c[q] - out[n * 3 + q]) * al; }
  }
  // ---------- the guide's Adventure grade: contrast, colour, blue in the darks and gold in the lights, a slight vignette
  const con = 1 + (L.contrast || 0), sat = 1 + (L.sat || 0), spl = L.split || 0, vg = L.vig || 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 3; let a = [out[i], out[i + 1], out[i + 2]]; const l = a[0] * 0.3 + a[1] * 0.55 + a[2] * 0.15, lo = 1 - sst(0.1, 0.5, l), hi = sst(0.5, 0.95, l), q = ((x / W - 0.5) ** 2 + (y / H - 0.5) ** 2) * 2; for (let c = 0; c < 3; c++) { let v = l + (a[c] - l) * sat; v = (v - 0.52) * con + 0.52 + spl * ([-0.02, -0.012, 0.055][c] * lo + [0.04, 0.018, -0.045][c] * hi); out[i + c] = cl(v * (1 - vg * q)); } }
  png(file, W, H, out); if (opt.grey) { const o = new Float32Array(out.length); for (let i = 0; i < o.length; i += 3) o[i] = o[i + 1] = o[i + 2] = srgb(lin(out[i]) * 0.2126 + lin(out[i + 1]) * 0.7152 + lin(out[i + 2]) * 0.0722); png(file.replace(/\.png$/, '-grey.png'), W, H, o); }
  console.log(path.basename(file), 'triangles', Math.round(Object.values(tris).reduce((a, b) => a + b, 0)), JSON.stringify(tris), 'puffs', PF.length, 'MB', Math.round(process.memoryUsage().rss / 1e6));
}
function png(file, W, H, rgb) {
  const T = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; }), crc = (b) => { let c = 0xffffffff; for (const x of b) c = T[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }, ch = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), c = Buffer.alloc(4); l.writeUInt32BE(d.length); c.writeUInt32BE(crc(b)); return Buffer.concat([l, b, c]); };
  const h = Buffer.alloc(13); h.writeUInt32BE(W, 0); h.writeUInt32BE(H, 4); h[8] = 8; h[9] = 2; const raw = Buffer.alloc((W * 3 + 1) * H); for (let y = 0; y < H; y++) for (let x = 0; x < W * 3; x++) raw[y * (W * 3 + 1) + 1 + x] = Math.round(255 * cl(rgb[y * W * 3 + x]));
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', h), ch('IDAT', zlib.deflateSync(raw)), ch('IEND', Buffer.alloc(0))]));
}
main();
