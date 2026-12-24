// TINY TEAM 2 · planet 6 · GIANT'S WORKSHOP: the first picture (the tiny van lands on the bench, the lens goes up two boots like two gates to his sleeping face), three short looks down (how high we are!), the picture of the sneeze and the great moment (both on the cord: click, his lamp, his eyes, the whole sky, he waves) (Coder 1, 24 Dec 2026).
// Everything here is only a lens and what is in the level anyway, so a film loads nothing. The van: Blender D (space.js).
import * as THREE from '/penalty/lib/three.module.min.js';
import { loadSpace } from '/shared/future/space.js?v=2';
import { makeEnd, friends } from '../ends.js?v=14';
import { PLACES as P0 } from './workshop.js?v=3';
const PI = Math.PI, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, ss = (a, b, x) => sm((x - a) / (b - a)), FAST = /[?&]fast=1/.test(location.search), FILM = /[?&]film/.test(location.search), WHO = ['a', 'b'], SIDE = { a: 1, b: -1 };
let SEEN = false, SPACE = null;
export const loadFilms = (G) => loadSpace({ low: G.E.low }).then((s) => { SPACE = s; }).catch(() => null);

export function makeFilms(G, D) {
  const low = G.E.low, van = SPACE ? SPACE.van() : null, park = new THREE.Vector3(P0.van.x, P0.van.y, P0.van.z), p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), F = { van };
  if (van) { G.add(van.root); van.root.position.copy(park); van.root.rotation.y = P0.van.yaw; van.root.traverse((m) => { if (m.isMesh) { m.userData.sh = 1; } }); }
  // a lens that goes softly from line to line: [seconds, where, what it looks at, how wide]. On a narrow picture it opens wider, and what is still missing it goes back
  // U = the line for an upright phone: there he stands as he is, tall, and nothing is opened wider
  const lens = (L, t, cam, as, U) => { const tall = U && as < 0.8; if (tall) L = U; let i = 0; while (i < L.length - 1 && L[i + 1][0] <= t) i++; const a = L[i], b = L[i + 1] || a, k = a === b ? 0 : sm((t - a[0]) / (b[0] - a[0])); p0.fromArray(a[1]).lerp(p1.fromArray(b[1]), k); const x = p0.x, y = p0.y, z = p0.z; p0.fromArray(a[2]).lerp(p1.fromArray(b[2]), k); const f = Math.tan((a[3] + (b[3] - a[3]) * k) * PI / 360) * (tall ? 1 : Math.max(1, 1.45 / as)), v = Math.min(f, 0.84), back = Math.min(1.4, f / v); cam.position.set(p0.x + (x - p0.x) * back, p0.y + (y - p0.y) * back, p0.z + (z - p0.z) * back); cam.up.set(0, 1, 0); cam.lookAt(p0); cam.fov = Math.atan(v) * 360 / PI; cam.aspect = as; cam.updateProjectionMatrix(); };
  // the van stands on the bench and watches (never a lens inside it)
  const wait = (dt) => { if (!van) return; const L = window.TT.view(); let d = 1e9; for (const v of L) d = Math.min(d, v.cam.position.distanceTo(park)); van.root.visible = d > 4.5 && D.k < 10 || !!(G.S.wide || G.S.film); if (!van.root.visible) return; van.far(d > (low ? 9 : 16)); van.mood = 'happy'; van.fly = 0; van.gas = 0; van.update(dt, G.T); };

  // ---------- the first picture: 4.6 s, once on every page; both stand still meanwhile
  const ONE = [[0, [-15, 2.4, -96], [-4, 4.5, -58], 46], [1.7, [-10, 3, -99], [-1, 10, -44], 52], [4.6, [0, 6.5, -97], [0, 21, -26], 60]];
  const ONE_UP = [[0, [-14, 2.8, -92], [-8, 9, -56], 52], [1.7, [-7, 3.8, -93], [-3, 16, -40], 58], [4.6, [0, 7.6, -94], [0, 20.2, -26], 61]];
  F.first = () => { if (SEEN || (FAST && !FILM)) return false; SEEN = true; let down = false; const at = new THREE.Vector3(0, 0, -62), f = { secs: 4.6, t: 0, t0: 0, at, start() {}, play(t, dt, cam, as) {
      if (van) { const u = sm(t / 2.1); van.root.visible = true; van.far(false); van.fly = t < 1.7 ? 1 : 0; van.gas = t < 1.6 ? 0.7 : 0; van.mood = t > 2 ? 'wow' : 'happy'; van.root.position.set(park.x - 12 * (1 - u), park.y + 7 * (1 - u) ** 1.5, park.z - 22 * (1 - u)); van.root.rotation.set(0, P0.van.yaw + 0.5 * (1 - u), 0); van.update(dt, t); if (t > 2.05 && !down) { down = true; G.snd.play('slap', 0, { rate: 0.7 }); } } lens(ONE, t, cam, as, ONE_UP); } };
    G.S.film = f; G.HUD.show(false); dispatchEvent(new Event('resize')); for (const w of WHO) G.freeze(w, true); G.big("GIANT'S WORKSHOP", 'Shh! He sleeps. Go up!', 3600); G.snd.play('whistle'); F.on = f; return true; };

  // ---------- one short look: how high they are. Both stand still, nothing of the time is lost
  // (U = the upright phone: there the lens stays before him. It used to go back to get everything in, and then it stood behind his belly: a brown wall. The van stands under the words)
  const SHOTS = {
    leg: { secs: 1.7, at: [0, 10, -20], L: [[0, [1.2, 25, -12.4], [0, 3, -48], 64], [2.4, [-1.2, 26, -12.4], [0, 3, -50], 62]], U: [[0, [1.2, 25, -12.4], [-5, 11, -52], 60], [2.4, [-1.2, 26, -12.4], [-6, 11, -54], 56]], say: ['10 METRES UP!', 'Look, our van!'] },
    belly: { secs: 1.6, at: [0, 15, -12], L: [[0, [5, 23.6, -13.6], [-1, 4, -50], 60], [2.4, [3.4, 24.4, -13.8], [-1, 4, -52], 58]], U: [[0, [5, 23.6, -13.6], [-5, 10, -52], 60], [2.4, [3.4, 24.4, -13.8], [-6, 10, -54], 56]], say: ['16 METRES UP!', ''] },
    hat: { secs: 1.9, at: [0, 41, -14], L: [[0, [1.5, 57, -13.5], [0, 13, -45], 66], [2.6, [-1.5, 59, -14], [0, 12, -46], 64]], U: [[0, [1.5, 57, -13.5], [-5, 23, -50], 64], [2.6, [-1.5, 59, -14], [-6, 23, -52], 60]], say: ['42 METRES UP!', 'Where is our van?'] },
    // he sneezes: both fly out of his mouth on to his hat
    sneeze: { secs: 1.55, at: [0, 38, -14], free: true, come: 0.01, L: [[0, [13, 30, -58], [0, 36, -14], 50], [2.2, [9, 34, -62], [0, 39, -14], 50]] } };
  F.look = (n) => { if (FAST && !FILM || G.S.film) return false; const o = SHOTS[n]; F.see = { t: 0, o }; const at = new THREE.Vector3(...o.at); G.wide({ at, come: o.come ?? 0.55, go: 0.55, play(t, dt, cam, as) { lens(o.L, t, cam, as, o.U); } }); if (!o.free) for (const w of WHO) G.freeze(w, true); if (o.say) G.big(o.say[0], o.say[1], 1300); return true; };

  F.tick = (dt) => { const s = F.see; if (s) { s.t += dt; if (!s.o.free) G.S.left += dt; if (s.t >= s.o.secs) { F.see = null; G.wide(null); for (const w of WHO) { const c = window.TT.CAMS && window.TT.CAMS[w]; if (c) { c.yaw = 0; c.free = 0; c.spin = 0; } }   /* (a wide picture turns both lenses its own way: back to him) */ if (!s.o.free) for (const w of WHO) G.freeze(w, false); } }
    const f = F.on; if (!f) { if (!G.S.film) wait(dt); return; } G.S.left += dt; if (f.t < f.secs - 0.02) return; F.on = null; if (G.S.film === f) G.S.film = null; if (van) { van.root.position.copy(park); van.root.rotation.set(0, P0.van.yaw, 0); } G.HUD.show(true); dispatchEvent(new Event('resize')); for (const w of WHO) { G.freeze(w, false); if (G.FIG[w].cut) G.FIG[w].cut(); } G.snd.play('found'); };
  F.stop = () => { F.see = null; };

  // ---------- the great moment. The day changes with his lamp: from late afternoon to bright morning
  let A = null, B = null; const c0 = new THREE.Color(), c1 = new THREE.Color(), hex = (a, b, k) => c0.set(a).lerp(c1.set(b), k).getHex(), num = (a, b, k) => a + (b - a) * k; let said = -1;
  const day = (k) => { const n = Math.round(k * 14); if (n === said) return; said = n; k = n / 14; if (!B) { A = G.DAY.open('giant', { turn: 180 }).def; B = G.DAY.open('awake', { turn: 180 }).def; } G.DAY.open(k ? 'awake' : 'giant', { turn: 180, sky: A.sky.map((c, i) => hex(c, B.sky[i], k)), sun: [hex(A.sun[0], B.sun[0], k), num(A.sun[1], B.sun[1], k), num(A.sun[2], B.sun[2], k), num(A.sun[3], B.sun[3], k)], shade: A.shade.map((c, i) => hex(c, B.shade[i], k)), stars: num(A.stars ?? 1, B.stars ?? 1, k) }); };
  const marks = { a: [0.63, 18, -20.4, 0], b: [-0.63, 18, -20.4, 0] }, stand = () => { for (const w of WHO) { const q = D.R.ball.at(SIDE[w] * 0.63, 0); marks[w][0] = q.x; marks[w][1] = q.y; marks[w][2] = q.z; } }, fr = friends(G, marks, 3.1, { floor: 18 }); F.stand = stand;
  F.end = makeEnd(G, { secs: 8, from: 2.2, at: [0, 20, -18], marks, back: 1.35, words: ['GOOD MORNING, GIANT!', 'You woke him up together'], wordsAt: 5.2,
    lens: [[0, [1.6, 20, -35], [0, 25.5, -15], 62], [2.6, [0.6, 20.4, -37.5], [0, 27.5, -14], 60], [4.4, [5, 23, -46], [0, 28, -14], 56], [8, [13, 20, -108], [0, 25, -20], 54]],
    cues: [...fr.cues, [0.02, () => { D.GI.wake(); D.GI.dream(0); }], [0.05, () => G.snd.play('switch'), 'sound'], [0.5, () => G.snd.play('glow'), 'sound'], [1.5, () => G.snd.play('glow', 3), 'sound'], [2.2, () => { G.snd.play('win'); G.sfx.cheer(); }, 'sound'], [2.7, () => D.GI.look({ x: 0, y: 20, z: -30 })], [3.0, () => D.GI.wave(2, true)], [4.6, () => G.fx.confetti(new THREE.Vector3(0, 24, -24), 1, 26)]],
    start() { said = -1; for (const w of WHO) G.look(w, null); if (van) { van.root.visible = true; van.far(false); van.mood = 'wow'; } },
    play(t, dt) { stand(); D.cord.pull = 1; for (const w of WHO) { const p = G.P[w], m = marks[w]; p.pos.set(m[0], m[1], m[2]); p.vel.set(0, 0, 0); p.ground = true; p.on = null; p.air = 0; } fr.play(t); day(ss(0.15, 2.4, t)); if (van) { van.root.visible = true; van.fly = 0; van.update(dt, t); } } });
  F.day = day; return F;
}
