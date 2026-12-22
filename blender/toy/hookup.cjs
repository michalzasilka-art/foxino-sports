// Puts lane C's newest things into Toy Trail:  node hookup.cjs <folder with mtb2.js and mtb2world.js>
// Two groups: the small funny things (layout-3-fun.json) and the rounder far trees (_LOD4). A group that is in already is left alone.
// Every text of a group must be there exactly once, or nothing at all is written. Written for mtb2/c2 at cd14442.
const fs = require('fs'), D = process.argv[2], out = {}, rd = (f) => out[f] ?? (out[f] = fs.readFileSync(D + '/' + f, 'utf8'));
const ed = (name, f, mark, L) => { let s = rd(f); if (s.includes(mark)) return console.log(name, f, 'is in already'); for (const [a, b] of L) { const n = s.split(a).length - 1; if (n !== 1) throw new Error(f + ': found ' + n + ' of: ' + a.slice(0, 90)); s = s.replace(a, () => b); } out[f] = s; console.log(name, f, 'done'); };
ed('funny things', 'mtb2.js', "'3-fun'", [
  ["'1-forest-edge', '2-pine-forest']", "'1-forest-edge', '2-pine-forest', '3-fun']"],
  ["forest-sets.glb?v=1", "forest-sets.glb?v=2"], ["layout-${n}.json?v=2", "layout-${n}.json?v=3"]]);
ed('funny things', 'mtb2world.js', 'const FUN = SETS.filter', [
  // a small free view of each funny thing as he comes (trees), no grey rock behind the grey tyre
  ["  const layout = []; let skipped = 0;", "  const FUN = SETS.filter((L) => /^forest_(log_pile|birdhouse|hammock|boot|swing|kite|picnic|socks)_/.test(L.piece));   // (Blender C's small funny things: a free view of each as he comes)\n  for (const L of FUN) { for (const [a, k, r] of [[3.5, 0.92, 1.7], [7, 0.84, 1.4], [11, 0.76, 1.1]]) spot(L.s - a, L.d * k, r); if (L.piece === 'forest_swing_01') for (const [a, e] of [[3.5, 1.5], [6, 2.5]]) spot(L.s + a, L.d + Math.sign(L.d) * e, 2.4); }\n  const inView = (p, s, d) => FUN.some((L) => { const a = L.s - s, e = Math.abs(d - L.d * (1 - Math.max(0, a) / 36)); return Math.abs(a) < 1.5 ? e < 2 : /^(bush|rock|boulder|stump)$/.test(p) && a > -2.6 && a < 9 && e < 1.9; });\n  const layout = []; let skipped = 0;"],
  // bushes, rocks and stumps keep out of that view too
  ["(!x.force && (why(Q, s, d, k)", "(!x.force && (inView(piece, s, d) || why(Q, s, d, k)"]]);
ed('far trees', 'mtb2.js', 'forest-kit.glb?v=3', [["forest-kit.glb?v=2", "forest-kit.glb?v=3"]]);
ed('far trees', 'mtb2world.js', "'_LOD4'", [
  // High only: the kit's own far version (54 triangles, a round front without a back) in the place of the 20-sided ball
  ["if (K.far) G.push(F.g);", "const R4 = !LOW && K.far ? kitGeo(K.n + '_LOD4', K.k) : null; if (K.far) G.push(R4 || F.g);"],
  ["PIECES[p] = { cull: K.cull,", "PIECES[p] = { face: !!R4, cull: K.cull,"],
  // it also takes over from LOD3 (90 triangles), and it always looks at the lens
  ["const im = x.ims[l]; if (!im) continue; const j = x.c[l]; if (j >= im.instanceMatrix.count) continue; im.instanceMatrix.array.set(I.m, j * 16);", "if (x.Q.face && l === 2) l = 3; const im = x.ims[l]; if (!im) continue; const j = x.c[l]; if (j >= im.instanceMatrix.count) continue; const A = im.instanceMatrix.array, o = j * 16; A.set(I.m, o); if (x.Q.face && l === 3) { const q = I.m[5] / (Math.hypot(dx, dz) || 1); A[o] = A[o + 10] = -dz * q; A[o + 2] = dx * q; A[o + 8] = -dx * q; }"]]);
for (const f in out) fs.writeFileSync(D + '/' + f, out[f]);
