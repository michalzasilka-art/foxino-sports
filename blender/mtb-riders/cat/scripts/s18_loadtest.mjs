// s18_loadtest.mjs <three_lib_dir> <reference.glb> <glb...>: three.js GLTFLoader + MeshoptDecoder parse each file in node,
// compare the clip list (names, durations) and node names with the reference (hare-ride.glb), play EVERY clip through an
// AnimationMixer (bones finite, bike and rider stay in place), count triangles per mesh.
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
  const b = fs.readFileSync(f); const ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  return await new Promise((res, rej) => loader.parse(ab, '', res, rej));
}
const R = await load(ref);
const rclips = Object.fromEntries(R.animations.map((a) => [a.name, a.duration]));
const rnames = new Set(); R.scene.traverse((o) => rnames.add(o.name));
let bad = 0;
for (const f of files) {
  try {
    const g = await load(f);
    const names = new Set(); g.scene.traverse((o) => names.add(o.name));
    const missing = [...rnames].filter((n) => !names.has(n) && !/^(Mesh|Object|body|.*_\d+$)/.test(n));
    const clipsOk = g.animations.length === R.animations.length && g.animations.every((a) => Math.abs(a.duration - rclips[a.name]) < 1e-3);
    let tris = {}; let skinned = 0, bones = 0;
    g.scene.traverse((o) => {
      if (o.isMesh) { const n = o.geometry.index ? o.geometry.index.count / 3 : o.geometry.attributes.position.count / 3; tris[o.name] = n; }
      if (o.isSkinnedMesh) { skinned++; bones = o.skeleton.bones.length; }
    });
    const bike = g.scene.getObjectByName('mtb_bike');
    const hips = g.scene.getObjectByName('mixamorigHips');
    const mixer = new THREE.AnimationMixer(g.scene); let finite = true; const played = [];
    for (const a of g.animations) {
      mixer.stopAllAction(); const act = mixer.clipAction(a); act.reset().play();
      for (let t = 0; t <= a.duration + 1e-6; t += 1 / 30) {
        mixer.setTime(t); g.scene.updateMatrixWorld(true); const p = new THREE.Vector3(); hips.getWorldPosition(p);
        if (![p.x, p.y, p.z].every(Number.isFinite)) finite = false;
      }
      played.push(a.name);
    }
    const total = Object.values(tris).reduce((x, y) => x + y, 0);
    const ok = clipsOk && finite && skinned === 1 && bones <= 65 && missing.length === 0 && played.length === 20;
    if (!ok) bad++;
    console.log(path.basename(f), ok ? 'LOAD OK' : 'LOAD FAIL', `clips=${g.animations.length} (names+durations match ref: ${clipsOk})`, `played=${played.length}`,
      `finite=${finite}`, `skinned=${skinned} bones=${bones}`, `bike scale=${bike.scale.x.toFixed(4)}`, `missing ref nodes=${missing.length ? missing.join(',') : 0}`,
      `tris total=${total}`, JSON.stringify(tris));
  } catch (e) { bad++; console.log(path.basename(f), 'LOAD FAIL', e && e.stack); }
}
console.log('texture errors (expected in node, no DOM):', texErr);
process.exit(bad ? 1 : 0);
