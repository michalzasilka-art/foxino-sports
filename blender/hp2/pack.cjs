// pack.cjs: the lanes' world GLBs → the game's models/hp2 (quantized only: the FoxSports loader has no meshopt decoder, so no -c).
// node pack.cjs <inDir> <outDir> name:in.glb ...   e.g. bw1:hp2-w1.glb
// Blender's exporter writes two colour layers (COLOR_0 blank white, COLOR_1 the palette) and three.js reads only COLOR_0: the palette is
// moved to COLOR_0 after the pack (gltfpack drops the blank one).
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const GP = process.env.GLTFPACK || 'C:/Users/micha/AppData/Local/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js';
const [inDir, outDir, ...jobs] = process.argv.slice(2);
for (const job of jobs) {
  const [name, file] = job.split(':'), src = path.join(inDir, file), out = path.join(outDir, name + '.glb');
  execFileSync(process.execPath, [GP, '-i', src, '-o', out, '-kn', '-vp', '16'], { stdio: 'pipe' });
  const b = fs.readFileSync(out), jl = b.readUInt32LE(12), J = JSON.parse(b.slice(20, 20 + jl).toString()), rest = b.slice(20 + jl);
  let moved = 0;
  for (const m of J.meshes || []) for (const p of m.primitives) { const A = p.attributes; if (A.COLOR_1 != null) { if (A.COLOR_0 == null) { A.COLOR_0 = A.COLOR_1; moved++; } delete A.COLOR_1; } }
  let js = Buffer.from(JSON.stringify(J)); const pad = (4 - (js.length % 4)) % 4; js = Buffer.concat([js, Buffer.alloc(pad, 0x20)]);
  const head = Buffer.alloc(20); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + js.length + rest.length, 8); head.writeUInt32LE(js.length, 12); head.write('JSON', 16);
  fs.writeFileSync(out, Buffer.concat([head, js, rest]));
  const tris = (J.meshes || []).reduce((a, m) => a + m.primitives.reduce((q, p) => q + (p.indices != null ? J.accessors[p.indices].count / 3 : 0), 0), 0);
  console.log(name, file, '→', fs.statSync(out).size, 'bytes,', tris, 'tris, colour layer moved on', moved, 'primitives');
}
