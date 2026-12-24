// TINY TEAM 2 · planet 7 NEON CANYON, the closing film (Coder 4, 24 Dec 2026): the golden glow falls away, and she hovers before the biggest lamp of all, turned round to us, the two on her back. High five; then the lens goes far
// back: the whole moon smiles, and everybody who was in the way today flies round it like a ring. ONE picture for both, also behind the result card (ends.js). Made only from what is in the level, so nothing loads.
//   makeFilm(G, D)   in build, after moon and ride        D.show = null | { place, yaw }   while it runs: mothride.js puts the moth there, p7.js leaves the traffic alone
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeEnd, friends } from '../ends.js?v=14';
import { P7, frame } from './canyonland.js?v=3';
const PI = Math.PI, sm = (k) => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); }, V = (x, y, z) => new THREE.Vector3(x, y, z);
export function makeFilm(G, D) {
  const m = D.moon, h = frame(P7.legs3[2].to + 165).h, R = m.r, yaw = h + PI, c = Math.cos(yaw), s = Math.sin(yaw), o = m.g.position;
  // places as she sees them: x to her left, y up, z forward (towards the lens), from the middle of the moon
  const at = (x, y, z) => [o.x + x * c + z * s, o.y + y, o.z - x * s + z * c], M0 = [0, -0.56 * R, R + 45], her = V(...at(...M0)), on = (x, y, z) => at(M0[0] + x, M0[1] + y, M0[2] + z);
  const BACK = P7.sit, marks = { a: [...on(0.625, BACK, -0.75), yaw], b: [...on(-0.625, BACK, -0.75), yaw] }, y0 = marks.a[1], fr = friends(G, marks, 0.75, { lens: yaw }), list = () => [...D.ride.CARS.flat(), ...D.ride.STREAM];
  return makeEnd(G, { secs: 6, from: 2.8, at: [her.x, her.y, her.z], marks, held: 1, back: 1.5, words: ['THE BIGGEST LAMP!', 'And everybody flew along'], wordsAt: 4.5,
    lens: [[0, on(5.6, 5.4, 8.6), on(0, 1.3, -0.2), 40], [2.2, on(4.6, 4.8, 7.6), on(0, 1.3, -0.2), 40], [4, on(0.6, 5.2, 25), on(0, 8.2, 0), 52], [6, on(-0.6, 5.6, 27), on(0, 8.4, 0), 52]],
    cues: [...fr.cues, [2.4, () => { D.moth.flap(1); }], [2.5, () => { D.song.deep([[0, 0.3], [4, 0.3], [7, 0.3], [12, 1.2]], { vol: 0.6 }); }, 'sound'], [3.2, () => { G.snd.play('win'); G.sfx.cheer(); }, 'sound']],
    start() { D.away(); D.ride.F.mode = 'end'; D.ride.F.v = 0; D.show = { place: her.clone(), yaw }; m.calm(0.4); },
    play(t) {
      m.calm(0.4 + 0.6 * sm(t / 1.4)); const w = 0.22 * Math.sin(D.t * 1.5); D.show.place.set(her.x, her.y + w, her.z); marks.a[1] = marks.b[1] = y0 + w + D.moth.lean.position.y; fr.play(t);
      list().forEach((k, i, L) => { const a = i / L.length * 2 * PI + 0.22 * D.t, r = R * 1.34 + 3 * Math.sin(i * 2.4), q = at(Math.cos(a) * r, Math.sin(a) * r * 0.8, 0.25 * R + 5 * Math.sin(i * 1.7)); k.v.room = 1; D.fleet.put(k.v, q[0], q[1], q[2], 0, yaw - 1.1 * Math.sin(a), 0.16 * Math.sin(D.t * 2 + i)); });
    } });
}
