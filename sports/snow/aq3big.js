// AQUA ISLANDS, second round (23 Dec 2026, C1): the big moments. Each has its own lens (a cut, never a swing), at most three seconds, and never while he reads: they begin when he has
// flown through his answer and end when he touches the water. They only show: no moment changes who is where in the race.
//   lap 1: over the edge of the waterfall, the lens low behind the landing, he comes down right in front of it · lap 2: the high jump, the lens flies ahead of him · lap 3: the waterfall
//   again, from below in the gap · lap 4: the last stretch, two jet skis side by side, and the line in slow motion
//   const BIG = makeBig(E, { S, L, GATES: () => S.gates, land(g), low });   BIG.reset();  BIG.update(dt, rdt);   BIG.view → { p, l, fov } or null; BIG.cut = the lens has jumped; BIG.slow = how fast the world goes
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); };

export function makeBig(E, { S, L, onLine = () => {}, onEnd = () => {} }) {
  const { THREE } = E, fr = {}, V = (x, y, z) => new THREE.Vector3(x, y, z), at = (s, x, y) => { S.path.frame(s, fr); return V(fr.x + fr.rx * x, y, fr.z + fr.rz * x); };   // (a place on the course: s along it, x to his right)
  let id = '', t = 0, hold = 0, G = null, side = 1, did = {}, rival = null, lineT = -1;
  const start = (n, g) => { id = n; t = hold = 0; G = g || null; did[n + (g ? g.i : '')] = true; BIG.cut = true; }, stop = () => { if (!id) return; id = ''; BIG.cut = true; BIG.view = null; for (const r of S.riders) r.hold = null; rival = null; };
  const KIND = { 2: 'edge', 4: 'high', 10: 'below' };   // (which of the 16 jumps, from 0)
  const BIG = { view: null, cut: false, slow: 1, get id() { return id; }, get t() { return t; }, did: () => did,
    reset() { id = ''; t = 0; did = {}; rival = null; lineT = -1; BIG.view = null; BIG.cut = false; BIG.slow = 1; for (const r of S.riders) r.hold = null; },
    update(dt, rdt) {
      t += rdt; BIG.view = null; BIG.slow = 1; const pt = innerWidth < innerHeight, p = S.ski.position, two = !!S.mp;
      if (S.phase === 'done') { this.line(rdt, pt); return; } if (S.phase !== 'race') { if (id) stop(); return; }
      if (!id && S.air) { const g = S.gates.find((x) => x.done && KIND[x.i] && !did[KIND[x.i] + x.i] && S.s > x.s && S.s < x.s + 3); if (g) { start(KIND[g.i], g); side = S.x > 2 ? -1 : S.x < -2 ? 1 : (g.i % 3 ? 1 : -1); this.clear(); } }
      if (!id && !did.duel && S.gates[15].done && !S.air && S.s > S.gates[15].land + 8 && S.s < L - 34) { start('duel'); this.pair(); }
      if (id === 'duel' && (S.s > L - 13 || t > 3.8)) { const r = rival; stop(); rival = r; }
      if (!id && !did.line && did.duel && S.s > L - 13) { start('line'); lineT = 0; if (rival) rival.hold = { d: Math.sign(rival.s - S.s || 1) * 0.9, x: side * (pt ? 2.05 : 2.5) }; else this.pair(); onLine(); }
      if (!id) return;
      if (G) { // ---- a jump: from the hoop to the water
        if (!S.air) { hold += rdt; if (hold > 0.42) { stop(); onEnd(); return; } } const left = G.land - S.s, u = cl(1 - left / (G.land - G.s), 0, 1); BIG.slow = two ? 1 : left > 1.4 ? 0.4 : 0.5;   // (the splash belongs to it: the lens stays for a moment after he has touched the water)
        const look = (q, tall, up) => { const m = V(p.x, p.y + up, p.z), d = q.distanceTo(m); BIG.view = { p: q, l: m, fov: cl(2 * Math.atan(tall / d) * 57.3, 20, pt ? 66 : 54) }; };   // (he stays the same size: a long lens far away, a wide one near)
        if (id === 'edge') look(at(G.land + (pt ? 5.6 : 5.0), S.x + side * (pt ? 1.3 : 2.2), 1.0), pt ? 2.5 : 1.3, pt ? 0.95 : 0.6);
        else if (id === 'high') { const q = at(S.s + 4.9 - 0.4 * u, S.x + side * 1.75, Math.max(1.0, p.y + 0.35 - 0.6 * u));   // (inside his own lane: islets with flowers part them)
          BIG.view = { p: q, l: V(p.x, p.y + (pt ? 1.1 : 0.65), p.z), fov: pt ? 56 : 38 }; }
        else { const w = sm(u * 1.15); look(at(S.s + 0.6 + 4.2 * w, S.x + side * (5.6 - 4.1 * w), Math.max(1.0, p.y - 1.1 + 0.6 * w)), pt ? 2.5 - 0.3 * w : 1.3, pt ? 0.9 : 0.55); }   // (flies beside him, then round to his front)
        return; }
      if (id === 'duel') { const k = sm(t / 2.8), c = at(S.s + (pt ? 7.2 : 5.4) - 0.7 * k, S.x + side * (pt ? 0.9 : 0.2), 0.7 + 0.2 * k), m = at(S.s - 0.4, S.x + side * (pt ? 1.05 : 1.15), pt ? 1.75 : 0.9); BIG.view = { p: c, l: m, fov: pt ? 60 : 42 }; return; }
      if (id === 'line') this.line(rdt, pt); },
    // the lens behind the line: they come at it, the world slows down over the last metres
    line(rdt, pt) { if (id !== 'line') return; if (S.phase === 'done') lineT += rdt; if (lineT > 1.15) { stop(); return; } const m = Math.min(S.s, L + 5.5); BIG.slow = S.mp ? 1 : S.s > L - 7 ? 0.3 : 0.8; const q = at(L + (pt ? 10.5 : 9), S.x + side * 0.7, 0.95), f = at(m, S.x + side * (pt ? 0.78 : 1.1), pt ? 1.8 : 1.15); BIG.view = { p: q, l: f, fov: cl(2 * Math.atan((pt ? 4.0 : 1.9) / q.distanceTo(f)) * 57.3, 16, pt ? 58 : 46) }; },
    // who is close is drawn beside him for the last stretch: ahead of him if he is ahead, behind if behind (his place in the race stays what it is)
    pair() { let b = null; for (const r of S.riders) { if (!r.g.visible && r.friend) continue; const d = Math.abs(r.s - S.s); if (!b || d < Math.abs(b.s - S.s)) b = r; } if (!b) return; rival = b; side = S.x > 0 ? -1 : 1; b.hold = { d: Math.sign(b.s - S.s || 1) * 0.9, x: side * 2.05, snap: true }; for (const r of S.riders) if (r !== b) r.hold = { d: r.s > S.s ? Math.max(30, r.s - S.s) : Math.min(-9, r.s - S.s), snap: true }; },
    // nobody between that lens and him: whoever is near is drawn behind it as long as it lasts
    clear() { for (const r of S.riders) { const d = r.s - S.s; if (d > -7 && d < 34) r.hold = { d: d < -1.5 ? -16 : 34, snap: true }; } } };
  return BIG;
}
