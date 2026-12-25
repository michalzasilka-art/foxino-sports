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
