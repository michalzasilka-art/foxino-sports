// TINY TEAM 2 · a stand-in for the engine's part of hover, twirl and slide (Coder 5; tests only, until tf/c2 brings the real one):
//   const X = stand(TT);   X.hover('a', true) = he hovers in his next jumps;   X.twirl('a');   X.slide('a', angle | null, metres a second)
export function stand(T) {
  if (T.stand) return T.stand; const t0 = T.tick, H = { a: { used: 0 }, b: { used: 0 } };
  const X = { hover(w, on) { H[w].on = on; }, twirl(w) { T.P[w].twirl = (T.P[w].twirl || 0) + 1; }, slide(w, a, v = 5) { H[w].sl = a; H[w].v = v; if (a == null) T.P[w].slide = null; },
    // thrown up `h` metres by a pad; pulled to a place (v metres a second); no weight (lift: he holds the button), null = weight again
    up(w, h = 3.9) { const p = T.P[w]; p.vel.y = Math.sqrt(2 * 15 * h); p.ground = false; p.air = 1; }, pull(w, to, v = 12) { H[w].to = to; H[w].tv = v; T.G.pose(w, to ? 'fly' : ''); }, float(w, on, lift) { H[w].fl = on; T.P[w].lift = lift ? 1 : 0; T.G.pose(w, on ? 'float' : ''); } };
  T.tick = (d = 1 / 60) => {
    for (const w of ['a', 'b']) { const p = T.P[w], h = H[w]; if (h.on && !p.ground && p.vel.y < 0.3 && h.used < 0.6 && !p.out) { h.used += d; p.hover = h.used; p.weight = 0; p.vel.y = 0.12 * Math.sin(h.used * 9) - 0.1; } else { p.hover = 0; p.weight = 1; if (p.ground) h.used = 0; }
      if (h.to) { const x = h.to.x - p.pos.x, y = h.to.y - p.pos.y, z = h.to.z - p.pos.z, l = Math.hypot(x, y, z); if (l < 0.35) { X.pull(w, null); p.weight = 1; } else { p.weight = 0; p.ground = false; p.vel.set(x / l * h.tv, y / l * h.tv, z / l * h.tv); p.yaw = Math.atan2(x, z); } }
      if (h.fl) { p.weight = 0; p.vel.y += ((p.lift ? 1.5 : -0.7) - p.vel.y) * Math.min(1, d * 2.5); if (p.ground && p.lift) { p.ground = false; p.pos.y += 0.05; } }
      if (h.sl != null) { const r = p.on && p.on.kind === 'ramp'; p.slide = r ? h.sl : null; if (r) { p.vel.x = Math.sin(h.sl) * h.v; p.vel.z = Math.cos(h.sl) * h.v; p.pos.x += p.vel.x * d * 0; } } }
    t0(d);
  };
  T.step = (s, d = 1 / 60) => { for (let t = 0; t < s - 1e-9; t += d) T.tick(d); T.E.draw(); return [T.E.tris, T.E.calls]; };
  return (T.stand = X);
}
// a gadget of plain shapes with the measures of MODELS.md:   TT.FIG.a.gadget({ mesh: gadget(TT, 0xff8a3d) })
export function gadget(T, color = 0xff8a3d) {
  const { THREE: X, G } = T, g = new X.Group(), M = (c, k = 'matt') => G.mat(k, { color: c }), add = (n, geo, c, p = [0, 0, 0], to = g, k) => { const m = new X.Mesh(geo, M(c, k)); m.name = n; m.position.set(...p); m.castShadow = true; to.add(m); return m; };
  add('body', new X.CylinderGeometry(0.025, 0.025, 0.13, 10), 0x3b3f4c); add('shell', new X.CapsuleGeometry(0.058, 0.14, 4, 12).rotateX(Math.PI / 2), 0xf3efe6, [0, 0.13, 0.03]); add('band', new X.TorusGeometry(0.06, 0.012, 6, 16), color, [0, 0.13, 0.05]); const p = new X.Group(); p.name = 'pop'; p.position.set(0, 0.13, 0.13); g.add(p); add('lens', new X.CylinderGeometry(0.052, 0.036, 0.07, 14).rotateX(Math.PI / 2), color, [0, 0, 0.03], p); add('glass', new X.SphereGeometry(0.036, 10, 6), 0xfff2c0, [0, 0, 0.055], p, 'glow'); const t = new X.Object3D(); t.name = 'tip'; t.position.set(0, 0, 0.085); p.add(t); return g;
}
