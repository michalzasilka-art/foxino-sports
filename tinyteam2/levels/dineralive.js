// TINY TEAM 2 · planet 1 · what lives and answers in the SPACE DINER (Coder 4, 23 Dec 2026). The place and the rules are Coder 1's (diner.js, p1.js); this file only puts the things of alive.js where PLACES says, and lets them answer to what happens.
//   build, after everything else:   D.alive = furnish(G, D);      update, last line:   D.alive.step(dt);      draw, last line:   D.alive.draw(rdt);
// D.kit = the real pieces of Blender B and C stand there (diner.js): then the roof, the faces of the doors and the signs over the entrance are theirs, and the planet is part of the sky.
//   the wide picture of the great moment:   D.wide.play(t, dt, cam, as)
// It listens by itself: 'order' (the words of the order are taken out of the loose food), points from 15 on (the cooks cheer), lost seconds (one covers the eye, the others shake their heads), 'space' (all that stands about rises), the end of it (it falls down with a clatter).
import { makeAlive, loadParts } from '../alive.js?v=23';
import { loadPieces } from '../pieces.js?v=1';   // (the same number and the same address as in diner.js: the file is read once)
import { makeWide, skyOf } from '../wide.js?v=3';
import { PLACES as P, F1, F2 } from './diner.js?v=3';
const PI = Math.PI;
// the fine models of Blender B (cook, stools, shaker, glasses, loose food); without them everything is drawn from the simple shapes of alive.js
// (the glass stays my milkshake with a straw: the one in the file has a stem and looks like a cocktail from far away)
let FINE = null, DINER = null; export async function load(G, F) { if (!/[?&]grey=1/.test(location.search)) DINER = await loadPieces(new URL('../models/diner.glb?v=1', import.meta.url).href, { low: G.E.low, colour: 0xe8402c }).catch(() => null); try { FINE = await loadParts(new URL('../models/alive.glb?v=1', import.meta.url).href, F, G.E.low); for (const l of [FINE.parts, FINE.far]) if (l) delete l['s-glass']; } catch (e) { FINE = null; console.warn('alive.glb', e); } }
export function furnish(G, D, o = {}) {
  const A = makeAlive(G, o.look && FINE && !/[?&]simple=1/.test(location.search) ? { ...FINE, ...o } : o), low = G.E.low, kit = !!D.kit, hide = (m) => { if (!m || !m.traverse) return; m.traverse((q) => { if (q.isMesh) { q.visible = false; q.castShadow = false; } }); };
  // ---------- the cooks behind the two counters throw into each other's pot, right through the hall; the third one flips pancakes in the kitchen
  const [c0, c1, c2] = P.cooks, z = 8.72, top = 1.1, rail = (c, w) => [[c.x - w, 0.58, c.z - 0.05], [c.x + w, 0.58, c.z - 0.05]];
  const pot0 = [c0.x - 1.35, top, z], pot1 = [c1.x + 1.35, top, z];
  D.cooks = [A.cook({ rail: rail(c0, 1.4), yaw: PI, start: 0, name: 'cook', jobs: [{ do: 'stir', at: pot0, secs: 5.4 }, { do: 'toss', from: [c0.x - 0.2, top, z], to: pot1, fly: 1.5, high: 2.6, secs: 4.2 }, { do: 'wipe', at: [c0.x + 1.2, top, z] }] }),
    A.cook({ rail: rail(c1, 1.4), yaw: PI, start: 6.5, name: 'cook', jobs: [{ do: 'stir', at: pot1, secs: 3.7 }, { do: 'toss', from: [c1.x + 0.1, top, z], to: pot0, fly: 1.5, high: 2.6, secs: 4.2 }, { do: 'flip', at: [c1.x - 1.3, top, z], secs: 4.4 }] }),
    A.cook({ rail: [[c2.x - 0.55, F1 + 0.5, c2.z + 0.85], [c2.x - 0.55, F1 + 0.5, c2.z - 0.85]], yaw: PI / 2, start: 3, name: 'cook', jobs: [{ do: 'flip', at: [c2.x + 0.45, F1 + 1, c2.z + 0.5], secs: 6.6 }, { do: 'wipe', at: [c2.x + 0.45, F1 + 1, c2.z - 0.5] }] })];
  { const m = G.box({ x: c2.x + 0.62, y: F1, z: c2.z, w: 0.8, h: 1, d: 2.2, color: 0xe4e8f2, look: 'matt', name: 'counter' }); m.receiveShadow = true;
    // (the shape is the counter of Blender B, open at its ends; the box stays inside, for the feet and for the eye)
    if (kit && DINER && DINER.has('Counter4')) { const c = DINER.make('Counter4', { x: c2.x + 0.62, y: F1, z: c2.z, yaw: PI / 2, cast: false, root: G.root }); if (c.b) c.b.visible = false; c.g.scale.set(0.55, 0.125, 0.145); m.scale.set(0.66, 0.94, 0.97); m.castShadow = false; } }
  // ---------- on and before the counters
  for (const q of P.stools) A.stool({ x: q.x, y: q.y, z: q.z, h: 0.62 });
  A.glasses({ from: [3.7, top, 8.12], to: [7.4, top, 8.12], n: low ? 5 : 6 }); A.glasses({ from: [-3.6, top, 8.12], to: [-5.3, top, 8.12], n: 4, kind: 'plate' }); A.glasses({ from: [-6.2, top, 8.1], to: [-7.5, top, 8.1], n: 3, note: 9 }); A.glasses({ from: [-5.7, top, 8.12], to: [-5.95, top, 8.12], n: 2, kind: 'salt' });
  D.shaker = A.shaker({ x: -7.85, z: 4.6 }); A.shaker({ x: -3.9, y: F1, z: 20.7, every: 9 });
  // ---------- the belts: the rules stay in p1.js, here is only what one sees. Two end at a flap that throws, one runs over open space
  D.beltA = P.belts.map((b, i) => { const s = Math.sign(b.to[0] - b.from[0]) || 0; const q = A.belt({ path: [[b.from[0], b.from[1] + 0.07, b.from[2]], [b.to[0] - s * (i < 2 ? 1.1 : 0), b.to[1] + 0.07, b.to[2]]], w: b.w, v: b.v, h: 0.3, solid: false, carry: false, legs: false }); const d = D.belts[i]; if (d) { hide(d.m); d.I.visible = false; } return q; });
  D.kickA = [0, 1].map((i) => { const b = P.belts[i], s = Math.sign(b.to[0] - b.from[0]); if (D.kick[i]) hide(D.kick[i]); return A.kicker({ x: b.to[0] - s * 1.0, y: b.to[1] + 0.09, z: b.to[2], yaw: s * PI / 2, w: b.w - 0.1 }); });
  // ---------- doors and the sign: the leaves get a face, they are moved by diner.js
  const mix = A.mat('mixed'), face = (m, w, h, t) => { if (!m || !m.geometry) return; m.geometry = A.leaf(w, h, t); m.material = mix; };
  if (!kit) { for (const m of D.door || []) face(m, 3.2, 3.3, 0.3); face(D.kdoor, 0.35, 2.8, 4); }
  const board = kit ? null : (D.front || []).find((m) => !m.solid); D.signs = kit ? [] : [['burger', 0], ['cup', -1.5], ['star', 1.5]].map(([kind, dx]) => A.sign({ x: P.sign.x + dx, y: P.sign.y, z: P.sign.z - 0.24, yaw: PI, kind, size: kind === 'burger' ? 0.95 : 0.78, board: false, on: board || null, dx, dy: kind === 'burger' ? 0.02 : 0, dz: -0.24 }));
  // ---------- food that only decorates: smaller than anything one can pick up, high over the hall and beside the ways; not more than 25 pieces near the way
  const F = [[0, 2.9, 3.5, 14, 3.6, 9, 12], [-5.9, 0.5, 1.2, 3.2, 1.9, 4.4, 5], [6.3, 0.5, 2.2, 3, 1.9, 4.4, 5], [6.5, 0.6, -10.5, 6, 3.4, 9, 7], [-6.5, 0.4, -10.5, 6, 3.4, 9, 7], [11, 3.4, 9, 5, 4, 6, 5], [-17.4, 1.6, 9.5, 2.2, 3, 7, 5], [-1.6, F1 + 2.6, 24, 6, 2, 7, 6],
    // behind the dock, round the shelves on the left, over the gap on the right, in the kitchen: wherever he looks, something is there that answers
    [-6, 0.8, -18.5, 4, 3, 5, 5], [6, 0.8, -18.5, 4, 3, 5, 5], [15.2, 0.5, 1.4, 3.4, 2, 7, 6], [21, F1 + 0.5, 4.6, 4, 1.9, 4, 4], [19, 2.6, -8.6, 8, 4.4, 3.4, 7], [22, F2 + 0.6, -2, 2.4, 1.8, 6, 4], [-17.2, 0.8, -1.4, 2.8, 2.6, 8, 6], [-21.6, 1, 1.4, 2.4, 3, 8, 5], [-2, 0.5, 16.2, 10, 2, 4, 7], [4.4, F2 + 0.6, 31, 12, 2, 3, 6], [22, 0.5, 13.4, 9, 2.6, 2.4, 6], [29.2, 0.5, 5.4, 2.2, 2.6, 8, 5], [14.2, 0.6, -4, 3, 2, 3, 5], [14.2, 0.6, 10.4, 3, 2.6, 4, 5], [28.6, 0.6, -2.4, 3, 2.6, 5, 5]]; for (const [x, y, fz, w, h, d, n] of F) A.float({ x, y, z: fz, w, h, d, n, size: 0.62 });
  // small things on the shelves, the bank and the kitchen wall that wobble and ring when somebody runs past; three more signs that blink
  A.glasses({ from: [23.5, F1, 2.8], to: [23.5, F1, 6.8], n: 5 }); A.glasses({ from: [23.5, F2, -5.4], to: [23.5, F2, -3], n: 3, kind: 'plate' }); A.glasses({ from: [-26.3, 0, -5], to: [-26.3, 0, 1], n: 5, kind: 'salt' }); A.glasses({ from: [-8.2, F1, 28.3], to: [-5.8, F1, 28.3], n: 4, note: 9 });
  A.sign({ x: 29, y: F2 + 3, z: -2.2, yaw: -PI / 2, kind: 'cup', size: 1.4 }); A.sign({ x: -31, y: 4, z: -2, yaw: PI / 2, kind: 'burger', size: 1.4 }); A.sign({ x: 2.6, y: F2 + 3.8, z: 36.5, yaw: PI, kind: 'star', size: 1.4 });
  A.steam({ x: 4.6, y: F1 + 1, z: 20.2, every: 3 });
  // ---------- the roof: twelve leaves that open one after the other; the star dust that comes in; the wide lens
  if (kit) D.roofA = { set() {} }; else { D.roof.forEach(hide); D.roofA = A.roof({ ...P.roof, n: 12 }); } D.dust = A.specks({ x: P.hall.x, y: 0, z: P.hall.z, w: 17, h: 9, d: 14, n: 70 });
  D.wide = makeWide(G, { x: P.hall.x, z: P.hall.z, r: 7.6, y0: 0, y1: P.roof.y, ...(D.day ? skyOf(D.day) : { sky: [D.planet].filter(Boolean) }), also: () => { const S = D.fin, l = []; if (!S || !S.on || S.over) return l; for (const it of G.items) if (!it.data.off && it.weight < 2 && S.list[S.round] && S.list[S.round].includes(it.data.n) && !S.got.includes(it.data.n)) l.push(it.pos); return l; } });
  A.done();
  // ---------- what they answer to
  let fin = false, over = false, kick = D.kickT; G.on('_pt', ({ n }) => { if (n >= 15) A.cheer(); }); G.on('_ls', () => A.oops(P.tray.x, P.tray.z)); G.on('order', (d) => { A.wanted(d.list.map(([n]) => n)); }); G.on('space', () => { A.wanted([]); });
  // the word things that still float fall down too: worked out from the time alone, so both devices see the same
  const drop = () => { for (const it of G.items) { if (it.weight > 1 || it.data.off || !it.data.way) continue; const f = G.W.floor(it.pos.x, it.pos.y + 0.2, it.pos.z, 0.2), x = it.pos.x, z = it.pos.z, y = it.pos.y, h = Math.max(0, y - (f ? f.y : 0)), t0 = G.T, g = 13, a = Math.sqrt(2 * h / g); let n = 0; it.data.way = (t) => { let s = t - t0, v = g * a, k = 0; if (s < a) return { x, y: y - g * s * s / 2, z }; s -= a; while (k < 3) { v *= 0.42; const d = 2 * v / g; k++; if (k > n) { n = k; G.snd.play('tock', 1 + k, { vol: 0.5 / k }); } if (s < d) return { x, y: y - h + v * s - g * s * s / 2, z }; s -= d; } return { x, y: y - h, z }; }; } };
  const step = A.step, draw = A.draw;
  A.step = (dt) => { step(dt); if (D.kickT !== kick) { kick = D.kickT; D.kickA[D.kickI].kick(); }
    if (D.fin && !fin) { fin = true; D.wide.start(); A.weight(0, 1.7); D.dust.want = 1; A.cheer(); } if (fin && !over && D.fin.over) { over = true; A.weight(1); drop(); D.dust.want = 0; G.after(0.6, () => D.wide.shake(1)); } };
  A.draw = (rdt) => { D.roofA.set(D.open || 0); draw(rdt); };
  return A;
}
