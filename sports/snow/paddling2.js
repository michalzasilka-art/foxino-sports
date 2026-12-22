// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1; Michal: "Redo all the games in foxino sports in this style … make sure each model is perfect … keep the image generated").
// Four dragon boats race down a fjord in the morning sun: start bay, pines, rapids, the glacier, the narrows, the final sprint. Played as before: ten questions, six seconds each, and the
// answer counts most when the salmon is in the green part of the bar. The old game is paddling.js: ?paddling=old, and the class race.
// The course and all rules in numbers: pd2course.js · water: pd2water.js · boats and crews: pd2boat.js, pd2row.js · rhythm bar: pd2bar.js · light, cards, screens, effects: Coder 3's toy kit.
// Tests: ?bot=2 all right in the green, ?bot=wrong, ?bot=1 every fourth wrong, ?bot=idle; &botms=2600 how long the bot thinks.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { MOODS } from '../mood.js?v=4';
import { WORLDS, toyWorld, applyToy, toyMaterial, roundBox, paint } from '../toy/toykit.js?v=3';
import { makeFastAsk } from '../toy/toyask.js?v=3';
import { makeToyFx } from '../toy/toyfx.js?v=3';
import { makeScreens } from '../toy/toyui.js?v=1';
import * as C from './pd2course.js?v=1';
import { makeWater } from './pd2water.js?v=1';
import { makeFleet, SEAT } from './pd2boat.js?v=1';
import { makeRower, MIXAMO, PULL } from './pd2row.js?v=1';
import { makeBar } from './pd2bar.js?v=1';

const QS = new URLSearchParams(location.search), MOB = LOW ? '-m' : '', FOX_K = 1.9;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, ORD = ['st', 'nd', 'rd', 'th'];
const { L, QN, T_ANS, MARKS } = C;

// the fjord's light: a clear morning, the sun low on his left, warm on the snow, turquoise below
WORLDS.fjord = { ground: 0x86b86a, second: 0x5f9e5e, structure: 0x8a5a3a, accent: 0xff6b5e, sky: 0x8fd0f5, shadow: 0x4a62c4, sun: [0xffdca6, 34], skies: [0x2c7fd8, 0x86ccf4, 0xffeed8], cloud: 0xfffaf0, clouds: 0.75, soft: 0.95, lean: 0.24, air: 0.55, warm: 0.2, rim: 1.6, vig: 0.4, grade: [0.1, 0.0, 0.16, 0.1] };
{ const w = WORLDS.fjord; MOODS['toy-fjord'] = { ...MOODS['toy-wild'], top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunEl: Math.sin(w.sun[1] * Math.PI / 180), grade: { sat: 1, warm: 0, gold: 0, vig: w.vig, con: 0, blur: 0, glow: 0 } }; }

const S = { phase: 'menu', time: 0, clock: 0, pc: C.C0, inR: 0, streak: 0, ask: null, cam: {} };
export const _S = S;
let THREE = null, W = null, F = null, FA = null, FX = null, TW = null, UI = null, BAR = null;
const partySeed = () => { if (!/^(host|join)$/.test(QS.get('mp') || '')) return null; const k = `${QS.get('mps') || ''}|${QS.get('mpr') || 0}|${QS.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };

export default {
  id: 'paddling', blurb: '', bestShown: (s) => `${s.toFixed(1)} s`,
  look2: true, mood: 'toy-fjord', light: { sky: 'day', skyYaw: 0.3, sunDir: [0.78, 0.55, 0.34], sun: 0xfff1cf, sunI: 2.4, hemiSky: 0xbfe3ff, hemiGround: 0x8a78c8, hemi: 1.0, rim: 0xffedc7, rimI: 0.4, exposure: 1.0, fog: [70, 420], fogColor: 0xffeed8, env: 0.4, flakes: 0, flakeA: 0 },
  async build(E, prog) {
    THREE = E.THREE; document.body.classList.add('pd2'); if (!document.getElementById('pd2Css')) { const st = document.createElement('style'); st.id = 'pd2Css'; st.textContent = CSS; document.head.appendChild(st); }
    E.scene.traverse((x) => { if (x.isDirectionalLight && x.castShadow) E.sun = x; });
    prog(10, 'Melting the ice…'); TW = toyWorld(E, 'fjord', { fog: [70, 420], ahead: new THREE.Vector3(0, 0, 1) }); W = makeWater(E, C, { low: LOW }); E.groundAt = null; E.drawDist = 900;
    prog(30, 'Painting the dragons…'); const party = /[?&]party=1/.test(location.search) && window.parent !== window, teams = ['fox', 'bear', party ? 'friend' : 'hare', 'rob']; F = makeFleet(E, C, W, { teams, low: LOW }); S.boats = F.boats; S.me = F.boats[0]; S.friend = party ? F.boats[2] : null;
    const GL = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); await this.fox(E, GL); prog(55, 'Growing the pines…'); grey(E);
    FA = makeFastAsk(E, { total: QN, burst: 'drops', gap: 0 }); if (FA.warmFx) FA.warmFx(); BAR = makeBar(); FX = makeToyFx(E, { low: LOW }); FX.warm(); UI = S.ui = makeScreens(E, { game: 'paddling' });
    this.reset(E); window.PD2 = { S, C, W, F, FA, FX, TW, UI }; prog(98, 'Ready to paddle!');
  },
  // Foxino: his shipped body with the orange life jacket (from the jet ski, as on the poster), no goggles, no jet ski
  async fox(E, GL) {
    const g = (await GL.loadAsync(`models/jetski/foxino-jetski${MOB}.glb`)), root = g.scene, clip = g.animations.find((a) => a.name === 'idle_float') || g.animations[0], mx = new THREE.AnimationMixer(root); mx.clipAction(clip).play(); mx.update(0.001); mx.stopAllAction && 0;
    const pose = {}; root.traverse((b) => { if (b.isBone) pose[b.name] = b.quaternion.clone(); }); mx.stopAllAction(); root.traverse((b) => { if (b.isBone && /Hand(Thumb|Index|Middle|Ring|Pinky)/.test(b.name) && pose[b.name]) b.quaternion.copy(pose[b.name]); });   // (his fingers stay closed as round the handlebar, now round the shaft)
    for (const n of ['JetSki', 'SK_Foxino_Goggles']) { const o = root.getObjectByName(n); if (o) o.parent.remove(o); } applyToy(root, { kick: 0.9 }); root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
    const h = root.getObjectByName('mixamorig:Hips') || root.getObjectByName('mixamorigHips'), G = new THREE.Group(); G.add(root); root.updateMatrixWorld(true); const p = new THREE.Vector3().setFromMatrixPosition(h.matrixWorld); root.position.sub(p).add(new THREE.Vector3(0, 0.1, 0)); G.scale.setScalar(FOX_K); G.position.set(0, SEAT.back.y, SEAT.back.z);
    S.me.body.add(G); const R = makeRower(THREE, G, MIXAMO, { size: 1.12 }); R.sit(); S.fox = S.me.hero = { g: G, R, side: -1, off: 0, look: 0 };
  },
  reset(E) {
    if (FA) FA.reset(); if (FX) FX.clear(); Object.assign(S, { phase: 'menu', time: 0, clock: 0, pc: C.C0, inR: 0, streak: 0, ask: null, cam: {}, slow: 1 });
    S.boats.forEach((b, i) => Object.assign(b, { s: -SEAT.bow - 0.6, d: C.LANES[i], v: 0, c: 0.6, ph: i * 0.13, fin: false, finT: 0, cheer: 0, power: 1, rock: 0, sprint: 1, lean: 0, y: 0, pitch: 0, roll: 0 })); E.slow = 1; W.ring(0, 0, 0, 0); F.update(0.2, 0); this.camera(E, 0, true); E.snapCam();
  },
  menu() { S.phase = 'menu'; },
  async run(E) {
    this.reset(E); S.phase = 'start'; E.snapCam(); for (const n of ['3', '2', '1']) { E.banner(n, '', 700); await E.wait(0.8); }
    E.banner('GO!', 'TAP THE RIGHT WORD WHEN THE FISH IS IN THE GREEN!', 1300); S.phase = 'race'; const seed = partySeed();
    for (let i = 0; i < QN; i++) { await E.until(() => S.me.s + SEAT.bow >= MARKS[i]); const r = await this.ask(E, i, seed); if (!r.cancelled) this.rhythm(E, r); }
    await E.until(() => S.me.fin); S.phase = 'done'; const order = this.order(), pl = order.indexOf(S.me) + 1; E.banner(`${pl}${ORD[pl - 1].toUpperCase()}!`, `${E.fmtTime(S.me.finT)} s`, 2000); if (pl === 1) try { E.sfx.cheer && E.sfx.cheer(); } catch (e) { /* no sound */ }
    await E.wait(2.6); const total = Math.round(S.me.finT * 10) / 10; UI.result({ place: pl, of: S.boats.length, time: S.me.finT }); E.medalFor = () => [0, 3, 2, 1, 0][pl] || 0;
    E.finish({ score: total, shown: total.toFixed(1), unit: 'seconds', better: 'low', line: `${pl}${ORD[pl - 1]} of ${S.boats.length} boats · ${S.inR} of ${QN} in rhythm` });
  },
  // one question: six real seconds; the world runs at half speed while he reads (as before)
  async ask(E, i, seed) {
    const R = Math.random; if (seed != null) { let a = (seed + i * 7919) >>> 0; Math.random = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }   // (two players: the same question on both phones)
    const q = S.ask = { t: 0, i }; let p; try { p = FA.ask({ how: 'tap', tag: `STROKE ${i + 1} / ${QN}`, timeout: T_ANS }); } finally { Math.random = R; } BAR.show(); E.slow = 0.5;
    const r = await p; S.ask = null; E.slow = 1; r.u = cl(r.secs / T_ANS, 0, 1); r.zone = r.timedOut ? 'timeout' : C.zoneOf(r.u); BAR.stop(r.ok && r.zone === 'green'); return r;
  },
  // an answer → how well the crew paddles together = the boat's speed (all numbers as before)
  rhythm(E, r) {
    const z = r.ok ? r.zone : r.timedOut ? 'timeout' : 'wrong', b = S.me; S.pc = cl(S.pc + C.GAIN[z], 0.1, 1); b.v = Math.max(0.9, b.v + C.K * C.KICK[z]); const at = new THREE.Vector3(b.x, 1.9, b.z);
    if (z === 'green') { S.streak++; S.inR++; E.pop('IN RHYTHM!', at, 'perfect', S.streak > 1 ? `${S.streak} in a row` : ''); } else { S.streak = 0; E.pop({ yelE: 'TOO FAST!', yelL: 'TOO LATE!', redE: 'WAY TOO FAST!', redL: 'WAY TOO LATE!', timeout: 'TOO SLOW!', wrong: 'OUT OF TIME!' }[z], at, /yel/.test(z) ? 'good' : 'bad', /yel/.test(z) ? 'aim for the green' : ''); if (!/yel/.test(z)) { b.rock = z === 'wrong' ? 1 : 0.6; E.shake(0.3); } }
    S.log = S.log || []; S.log.push({ i: S.log.length, z, s: +b.s.toFixed(1), c: +S.pc.toFixed(2), t: +S.time.toFixed(1) });
  },
  order() { const eta = (b) => (b.fin ? b.finT : S.time + (L - b.s - SEAT.bow) / Math.max(1, b.v)); S.boats.forEach((b) => { b.eta = eta(b); }); return [...S.boats].sort((a, b) => a.eta - b.eta); },
  update(E, dt, rdt) {
    const racing = S.phase === 'race' || S.phase === 'done'; if (racing) S.time += dt; S.clock += dt;
    for (const b of S.boats) {
      const u = cl((b.s + SEAT.bow) / L, 0, 1); if (b === S.me) b.c += (S.pc - b.c) * ease(3, dt); else if (b === S.friend && E.friend && E.friend.c != null) b.c = E.friend.c; else b.c = C.RIVALS[b.team === 'friend' ? 'hare' : b.team](u);
      const want = !racing ? 0 : b.fin ? 1.2 : C.speedOf(b.c); b.v += (want - b.v) * ease(b.fin ? 0.5 : 1.1, dt); b.s += b.v * dt; b.cheer += ((b.fin ? 1 : 0) - b.cheer) * ease(3, dt);
      if (racing && !b.fin && b.s + SEAT.bow >= L) { b.fin = true; b.finT = S.time; }
    }
    F.update(dt, S.clock); if (S.ask) { S.ask.t += rdt; const beat = Math.sin(S.me.ph * Math.PI * 4); BAR.set(cl(S.ask.t / T_ANS, 0, 1), beat); }
    FA.update(rdt); FX.update(dt); TW.update(dt); this.camera(E, rdt); W.update(dt, E.camera); this.hud(E);
  },
  hud(E) {
    const riding = S.phase === 'race', b = S.me, p = cl((b.s + SEAT.bow) / L, 0, 1); E.hud(E.fmtTime(S.phase === 'done' ? b.finT : S.time), 'PADDLING'); E.progress(p);
    UI.ride(riding ? { place: this.order().indexOf(b) + 1, of: S.boats.length, pts: E.fmtTime(S.time), streak: E.combo, p, others: S.boats.filter((x) => x !== b).map((x) => ({ p: cl((x.s + SEAT.bow) / L, 0, 1), c: `#${x.T.hull.toString(16).padStart(6, '0')}` })), marks: MARKS.map((m) => m / L), kmh: Math.round(b.v * 3.6) } : null);
    if (riding) E.send({ p, v: E.fmtTime(S.time), c: S.pc });
  },
  camera(E, rdt, snap) {
    const b = S.me, pt = innerWidth < innerHeight, V = (x, y, z) => new THREE.Vector3(x, y, z), f = Math.sin(b.a), h = Math.cos(b.a), P = V(b.x, b.y, b.z), W1 = (x, y, z) => V(b.x + h * x + f * z, y, b.z - f * x + h * z);   // (W1: a place in the boat's metres: x left, z ahead)
    const T = window.PDCAM; if (T) { E.cam(W1(...T[0]), W1(...T[1]), 60, T[2] || 50); E.focusAt = P; E.focus = E.camera.position.distanceTo(P); return; }   // (tests)
    if (S.phase === 'menu') { E.cam(W1(pt ? -4.6 : -5.4, 1.7, pt ? 11 : 10), W1(pt ? 0.8 : 2.4, 1.3, 1), 3, pt ? 62 : 58); }
    else { const y = b.y * 0.6; E.cam(pt ? W1(0, 2.75 + y, -6.6) : W1(0, 2.5 + y, -6.9), pt ? W1(0, 0.95 + y, 3) : W1(0, 1.15 + y, 3), snap ? 60 : 9, pt ? 72 : 66); }
    E.focusAt = P; E.focus = E.camera.position.distanceTo(P); void rdt;
  },
};

// ---- the fjord in grey boxes: banks, slopes, pines, the glacier, waterfalls, ropes with floats, the gates. Blender D's models take its place one by one
function grey(E) {
  const G = new THREE.Group(), O = {}, mat = (k, o) => toyMaterial(k, o), V = []; G.name = 'grey'; const hsh = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  const slope = (sd) => { const P = [], K = [], I = [], c = new THREE.Color(), prof = [[-3, -1.4], [0, 0], [1.2, 0.5], [5, 1.3], [13, 5], [26, 16], [44, 34], [70, 52]], n = prof.length; let r = 0; for (let s = -80; s <= 640; s += 8, r++) { const w = sd > 0 ? C.shoreL(s) : C.shoreR(s); prof.forEach(([a, y], i) => { const j = i > 2 ? (hsh(s, i * sd) - 0.5) : 0, q = C.at(s, sd * (w + a + j * a * 0.3), O); P.push(q.x, y * (1 + j * 0.5), q.z); c.set(i < 2 ? 0x8d8a92 : i < 4 ? 0x8fbf62 : i < 6 ? 0x5f9e5e : 0x7f86a8); K.push(c.r, c.g, c.b); }); if (r) for (let i = 0; i < n - 1; i++) { const a = (r - 1) * n + i, b = a + n; if (sd > 0) I.push(a, b, a + 1, a + 1, b, b + 1); else I.push(a, a + 1, b, a + 1, b + 1, b); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat('plastic', { vertexColors: true, side: THREE.DoubleSide, cap: 0.03 })); G.add(m); };
  slope(1); slope(-1);
  const cone = paint(new THREE.ConeGeometry(1.5, 5.4, 7).translate(0, 3.2, 0), 0x2f8f50), L2 = []; for (let i = 0; i < 520; i++) { const s = -60 + 640 * hsh(i, 1), sd = hsh(i, 2) > 0.5 ? 1 : -1, a = 4 + 32 * hsh(i, 3) ** 1.5; if (sd < 0 && s > 250 && s < 322) continue; const w = sd > 0 ? C.shoreL(s) : C.shoreR(s), q = C.at(s, sd * (w + a), {}), y = a < 5 ? 1.2 : a < 13 ? 1.3 + (a - 5) * 0.46 : a < 26 ? 5 + (a - 13) * 0.85 : 16 + (a - 26); L2.push([q.x, y - 0.4, q.z, 0.8 + 0.7 * hsh(i, 4)]); }
  const im = new THREE.InstancedMesh(cone, mat('plastic', { vertexColors: true, cap: 0.05 }), L2.length), m = new THREE.Matrix4(); L2.forEach(([x, y, z, k], i) => im.setMatrixAt(i, m.makeScale(k, k, k).setPosition(x, y, z))); im.frustumCulled = false; G.add(im);
  const box = (w, h, d, c, s, dd, y, ry = 0, k = 'plastic') => { const q = C.at(s, dd, {}), o = new THREE.Mesh(paint(roundBox(w, h, d, Math.min(w, h, d) * 0.12), c), mat(k, { vertexColors: true })); o.position.set(q.x, y, q.z); o.rotation.y = q.a + ry; G.add(o); return o; };
  for (let i = 0; i < 9; i++) box(8, 13 + 6 * hsh(i, 7), 8, i % 2 ? 0xbfe9ff : 0xd9f4ff, 258 + i * 7, -(C.shoreR(258 + i * 7) + 1 + 2 * hsh(i, 8)), -1, 0.2 * i);   // (the glacier's front)
  for (const [s, sd] of [[96, 1], [132, -1], [236, 1], [372, 1]]) box(4, 26, 1.2, 0xeafcff, s, sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + 9), -1);
  for (const s of [0, L]) { for (const x of [-13, 13]) box(1.3, 9, 1.3, 0x7a3fe0, s, x, -1); box(27.4, 1.6, 0.8, s ? 0xffc22e : 0xff6b5e, s, 0, 7.4); }
  const rope = [[-14, 134], [402, L]], fl = []; for (const [a, z] of rope) for (const x of [-8.4, -4.2, 0, 4.2, 8.4]) for (let s = a; s <= z; s += 2.2) { const q = C.at(s, x, {}); fl.push([q.x, q.z, Math.round(s / 2.2) % 5 === 0 ? 1 : 0, s]); }
  const fg = new THREE.SphereGeometry(0.15, 8, 6), fm = new THREE.InstancedMesh(fg, mat('shiny', {}), fl.length), cc = new THREE.Color(); fl.forEach(([x, z, k], i) => { const r = k ? 1.5 : 1; fm.setMatrixAt(i, m.makeScale(r, r, r).setPosition(x, 0.04, z)); fm.setColorAt(i, cc.set(k ? 0xffc22e : i % 2 ? 0xff5f57 : 0xffffff)); }); fm.frustumCulled = false; G.add(fm);
  for (let i = 0; i < 16; i++) { const a = -0.9 + 1.8 * i / 15, r = 520; const o = new THREE.Mesh(paint(new THREE.ConeGeometry(90 + 40 * hsh(i, 1), 150 + 90 * hsh(i, 2), 7), 0x9fb6e0), mat('plastic', { vertexColors: true, cap: 0.02 })); o.position.set(Math.sin(a) * r, 20, 240 + Math.cos(a) * r * 0.9); G.add(o); }
  E.scene.add(G); S.grey = G; void V; return G;
}

const CSS = `
body.pd2 #startSub { display: none; }
`;
void PULL;
