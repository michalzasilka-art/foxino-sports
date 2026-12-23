// FOXINO's shadow (Coder 2, 23 Dec 2026). The fine body has 16,600 triangles and was drawn twice, once for the picture and once for the shadow. Here a very light body on the same bones (2,076 triangles, 30 KB,
// made of the light version by blender/fox2-shadow-pack.cjs) throws the shadow, and the fine one is drawn only once: about 14,500 triangles less in a picture, and the shadow looks the same.
//   import { lightShadow } from '/sports/models/fox2/shadow.js?v=1';
//   const fox = await loadFoxino({ THREE, toyMaterial, low, sport }); if (!low) await lightShadow({ THREE, fox });
// If the file doesn't load, the fine body keeps its own shadow.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const FILES = new Map();
export async function lightShadow({ THREE, fox }) {
  try {
    const f = new URL(`fox2-${fox.sport}-shadow.glb?v=1`, import.meta.url).href; if (!FILES.has(f)) FILES.set(f, fetch(f).then((r) => { if (!r.ok) throw new Error('did not load: ' + f); return r.arrayBuffer(); }).catch((e) => { FILES.delete(f); throw e; }));
    const buf = await FILES.get(f), L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const g = (await L.parseAsync(buf.slice(0), '')).scene, by = {}, all = [], out = [];
    fox.bones.Hips.traverse((b) => { if (b.isBone) by[b.name] = b; }); g.traverse((o) => { if (o.isSkinnedMesh) all.push(o); }); if (!all.length || all.some((o) => o.skeleton.bones.some((b) => !by[b.name]))) throw new Error('other bones');
    fox.root.updateMatrixWorld(true);
    for (const o of all) {
      const m = new THREE.SkinnedMesh(o.geometry, fox.mesh.material), r = o.geometry.drawRange, none = () => { r.count = 0; };
      m.name = 'FoxinoShadow'; m.position.copy(o.position); m.quaternion.copy(o.quaternion); m.scale.copy(o.scale); fox.mesh.parent.add(m); m.updateMatrixWorld(true); m.bind(new THREE.Skeleton(o.skeleton.bones.map((b) => by[b.name]), o.skeleton.boneInverses), m.matrixWorld);
      m.castShadow = true; m.receiveShadow = false; m.frustumCulled = false; none(); m.onBeforeShadow = () => { r.count = Infinity; }; m.onAfterShadow = none; out.push(m);   // (in the picture itself nothing of it is drawn)
    }
    for (const o of fox.meshes) { o.castShadow = false; o.userData.noCast = true; } fox.shadow = out;   // (noCast: the sweep in sports/look.js would switch the fine body's shadow on again)
    return true;
  } catch (e) { console.warn('light shadow', e); return false; }
}
