// node pack.cjs <folder with hp3-small.glb and street.json>      -> sports/snow/models/hp3/hp3-small.glb (gltfpack: meshopt; the names of nodes and materials stay), and the places into sports/snow/hp3street.js
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), IN = process.argv[2], S = path.join(__dirname, '..', '..', 'sports', 'snow'), N = 'hp3-small.glb', i = path.join(IN, N), o = path.join(S, 'models', 'hp3', N);
const root = path.join(process.env.LOCALAPPDATA, 'npm-cache', '_npx'), PK = fs.readdirSync(root).map((d) => path.join(root, d, 'node_modules', 'gltfpack', 'cli.js')).find((f) => fs.existsSync(f)); if (!PK) throw new Error('gltfpack is not in the npx cache');
const r = spawnSync(process.execPath, [PK, '-i', i, '-o', o, '-cc', '-kn', '-km', '-vp', '16', '-vn', '10'], { encoding: 'utf8' }); if (r.status) throw new Error(r.stdout + r.stderr);
const J = JSON.parse(fs.readFileSync(path.join(IN, 'street.json'), 'utf8')), F = path.join(S, 'hp3street.js'); let t = fs.readFileSync(F, 'utf8');
for (const [a, b, v] of [[/const CHUNKS = .*;/, 'CHUNKS', J.chunks], [/const FREE = .*;/, 'FREE', J.free]]) t = t.replace(a, () => `const ${b} = ${JSON.stringify(v)};`);
t = t.replace(/const SOLID = .*;/, () => `const SOLID = ${JSON.stringify(J.solid)}, LAMPS = ${JSON.stringify(J.lamps)};`); fs.writeFileSync(F, t);
console.log(N, (fs.statSync(i).size / 1024).toFixed(0), 'KB ->', (fs.statSync(o).size / 1024).toFixed(0), 'KB; chunks', J.chunks.length, 'free', J.free.length, 'solid', J.solid.length, 'lamps', J.lamps.length);
