// the real game in Node (Coder 4's sim.cjs) with my unpacked pieces in it:  GLB="a-full.glb,b-full.glb" OUT=x.png SHOTS="600,630" node hk_sim.cjs [right]      the same settings as sim.cjs; HP3=<worktree of hp3/c4>
const fs = require('fs'), path = require('path'), Module = require('module'), HP = process.env.HP3 || path.join(__dirname, '..', '..', '..', 'hp3'), F = path.join(HP, 'blender', 'hp3', 'sim.cjs');
let t = fs.readFileSync(F, 'utf8'); const at = 'const G = window.HP3, S = G.S,'; if (t.split(at).length !== 2) throw new Error('sim.cjs changed');
t = t.replace(at, `{ const { GLTFLoader: L } = await import(url('gltf.mjs')); for (const f of ${JSON.stringify((process.env.GLB || '').split(',').filter(Boolean))}) { const b = fs.readFileSync(f), g = (await new Promise((ok, no) => new L().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '', ok, no))).scene;
  g.traverse((o) => { if (!o.isMesh) return; const m = o.material; o.material = /Snow/.test(m.name) ? window.HP3.W.mats.ground : /Glow/.test(m.name) ? new THREE.MeshBasicMaterial({ vertexColors: true }) : new THREE.MeshLambertMaterial({ vertexColors: true, name: m.name }); });
  for (const n of [...g.children]) if (!/_LOD\\d/.test(n.name)) { const p = window.HP3.W.pieces[n.name]; console.log('piece', n.name, p ? 'in its place' : 'NO PLACE'); if (p) (globalThis.PUT || ((W, n) => W.swap(n.name, n)))(window.HP3.W, n); } } }
  ` + at);
const m = new Module(F); m.filename = F; m.paths = Module._nodeModulePaths(path.dirname(F)); if (process.env.PRE) require(path.resolve(process.env.PRE)); m._compile(t, F);
