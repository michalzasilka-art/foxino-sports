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
// THE ANSWERS STAND UNDER HIS CARDS, NOT BEHIND THEM: on every screen, with short and with long sentences. It measures the cards that are really there and says how the lens must lean
//   D.under = makeUnder();     pitch = D.under(w, faces, pitch, most)        in every step while the question is open, then G.look(w, { x, z, pitch })
//     faces  the flat faces of the answers (Mesh, one geometry each) · pitch = how the lens would lean without cards · most = how much higher it may look at the utmost (0.3; keep the lens over the floor)
//   Folded ground (fold.js): give faces that hang on their side of the sheet. A thing one can carry stands in its flat place while the game works, and comes to its place in the world only when it is drawn
//   A sign beside a narrow card does not count, only what is really behind it. cards = where the cards of a player are, when the game draws them in another way
export function makeUnder({ cards = (w) => { const e = document.querySelector('.ttv.v' + w); return e && { box: e, all: e.querySelectorAll('.ttc.on') }; }, gap = 8 } = {}) {
  const M = { a: { t: -9, H: 0, R: [] }, b: { t: -9, H: 0, R: [] } };
  return (w, faces, pitch, most = 0.3) => {
    const g = host() || {}, m = M[w], c = g.CAMS && g.CAMS[w], T = g.G ? g.G.T : 0; if (!c || !c.cam) return pitch;
    if (Math.abs(T - m.t) > 0.2) { m.t = T; const q = cards(w), r = q && q.box.getBoundingClientRect(); m.H = r ? r.height : 0; m.W = r ? r.width : 0; m.R = r ? [...q.all].map((x) => x.getBoundingClientRect()).filter((x) => x.height > 4).map((x) => ({ l: x.left - r.left, r: x.right - r.left, b: x.bottom - r.top })) : []; }
    if (!m.H || !m.R.length) return pitch; c.cam.updateMatrixWorld(); const v = m.v || (m.v = c.cam.position.clone()); let need = -1e9;
    for (const f of faces) { if (!f || !f.geometry) continue; if (!f.geometry.boundingBox) f.geometry.computeBoundingBox(); f.updateWorldMatrix(true, false); const B = f.geometry.boundingBox; let l = 1e9, r = -1e9, top = 1e9, back = false;
      for (const x of [B.min.x, B.max.x]) for (const y of [B.min.y, B.max.y]) { v.set(x, y, 0).applyMatrix4(f.matrixWorld).project(c.cam); if (v.z > 1) back = true; const X = (v.x * 0.5 + 0.5) * m.W, Y = (0.5 - v.y * 0.5) * m.H; l = Math.min(l, X); r = Math.max(r, X); top = Math.min(top, Y); }
      if (back) continue; for (const q of m.R) if (Math.min(r, q.r) - Math.max(l, q.l) > (r - l) * 0.12) need = Math.max(need, q.b + gap - top); }
    return Math.max(pitch - most, Math.min(pitch, c.pitch - (2 * need / m.H) * Math.tan(c.cam.fov * Math.PI / 360))); };
}
