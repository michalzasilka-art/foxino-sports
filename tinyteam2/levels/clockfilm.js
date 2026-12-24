// TINY TEAM 2 · planet 8 · THE GRUMPY CLOCKWORK: the first picture (the tiny van lands, the lens flies over the loose wheels and the book to his sleeping face), his waking up, the twelve bells (one wide picture; both can still jump) and the end of the whole game (time runs forward, he laughs, all planets come up like the figures of a giant clock) (Coder 1, 24 Dec 2026).
// Everything here is only a lens and what is in the level anyway, so a film loads nothing. The van: Blender D (space.js), the planets: planets.js (the map has them loaded already).
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadPlanets } from '../planets.js?v=2';
import { makeEnd, friends } from '../ends.js?v=10';
import { PLACES as P0 } from './clockwork.js?v=1';
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, FAST = /[?&]fast=1/.test(location.search), FILM = /[?&]film/.test(location.search), WHO = ['a', 'b'], SIDE = { a: 1, b: -1 };
let SEEN = false, SPACE = null;
export const loadFilms = (G) => loadPlanets({ low: G.E.low }).then((s) => { SPACE = s; }).catch(() => null);
// the Bips he had caught on the planets, each in the colour of its planet; they come out of the floor with the strikes
const DANCE = [[0xff8f33, 'spoon'], [0x2f9bf0, 'cap'], [0xff78b4, 'propeller'], [0x47c46a, 'lamp'], [0x8f6bff, 'phones'], [0xe8402c, 'star']];

export function makeFilms(G, D) {
  const low = G.E.low, van = SPACE ? SPACE.van() : null, park = new THREE.Vector3(P0.van.x, P0.van.y, P0.van.z), p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), F = { van }, him = D.him;
  if (van) { G.add(van.root); van.root.position.copy(park); van.root.rotation.y = P0.van.yaw; van.root.traverse((m) => { if (m.isMesh) m.userData.sh = 1; }); }
  // a lens that goes softly from line to line: [seconds, where, what it looks at, how wide]. On a narrow picture it opens wider, and what is still missing it goes back
  // U = the line for an upright phone: there he stands as he is, tall, and nothing is opened wider
  const lens = (L, t, cam, as, U) => { const tall = U && as < 0.8; if (tall) L = U; let i = 0; while (i < L.length - 1 && L[i + 1][0] <= t) i++; const a = L[i], b = L[i + 1] || a, k = a === b ? 0 : sm((t - a[0]) / (b[0] - a[0])); p0.fromArray(a[1]).lerp(p1.fromArray(b[1]), k); const x = p0.x, y = p0.y, z = p0.z; p0.fromArray(a[2]).lerp(p1.fromArray(b[2]), k); const f = Math.tan((a[3] + (b[3] - a[3]) * k) * PI / 360) * (tall ? 1 : Math.max(1, 1.45 / as)), v = Math.min(f, 0.84), back = Math.min(1.4, f / v); cam.position.set(p0.x + (x - p0.x) * back, p0.y + (y - p0.y) * back, p0.z + (z - p0.z) * back); cam.up.set(0, 1, 0); cam.lookAt(p0); cam.fov = Math.atan(v) * 360 / PI; cam.aspect = as; cam.updateProjectionMatrix(); };
  const wait = (dt) => { if (!van) return; const L = window.TT.view(); let d = 1e9; for (const v of L) d = Math.min(d, v.cam.position.distanceTo(park)); van.root.visible = d > 4.5 && D.k < 4 || !!G.S.film; if (!van.root.visible) return; van.far(d > (low ? 9 : 16)); van.mood = 'happy'; van.fly = 0; van.gas = 0; van.update(dt, G.T); };

  // ---------- the first picture: 5 s, once on every page; both stand still meanwhile
  const ONE = [[0, [-9, 4, -93], [3, 2, -70], 48], [1.9, [-6, 5, -86], [0, 4, -44], 52], [5, [3.4, 7.6, -13], [0, 8.4, 6], 56]], ONE_UP = [[0, [-8, 4, -94], [4, 3, -70], 56], [1.9, [-5, 6, -88], [0, 5, -44], 58], [5, [2.4, 7.6, -17], [0, 7.6, 6], 60]];
  F.first = () => { if (SEEN || (FAST && !FILM)) return false; SEEN = true; let down = false; const at = new THREE.Vector3(0, 0, -62), f = { secs: 5, t: 0, t0: 0, at, start() {}, play(t, dt, cam, as) {
      if (van) { const u = sm(t / 2.1); van.root.visible = true; van.far(false); van.fly = t < 1.7 ? 1 : 0; van.gas = t < 1.6 ? 0.7 : 0; van.mood = t > 2 ? 'wow' : 'happy'; van.root.position.set(park.x - 12 * (1 - u), park.y + 7 * (1 - u) ** 1.5, park.z - 22 * (1 - u)); van.root.rotation.set(0, P0.van.yaw + 0.5 * (1 - u), 0); van.update(dt, t); if (t > 2.05 && !down) { down = true; G.snd.play('slap', 0, { rate: 0.7 }); } } if (t > 2.6) at.set(0, 4, 0); lens(ONE, t, cam, as, ONE_UP); } };
    G.S.film = f; G.HUD.show(false); dispatchEvent(new Event('resize')); for (const w of WHO) G.freeze(w, true); G.big('THE GRUMPY CLOCKWORK', 'Time runs the wrong way round! Set him right.', 3800); G.snd.play('whistle'); F.on = f; return true; };

  // ---------- one short look. Both stand still, nothing of the time is lost
  const SHOTS = { wake: { secs: 5.2, at: [0, 4, 0], L: [[0, [0, 2.2, -19], [0, 6.8, 6], 58], [0.75, [0, 2.2, -19], [0, 6.8, 6], 58], [1.7, [0, 1.1, -9.5], [0, 9.2, 6], 74], [3.4, [0.4, 1.2, -9.8], [0, 9.2, 6], 72], [4.3, [3.4, 5, -12], [0, 8.2, 6], 60], [5.3, [3.6, 5.2, -12.6], [0, 8, 6], 60]] } };
  F.look = (n) => { if (FAST && !FILM || G.S.film) return false; const o = SHOTS[n]; F.see = { t: 0, o }; G.wide({ at: new THREE.Vector3(...o.at), come: 0.55, go: 0.55, play(t, dt, cam, as) { lens(o.L, t, cam, as); } }); for (const w of WHO) G.freeze(w, true); return true; };
  const round = () => { for (const w of WHO) { const c = window.TT.CAMS && window.TT.CAMS[w]; if (c) { c.yaw = 0; c.free = 0; c.spin = 0; } } };   /* (a wide picture turns both lenses its own way: back to him) */

  // ---------- the twelve bells: one wide picture, with every strike one more Bip
  const crew = DANCE.concat(DANCE).map(([color, top], i) => { const s = i % 2 ? -1 : 1, r = Math.floor(i / 2), x = s * (4.4 + (r % 3) * 2) + (r > 2 ? s * 0.9 : 0), z = -3.2 - (r % 3) * 0.5 - (r > 2 ? 2.4 : 0), g = D.bips.figure({ size: 2, color, top, act: i % 3 ? 'dance' : 'cheer' }); g.root.position.set(x, -2, z); g.root.rotation.y = PI + s * 0.25; g.root.visible = false; G.add(g.root); return { g, x, z, at: 1e9, up: 0 }; });
  const RING = [[0, [0, 2.8, -15], [0, 7.6, 6], 62], [6, [4.2, 3.2, -15.8], [0, 7.8, 6], 62], [12.4, [-4, 3.8, -17], [0, 8.2, 6], 62], [15, [-4, 3.8, -17], [0, 8.2, 6], 62]], RING_UP = RING.map(([t, p, q]) => [t, [p[0] * 0.6, p[1] + 1, p[2] - 5], q, 62]);
  F.bells = (t0) => { crew.forEach((c, i) => { c.at = t0 + i + 0.1; }); G.wide({ at: new THREE.Vector3(0, 2, 0), come: 0.9, go: 0.01, play(t, dt, cam, as) { lens(RING, t, cam, as, RING_UP); } }); };
  const dance = (rdt, T) => { for (const c of crew) { if (T > c.at && c.up < 1) { if (!c.g.root.visible) { c.g.root.visible = true; G.fx.confetti(new THREE.Vector3(c.x, 0.4, c.z), 0.5, 8); } c.up = Math.min(1, c.up + rdt / 0.45); } if (c.g.root.visible) c.g.root.position.y = -1.2 * (1 - sm(c.up)) + 1.1 * Math.sin(PI * cl(c.up)); } };

  F.tick = (dt) => { const s = F.see; if (s) { s.t += dt; G.S.left += dt; if (s.t >= s.o.secs) { F.see = null; G.wide(null); round(); for (const w of WHO) G.freeze(w, false); } } dance(dt, G.S.film ? 1e8 : G.T);
    const f = F.on; if (!f) { if (!G.S.film) wait(dt); return; } G.S.left += dt; if (f.t < f.secs - 0.02) return; F.on = null; if (G.S.film === f) G.S.film = null; if (van) { van.root.position.copy(park); van.root.rotation.set(0, P0.van.yaw, 0); } G.HUD.show(true); dispatchEvent(new Event('resize')); for (const w of WHO) { G.freeze(w, false); if (G.FIG[w].cut) G.FIG[w].cut(); } G.snd.play('found'); };
  F.stop = () => { F.see = null; };

  // ---------- the end of the whole game. He laughs, time runs forward, the seven planets stand round him like the figures of a clock, fireworks over the galaxy
  const PL = SPACE && SPACE.planet ? ['l1', 'l2', 'l3', 'l4', 'l5', 'l6', 'l7'].map((id, i) => { const p = SPACE.planet(id), a = (i - 3) * PI / 5.4, R = 27; if (!p) return null; if (p.solve) p.solve(true); p.x = R * 1.25 * Math.sin(a); p.y = 7 + R * 0.98 * Math.cos(a); p.z = 40; p.root.position.set(p.x, p.y, p.z); p.root.rotation.y = PI; p.root.visible = false; G.add(p.root); return p; }).filter(Boolean) : [];
  const marks = { a: [0.75, 0, -5, PI], b: [-0.75, 0, -5, PI] }, fr = friends(G, marks, 4.2, { floor: 0, hug: 1 }), COLS = [0xffc24a, 0xff6fb0, 0x5ad1ff, 0x7be36a, 0xff8a1e, 0xb18cff], burst = (x, y, i) => () => D.fw.fire(new THREE.Vector3(x * 0.7, 0, 30), new THREE.Vector3(x, y, 34), { color: COLS[i % 6], color2: COLS[(i + 2) % 6], size: 9 + (i % 3) * 2, kind: ['ball', 'star', 'willow', 'ring'][i % 4], rise: 0.6 }), S = 10.5;
  F.end = makeEnd(G, { secs: S, from: 5.5, at: [0, 3, 0], marks, back: 1.3, words: ['YOU SAVED THE GALAXY!', 'Time runs forward again.'], wordsAt: 6.6,
    lens: [[0, [3, 6.4, -9.5], [0, 8.8, 5], 58], [2.4, [1.4, 6, -12], [0, 8.4, 5], 58], [4.4, [0, 3, -13], [0, 3.6, 0], 52], [5.8, [0, 4, -19], [0, 7, 4], 54], [7.6, [0, 7.4, -31], [0, 15.4, 12], 62], [S, [0, 8.4, -35], [0, 16, 12], 62]],
    cues: [...fr.cues, [0.05, () => { him.laugh = 1; him.dance = 0; him.mood = 'happy'; }], [0.1, () => G.sfx.cheer(), 'sound'], [0.4, () => { G.big('HA HA HA!', '', 1500); }, 'sound'], [2.5, () => { him.laugh = 0.3; him.dance = 1; }], ...PL.map((p, i) => [5.4 + i * 0.34, () => G.snd.play('star', i), 'sound']), [5.2, () => G.snd.play('win'), 'sound'], ...[[0.5, -13, 18], [1.1, 14, 21], [1.7, 0, 27], [4.9, -16, 21], [5.4, 17, 25], [6, -5, 33], [6.5, 26, 19], [7, -28, 24], [7.4, 8, 37], [7.9, -15, 31], [8.3, 30, 30], [8.8, -33, 17], [9.2, 17, 35], [9.7, -8, 25]].map(([t, x, y], i) => [t, burst(x, y, i)]), [6.6, () => G.sfx.cheer(), 'sound']],
    start() { D.skyT = 1e9; for (const w of WHO) G.look(w, null); for (const c of crew) c.at = 0; if (van) van.root.visible = false; }, play(t, dt) { fr.play(t); PL.forEach((p, i) => { const u = cl((t - 5.4 - i * 0.34) / 0.7), k = u <= 0 ? 0 : 1 + 0.5 * Math.sin(u * PI) * (1 - u) - (1 - sm(u)); p.root.visible = k > 0.01; if (!p.root.visible) return; p.root.scale.setScalar(Math.max(0.01, k) * 1.7); p.update(dt, t); }); } });
  F.planets = PL; F.crew = crew; return F;
}
