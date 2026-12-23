// HALFPIPE EXTREME (22 Dec 2026): the course maths, and nothing else (no three.js, no page), so the same file is used by the game (hp3.js, hp3world.js,
// hp3act.js) and by the generator (blender/hp3/course.cjs). blender/hp3/hp3_course.py is its twin for the Blender lanes; course.json carries check points
// that both must hit. The names are those of mtb2track.js.
//
// Course coordinates: s = metres along the middle line seen from above, d = metres to the RIGHT of it as he rides, heights in metres.
// World: three.js / glTF, +Y up, 1 unit = 1 m, the ride goes towards +Z. Heading 0 looks along +Z; his right is then -X.
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), D90 = Math.PI / 2;
export const sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const pl = (P, x) => { if (x <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (x <= P[i][0]) { const [a, u] = P[i - 1], [b, v] = P[i]; return u + (v - u) * (x - a) / (b - a || 1); } return P[P.length - 1][1]; };   // (straight lines between points)
export const G = 9.8;

export function makeTrack(C) {
  const L = C.line, R = L.rows, N = R.length, S0 = L.s0, ST = L.step, S1 = S0 + (N - 1) * ST, PI = C.pipe, BO = C.trail.border;
  const GP = C.ground.keys.map((k) => ({ left: C.ground.stations.map((x, j) => [x, k.left[j]]), right: C.ground.stations.map((x, j) => [x, k.right[j]]) }));
  const col = (c, s) => { const f = cl((s - S0) / ST, 0, N - 1.0001), i = Math.floor(f), t = f - i; return R[i][c] + (R[i + 1][c] - R[i][c]) * t; };
  const PA = PI.flat + PI.R * D90 + PI.vert, PX = PI.flat + PI.R;   // (the arc from the middle of the pipe up to its lip; how far the lip is from the middle)

  const T = { C, S0, S1, PA, PX, pipe: PI,
    heading: (s) => col(3, s) * Math.PI / 180, bank: (s) => col(4, s),
    hw: (s) => { const g = T.grow(s), w = col(5, s); return w + (PX - w) * Math.min(1, g * 3); },   // half the ridden width; in the pipe as far as its lips
    // cliffs: the whole hill steps down by h between s and s + run
    step(s) { let h = 0; for (const K of C.cliffs) h += K.h * cl((s - K.s) / K.run, 0, 1); return h; },
    y: (s) => col(1, s) - T.step(s),
    pos(s, d = 0, out = {}) { const h = T.heading(s); out.x = col(0, s) - Math.cos(h) * d; out.z = col(2, s) + Math.sin(h) * d; return out; },
    // the line he carves between the questions: soft waves, 0 near every lip and landing
    weave(s) { for (const W of C.weave) if (s > W.s0 && s < W.s1) { const u = (s - W.s0) / (W.s1 - W.s0); return W.side * W.amp * Math.sin(2 * Math.PI * W.n * u) * Math.sin(Math.PI * u) ** 0.5; } return 0; },
    // ---- ramps, snow banks, roofs, landings: heights over the line, as wide as halfWidth ----
    feat(s, d = 0, noRamps = false) { let h = 0; for (const F of C.features) if (s > F.s0 && s <= F.s1 && Math.abs(d) <= F.halfWidth + 0.001 && !(noRamps && F.kind === 'ramp')) h += pl(F.profile, s - F.s0); return h; },
    // ---- the pipe: grow 0 .. 1 = how far its walls have come out of the snow; a = metres along the wall from the middle (+ = right) ----
    grow(s) { return s <= PI.s0 || s >= PI.s1 ? 0 : sstep(PI.s0, PI.full, s); },
    pipeH(d) { const x = Math.abs(d) - PI.flat; return x <= 0 ? 0 : x >= PI.R ? PI.H : PI.R - Math.sqrt(PI.R * PI.R - x * x); },
    wall(a, out = {}) { const m = Math.abs(a), sd = a < 0 ? -1 : 1; if (m <= PI.flat) { out.d = a; out.h = 0; out.tilt = 0; } else { const t = (m - PI.flat) / PI.R; if (t < D90) { out.d = sd * (PI.flat + PI.R * Math.sin(t)); out.h = PI.R * (1 - Math.cos(t)); out.tilt = sd * t; } else { out.d = sd * PX; out.h = PI.R + (m - PI.flat - PI.R * D90); out.tilt = sd * D90; } } return out; },   // (tilt: 0 = flat, a quarter turn = straight up; + on the right wall)
    // roofs and their snow banks are drawn flat from side to side, also where the bend already lifts the snow beside them: 1 = on such a piece, 0 .. 1 over the 5 m behind it
    flat(s) { let k = 0; for (const F of C.features) if (F.kind !== 'ramp') { if (s > F.s0 && s <= F.s1) return 1; if (F.kind === 'bank' && s > F.s1 && s < F.s1 + 5) k = Math.max(k, 1 - sstep(F.s1, F.s1 + 5, s)); } return k; },
    tilt: (s) => T.bank(s) * (1 - T.flat(s)),
    // the surface he rides on
    ride: (s, d = 0, noRamps = false) => { const g = T.grow(s); if (g > 0) return T.y(s) + g * T.pipeH(d); const H = col(5, s), B = T.bank(s) * cl(d, -H, H), k = d && B ? T.flat(s) : 0; if (k > 0 && Math.abs(d) <= 3.4) return T.y(s) + (k < 1 ? (B > 0 ? B : B * (1 - k)) : Math.max(B, T.feat(s, d, noRamps))); return T.y(s) + B + T.feat(s, d, noRamps); },
    // which way that surface looks (a unit vector in the world)
    normal(s, d = 0, out = {}) { const e = 0.3, a = T.pos(s - e, d, {}), b = T.pos(s + e, d, {}), p = T.pos(s, d - e, {}), q = T.pos(s, d + e, {}), ux = b.x - a.x, uy = T.ride(s + e, d) - T.ride(s - e, d), uz = b.z - a.z, vx = q.x - p.x, vy = T.ride(s, d + e) - T.ride(s, d - e), vz = q.z - p.z; let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; if (y < 0) { x = -x; y = -y; z = -z; } const l = Math.hypot(x, y, z) || 1; out.x = x / l; out.y = y / l; out.z = z / l; return out; },
    inVoid(s) { for (const V of C.voids) if (s > V.s0 && s < V.s1) return V; return null; },
    deck(s) { for (const D of C.decks) if (s > D.s0 && s < D.s1) return D; return null; },
    // what is under his board: 'snow' | 'powder' | 'wood' | 'steel' | 'roof' | 'air' (sounds, spray)
    surface(s, rail = null) { if (rail) return rail.J.rail.on; if (T.inVoid(s)) return 'air'; for (const F of C.features) if (F.kind === 'roof' && s > F.s0 && s < F.s1) return 'roof'; return s < C.powderTo ? 'powder' : 'snow'; },
    halfAll: (s) => T.hw(s) + BO.width,
    // ---- the hill beside the course ----
    ground(s, d) {
      const Q = C.ground, K = Q.keys, side = d < 0 ? 'left' : 'right', e = Math.abs(d) - T.halfAll(s); let i = 0; while (i < K.length - 2 && s > K[i + 1].s) i++; const t = sstep(K[i].s, K[i + 1].s, s), at = (j) => (e <= 0 ? 0 : pl(GP[j][side], e));
      const g = T.grow(s); let y = T.y(s) + g * PI.H + at(i) * (1 - t) + at(i + 1) * t; { const H = col(5, s), b = T.bank(s) * (1 - g); if (e < 3) y += b * cl(d, -H, H) * (e <= 0 ? 1 : 1 - sstep(0, 3, e)); }
      if (g > 0 && e <= 0 && Math.abs(d) < PX) y = T.y(s) + g * T.pipeH(d) - 0.05;
      for (const V of Q.cuts) { const o = V.over || 0, a = V.s0 - V.bank - o, b = V.s1 + V.bank + o; if (s > a && s < b) { const f = sstep(V.s0 - V.bank, V.s0, s) * (1 - sstep(V.s1, V.s1 + V.bank, s)) * (V.half ? 1 - sstep(V.half, V.half + V.bank * 2, Math.abs(d)) : 1); const want = V.fall != null ? V.y - V.fall * (s - V.s0) : V.y; y += (Math.min(y, want) - y) * f; } }   // (cuts only dig, they never fill)
      return y; },
    // ---- a flight or a slide: u = 0 at the lip .. 1 at the landing. mode(u) = 'air' | 'rail' ----
    flight(J) {
      const D = J.landS - J.lip, F = J.right, y0 = J.kind === 'pipe' ? 0 : T.ride(J.lip - 0.001), y1 = T.ride(J.landS), H = G * F.T * F.T / 8, base = { T: F.T, D, H, s0: J.lip, s1: J.landS, v: D / F.T, mode: () => 'air' };
      if (J.kind === 'rail') { const Z = J.rail, a = (Z.s0 - J.lip) / D, b = (Z.s1 - J.lip) / D, h1 = G * (a * F.T) ** 2 / 8, h2 = G * ((1 - b) * F.T) ** 2 / 8, ry = (s) => Z.y0 + (Z.y1 - Z.y0) * (s - Z.s0) / (Z.s1 - Z.s0) - (Z.sag || 0) * 4 * ((s - Z.s0) / (Z.s1 - Z.s0)) * (1 - (s - Z.s0) / (Z.s1 - Z.s0));
        const y = (u) => { if (u < a) { const w = u / a; return y0 + (Z.y0 - y0) * w + 4 * h1 * w * (1 - w); } if (u > b) { const w = (u - b) / (1 - b); return Z.y1 + (y1 - Z.y1) * w + 4 * h2 * w * (1 - w); } return ry(J.lip + D * u); };
        return { ...base, a, b, y0, y1, y, dy: (u) => (y(Math.min(1, u + 0.004)) - y(Math.max(0, u - 0.004))) / ((Math.min(1, u + 0.004) - Math.max(0, u - 0.004)) * F.T), mode: (u) => (u >= a && u <= b ? 'rail' : 'air') }; }
      if (J.kind === 'pipe') { const P = T.pipeLine, h = J.right.H, p = {}; return { ...base, H: h, x0: J.x0, x1: J.x1, y0: P.at(J.x0, p).y, y1: P.at(J.x1, p).y, y: (u) => P.at(J.x0 + (J.x1 - J.x0) * u, p).y, dy: (u) => (P.at(J.x0 + (J.x1 - J.x0) * Math.min(1, u + 0.01), p).y - P.at(J.x0 + (J.x1 - J.x0) * Math.max(0, u - 0.01), {}).y) / (0.02 * F.T) }; }
      return { ...base, y0, y1, y: (u) => y0 + (y1 - y0) * u + 4 * H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * H * (1 - 2 * u)) / F.T }; },
    part(s) { let w = C.parts[0]; for (const W of C.parts) if (s >= W.s0) w = W; return w; },
    // ---- keep-out: may something of radius r and height top..bottom (over the line) stand at (s, d)? null when it may, else why not. A tree is asked twice: trunk, crown ----
    blocked(s, d, r = 0, top = 1, bottom = 0) {
      const K = C.keepOut; let e = 1e9; for (let q = s - r; q <= s + r + 1e-6; q += Math.max(0.5, r / 2 || 0.5)) e = Math.min(e, Math.abs(d) - T.halfAll(q)); e -= r;
      if (bottom < K.height) { if (e < K.small) return 'on the course'; if (top > 1 && bottom < 1.6 && e < K.trunk) return 'too close to the course'; if (top > 1.6 && e < K.crown) return 'in the camera corridor'; }
      for (const B of K.boxes) if (s + r > B.s0 && s - r < B.s1 && d + r > -(B.left ?? B.half) && d - r < (B.right ?? B.half) && bottom < B.top && top > (B.bottom || 0)) return 'in ' + B.id;
      for (const B of K.bends) if (s + r > B.s0 && s - r < B.s1 && top > K.sightTop && bottom < K.height && Math.sign(d) === B.side && e < K.inside) return 'on the inside of a bend (hides the way ahead)';
      return null; },
    // the nearest place of the course to a world point (hint = a guess for s)
    toSD(x, z, hint, span = 60) { const p = {}; let bs = hint, bd = 1e9; const try1 = (q) => { T.pos(q, 0, p); const e = (p.x - x) ** 2 + (p.z - z) ** 2; if (e < bd) { bd = e; bs = q; } }; const a = Math.max(S0, hint - span), b = Math.min(S1, hint + span); for (let q = a; q <= b; q += 2) try1(q); const c = bs; for (let q = c - 2; q <= c + 2; q += 0.25) try1(q);
      const h = T.heading(bs); T.pos(bs, 0, p); return { s: bs, d: (x - p.x) * -Math.cos(h) + (z - p.z) * Math.sin(h) }; },
  };
  T.pipeLine = makePipeLine(T, C); return T;
}

// ---------- his way through the pipe as one line: x = metres along it ----------
// at(x) -> { s, d, y, a (metres along the wall from the middle), air (0..1 in a flight, else -1), hit (which of the five), roll, head, pitch (Euler 'YXZ': turn by head, then
// -pitch, then roll) }. Coder 5 may give a better one with the same calls (ACT.pipe). Into the pipe he swings a little to the left, then climbs the right wall;
// the walls are ridden at a steady angle; in the air the board follows the flight: up, along, down.
function makePipeLine(T, C) {
  const P = C.pipe, H = P.hits, A = T.PA, SEG = [], land = 0.7;   // (land: he comes down that far under the lip)
  SEG.push({ s0: P.in, s1: H[0].lip, a: (w) => H[0].side * (A * w ** P.climb - P.swing * Math.sin(Math.PI * w) * (1 - w)) });
  H.forEach((h, i) => { SEG.push({ s0: h.lip, s1: h.landS, hit: i, side: h.side, H: h.H }); const n = H[i + 1]; if (n) SEG.push({ s0: h.landS, s1: n.lip, a: (w) => h.side * (A - land) + (n.side * A - h.side * (A - land)) * w }); else SEG.push({ s0: h.landS, s1: P.out, a: (w) => h.side * (A - land) * (1 - w) ** 2.2 }); });
  const w = {}, p = {}, core = (s, o) => { let S = SEG[0]; for (const q of SEG) if (s >= q.s0) S = q; const u = cl((s - S.s0) / (S.s1 - S.s0), 0, 1); o.s = s; o.air = -1; o.hit = -1; const g = T.grow(s);
    if (S.H != null) { const y0 = T.y(s) + g * P.H; o.air = u; o.hit = S.hit; o.a = S.side * A; o.d = S.side * (T.PX - 0.5 * 4 * u * (1 - u)); o.y = y0 + 4 * S.H * u * (1 - u) - land * u; const f = 0.95 * Math.sin(Math.PI * u) ** 0.8; o.nd = -S.side * Math.cos(f); o.nu = Math.sin(f); return o; }   // (f: how far he stands up at the top of his flight)
    o.a = S.a(u); T.wall(o.a, w); if (g < 0.999) { const flat = o.a; w.d += (flat - w.d) * (1 - g); w.tilt *= g; } w.d = cl(w.d, -T.PX, T.PX); o.d = w.d; o.y = T.y(s) + g * w.h; o.nd = -Math.sin(w.tilt); o.nu = Math.cos(w.tilt); return o; };
  const dir = (s, o) => { const e = 0.12, a = core(s - e, {}), b = core(s + e, {}), pa = T.pos(a.s, a.d, {}), pb = T.pos(b.s, b.d, {}); let fx = pb.x - pa.x, fy = b.y - a.y, fz = pb.z - pa.z; const l = Math.hypot(fx, fy, fz) || 1; fx /= l; fy /= l; fz /= l; core(s, o); const h = T.heading(s), cx = -Math.cos(h), cz = Math.sin(h), sl = Math.atan2(T.y(s - 1) - T.y(s + 1), 2);   // (cx, cz = to his right)
    let ux = o.nd * cx + o.nu * Math.sin(sl) * Math.sin(h), uy = o.nu * Math.cos(sl), uz = o.nd * cz + o.nu * Math.sin(sl) * Math.cos(h); const k = ux * fx + uy * fy + uz * fz; ux -= fx * k; uy -= fy * k; uz -= fz * k; const m = Math.hypot(ux, uy, uz) || 1; ux /= m; uy /= m; uz /= m;
    o.pitch = Math.asin(cl(fy, -1, 1)); o.head = Math.atan2(fx, fz); const ch = Math.cos(o.head), sh = Math.sin(o.head); o.roll = Math.atan2(-(ux * ch - uz * sh), uy * Math.cos(o.pitch) - (ux * sh + uz * ch) * Math.sin(o.pitch)); return o; };
  // the length of the line, every 0.25 m of s
  const X = [0], n = Math.ceil((P.out - P.in) / 0.25); { let a = core(P.in, {}), pa = T.pos(a.s, a.d, {}), ya = a.y; for (let i = 1; i <= n; i++) { const b = core(P.in + (P.out - P.in) * i / n, {}), pb = T.pos(b.s, b.d, {}); X.push(X[i - 1] + Math.hypot(pb.x - pa.x, b.y - ya, pb.z - pa.z)); pa = pb; ya = b.y; } }
  const sOf = (x) => { x = cl(x, 0, X[n]); let a = 0, b = n; while (b - a > 1) { const m = (a + b) >> 1; if (X[m] <= x) a = m; else b = m; } return P.in + (P.out - P.in) * (a + (x - X[a]) / (X[b] - X[a] || 1)) / n; }, xOf = (s) => { const f = cl((s - P.in) / (P.out - P.in), 0, 1) * n, i = Math.min(n - 1, Math.floor(f)); return X[i] + (X[i + 1] - X[i]) * (f - i); };
  void p; const L = { length: X[n], sOf, xOf, lips: H.map((h) => xOf(h.lip)), lands: H.map((h) => xOf(h.landS)), at: (x, o = {}) => dir(sOf(x), o), speed: () => P.pace };
  for (const J of C.jumps) if (J.kind === 'pipe') { J.x0 = L.lips[J.hit]; J.x1 = L.lands[J.hit]; } return L;
}
