// TINY TEAM 2 · hundreds of small things that roll and scatter (Coder 2, 23 Dec 2026). Pure numbers, no picture: runs in Node too (tests/crumbs.test.mjs). The picture is scatter.js
// Everything is a ball with its own size. They lie asleep until somebody runs through, twirls or lands near them; they bounce, roll down ramps, push each other and fall asleep again.
//   const C = makeCrumbs(W, { max: 600, awake: 300, weight: 1, deep: -9 });      W = the solids of phys.js
//   C.put(x, y, z, r)  -> its number      C.step(dt, people)  people = [{ pos, vel, ground, out, twirl }]      C.blast({ x, y, z }, radius, speed)      C.pull({ x, y, z }, radius, speed, dt)  they come nearer
//   C.weight = 1 as on the ground, 0 = they hang in the air and drift home softly (C.rise = metres higher than home), anything between = the moon
const cl = (v, a, b) => (v < a ? a : v > b ? b : v), CELL = 2;
export function makeCrumbs(W, o = {}) {
  const N = o.max || 600, f = () => new Float32Array(N), X = f(), Y = f(), Z = f(), VX = f(), VY = f(), VZ = f(), R = f(), HX = f(), HY = f(), HZ = f(), FY = f(), NAP = f(), GONE = f(), Q = new Float32Array(N * 4), UP = new Uint8Array(N), next = new Int32Array(N), H = 1024, head = new Int32Array(H);
  const C = { n: 0, N, X, Y, Z, R, Q, FY, UP, GONE, awake: 0, most: o.awake || 300, weight: o.weight ?? 1, rise: 0, deep: o.deep ?? -9, hits: 0, moved: true };
  let rm = 0.1, seed = 7, cells = new Map(), live = [], age = 9, solids = -1; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), last = [];
  C.put = (x, y, z, r = 0.1) => { if (C.n >= N) return -1; const i = C.n++; X[i] = HX[i] = x; Y[i] = HY[i] = y; Z[i] = HZ[i] = z; R[i] = r; rm = Math.max(rm, r); FY[i] = -99; UP[i] = 1; const a = rnd() * 6.283, u = rnd() * 2 - 1, k = Math.sqrt(1 - u * u); Q[i * 4] = k * Math.cos(a) * 0.7; Q[i * 4 + 1] = u * 0.7; Q[i * 4 + 2] = k * Math.sin(a) * 0.7; Q[i * 4 + 3] = 0.714; return i; };
  C.wake = (i) => { if (!UP[i]) { UP[i] = 1; NAP[i] = 0; } };
  C.stir = () => { for (let i = 0; i < C.n; i++) C.wake(i); };   // (the floor under them has changed: all look again)

  // which solids are near a place: squares of 2 m. What moves is asked separately
  const key = (x, z) => Math.floor(x / CELL) * 4096 + Math.floor(z / CELL);
  const sort = () => { const old = new Map(live.map((s) => [s, 1])); cells = new Map(); live = []; for (const s of W.S) { if (!s.solid) continue; const m = s._cx != null && (s._cx !== s.x || s._cy !== s.y || s._cz !== s.z || s._ca !== s.yaw); s._cx = s.x; s._cy = s.y; s._cz = s.z; s._ca = s.yaw; if (s.path || m || (old.has(s) && (s._idle = (s._idle || 0) + 1) < 6)) { if (m) s._idle = 0; live.push(s); continue; }
    const e = (s.kind === 'cyl' ? s.r : Math.abs(s.w / 2 * s.c) + Math.abs(s.d / 2 * s.s)) + rm, g = (s.kind === 'cyl' ? s.r : Math.abs(s.w / 2 * s.s) + Math.abs(s.d / 2 * s.c)) + rm; for (let a = Math.floor((s.x - e) / CELL); a <= Math.floor((s.x + e) / CELL); a++) for (let b = Math.floor((s.z - g) / CELL); b <= Math.floor((s.z + g) / CELL); b++) { const k = a * 4096 + b; let l = cells.get(k); if (!l) cells.set(k, l = []); l.push(s); } } solids = W.S.length; age = 0; };

  const jolt = (i, vx, vy, vz) => { VX[i] += vx; VY[i] += vy; VZ[i] += vz; C.wake(i); };
  C.blast = (p, rad, v = 5) => { let n = 0; for (let i = 0; i < C.n; i++) { if (GONE[i]) continue; const dx = X[i] - p.x, dy = Y[i] - p.y, dz = Z[i] - p.z, d = Math.hypot(dx, dy * 0.7, dz); if (d > rad || Math.abs(dy) > rad) continue; const k = v * (1 - d / rad * 0.75) * (0.75 + 0.5 * rnd()), e = Math.max(0.05, Math.hypot(dx, dz)); jolt(i, dx / e * k, k * (C.weight ? 0.55 : 0.2), dz / e * k); n++; } return n; };
  C.pull = (p, rad, v, dt) => { for (let i = 0; i < C.n; i++) { if (GONE[i]) continue; const dx = p.x - X[i], dy = p.y - Y[i], dz = p.z - Z[i], d = Math.hypot(dx, dy, dz); if (d > rad || d < 0.05) continue; const k = v * dt * 6 / d; jolt(i, dx * k - VX[i] * dt * 3, dy * k + 12 * C.weight * dt, dz * k - VZ[i] * dt * 3); } };

  // one solid: he lies on it, or it pushes him aside
  function touch(i, s, y0) {
    const r = R[i], top = W.over(s, X[i], Z[i], s.kind === 'ramp' ? 0 : r * 0.3);
    if (top != null && Y[i] - r < top && y0 - r > top - Math.max(0.12, r * 1.2) && top > FY[i]) { FY[i] = top; ON = s; return; }
    if (Y[i] - r * 0.3 >= s.y + s.h || Y[i] + r <= s.y || (s.kind === 'ramp' && top != null && Y[i] - r > top - 0.12)) return;
    const dx = X[i] - s.x, dz = Z[i] - s.z; let nx = 0, nz = 0, deep = 0;
    if (s.kind === 'cyl') { const d = Math.hypot(dx, dz) || 0.01; deep = s.r + r - d; if (deep <= 0) return; nx = dx / d; nz = dz / d; }
    else { const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c, ex = s.w / 2 + r - Math.abs(lx), ez = s.d / 2 + r - Math.abs(lz); if (ex <= 0 || ez <= 0) return; let a = 0, b = 0; if (ex < ez) { a = Math.sign(lx) || 1; deep = ex; } else { b = Math.sign(lz) || 1; deep = ez; } nx = a * s.c + b * s.s; nz = -a * s.s + b * s.c; }
    deep = Math.min(deep, 0.25); X[i] += nx * deep; Z[i] += nz * deep; const v = VX[i] * nx + VZ[i] * nz; if (v < 0) { VX[i] -= nx * v * 1.5; VZ[i] -= nz * v * 1.5; if (v < -1.5) C.hits++; }
  }
  let ON = null; const spin = (i, ax, az, a) => { if (a < 1e-5) return; const h = a / 2, s = Math.sin(h), c = Math.cos(h), k = i * 4, x = Q[k], y = Q[k + 1], z = Q[k + 2], w = Q[k + 3], qx = ax * s, qz = az * s; let A = c * x + qx * w - qz * y, B = c * y + qz * x - qx * z, D = c * z + qx * y + qz * w, E = c * w - qx * x - qz * z; const n = 1 / Math.hypot(A, B, D, E); Q[k] = A * n; Q[k + 1] = B * n; Q[k + 2] = D * n; Q[k + 3] = E * n; };

  C.step = (dt, people = []) => {
    dt = Math.min(dt, 0.1); if (dt <= 0 || !C.n) return; C.hits = 0; age += dt; if (age > 0.5 || solids !== W.S.length) { const was = solids; sort(); if (was >= 0 && was !== solids) C.stir(); }
    people.forEach((p, w) => { const l = last[w] || (last[w] = { tw: p.twirl || 0, air: false, vy: 0, x: p.pos.x, z: p.pos.z }); if (p.out) { l.air = false; l.tw = p.twirl || 0; return; } if ((p.twirl || 0) !== l.tw) { l.tw = p.twirl || 0; C.blast({ x: p.pos.x, y: p.pos.y + 0.3, z: p.pos.z }, 2, 5.5); } if (!p.ground) { l.air = true; l.vy = Math.max(0, -p.vel.y); } else if (l.air) { l.air = false; if (l.vy > 4) C.blast({ x: p.pos.x, y: p.pos.y, z: p.pos.z }, 0.9 + l.vy * 0.09, l.vy * 0.45); } });
    const n = dt > 0.024 ? 2 : 1; for (let k = 0; k < n; k++) go(dt / n, people);
  };
  function go(dt, people) {
    const w = C.weight, fly = w <= 0, hush = C.awake > C.most ? 0.7 : 0.1; let up = 0;
    head.fill(-1); const hs = (a, b) => ((a * 73856093) ^ (b * 19349663)) & (H - 1), S = rm * 2.02; for (let i = 0; i < C.n; i++) { if (GONE[i]) continue; const h = hs(Math.floor(X[i] / S), Math.floor(Z[i] / S)); next[i] = head[h]; head[h] = i; }
    // whoever runs through them
    for (const p of people) { if (p.out) continue; const px = p.pos.x, py = p.pos.y, pz = p.pos.z, sp = Math.hypot(p.vel.x, p.vel.z), rad = fly ? 0.9 : 0.36; for (let i = 0; i < C.n; i++) { const dx = X[i] - px, dz = Z[i] - pz, m = rad + R[i]; if (dx > m || dx < -m || dz > m || dz < -m || GONE[i]) continue; const dy = Y[i] - py; if (dy < -0.15 || dy > 1.6) continue; const d = Math.hypot(dx, dz) || 0.01; if (d > m) continue; const nx = dx / d, nz = dz / d;
      if (fly) { const k = (m - d) * 60 * dt / (d + 0.1); jolt(i, dx * k + p.vel.x * dt * 3, (dy - 0.8) * k * 0.5, dz * k + p.vel.z * dt * 3); continue; }
      X[i] = px + nx * m; Z[i] = pz + nz * m; const v = (VX[i] - p.vel.x) * nx + (VZ[i] - p.vel.z) * nz; if (v < 0) { const k = -v * (1.25 + 0.35 * rnd()); jolt(i, nx * k, sp > 1.5 ? Math.min(2.6, sp * (0.12 + 0.4 * rnd() * rnd())) : 0, nz * k); if (sp > 1.5) C.hits++; } else C.wake(i); } }
    for (let i = 0; i < C.n; i++) {
      if (GONE[i]) { GONE[i] -= dt; if (GONE[i] <= 0) { let near = false; for (const p of people) if (Math.hypot(p.pos.x - HX[i], p.pos.z - HZ[i]) < 3.5) near = true; if (near) { GONE[i] = 0.5; continue; } GONE[i] = 0; X[i] = HX[i]; Y[i] = HY[i] + 0.5; Z[i] = HZ[i]; VX[i] = VY[i] = VZ[i] = 0; FY[i] = -99; UP[i] = 1; NAP[i] = 0; } continue; }   // (he fell into the sky: later he is back at his place, when nobody stands there)
      if (fly) { const k = Math.exp(-1.1 * dt); VX[i] = VX[i] * k + (HX[i] - X[i]) * 0.5 * dt; VY[i] = VY[i] * k + (HY[i] + C.rise - Y[i]) * 0.5 * dt; VZ[i] = VZ[i] * k + (HZ[i] - Z[i]) * 0.5 * dt; X[i] += VX[i] * dt; Y[i] += VY[i] * dt; Z[i] += VZ[i] * dt; const v = Math.hypot(VX[i], VZ[i]); if (v > 0.001) spin(i, VZ[i] / v, -VX[i] / v, (v * 1.5 + 0.2) * dt); UP[i] = 1; NAP[i] = 0; FY[i] = -99; up++; continue; }
      if (!UP[i]) continue; up++; const r = R[i], y0 = Y[i]; VY[i] -= 13 * w * dt; X[i] += VX[i] * dt; Y[i] += VY[i] * dt; Z[i] += VZ[i] * dt; ON = null; FY[i] = -99;
      const l = cells.get(key(X[i], Z[i])); if (l) for (const s of l) touch(i, s, y0); for (const s of live) touch(i, s, y0 + Math.max(0, s.my || 0));
      const v = Math.hypot(VX[i], VZ[i]);
      if (ON) { Y[i] = FY[i] + r; const hit = VY[i]; if (hit < -1.1) { VY[i] = -hit * 0.42; if (hit < -2) C.hits++; } else VY[i] = 0; const k = Math.exp(-(1.1 + 0.5 / (0.3 + v)) * dt); VX[i] *= k; VZ[i] *= k; if (ON.kind === 'ramp') { const a = 9 * w * ON.h / Math.hypot(ON.h, ON.d) * dt; VX[i] -= ON.s * a; VZ[i] -= ON.c * a; } if (ON.mx || ON.mz) { X[i] += ON.mx; Z[i] += ON.mz; } if (v > 0.001) spin(i, VZ[i] / v, -VX[i] / v, v * dt / r);
        if (v < hush && VY[i] === 0 && ON.kind !== 'ramp' && !ON.path && !(ON.mx || ON.my || ON.mz)) { NAP[i] += dt; if (NAP[i] > 0.35) { UP[i] = 0; VX[i] = VY[i] = VZ[i] = 0; continue; } } else NAP[i] = 0; }
      else { NAP[i] = 0; if (v > 0.001) spin(i, VZ[i] / v, -VX[i] / v, v * dt / r * 0.6); if (Y[i] < C.deep) { GONE[i] = 3; UP[i] = 0; continue; } }
      // they push each other
      const a0 = Math.floor(X[i] / S), b0 = Math.floor(Z[i] / S); for (let a = a0 - 1; a <= a0 + 1; a++) for (let b = b0 - 1; b <= b0 + 1; b++) for (let j = head[hs(a, b)]; j >= 0; j = next[j]) { if (j === i || GONE[j] || (UP[j] && j < i)) continue; const dx = X[j] - X[i], dy = Y[j] - Y[i], dz = Z[j] - Z[i], m = r + R[j], q = dx * dx + dy * dy + dz * dz; if (q >= m * m || q < 1e-9) continue; const d = Math.sqrt(q), nx = dx / d, ny = dy / d, nz = dz / d, over = m - d, u = (VX[i] - VX[j]) * nx + (VY[i] - VY[j]) * ny + (VZ[i] - VZ[j]) * nz;
        if (!UP[j] && u < 0.2) { X[i] -= nx * over; Y[i] -= ny * over * 0.5; Z[i] -= nz * over; if (u > 0) { VX[i] -= nx * u; VZ[i] -= nz * u; } continue; }   // (he only leans on one who sleeps)
        C.wake(j); const h = over / 2; X[i] -= nx * h; Y[i] -= ny * h; Z[i] -= nz * h; X[j] += nx * h; Y[j] += ny * h; Z[j] += nz * h; if (u > 0) { const k = u * 0.72; VX[i] -= nx * k; VY[i] -= ny * k; VZ[i] -= nz * k; VX[j] += nx * k; VY[j] += ny * k; VZ[j] += nz * k; if (u > 1.2) C.hits++; } }
    }
    C.awake = up;
  }
  return C;
}
