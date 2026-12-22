// Puts lane C's big places (forest-sets.glb, layout-1-*, layout-2-*) into Toy Trail:  node hookup.cjs <folder with mtb2.js and mtb2world.js>
// Every text must be there exactly once, or nothing is written. Written for mtb2/c2 at b72b44e.
const fs = require('fs'), D = process.argv[2], out = [];
const ed = (f, L) => { let s = fs.readFileSync(D + '/' + f, 'utf8'); for (const [a, b] of L) { const n = s.split(a).length - 1; if (n !== 1) throw new Error(f + ': found ' + n + ' of: ' + a.slice(0, 90)); s = s.replace(a, () => b); } out.push([D + '/' + f, s]); };
ed('mtb2.js', [
  ["const LAYOUTS = ['start', 'finish'];", "const LAYOUTS = ['start', 'finish', '1-forest-edge', '2-pine-forest'];"],
  ["load('sets-kit.glb?v=2')", "Promise.all([load('sets-kit.glb?v=2'), load('forest-sets.glb?v=1')]).then(([a, b]) => { if (a && b) a.add(...b.children); return a || b; })"]]);
ed('mtb2world.js', [
  // the big place is here: no stand-in
  ["  const layout = []; let skipped = 0;", "  const own = (n) => SETS.length && !!o.sets.getObjectByName(n);   // (Blender C's big place is here: no stand-in for it)\n  for (const L of SETS) { if (L.piece === 'forest_old_tree_01') for (const [a, d] of [[3.5, -5.2], [7, -4.6], [10.5, -4.2], [14, -4]]) spot(L.s - a, d, 2); if (L.piece === 'forest_hollow_log_01') for (const d of [-4.7, 4.7]) spot(L.s - 6.2, d, 1.2); }   // (the old tree stays in view as he comes; room for the roots of the hollow tree)\n  const layout = []; let skipped = 0;"],
  ["  for (let i = 0; i < 9; i++) put('fence',", "  if (!own('forest_valley_fence_01')) for (let i = 0; i < 9; i++) put('fence',"],
  ["if (J.over && OVER[J.id]) add(", "if (J.over && OVER[J.id] && !own({ q4: 'forest_stumps_jump_01', q7: 'forest_trunk_01' }[J.id] || '-')) add("],
  ["  { const J = by.q6, L = []; for (let i = 0; i < 5; i++)", "  if (!own('forest_root_drop_01')) { const J = by.q6, L = []; for (let i = 0; i < 5; i++)"],
  ["  { const L = C.log, ch = chunkAt(L.s0 + 7),", "  if (!own('forest_hollow_log_01')) { const L = C.log, ch = chunkAt(L.s0 + 7),"]]);
for (const [f, s] of out) fs.writeFileSync(f, s);
console.log('done');
