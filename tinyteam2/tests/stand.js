// TINY TEAM 2 · a stand-in for the engine's part of hover, twirl and slide (Coder 5; tests only, until tf/c2 brings the real one):
//   const X = stand(TT);   X.hover('a', true) = he hovers in his next jumps;   X.twirl('a');   X.slide('a', angle | null, metres a second)
export function stand(T) {
  if (T.stand) return T.stand; const t0 = T.tick, H = { a: { used: 0 }, b: { used: 0 } };
  const X = { hover(w, on) { H[w].on = on; }, twirl(w) { T.P[w].twirl = (T.P[w].twirl || 0) + 1; }, slide(w, a, v = 5) { H[w].sl = a; H[w].v = v; if (a == null) T.P[w].slide = null; } };
  T.tick = (d = 1 / 60) => {
    for (const w of ['a', 'b']) { const p = T.P[w], h = H[w]; if (h.on && !p.ground && p.vel.y < 0.3 && h.used < 0.6 && !p.out) { h.used += d; p.hover = h.used; p.weight = 0; p.vel.y = 0.12 * Math.sin(h.used * 9) - 0.1; } else { p.hover = 0; p.weight = 1; if (p.ground) h.used = 0; }
      if (h.sl != null) { const r = p.on && p.on.kind === 'ramp'; p.slide = r ? h.sl : null; if (r) { p.vel.x = Math.sin(h.sl) * h.v; p.vel.z = Math.cos(h.sl) * h.v; p.pos.x += p.vel.x * d * 0; } } }
    t0(d);
  };
  T.step = (s, d = 1 / 60) => { for (let t = 0; t < s - 1e-9; t += d) T.tick(d); T.E.draw(); return [T.E.tris, T.E.calls]; };
  return (T.stand = X);
}
