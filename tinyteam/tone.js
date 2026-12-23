// TINY TEAM · the look, in ONE place (23 Dec 2026, Coder 3). Every colour and every material of the map and of the levels L3, L4, L5 goes through here; the light and the sky of the rooms are the table in rooms.js.
//   tint(color)              every painted colour passes here once: change LOOK.tint and all things change together
//   material(kind, o)        every material passes here: LOOK.kinds = { plastic: 'shiny' } turns all plastic into shiny things, LOOK.all = { rim: 0.6 } gives every material one more number
//   paint(geometry, color)   the painted light and shade of a shape
import * as THREE from '/penalty/lib/three.module.min.js';
import { toyMaterial, paint as shade, roundBox } from '/sports/toy/toykit.js?v=4';
export { roundBox };
export const LOOK = {
  tint: null,        // (color: THREE.Color) => THREE.Color, or null = as it is written
  kinds: {},         // one kind for another
  all: {},           // extra numbers for every material (see toyMaterial in toykit.js)
};
const Q = new THREE.Color(), KEPT = new Map();
export const tint = (c) => { if (!LOOK.tint) return c; const k = typeof c === 'number' ? c : Q.set(c).getHex(); let r = KEPT.get(k); if (r == null) KEPT.set(k, (r = LOOK.tint(new THREE.Color(k)).getHex())); return r; };
export const material = (kind = 'plastic', o = {}) => toyMaterial(LOOK.kinds[kind] || kind, { ...LOOK.all, ...o, ...(o.color != null ? { color: tint(o.color) } : {}) });
export const paint = (g, color, o) => shade(g, tint(color), o);
