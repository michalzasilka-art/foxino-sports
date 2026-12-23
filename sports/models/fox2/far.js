// THE NEW FOXINO, SMALL ON THE SCREEN (Coder 3, 23 Dec 2026). A second Foxino far away (the friend across the net) needs no 17,000 triangles: here the light body (6,500, fox2-*-low.glb) hangs on the same bones.
//   import { farBody } from '/sports/models/fox2/far.js?v=2';
//   const fox = await loadFoxino({ THREE, toyMaterial, sport }); await farBody({ THREE, toyMaterial, fox });      (High only: on Low he is the light one already)
//   fox.choose(camera)      right before every picture: the light body while he is less than a sixth of the picture's height, the fine one otherwise. fox.setKit dresses both
// If the file doesn't load, he keeps the fine body everywhere (then there is no fox.choose).
import { loadFoxino } from './fox2.js?v=2';

export async function farBody({ THREE, toyMaterial, fox }) {
  if (fox.low) return false;
  try {
    const light = await loadFoxino({ THREE, toyMaterial, low: true, sport: fox.sport }), v = new THREE.Vector3(), set = fox.setKit, end = fox.dispose; let near = true, n = 0;
    for (const m of light.meshes) { const s = m.skeleton; fox.mesh.parent.add(m); m.bind(new THREE.Skeleton(s.bones.map((b) => fox.bones[b.name.replace(/^mixamorig:?/, '')]), s.boneInverses), m.bindMatrix); m.name += 'Far'; m.castShadow = false; m.userData.noCast = true; }   // (both bodies have the same bones and the same rest; the shadow comes from shadow.js or from the fine body)
    light.clock = () => (fox.clock ? fox.clock() : performance.now() / 1000); light.setKit(fox.kit); fox.light = light;
    fox.setKit = (k) => { light.setKit(k); return set.call(fox, k); }; fox.dispose = () => { end.call(fox); light.dispose(); };
    fox.choose = (cam) => {
      const e = fox.root.matrixWorld.elements, h = fox.tall * Math.hypot(e[4], e[5], e[6]) / (2 * Math.max(0.1, v.setFromMatrixPosition(fox.bones.Hips.matrixWorld).distanceTo(cam.position)) * Math.tan(cam.fov * Math.PI / 360));
      near = h > (near ? 0.155 : 0.175); const both = n < 2; if (both) n++;   // (the first two pictures draw both, so neither waits for the graphics chip later)
      for (const m of fox.meshes) m.visible = near || both; for (const m of light.meshes) m.visible = !near || both; return near;
    };
    return true;
  } catch (e) { console.warn('far body', e); return false; }
}
