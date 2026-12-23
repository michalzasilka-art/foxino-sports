// node pack.cjs <folder of plain *-u.glb> [names]     -> sports/snow/models/hp3/*-u.glb (gltfpack: meshopt; names of nodes and materials stay), then: node ../hp3/ulist.cjs
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), [IN, ...NAMES] = process.argv.slice(2), OUT = path.join(__dirname, '..', '..', 'sports', 'snow', 'models', 'hp3');
const root = path.join(process.env.LOCALAPPDATA, 'npm-cache', '_npx'), PK = fs.readdirSync(root).map((d) => path.join(root, d, 'node_modules', 'gltfpack', 'cli.js')).find((f) => fs.existsSync(f)); if (!PK) throw new Error('gltfpack is not in the npx cache');
const read = (f) => { const b = fs.readFileSync(f), L = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + L)); return { j, names: j.nodes.map((n) => n.name).filter(Boolean).sort().join(), tris: j.meshes.reduce((q, m) => q + m.primitives.reduce((w, p) => w + j.accessors[p.indices].count / 3, 0), 0) }; };
let a = 0, b = 0;
for (const f of fs.readdirSync(IN).filter((f) => /-u\.glb$/.test(f) && (!NAMES.length || NAMES.includes(f.replace('-u.glb', ''))))) {
  const i = path.join(IN, f), o = path.join(OUT, f), r = spawnSync(process.execPath, [PK, '-i', i, '-o', o, '-cc', '-kn', '-km', '-vp', '16', '-vn', '10'], { encoding: 'utf8' }); if (r.status) throw new Error(f + ' ' + r.stderr + r.stdout);
  const x = fs.statSync(i).size, y = fs.statSync(o).size, A = read(i), B = read(o); a += x; b += y;
  const lost = A.names.split(',').filter((n) => !B.names.split(',').includes(n)), mats = (q) => [...new Set((q.j.materials || []).map((m) => m.name))].sort().join();
  console.log(f.padEnd(20), (x / 1024).toFixed(0).padStart(5), 'KB ->', (y / 1024).toFixed(0).padStart(4), 'KB', 'triangles', A.tris, B.tris === A.tris ? 'same' : '-> ' + B.tris, lost.length ? 'NODES LOST ' + lost : 'nodes ok', mats(A) === mats(B) ? 'materials ok' : 'MATERIALS ' + mats(A) + ' -> ' + mats(B));
}
console.log('all', (a / 1024).toFixed(0), 'KB ->', (b / 1024).toFixed(0), 'KB');
