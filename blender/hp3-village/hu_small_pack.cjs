// node hu_small_pack.cjs <folder with hp3-small.glb> <models folder>    -> hp3-small-u.glb (gltfpack as Blender D packs hp3-small.glb; names of nodes and materials stay)
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), [, , IN, OUT] = process.argv, i = path.join(IN, 'hp3-small.glb'), o = path.join(OUT, 'hp3-small-u.glb');
const CLI = process.env.GLTFPACK || path.join(process.env.LOCALAPPDATA, 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js');
const r = spawnSync(process.execPath, [CLI, '-i', i, '-o', o, '-cc', '-kn', '-km', '-vp', '16', '-vn', '10'], { encoding: 'utf8' }); if (r.status) throw new Error(r.stdout + r.stderr);
console.log('PACK hp3-small', fs.statSync(i).size, '->', fs.statSync(o).size);
