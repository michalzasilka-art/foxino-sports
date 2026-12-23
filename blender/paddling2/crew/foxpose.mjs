// Foxino in his seat, bent by the game's own rower (pd2row.js), without a browser: the skin matrices of every pose, for foxvest.py.
// node foxpose.mjs <three folder> <pd2row.js> <penalty/models/foxino-football.glb> <out.json>
import fs from 'fs'; import { pathToFileURL as U } from 'url';
const [, , LIB, ROW, FILE, OUT] = process.argv; globalThis.self = globalThis; globalThis.window = globalThis; globalThis.document = { createElementNS: () => ({}) };
const THREE = await import(U(LIB + '/three.module.min.js')), { GLTFLoader } = await import(U(LIB + '/GLTFLoader.js')), tmp = OUT + '.row.mjs'; fs.copyFileSync(ROW, tmp); const { makeRower, MIXAMO } = await import(U(tmp)); fs.unlinkSync(tmp);
// the body without its picture (Node has none)
let b = fs.readFileSync(FILE); { const n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(20 + n); j.materials = [{}]; delete j.textures; delete j.images; delete j.samplers; delete j.extensionsRequired; delete j.extensionsUsed; let s = JSON.stringify(j); while (s.length % 4) s += ' '; const h = Buffer.alloc(20); b.copy(h, 0, 0, 20); h.writeUInt32LE(20 + s.length + bin.length, 8); h.writeUInt32LE(s.length, 12); b = Buffer.concat([h, Buffer.from(s), bin]); }
const raw = (await new Promise((ok, no) => new GLTFLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '', ok, no))).scene, V = () => new THREE.Vector3();
let body = null; raw.traverse((o) => { if (o.isSkinnedMesh) body = o; }); const by = {}; raw.traverse((o) => { if (o.isBone) by[o.name.replace(/^mixamorig[:_]?/, '')] = o; });
raw.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(raw, true), s = 1.3 / (box.max.y - box.min.y), root = new THREE.Group(), G = new THREE.Group(); root.add(raw); raw.scale.setScalar(s); G.add(root); G.updateMatrixWorld(true); root.position.sub(V().setFromMatrixPosition(by.Hips.matrixWorld)).add(new THREE.Vector3(0, .1, 0)); G.scale.setScalar(1.78); G.updateMatrixWorld(true);
const res = { names: body.skeleton.bones.map((x) => x.name.replace(/^mixamorig[:_]?/, '')), poses: {} }, M = new THREE.Matrix4();
const save = (n) => { G.updateMatrixWorld(true); res.poses[n] = body.skeleton.bones.map((x, i) => M.multiplyMatrices(x.matrixWorld, body.skeleton.boneInverses[i]).multiply(body.bindMatrix).toArray()); };
save('rest'); const R = makeRower(THREE, G, MIXAMO, { size: 1.12 }); R.sit();
for (const side of [1, -1]) for (const p of [0, .3, .5, .8]) { R.pose(p, { side, power: 1.3 }); save(`s${side > 0 ? 'L' : 'R'}${p}`); }
R.pose(0, { side: -1 }); R.back(.61, -.436, .1); save('hard');                          // 35 degrees forward, 25 degrees turned (the arms go along)
R.pose(.1, { side: -1, cheer: 1 }); save('cheer'); R.pose(.1, { side: -1, cheer: 1, solo: -1 }); save('solo');
// both arms straight up
{ const at = R.at, q = new THREE.Quaternion(), w = new THREE.Quaternion(); R.pose(.1, { side: 1, cheer: 1 }); R.back(0, 0, 0); G.updateMatrixWorld(true); for (const S of ['Left', 'Right']) for (const [n, c] of [['Arm', 'ForeArm'], ['ForeArm', 'Hand']]) { const B = by[S + n]; G.updateMatrixWorld(true); const a = V().setFromMatrixPosition(B.matrixWorld), d = V().setFromMatrixPosition(by[S + c].matrixWorld).sub(a).normalize(); q.setFromUnitVectors(d, new THREE.Vector3(S === 'Left' ? .12 : -.12, 1, 0).normalize()); B.parent.getWorldQuaternion(w); B.getWorldQuaternion(new THREE.Quaternion()); const mine = B.getWorldQuaternion(new THREE.Quaternion()).premultiply(q); B.quaternion.copy(w.invert().multiply(mine)); } save('up'); void at; }
fs.writeFileSync(OUT, JSON.stringify(res)); console.log(Object.keys(res.poses).join(' '), 'scale', s.toFixed(3));
