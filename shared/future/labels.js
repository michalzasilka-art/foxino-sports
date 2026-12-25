// FUTURE KIT · WHERE THE LABELS STAND (Coder 1, 24 Dec 2026): no label covers another one and none is behind the card. Used by tasktags.js and wordpick.js, for every lens in every picture. No imports
//   const lay = makeLayout(eye)          eye(t, cam) → { x, w (half), y (the foot), h } in parts of the picture (-1..1; w <= 0: not in it)
//   lay(cam, n, dt, list) → Map(t → how much higher it stands (parts of the picture; below 0: lower))      n = the number of the picture (worked out once for each lens)
//   ROOF.of = (cam) => ({ top, x, y })          what covers the upper edge: top = the foot of the card; x, y = the right edge and the foot of a card at the left side. Set by the game (levels/calm.js); without it the edge of the picture
export const ROOF = { of: null };
const O = [];
// what would lie on a lower one goes up until it stands over it → b.up
export function lift(B, n = B.length) {
  O.length = 0; for (let i = 0; i < n; i++) { const b = B[i]; b.up = 0; if (b.w <= 0) continue; let j = O.length; while (j > 0 && B[O[j - 1]].y > b.y + 0.07) j--; O.splice(j, 0, i); }
  for (let i = 1; i < O.length; i++) { const b = B[O[i]]; let u = b.y; for (let again = true, m = 0; again && m < 9; m++) { again = false; for (let j = 0; j < i; j++) { const c = B[O[j]], f = c.y + c.up; if (Math.abs(b.x - c.x) < b.w + c.w - 0.12 * Math.min(b.w, c.w) && u < f + c.h + 0.008 && u + b.h + 0.008 > f) { u = f + c.h + 0.01; again = true; } } } b.up = u - b.y; } return B;
}
// then nothing stands behind the card: from the top down each one goes under the roof, and under the one that had to go down before it. (What is far over the picture stays there: it is not asked)
export function under(B, R, n = B.length) {
  O.length = 0; let hit = false; const top = (b) => (R && R.x > -1 && b.x - b.w < R.x ? Math.min(R.top, R.y) : R ? R.top : 0.99); for (let i = 0; i < n; i++) { const b = B[i]; if (b.w <= 0 || b.y > 1.15) continue; if (b.y + b.up + b.h > top(b) + 0.004) hit = true; let j = O.length; while (j > 0 && B[O[j - 1]].y + B[O[j - 1]].up < b.y + b.up) j--; O.splice(j, 0, i); }
  if (hit) for (let i = 0; i < O.length; i++) { const b = B[O[i]]; let u = Math.min(b.y + b.up, top(b) - b.h); for (let again = true, m = 0; again && m < 9; m++) { again = false; for (let j = 0; j < i; j++) { const c = B[O[j]], f = c.y + c.up; if (Math.abs(b.x - c.x) < b.w + c.w - 0.12 * Math.min(b.w, c.w) && u < f + c.h + 0.008 && u + b.h + 0.008 > f) { u = f - b.h - 0.01; again = true; } } } b.up = u - b.y; } return B;
}
export function makeLayout(eye) {
  const LAY = new WeakMap();
  return (cam, n, dt, list) => { let C = LAY.get(cam); if (!C) LAY.set(cam, C = { n: -1, m: new Map() }); if (C.n === n) return C.m; const k = 1 - Math.exp(-9 * dt * (C.n < 0 ? 1 : n - C.n)); C.n = n; const A = list(cam), B = A.map((t) => eye(t, cam)); under(lift(B), ROOF.of && ROOF.of(cam)); for (const t of C.m.keys()) if (!A.includes(t)) C.m.delete(t); A.forEach((t, i) => { const v = B[i].w > 0 ? B[i].up : 0, u = C.m.get(t); C.m.set(t, u == null ? v : u + (v - u) * k); }); return C.m; };
}
// THE SIGN OF THE HAND (handsign.js: the thing he would take now) never stands on a word: it goes under the label it would cover, or to its edge.
//   note(r, scene, cam, x, y, z, w, h)          called by every label as it is drawn: its middle before the lens (z < 0) and its size. The signs are drawn after the labels, so they know all of them. The first label of a scene tells the signs
const DRAWN = { f: -1, cam: null, L: [] }, HOOKED = new WeakSet(), frame = (r) => (r && r.info ? r.info.render.frame : 0);
export function note(r, scene, cam, x, y, z, w, h) {
  const f = frame(r), E = cam.projectionMatrix.elements, d = Math.max(0.5, -z); if (DRAWN.f !== f || DRAWN.cam !== cam) { DRAWN.f = f; DRAWN.cam = cam; DRAWN.L = []; } if (z < -0.5) DRAWN.L.push({ x: x * E[0] / d, y: (y - h / 2) * E[5] / d, w: w * E[0] / d / 2, h: h * E[5] / d });
  if (scene && scene.isScene && !HOOKED.has(scene)) { HOOKED.add(scene); for (const o of scene.children) if (o.name === 'hand-sign') o.onBeforeRender = (r2, s2, c2) => beside(o, r2, c2); }
}
const over = (S, x, y, b) => Math.min(Math.min(x + S.w, b.x + b.w) - Math.max(x - S.w, b.x - b.w), Math.min(y + S.h, b.y + b.h) - Math.max(y, b.y)), GAP = 0.006;
// where the sign S (x, y = its foot, w = half, h) stands so that it covers none of the labels L → { x, y }
export function free(S, L) {
  let b = null, m = 0; for (const q of L) { const v = over(S, S.x, S.y, q); if (v > m) { m = v; b = q; } } if (!b) return { x: S.x, y: S.y };
  const mid = b.y + b.h / 2 - S.h / 2, side = Math.sign(S.x - b.x) || 1, C = [[S.x, b.y - S.h - GAP], [b.x + side * (b.w + S.w + GAP), mid], [b.x - side * (b.w + S.w + GAP), mid], [S.x, b.y + b.h + GAP]]; let best = C[0], v0 = 1e9;
  C.forEach(([x, y], i) => { const out = Math.max(0, Math.abs(x) + S.w - 0.98, -0.98 - y, y + S.h - 0.98), v = i * 0.01 + 5 * out + L.reduce((n, q) => n + Math.max(0, over(S, x, y, q)), 0) * 5; if (v < v0) { v0 = v; best = [x, y]; } }); return { x: best[0], y: best[1] };
}
function beside(o, r, cam) {
  const u = o.userData, f = frame(r); if (DRAWN.f !== f || DRAWN.cam !== cam || !DRAWN.L.length) { u.go = null; return; }
  const M = cam.matrixWorldInverse.elements, W = cam.matrixWorld.elements, E = cam.projectionMatrix.elements, p = o.position, x = M[0] * p.x + M[4] * p.y + M[8] * p.z + M[12], y = M[1] * p.x + M[5] * p.y + M[9] * p.z + M[13], z = M[2] * p.x + M[6] * p.y + M[10] * p.z + M[14], d = -z; if (d < 0.5) return;
  const kx = E[0] / d, ky = E[5] / d, S = { x: x * kx, y: y * ky, w: 0.4 * o.scale.x * kx, h: o.scale.y * ky }, q = free(S, DRAWN.L), g = u.go = u.go || { x: q.x - S.x, y: q.y - S.y }; g.x += (q.x - S.x - g.x) * 0.3; g.y += (q.y - S.y - g.y) * 0.3;   /* (it glides there) */
  const X = x + g.x / kx, Y = y + g.y / ky, T = o.matrixWorld.elements; T[12] = W[0] * X + W[4] * Y + W[8] * z + W[12]; T[13] = W[1] * X + W[5] * Y + W[9] * z + W[13]; T[14] = W[2] * X + W[6] * Y + W[10] * z + W[14];
}
