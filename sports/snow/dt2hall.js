// The show hall of the Darts (Blender H, branch dt2/h). Its models: models/dt2/board.glb + hall.glb. How to use it: blender/darts-hall/HALL-USE.md
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const V = 1, HERE = new URL('./models/dt2/', import.meta.url).href;
// the light of the hall: warm white spots from the front and above, violet shade, nothing from outside. Call it before the engine starts its mood
export const HALL_LIGHT = { ground: 0x2b2470, second: 0x3a2e8c, structure: 0x3a2e8c, accent: 0xff5648, sky: 0x17123f, shadow: 0x2c2280, sun: [0xfff0dc, 52], skies: [0x0a0826, 0x130f3a, 0x241b62], cloud: 0x241b62, clouds: 0, dark: 1,
  soft: 1.28, lean: 0.34, air: 0.7, warm: 0.22, rim: 2.4, deep: 0.35, vig: 0.7, dap: [2, 0, 0], rimC: 0xc9b2ff, grade: [0.14, 0.02, 0.22, 0.06], kick: [0xffc46a, 0x8f6dff], lamp: 0xffe2b8, lampK: 1, lampH: 0.4, glow: [0x5a45c8, 0], stars: 0, farK: 0.9 };
export function hallLight(WORLDS, MOODS) { if (!WORLDS.hall) WORLDS.hall = HALL_LIGHT; const w = WORLDS.hall; if (!MOODS['toy-hall']) MOODS['toy-hall'] = { ...MOODS['toy-night'], top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunEl: Math.sin(w.sun[1] * Math.PI / 180) }; }

export async function loadHall(names = ['board', 'hall']) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const P = {}, I = {};
  await Promise.all(names.map(async (n) => { const [g, j] = await Promise.all([L.loadAsync(`${HERE}${n}.glb?v=${V}`), fetch(`${HERE}${n}.json?v=${V}`).then((r) => r.json())]); for (const o of g.scene.children) P[o.name] = o; for (const k in j) I[k] = k === 'pieces' ? { ...I.pieces, ...j.pieces } : j[k]; }));
  return { P, I };
}
