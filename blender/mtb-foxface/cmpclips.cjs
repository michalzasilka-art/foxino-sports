// cmpclips.cjs old.glb new.glb : per clip NAME, are the samplers (input/output bytes, interpolation, target node/path) identical?
// Also: are the morph targets (names, every sparse/dense accessor's bytes) identical? Prints JSON.
const fs = require('fs');
function load(f) { const b = fs.readFileSync(f); const l = b.readUInt32LE(12); const j = JSON.parse(b.slice(20, 20 + l)); const bin = b.slice(28 + l); return { j, bin }; }
const CS = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
function view(X, vi, o, cnt, n) { const v = X.j.bufferViews[vi], st = v.byteStride || n, b = (v.byteOffset || 0) + o, out = []; for (let k = 0; k < cnt; k++) out.push(X.bin.slice(b + k * st, b + k * st + n).toString('hex')); return out.join(''); }
function bytes(X, i) {
  const a = X.j.accessors[i], n = CS[a.componentType] * NC[a.type]; let s = a.componentType + a.type + a.count;
  if (a.bufferView !== undefined) s += view(X, a.bufferView, a.byteOffset || 0, a.count, n);
  if (a.sparse) { const sp = a.sparse; s += 'S' + sp.count + view(X, sp.indices.bufferView, sp.indices.byteOffset || 0, sp.count, CS[sp.indices.componentType]) + view(X, sp.values.bufferView, sp.values.byteOffset || 0, sp.count, n); }
  return s;
}
const A = load(process.argv[2]), B = load(process.argv[3]);
const clip = (X, an) => an.channels.map(c => { const s = an.samplers[c.sampler]; return [X.j.nodes[c.target.node].name, c.target.path, s.interpolation, bytes(X, s.input), bytes(X, s.output)].join('|'); }).sort().join('\n');
const ca = Object.fromEntries(A.j.animations.map(a => [a.name, clip(A, a)])), cb = Object.fromEntries(B.j.animations.map(a => [a.name, clip(B, a)]));
const same = [], changed = [], dropped = [], added = [];
for (const k in ca) (k in cb ? (ca[k] === cb[k] ? same : changed) : dropped).push(k);
for (const k in cb) if (!(k in ca)) added.push(k);
const tg = X => X.j.meshes.map(m => JSON.stringify(m.extras && m.extras.targetNames) + m.primitives.map(p => (p.targets || []).map(t => Object.entries(t).map(([k, i]) => k + bytes(X, i)).join()).join()).join()).join();
console.log(JSON.stringify({ clips_old: A.j.animations.length, clips_new: B.j.animations.length, same, changed, dropped, added, morphs_same: tg(A) === tg(B),
  targetNames: B.j.meshes.map(m => m.extras && m.extras.targetNames).filter(Boolean) }, null, 1));
