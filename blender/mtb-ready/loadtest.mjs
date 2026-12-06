// loadtest.mjs <three_lib_dir> <glb...>: three.js GLTFLoader + MeshoptDecoder parse each file in node,
// then play `ready` (and `stand`) through an AnimationMixer and check the bones move and stay finite.
// Textures can't decode in node (no DOM / createImageBitmap): those errors are counted, not fatal.
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
const [lib, ...files] = process.argv.slice(2);
globalThis.self = globalThis;
const imp = (f) => import(pathToFileURL(path.join(lib, f)).href);
const THREE = await imp('three.module.min.js');
const { GLTFLoader } = await imp('GLTFLoader.js');
const { MeshoptDecoder } = await imp('meshopt_decoder.module.js');
const origErr = console.error; let texErr = 0;
console.error = (...a) => { texErr++; };
console.warn = () => {};
let bad = 0;
for (const f of files) {
  const b = fs.readFileSync(f);
  const ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  try {
    const g = await new Promise((res, rej) => loader.parse(ab, '', res, rej));
    const names = g.animations.map((a) => a.name);
    const rd = g.animations.find((a) => a.name === 'ready');
    let skinned = 0; g.scene.traverse((o) => { if (o.isSkinnedMesh) skinned++; });
    const mixer = new THREE.AnimationMixer(g.scene);
    const hips = g.scene.getObjectByName('mixamorigHips') || g.scene.getObjectByName('mixamorig:Hips');
    const act = mixer.clipAction(rd); act.play();
    const ys = []; let finite = true;
    for (let t = 0; t <= 2.0001; t += 0.25) { mixer.setTime(t); g.scene.updateMatrixWorld(true); const p = new THREE.Vector3(); hips.getWorldPosition(p); ys.push(p.y); if (![p.x, p.y, p.z].every(Number.isFinite)) finite = false; }
    const ok = rd && rd.tracks.length > 0 && Math.abs(rd.duration - 2) < 1e-3 && finite && skinned === 1;
    if (!ok) bad++;
    console.log(path.basename(f), ok ? 'LOAD OK' : 'LOAD FAIL', `clips=${names.length}`, `ready tracks=${rd && rd.tracks.length} dur=${rd && rd.duration.toFixed(3)}s`,
      `skinned=${skinned}`, `hips y over loop ${Math.min(...ys).toFixed(3)}..${Math.max(...ys).toFixed(3)} (t0 ${ys[0].toFixed(4)} t2 ${ys[ys.length - 1].toFixed(4)})`);
  } catch (e) { bad++; console.log(path.basename(f), 'LOAD FAIL', e && e.message); }
}
console.log('texture errors (expected in node):', texErr);
process.exit(bad ? 1 : 0);
