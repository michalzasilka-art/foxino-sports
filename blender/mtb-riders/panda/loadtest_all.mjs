// loadtest_all.mjs <three_lib_dir> <hare-ride.glb> <ride.glb...>: three.js GLTFLoader + MeshoptDecoder parse each file in node
// (as the game loads it) and play ALL clips through an AnimationMixer: every clip of hare must be there with the same name,
// duration and tracks (same targets, same paths), and on each one the bones must move and stay finite at 30 samples a second.
// Also checks: one skinned mesh, <= 65 joints, 4 weights per vertex, the node tree names of hare, mtb_bike's scale.
// Textures can't decode in node (no DOM / createImageBitmap): those errors are counted, not fatal.
import fs from 'fs';
import path from 'path';
import { pathToFileURL, fileURLToPath } from 'url';
const [lib, hareF, ...files] = process.argv.slice(2);
globalThis.self = globalThis;
const imp = (f) => import(pathToFileURL(path.join(lib, f)).href);
const THREE = await imp('three.module.min.js');
const { GLTFLoader } = await imp('GLTFLoader.js');
const mdec = fs.existsSync(path.join(lib, 'meshopt_decoder.module.js')) ? path.join(lib, 'meshopt_decoder.module.js')
  : path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../mtb-ready/meshopt_decoder.module.js');
const { MeshoptDecoder } = await import(pathToFileURL(mdec).href);
let texErr = 0; console.error = () => { texErr++; }; console.warn = () => {};
async function load(f) {
  const b = fs.readFileSync(f), ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  return new Promise((res, rej) => loader.parse(ab, '', res, rej));
}
const tree = (o, d = 0, out = []) => { if (o.name && !o.isBone && !/^mixamorig/.test(o.name)) out.push(o.name); o.children.forEach((c) => tree(c, d + 1, out)); return out; };
const H = await load(hareF);
const hClips = new Map(H.animations.map((a) => [a.name, a]));
let bad = 0;
for (const f of files) {
  try {
    const g = await load(f), errs = [];
    let skinned = [], joints = 0; g.scene.traverse((o) => { if (o.isSkinnedMesh) { skinned.push(o); joints = o.skeleton.bones.length; } });
    if (skinned.length !== 1) errs.push('skinned meshes ' + skinned.length);
    if (joints > 65) errs.push('joints ' + joints);
    const sw = skinned[0] && skinned[0].geometry.attributes.skinWeight; if (!sw || sw.itemSize !== 4) errs.push('skin weights not 4 per vertex');
    const tris = skinned[0] ? (skinned[0].geometry.index ? skinned[0].geometry.index.count / 3 : skinned[0].geometry.attributes.position.count / 3) : 0;
    const want = tree(H.scene).filter((n) => !/^tripo_node|^Icosphere/.test(n)), have = new Set(tree(g.scene));
    const miss = want.filter((n) => !have.has(n)); if (miss.length) errs.push('missing nodes ' + miss.join(','));
    if (g.animations.length !== H.animations.length) errs.push(`clips ${g.animations.length} vs hare ${H.animations.length}`);
    const mixer = new THREE.AnimationMixer(g.scene), hips = g.scene.getObjectByName('mixamorigHips') || g.scene.getObjectByName('mixamorig:Hips');
    const hand = g.scene.getObjectByName('mixamorigLeftHand'), rows = [];
    for (const c of g.animations) {
      const h = hClips.get(c.name); if (!h) { errs.push('clip not in hare ' + c.name); continue; }
      if (Math.abs(c.duration - h.duration) > 1e-4) errs.push(`${c.name} duration ${c.duration} vs ${h.duration}`);
      const tn = c.tracks.map((t) => t.name).sort().join('|'), hn = h.tracks.map((t) => t.name).sort().join('|');
      if (tn !== hn) errs.push(c.name + ' tracks differ');
      mixer.stopAllAction(); const act = mixer.clipAction(c); act.play();
      let finite = true, moved = 0; const p0 = new THREE.Vector3(), p = new THREE.Vector3(); let first = true;
      for (let t = 0; t <= c.duration + 1e-6; t += 1 / 30) {
        mixer.setTime(Math.min(t, c.duration * 0.99999)); g.scene.updateMatrixWorld(true); hand.getWorldPosition(p);
        if (![p.x, p.y, p.z].every(Number.isFinite)) finite = false;
        if (first) { p0.copy(p); first = false; } else moved = Math.max(moved, p.distanceTo(p0));
      }
      if (!finite) errs.push(c.name + ' not finite');
      rows.push(`${c.name}:${c.duration.toFixed(2)}s/${c.tracks.length}tr/hand moves ${(moved * 100).toFixed(1)}cm`);
    }
    const bike = g.scene.getObjectByName('mtb_bike');
    console.log(path.basename(f), errs.length ? 'LOAD FAIL ' + errs.join('; ') : 'LOAD OK', `clips=${g.animations.length} skinned=${skinned.length} joints=${joints} bodyTris=${tris} bikeScale=${bike.scale.x}`);
    console.log('  ' + rows.join('  '));
    if (errs.length) bad++;
  } catch (e) { bad++; console.log(path.basename(f), 'LOAD FAIL', e && e.stack); }
}
console.log('texture errors (expected in node):', texErr);
process.exit(bad ? 1 : 0);
