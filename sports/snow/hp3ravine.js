// HALFPIPE EXTREME, part 2: THE RAVINE (Blender D, 22 Dec 2026): puts the finished pieces in the place of the stand-ins. The sister of Blender F's hp3mountain.js (part 1).
//   import { addRavine } from './hp3ravine.js?v=1';      await addRavine(E, T, W, { low: LOW });      once, after makeWorld() and after addMountain(E, T, W, { .., part2: false }). Nothing else is needed.
// One file per piece in models/hp3/ (rv-*.glb), built by blender/hp3-ravine/ravine.py. A node X with a sister X_LOD1 gets lighter from a distance on. With W.melt (hp3world.js) the pieces are melted together: few draws.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { applyToy, toyMaterial } from '../toy/toykit.js?v=3';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const V = 1, DIR = 'models/hp3/';
// file: [the id in course.json `sets` (or [s, d] of its origin), metres from which on it is drawn lighter, drawn from s .. to s]
const SETS = {
  'walls-1': [[337.2, 0], 40, 306, 366], 'river-1': ['river-1', 40, 350, 392], 'walls-2': [[409.1, 0], 40, 372, 446],
  'river-2': ['river-2', 40, 428, 474], 'ice-fall': ['ice-fall', 40, 438, 462], 'walls-3': [[480.1, 0], 40, 450, 510], tunnel: ['tunnel', 26, 500, 572], 'walls-4': [[587, 0], 40, 560, 612], gorge: ['gorge', 40, 540, 625],
};
// the parts of a long piece stand behind each other: each gets its own from .. to, so only what is near is drawn in full
const PARTS = {
  wall_1a: [306, 339], wall_1b: [335, 366], wall_2a: [372, 411], wall_2b: [407, 446], wall_3a: [450, 482], wall_3b: [478, 510], wall_4a: [560, 589], wall_4b: [585, 612],
  gate_in: [498, 510], cave_a: [505, 522], cave_b: [522, 538], cave_c: [538, 554], cave_d: [554, 568], gate_out: [564, 572], hill: [504, 568], Rail_L: [522, 552], Rail_M: [522, 552], Rail_R: [522, 552] };
// trees and rocks of the forest that would stand in a piece: [from s, to s, from d, to d]
const FREE = [[562, 604, 8, 44], [498, 574, -17, 17], [360, 379, -50, 50], [439, 457, -50, 50]];
// (the round pinnacles of the forest go as well where the walls stand: they are another kind of rock)
// where the rocks of the walls stand: [s, d, radius] (written by pack.cjs)
const ROCKS = [[333.8,-5.7,1.7],[336.9,-5.6,1.6],[339.8,-6.1,1.7],[343.4,-5.2,0.9],[351.5,-5.2,0.9],[356,-4.7,0.9],[319.9,-8.8,2.9],[324.9,-8.8,2.8],[329.2,-7.7,1.9],[332.7,-6.9,2.5],[337.7,-6.7,2.2],[345.5,-12.1,2.6],[349,-12.1,2.6],[352.8,-12.3,2.8],[316.1,-13.6,3.3],[321.3,-15,3.5],[326.3,-11.6,3.5],[333.5,-13.9,3.7],[339,-13.5,3.9],[346.3,-15,3.9],[351.6,-14,3.5],[359.2,-12.8,3.2],[325,6.9,1],[332,7.4,1.4],[335.2,7.3,1.7],[342.4,5.3,1],[346.8,5.6,1.6],[350.4,5.4,1.2],[316.6,11.9,2],[321.1,8.8,2.8],[324.3,7.7,1.8],[327.7,8.4,2.6],[331.8,8.6,2.7],[336.1,8.6,2.8],[343.1,11.6,1.8],[346.3,11.7,1.9],[350.9,12.5,2.7],[355.7,12.5,2.8],[316.2,15.2,3.7],[321.4,13.8,3.4],[327.2,15,3.4],[332,11.8,3.3],[338.2,13.2,3.6],[343.1,15,3.1],[351,14.8,3.6],[358.4,15.5,4.2],[380.6,-5.3,1.2],[384.9,-5.3,0.9],[399.4,-7.1,1],[424.1,-5.1,1.3],[431.3,-4.9,1.1],[380.7,-12.1,2.6],[392.8,-11.4,2],[400.3,-8.1,2.3],[404,-8.4,2.6],[408.1,-7.8,2.1],[413.1,-8.2,2.3],[418.2,-8.3,2.5],[381.1,-13.4,3.9],[389.1,-15.2,3.5],[394.2,-12.7,3.1],[400.6,-13.7,3.9],[406.2,-15,3.4],[412.6,-12.6,3.8],[417.7,-14.8,3.1],[423.5,-13.7,3.8],[428.8,-12.6,3.1],[436.4,-13,3.3],[381.2,5.6,1.1],[388.1,5.4,1.2],[413.2,5.9,1.7],[416.4,5.6,1.4],[419.6,5.3,1.3],[430.5,5.5,1.6],[434.1,4.7,0.9],[437.6,5.4,1.6],[380.9,12,2.3],[387.9,12.1,2.4],[392.1,11.5,1.8],[397.1,11.7,2],[402,8.1,2.3],[405.2,7.9,2.3],[408.5,8.2,2.4],[412.2,8.4,2.7],[417,6.7,2],[420.3,6.9,2.8],[424,9.7,2.1],[427.8,9.9,2.1],[432.3,10.5,2.6],[436.4,10.4,2.8],[380.5,15.7,4.2],[386.9,12.9,3],[392.7,14.7,3.3],[399,13.3,3.5],[406.8,13.8,3.3],[413.8,14.2,3.9],[421.6,14.8,4],[427.1,12.2,4],[432,12.9,3.6],[437.3,15.2,3.8],[458.9,-5.9,1.5],[462.1,-5.2,0.9],[465.3,-5.5,1.1],[494.5,-5.9,1.4],[498.5,-5.8,1.5],[467.9,-11.9,2.4],[491.1,-8,1.8],[495.2,-8.1,2.5],[498.6,-6.5,1.9],[464,-14.1,4.1],[469.4,-15,3.3],[492.5,-12.9,3.5],[497.9,-14.7,4.1],[459.9,8.8,1.5],[481.1,7.4,1.5],[485,7.2,0.9],[489.4,7.4,1.5],[496.1,8,1.7],[459.9,10.2,2.4],[492.5,7.8,1.8],[497.6,8.8,2.8],[500.8,8.8,2.7],[458.7,13.2,3.4],[493.1,15,4.2],[498.8,15,3.9],[570.5,-7.6,1.4],[573.8,-7.2,1.1],[576.9,-7.7,1.4],[580.4,-8,1.7],[583.9,-6.9,0.9],[587.1,-5.6,1.1],[589.9,-5.5,1],[593.2,-6.5,1.6],[597.2,-6,1.2],[601.7,-6.2,1.4],[570.7,-8.5,2.2],[574.2,-8.9,2.8],[578.3,-8.1,2.1],[581.5,-8.4,2.1],[586.5,-7.2,2.3],[589.6,-6.4,1.8],[592.9,-8.1,2.8],[598,-7.2,2.4],[601.6,-7.3,2.5],[570.8,-13.7,3.5],[576.4,-12.6,3.8],[583.4,-15.6,4],[590.3,-12.2,3.5],[596.4,-15.5,3.5],[604.4,-15.1,3.2],[570.7,5.5,1.2],[575,5.6,1.3],[578,6.1,1.6],[581.2,6,1.4],[585.5,6.2,1.5],[589.6,6.1,1.4],[593.8,6.3,1.7],[597.3,6.4,1.5],[600.6,5.9,1.4],[604.3,5.9,1.3]];

const join = (L) => { const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'color']) { const n = L.reduce((q, x) => q + x.attributes[k].array.length, 0), A = new Float32Array(n); let at = 0; for (const x of L) { A.set(x.attributes[k].array, at); at += x.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(A, 3)); } const I = []; let v = 0; for (const x of L) { for (const i of x.index.array) I.push(i + v); v += x.attributes.position.count; } g.setIndex(I); return g; };

export async function addRavine(E, T, W, o = {}) {
  const ld = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), want = (n) => !o.only || o.only.includes(n), R = { done: [], pieces: {}, removed: 0 }, mine = [], tube = [];
  const MATS = { M_ToySnow: toyMaterial('snow', { vertexColors: true, low: !!o.low }) };   // (the snow on the rocks is the snow of the hill; the rest: one material of a kind for all files)
  const dress = (g) => { g.traverse((n) => { if (n.isMesh && /ToySnow/.test(n.material.name)) n.material = MATS.M_ToySnow; }); applyToy(g, { cast: false }); g.traverse((n) => { if (n.isMesh) { const k = n.material.name; n.material = MATS[k] = MATS[k] || n.material; } }); return g; };
  const lods = (root, far) => { for (const n of [...root.children]) { const m = root.getObjectByName(n.name + '_LOD1'); if (!m || /_LOD1$/.test(n.name)) continue; const L = new THREE.LOD(); L.name = n.name; L.position.copy(n.position); L.quaternion.copy(n.quaternion); for (const [x, at] of [[n, 0], [m, o.low ? far * 0.6 : far]]) { x.position.set(0, 0, 0); x.quaternion.identity(); L.addLevel(x, at, 0.05); } root.add(L); } return root; };
  // a piece takes the place of its stand-in; its parts are hung up one by one
  const put = (id, obj, s0, s1) => {
    const D = Array.isArray(id) ? { s: id[0], d: id[1] } : T.C.sets.find((x) => x.id === id), p = T.pos(D.s, D.d, {}), old = typeof id === 'string' && W.pieces[id];
    if (old) { for (const c of [...old.children]) old.remove(c); const i = W.list.findIndex((L) => L.o === old); if (i >= 0) W.list.splice(i, 1); }
    const hang = (what, a, b) => { const g = new THREE.Group(); g.name = obj.name; g.userData.piece = obj.name; g.position.set(p.x, D.d ? T.ground(D.s, D.d) : T.y(D.s), p.z); g.rotation.y = T.heading(D.s) + (D.face ? (D.d >= 0 ? Math.PI / 2 : -Math.PI / 2) : 0); g.add(what); W.root.add(g); const L = { o: g, a, b }; W.list.push(L); return L; };
    const list = obj.name === 'tunnel' ? tube : mine; for (const c of [...obj.children].filter((x) => PARTS[x.name])) list.push(hang(c, ...PARTS[c.name])); if (obj.children.length) list.push(hang(obj, s0, s1));
  };
  await Promise.all(Object.entries(SETS).filter(([f]) => want(f)).map(async ([f, [id, far, s0, s1]]) => { try {
    const g = (await ld.loadAsync(`${DIR}rv-${f}.glb?v=${V}`)).scene; g.name = f; g.updateMatrixWorld(); lods(dress(g), far); put(id, g, s0, s1); R.pieces[f] = g; R.done.push(f);
  } catch (e) { console.warn('RAVINE no', f, e.message); } }));
  if (W.melt) { const nd = o.low ? 22 : 36, was = new Set(W.list); W.root.updateMatrixWorld(true); W.melt(mine, 'Ravine', nd, 20); W.melt(tube, 'Tunnel', o.low ? 14 : 24, 16);
    // as long as a whole stretch of the ravine is far away, its light pieces are one mesh for each material (half the draws)
    const light = W.list.filter((L) => !was.has(L) && L.lod === 2), whole = [];
    for (const [s0, s1] of [[300, 425], [425, 497], [497, 700]]) { const list = light.filter((L) => L.a >= s0 && L.a < s1), by = new Map(); if (list.length < 2) continue; for (const L of list) by.set(L.o.material, [...(by.get(L.o.material) || []), L.o]);
      const G = { a: Math.min(...list.map((L) => L.a)), b: Math.max(...list.map((L) => L.b)), till: Math.min(...list.map((L) => L.a - L.nd)), list }; whole.push(G);
      for (const [mat, M] of by) { const x = new THREE.Mesh(join(M.map((m) => m.geometry)), mat); x.name = 'Ravine_all_' + s0; x.castShadow = false; x.userData.noCast = true; W.root.add(x); W.list.push({ o: x, a: G.a, b: G.b, lod: 2, nd: G.a - G.till }); } }
    const draw = W.draw; W.draw = function (s, cam) { for (const G of whole) { const far = !(G.a < s + G.a - G.till); for (const L of G.list) L.hide = far; } return draw.call(this, s, cam); }; }
  // the forest steps back
  if (R.done.length && W.field) { const at = (s, d) => { const p = T.pos(s, d, {}); return [p.x, p.z]; }, B = FREE.map(([a, b, c, d]) => { const m = (a + b) / 2, h = T.heading(m), [x, z] = at(m, 0); return { x, z, sn: Math.sin(h), cs: Math.cos(h), l: (b - a) / 2, c, d }; }), K = ROCKS.map(([s, d, r]) => [...at(s, d), r]), N = []; for (let s = 318; s < 604; s += 8) N.push(at(s, 0));
    for (const [name, g] of W.field.pieces) { const L = g.L.filter((it) => {
      if (/crag/.test(name)) for (const q of N) if (Math.hypot(it.x - q[0], it.z - q[1]) < 16) return false;
      for (const q of K) if (Math.hypot(it.x - q[0], it.z - q[1]) < q[2] + (name === 'spruce' ? 0.9 : 0.5) * it.scale) return false;
      for (const q of B) { const dx = it.x - q.x, dz = it.z - q.z, al = dx * q.sn + dz * q.cs, d = -(dx * q.cs - dz * q.sn), r = name === 'spruce' ? 1.2 * it.scale : 0.8 * it.scale; if (Math.abs(al) < q.l && d > q.c - r && d < q.d + r) return false; }
      return true; }); R.removed += g.L.length - L.length; g.L = L; } }
  return R;
}
