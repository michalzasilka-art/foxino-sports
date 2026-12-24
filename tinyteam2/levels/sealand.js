// TINY TEAM 2 · planet 5 · BUBBLE OCEAN: the place (Coder 4, 24 Dec 2026). Where everything stands (P5), what one stands ON (solids), and what one sees of it. ?grey=1 = only the solids, as grey boxes.
// Three reefs one after the other: a wide road of sand between hills of coral, letters to both sides, at the far end five pipes; between the first and the second a deep valley for the boat, behind the third one the whale.
// Models: ocean.glb (Blender A), platforms: shared/future/kit.js (Blender C). +x is on the LEFT of the players, they go to +z.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { loadKit, makeKit } from '/shared/future/kit.js?v=2';
import { lowForms } from '/shared/future/zip.js?v=1';
import * as LOOK from './sealook.js?v=1';
import { land } from './seareef.js?v=1';
export const TINT = { coral: 0xff8a76, sun: 0xffbe52, violet: 0xa080f2, rose: 0xf9a2bc, green: 0x2fae86, whale: 0x3c63dc, sand: 0xf0b478 }, STRONG = 0xff8a76, WAY = 0xffc24a, USE = 0x2fd8d0;
export const P5 = {
  start: { a: { x: 1.3, z: -5 }, b: { x: -1.3, z: -5 }, yaw: 0 }, side: 12.6, air: 1.7,
  // jelly: [x, height of the letter, z] · clam: [x, z] · pads: [x, top, z, wide] · lifts = columns of bubbles that carry one up: [x, z, how high]
  reefs: [
    { z0: 3, z1: 36, lens: [3, 3], organ: 38.5, jelly: [[5.6, 1.5, 13], [-5.8, 1.5, 15], [1.2, 1.5, 18.6], [-5.2, 4.6, 24.4], [6.2, 4.6, 25.6], [-0.4, 1.5, 28]], clam: [], pads: [[-5.2, 1.6, 21.4, 4], [6.2, 1.6, 22.4, 4]], lifts: [] },
    { z0: 156, z1: 188, lens: [4, 4], organ: 190.5, jelly: [[5.6, 1.5, 167.4], [-6.6, 4.6, 172.4], [0.4, 1.5, 175.4], [6.8, 4.8, 179.2], [-4.8, 1.5, 181.6]], clam: [[-3.2, 165.6], [3, 171.4], [-1.2, 179.4]], pads: [[-6.6, 1.6, 169.2, 4], [6.8, 1.6, 176.2, 4]], lifts: [] },
    { z0: 201, z1: 234, lens: [5], organ: 236.5, jelly: [[6.6, 7, 213.2], [-6.6, 7, 218.6], [0.2, 1.5, 211], [2.6, 4.8, 224.2], [-3.2, 1.5, 223]], clam: [[-5.2, 208.8], [6.4, 218.6], [0.4, 216.4]], pads: [[2.6, 1.6, 221, 4]], lifts: [[6.6, 209.6, 5.6], [-6.6, 215, 5.6]] }],
  gates: [{ x: 0, y: 0, z: 45, wall: 25 }, { x: 0, y: 0, z: 197, wall: 25 }],
  dock: [48, 58], boat: { x: 0, y: 0.2, z: 62.6 }, ride: { z0: 62.6, z1: 150.4, v: 6.6, sx: 9.5, up: 7, down: -5.5 }, hoops: [[4, 2.5, 74], [-3.5, 4.5, 82], [-6, -1.5, 90], [1, -3.6, 98], [6.5, 0.5, 106], [0, 4.6, 114]],
  rocks: [[-4.5, -9, 72, 2.2, 7.8], [7, -9, 84, 2.6, 10.4], [9.6, -9, 94, 2.2, 7.8], [-8.5, -9, 101, 2.6, 15.6], [7.5, -9, 113, 2.2, 7.8]],   // (x, foot, z, r, h)
  ask: { z: 131, wait: 124.5, at: [[8.4, 3.4], [0, -2.6], [-8.4, 3.4]] }, land: 152.6,
  quay: [239, 247], whale: { x: 0, y: -0.6, z: 264, yaw: Math.PI }, bell: { x: 9.6, y: 0, z: 160.5 },
  toys: [['chime', -9.2, 9, 0], ['drum', -9.8, 18.6, 0], ['flower', 5.2, 34.6, 0], ['horn', -9.8, 160.4, 0.5], ['drum', 9.8, 172.6, 0], ['flower', -5.6, 187, 0], ['drum', 9.4, 225, 0], ['chime', -8.6, 231.6, 0], ['flower', 6.2, 234, 0]],   // (things that answer: no use for the game)
  bips: [{ x: -9.8, y: 0, z: 30.6, yaw: 2 }, { x: 10.2, y: 0, z: 33.4, yaw: -2.3 }, { x: -9.4, y: 0, z: 53, yaw: 1.3 }, { x: -10, y: 0, z: 176.8, yaw: 1.4 }, { x: 10, y: 0, z: 231, yaw: -1.9 }], van: { x: 0, y: 1, z: -14 },
};
const GREY = /[?&]grey=1/.test(location.search); let RAW = null, KIT = null;
export async function load(G) { const low = G.E.low, [g, k] = await Promise.all([RAW || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(new URL('../models/ocean.glb?v=1', import.meta.url).href), loadKit({ low, accent: STRONG })]); if (!RAW) { RAW = g; if (low) lowForms(g.scene); } KIT = k; }

export function place(G, D) {
  const low = G.E.low, H = D.H = makeKit(RAW.scene, { low, accent: STRONG, ground: TINT.sand }), K = D.K = KIT, see = D.grey = GREY, SAND = [0xf0c090, 0xe4a878, 0xcf8f66];
  const box = (o) => G.box(see || o.see ? { look: 'matt', round: 0.1, ...o } : { ...o, mesh: false, cam: o.cam ?? true }), cyl = (o) => G.cyl(see || o.see ? { look: 'matt', ...o } : { ...o, mesh: false, cam: o.cam ?? true }), air = (x, y, z, w, h, d) => G.box({ x, y, z, w, h, d, mesh: false, safe: false });
  D.H.root.name = 'reef'; G.add(H.root); G.add(K.root); D.P5 = P5; D.floors = [];
  const ground = (z0, z1, w = 27) => box({ x: 0, y: -1, z: (z0 + z1) / 2, w, h: 1, d: z1 - z0, color: SAND[0], round: 0.02 });
  ground(-10, 58); ground(152, 247);
  for (const s of [1, -1]) { air(s * (P5.side + 0.5), -1, 24, 1, 24, 68); air(s * (P5.side + 0.5), -1, 199.5, 1, 24, 95); if (see) for (const z of [0, 14, 28, 42, 56, 158, 172, 186, 200, 214, 228, 242]) box({ x: s * 19, y: -1, z, w: 11, h: 5 + (z * 7 % 5), d: 13, color: s > 0 ? 0xb9a2e6 : 0xe6b2c2, cam: false }); }
  air(0, -1, -10.4, 27, 24, 0.8); air(0, 0, 248, 27, 24, 0.8);
  const LOW = 0.12;   // (a step he walks up without a jump: under MOVE.edge)
  const deck = (x, y, z, w, d, o = {}) => { box({ x, y: y - 0.5, z, w, h: 0.5, d, color: 0xf1e9e4, ...o }); const f = see ? null : K.floor({ x, y, z, w, d, way: D.floors.length, engine: y > 1, ...o }); D.floors.push({ x, y, z, w, d, f }); return f; };
  deck(0, LOW, -5, 8, 6); for (const [z0, z1] of [P5.dock]) deck(0, LOW, (z0 + z1) / 2 + 1, 10, 8); deck(0, LOW, 155.4, 10, 6); deck(0, LOW, 243, 12, 7);
  P5.reefs.forEach((r) => { for (const [x, y, z, w] of r.pads) deck(x, y, z, w, w, { color: 0xffffff }); deck(0, LOW, r.organ + 0.2, 10, 3.4); });
  // the pillars in the deep valley (the boat runs softly against them)
  D.rocks = P5.rocks.map(([x, y, z, r, h]) => ({ x, y, z, r, h, m: see ? cyl({ x, y, z, r, h, color: 0xb9a2e6, safe: false }) : null }));
  D.ground = ground;
  if (!see) land(G, D, H, K, P5);
}
export { LOOK };
