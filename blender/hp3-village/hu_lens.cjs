// node hu_lens.cjs <out.json>      where the lens of the real game stands, as every farmhouse sees it: four rides in Node (right and wrong answers, upright and sideways), about three minutes, no browser, no token.
//   out: { home_l1: [[x, y, z, dx, dy, dz], ...], ... } in the house's own Blender axes (metres; d = the way the lens looks), all places of a house together. hu_seen.py drops the faces that no lens ever sees.
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process'), SIM = path.join(__dirname, '..', 'hp3', 'sim.cjs');
if (process.argv[2] === '--one') {
  const Module = require('module'), out = process.argv[4], mode = process.argv[3], J = path.join(__dirname, '..', '..', 'sports', 'snow', 'models', 'hp3', 'hp3-village.json');
  let t = fs.readFileSync(SIM, 'utf8').replace(/^#!.*\n/, '');
  const b = "if (TRI && S.phase !== 'start' && n % 4 === 0) {"; if (t.split(b).length !== 2) throw new Error('sim.cjs changed');
  t = t.replace(b, `if (S.phase !== 'start' && n % 4 === 0) { const e = cam.matrixWorld.elements; (globalThis.LENS ||= []).push([cam.position.x, cam.position.y, cam.position.z, -e[8], -e[9], -e[10]]); } if (false) {`);
  const c = "if (TRI) { const L = TT"; if (t.split(c).length !== 2) throw new Error('sim.cjs changed');
  t = t.replace(c, `if (TRI) { const PL = JSON.parse(fs.readFileSync(${JSON.stringify(J)}, 'utf8'))['hp3-street'], T = G.T, R = {}; for (const k in PL) { if (!/^home_/.test(k)) continue; R[k] = []; for (const p of PL[k].place) { const q = T.pos(p.s, p.d, {}), y = (p.base === 'ground' ? T.ground(p.s, p.d) : T.y(p.s)) + (p.up || 0), M4 = new THREE.Matrix4().compose(new THREE.Vector3(q.x, y, q.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(p.tilt || 0, T.heading(p.s) + (p.turn || 0), 0)), new THREE.Vector3(1, 1, 1)).invert(), a = new THREE.Vector3(), b = new THREE.Vector3(); for (const l of LENS) { a.set(l[0], l[1], l[2]).applyMatrix4(M4); if (a.length() > 95) continue; b.set(l[3], l[4], l[5]).transformDirection(M4); R[k].push([a.x, -a.z, a.y, b.x, -b.z, b.y].map((x) => +x.toFixed(2))); } } } fs.writeFileSync(${JSON.stringify(out)}, JSON.stringify(R)); console.log('LENS', LENS.length, JSON.stringify(Object.fromEntries(Object.entries(R).map(([k, L]) => [k, L.length])))); process.exit(0); } if (TRI) { const L = TT`);
  process.argv = [process.argv[0], SIM, mode, '2600']; process.env.ULTRA = '1'; process.env.TRI = '20';
  const m = new Module(SIM, null); m.filename = SIM; m.paths = Module._nodeModulePaths(path.dirname(SIM)); m._compile(t, SIM);
} else {
  const all = {}; let i = 0;
  for (const land of [0, 1]) for (const mode of ['right', 'wrong']) { const f = path.join(os.tmpdir(), `lens-${process.pid}-${i++}.json`); const o = execFileSync(process.execPath, [__filename, '--one', mode, f], { maxBuffer: 1e8, env: { ...process.env, ...(land ? { SW: '422', SHH: '195' } : {}) } }).toString(); console.log(mode, land ? 'sideways' : 'upright', (o.match(/LENS.*/) || ['no lens'])[0]); const R = JSON.parse(fs.readFileSync(f)); fs.unlinkSync(f); for (const k in R) (all[k] ||= []).push(...R[k]); }
  fs.writeFileSync(process.argv[2], JSON.stringify(all)); console.log('written', process.argv[2]);
}
