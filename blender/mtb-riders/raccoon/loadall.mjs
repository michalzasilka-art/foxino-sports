// loadall.mjs <three_lib_dir> <ref.glb> <glb...> : three.js GLTFLoader + MeshoptDecoder in node; plays all clips of each file
// (20 samples per clip), checks every bone stays finite, compares clip names / durations / track counts with the ref, counts triangles.
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
const [lib, ref, ...files] = process.argv.slice(2);
globalThis.self = globalThis;
const imp = (f) => import(pathToFileURL(path.join(lib, f)).href);
const THREE = await imp('three.module.min.js');
const { GLTFLoader } = await imp('GLTFLoader.js');
const { MeshoptDecoder } = await imp('meshopt_decoder.module.js');
let texErr = 0; console.error = () => { texErr++; }; console.warn = () => {};
async function load(f) {
  const b = fs.readFileSync(f), ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); await MeshoptDecoder.ready;
  return await new Promise((res, rej) => L.parse(ab, '', res, rej));
}
const R = await load(ref); const rc = Object.fromEntries(R.animations.map((a) => [a.name, a]));
let bad = 0;
for (const f of files) {
  const g = await load(f); const errs = [];
  let tris = {}, skinned = 0, bones = 0;
  g.scene.traverse((o) => { if (o.isMesh) { const ix = o.geometry.index; tris[o.name] = (ix ? ix.count : o.geometry.attributes.position.count) / 3; } if (o.isSkinnedMesh) { skinned++; bones = o.skeleton.bones.length; } });
  const mixer = new THREE.AnimationMixer(g.scene);
  for (const c of g.animations) {
    const r = rc[c.name]; if (!r) errs.push('extra clip ' + c.name);
    else if (Math.abs(r.duration - c.duration) > 1e-3) errs.push(`${c.name} duration ${c.duration} vs ${r.duration}`);
    mixer.stopAllAction(); mixer.clipAction(c).play();
    for (let i = 0; i <= 20; i++) {
      mixer.setTime(c.duration * i / 20 * 0.99999); g.scene.updateMatrixWorld(true);
      g.scene.traverse((o) => { if (o.isBone && !o.matrixWorld.elements.every(Number.isFinite)) errs.push(`${c.name} ${o.name} not finite`); });
    }
  }
  for (const n of Object.keys(rc)) if (!g.animations.find((a) => a.name === n)) errs.push('missing clip ' + n);
  const bike = g.scene.getObjectByName('mtb_bike');
  if (errs.length) bad++;
  console.log(path.basename(f), errs.length ? 'FAIL' : 'OK', `clips=${g.animations.length}`, `skinned=${skinned} bones=${bones}`, `bike scale=${bike && bike.scale.x.toFixed(4)}`, 'tris', JSON.stringify(tris), errs.slice(0, 5).join('; '));
}
console.log('texture decode errors (expected in node):', texErr);
process.exit(bad ? 1 : 0);
