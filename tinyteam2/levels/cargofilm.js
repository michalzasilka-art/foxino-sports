// TINY TEAM 2 · planet 3 · CARGO MOON: the first picture (the van flies to PARCEL MOON, a giant parcel in space, and its lid opens) and the last one (high five before the finished puzzle; then from space: the lid is open and all parcels fly home) (Coder 1, 24 Dec 2026).
// The giant parcel and how its parcels fly: Blender C (cg_scenes.js), the van: Blender D (space.js). Far behind the level (z 900), only drawn in the two films. Built like zipfilm.js.
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadKit } from '/shared/future/kit.js?v=1';
import { loadSpace } from '/shared/future/space.js?v=1';
import { makeEnd, friends, out } from '../ends.js?v=11';
import { CARD, TINTS, PLACES as P0 } from './cargo.js?v=1';
import { makeHome } from './cargodress.js?v=1';
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, ss = (a, b, x) => sm((x - a) / (b - a)), FAR = 900, FAST = /[?&]fast=1/.test(location.search), FILM = /[?&]film/.test(location.search), rnd = (i) => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5; return x - Math.floor(x); };
let SEEN = false, KIT = null, SPACE = null;
export const loadFilms = (G) => Promise.all([loadKit({ url: new URL('../models/parcels.glb?v=1', import.meta.url).href, low: G.E.low, accent: 0xe2a869, ground: CARD, cast: false }).then((k) => { KIT = k; }), loadSpace({ low: G.E.low }).then((s) => { SPACE = s; }).catch(() => null)]);

// open(k) = the lids, fly(t) = its parcels: 0 = all inside, 1 = all on their way home (to = where home is)
function makeGiant(K, to, n) {
  const T = K.thing('giant', { far: false }), L = [], base = TINTS.concat([0xf2c78e, 0xcac7df, 0xffd21c]), lid = [1, 2, 3, 4].map((i) => T.getObjectByName('giant-lid-' + i)); for (let i = 0; i < n; i++) L.push({ h: K.add('bit', { x: 0, y: 8, z: 0, color: base[Math.floor(rnd(i + 77) * base.length)] }), a: rnd(i) * 6.283, r: Math.sqrt(rnd(i + 1300)) * 9.6, d: rnd(i + 2600), s: 0.7 + 1.1 * rnd(i + 3900) ** 2, w: [rnd(i + 11) * 4 - 2, rnd(i + 12) * 4 - 2, rnd(i + 13) * 4 - 2], u: rnd(i + 14) * 6.28, q: 3 + 20 * rnd(i + 15) });
  const q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3();
  const S = { T, open(k) { const l = ss(0, 0.8, k), i = ss(0.25, 1, k); [['z', -1.9 * l], ['z', 1.9 * l], ['x', 1.9 * i], ['x', -1.9 * i]].forEach(([ax, v], j) => { if (lid[j]) lid[j].rotation[ax] = v; }); return S; },
    fly(t) { for (const o of L) { const h = o.h, v = Math.max(0, t * 1.9 - o.d * 0.95), u = Math.min(1, v), w = 1 - u, x = o.r * 0.9 + o.q * 0.5, far = 4 * u * w; a.set(Math.cos(o.a) * o.r, 10.2 + o.d * 1.9, Math.sin(o.a) * o.r); b.set(Math.cos(o.a) * x, 34 + 22 * o.d, Math.sin(o.a) * x);
        p.copy(a).multiplyScalar(w * w).addScaledVector(b, 2 * u * w).addScaledVector(to, u * u); p.x += Math.cos(o.a * 3) * o.q * 0.7 * far; p.y += Math.sin(o.a * 5) * o.q * 0.45 * far; h.m.compose(p, q.setFromEuler(e.set(o.u + o.w[0] * v * 5, o.u * 2 + o.w[1] * v * 5, o.w[2] * v * 5)), s.setScalar(o.s)); h.x = p.x; h.y = p.y; h.z = p.z; h.sx = h.sz = o.s; for (const [m, i] of h.in) { m.setMatrixAt(i, h.m); m.instanceMatrix.needsUpdate = true; } } return S; } };
  return S.open(0).fly(0); }

export function makeFilms(G, D) {
  const low = G.E.low, S = new THREE.Group(), home = makeHome(low).at(-20, 13, 10), M = makeGiant(KIT, home.dir.clone().multiplyScalar(0.86), low ? 400 : 1000), van = SPACE ? SPACE.van() : null, park = new THREE.Vector3(P0.van.x, P0.van.y - 1.2, P0.van.z); KIT.done(); S.add(M.T, KIT.root, home); S.position.set(0, 0, FAR); S.visible = false; S.name = 'space'; G.add(S); if (van) G.add(van.root);
  for (const o of [S, van && van.root]) if (o) o.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.sh = 1; m.userData.noCast = true; } });
  // out in space there is no haze
  const fog = G.E.scene && G.E.scene.fog, f0 = fog ? [fog.near, fog.far] : null, clear = (on) => { if (fog && f0) { if (on && fog.near < 200) { f0[0] = fog.near; f0[1] = fog.far; } fog.near = on ? 240 : f0[0]; fog.far = on ? 900 : f0[1]; } }, show = (on) => { S.visible = on; clear(on); D.life.home.visible = !on; };
  const space = (x, y, z, rx, ry, mood, dt, t) => { if (!van) return; if (van.root.parent !== S) { S.add(van.root); van.root.scale.setScalar(1.3); van.root.visible = true; van.fly = 1; van.far(false); } van.gas = 0.7; van.mood = mood; van.root.position.set(x, y, z); van.root.rotation.set(rx, ry, 0); van.update(dt, t); }, near = new THREE.PerspectiveCamera(), draw = (cam) => { near.position.copy(cam.position); near.position.z -= FAR; near.quaternion.copy(cam.quaternion); near.projectionMatrix.copy(cam.projectionMatrix); near.updateMatrixWorld(true); KIT.update(0.2, [], [near]); };   /* (the kit works out what is seen where it stands itself, not 900 m away) */
  // between the films the van waits over the edge of the sheet and watches; the found Bips fly to it
  const wait = (dt) => { if (!van) return; if (van.root.parent === S) { G.add(van.root); van.root.scale.setScalar(1); van.root.rotation.set(0.12, 0, 0); van.fly = 1; van.gas = 0.25; van.steer = 0; } van.root.position.copy(park); van.root.position.y += 0.18 * Math.sin(G.T * 1.3); const d = Math.min(...['a', 'b'].map((w) => Math.hypot(G.P[w].pos.x, G.P[w].pos.z - park.z))), in3 = window.TT.view().some((v) => v.cam.position.z < park.z + 5); van.root.visible = d < 34 && !in3; if (!van.root.visible) return;   /* (never a lens inside it) */ van.far(d > (low ? 7 : 13)); van.mood = 'happy'; van.update(dt, G.T); };
  const F = { S, van };

  // ---------- the first picture: 3.6 s, once on every page; both stand still meanwhile. The van comes near, the lids jump up
  F.first = () => { if (SEEN || (FAST && !FILM)) return false; SEEN = true; const at = new THREE.Vector3(0, 0, FAR); let pop = false; const f = { secs: 3.7, t: 0, t0: 0, at, start() {}, play(t, dt, cam, as) {
      const u = sm(t / 3.4), o = cl((t - 1.35) / 1.5), j = o > 0 && o < 1 ? 0.35 * Math.sin(o * 22) * (1 - o) : 0; M.open(o * 1.02); M.T.rotation.z = 0.02 * j; M.T.position.y = 0.6 * Math.sin(t * 1.1) + j; if (t > 1.35 && !pop) { pop = true; G.snd.play('net', 0, { rate: 0.6 }); G.snd.play('boing'); }
      space(12 - 10 * u, 19 + 15 * sm(u * 1.25) - 5 * ss(0.8, 1, u), -42 + 38 * u, -0.25 * Math.sin(PI * u) + 0.5 * ss(0.75, 1, u), -0.3 + 0.1 * u, t > 1.5 ? 'wow' : 'happy', dt, t); const n = Math.tan(50 * PI / 360) * Math.max(1, 1.3 / as), tan = Math.min(0.72, n), k = n / tan; cam.position.set((8 + 3 * u) * k, 15 + (9 + 25 * u) * k, FAR + 20 + (-82 + 13 * u) * k); cam.up.set(0, 1, 0); cam.fov = Math.atan(tan) * 360 / PI; cam.aspect = as; cam.lookAt(1, 13.5 + 2 * u, FAR + 12); cam.updateProjectionMatrix(); draw(cam); } };
    show(true); M.fly(0); G.S.film = f; G.HUD.show(false); dispatchEvent(new Event('resize')); for (const w of ['a', 'b']) G.freeze(w, true); G.big('CARGO MOON', 'It is one giant parcel. Seven puzzle pieces are lost in it!', 3000); G.snd.play('whistle'); F.on = f; return true; };
  F.tick = (dt) => { const f = F.on; if (!f) { if (!G.S.film) wait(dt); return; } G.S.left += dt; if (f.t < f.secs - 0.02) return; F.on = null; show(false); if (G.S.film === f) G.S.film = null; G.HUD.show(true); dispatchEvent(new Event('resize')); for (const w of ['a', 'b']) { G.freeze(w, false); if (G.FIG[w].cut) G.FIG[w].cut(); } G.snd.play('found'); };
  F.stop = () => { clear(false); };

  // ---------- the last one: the box lies flat again, high five before the puzzle; cut: the giant parcel is open, all parcels fly home to the blue planet
  const z = P0.puzzle.z, marks = { a: [0.63, 0, z - 2.6, 0], b: [-0.63, 0, z - 2.6, 0] }, fr = friends(G, marks, 0.35), CUT = 2.5, at0 = [0, 0, z - 2]; F.end = makeEnd(G, { secs: 6.6, from: CUT, at: at0, marks, words: ['ALL PARCELS FLY HOME!', 'The puzzle is complete'], wordsAt: 4.4,
    lens: [[0, [0.4, 2.3, z - 9.4], [0, 1.9, z], 46], [CUT - 0.02, [0, 2.6, z - 10.4], [0, 2.4, z], 48], [CUT, [13, 31, FAR - 52], [0, 17, FAR + 8], 52, 'cut'], [6.6, [16, 33, FAR - 62], [-9, 34, FAR + 50], 58]],
    cues: [...fr.cues, [0.7, () => G.snd.play('found'), 'sound'], [CUT, () => { F.end.at.set(0, 0, FAR); show(true); }], [CUT + 0.1, () => { G.snd.play('whistle'); G.snd.play('boing'); }, 'sound'], [CUT + 0.9, () => { G.snd.play('win'); G.sfx.cheer(); }, 'sound']],
    start() { D.F.set(0); D.up = 0; for (const w of ['a', 'b']) G.look(w, null); F.end.at.set(...at0); show(false); M.open(0.3).fly(0); D.pic.forEach((h) => h.show(true)); D.last.show(false); },
    play(t, dt) { for (const w of ['a', 'b']) { const p = G.P[w], m = marks[w]; p.pos.set(m[0], m[1], m[2]); p.vel.set(0, 0, 0); p.ground = true; p.on = null; p.air = 0; }   /* (not held: 1 of ends.js: that stays on the player after the film) */
      fr.play(t); if (t < CUT) return; const u = t - CUT; M.open(0.3 + 0.72 * out(u / 0.8)).fly(cl(u / 6.4) * 0.92); space(17 - 4 * u, 25 + 1.6 * u, -28 - 1.5 * u, 0.1, -2.6 - 0.12 * u, 'happy', dt, t); for (const v of window.TT.view()) draw(v.cam); } });
  return F;
}
