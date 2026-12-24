// TINY TEAM 2 · the little scene behind the start screen (Coder 3, 23 Dec 2026): the two on a platform in the morning light, their van hovers beside them and blinks, planet 1 is close, far behind sleeps the mother whale.
// Only to look at. The lens stands at z = -5.4 and looks to +z (its left is +x). The core calls:
//   await loadStart({ low });                       while the loading screen is up: van, planets, whale (planets.js) and the platform kit
//   const ST = startScene(G, { DAY, low });         opens the day by itself, adds everything to G (the next level clears it)
//   ST.idle(rdt, { P, FIG, BL });                   every picture of the menu: it puts the two and the lens in their places          ST.close();   before the level is cleared
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadPlanets } from './planets.js?v=4';
import { loadKit } from '/shared/future/kit.js?v=2';
import { makeDrift } from '/shared/future/drift.js?v=1';
import { makeJets } from '/shared/future/jets.js?v=1';
import { makeBips } from '/shared/future/bips.js?v=1';
import { material } from '/shared/future/future.js?v=1';
import { PAIR } from '/shared/future/heroes.js?v=1';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), PI = Math.PI;
export const AREA = { x: -16, z: -9, w: 32, d: 40 };
const NAP = [0, 2.6, -0.95];   // where the green Bip sleeps on the van
let SP = null;
export async function loadStart({ low = false } = {}) { SP = await loadPlanets({ low }); return SP; }

export function startScene(G, { DAY, low = false } = {}) {
  const E = G.E, own = new THREE.Group(); own.name = 'start'; G.add(own); DAY.open('diner1', { turn: 180, planet: [24, 17] });
  // what stays itself (its shapes are used again): taken out before the core throws the rest away
  const van = SP.van(), pl = SP.planet('l1'), nest = SP.nest(), JT = makeJets(own, { low }); own.add(van.root, pl.root, nest.root);
  van.root.position.set(4.3, 1.15, 3.6); van.root.rotation.y = PI + 0.62; pl.root.position.set(-15.5, 2.6, 25); pl.root.rotation.y = PI + 0.5; nest.root.position.set(-13, -9, 165); nest.y = -9; nest.root.rotation.y = PI + 0.75; nest.awake = 0.1;
  const far = [['l2', 46, 9, 100, 0.9], ['l5', -8, 9, 120, 1], ['l4', 24, 4, 150, 1.1]].map(([id, x, y, z, s]) => { const p = SP.planet(id); p.root.position.set(x, y, z); p.root.scale.setScalar(s); p.root.rotation.y = PI; own.add(p.root); return p; });
  let K = null, gone = false; const DR = makeDrift({ low, area: [-20, 5, 20, 44], free: [[-9, -2, 9, 9]], y: -2.5, clouds: low ? 5 : 9, stones: low ? 6 : 12, seed: 4 }); own.add(DR.root);
  loadKit({ low, accent: DAY.def.strong }).then((k) => { if (gone) return k.dispose(); K = k; K.floor({ x: 0, z: 0.9, w: 7, d: 4.6, way: 0 }); [[-4.6, -0.1, 5.4], [-6.4, 0.05, 8.6], [-8.4, 0.3, 11.8], [-10.4, 0.6, 15]].forEach(([x, y, z], i) => K.floor({ x, y, z, w: 2, d: 2, way: i + 1, yaw: -0.5 })); own.add(K.done()); });
  // rings on the way to the planet, and a comet now and then
  const rings = SP.many('ring', 3), RP = [[7.5, 2.2, 30, 0.9], [2.0, 2.6, 37, 1.1], [-5, 3.0, 42, 1.3]], RUP = [[1.2, 0.4, 44, 0.5], [-1.8, 1.0, 52, 0.8], [0, -60, 0, 0]]; own.add(rings); const comet = SP.many('star', 1), tailL = SP.line({ width: 1.1, color: 0xfff0b8, secs: 1.1, n: low ? 20 : 32 }); own.add(comet, tailL.mesh); let ct = 3.5, t = 0, wave = 2.2;
  // three Bips: one waves between the two, one sleeps on the luggage of the van, one peeps out behind the left one
  const BP = makeBips({ scene: own, low, material: (k) => material(k, { vertexColors: true, own: 1 }) }), bip = (o, parent, x, y, z, yaw) => { const g = BP.figure(o); g.root.position.set(x, y, z); g.root.rotation.y = yaw; parent.add(g.root); return g; };
  const B1 = bip({ size: 1.3, color: 0xff5a48, top: 'propeller', act: 'look' }, own, 0.02, 0, 0.75, PI), B2 = bip({ size: 1.7, color: 0x47c46a, top: 'leaf', act: 'sleep' }, van.body, NAP[0], NAP[1], NAP[2], 0.25), B3 = bip({ size: 1.5, color: 0xff8f33, top: 'phones', act: 'wait' }, own, 0.8, 0, 0.85, PI); let bt = 1.5, pt = 3;
  // what the two do, one after the other: they look at the van, wave at the player, jump on their two jets. In between they have their own small things to do (figs.js)
  const lens = V(), eye = V(), up2 = V(0, 1, 0), dn = V(0, -1, 0), shoe = V(), J2 = { a: null, b: null }, SHOW = [[2.2, 'van'], [5.2, 'wave', 'a'], [5.9, 'wave', 'b'], [10.4, 'jump', 'a'], [11.3, 'jump', 'b'], [15.5, 'end']]; let st = 0.4, si = 0, stare = 0;
  const hello = (f) => { f.act('come'); if (f.q) f.q.s = { ...f.q.s, mate: 0, idle: 0 }; f.fun = 4; };
  const out = V();
  return { van,
    idle(rdt, { P, FIG, BL }) {
      t += rdt; const up = innerWidth < innerHeight, flat = !up && innerHeight <= 520, sx = flat ? -1.9 : 0;   // (a phone on its side: the buttons are on the right, so both stand on the left)
      lens.copy(E.camera.position); st += rdt; stare -= rdt; while (si < SHOW.length && st > SHOW[si][0]) { const [, what, w] = SHOW[si++]; if (what === 'van') { stare = 2; van.beep(); wave = 9; FIG.a.fun = FIG.b.fun = 2.4; } if (what === 'wave') hello(FIG[w]); if (what === 'jump') { J2[w] = { t: 0 }; FIG[w].fun = 3; } if (what === 'end') { st = 0; si = 0; } }
      for (const w of ['a', 'b']) { const s = w === 'a' ? 1 : -1, p = P[w], j = J2[w], f = FIG[w]; let y = 0, vy = 0; if (j) { const L = 1.5, u = (j.t += rdt) / L, h = (q) => 0.62 * Math.sin(PI * Math.min(1, Math.max(0, q))) ** 0.8; if (u >= 1) { J2[w] = null; JT.ring(shoe.set(s * 0.75, 0.03, 0), up2, 0.75, PAIR[w].glow); } else { y = h(u); vy = (h(u + 0.01) - y) / (0.01 * L); } }
        p.pos.set(s * 0.75, y, 0); f.update(rdt, { pos: p.pos, yaw: PI - s * 0.16, vx: 0, vz: 0, ground: y <= 0.001, vy, carry: 0, look: stare > 0 ? eye.copy(van.root.position).setY(van.root.position.y + 1.2) : f.q && f.q.n === 'come' ? lens : null, hold: 0.8, cams: [E.camera] }); if (y > 0.02) for (const k of [-1, 1]) JT.jet('s' + w + k, shoe.set(p.pos.x + k * 0.13, y + 0.04, 0.02), dn, 0.9, PAIR[w].glow); BL.set(w === 'a' ? 0 : 1, p.pos.x, 0, 0, 0.6, y); }
      // the Bips: the red one waves now and then, the orange one comes out behind the left one, looks and goes back
      if ((bt -= rdt) < 0) { bt = 5.5 + Math.random() * 3; B1.act('wave', { at: lens }); } pt += rdt; { const c = pt % 7.5, o = c < 0.5 ? c / 0.5 : c < 3.4 ? 1 : c < 3.8 ? (3.8 - c) / 0.4 : 0, e = o * o * (3 - 2 * o); B3.root.position.x = 0.8 + (up ? 0.5 : 0.62) * e; B3.root.rotation.y = PI + 0.12 * e; if (c > 1.1 && c - rdt <= 1.1) B3.act('wave', { at: lens }); } BP.update(rdt, { t, people: [], cams: [E.camera] });
      van.gas = 0.12; van.steer = Math.sin(t * 0.5) * 0.35; wave -= rdt; van.mood = wave > 6 || (wave > 3 && wave < 3.8) ? 'wow' : 'happy'; const vx = up ? 2.0 : flat ? -4.2 : 5.3, vy = up ? 2.95 : flat ? 3.5 : 1.2, vz = up ? 19 : flat ? 14 : 7.4; van.root.position.set(vx + Math.sin(t * 0.37) * 0.18, vy, vz); van.update(rdt, t); van.jets(JT, 0.8); JT.update(rdt);
      pl.root.position.set(up ? -4.5 : -17.5, up ? 4.1 : 3.2, up ? 33 : 31); pl.root.scale.setScalar(up ? 0.62 : 1); for (const p of [pl, ...far]) { p.update(rdt, t); p.look(E.camera); } nest.update(rdt, t); nest.look(E.camera); DR.update(rdt); (up ? RUP : RP).forEach(([x, y, z, a], i) => rings.put(i, x, y + Math.sin(t * 0.7 + i) * 0.15, z, a + Math.sin(t * 0.4 + i) * 0.12));
      ct += rdt; if (ct > 9) { ct = 0; tailL.clear(); } const c = ct / 2.6; if (c < 1) { out.set(46 - c * 92, 27 - c * 7, 74); comet.put(0, out.x, out.y, out.z, 0, 1.9, 0, t * 3); tailL.add(out.x, out.y, out.z, rdt, 0.9); } else comet.put(0, 0, -999, 0, 0, 0.001); tailL.update(rdt, E.camera);
      DAY.update(rdt, [P.a.pos, P.b.pos]); if (K) K.update(rdt, [P.a.pos, P.b.pos], [E.camera]);
      E.focusAt.set(0, 0, 0); E.cam(V(sx + Math.sin(t * 0.2) * 0.5, up ? 1.75 : 1.6, up ? -8.2 : flat ? -5.4 : -5.9), V(sx, up ? 1.3 : flat ? 1.2 : 0.98, 0), 30, up ? 44 : 38); },
    close() { gone = true; BP.clear(); for (const g of [B1, B2, B3]) g.root.removeFromParent(); own.removeFromParent(); if (K) K.dispose(); DR.dispose(); tailL.dispose(); rings.geometry.dispose(); rings.dispose(); comet.geometry.dispose(); comet.dispose(); for (const p of far) p.root.traverse((o) => { if (o.isMesh) o.geometry.dispose(); }); } };
}
