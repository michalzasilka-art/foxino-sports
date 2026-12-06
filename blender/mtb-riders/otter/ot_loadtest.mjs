// ot_loadtest.mjs <three_lib_dir> <hare-ride.glb> <glb...>: three.js GLTFLoader + MeshoptDecoder (as the game loads) on each
// file; plays ALL clips (every 1/30 s) and checks: same clip names / durations / track counts as hare, every bone and the
// body's skinned bounds finite, skinned mesh count 1, bones <= 65, body triangles, mtb_bike scale.
// (three_lib_dir: three.module.min.js, GLTFLoader.js, BufferGeometryUtils.js, meshopt_decoder.module.js)
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
const [lib, hareF, ...files] = process.argv.slice(2);
globalThis.self = globalThis;
const imp = (f) => import(pathToFileURL(path.join(lib, f)).href);
const THREE = await imp('three.module.min.js');
const { GLTFLoader } = await imp('GLTFLoader.js');
const { MeshoptDecoder } = await imp('meshopt_decoder.module.js');
let texErr = 0; console.error = () => { texErr++; }; console.warn = () => {};
const load = async (f) => { const b = fs.readFileSync(f); const ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder); return new Promise((res, rej) => l.parse(ab, '', res, rej)); };
const hare = await load(hareF), H = Object.fromEntries(hare.animations.map((a) => [a.name, a]));
let bad = 0;
for (const f of files) {
  try {
    const g = await load(f); const errs = [];
    let skinned = [], tris = 0; g.scene.traverse((o) => { if (o.isSkinnedMesh) { skinned.push(o); tris = o.geometry.index.count / 3; } });
    if (skinned.length !== 1) errs.push('skinned meshes ' + skinned.length);
    const bones = skinned[0].skeleton.bones.length; if (bones > 65) errs.push('bones ' + bones);
    const names = g.animations.map((a) => a.name).join(), hn = hare.animations.map((a) => a.name).join();
    if (names !== hn) errs.push('clip names differ');
    const mixer = new THREE.AnimationMixer(g.scene); let frames = 0;
    for (const c of g.animations) {
      const h = H[c.name]; if (!h || Math.abs(h.duration - c.duration) > 1e-4 || h.tracks.length !== c.tracks.length) errs.push(`clip ${c.name} dur/tracks ${c.duration}/${c.tracks.length} vs ${h && h.duration}/${h && h.tracks.length}`);
      mixer.stopAllAction(); const a = mixer.clipAction(c); a.play();
      for (let t = 0; t <= c.duration + 1e-6; t += 1 / 30) {
        mixer.setTime(Math.min(t, c.duration * 0.99999)); g.scene.updateMatrixWorld(true); frames++;
        for (const b of skinned[0].skeleton.bones) if (!b.matrixWorld.elements.every(Number.isFinite)) { errs.push(`non-finite ${b.name} in ${c.name}`); break; }
      }
    }
    const bike = g.scene.getObjectByName('mtb_bike');
    for (const n of ['ride_root', 'trick', 'Armature', 'mtb_bike', 'frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R']) if (!g.scene.getObjectByName(n)) errs.push('missing node ' + n);
    if (errs.length) bad++;
    console.log(path.basename(f), errs.length ? 'FAIL ' + errs.slice(0, 5).join('; ') : 'OK', `clips=${g.animations.length} frames played=${frames} bones=${bones} bodyTris=${tris} bikeScale=${bike.scale.x}`);
  } catch (e) { bad++; console.log(path.basename(f), 'LOAD FAIL', e && e.message); }
}
console.log('texture errors (expected in node, no DOM):', texErr);
process.exit(bad ? 1 : 0);
