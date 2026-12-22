// MOUNTAIN BIKE: the heavy timber of the smaller ramps (Blender B, 22 Dec 2026). It lays the pieces of ramp-kit.glb along any ramp of course.json.
//   import { timberRamp } from './mtb2ramps.js?v=1';
//   const g = timberRamp(F, T, piece, far);   // F = the ramp in C.features, T = makeTrack(C), piece(name) = that node as { attributes: { position, normal, color }, index } with float arrays (kitGeo of
//                                             // mtb2world.js), far = true: the light version. -> { position, normal, color (Float32Array), index (Uint16Array) } in world axes: one mesh, one draw call a ramp
// No three.js in here, so the same file runs in Node (ex_ramps_check.mjs). What he rides on lies on T.ride, 1 cm over it (5 cm at the very foot, where the earth has the same height).
export const LOOKS = { q1: 'a', q3: 'b', q4: 'b', q6: 'c', q7: 'c', q10: 'a', q11: 'b', q13: 'a' };   // a = planks across, b = half logs, c = old broken boards. Any ramp may take any look
const HALF = 2, DEEP = 0.35, NOM = [0.45, 1.15, 2.3], LIMIT = [0.65, 1.6], SUNK = 0.35, LIP = 0.35, BOARD = { a: 1.1, b: 1.4, c: 1.1 }, rnd = (k) => { const w = Math.sin(k * 12.9898 + 4.1) * 43758.5453; return w - Math.floor(w); };

export function timberRamp(F, T, piece, far = false, look = LOOKS[F.jump] || 'a') {
  const P = [], N = [], K = [], I = [], L = F.s1 - F.s0, end = F.s1 - 1e-3, pt = {}, seed = Math.round(F.s0), clamp = (s) => Math.min(end, s);
  const up = (s) => T.ride(clamp(s), 0) - T.ride(clamp(s), 0, false, true), lift = (s) => 0.01 + 0.04 * Math.max(0, 1 - up(s) / 0.12), top = (s) => T.ride(clamp(s), 0) + lift(s), slope = (s) => { const b = clamp(s + 0.1), a = b - 0.2; return (top(b) - top(a)) / 0.2; };
  // one piece: y 0 .. of it lies at s = at + y * step; H = its own height (what lies deeper than DEEP is stretched to the ground)
  function lay(name, at, step, H, k) {
    const g = piece(name + (far ? '_LOD1' : '')) || piece(name); if (!g) return; const p = g.attributes.position.array, n = g.attributes.normal.array, c = g.attributes.color.array, ix = g.index.array, o = P.length / 3, flip = k != null && rnd(k) < 0.5 ? -1 : 1, t = k == null ? 1 : 0.93 + 0.13 * rnd(k + 40);
    for (let i = 0; i < p.length; i += 3) {
      const x = p[i] * flip, y = p[i + 1], s = at - p[i + 2] * step, d = x + (F.halfWidth - HALF) * Math.max(-1, Math.min(1, x)), S = top(s), m = slope(s), q = 1 / Math.hypot(1, m), h = T.heading(s); let Y = S + y, u = n[i + 1], f = -n[i + 2];
      if (y < -DEEP) { const w = (-y - DEEP) / (H - DEEP), low = T.ground(clamp(s), d) - SUNK; Y = Math.min(S - DEEP, S - DEEP + (low - S + DEEP) * w); } else { const a = u; u = a * q + f * m * q; f = f * q - a * m * q; }   // (the deck and its beams tilt with the slope, the legs stay as they are)
      T.pos(s, d, pt); P.push(pt.x, Y, pt.z); const r = n[i] * flip, sh = Math.sin(h), ch = Math.cos(h); N.push(-ch * r + sh * f, u, sh * r + ch * f); K.push(c[i] * t, c[i + 1] * t, c[i + 2] * t); }
    for (let i = 0; i < ix.length; i += 3) I.push(o + ix[i], o + ix[i + (flip < 0 ? 2 : 1)], o + ix[i + (flip < 0 ? 1 : 2)]); }
  const n = Math.round((L - LIP) / (far ? 1.1 : BOARD[look])), step = (L - LIP) / n, a = `ramp_${look}_`;
  for (let i = 0; i < n; i++) lay(a + 'deck_' + (far ? 1 : 1 + Math.floor(rnd(seed + i) * 2.999)), F.s0 + i * step, step, 1, seed + i);
  const m = Math.floor(L / 2 + 0.05), b = Math.min(1.08, L / 2 / m) >= 1.08 ? 1 : L / 2 / m; for (let i = 0; i < m; i++) { const s = F.s1 - 2 * b * (i + 1), h = up(F.s1 - 2 * b * i - 0.2 * b), c = h < LIMIT[0] ? 0 : h < LIMIT[1] ? 1 : 2; lay(`${a}bay_${c + 1}`, s, b, NOM[c], look === 'c' ? seed + i * 7 : null); }
  const hi = up(end) > 0.9; lay(a + 'lip_' + (hi ? 2 : 1), F.s1, 1, NOM[2]); if (!far) lay(a + 'foot', F.s0, 1, 1);
  return { position: new Float32Array(P), normal: new Float32Array(N), color: new Float32Array(K), index: new Uint16Array(I) };
}
