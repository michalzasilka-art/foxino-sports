// node pack.cjs <folder with wall-N.glb> [N ..]      -> sports/snow/models/climb5/ (gltfpack: meshopt; the names of parts and materials stay)
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), IN = process.argv[2], OUT = path.join(__dirname, '..', '..', 'sports', 'snow', 'models', 'climb5');
const root = path.join(process.env.LOCALAPPDATA, 'npm-cache', '_npx'), PK = fs.readdirSync(root).map((d) => path.join(root, d, 'node_modules', 'gltfpack', 'cli.js')).find((f) => fs.existsSync(f)); if (!PK) throw new Error('gltfpack is not in the npx cache');
fs.mkdirSync(OUT, { recursive: true });
for (const n of process.argv[3] ? process.argv.slice(3) : ['1']) { const i = path.join(IN, `wall-${n}.glb`), o = path.join(OUT, `wall-${n}.glb`), r = spawnSync(process.execPath, [PK, '-i', i, '-o', o, '-cc', '-kn', '-km', '-vp', '16', '-vn', '10', '-vc', '8'], { encoding: 'utf8' }); if (r.status) throw new Error(r.stderr + r.stdout);
  console.log(n, [i, o].map((f) => (fs.statSync(f).size / 1024).toFixed(0) + ' KB').join(' -> ')); }
