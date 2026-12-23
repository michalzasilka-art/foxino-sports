// Packs a built Rob and proves that nothing changed: every clip, every node, every corner, packed against unpacked.
//   node rob_pack.cjs <built.glb> <sports/models/rob2/name>        writes name.glb and name.json
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process'), { Model } = require('./rob_view.cjs');
const [, , src, dst] = process.argv, G = path.join(process.env.LOCALAPPDATA, 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js'), tmp = src.replace(/\.glb$/, '.plain.glb'), F = ['-kn', '-km', '-kv', '-vpf', '-ar', '14', '-at', '16'];
const run = (o, x) => execFileSync(process.execPath, [G, '-i', src, '-o', o, ...x, ...F], { stdio: 'pipe' }).toString();
fs.mkdirSync(path.dirname(dst), { recursive: true }); run(dst + '.glb', ['-cc']); run(tmp, []);
const A = new Model(src), B = new Model(tmp), J = JSON.parse(fs.readFileSync(src.replace(/\.glb$/, '.json'), 'utf8')); let worst = 0, at = '';
const pts = (M, o) => { const m = {}; for (const lod of [0, 1, 2]) for (const p of M.pose({ ...o, lod })) { const k = p.node; (m[k] = m[k] || []).push(p); } return m; };
for (const clip of Object.keys(J.clips)) { const L = A.length(clip), l = B.length(clip); if (Math.abs(L - l) > 0.002) throw new Error(`${clip}: length ${L} -> ${l}`);
  for (const f of [0, 0.23, 0.5, 0.77, 1]) { const a = pts(A, { clip, t: L * f }), b = pts(B, { clip, t: L * f });   // (the box of every part: gltfpack puts the corners in another order)
    for (const k in a) { if (!b[k]) throw new Error('lost ' + k); const box = (P) => { const q = [9, 9, 9, -9, -9, -9]; for (const p of P) for (let i = 0; i < p.P.length; i++) { const e = i % 3; q[e] = Math.min(q[e], p.P[i]); q[3 + e] = Math.max(q[3 + e], p.P[i]); } return q; }, x = box(a[k]), y = box(b[k]), d = Math.max(...x.map((v, i) => Math.abs(v - y[i]))); if (d > worst) { worst = d; at = `${clip} ${(L * f).toFixed(2)} ${k}`; } } } }
const nm = (M) => M.j.nodes.map((n) => n.name).filter(Boolean).sort().join(), uv = B.j.meshes[B.j.nodes.find((n) => n.name === 'Screen').mesh].primitives[0].attributes.TEXCOORD_0 != null;
const hits = Object.fromEntries(Object.entries(J.clips).filter(([, c]) => c.hit).map(([n, c]) => [n.replace(/^tn_/, ''), c.hit.t]));
if (Object.keys(hits).length) {   // (when the racket meets the ball, also in the file itself: gltf.userData.hits)
  const b = fs.readFileSync(dst + '.glb'), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)); j.extras = { ...(j.extras || {}), hits }; let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - (s.length % 4)) % 4, 32)]);
  const rest = b.subarray(20 + n), h = Buffer.from(b.subarray(0, 20)); h.writeUInt32LE(20 + s.length + rest.length, 8); h.writeUInt32LE(s.length, 12); fs.writeFileSync(dst + '.glb', Buffer.concat([h, s, rest])); }
J.bytes = fs.statSync(dst + '.glb').size; fs.writeFileSync(dst + '.json', JSON.stringify(J, null, 1) + '\n'); fs.unlinkSync(tmp);
console.log(`${path.basename(dst)}.glb ${(J.bytes / 1024).toFixed(0)} KB, clips ${Object.keys(J.clips).length}, furthest off ${(worst * 1000).toFixed(1)} mm (${at}), all names kept ${nm(A) === nm(B)}, screen UV ${uv}, materials ${B.j.materials.map((m) => m.name)}`);
