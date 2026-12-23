// HALFPIPE EXTREME, part 3: the small things beside the village street (Blender D, 22 Dec 2026): dry stone walls, old fences, wood piles, cut snow banks, two gates, lamps over the street.
//   import { addStreet } from './hp3street.js?v=1';      await addStreet(E, T, W, { low: LOW, shade: SH });      once, after makeWorld(). Nothing else is needed: it takes the place of the simple walls and fences of hp3world.js.
// One file, models/hp3/hp3-small.glb (blender/hp3-street/street.py): eight chunks st_1 .. st_8, each with a light sister st_n_LOD1. The materials are the ones of the world (W.mats): 2 or 3 draws for a chunk.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const V = 2;
// chunk: [origin s, from s, to s] and what stands in it (written by pack.cjs from street.py)
const CHUNKS = [[595.95,586,605.9],[614,606,622],[691.5,683,700],[709,700,718],[767.5,757,778],[788,778,798],[850.5,841,860],[869,860,878]];
// where trees, stones and lanterns of the field would stand in a piece: [from s, to s, from d, to d, 1 = lanterns too]
const FREE = [[594.25,599.66,-4.93,-4.04,0],[599.52,603.28,-5.6,-4.37,1],[586.6,597.9,4.1,5,0],[599,599.6,4.2,4.78,1],[600.55,602.65,4.4,5.25,1],[604.1,605.9,-5.05,-3.85,1],[604.1,605.9,3.85,5.05,1],[606.65,612.95,-5.74,-4.24,1],[614.95,619.25,-7.57,-4.43,1],[606.64,612.06,4.03,4.92,0],[612.15,616.05,4.38,7.52,1],[616.25,621.55,4.24,5.74,1],[612.5,614.3,-5.1,-3.9,1],[612.5,614.3,3.9,5.1,1],[619.7,621.5,-5.1,-3.9,1],[619.7,621.5,3.9,5.1,1],[683.6,698,-5.02,-3.69,0],[684,691.5,3.65,6,0],[692.45,698.54,3.76,4.2,0],[699.3,699.9,-4.8,-4.22,1],[700.76,701.24,-6.57,-5.42,1],[703.82,707.38,-5.3,-4.07,1],[708.28,717.12,-4.05,-3.78,0],[709.15,713.25,-7.52,-4.78,1],[700.1,700.7,3.95,4.53,1],[700.85,701.45,4.1,4.68,1],[702.02,705.58,3.64,4.68,1],[706.6,716.9,3.67,4.5,0],[710.22,714.18,5.12,6.35,1],[758.14,772.97,-4.48,-3.52,0],[758.1,764.6,3.67,4.5,0],[774.64,785.27,3.52,4.47,0],[784.2,789,-4.5,-3.67,0],[792.22,795.58,-4.97,-3.72,1],[799.35,801.45,-4.85,-3.99,1],[778.22,781.58,4.52,5.75,1],[785.9,786.5,3.8,4.38,1],[786.65,787.25,3.95,4.53,1],[788.32,788.98,4.16,4.47,1],[793.15,797.25,3.79,6.65,1],[797.6,803,3.36,5.56,0],[790.3,792.1,-4.55,-3.35,1],[790.3,792.1,3.35,4.55,1],[842.48,846.54,-4.54,-4.26,0],[859.2,867,-4.85,-3.97,0],[842.24,853.88,3.97,4.96,0],[871.15,875.25,-7.3,-4.14,1],[867.02,870.58,4.12,5.35,1],[871.45,876.05,4.05,5.57,1],[869.9,871.7,-4.91,-3.71,1],[869.9,871.7,3.71,4.91,1]];
// posts and piles the lens keeps away from: [s, d, radius, height]     lamps: [s, d, reach, strength]
const SOLID = [[601.4,-4.98,1.3,1.9],[605,-4.45,0.45,6],[605,4.45,0.45,6],[617.1,-6,1.3,1.9],[614.1,5.95,1.3,1.9],[613.4,-4.5,0.45,6],[613.4,4.5,0.45,6],[620.6,-4.5,0.45,6],[620.6,4.5,0.45,6],[705.6,-4.69,1.3,1.9],[711.2,-6.15,1.3,1.9],[703.8,4.16,1.3,1.9],[712.2,5.73,1.3,1.9],[793.9,-4.34,1.3,1.9],[779.9,5.14,1.3,1.9],[795.2,5.22,1.3,1.9],[791.2,-3.95,0.45,6],[791.2,3.95,0.45,6],[873.2,-5.72,1.3,1.9],[868.8,4.74,1.3,1.9],[870.8,-4.31,0.45,6],[870.8,4.31,0.45,6]], LAMPS = [[605,-2.31,5.5,0.8],[605,2.31,5.5,0.8],[613.4,-3.07,4.5,0.5],[613.4,-1.02,4.5,0.5],[613.4,1.02,4.5,0.5],[613.4,3.07,4.5,0.5],[620.6,-3.07,4.5,0.5],[620.6,-1.02,4.5,0.5],[620.6,1.02,4.5,0.5],[620.6,3.07,4.5,0.5],[701.5,-4.71,4.5,0.5],[701.5,-2,4.5,0.5],[701.5,0.7,4.5,0.5],[701.5,3.41,4.5,0.5],[707.59,-4.71,4.5,0.5],[707.86,-2,4.5,0.5],[708.14,0.7,4.5,0.5],[708.41,3.41,4.5,0.5],[770.6,-6.21,4.5,0.5],[770.6,-3.5,4.5,0.5],[770.6,-0.8,4.5,0.5],[770.6,1.9,4.5,0.5],[770.6,4.61,4.5,0.5],[783,-5.62,4.5,0.5],[783,-3.09,4.5,0.5],[783,-0.55,4.5,0.5],[783,1.99,4.5,0.5],[783,4.52,4.5,0.5],[791.2,-2.05,5.5,0.8],[791.2,2.05,5.5,0.8],[863.11,-4.77,4.5,0.5],[862.56,-2.01,4.5,0.5],[862,0.75,4.5,0.5],[861.44,3.51,4.5,0.5],[860.89,6.27,4.5,0.5],[870.8,-2.94,4.5,0.5],[870.8,-0.98,4.5,0.5],[870.8,0.98,4.5,0.5],[870.8,2.94,4.5,0.5]];

// from which s on the lens can see each stretch (rays from the real lens, both rides): until then the hill, the roofs and the ramps hide it and it costs nothing
const FROM = [484, 484, 650, 650, 658, 658, 803, 800];

export async function addStreet(E, T, W, o = {}) {
  const R = { done: [], removed: 0 }, at = (s, d) => { const p = T.pos(s, d, {}); return [p.x, p.z]; };
  let g; try { g = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`models/hp3/hp3-small.glb?v=${V}`)).scene; } catch (e) { console.warn('STREET no', e.message); return R; }
  g.updateMatrixWorld(true);
  // the simple walls and fences go
  for (let i = W.list.length - 1; i >= 0; i--) if (/^Wall(s|Snow)_(592|672|762|846)$/.test(W.list[i].o.name)) { const x = W.list[i].o; x.parent.remove(x); x.geometry.dispose(); W.list.splice(i, 1); }
  CHUNKS.forEach(([s, a, b], i) => { const p = T.pos(s, 0, {}), nd = o.low ? 16 : i === 5 ? 20 : 30;
    for (const far of [0, 1]) { const N = g.getObjectByName(`st_${i + 1}${far ? '_LOD1' : ''}`); if (!N) continue; const G = new THREE.Group(); G.name = 'Street_' + (i + 1); N.traverse((m) => { if (!m.isMesh) return; const k = m.material.name, x = new THREE.Mesh(m.geometry, /Snow/.test(k) ? W.mats.roof : /Glow/.test(k) ? W.mats.glow : W.mats.thing); x.name = G.name; x.applyMatrix4(m.matrixWorld); x.castShadow = x.receiveShadow = false; x.userData.noCast = true; G.add(x); });
      G.position.set(p.x, T.y(s), p.z); G.rotation.y = T.heading(s); W.root.add(G); W.list.push({ o: G, a, b, lod: far ? 2 : 1, nd, ahead: a - FROM[i] - (o.low ? 210 : 280) }); } R.done.push('st_' + (i + 1)); });
  // what the field has put in the same places
  if (W.field) { const B = FREE.map(([a, b, c, d, all]) => { const m = (a + b) / 2, h = T.heading(m), [x, z] = at(m, 0); return { x, z, sn: Math.sin(h), cs: Math.cos(h), l: (b - a) / 2, c, d, all }; });
    for (const [name, F] of W.field.pieces) { const n = F.L.length; F.L = F.L.filter((it) => { const r = /spruce/.test(name) ? 1.3 * it.scale : /lantern|pole/.test(name) ? 0.15 : 0.7 * it.scale; for (const q of B) { if (!q.all && /lantern|pole/.test(name)) continue; const dx = it.x - q.x, dz = it.z - q.z, al = dx * q.sn + dz * q.cs, d = -(dx * q.cs - dz * q.sn); if (Math.abs(al) < q.l + r && d > q.c - r && d < q.d + r) return false; } return true; }); R.removed += n - F.L.length; } }
  if (W.solids) for (const [s, d, r, h] of SOLID) { const [x, z] = at(s, d), y = T.ground(s, d); W.solids.push({ x, z, r, y0: y - 1, y1: y + h }); }
  if (o.shade) { if (o.shade.lamp) for (const [s, d, r, k] of LAMPS) { const [x, z] = at(s, d); o.shade.lamp(x, z, r, { k }); } for (const [s, d, r, h] of SOLID) { const [x, z] = at(s, d); o.shade.add(x, z, r, h); } }
  return R;
}
