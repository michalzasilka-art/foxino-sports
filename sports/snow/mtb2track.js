// TOY TRAIL (the new Mountain Bike, 22 Dec 2026): the course maths, and nothing else (no three.js, no page), so the same file is used by the game
// (mtb2.js, mtb2world.js) and by the generator (blender/mtb2/course.cjs). blender/mtb2/mtb_course.py is its twin for the Blender lanes; course.json
// carries check points that both must hit.
//
// Trail coordinates: s = metres along the centre line, d = metres to the RIGHT of it as he rides, h = metres over the trail there.
// World: three.js / glTF, +Y up, 1 unit = 1 m, the pond is y = 0, the ride goes towards +Z. Heading 0 looks along +Z; the rider's right is then -X.
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
export const sstep = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const pl = (P, x) => { if (x <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (x <= P[i][0]) { const [a, u] = P[i - 1], [b, v] = P[i]; return u + (v - u) * (x - a) / (b - a || 1); } return P[P.length - 1][1]; };   // (straight lines between points)

export function makeTrack(C) {
  const L = C.line, R = L.rows, N = R.length, S0 = L.s0, ST = L.step, S1 = S0 + (N - 1) * ST, FK = C.forks, OFF = C.fork.offset, HN = C.trail.halfWidth, PW = C.trail.pathHalfWidth, BO = C.trail.border;
  const GP = C.ground.keys.map((k) => ({ left: C.ground.stations.map((x, j) => [x, k.left[j]]), right: C.ground.stations.map((x, j) => [x, k.right[j]]) }));
  const col = (c, s) => { const f = cl((s - S0) / ST, 0, N - 1.0001), i = Math.floor(f), t = f - i; return R[i][c] + (R[i + 1][c] - R[i][c]) * t; };
  const FO = C.ford, BK = C.brook, hw = (s) => col(5, s);
  const T = { C, S0, S1, HN, PW, hw,
    y: (s) => col(1, s), heading: (s) => col(3, s) * Math.PI / 180, bank: (s) => col(4, s),   // (hw(s): half the ridden width there, narrow between the questions, wide at jumps and splits)
    // the ground point under (s, d), without its height
    pos(s, d = 0, out = {}) { const h = T.heading(s); out.x = col(0, s) - Math.cos(h) * d; out.z = col(2, s) + Math.sin(h) * d; return out; },
    // ---- forks: three paths, k = 0 left, 1 middle, 2 right ----
    fork(s) { for (const F of FK) if (s >= F.s0 && s <= F.s1) return F; return null; },
    spread(s) { const F = T.fork(s); return F ? (s < F.sOut ? sstep(F.s0, F.sOut, s) : s > F.sIn ? 1 - sstep(F.sIn, F.s1, s) : 1) : 0; },   // 0 one trail .. 1 three paths apart
    pathD: (s, k) => (k - 1) * OFF * T.spread(s),
    // the ridden strips across the trail at s: [[from, to, k], ..] (one on the main trail; three in a fork, sharing an edge until they have parted)
    strips(s) { const w = T.spread(s), H = hw(s); if (w <= 0) return [[-H, H, 1]]; const c = [0, 1, 2].map((k) => (k - 1) * OFF * w), h = H + (PW - H) * sstep(0, 0.6, w);
      return c.map((x, k) => [k ? Math.max(x - h, (c[k - 1] + x) / 2) : x - h, k < 2 ? Math.min(x + h, (c[k + 1] + x) / 2) : x + h, k]); },
    halfAll: (s) => { const w = T.spread(s), H = hw(s); return H + BO.width + OFF * w + (PW - H) * sstep(0, 0.6, w); },   // half the width of everything that belongs to the trail, borders too
    // ---- ramps, landings, rollers: heights over the centre line ----
    feat(s, noRamps = false) { let h = 0; for (const F of C.features) if (s > F.s0 && s < F.s1 && !(noRamps && F.kind === 'ramp')) h += pl(F.profile, s - F.s0); return h; },
    featUp: (s) => T.feat(s, true),   // (how far the trail itself stands over the ground: landings, table tops, rollers; a ramp is a piece of its own)
    kickH(s, K, F = T.fork(s)) { if (!F) return 0; const x = s - F.s0 - K.x; return x > 0 && x < K.len ? K.lip * Math.pow(x / K.len, K.pow) : 0; },   // (K = C.fork.kick: the one jump of every path; C.fork.bonus: the second one of a right path)
    // the right-hand path of the brook fork goes down through the shallow water
    fordDip(s, d) { const F = T.fork(s); if (!F || F.id !== FO.id || d < OFF * 0.5) return 0; const x = s - F.s0; return FO.depth * sstep(FO.x0, FO.x0 + 5, x) * (1 - sstep(FO.x1 - 5, FO.x1, x)); },
    // the surface he rides on; bonus: the second jump of a right path is up
    bridgeUp(s, d) { const F = T.fork(s), B = C.bridge; if (!B || !F || F.id !== B.id || Math.abs(d) > OFF * 0.5) return 0; const x = (s - F.s0 - B.x0) / (B.x1 - B.x0); return x > 0 && x < 1 ? B.rise * Math.sin(Math.PI * x) ** 2 : 0; },   // (the wooden bridge has a round back)
    ride: (s, d = 0, bonus = false, noRamps = false) => { const H = hw(s); return T.y(s) + T.bank(s) * cl(d, -H, H) + T.feat(s, noRamps) - T.fordDip(s, d) + T.bridgeUp(s, d) + (noRamps ? 0 : T.kickH(s, C.fork.kick)) + (bonus ? T.kickH(s, C.fork.bonus) : 0); },
    inVoid(s) { for (const V of C.voids) if (s > V.s0 && s < V.s1) return V; return null; },
    deck(s, k = 1) { for (const D of C.decks) if (s > D.s0 && s < D.s1 && (D.k == null || D.k === k)) return D; return null; },   // k = the path of a fork
    // what is under his wheels: 'earth' | 'wood' | 'water' | 'air' (for sounds and dust). k = his path
    surface(s, k = 1) { if (T.inVoid(s)) return 'air'; const D = T.deck(s, k); if (D) return D.kind === 'stone' ? 'earth' : D.kind; for (const F of C.features) if (s > F.s0 && s < F.s1 && (F.kind === 'ramp' ? F.jump !== 'q8' : F.kind === 'table' && F.jump !== 'q3')) return 'wood'; return 'earth'; },
    // ---- the brook: the nearest place of it to (s, d): e = metres from its middle, y = its water, half = half its width ----
    brookAt(s, d, reach = 9) { const B = BK.rows; if (s < B[0][0] - reach || s > B[B.length - 1][0] + reach) return null; let bd = 1e9, by = 0, bh = 1; for (let i = 0; i < B.length - 1; i++) { const a = B[i], b = B[i + 1]; if (Math.min(a[0], b[0]) > s + reach || Math.max(a[0], b[0]) < s - reach) continue; const x = b[0] - a[0], z = b[1] - a[1], t = cl(((s - a[0]) * x + (d - a[1]) * z) / (x * x + z * z || 1), 0, 1), e = Math.hypot(a[0] + x * t - s, a[1] + z * t - d); if (e < bd) { bd = e; by = a[2] + (b[2] - a[2]) * t; bh = a[3] + (b[3] - a[3]) * t; } } return bd > 1e8 ? null : { e: bd, y: by, half: bh }; },
    brook(s) { const b = T.brookAt(s, 0, 40); return b ? cl(1 - (b.e - b.half) / 26, 0, 1) : 0; },   // 0 far .. 1 beside him (its loudness)
    // ---- the ground beside (and under) the trail ----
    ground(s, d) {
      const G = C.ground, K = G.keys, e = Math.abs(d) - T.halfAll(s), side = d < 0 ? 'left' : 'right';
      let i = 0; while (i < K.length - 2 && s > K[i + 1].s) i++; const t = sstep(K[i].s, K[i + 1].s, s);
      const at = (j) => (e <= 0 ? 0 : pl(GP[j][side], e));
      let y = T.y(s) + at(i) * (1 - t) + at(i + 1) * t; { const H = hw(s), W = C.wall, u = W ? sstep(W.s0, W.s0 + 3, s) * (1 - sstep(W.s1 - 3, W.s1, s)) : 0, b = T.bank(s); if (e < 3) y += b * cl(d, -H, H) * (e <= 0 ? 1 : 1 - sstep(0, 3, e)) * (1 - u); if (u > 0) y -= u * Math.abs(b) * H * (1 - sstep(5, 14, e)); }   // (a bank runs out softly beside the trail; under the wall ride the ground stays at the height of its foot)
      const w = T.spread(s); if (w > 0.2) { const ad = Math.abs(d), m = OFF * w / 2; y += G.island * sstep(0.45, 1, w) * Math.pow(Math.max(0, 1 - Math.pow((ad - m) / Math.max(0.5, m - PW - BO.width), 2)), 1.5); }   // (the round mounds between a fork's paths)
      let dug = 0; for (const V of G.cuts) if (s > V.s0 - V.bank && s < V.s1 + V.bank) { const f = sstep(V.s0 - V.bank, V.s0, s) * (1 - sstep(V.s1, V.s1 + V.bank, s)) * (V.half ? 1 - sstep(V.half, V.half + V.bank, Math.abs(d)) : 1); y += (V.y - y) * f; dug = Math.max(dug, f); }   // (the gap of q10, the pond)
      const b = T.brookAt(s, d); if (b && b.e < b.half + BK.bank + 2.5) { const lev = b.y + 0.12; if (lev > y) y += (lev - y) * (1 - dug) * (1 - sstep(b.half + BK.bank, b.half + BK.bank + 2.5, b.e)); const q = b.y - BK.depth - y; y += (q > 0 ? q * (1 - dug) : q) * (1 - sstep(b.half * 0.75, b.half + BK.bank, b.e)); }   // (the brook digs its bed)
      return y; },
    // ---- a flight: u = 0 at the lip .. 1 at the landing ----
    flight(J) { const F = J.right, y0 = T.ride(J.lip - 0.001), y1 = T.ride(J.lip + F.D); return { ...F, s0: J.lip, s1: J.lip + F.D, y0, y1, v: F.D / F.T, y: (u) => y0 + (y1 - y0) * u + 4 * F.H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * F.H * (1 - 2 * u)) / F.T }; },
    part(s) { let w = C.parts[0]; for (const W of C.parts) if (s >= W.s0) w = W; return w; },
    // ---- keep-out: may something of radius r and height top..bottom (over the trail) stand at (s, d)? returns null when it may, else why not ----
    // e = metres from the outer edge of the border (in a fork: of the nearest path) to the piece. A tree is asked twice: its trunk, and its crown (own r, bottom)
    blocked(s, d, r = 0, top = 1, bottom = 0) {
      const K = C.keepOut; let e = 1e9; if (s + r < C.start.from) return null;   // (behind the start of the trail)
      for (let q = s - r; q <= s + r + 1e-6; q += Math.max(0.5, r / 2 || 0.5)) { const w = T.spread(q), H = hw(q), h = H + (PW - H) * sstep(0, 0.6, w) + BO.width; e = Math.min(e, (w > 0 ? Math.min(...[0, 1, 2].map((k) => Math.abs(d - (k - 1) * OFF * w))) : Math.abs(d)) - h); }
      e -= r; if (bottom < K.height) { if (e < K.small) return 'on the trail'; if (top > 1 && bottom < 1.6 && e < K.trunk) return 'too close to the trail'; if (top > 1.6 && e < K.crown) return 'in the camera corridor'; }
      { const G = C.log; if (s + r > G.s0 && s - r < G.s1 && Math.abs(d) - r < G.outer + 0.2 && bottom < G.axis + G.outer) return 'in the hollow tree'; }
      for (const B of K.boxes) if (s + r > B.s0 && s - r < B.s1 && Math.abs(d) - r < B.half && bottom < B.top && top > (B.bottom || 0)) return 'in ' + B.id;
      for (const B of K.bends) if (s + r > B.s0 && s - r < B.s1 && top > K.sightTop && bottom < K.height) { if (Math.sign(d) === B.side ? e < K.inside : top > 1.6 && e < K.outer) return Math.sign(d) === B.side ? 'on the inside of a bend (hides the way ahead)' : 'on the outside of a bend (the camera swings out there)'; }
      return null; },
    // the nearest trail point to a world place (hint = a guess for s)
    toSD(x, z, hint, span = 60) { const p = {}; let bs = hint, bd = 1e9; const try1 = (q) => { T.pos(q, 0, p); const e = (p.x - x) ** 2 + (p.z - z) ** 2; if (e < bd) { bd = e; bs = q; } }; const a = Math.max(S0, hint - span), b = Math.min(S1, hint + span); for (let q = a; q <= b; q += 2) try1(q); const c = bs; for (let q = c - 2; q <= c + 2; q += 0.25) try1(q);
      const h = T.heading(bs); T.pos(bs, 0, p); return { s: bs, d: (x - p.x) * -Math.cos(h) + (z - p.z) * Math.sin(h) }; },
  };
  return T;
}
