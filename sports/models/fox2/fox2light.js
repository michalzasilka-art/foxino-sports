// THE NEW FOXINO, LIGHTER (Coder 3, 23 Dec 2026): two savings nobody sees, for a fox from ./fox2.js. Tennis uses it (sports/tennis/tennis2body.js), Penalties may
//   await lighter(fox, { THREE, toyMaterial, sport: 'tennis' | 'ball', far: false })
//   His shadow is thrown by a body of its own with 1,900 triangles (shadow.cjs) instead of being drawn from all 17,000 (Low: 6,500) a second time.
//   far: true (High only) loads the light body beside the full one. fox.choose(camera), called right before every picture, shows the light one while he is small on the screen (less than a sixth of its height).
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { loadFoxino } from './fox2.js?v=1';

const VER = 1, FILES = new Map(), name = (b) => b.name.replace(/^mixamorig:?/, '');
const shadowFile = (sport) => { const f = `fox2-${sport === 'ball' ? 'ball' : 'tennis'}-shadow.glb`; if (!FILES.has(f)) FILES.set(f, fetch(new URL(f + '?v=' + VER, import.meta.url)).then((r) => { if (!r.ok) throw new Error('did not load: ' + f); return r.arrayBuffer(); }).catch((e) => { FILES.delete(f); throw e; })); return FILES.get(f); };

export async function lighter(fox, { THREE, toyMaterial, sport = 'tennis', far = false } = {}) {
  const home = fox.mesh.parent, onto = (m) => { const s = m.skeleton; home.add(m); m.frustumCulled = false; m.bind(new THREE.Skeleton(s.bones.map((b) => fox.bones[name(b)]), s.boneInverses), m.bindMatrix); return m; };   // (all bodies have the same bones and the same rest: they can hang on his)
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const [buf, light] = await Promise.all([shadowFile(sport), far && !fox.low ? loadFoxino({ THREE, toyMaterial, low: true, sport }) : null]), file = (await L.parseAsync(buf.slice(0), '')).scene, throwers = []; file.traverse((o) => { if (o.isSkinnedMesh) throwers.push(o); });
  for (const m of throwers) { const g = m.geometry; onto(m); m.name = 'FoxinoShadow'; m.material = fox.meshes[1].material; m.castShadow = true; m.receiveShadow = false; m.onBeforeShadow = () => g.setDrawRange(0, Infinity); m.onBeforeRender = () => g.setDrawRange(0, 0); }   // (it counts for the shadow's picture and draws nothing in the real one)
  const quiet = (m) => { m.castShadow = false; m.userData.noCast = true; }; fox.meshes.forEach(quiet);   // (noCast: the graphics levels, sports/gfx.js, switch the others' shadows on and off)
  if (light) {
    for (const m of light.meshes) { onto(m); quiet(m); m.name += 'Far'; } light.clock = () => (fox.clock ? fox.clock() : performance.now() / 1000);
    const set = fox.setKit, end = fox.dispose; fox.setKit = (k) => { light.setKit(k); return set.call(fox, k); }; light.setKit(fox.kit); fox.light = light; let near = true, n = 0; const v = new THREE.Vector3();
    fox.choose = (cam) => { const e = fox.root.matrixWorld.elements, h = fox.tall * Math.hypot(e[4], e[5], e[6]) / (2 * Math.max(0.1, v.setFromMatrixPosition(fox.bones.Hips.matrixWorld).distanceTo(cam.position)) * Math.tan(cam.fov * Math.PI / 360)); near = h > (near ? 0.155 : 0.175); const both = n < 2; if (both) n++; for (const m of fox.meshes) m.visible = near || both; for (const m of light.meshes) m.visible = !near || both; return near; };   // (the first two pictures draw both, so neither waits for the graphics chip later)
    fox.dispose = () => { end.call(fox); light.dispose(); };
  }
  return fox;
}
