// TINY TEAM 2 · the little scene behind the start screen (Coder 3, 23 Dec 2026): Foxino and Rob on a platform in the morning light, their van hovers beside them and blinks, planet 1 is close, far behind sleeps the mother whale.
// Only to look at. The lens stands at z = -5.4 and looks to +z (its left is +x). The core calls:
//   await loadStart({ low });                       while the loading screen is up: van, planets, whale (space.js) and the platform kit
//   const ST = startScene(G, { DAY, low });         opens the day by itself, adds everything to G (the next level clears it)
//   ST.idle(rdt, { P, FIG, BL });                   every picture of the menu: it puts the two and the lens in their places          ST.close();   before the level is cleared
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadSpace } from './space.js?v=1';
import { loadKit } from './kit.js?v=1';
import { makeDrift } from './drift.js?v=1';
import { makeJets } from './jets.js?v=1';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), PI = Math.PI;
export const AREA = { x: -16, z: -9, w: 32, d: 40 };
let SP = null;
export async function loadStart({ low = false } = {}) { SP = await loadSpace({ low }); return SP; }

export function startScene(G, { DAY, low = false } = {}) {
  const E = G.E, own = new THREE.Group(); own.name = 'start'; G.add(own); DAY.open('diner1', { turn: 180, planet: [24, 17] });
  // what stays itself (its shapes are used again): taken out before the core throws the rest away
  const van = SP.van(), pl = SP.planet('l1'), nest = SP.nest(), JT = makeJets(own, { low }); own.add(van.root, pl.root, nest.root);
  van.root.position.set(4.3, 1.15, 3.6); van.root.rotation.y = PI + 0.62; pl.root.position.set(-15.5, 2.6, 25); pl.root.rotation.y = PI + 0.5; nest.root.position.set(-13, -9, 165); nest.y = -9; nest.root.rotation.y = PI + 0.75; nest.awake = 0.1;
  const far = [['l2', 46, 9, 100, 0.9], ['l5', -8, 9, 120, 1], ['l4', 24, 4, 150, 1.1]].map(([id, x, y, z, s]) => { const p = SP.planet(id); p.root.position.set(x, y, z); p.root.scale.setScalar(s); p.root.rotation.y = PI; own.add(p.root); return p; });
  let K = null, gone = false; const DR = makeDrift({ low, area: [-20, 5, 20, 44], free: [[-9, -2, 9, 9]], y: -2.5, clouds: low ? 5 : 9, stones: low ? 6 : 12, seed: 4 }); own.add(DR.root);
  loadKit({ low, accent: DAY.def.strong }).then((k) => { if (gone) return k.dispose(); K = k; K.floor({ x: 0, z: 0.9, w: 7, d: 4.6, way: 0 }); [[-4.6, -0.1, 5.4], [-6.4, 0.05, 8.6], [-8.4, 0.3, 11.8], [-10.4, 0.6, 15]].forEach(([x, y, z], i) => K.floor({ x, y, z, w: 2, d: 2, way: i + 1, yaw: -0.5 })); own.add(K.done()); });
  // rings on the way to the planet, and a comet now and then
  const rings = SP.many('ring', 3), RP = [[7.5, 2.2, 30, 0.9], [2.0, 2.6, 37, 1.1], [-5, 3.0, 42, 1.3]]; own.add(rings); const comet = SP.many('star', 1), tailL = SP.line({ width: 1.1, color: 0xfff0b8, secs: 1.1, n: low ? 20 : 32 }); own.add(comet, tailL.mesh); let ct = 3.5, t = 0, wave = 2.2;
  const out = V();
  return { van,
    idle(rdt, { P, FIG, BL }) {
      t += rdt; const up = innerWidth < innerHeight, flat = !up && innerHeight <= 520, sx = flat ? -1.9 : 0;   // (a phone on its side: the buttons are on the right, so both stand on the left)
      for (const w of ['a', 'b']) { const s = w === 'a' ? 1 : -1, p = P[w]; p.pos.set(-s * 0.75, 0, 0); FIG[w].update(rdt, { pos: p.pos, yaw: PI + s * 0.16, vx: 0, vz: 0, ground: true, vy: 0, carry: 0, look: null, hold: 0.8, cams: [E.camera] }); BL.set(w === 'a' ? 0 : 1, p.pos.x, 0, 0, 0.6, 0); }
      van.gas = 0.12; van.steer = Math.sin(t * 0.5) * 0.35; if ((wave -= rdt) < 0) { wave = 7 + Math.random() * 4; van.beep(); } van.mood = wave > 6 || (wave > 3 && wave < 3.8) ? 'wow' : 'happy'; const vx = up ? 2.1 : flat ? 1.4 : 5.6, vy = up ? 3.0 : flat ? 1.15 : 1.2, vz = up ? 8.4 : flat ? 5.4 : 6.2; van.root.position.set(vx + Math.sin(t * 0.37) * 0.18, vy, vz); van.update(rdt, t); van.jets(JT, 0.8); JT.update(rdt);
      pl.root.position.set(up ? -6 : -17.5, up ? 7.4 : 3.2, up ? 32 : 31); for (const p of [pl, ...far]) { p.update(rdt, t); p.look(E.camera); } nest.update(rdt, t); nest.look(E.camera); DR.update(rdt); RP.forEach(([x, y, z, a], i) => rings.put(i, x, y + Math.sin(t * 0.7 + i) * 0.15, z, a + Math.sin(t * 0.4 + i) * 0.12));
      ct += rdt; if (ct > 9) { ct = 0; tailL.clear(); } const c = ct / 2.6; if (c < 1) { out.set(46 - c * 92, 27 - c * 7, 74); comet.put(0, out.x, out.y, out.z, 0, 1.9, 0, t * 3); tailL.add(out.x, out.y, out.z, rdt, 0.9); } else comet.put(0, 0, -999, 0, 0, 0.001); tailL.update(rdt, E.camera);
      DAY.update(rdt, [P.a.pos, P.b.pos]); if (K) K.update(rdt, [P.a.pos, P.b.pos], [E.camera]);
      E.focusAt.set(0, 0, 0); E.cam(V(sx + Math.sin(t * 0.2) * 0.5, up ? 1.75 : 1.6, up ? -8.2 : flat ? -5.4 : -5.9), V(sx, up ? 1.3 : flat ? 1.2 : 0.98, 0), 30, up ? 44 : 38); },
    close() { gone = true; own.removeFromParent(); if (K) K.dispose(); DR.dispose(); tailL.dispose(); rings.geometry.dispose(); rings.dispose(); comet.geometry.dispose(); comet.dispose(); for (const p of far) p.root.traverse((o) => { if (o.isMesh) o.geometry.dispose(); }); } };
}
