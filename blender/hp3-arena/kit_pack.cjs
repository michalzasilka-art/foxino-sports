// node kit_pack.cjs <folder of kit.py's output> <gltfpack folder> <sports/snow/models/hp3> [arena-kit | arena-big]
// arena-kit-full.glb -> arena-kit.glb (packed -cc -kn -km -vpf) + arena-kit.json; checks the packed file against the full one, piece by piece
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), [, , KIT, PACK, OUT, NAME = 'arena-kit'] = process.argv;
const full = path.join(KIT, NAME + '-full.glb'), small = path.join(KIT, NAME + '.glb');
execFileSync(process.execPath, [path.join(PACK, 'cli.js'), '-i', full, '-o', small, '-cc', '-kn', '-km', '-vpf'], { stdio: 'inherit' });
const read = (f) => {
  const b = fs.readFileSync(f), j = JSON.parse(b.slice(20, 20 + b.readUInt32LE(12))), N = {};
  const walk = (m, up, R) => { const s = (m.scale || [1, 1, 1]).map((v, k) => v * up.s[k]), o = (m.translation || [0, 0, 0]).map((v, k) => v * up.s[k] + up.o[k]);
    if (m.mesh != null) for (const p of j.meshes[m.mesh].primitives) { R.t += j.accessors[p.indices].count / 3; R.mats.add(j.materials[p.material].name); R.at.add(Object.keys(p.attributes).sort().join('+')); const a = j.accessors[p.attributes.POSITION]; for (let k = 0; k < 3; k++) { R.lo[k] = Math.min(R.lo[k], a.min[k] * s[k] + o[k]); R.hi[k] = Math.max(R.hi[k], a.max[k] * s[k] + o[k]); } }
    for (const c of m.children || []) walk(j.nodes[c], { s, o }, R); return R; };
  for (const n of j.nodes) if (n.name) { const q = walk(n, { s: [1, 1, 1], o: [0, 0, 0] }, { t: 0, mats: new Set(), at: new Set(), lo: [9e9, 9e9, 9e9], hi: [-9e9, -9e9, -9e9] }); if (q.t) N[n.name] = q; }
  return { N, ext: j.extensionsRequired || [], size: b.length, images: (j.images || []).length };
};
const A = read(full), B = read(small); let bad = 0;
for (const [n, a] of Object.entries(A.N)) {
  const b = B.N[n]; if (!b) { bad++; console.log('PACK missing', n); continue; }
  const d = Math.max(...[0, 1, 2].flatMap((k) => [Math.abs(a.lo[k] - b.lo[k]), Math.abs(a.hi[k] - b.hi[k])])), S = (q) => [...q].sort().join(), uv = [...a.mats].includes('M_ToySnow') && !S(b.at).includes('TEXCOORD_0');
  if (S(a.mats) !== S(b.mats) || a.t !== b.t || d > 0.004 || uv) { bad++; console.log('PACK differs', n, a.t, b.t, S(a.mats), S(b.mats), S(b.at), d.toFixed(4)); }
}
console.log('PACK', Object.keys(B.N).length, 'pieces', A.size, '->', B.size, 'bytes', B.ext.join(), B.images, 'picture, wrong:', bad);
if (bad) process.exit(1);
fs.mkdirSync(OUT, { recursive: true }); fs.copyFileSync(small, path.join(OUT, NAME + '.glb'));
const I = JSON.parse(fs.readFileSync(path.join(KIT, NAME + '.json'))), l = JSON.stringify;
fs.writeFileSync(path.join(OUT, NAME + '.json'), '{' + Object.entries(I).map(([k, v]) => (k === 'pieces' ? `\n "pieces": {\n${Object.entries(v).map(([n, p]) => `  ${l(n)}: ${l(p)}`).join(',\n')}\n }` : `\n ${l(k)}: ${l(v)}`)).join(',') + '\n}\n');
for (const f of [NAME + '.glb', NAME + '.json']) console.log('PACK out', f, fs.statSync(path.join(OUT, f)).size);
