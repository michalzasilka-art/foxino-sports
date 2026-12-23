// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): the big moments. The start, the rapids, the ice that breaks off the glacier and the wave it makes, two boats side by side, the final
// sprint and the finish line. Each has its own camera, at most three seconds, never while he reads. They only show: no moment changes who wins.
//   const BIG = makeBig(E, { C, W, S, SP, FX, SND, low, find });   BIG.reset();  BIG.count(t)  t = seconds since the 3 of 3-2-1;  BIG.update(dt, rdt);  BIG.view → { p, l, fov, w } or null
//   BIG.slow = how fast the world may go (1 = normal). A view: p = the lens, l = where it looks (in his boat's metres; w = true: in the world's), fov upright (sideways 0.78 of it)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t, mix3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];

export function makeBig(E, { C, W, S, SP, FX, SND, low = false, find = () => null }) {
  const { THREE } = E, O = {}, v3 = new THREE.Vector3(), R = (a, b) => a + Math.random() * (b - a), root = new THREE.Group(); root.name = 'pdBig'; E.scene.add(root); let id = '', t = 0, did = {}, calfT = -1, ringR = 0, ringV = 0, ringH = 0, rival = null, fin = 0, hopN = [0, 0];
  const start = (n) => { id = n; t = 0; did[n] = true; BIG.cut = true; }, stop = () => { if (id) { id = ''; BIG.cut = true; BIG.view = null; } free(); };
  // where the lens goes, beside him: on the side where nobody is close. Who would still be in front of it is drawn a little further back as long as the view lasts (his place in the race never changes)
  let sd = 1; const held = [], free = () => { for (const x of held) { x.so = 0; x.hop0 = null; } held.length = 0; }, side = (ahead = 0) => { free(); const b = S.me, lead = (k) => S.boats.reduce((m, x) => (x !== b && Math.abs(x.d - b.d - k * C.LANE) < 1 ? Math.max(m, x.s - b.s) : m), -99); sd = lead(1) < 1 || lead(1) <= lead(-1) ? 1 : -1; for (const x of S.boats) { const dz = x.s - b.s; if (x === b || x === S.friend || Math.abs(x.d - b.d - sd * C.LANE) > 1) continue; if (ahead) { if (dz > -14) { x.so = ahead - dz; x.hop0 = null; held.push(x); } } else if (dz > -2.5) { x.so = -2.5 - dz; x.hop0 = null; held.push(x); } } return sd; };
  const next = () => { const f = S.me.s + 4.9; return C.MARKS.find((m) => m > f + 0.01) ?? 1e9; }, room = () => next() - (S.me.s + 4.9);   // (metres to the next question)

  // ---- the ice that breaks off: three pieces on the glacier's front (Blender D's Calf_1..3, else boxes)
  const calf = (() => { const g = new THREE.Group(), c = C.at(C.CALVE.s, C.CALVE.d, {}); g.position.set(c.x, 0, c.z); g.rotation.y = c.a + Math.PI / 2; root.add(g); g.updateMatrixWorld(true);   // (its z axis looks at the water: that way it falls)
    g.userData.home = g.position.clone(); const parts = find('Calf_1') ? [1, 2, 3].map((i) => find('Calf_' + i)).filter(Boolean) : []; for (const p of parts) { g.attach(p); p.userData.home = p.position.clone(); } g.visible = parts.length > 0; return { g, parts, tilt: 0, sink: 0 }; })();
  const calfSet = () => { const u = calfT, g = calf.g; let tilt = 0, sink = 0, sh = 0; if (u > 0) { sh = u < 0.55 ? 0.05 : 0; const f = cl((u - 0.45) / 0.95, 0, 1); tilt = 0.05 * sm(u / 0.45) + 0.5 * f * f * f; sink = 13 * f * f * f + cl((u - 1.4) * 12, 0, 30); } g.rotation.z = 0; g.position.copy(g.userData.home); g.position.y = -sink; g.position.x += sh * Math.sin(u * 70); g.rotation.x = tilt; calf.parts.forEach((p, i) => { const k = cl((u - 1.05) / 0.9, 0, 1); p.position.copy(p.userData.home); p.position.y += -k * k * 2.5 * i; p.position.z += k * i * 2.2; p.rotation.z = (i - 1) * 0.4 * k; p.rotation.x = (i % 2 ? 0.35 : -0.2) * k; }); g.visible = calf.parts.length > 0 && u < 3.2; };
  const calfAt = (k = 0) => C.at(C.CALVE.s, C.CALVE.d + k, O);

  const BIG = { root, calf, slow: 1, view: null, cut: false, get id() { return id; }, get t() { return t; }, get did() { return did; }, spark: 0,
    reset() { id = ''; t = 0; did = {}; calfT = -1; ringH = 0; W.ring(0, 0, 0, 0); rival = null; fin = 0; hopN = [0, 0]; BIG.slow = 1; BIG.view = null; BIG.cut = false; BIG.count0 = -1; held.length = 0; for (const b of S.boats) { b.so = b.dd = 0; b.hop0 = null; } calfSet(); },
    // 3-2-1: from the dragon's face along the crew to his place behind Foxino, 2.4 seconds
    count(u) { BIG.count0 = u; },
    update(dt, rdt) {
      const b = S.me, pt = innerWidth < innerHeight, ask = !!S.ask, race = S.phase === 'race'; t += rdt; BIG.slow = 1; BIG.view = null;
      // every boat: when it comes down from a step in the rapids, the water flies
      for (const x of S.boats) { const s = x.s + (x.so || 0); if (x.hop0 == null) x.hop0 = s; C.RAPID.hops.forEach(([a, e, k], i) => { const c = a + (e - a) * 0.94; if (x.hop0 < c && s >= c) { const near = x === b ? 1 : 0.5; SP.slam(x, k * near); if (x === b) { SND.slam(k); E.shake(0.5 * k); if (!ask) SP.lens(k); hopN[i] = 1; } } }); x.hop0 = s; }
      // the wave runs on, whatever the camera does
      if (calfT >= 0) { calfT += dt; calfSet(); if (calfT > 1.32 && !ringH) this.splash(); if (ringH > 0) { ringR += ringV * dt; const f = ringR / 60; ringH = Math.max(0, 2.1 * (1 - f * 0.4) - Math.max(0, ringR - 75) * 0.05); const c = calfAt(7); W.ring(c.x, c.z, ringR, ringH); if (ringH <= 0.001) { calfT = 99; ringH = 0; W.ring(0, 0, 0, 0); } else { const d = Math.hypot(b.x - c.x, b.z - c.z) - ringR; if (!did.hit && d < 2.5) { did.hit = true; SND.wave(1); SND.slam(0.6); SP.slam(b, 0.8); if (!ask) SP.lens(1); E.shake(0.35); } if (did.hit && d > -5 && !ask) BIG.slow = 0.55; } } }
      if (BIG.count0 >= 0 && S.phase === 'start') { const u = BIG.count0, k = sm((u - 0.35) / 1.9), A = pt ? [[-1.9, 1.5, 9.8], [-2.15, 2.4, 4.5], [-1.8, 3.2, -2.5], [0, 2.75, -6.6]] : [[-2.2, 1.4, 10.6], [-2.2, 2.5, 5], [-2.0, 3.1, -2.5], [0, 2.5, -6.9]], L = pt ? [[0.3, 1.5, 4.6], [0, 1.1, 2], [0, 0.9, 1], [0, 0.95, 3]] : [[0.9, 1.4, 4.4], [0, 1.1, 1.5], [0, 1, 1], [0, 1.15, 3]], q = k * 3, i = Math.min(2, Math.floor(q)), f = q - i, cr = (P, j) => { const a = P[Math.max(0, i - 1)][j], c = P[i][j], d = P[i + 1][j], e = P[Math.min(3, i + 2)][j]; return 0.5 * (2 * c + (d - a) * f + (2 * a - 5 * c + 4 * d - e) * f * f + (3 * c - a - 3 * d + e) * f * f * f); }; BIG.view = { p: [0, 1, 2].map((j) => cr(A, j)), l: [0, 1, 2].map((j) => cr(L, j)), fov: mix(pt ? 60 : 56, pt ? 72 : 66, k) }; return; }
      if (S.phase === 'done') { this.finish(rdt, pt); return; } if (!race) return;
      if (ask) { stop(); return; }
      const s = b.s;
      if (!id) {
        if (!did.rapids && s > C.RAPID.hops[0][0] - 1.2 && s < C.RAPID.hops[0][0] + 5 && room() > 14) { start('rapids'); side(); }
        else if (!did.calf && s > C.CALVE.s0 && s < C.CALVE.s0 + 20 && room() > 13 && S.sinceAsk > 0.75) { start('calf'); calfT = 0; SND.crack(1); }
        else if (!did.duel && s > C.DUEL.s0 && s + 4.9 < C.DUEL.s1 - 7 && S.sinceAsk > 0.75) { rival = this.near(); if (rival) start('duel'); else did.duel = true; }
        else if (!did.sprint && s > C.SPRINT.s0 && s < C.L - 22 && S.sinceAsk > 0.75) { start('sprint'); side(); }
        else if (!did.line && s + 4.9 > C.L - 10) { start('line'); side(20); }
      }
      if (id === 'rapids') { const [a, e] = C.RAPID.hops[0], u = (s - a) / (e - a), w = sm(t / 2.6); BIG.slow = u > 0.34 && u < 0.66 ? 0.42 : u > 0.9 && u < 1.25 ? 0.55 : 1; BIG.view = { p: pt ? [sd * mix(2.4, 2.1, w), 0.62, mix(8.6, 7.4, w)] : [sd * mix(2.6, 2.3, w), 0.7, mix(10.4, 9.2, w)], l: pt ? [0, 1.0, 2.9] : [-sd * 0.5, 1.5, 3.4], fov: pt ? 68 : 66, y: 0.12 }; if (s > C.RAPID.hops[1][0] + 1 || room() < 4) stop(); }
      else if (id === 'calf') { const c = calfAt(0), hx = c.x, hz = c.z; v3.set(hx - b.x, 0, hz - b.z); const f = Math.sin(b.a), h = Math.cos(b.a), X = v3.x * h - v3.z * f, Z = v3.x * f + v3.z * h, d = Math.hypot(X, Z); BIG.view = { p: [mix(2.1, 1.7, sm(t)), 1.0, -5.4], l: [X * 12 / d, pt ? 5.3 : 4.3, Z * 12 / d], fov: pt ? 66 : 70, y: 0.5 }; if (t > 2.1) stop(); }
      else if (id === 'duel') { const sd = Math.sign(rival.d - b.d), mid = (rival.d - b.d) / 2, w = sm(t / 1.9); BIG.view = { p: [mid + sd * 0.1, mix(1.0, 1.5, w), mix(7.4, 5.2, w)], l: [mid - sd * mix(0.2, 0.5, w), 0.75, -1.2], fov: pt ? 74 : 62, y: 0.4 }; BIG.slow = t > 0.5 && t < 1.1 ? 0.5 : 1; if (t > 1.9 || room() < 4) stop(); }
      else if (id === 'sprint') { const w = sm(t / 1.7); BIG.view = { p: [sd * mix(2.15, 2.0, w), 1.25, mix(3.8, -5.2, w)], l: [0, 1.0, mix(0.2, -1.6, w)], fov: pt ? 72 : 64, y: 0.5 }; if (t > 1.8) stop(); }
      else if (id === 'line') this.finish(rdt, pt);
      // side by side: the rival comes close, then each goes back to its own place (his place in the race never changes)
      if (rival) { const on = id === 'duel' || (s < C.DUEL.s1 - 4 && t < 0.5) ? 1 : 0, k = 1 - Math.exp(-3.2 * dt); rival.so += (on * cl(b.s - rival.s + 0.5 * Math.sin(E.T * 1.3), -12, 12) - rival.so) * k; const g = (rival.d - b.d), want = Math.sign(g) * (Math.abs(g) - 3.15) / 2; b.dd += (on * want - b.dd) * k; rival.dd += (-on * want - rival.dd) * k; if (!on && Math.abs(rival.so) < 0.02) { rival.so = rival.dd = b.dd = 0; rival = null; } }
    },
    near() { const b = S.me; let best = null, q = 12; for (const x of S.boats) { const d = Math.abs(x.s - b.s); if (x === b || x === S.friend || Math.abs(x.d - b.d) > 4.5 || d > q) continue; best = x; q = d; } return best; },
    splash() { ringR = 3; const b = S.me, c = calfAt(7), d = Math.hypot(b.x - c.x, b.z - c.z); ringV = Math.max(12, (d - 3) / 1.45); ringH = 2.1; SND.boom(1); if (!S.ask) E.shake(0.7); const n = low ? 60 : 130; for (let i = 0; i < n; i++) { const a = R(0, 6.283), k = R(1, 8), q = calfAt(R(3, 10)); SP.drop(q.x + R(-5, 5), R(0, 1), q.z + R(-5, 5), Math.cos(a) * k, R(5, 13), Math.sin(a) * k, R(0.35, 1.15), R(1.3, 2.2), R(0, 0.35)); } for (let i = 0; i < 4; i++) { const q = calfAt(R(3, 9)); FX.ice(v3.set(q.x + R(-4, 4), 1 + i, q.z + R(-4, 4)), 4.5); } },
    // the finish: the lens waits behind the line, low over the water; a breath of slow motion when his dragon's nose crosses it
    finish(rdt, pt) { const b = S.me; if (id !== 'line') { if (!did.line) { start('line'); side(20); } } fin += rdt; const c = C.at(C.L + 8.5, b.d + sd * (pt ? 2.1 : 2.4), O), e = b.s + 4.9 - C.L; const px = c.x, pz = c.z; BIG.slow = e > -1.4 && e < 1.2 ? 0.35 : 1; if (id === 'line') { if (e < 7) { BIG.view = { w: true, p: [px, 1.15, pz], l: [b.x + Math.sin(b.a) * 3.4, pt ? 1.5 : 1.4, b.z + Math.cos(b.a) * 3.4], fov: pt ? 50 : 50 }; } else { id = 'glide'; t = 0; BIG.cut = true; free(); } } if (id === 'glide') { const w = sm(t / 3); BIG.view = { p: [sd * mix(2.3, 1.9, w), mix(1.9, 2.3, w), mix(0.4, -0.6, w)], l: [0, 1.15, -2.6], fov: pt ? 58 : 52, y: 0.7 }; } },
  };
  void mix3; calfSet(); return BIG;
}
