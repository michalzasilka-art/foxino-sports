// node aq_pack.cjs <folder of aq_build.py's output> <gltfpack folder> <sports/snow/models/aqua>
// aqua3-full.glb -> aqua3-kit.glb (packed -kn -km -kv -vpf, never -cc: the snow engine's loader has no meshopt decoder; -vpf because the water's shaders read the place in metres) + aqua3.json; checks the packed file against the full one, node by node
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), [, , KIT, PACK, OUT] = process.argv;
const full = path.join(KIT, 'aqua3-full.glb'), small = path.join(KIT, 'aqua3-kit.glb');
execFileSync(process.execPath, [path.join(PACK, 'cli.js'), '-i', full, '-o', small, '-kn', '-km', '-kv', '-vpf'], { stdio: 'inherit' });
const read = (f) => { const b = fs.readFileSync(f), j = JSON.parse(b.slice(20, 20 + b.readUInt32LE(12))), N = {};
  const walk = (m, up) => { const s = (m.scale || [1, 1, 1]).map((v, k) => v * up.s[k]), o = (m.translation || [0, 0, 0]).map((v, k) => v * up.s[k] + up.o[k]), R = { t: 0, mats: new Set(), at: new Set(), lo: [9e9, 9e9, 9e9], hi: [-9e9, -9e9, -9e9] };
    if (m.mesh != null) for (const p of j.meshes[m.mesh].primitives) { R.t += j.accessors[p.indices].count / 3; R.mats.add(j.materials[p.material].name); Object.keys(p.attributes).forEach((x) => R.at.add(x)); const a = j.accessors[p.attributes.POSITION]; for (let k = 0; k < 3; k++) { R.lo[k] = Math.min(R.lo[k], a.min[k] * s[k] + o[k]); R.hi[k] = Math.max(R.hi[k], a.max[k] * s[k] + o[k]); } }
    for (const c of m.children || []) { const q = walk(j.nodes[c], { s, o }); R.t += q.t; q.mats.forEach((x) => R.mats.add(x)); q.at.forEach((x) => R.at.add(x)); for (let k = 0; k < 3; k++) { R.lo[k] = Math.min(R.lo[k], q.lo[k]); R.hi[k] = Math.max(R.hi[k], q.hi[k]); } } return R; };
  for (const n of j.nodes) if (n.name) { const q = walk(n, { s: [1, 1, 1], o: [0, 0, 0] }); if (q.t) N[n.name] = q; } return { N, size: b.length, ext: j.extensionsRequired || [] }; };
const A = read(full), B = read(small); let bad = 0;
for (const n of Object.keys(A.N)) { const a = A.N[n], b = B.N[n]; if (!b) { bad++; console.log('PACK missing', n); continue; } const d = Math.max(...[0, 1, 2].flatMap((k) => [Math.abs(a.lo[k] - b.lo[k]), Math.abs(a.hi[k] - b.hi[k])])), size = Math.max(...a.hi.map((h, k) => h - a.lo[k]));
  if ([...a.mats].sort().join() !== [...b.mats].sort().join() || Math.abs(a.t - b.t) > Math.max(2, a.t * 0.01) || d > Math.max(0.003, size * 0.0002) || !b.at.has('COLOR_0') || (a.at.has('TEXCOORD_0') && !b.at.has('TEXCOORD_0'))) { bad++; console.log('PACK differs', n, a.t, b.t, [...a.mats].join(), [...b.mats].join(), [...b.at].join(), d.toFixed(4)); } }
console.log('PACK', Object.keys(B.N).length, 'nodes', A.size, '->', B.size, 'bytes', B.ext.join(), 'wrong:', bad); if (bad) process.exit(1);
fs.mkdirSync(OUT, { recursive: true }); fs.copyFileSync(small, path.join(OUT, 'aqua3-kit.glb')); const J = JSON.parse(fs.readFileSync(path.join(KIT, 'aqua3.json'))), L = (v) => JSON.stringify(v);
fs.writeFileSync(path.join(OUT, 'aqua3.json'), '{\n' + Object.entries(J).map(([k, v]) => (k === 'pieces' ? ` "pieces": {\n${Object.entries(v).map(([n, p]) => `  ${L(n)}: ${L(p)}`).join(',\n')}\n }` : ` ${L(k)}: ${L(v)}`)).join(',\n') + '\n}\n');
for (const f of ['aqua3-kit.glb', 'aqua3.json']) console.log('PACK out', f, fs.statSync(path.join(OUT, f)).size);
