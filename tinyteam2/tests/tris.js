// TINY TEAM 2 · where the triangles go (Coder 2, 23 Dec 2026). In the page while playing:
//   (await import('/tinyteam2/tests/tris.js')).tris(TT)      -> [all, drawings, [[name, triangles, times drawn], …]]   one picture, both halves and the shadow together ("s " = drawn for the sun's shadow)
export function tris(TT, top = 26) {
  const R = TT.E.renderer, d = R.renderBufferDirect, T = new Map(), I = R.info.render; let all = 0, n = 0;
  R.renderBufferDirect = function (cam, sc, g, m, o, gr) { const a = I.triangles; d.call(R, cam, sc, g, m, o, gr); const k = I.triangles - a; if (k <= 0) return; let q = o, name = ''; while (q && !name) { name = q.name; q = q.parent; } name = (m.isMeshDepthMaterial ? 's ' : '') + (name || '?').replace(/[-_]?\d+$/, ''); const t = T.get(name) || [0, 0]; t[0] += k; t[1]++; T.set(name, t); all += k; n++; };
  try { TT.E.draw(); } finally { R.renderBufferDirect = d; } return [all, n, [...T].map(([k, [a, b]]) => [k, a, b]).sort((a, b) => b[1] - a[1]).slice(0, top)];
}
