// PENALTY STAR: what makes a body out of the moves (Blender E, 23 Dec 2026). The moves are clips; the game says which one and at which second (F.do, R.do). This file puts them on the bones the way a body moves:
// - from one move to the next the old one runs out softly on top of the new one, with the place and the speed it had; a foot that stands on the grass stays on its place (makeMover, the same as in Tennis)
//   (whole: the moves write every joint that the layer moves, so nothing has to be taken back first. Matrices: whoever asks for a hand with getWorldPosition or localToWorld gets it up to date, the rest is done once, by the renderer)
// - on top of it the shared layer (toylife.js): breath, weight, a look, limbs that come a little late, also while the world is in slow motion
//   const Y = makeBody({ root, model, bones, places, more, read, put, spine, neck, head, legs, sole, seed });   (rows of makeMover)
//   Y.show(name, t, dt, { rdt, cut, wait, free, soft, hit, hands, still, hold, look })   = he is at second t of this move; then the bones have it
//     dt = seconds of the world, rdt = seconds of the pictures · cut: another scene, nothing runs out · again: the second jumps, let it run out softly · wait: he stands and waits (a badly placed foot makes a small step) · free: the feet are not held (flying, lying) · soft: seconds of the change into this move · on: this move goes on where the last one ends
//     hit: second of the contact: near it only the clip counts · hands: 1 = he holds the ball, his hands stay where the clip has them · still: 0 .. 1, how much of the layer his body gets (0 = only head and look) · hold: 1 = nothing to do, he lives more
import { Vector3 } from './lib/three.module.min.js';
import { makeMover } from '/sports/tennis/tennis2move.js?v=2';
import { makeLife } from '/sports/toy/toylife.js?v=1';

const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); };
export function makeBody({ root, model, seed = 3, ...rows }) {
  const step = { name: '', v: 1, T: 1 }, M = makeMover({ places: 1, more: 0, quick: true, run: step, sideL: step, sideR: step, ...rows }, root), L = makeLife(model, { seed, soft: 0 }), at = new Vector3(1e3, 0, 0), way = new Vector3(), jump = new Vector3(), o = { base: '', bt: 0, act: '', t: 0, stand: true, free: false, soft: 0, again: false, arms: 0, near: 1 }, whole = Object.values(L.bones || {}).every((b) => rows.bones.includes(b)); let body = 1, was = '', wasT = 0;
  return { M, L, show(name, t, dt, p) {
    dt = Math.max(0, dt) || 0;
    const x = root.position, cut = p.cut || Math.hypot(x.x - at.x, x.z - at.z) > 0.5; jump.subVectors(x, at).setY(0).sub(way); way.add(jump); at.copy(x); if (!whole) L.undo(); if (!cut && jump.length() > 0.07) { M.moved(jump); way.set(0, 0, 0); }   // (his place was set anew, he himself did not move)
   
    if (p.wait) { o.base = name; o.bt = t; o.act = ''; } else { o.act = name; o.t = t; if (!o.base) o.base = name; } o.free = !!p.free; o.soft = p.soft || 0.2; o.flow = p.on ? 0 : 0.6; o.again = p.again || !p.wait && name === was && t < wasT - 0.08 && !p.loop; was = name; wasT = t;
    if (cut) { M.cut(); L.cut(); M.pose(o, dt); body = 1; } else M.pose(o, dt);
    const rdt = Math.max(0, p.rdt ?? dt), near = p.hit == null ? 1 : sm(Math.abs(t - p.hit) / 0.12 - 0.35), want = Math.min(near, p.still ?? 1); body += cl(want - body, -rdt / 0.09, rdt / 0.2);
    const h = p.hands ? 1 : 0; L.pin.handL += cl(h - L.pin.handL, -dt / 0.2, dt / 0.08); L.pin.handR = L.pin.handL; L.update(Math.min(0.05, rdt), { wdt: dt, hold: p.hold || 0, look: p.look || null, body }); } };
}
