// THE FAR RIDERS of the class race (Blender A, 22 Dec 2026): up to 20 riders in the picture, everybody who is small in it as one shape of about 260 triangles (rider and bike together,
// attack position), one draw per kind of rider. The helmet wears the player's number (mtb-helmet.js). models/mtb2/far-riders.glb, made by blender/dh-bikes/dh_far.py.
//   const FR = await makeFarRiders({ scene: E.scene, toyMaterial, helmHex });      // toyMaterial from the SAME toykit.js?v= as the rest of the game (it holds the light), helmHex from mtb-helmet.js
//   each frame: FR.begin(); for (every rider that is far) { R.root.visible = false; FR.put(r.rider, r.helm, R.root); } FR.end();
// R.root = the rider's group (its place, turn and lean); it may be hidden, only its matrix is read. Same size and origin as the rider files, so nothing jumps when the two are swapped. Good from about 14 m.
// THE MIDDLE SIZE (23 Dec 2026): about 1,100 triangles each, good from about 7 m from every side, also from the front. The same calls, a second set beside the far one:
//   const MR = await makeFarRiders({ scene, toyMaterial, helmHex, url: 'models/mtb2/mid-riders.glb?v=1', prefix: 'mid_' });      // made by blender/dh-bikes/dh_mid.py
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
export const FAR_SKINS = ['fox', 'rob', 'bear', 'hare', 'cat', 'raccoon', 'otter', 'panda'];
export async function makeFarRiders({ scene, toyMaterial, helmHex, max = 20, url = 'models/mtb2/far-riders.glb?v=2', prefix = 'far_', scale = 1.3 }) {
  const g = await new GLTFLoader().loadAsync(url), M = {}, X = new THREE.Matrix4(), K = new THREE.Matrix4().makeScale(scale, scale, scale), c = new THREE.Color(); let n = 0;
  // the toy material, and in it: the player's colour only where the helmet is
  const m = toyMaterial('plastic', { vertexColors: true, own: true, kick: 0.9 }), f = m.onBeforeCompile, key = m.customProgramCacheKey; m.name = 'Toy_' + prefix.slice(0, -1);
  m.onBeforeCompile = (sh, r) => { f(sh, r); sh.vertexShader = 'attribute float _helm;\n' + sh.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\n  vColor.rgb = color.rgb * mix(vec3(1.0), instanceColor, _helm);\n#endif'); };
  m.customProgramCacheKey = () => key.call(m) + 'far';
  for (const s of FAR_SKINS) { const o = g.scene.getObjectByName(prefix + s); if (!o) continue; const im = new THREE.InstancedMesh(o.geometry, m, max); im.name = (prefix === 'far_' ? 'Far_' : prefix) + s; im.setColorAt(0, c.set(0xffffff)); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceColor.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.visible = false; im.frustumCulled = false; im.castShadow = im.receiveShadow = false; im.userData.noCast = true; scene.add(im); M[s] = im; }
  const F = { meshes: M, material: m, drawn: 0,
    begin() { n = 0; for (const s in M) M[s].count = 0; },
    put(skin, helm, at) { const im = M[skin] || M.fox; if (im.count >= max) return; at.updateWorldMatrix(true, false); im.setMatrixAt(im.count, X.multiplyMatrices(at.matrixWorld, K)); im.setColorAt(im.count++, c.setHex(helmHex(skin, helm))); n++; },
    end() { for (const s in M) { const im = M[s]; im.visible = im.count > 0; if (im.count) { im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; } } F.drawn = n; },
    tris() { let t = 0; for (const s in M) t += M[s].count * M[s].geometry.index.count / 3; return t; },
    dispose() { for (const s in M) { scene.remove(M[s]); M[s].geometry.dispose(); M[s].dispose(); } m.dispose(); } };
  return F;
}
