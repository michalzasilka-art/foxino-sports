// FUTURE KIT · WHO THE TWO HEROES ARE: the one table with names, faces and colours (Coder 5, 24 Dec 2026). No three.js, no files: a page with text only can read it too. Nothing else in shared/future/ knows a name, a face or a colour of a hero
//   import { PAIR, named, NAME, FACE, usePair } from '/shared/future/heroes.js?v=1';     PAIR.a = the left one (he goes first and stands on slopes), PAIR.b = the right one (he flutters and sits)
//   a text of a level says {a} and {b}, in capitals {A} and {B}:   'Heat the water under {b}!'   'READ IT TO {B}'     every card, bubble, big word and sign puts the names in by itself (named)
//   makeFigures({ E, low, pair })  figs.js: every pair has the same moves, gadgets, feelings and forms          icon(PAIR.a.icon, 38)  icons.js: his small head
//   A NEW PAIR = one GLB with the same joints and one entry in HEROES. A game takes another pair with usePair('foxino') or its own usePair({ a: { … }, b: { … } }) before it makes its page and its figures. To look at another pair: ?heroes=foxino
// name · body 'hero' (model, line = the colour of his lines and contour, paint = gadgets and things of his, marks 'fins' | 'halo' | 'none', eyes = his face when he is calm: hero.js) | 'fox' | 'rob' (the two of the Tennis)
// css = his colour on the page · glow = his jets, sparks and rings · icon = drawn by icons.js ('robot fins #colour' or a name) · face = a small picture of his head · seat = how he sits in the van [to his left, up, ahead] in metres
const at = (f) => new URL(f, import.meta.url).href, MODEL = at('./models/heroes.glb?v=1'), OLD = '/sports/snow/ui/mtb/';
export const HEROES = {
  volt: {
    a: { name: 'VOLT', body: 'hero', model: MODEL, line: 0xff2e22, paint: 0xf0382c, glow: 0xff7a5c, css: '#f0382c', marks: 'fins', eyes: 'calm_square', icon: 'robot fins #f0382c', face: at('./faces/head-volt.webp?v=1'), seat: [0, -0.08, 0.08] },
    b: { name: 'PIX', body: 'hero', model: MODEL, line: 0x1f5cff, paint: 0x2a62f0, glow: 0x86b8ff, css: '#2a62f0', marks: 'halo', eyes: 'calm', icon: 'robot halo #2a62f0', face: at('./faces/head-pix.webp?v=1'), seat: [0, -0.08, 0.08] },
  },
  foxino: {
    a: { name: 'Foxino', body: 'fox', kit: 'violet', paint: 0x6d36e6, glow: 0xffa22e, css: '#8a4ff0', icon: 'fox', face: OLD + 'head-foxino.webp', seat: [0, 0, 0] },
    b: { name: 'Rob', body: 'rob', paint: 0x2fb6dc, glow: 0xa6ecff, css: '#1fb6cc', icon: 'rob', face: OLD + 'head-rob.webp', seat: [0, 0, 0] },
  },
};
export const PAIR = { a: {}, b: {} }, NAME = {}, FACE = {}, WORD = {};
export function usePair(p) { const q = (typeof p === 'string' ? HEROES[p] : p) || HEROES.volt; for (const w of ['a', 'b']) { PAIR[w] = q[w]; NAME[w] = WORD[w] = q[w].name; FACE[w] = q[w].face; WORD[w.toUpperCase()] = q[w].name.toUpperCase(); } return PAIR; }
usePair(typeof location === 'undefined' ? '' : new URLSearchParams(location.search).get('heroes'));
export const named = (t) => (typeof t === 'string' && t.includes('{') ? t.replace(/\{([abAB])\}/g, (m, k) => WORD[k]) : t);
