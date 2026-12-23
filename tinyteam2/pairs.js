// WHO THE TWO ARE: the one place where a game says it (Coder 5, 24 Dec 2026). No three.js, no files: a page with text only can read it too.
//   import { PAIR } from './pairs.js?v=1';      PAIR.a.name, PAIR.a.face (a small picture of the head), PAIR.a.css (his colour for the page), PAIR.a.paint (gadgets and things of his), PAIR.a.glow (his jets, sparks, rings)
//   makeFigures({ E, low, pair: PAIRS.robots })  figs.js: every pair has the same moves, gadgets, faces and forms
// A NEW PAIR = one entry here. body: 'hero' (models/heroes.glb: name, line, paint, marks 'fins' | 'halo' | 'none', eyes: hero.js) · 'fox' (Foxino of the Tennis) · 'rob' (Rob the Robot). A page may ask for one by its name: ?pair=toys
// (a = left, he goes first and stands on slopes; b = right, he flutters and sits. That is their way to move and belongs to the place, not to the body)
import { HEROES } from './hero.js?v=1';
export const PAIRS = {
  robots: { a: { ...HEROES.a, body: 'hero', glow: 0xff7a5c, css: '#f0382c', face: '/tinyteam2/ui/head-volt.webp' }, b: { ...HEROES.b, body: 'hero', glow: 0x86b8ff, css: '#2a62f0', face: '/tinyteam2/ui/head-pix.webp' } },
  toys: { a: { name: 'Foxino', body: 'fox', kit: 'violet', paint: 0x6d36e6, glow: 0xffa22e, css: '#6d36e6', face: '/sports/snow/ui/mtb/head-foxino.webp' }, b: { name: 'Rob', body: 'rob', paint: 0x2fb6dc, glow: 0xa6ecff, css: '#2fb6dc', face: '/sports/snow/ui/mtb/head-rob.webp' } },
};
export const PAIR = PAIRS[typeof location === 'undefined' ? '' : new URLSearchParams(location.search).get('pair')] || PAIRS.robots;
