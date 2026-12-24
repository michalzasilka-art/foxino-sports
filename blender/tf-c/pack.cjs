// node pack.cjs <kit.glb, full> <kit.json> <gltfpack folder> <shared/future/models> [name = kit]      full -> packed kit.glb + kit.json; every node, material, box, morph and triangle count of the packed file is compared with the full one
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), [, , full, info, PACK, OUT, NAME = 'kit'] = process.argv;
const small = full.replace(/\.glb$/, '-small.glb');
execFileSync(process.execPath, [path.join(PACK, 'cli.js'), '-i', full, '-o', small, '-cc', '-kn', '-km', '-kv', '-ke', '-vpf', '-vtf'], { stdio: 'inherit' });
const read = (f) => {
  const b = fs.readFileSync(f), j = JSON.parse(b.slice(20, 20 + b.readUInt32LE(12))), N = {};
  const walk = (m, up, R) => { const s = (m.scale || [1, 1, 1]).map((v, k) => v * up.s[k]), o = (m.translation || [0, 0, 0]).map((v, k) => v * up.s[k] + up.o[k]);
    if (m.mesh != null) for (const p of j.meshes[m.mesh].primitives) { R.t += j.accessors[p.indices].count / 3; R.v += j.accessors[p.attributes.POSITION].count; R.mats.add(j.materials[p.material].name); R.at.add(Object.keys(p.attributes).sort().join('+')); R.mo = Math.max(R.mo, (p.targets || []).length); const a = j.accessors[p.attributes.POSITION]; for (let k = 0; k < 3; k++) { R.lo[k] = Math.min(R.lo[k], a.min[k] * s[k] + o[k]); R.hi[k] = Math.max(R.hi[k], a.max[k] * s[k] + o[k]); } }
    for (const c of m.children || []) walk(j.nodes[c], { s, o }, R); return R; };
  for (const n of j.nodes) if (n.name) { const q = walk(n, { s: [1, 1, 1], o: [0, 0, 0] }, { t: 0, v: 0, mo: 0, mats: new Set(), at: new Set(), lo: [9e9, 9e9, 9e9], hi: [-9e9, -9e9, -9e9] }); N[n.name] = { ...q, piv: n.translation || [0, 0, 0] }; }
  return { N, j, ext: j.extensionsRequired || [], size: b.length, images: (j.images || []).length };
};
const A = read(full), B = read(small); let bad = 0, worst = 0;
for (const [n, a] of Object.entries(A.N)) {
  const b = B.N[n]; if (!b) { bad++; console.log('PACK missing', n); continue; } if (!a.t) continue;
  const d = Math.max(...[0, 1, 2].flatMap((k) => [Math.abs(a.lo[k] - b.lo[k]), Math.abs(a.hi[k] - b.hi[k])])), S = (q) => [...q].sort().join(); worst = Math.max(worst, d);
  if (S(a.mats) !== S(b.mats) || a.t !== b.t || a.mo !== b.mo || d > Math.max(0.0006, 2.5e-5 * Math.max(...[0, 1, 2].map((k) => a.hi[k] - a.lo[k]))) || S(a.at) !== S(b.at)) { bad++; console.log('PACK differs', n, a.t, b.t, a.mo, b.mo, S(a.mats), S(b.mats), S(a.at), S(b.at), d.toFixed(5)); }
}
// the places on the pictures (uv) must be plain numbers: whole numbers would need a texture's transform, and there is no texture
const uv = B.j.meshes.flatMap((m) => m.primitives).filter((p) => p.attributes.TEXCOORD_0 != null).map((p) => B.j.accessors[p.attributes.TEXCOORD_0]); if (!uv.length || uv.some((a) => a.componentType !== 5126)) { bad++; console.log('PACK uv is squeezed: words and lines of light would be wrong'); }
console.log('PACK', Object.keys(B.N).length, 'nodes', A.size, '->', B.size, 'bytes', B.ext.join(), 'materials', B.j.materials.map((m) => m.name).join(' '), 'worst place', worst.toFixed(5), 'm, wrong:', bad);
if (bad) process.exit(1);
fs.mkdirSync(OUT, { recursive: true }); fs.copyFileSync(small, path.join(OUT, NAME + '.glb')); fs.copyFileSync(info, path.join(OUT, NAME + '.json'));
