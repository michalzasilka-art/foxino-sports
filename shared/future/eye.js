// FUTURE KIT · THE LENS SHOWS WHAT IS ASKED (Coder 5, 24 Dec 2026). A question opens and the answers are not in the picture: his lens turns to them. A small child cannot walk and turn the lens at the same time.
//   import { makeEye } from '/shared/future/eye.js?v=1';
//   build:   D.eye = makeEye(G);
//   update:  for each of the two, in every step:   if (D.eye(w, key, at)) continue;      (true = the lens is led now, set no other G.look for him)
//     key   what is asked now, as a text ('cubes' + question + tries). A new key = the lens is led again. null = nothing is asked
//     at    { x, z, pitch } = where to look: the middle of the answers, better 3 to 5 m behind it (then the picture stays calm while he walks). null = he is there, the lens is his own until the next key
// He has it back at once as soon as he turns it himself (finger, mouse, second stick), also until the next key.
// How much one sees: an upright phone 36 degrees, a phone on its side or half a computer about 60. Three answers side by side: stand back (G.view.dist) or let them be closer together.
import { host } from './host.js?v=1';
export function makeEye(G) {
  const M = { a: { key: null, own: false, on: false }, b: { key: null, own: false, on: false } };
  return (w, key = null, at = null) => {
    const m = M[w], I = (host() || {}).IN, i = I && I[w]; if (key !== m.key) { m.key = key; m.own = false; } if (key && (!at || (i && (i.cx || i.cy)))) m.own = true;
    const on = !!key && !m.own; if (on) { m.on = true; G.look(w, at); } else if (m.on) { m.on = false; G.look(w, null); } return on; };
}
