// DARTS, the show hall at night (23 Dec 2026, C5; Michal: "Redo all the games in foxino sports in this style", "the answers are on the board"). The rules are those of darts.js, which
// stays as it is behind ?darts=old: a line left and right, tap; a line up and down, tap; a soft dart flies there. 12 questions, bull 50 / inner 25 / outer 10, up to +20 for a row.
// The words are NOT on the board (Michal, 23 Dec 2026: "make it that the possible answers are outside of the board circle so you dont think its where you shoot"): they are the kit's three
// cards under the question, pink triangle, gold circle, blue square; on the board hang only the rings in the same colour with the same sign. A tap on a card makes its ring jump.
// New: one board for all four, it fills the phone; the lens flies with the dart; three in a row = the hall goes wild; a last dart in the dark; Rob, Bruno and Holly throw in their own way.
//   dt2hall.js  Blender H: hall, board, answers, darts, lamps, crowd        dt2snd.js  the sounds        ../toy/  Coder 3: question panel, screens, podium, effects
// Two players: the same messages as darts.js ('dq' the host's question, 'dt' a dart, the live lines), so both phones see the same board.
// Tests: ?bot=1 (every 4th wrong) | wrong | right | pat&pat=rwrm (m = beside every word) | idle;  ?nq=3;  ?at=5 begins with question 5;  ?shot=aim|fly|walk… holds a lens;  ?podium=0
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { MOODS } from '../mood.js?v=4';
import * as PK from '../podium-kit.js?v=4';
import * as TK from '../toy/toykit.js?v=4';
import { makeToyFx } from '../toy/toyfx.js?v=5';
import { makeFastAsk } from '../toy/toyask.js?v=3';
import { makeScreens } from '../toy/toyui.js?v=2';
import { makePodium } from '../toy/toypodium.js?v=3';
import { hallLight, makeHall, HALL_SUN } from './dt2hall.js?v=2';
import { makeSound } from './dt2snd.js?v=1';
import { makeLife } from '../toy/toylife.js?v=1';

hallLight(TK.WORLDS, MOODS);   // (before the engine makes its light)
const QS = new URLSearchParams(location.search), BOT = QS.get('bot'), PAT = (QS.get('pat') || '').toLowerCase(), NQ = Math.max(1, Math.min(15, +QS.get('nq') || 12)), AT = Math.max(1, +QS.get('at') || 1), HOLD = QS.get('shot');
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const gauss = () => { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };

// ---------- the measures (metres). The board: middle 0, 1.52, 0, its front looks to +z; the throw line z 2.37
const BY = 1.52, BR = 0.63, BOUT = 0.755, FEET = 2.47, SWEEP = 0.74, TS = 1.12, R_BULL = 0.091 * TS, R_IN = 0.1365 * TS, R_OUT = 0.196 * TS, ZT = 0.034;   // (an answer: the rings of darts.js, TS times as big since no word hangs under them)
const PTS = { bull: 50, inner: 25, outer: 10 }, STREAK = 5, STREAK_MAX = 20, SWEEP_T0 = 1.6, SWEEP_T1 = 0.95, LOCK_AFTER = 10;
const LAYOUTS = [[[-0.335, -0.215], [0, 0.32], [0.335, -0.215]], [[-0.335, 0.15], [0, -0.37], [0.335, 0.15]], [[-0.345, -0.03], [0.205, 0.285], [0.205, -0.36]]];   // (three places that never touch, their signs neither; mirrored and moved a little)
const DIR = { foxino: [-0.72, 0.63, 0.27], rob: [-0.70, 0.72, -0.01], bear: [-0.56, 0.82, -0.08], hare: [-0.64, 0.48, 0.61] }, T_THROW = 0.75, REL = 0.45, GRIP = 0.16, HS = 1.65;   // (how the dart points in each hand; the throw lets go at 0.45 s; the tip this far before his wrist)
const WHO = { rob: { rob: true, name: 'Rob', h: 1.16, p: 0.78, sd: 0.06, color: '#ff5648', dart: 'rob', head: 'rob' }, bruno: { file: 'models/dt2/bear', name: 'Bruno', ck: 'bear', h: 1.28, p: 0.7, sd: 0.07, color: '#2fbf6a', dart: 'bruno', head: 'bear' }, holly: { file: 'models/dt2/hare', name: 'Holly', ck: 'hare', h: 1.22, p: 0.84, sd: 0.05, color: '#8f6dff', dart: 'holly', head: 'hare' },
  me: { file: 'models/climb/climb-foxino', v: 12, name: 'Foxino', ck: 'foxino', h: 1.15, color: '#ff7d22', dart: 'foxino', head: 'foxino', me: true }, friend: { file: 'models/climb/climb-foxino-friend', v: 12, name: 'Friend', ck: 'foxino', h: 1.15, color: '#19c9be', dart: 'friend', head: 'foxino', friend: true } };
const LANE = { me: 1, rob: 0, bruno: 2, friend: 2, holly: 3 };   // (the numbers darts.js uses between two phones)

const S = { phase: 'menu', qi: 0, q: null, lay: null, perm: null, players: [], me: null, friend: null, shot: 'menu', st: 0, x0: -0.32, V: null, dq: new Map(), dt: new Map(), mp: false, tapQ: false, log: [] };
export const _S = S;
let THREE = null, H = null, FA = null, FX = null, UI = null, SND = null, POD = null, TW = null, BL = null, T = [], LN = null, a1, a2, a3, q1, q2;

// ---------- the players ----------
const GLB = new Map(); function load(p) { if (!GLB.has(p)) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); GLB.set(p, L.loadAsync(p)); } return GLB.get(p); }
// a clip straight onto the bones, every frame (an AnimationMixer skips a bone whose value did not change, and poseMixamo has put them all to rest)
const bind = (sc, clip) => clip && { T: clip.duration, L: clip.tracks.map((tr) => { const i = tr.name.lastIndexOf('.'), o = sc.getObjectByName(tr.name.slice(0, i)), k = tr.name.slice(i + 1); return o && (k === 'quaternion' || k === 'position') ? { v: o[k], it: tr.createInterpolant() } : null; }).filter(Boolean) };
const lay = (B, t) => { for (const b of B.L) b.v.fromArray(b.it.evaluate(t)); };
async function makePlayer(E, key, name) {
  const D = WHO[key]; if (D.rob) return makeRob(E, key, name); const g = await load(`${D.file}${LOW ? '-m' : ''}.glb?v=${D.v || 1}`), cg = await load(`models/darts/darts-throw-clips-${D.ck}.glb?v=1`), sc = PK.cloneSkinned(g.scene);
  sc.traverse((o) => { if (/IceAxe|Crampon/i.test(o.name) || (o.material && /IceAxe|Crampon/i.test(o.material.name || ''))) o.visible = false; }); const C = PK.rigMixamo(sc, D.h), root = new THREE.Group(); root.add(C.g); E.scene.add(root);
  TK.applyToy(sc, { cast: D.me || D.friend ? undefined : false, kick: D.me || D.friend ? 0.12 : 0.3 }); const off = []; sc.traverse((o) => { if (!o.isMesh) return; const gear = !o.visible; o.castShadow = !!(D.me || D.friend) && !gear; if (!o.castShadow) o.userData.noCast = true; if (gear) off.push(o); }); for (const o of off) o.removeFromParent();   // (no axes and spikes in a hall)
  const clip = (G, n) => bind(sc, G.animations.find((a) => a.name === n)), P = { key, D, me: !!D.me, friend: !!D.friend, ai: D.p ? { p: D.p, sd: D.sd } : null, name: name || D.name, C, sc, root, score: 0, streak: 0, last: null, darts: [], fly: null, act: 'stand', at: 0, was: null, bw: 1, clips: { aim: clip(cg, 'dart_aim'), throw: clip(cg, 'dart_throw'), walk: clip(g, 'summit_walk'), cheer: clip(g, 'cheer_summit') } };
  P.bones = Object.values(C.bones); P.from = P.bones.map(() => new THREE.Quaternion()); P.hip = C.bones.Hips; P.hip0 = new THREE.Vector3(); P.hand = H.dart(D.dart); P.hand.visible = false; if (D.me) P.hand.scale.setScalar(HS); P.dir = new THREE.Vector3(...DIR[D.ck]).normalize(); C.ph = LANE[key] * 1.7; soles(P); wake(P); return P;
}
// Rob the Robot (Blender C's model of the penalties: 30 bones of his own, screen face, clips idle / wave / win / sad); his throwing arm is worked out here
async function makeRob(E, key, name) {
  const D = WHO[key], g = await load('/sports/models/rob2/rob.glb?v=3'), sc = g.scene, root = new THREE.Group(), G = new THREE.Group(), by = {}, bones = []; sc.scale.setScalar(D.h / 1.7); G.add(sc); root.add(G); E.scene.add(root); TK.applyToy(sc, { cast: false, kick: 0.35 });
  sc.traverse((o) => { by[o.name] ||= o; if (o.isBone) bones.push(o); if (o.isMesh) o.frustumCulled = false; }); const part = (n) => by[n] || null, lod = [['Body', 'Screen', 'Hatch', 'Heart'], ['Body_LOD1', 'Screen_LOD1', 'Hatch_LOD1', 'Heart_LOD1'], ['Body_LOD2', 'Screen_LOD2', 'Hatch_LOD2', 'Heart_LOD2']].map((L) => L.map(part).filter(Boolean)), faces = Object.keys(by).filter((n) => /^Face_/.test(n));
  const P = { key, D, me: false, friend: false, ai: { p: D.p, sd: D.sd }, name: name || D.name, C: { g: G, bones: { RightHand: by.HandR }, ph: 0.6 }, sc, root, score: 0, streak: 0, last: null, darts: [], fly: null, act: 'stand', at: 0, was: null, bw: 1, clips: {}, by, rest: bones.map((b) => [b, b.quaternion.clone(), b.position.clone()]) }; for (const a of g.animations) P.clips[a.name] = bind(sc, a);
  P.bones = bones; P.from = bones.map(() => new THREE.Quaternion()); P.hip = by.Hips; P.hip0 = new THREE.Vector3(); P.hand = H.dart(D.dart); P.hand.visible = false; P.lod = (n) => lod.forEach((L, i) => L.forEach((o) => { o.visible = i === n; })); P.lod(LOW ? 2 : 1); P.mood = (f) => { for (const n of faces) by[n].visible = n === 'Face_' + f; }; P.mood('happy'); wake(P); return P;
}
// what makes him alive (toylife.js) on top of every pose; the bones it does not know (fingers, toes) are blended here
function wake(P) { const k = P.key; P.life = makeLife(P.sc, { seed: LANE[k] * 3 + 2, stand: true, mass: { bruno: 1.6, rob: 1.25, holly: 0.8 }[k] || 1 }); const has = new Set(Object.values(P.life.bones || {})); P.loose = P.bones.map((b, i) => (has.has(b) ? -1 : i)).filter((i) => i >= 0); P.k = { cross: 0, talk: 0, rock: 0, ra: 0, lean: 0, br: 1, nod: 0, tip: 0, clap: 0, lid: 0 }; P.eyes = new THREE.Vector3(); P.want = ''; }
// how his feet stand at rest: the turn of foot and toes, and where the ball of the foot lies from the ankle (metres, in his own frame: y up, z to the front)
function soles(P) { P.root.updateMatrixWorld(true); const g = P.C.g.getWorldQuaternion(new THREE.Quaternion()).invert(), at = (n) => P.C.g.worldToLocal(P.C.bones[n].getWorldPosition(new THREE.Vector3())), tq = (n) => g.clone().multiply(P.C.bones[n].getWorldQuaternion(new THREE.Quaternion())); P.sole = ['Left', 'Right'].map((s) => { const a = at(s + 'Foot'), b = at(s + 'ToeBase'); return { foot: P.C.bones[s + 'Foot'], toe: P.C.bones[s + 'ToeBase'], x: a.x, h: a.y, by: b.y - a.y, bz: b.z - a.z, qf: tq(s + 'Foot'), qt: tq(s + 'ToeBase'), to: new THREE.Vector3(), key: s === 'Left' ? 'footL' : 'footR' }; }); }
const ARM = [[0, 0.10, 0.10, 0.40], [0.26, 0.13, 0.17, 0.26], [REL, 0.08, 0.17, 0.66], [T_THROW, 0.06, -0.06, 0.60]], ROBCLIP = { cheer: 'win', hop: 'win', yes: 'win', wave: 'wave', sad: 'sad' };   // (his clap is made in alive(): the winning dance is for winning)
const swing = (b, from, to) => { q1.setFromUnitVectors(from.normalize(), to.normalize()); b.parent.getWorldQuaternion(q2); b.quaternion.premultiply(q2.clone().invert().multiply(q1).multiply(q2)); b.updateMatrixWorld(true); };
function robPose(P, t) {
  for (const [b, q, p] of P.rest) { b.quaternion.copy(q); b.position.copy(p); } const A = P.act, K = P.clips[ROBCLIP[A] || 'idle']; if (K) lay(K, (A === 'sad' ? Math.min(P.at, K.T - 1e-3) : (P.at + P.C.ph) % K.T)); const thr = A === 'aim' || A === 'throw'; P.mood(thr ? 'focus' : A === 'sad' ? 'sad' : ROBCLIP[A] || A === 'clap' ? 'laugh' : (t + P.C.ph) % 3.1 < 0.13 ? 'blink' : 'happy'); if (!thr) return;
  const ct = A === 'throw' ? Math.min(P.ct ?? P.at, T_THROW) : 0.02 + 0.02 * Math.sin(t * 3); let i = 0; while (i < ARM.length - 2 && ct > ARM[i + 1][0]) i++; const a = ARM[i], b = ARM[i + 1], u = ease((ct - a[0]) / (b[0] - a[0])), S0 = P.by.ArmR, F0 = P.by.ForeR, W0 = P.by.HandR, sc = P.sc.scale.x, v = [0, 1, 2, 3, 4, 5].map(() => new THREE.Vector3());
  P.root.updateMatrixWorld(true); P.C.g.getWorldQuaternion(q2); const [s, f, w, to, el, n] = v; S0.getWorldPosition(s); F0.getWorldPosition(f); W0.getWorldPosition(w); const L1 = f.distanceTo(s), L2 = w.distanceTo(f); to.set(lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u)).multiplyScalar(sc).applyQuaternion(q2); let d = Math.min(to.length(), (L1 + L2) * 0.985); d = Math.max(d, Math.abs(L1 - L2) * 1.1); to.normalize(); const c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), h = L1 * Math.sqrt(Math.max(0, 1 - c * c)); n.set(-0.45, -1, 0.05).applyQuaternion(q2); n.addScaledVector(to, -n.dot(to)).normalize(); el.copy(s).addScaledVector(to, c * L1).addScaledVector(n, h);
  for (const [n, k] of [['FingersR', -1.15], ['TipsR', -1.2], ['ThumbR', -0.5]]) if (P.by[n]) P.by[n].quaternion.multiply(q1.setFromAxisAngle(v[0].clone().set(1, 0, 0), k * (ct > REL ? 0.35 : 1)));   // (a fist round the dart, open when it is gone)
  swing(S0, f.sub(s), el.clone().sub(s)); F0.getWorldPosition(f); W0.getWorldPosition(w); swing(F0, w.sub(f), s.clone().addScaledVector(to, d).sub(f));
}
// play('stand' | 'aim' | 'throw' | 'walk' | 'cheer' | 'hop' | 'clap' | 'wave' | 'sad' | 'yes'): what he does now, blended in over a fifth of a second
function play(P, act, fade = 0.2) { if (P.act === act && act !== 'throw') return; P.bones.forEach((b, i) => P.from[i].copy(b.quaternion)); if (P.hip) P.hip0.copy(P.hip.position); P.act = act; P.at = 0; P.bw = fade > 0 ? 0 : 1; P.fade = fade; if (P.life.ok) { if (fade > 0) P.life.ease(fade * 2.2); else P.life.cut(); P.life.to.footL = P.life.to.footR = null; } }
const turn = (P, k, x, y, z) => { const b = P.C.bones[k]; if (b) b.quaternion.multiply(q1.setFromEuler(new THREE.Euler(x, y, z))); };
function pose(P, dt, t, rdt = dt) {
  P.life.undo(); P.at += dt; const C = P.C, K = P.clips, A = P.act; C.g.position.set(0, 0, 0); C.y0 = 0; C.g.rotation.set(0, 0, 0);
  if (P.D.rob) robPose(P, t); else if (A === 'walk' && K.walk) stride(P, t); else if (A === 'aim' || A === 'throw' || (K[A] && (A === 'walk' || A === 'cheer'))) { const c = K[A]; PK.poseMixamo(C, 'stand', t); if (c) lay(c, A === 'throw' ? Math.min(P.ct ?? P.at, c.T - 1e-3) : P.at % c.T); }
  else if (A === 'hop' || A === 'cheer') PK.poseMixamo(C, 'cheer', t); else if (A === 'clap' || A === 'wave') PK.poseMixamo(C, A, t);
  else { PK.poseMixamo(C, 'stand', t); if (A === 'sad') { const k = ease(P.at / 0.3), n = Math.sin(P.at * 11) * Math.exp(-P.at * 1.6); turn(P, 'Spine', 0.24 * k, 0, 0); turn(P, 'Head', 0.42 * k, 0.55 * n, 0); }   // (his head goes down, he shakes it)
    if (A === 'yes') { const k = ease(P.at / 0.16); C.g.position.y = 0.09 * Math.abs(Math.sin(P.at * 9)) * Math.exp(-P.at * 2.2) * k; turn(P, 'Spine', -0.1 * k, 0, 0); lay2(P, k); } }
  if (P.bw < 1) { P.bw = Math.min(1, P.bw + dt / P.fade); const w = ease(P.bw), ok = P.life.ok, one = (i) => { const b = P.bones[i]; q1.copy(b.quaternion); b.quaternion.copy(P.from[i]).slerp(q1, w); }; if (ok) P.loose.forEach(one); else P.bones.forEach((b, i) => one(i)); if (P.hip && !ok) { a1.copy(P.hip.position); P.hip.position.lerpVectors(P.hip0, a1, w); } }
  if (P.style) P.style(P, dt); { const c = P.ct ?? P.at, w = A === 'throw' && P.key !== 'holly' ? 0.5 * ease((c - 0.38) / 0.16) * (1 - ease((c - 1.15) / 0.35)) : 0; P.k.tip = P.bw === 1 && !P.fade ? w : P.k.tip + cl(w - P.k.tip, -2.6 * rdt, 5 * rdt); tiptoe(P, P.k.tip); }
  alive(P, dt, rdt, t);
  if (P.hand.visible) { const b = C.bones.RightHand; P.root.updateMatrixWorld(true); b.getWorldPosition(P.hand.position); b.getWorldQuaternion(q2); if (P.D.rob) { P.hand.position.add(a2.set(0, -0.125, 0.075).multiplyScalar(P.sc.scale.x).applyQuaternion(q2)); a2.set(0, 0.06, 1).applyQuaternion(P.C.g.getWorldQuaternion(q2)).normalize(); } else a2.copy(P.dir).applyQuaternion(q2).normalize(); P.hand.quaternion.setFromUnitVectors(a3.set(0, 0, -1), a2); P.hand.position.addScaledVector(a2, GRIP * (P.me ? HS : 1)); }
}
// a fist: the right arm bent, up and down once
function lay2(P, k) { const C = P.C, b = C.bones.RightArm, f = C.bones.RightForeArm; if (!b || !f) return; const u = Math.sin(Math.min(1, P.at * 2.4) * Math.PI) * k; b.quaternion.multiply(q1.setFromEuler(new THREE.Euler(-0.9 * u, 0, 0))); f.quaternion.multiply(q1.setFromEuler(new THREE.Euler(-1.5 * u, 0, 0))); }
// ---------- alive (23 Dec 2026, Michal: "fix characters animations"): what each of them does on top of his pose ----------
// one arm bone points there (x to his left, y up, z to the front), k of it
function limb(P, n, x, y, z, k) { const b = P.C.bones[n], c = b && b.children[0]; if (!c || k < 0.004) return; c.updateWorldMatrix(true, false); a1.setFromMatrixPosition(b.matrixWorld); a2.setFromMatrixPosition(c.matrixWorld).sub(a1).normalize(); a3.set(x, y, z).normalize().applyQuaternion(P.C.g.getWorldQuaternion(q2)); q1.setFromUnitVectors(a2, a3); b.parent.getWorldQuaternion(q2); const w = q2.clone().invert().multiply(q1).multiply(q2).multiply(b.quaternion); b.quaternion.slerp(w, k); }
// a foot turned by a (radians, toes down) with its toes flat on the floor
function footTurn(P, s, a, flat) { P.C.g.getWorldQuaternion(q2); const g = q2.clone(), q = g.clone().multiply(q1.setFromAxisAngle(a1.set(1, 0, 0), a)).multiply(s.qf); s.foot.parent.updateWorldMatrix(true, false); s.foot.quaternion.copy(s.foot.parent.getWorldQuaternion(q2).invert().multiply(q)); const e = g.multiply(q1.setFromAxisAngle(a1.set(1, 0, 0), a * (1 - flat))).multiply(s.qt); s.toe.quaternion.copy(q.invert().multiply(e)); }
// The walk on to the stage. The clip was made for the summit and runs backwards in the hall (its lifted foot goes back), so it is laid the other way round, and the feet are planted: a foot on the floor
// stays where it is, heel first, over the ball, off. WALK: v metres a second, T seconds for two steps, d the part of it on the floor
const WALK = { v: 0.86, T: 0.62, d: 0.57, lift: 0.05, up: 0.3, down: 0.62 };
function stride(P, t) {
  const C = P.C, K = P.clips.walk, W = WALK, u0 = (P.at / W.T) % 1; PK.poseMixamo(C, 'wave', t); const n = ['RightArm', 'RightForeArm', 'RightHand'], keep = n.map((k) => C.bones[k].quaternion.clone()); PK.poseMixamo(C, 'stand', t); lay(K, ((0.51 - u0 + 1) % 1) * K.T); const wv = P.k.wave = ease((P.at - 0.45) / 0.3) * (1 - ease((P.at - 1.5) / 0.3)); n.forEach((k, i) => C.bones[k].quaternion.slerp(keep[i], wv));
  const A = W.v * W.d * W.T / 2, m = -W.v * (1 - W.d) * W.T; P.sole.forEach((s, i) => { const u = (u0 + i * 0.5) % 1; let z, y = 0, a = 0; if (u < W.d) { z = A - W.v * u * W.T; a = u < 0.09 ? -W.up * (1 - ease(u / 0.09)) : W.down * Math.pow(cl((u - 0.30) / (W.d - 0.30)), 1.6); } else { const w = (u - W.d) / (1 - W.d), w2 = w * w, w3 = w2 * w; z = -A * (2 * w3 - 3 * w2 + 1) + m * (w3 - 2 * w2 + w) + A * (3 * w2 - 2 * w3) + m * (w3 - w2); y = W.lift * Math.sin(Math.PI * w); a = lerp(W.down, -W.up, ease(w * 1.1)); }
    const px = a > 0 ? s.bz : -0.022, py = a > 0 ? s.by : -s.h, c = Math.cos(a), n1 = Math.sin(a); s.to.set(s.x * 0.8, s.h + y + py - (py * c - px * n1), z + px - (px * c + py * n1)); C.g.updateWorldMatrix(true, false); C.g.localToWorld(s.to); footTurn(P, s, a, a > 0 ? 1 : 0); P.life.to[s.key] = s.to; });
  const c = Math.cos(TAU * u0), n1 = Math.sin(TAU * u0), L = P.life; L.bend('hips', 2, -11 * c, 5 * n1); L.bend('spine', -3, 21 * c, -8 * n1); L.bend('head', 0, -6 * c, 2 * n1); L.bend('armL', 17 * c, 0, 0); L.bend('armR', -17 * c * (1 - wv), 0, 0); L.bend('foreL', 16 - 10 * c); L.bend('foreR', (16 + 10 * c) * (1 - wv)); L.move(0.05 * n1, -0.05 * Math.cos(2 * TAU * (u0 - 0.04)) - 0.02, 0);
}
const TAU = Math.PI * 2, bump = (t, a, b, c) => ease((t - a) / (b - a)) * (1 - ease((t - b) / (c - b)));   // (up from a to b, down again to c)
// the three who wait: two talk, one listens to them with his arms crossed; every dart is watched, a good one gets a clap; when it matters (the second line, the last dart) they are quiet
const MIND = { t: 0, T: 1.5, a: null, b: null, kind: 'board' };
function minds(rdt) {
  const M = MIND, O = S.players.filter((P) => !P.me && P !== S.guest); for (const P of S.players) P.eyes.copy(P.root.position).setY(P.root.position.y + P.C.g.position.y + P.D.h * 0.78);
  M.dart = null; for (const P of S.players) if (P.fly && !P.fly.in) M.dart = P.fly.d.position; const tense = S.phase === 'aim' && (S.sweep === 'y' || S.qi === NQ - 1) || S.phase === 'throw' || S.phase === 'last';
  M.t += rdt; if (M.t > M.T || (M.a && !O.includes(M.a)) || (M.b && !O.includes(M.b))) { M.t = 0; M.T = 1.8 + 1.6 * Math.random(); const r = Math.random(); M.a = M.b = null; M.kind = r < 0.62 && O.length > 1 ? 'talk' : r < 0.82 ? 'me' : 'board'; if (M.kind === 'talk') { M.a = O[Math.floor(Math.random() * O.length)]; let d = 1e9; for (const P of O) if (P !== M.a) { const e = P.root.position.distanceTo(M.a.root.position) * (0.8 + 0.5 * Math.random()); if (e < d) { d = e; M.b = P; } } } }
  for (const P of O) { P.want = tense || P.act !== 'stand' ? 'watch' : P === M.a ? 'talk' : P === M.b ? 'hear' : 'watch'; P.crossT = (P.crossT ?? Math.random() * 3) - rdt; if (P.crossT < 0) { P.crossed = !P.crossed; P.crossT = 3 + 3.5 * Math.random(); } if (P.clapAt) { P.clapAt -= rdt; if (P.clapAt <= 0) { P.clapAt = 0; if (P.act === 'stand') { play(P, 'clap', 0.18); P.clapping = 1.1 + 0.5 * Math.random(); } } } if (P.clapping) { P.clapping -= rdt; if (P.clapping <= 0) { P.clapping = 0; if (P.act === 'clap' && S.phase !== 'podium') play(P, 'stand', 0.2); } } }
}
const GL = [];   // (the rings he looks over before he aims)
function alive(P, dt, rdt, t) {
  const L = P.life, A = P.act, C = P.C, K = P.k; if (!L.ok) return; if (!P.root.visible) { L.cut(); return; }
  let hold = 1, look = null, lookK = 1, breath = 1, sway = 1; const to = (k, v, w) => { K[k] += (v - K[k]) * (1 - Math.exp(-w * rdt)); return K[k]; }, cam = S.cam.position, on = !!S.guest && P === S.guest, c = P.ct ?? P.at, thr = A === 'throw';
  if (POD.on) { look = cam; lookK = 0.5; hold = 0.5; }
  else if (A === 'walk') { hold = 0.2; sway = 0; const s = P.at; look = s < 0.45 ? S.p1.set(4, 1.7, P.root.position.z - 3.2) : s < 1.0 ? cam : s < 1.6 ? S.p1.set(-4, 1.8, P.root.position.z - 3) : S.shot === 'walk2' ? (s < 2.3 ? S.p1.set(3.4, 1.9, P.root.position.z - 3) : S.p1.set(0, BY, 0)) : cam; lookK = 0.8; }
  else if (thr) { hold = 0; look = P.fly ? P.fly.d.position : P.aim ? S.p1.set(P.aim.x, BY + P.aim.y, 0.1) : null;   // (the elbow stays: back with the forearm, a whip, the wrist after it; his weight goes over the front foot and up on his toes, and he watches the dart)
    const w = bump(c, 0, 0.2, 0.38), f = ease((c - 0.36) / 0.13), e = f * (1 - ease((c - 0.95) / 0.5)), sn = bump(c, 0.38, 0.47, 0.72); if (!P.D.rob) { L.bend('foreR', 20 * w - 8 * sn); L.bend('handR', -16 * w + 26 * sn, 0, 0); } L.bend('armR', -7 * e, 0, 0); L.bend('spine', -7 * w + 11 * e, 5 * w - 9 * e, 0); L.bend('armL', 14 * w - 24 * e, 0, 10 * e); L.move(0, 0, -0.05 * w + 0.12 * e); }
  else if (A === 'aim') { hold = 0.62; const x = S.sweep === 'x', y = S.sweep === 'y', v = (x || y) && S.phT > 0 ? Math.sin(cl(S.v / SWEEP, -1, 1) * 1.571) : 0, quiet = !x && !y;   // (his forearm rocks with the line, from the elbow; at the second line he holds his breath)
    const r = to('rock', quiet ? Math.sin(t * 2.6) * 0.45 : v, 22), a = to('ra', x ? 13 : y ? 7.5 : 9, 5), s = to('lean', 1, 3); L.bend('foreR', a * r); L.bend('handR', -a * 0.55 * r, 0, 0); L.bend('armR', -a * 0.12 * r, 0, 0); L.bend('spine', 3 * s, (x ? -4 * (S.v || 0) / SWEEP : 0) - 2, 0); L.move(0, -0.03 * s, 0.075 * s); breath = to('br', y && S.phT < 2.6 ? 0.08 : x ? 1.7 : 1.3, 6); sway = 0.55;
    const n = to('nod', 0, 9); if (S.sweep !== P.sw) { if (P.sw === 'x' && y) K.nod = 1; P.sw = S.sweep; } L.bend('head', 7 * n, 0, 0); L.bend('shR', 0, 0, -7 * n); L.bend('shL', 0, 0, 5 * n);
    look = quiet ? S.p1.set(0, BY, 0) : x && S.phT < 0.35 && S.lay ? ringsAt() : x ? S.p1.set(S.v, BY - 0.05, 0.1) : S.p1.set(S.lockX, BY + S.v, 0.1); lookK = 0.9; }
  else if (P.me) { hold = A === 'stand' ? 1 : A === 'cheer' ? 0.25 : 0.4; look = S.shot === 'menu' || A === 'cheer' ? cam : MIND.dart || (S.last3 ||= S.p2.set(0, BY, 0.1)); if (A === 'sad') lookK = 0.25; if (A === 'yes') lookK = 0.7; }
  else { const w = P.want, M = MIND; hold = A === 'stand' ? 1 : 0.4; const tk = to('talk', A === 'stand' && w === 'talk' ? 1 : 0, 3.6), cr = to('cross', A === 'stand' && w !== 'talk' && P.crossed && !P.D.rob ? 1 : 0, 3.4), s1 = Math.sin(t * 5.1 + C.ph), s2 = Math.sin(t * 3.3 + C.ph * 2);
    if (tk > 0.01) { L.bend('head', 5 * s1 * tk, 0, 5 * s2 * tk); if (P.D.rob) { L.bend('armR', (-26 - 9 * s2) * tk, 0, 0); L.bend('foreR', (52 + 20 * s1) * tk); L.bend('foreL', (24 + 12 * s2) * tk); } else { limb(P, 'RightArm', -0.36, -0.86, 0.36, tk); limb(P, 'RightForeArm', -0.35 + 0.4 * s1, 0.35 + 0.35 * s2, 0.85, tk); limb(P, 'LeftArm', 0.3, -0.92, 0.2, tk); limb(P, 'LeftForeArm', 0.25 - 0.25 * s2, -0.05 + 0.3 * s1, 0.9, tk); } }
    if (P.D.rob) { const cp = to('clap', A === 'clap' ? 1 : 0, 9), o = Math.max(0, Math.sin(t * 7.4 + C.ph)); if (cp > 0.01) { L.bend('armL', -44 * cp, (-6 - 20 * (1 - o)) * cp, 0); L.bend('armR', -44 * cp, (6 + 20 * (1 - o)) * cp, 0); L.bend('foreL', 46 * cp); L.bend('foreR', 46 * cp); L.move(0, -0.05 * cp * (1 - o), 0); L.bend('head', 5 * cp * (1 - o), 0, 0); } }
    if (cr > 0.01) { limb(P, 'LeftArm', 0.34, -0.84, 0.42, cr); limb(P, 'LeftForeArm', -0.86, 0.16, 0.48, cr); limb(P, 'RightArm', -0.34, -0.84, 0.42, cr); limb(P, 'RightForeArm', 0.86, 0.02, 0.62, cr); }
    if (w === 'hear') { const n = Math.max(0, Math.sin(t * 2.2 + C.ph)); L.bend('head', 7 * n * n * n, 0, 0); }
    look = S.shot === 'menu' ? (w === 'talk' ? M.b.eyes : w === 'hear' ? M.a.eyes : cam) : M.dart ? M.dart : w === 'talk' ? M.b.eyes : w === 'hear' ? M.a.eyes : M.kind === 'me' ? S.me.eyes : S.p3.set(0, BY, 0.1); }
  if (!thr && A !== 'aim' && A !== 'walk') { K.lean = 0; P.sw = ''; } L.amp.breath = breath; L.amp.sway = sway; if (A === 'stand' && !P.D.rob) { L.bend('foreL', 9); L.bend('foreR', 9); }
  L.update(rdt, { wdt: dt, hold, look, lookK });
}
const ringsAt = () => { GL.length = 0; for (let k = 0; k < S.lay.length; k++) GL.push((S.rg ||= [0, 1, 2].map(() => new THREE.Vector3()))[k].set(S.lay[k][0], BY + S.lay[k][1], 0.1)); return GL; };
// up on his toes, before the layer: the heels rise by a, from how each foot stands; the balls of his feet stay exactly where they are
function tiptoe(P, a) { if (!P.sole || P.act === 'walk') return; if (a < 0.004) { P.life.to.footL = P.life.to.footR = null; return; } let up = 0; P.root.updateMatrixWorld(true);
  for (const s of P.sole) { const e = s.toe.getWorldQuaternion(new THREE.Quaternion()), q = s.foot.getWorldQuaternion(new THREE.Quaternion()); a1.setFromMatrixPosition(s.foot.matrixWorld); a2.setFromMatrixPosition(s.toe.matrixWorld); a3.set(a2.z - a1.z, 0, a1.x - a2.x).normalize(); q1.setFromAxisAngle(a3, a); s.to.copy(a1).sub(a2).applyQuaternion(q1).add(a2); up += (s.to.y - a1.y) / 2; q.premultiply(q1); s.foot.quaternion.copy(s.foot.parent.getWorldQuaternion(q2).invert().multiply(q)); s.toe.quaternion.copy(q.invert().multiply(e)); P.life.to[s.key] = s.to; } P.C.g.position.y += up; }
const faceTo = (P, x, z) => { P.root.rotation.set(0, Math.atan2(x - P.root.position.x, z - P.root.position.z), 0); };   // (always all three angles: the podium gives a direction back as a quaternion, x and z may then be half turns)

// ---------- the question ----------
function packIds() { const P = window.FSQ ? FSQ.packs() : []; let ids = []; try { ids = JSON.parse(localStorage.getItem('sports-packs') || 'null') || JSON.parse(localStorage.getItem('tennis-packs') || '[]') || []; } catch (e) {} ids = ids.filter((id) => P.some((p) => p.id === id)); return ids.length ? ids : P.length ? [P[0].id] : []; }
function makeQ(E) { let q = null; for (let i = 0; i < 8 && window.FSQ && (!q || q.words.length < 3); i++) q = FSQ.make(FSQ.packs(), packIds(), { n: 3, count: E.asked }) || q; return q ? { before: q.before, after: q.after, right: q.right, correct: q.correct, words: q.words.map((w) => ({ text: w.text })) } : { before: 'Hit the', after: 'target!', right: 'yellow', correct: 1, words: [{ text: 'pink' }, { text: 'yellow' }, { text: 'blue' }] }; }
function makeLayout() { const L = LAYOUTS[Math.floor(Math.random() * LAYOUTS.length)], m = Math.random() < 0.5 ? -1 : 1, j = () => (Math.random() - 0.5) * 0.014; return L.map(([x, y]) => [+(m * x + j()).toFixed(3), +(y + j()).toFixed(3)]).sort((a, b) => a[0] - b[0]); }   // (left to right: triangle, circle, square, as everywhere)
const shuffle = (n) => { const a = [...Array(n).keys()]; for (let i = n - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
// the tick or the cross on a target's sign when the dart is in ('' = none)
function drawMark(k, state) {
  const t = T[k], g = t.cv.getContext('2d'); t.m.visible = state === 'ok' || state === 'no'; if (!t.m.visible) return; g.clearRect(0, 0, 128, 128); g.lineCap = g.lineJoin = 'round';
  g.beginPath(); g.arc(64, 64, 54, 0, 7); g.fillStyle = state === 'ok' ? '#3DB66B' : '#FF6B5E'; g.fill(); g.lineWidth = 11; g.strokeStyle = '#221C46'; g.stroke(); g.lineWidth = 17; g.strokeStyle = '#fff'; g.beginPath(); if (state === 'ok') { g.moveTo(38, 67); g.lineTo(56, 85); g.lineTo(91, 44); } else { g.moveTo(44, 44); g.lineTo(84, 84); g.moveTo(84, 44); g.lineTo(44, 84); } g.stroke(); t.tx.needsUpdate = true;
}
function setQuestion(q, L, perm) {
  S.q = q; S.lay = L.slice(0, q.words.length); S.perm = perm; H.ring(0xfff0d8);
  T.forEach((t, k) => { const on = k < q.words.length; t.g.visible = on; if (!on) return; const [x, y] = L[k]; t.g.position.set(x, y, ZT); t.pop = -0.5 * k; t.state = ''; t.pulse = 0; drawMark(k, ''); });   // (one after the other, left to right, like the cards)
  for (const P of S.players) { P.aim = null; P.thrown = P.landed = false; P.fly = null; P.pts = null; for (const d of P.darts) d.visible = false; }
}
function clearBoard() { for (const t of T) t.g.visible = false; for (const P of S.players) { P.fly = null; for (const d of P.darts) d.visible = false; } S.lay = null; }
// where a dart hit: which answer, how near its middle
function scoreOf(x, y) {
  for (let k = 0; k < S.lay.length; k++) { const [tx, ty] = S.lay[k], d = Math.hypot(x - tx, y - ty); if (d <= R_OUT) return { slot: k, word: S.perm[k], d, ring: d <= R_BULL ? 'bull' : d <= R_IN ? 'inner' : 'outer' }; }
  return { slot: -1, word: -1, d: 1, ring: Math.hypot(x, y) <= BR ? 'board' : 'off' };
}
const spot = (P, word, sd) => { const [x, y] = S.lay[Math.max(0, S.perm.indexOf(word))], s = sd ?? P.ai.sd; return { x: cl(x + gauss() * s, -SWEEP, SWEEP), y: cl(y + gauss() * s, -SWEEP, SWEEP) }; };
const period = () => lerp(SWEEP_T0, SWEEP_T1, NQ > 1 ? S.qi / (NQ - 1) : 0), tri = (t, T0, s0) => { const p = ((t / T0 + s0) % 2 + 2) % 2; return (p < 1 ? p : 2 - p) * 2 - 1; };

// ---------- a dart in the air ----------
const depth = (r) => (r.ring === 'off' ? 0.06 : r.slot < 0 ? 0.095 : 0.09 + 0.028 * TS + ZT);
function launch(E, P, from, o = {}) {
  const d = P.darts.find((x) => !x.visible) || (P.darts.push(H.dart(P.D.dart)), P.darts[P.darts.length - 1]), r = scoreOf(P.aim.x, P.aim.y); d.visible = true; d.scale.setScalar(P.me ? HS : 1); P.hand.visible = false;
  P.fly = { d, r, from: from.clone(), to: new THREE.Vector3(P.aim.x, BY + P.aim.y, depth(r)), t: 0, T: o.T || 0.36, arc: o.arc ?? 0.1, roll: o.roll ?? 7, w: 0 }; if (P.me) { SND.throwIt(); SND.fly(1); }
}
function fly(E, P, dt) {
  const F = P.fly; if (!F) return; const d = F.d; F.t += dt; const u = Math.min(1, F.t / F.T);
  if (P.me) d.scale.setScalar(lerp(HS, 1, u)); if (u < 1) { F.u = u; d.position.lerpVectors(F.from, F.to, u); d.position.y += Math.sin(Math.PI * u) * F.arc; a1.copy(F.to).sub(F.from); a1.y += Math.cos(Math.PI * u) * Math.PI * F.arc; d.quaternion.setFromUnitVectors(a2.set(0, 0, -1), a1.normalize()).multiply(q1.setFromAxisAngle(a2.set(0, 0, 1), F.t * F.roll)); return; }
  if (!F.in) { F.in = true; F.u = 1; d.position.copy(F.to); a1.copy(F.to).sub(F.from).setY(F.to.y - F.from.y - Math.PI * F.arc).normalize(); F.q = q2.setFromUnitVectors(a2.set(0, 0, -1), a1.lerp(a3.set(-0.2, -0.3, -1), 0.8).normalize()).multiply(q1.setFromAxisAngle(a2.set(0, 0, 1), F.T * F.roll)).clone(); landed(E, P); }
  F.w += dt; const w = F.w;
  if (F.free) {   // it lets go of the board: bounced back, or tired and heavy
    F.v.y -= 9.8 * dt; d.position.addScaledVector(F.v, dt); d.quaternion.premultiply(q1.setFromAxisAngle(F.ax, F.spin * dt)); if (d.position.y < 0.05 && F.v.y < 0) { d.position.y = 0.05; if (F.v.y < -1.2) { SND.floor(); F.v.set(F.v.x * 0.5, -F.v.y * 0.32, F.v.z * 0.5); F.spin *= 0.5; } else { F.free = false; F.down = true; F.rest = true; } } return; }
  if (F.rest) return;
  const k = 0.2 * Math.exp(-7.5 * w) * Math.sin(w * 42); d.quaternion.copy(F.q).multiply(q1.setFromAxisAngle(a2.set(1, 0, 0), k)); if (F.droop) { const s = ease((w - 0.3) / 0.42); d.quaternion.premultiply(q1.setFromAxisAngle(a2.set(1, 0, 0), 1.25 * s)); if (w > 0.3 && !F.snd) { F.snd = true; SND.droop(); } if (w > 0.8) { F.free = true; F.v = new THREE.Vector3(0, 0, 0.35); F.ax = new THREE.Vector3(1, 0, 0); F.spin = 5; } }
}
function landed(E, P) {
  P.landed = true; const F = P.fly, r = F.r, ok = r.word >= 0 && r.word === S.q.correct, at = F.to; P.streak = ok ? P.streak + 1 : 0; const bonus = ok ? Math.min(STREAK_MAX, STREAK * Math.max(0, P.streak - 1)) : 0; let pts = ok ? PTS[r.ring] + bonus : 0; if (P.friend && P.mpPts != null) { pts = P.mpPts; P.mpPts = null; }
  P.score += pts; P.last = { pts, ok, ring: r.ring, bonus }; column(P, pts); if (!P.me) { SND.small(LANE[P.key]); FX.hit(at, 0.13); return; }
  // his own dart
  E.slow = 1; FA.pass(r.slot); S.log.push({ q: S.qi + 1, ok, ring: r.ring, pts }); H.ring(ok ? 0x4dff8a : 0xff6b5e); S.lay.forEach((_, k) => { const w = S.perm[k], st = w === S.q.correct ? 'ok' : w === r.word ? 'no' : 'off'; T[k].state = st; T[k].pulse = st === 'ok' ? 1 : 0; drawMark(k, st); });
  if (ok) { E.shake(r.ring === 'bull' ? 0.75 : 0.5); SND.thunk(r.ring === 'bull' ? 1.1 : 0.9); if (r.ring === 'bull') SND.bull(); else SND.good(); SND.hit(r.ring === 'bull' ? 1.2 : 0.8); SND.cheer(r.ring === 'bull' ? 1 : 0.6); H.show('hit', { again: true, sec: 1.6 }); FX.hit(at, r.ring === 'bull' ? 0.36 : 0.25); if (r.ring === 'bull') FX.confetti(at, 0.7, 24); told(`+${pts}`);
    E.pop(r.ring === 'bull' ? 'BULLSEYE!' : `+${pts}`, popAt(E), r.ring === 'bull' ? 'perfect' : 'good', r.ring === 'bull' ? `+${pts}` : bonus ? `${P.streak} in a row +${bonus}` : ''); play(P, 'yes', 0.2); if (S.face) S.face.smile(1.6); for (const O of S.players) if (!O.me) O.clapAt = 0.12 + 0.3 * Math.random(); }
  else {   // short and funny: a wrong word throws it back, the bare board lets it go, the rim rings
    F.ax = new THREE.Vector3(1, 0.4 * Math.sin(S.qi * 5), 0.3).normalize(); const off = r.ring === 'off'; if (r.slot >= 0 || off) { F.free = true; F.v = new THREE.Vector3(off ? 0.5 * Math.sign(at.x || 1) : 0.35 * Math.sin(S.qi * 7), 2.1, 0.95); F.spin = 17; if (off) { SND.clonk(); F.starT = 1; } else SND.boing(); } else { F.droop = true; SND.small(2); }
    E.shake(0.25); H.show('calm'); if (r.slot >= 0) SND.aww(0.7); else SND.ooh(0.8); told(off ? 'OOPS!' : ''); E.pop(r.slot >= 0 ? 'BOING!' : off ? 'CLONK!' : 'NO WORD!', popAt(E), 'bad'); play(P, 'sad', 0.2); S.star = off ? 1 : 0; }
  if (S.mp && E.MP.alive) E.MP.send({ t: 'dt', i: S.qi, x: +P.aim.x.toFixed(4), y: +P.aim.y.toFixed(4), pts });
}
// where a word pops up: under the question, sideways in the free half beside the board (never on an answer)
const told = (s) => { const V = V_(), sm = V.up && V.H < 720; S.tell = sm ? s : ''; H.sign(sm ? '' : s); };   // (on a small phone the question lies over the tower's sign: the word lights up there when the question has gone)
const popAt = (E) => { const V = V_(), nx = V.up ? 0 : -0.42, y = V.up ? Math.max(170, FA.bottom() + 62) : Math.max(V.H * 0.5, FA.bottom() + (V.H < 520 ? 80 : 104)); return a3.set(nx, 1 - 2 * y / V.H, 0.5).unproject(E.camera).sub(E.camera.position).normalize().multiplyScalar(2).add(E.camera.position); };

// ---------- how each of them throws: P.ct = the time in the throw's clip, P.style = the body on top of it; { sec, rel } = its length and when the dart leaves ----------
const STYLES = {
  // Rob is quick: he pretends twice, then it is gone
  rob: { sec: 1.0, rel: 0.62, ct: (t) => (t < 0.40 ? 0.26 * (0.5 - 0.5 * Math.cos(t * 31.4)) : REL * Math.pow(cl((t - 0.40) / 0.22), 1.3) + Math.max(0, t - 0.62)), body: (P, t) => { P.C.g.rotation.y = 0.10 * Math.sin(t * 15.7) * (t < 0.4 ? 1 : 0); } },
  // Bruno is strong: slowly back, a whole step into it, and the stage shakes
  bruno: { sec: 1.35, rel: 0.95, ct: (t) => (t < 0.72 ? 0.24 * ease(t / 0.72) : t < 0.95 ? lerp(0.24, REL, Math.pow((t - 0.72) / 0.23, 2)) : REL + (t - 0.95)), body: (P, t) => { const b = ease(t / 0.6) * (1 - ease((t - 0.72) / 0.23)), f = ease((t - 0.74) / 0.2); P.C.g.rotation.x = -0.26 * b + 0.14 * f; P.C.g.position.z = -0.12 * b + 0.22 * f; P.C.g.position.y = 0.10 * Math.sin(Math.PI * cl((t - 0.72) / 0.22)); } },
  // Holly is light: she jumps, turns once round herself and throws in the air
  holly: { sec: 1.2, rel: 0.80, ct: (t) => (t < 0.55 ? 0.1 * ease(t / 0.5) : t < 0.8 ? lerp(0.1, REL, (t - 0.55) / 0.25) : REL + (t - 0.8)), body: (P, t) => { const u = cl((t - 0.12) / 0.62); P.C.g.rotation.y = -Math.PI * 2 * ease(u); P.C.g.position.y = 0.52 * Math.sin(Math.PI * cl((t - 0.12) / 0.86)); } },
};

// ---------- the lens ----------
// a place to look at, so that the point P stands at nx, ny in the picture (-1 .. 1)
function lookFor(eye, fov, as, P, nx, ny, out) { const tv = Math.tan(fov * Math.PI / 360), dx = P.x - eye.x, dy = P.y - eye.y, dz = P.z - eye.z, yaw = Math.atan2(dx, -dz) - Math.atan(nx * tv * as), pit = Math.atan2(dy, Math.hypot(dx, dz)) - Math.atan(ny * tv), L = Math.hypot(dx, dy, dz); return out.set(eye.x + Math.sin(yaw) * Math.cos(pit) * L, eye.y + Math.sin(pit) * L, eye.z - Math.cos(yaw) * Math.cos(pit) * L); }
// the picture while he aims. Upright: the panel, under it the board over the whole width, Foxino's back at the lower left, the points at the lower right. Sideways: the board as high as the
// screen at the right, the panel and Foxino in the left half. Everything comes from the size of the screen
function measure() {
  const W = innerWidth, Hh = innerHeight; if (S.V && S.V.W === W && S.V.H === Hh && (!S.V.up || S.V.foot === S.foot)) return S.V; const up = W < Hh * 1.06, V = S.V = { W, H: Hh, up, foot: S.foot }, C = document.body.style, big = W >= 700 && Hh >= 560; let cx, cy, r, hx;
  if (up) { V.top = S.foot || (big ? 262 : 212); r = Math.min(W * 0.465, (Hh * (big ? 0.78 : Hh < 720 ? 0.85 : 0.82) - V.top - 14) / 2); cx = W / 2; cy = V.top + 14 + r; V.ez = 6.6; hx = W * 0.25; V.ey = 2.0; }
  else { r = Math.min(Hh * 0.475, W * 0.25); cx = W - r - Math.max(12, W * 0.018); cy = Hh / 2 + (big ? 14 : 2); V.ez = 6.6; hx = (cx - r) * (big ? 0.5 : 0.45); V.ey = 0.72; C.setProperty('--dtR', `${Math.round(W - (cx - r) + 6)}px`); }
  const d = V.ez - 0.1, tv = BOUT * Hh / (2 * d * r); V.fov = Math.atan(tv) * 360 / Math.PI; V.as = W / Hh; V.nx = cx / W * 2 - 1; V.ny = 1 - cy / Hh * 2; { const t0 = big ? 200 : Hh < 700 ? 160 : 176, r0 = up ? Math.min(W * 0.465, (Hh * (big ? 0.76 : 0.80) - t0) / 2) : r; V.fov0 = Math.atan(BOUT * Hh / (2 * d * r0)) * 360 / Math.PI; V.ny0 = up ? 1 - (t0 + 8 + r0) / Hh * 2 : V.ny; } V.r = r; V.ppm = r / BOUT; V.eye = new THREE.Vector3(up ? 0.22 : 0, V.ey, V.ez); V.look = lookFor(V.eye, V.fov, V.as, a1.set(0, BY, 0.1), V.nx, V.ny, new THREE.Vector3());
  { const f = V.ez / (V.ez - FEET), bx = (hx - cx) / V.ppm; V.x0 = cl(V.eye.x + (bx - V.eye.x) / f, -1.6, -0.2); } S.x0 = V.x0; H.cup.position.x = up ? -1.75 : 2.05; home(); return V;
}
const setFov = (E, v) => { const f = innerWidth < innerHeight ? v : v / 0.78; return f; };
function cut(E, shot) { S.shot = shot; S.st = 0; S.cut = true; if (shot !== 'aim' && shot !== 'board') { const f = document.getElementById('fxText'); if (f) f.textContent = ''; } } const glide = (shot) => { S.shot = shot; S.st = 0; };
const FRONT = { walk: [0.45, 0.8, -0.7], wild: [0.55, 0.75, -0.62], rival: [0.55, 0.75, -0.62], last: [0.7, 0.8, -0.5] };   // (these lenses stand at the board and look at his face: the light comes from there too, and the tower gives no shadow then)
const P0 = { p: null, l: null }, V_ = () => S.V || measure();
function camera(E, rdt) {
  const V = measure(), p = P0.p, l = P0.l, t = S.st += rdt, up = V.up; let fov = V.fov, k = 5, n = HOLD || S.shot; let hard = false; const me = S.me, x0 = V.x0;
  if (n === 'menu') { const a = Math.sin(E.T * 0.16) * 0.2; p.set(Math.sin(a) * 7.4, up ? 1.7 : 1.35, 0.4 + Math.cos(a) * 7.4); fov = up ? 41 : 27; if (up) l.set(0, 1.3, 0.8); else lookFor(p, fov, V.as, a1.set(0, 1.42, 0.6), V.H < 520 ? -0.2 : -0.48, 0.06, l); k = 3; }
  else if (n === 'walk') { const z = me.root.position.z; p.set(0.62, 0.92, z - 2.5); l.set(0.05, 0.98, z); fov = up ? 54 : 40; k = 30; }
  else if (n === 'walk2') { const z = me.root.position.z; p.set(0.95 - 0.2 * t, 1.9, z + 2.9); l.set(0.0, up ? 1.55 : 1.28, 0); fov = up ? 58 : 38; k = 30; }
  else if (n === 'fly' && me.fly) {   // with the dart: in a third of a second from behind him to just behind it, then at its speed, and a little back again when it is in
    const F = me.fly, u = F.in ? 1 : F.u || 0, D = F.in ? F.to : F.d.position, e = ease(u), w = ease(t / 0.34), far = lerp(0.85, up ? 1.95 : 1.5, e) + (F.in ? 0.22 * ease(F.w / 1.2) : 0); fov = up ? 48 : 40; p.set(D.x + lerp(0.2, 0.12, e), D.y + lerp(0.2, 0.1, e), D.z + far); a1.lerpVectors(D, F.to, 0.25 + 0.75 * e); a1.y += lerp(0.02, 0.06, e); let more = 0; if (F.in && me.last && !me.last.ok && S.lay) { more = ease((F.w - 0.12) / 0.5); const [x, y] = S.lay[S.perm.indexOf(S.q.correct)] || [0, 0]; a2.set((x + F.to.x) * 0.45, BY + (y + F.to.y - BY - 0.14) * 0.42, 0.1); a1.lerp(a2, more); p.lerp(a2.add(a3.set(0.15, 0.08, up ? 2.75 : 2.3)), more); } lookFor(p, fov, V.as, a1, up ? 0 : lerp(0.1, 0.36, w), up ? -0.85 * (S.foot || 0) / V.H : -0.08, l); if (w < 1) { p.lerpVectors(S.eye0, p, w); l.lerpVectors(S.look0, l, w); fov = lerp(S.fov0, fov, w); } hard = true; }
  else if (n === 'board' && up) { p.copy(V.eye); p.z -= 1.0; p.x *= 0.5; p.y = lerp(V.ey, BY, 0.5); const sm = V.H < 720; fov = V.fov0 * (sm ? 1.27 : 1.12); lookFor(p, fov, V.as, a1.set(0, BY, 0.1), V.nx * 0.7, V.ny0 * 0.8 + (sm ? 0.03 : 0), l); k = 6; }   // (a small phone: the board a little smaller and higher, so the scores lie under its words)
  else if (n === 'wild') { const s = up ? 1 : -1; p.set(x0 + 0.95 - 0.35 * t, 0.95 + 0.16 * t, FEET - 2.0); l.set(x0 + (up ? 0.05 : 0.15), 0.86, FEET); fov = up ? 56 : 44; k = 30; }
  else if (n === 'rival') { const R = S.guest; p.set(1.25 - 0.18 * t, 0.98, FEET - 1.72); l.set(R ? R.root.position.x - 0.02 : 0, 0.92, FEET - 0.06); fov = up ? 56 : 42; k = 30; }
  else if (n === 'last') { p.set(x0 + 0.62 - 0.1 * t, 0.70, FEET - 1.75 + 0.22 * t); l.set(x0 + 0.02, 0.92, FEET); fov = up ? 50 : 38; k = 30; }
  else { p.copy(V.eye); l.copy(V.look); k = S.qi ? 6 : 5; }
  const f = setFov(E, fov); if (S.cut || hard) { S.cut = false; E.snapCam(); E.camera.fov = fov; E.camera.updateProjectionMatrix(); } E.cam(p, l, k, f); E.focus = Math.max(2, p.distanceTo(l));
}

// ---------- where they stand ----------
function home() { if (!S.me) return; if (S.phase === 'menu') { (S.V && !S.V.up && S.V.H >= 520 ? [[0.0, 2.75, 0.25], [-0.92, 1.75, 0.35], [2.98, 1.9, -0.45], [3.62, 1.2, -0.55]] : [[0.0, 2.75, 0.1], [-0.98, 1.75, 0.35], [1.02, 1.75, -0.35], [1.62, 1.15, -0.45]]).forEach(([x, z, r], i) => { const P = S.players[i]; P.root.position.set(x, 0, z); P.root.rotation.set(0, r, 0); }); return; } const L = S.players.filter((P) => !P.me), spots = S.V && !S.V.up ? [[-0.93, 0.22], [-2.02, 0.7], [-1.27, -0.3]] : [[2.25, 3.35], [2.95, 2.65], [2.75, 3.85]]; if (!S.walking) { S.me.root.position.set(S.x0, 0, FEET); faceTo(S.me, 0, 0.2); } L.forEach((P, i) => { if (P === S.guest) return; P.root.position.set(spots[i][0], 0, spots[i][1]); faceTo(P, 0, 1.6); }); }

// ---------- the four faces and their points ----------
const CSS = `body.dt2 #ta{--me:0px} body.dt2 #banner{top:var(--bt,24%)} @media (max-aspect-ratio:105/100){html[data-fx] body.dt2.toyui #banner{font-size:clamp(40px,14.6vw,104px)}} #dt2Col{position:fixed;z-index:3;right:calc(10px + var(--safe-r,0px));bottom:calc(16px + var(--safe-b,0px));display:grid;gap:5px;width:132px;pointer-events:none;opacity:0;transform:translateX(30px);transition:opacity .18s,transform .18s}
#dt2Col.on{opacity:1;transform:none} #dt2Col .r{position:relative;isolation:isolate;display:flex;align-items:center;height:35px;padding:0 12px 1px 5px;color:#fff;font:400 20px/1 'Lilita One',Nunito,sans-serif;font-variant-numeric:tabular-nums} #dt2Col .r::before{content:'';position:absolute;inset:0;z-index:-1;transform:skewX(var(--sk));border-radius:6px;background:var(--t-face);box-shadow:inset 0 2px 0 rgba(255,255,255,.18),inset 6px 0 0 var(--c),0 0 0 3px var(--t-ink)}
#dt2Col .me::before{background:linear-gradient(90deg,#ff7a3c,#ffb01f)} #dt2Col .me{color:var(--t-ink)} #dt2Col img{width:33px;height:33px;margin:0 0 0 9px;object-fit:contain} #dt2Col b{flex:1;text-align:right;font-weight:400} #dt2Col i{position:absolute;right:calc(100% + 4px);top:4px;font-style:normal;font-size:20px;color:#fff;-webkit-text-stroke:5px var(--t-ink);paint-order:stroke fill;opacity:0} #dt2Col .hit i{animation:dt2up 1s ease-out} #dt2Col .hit{animation:tu-bump .35s ease-out}
@keyframes dt2up{0%{opacity:0;transform:translateX(14px) scale(.6)}15%{opacity:1;transform:scale(1.2)}30%{transform:none}80%{opacity:1}100%{opacity:0;transform:translateX(-6px)}}
#dt2Tap{position:fixed;z-index:3;right:calc(10px + var(--safe-r,0px));bottom:calc(196px + var(--safe-b,0px));height:44px;padding:0 18px 2px;display:flex;align-items:center;gap:9px;isolation:isolate;color:var(--t-ink);font:400 23px/1 'Lilita One',Nunito,sans-serif;letter-spacing:.5px;pointer-events:none;opacity:0;transform:scale(.7);transition:opacity .1s,transform .13s cubic-bezier(.3,1.5,.5,1)} #dt2Tap.on{opacity:1;transform:none} #dt2Tap::before{content:'';position:absolute;inset:0;z-index:-1;transform:skewX(var(--sk));border-radius:7px;background:linear-gradient(180deg,#ffe07a,#ffc928 55%,#f0a81c);box-shadow:inset 0 2px 0 #fff3c4,0 0 0 3px var(--t-ink),0 5px 0 rgba(20,16,46,.38)} #dt2Tap svg{width:34px;height:22px} #dt2Tap.y svg{transform:rotate(90deg)} #dt2Tap.on svg{animation:dt2sway .8s ease-in-out infinite alternate} #dt2Tap.y.on svg{animation-name:dt2swayY} @keyframes dt2sway{from{translate:-3px 0}to{translate:3px 0}} @keyframes dt2swayY{from{translate:0 -3px}to{translate:0 3px}}
@media (min-aspect-ratio:106/100){body.dt2 #ta .ta-col{left:calc(60px + var(--safe-l,0px));right:var(--dtR,50%)} body.dt2 #dt2Col{right:auto;left:calc(10px + var(--safe-l,0px));width:112px;gap:4px;transform:translateX(-30px)} body.dt2 #dt2Col.on{transform:none} #dt2Col i{right:auto;left:calc(100% + 6px)} body.dt2 #dt2Tap{right:auto;bottom:auto;left:calc((100% - var(--dtR,50%) + 60px) / 2);top:calc(var(--dtQ,86px) + 12px);translate:-50% 0} body.dt2 #tuLine{left:calc((100% - var(--dtR,50%) + 50px) / 2)}}
@media (min-width:700px) and (min-height:560px){#dt2Col{width:176px;gap:7px} #dt2Col .r{height:46px;font-size:27px} #dt2Col img{width:43px;height:43px} #dt2Col i{font-size:27px;top:7px} #dt2Tap{height:56px;font-size:30px;bottom:calc(250px + var(--safe-b,0px))}}
@media (min-aspect-ratio:106/100){html[data-fx] body.dt2.toyui #banner{left:28%}}
@media (max-height:519px){#dt2Tap.on ~ #dt2Col{opacity:0;transform:translateX(-30px)}}
@media (max-height:719px) and (max-aspect-ratio:105/100){#dt2Tap{bottom:calc(34px + var(--safe-b,0px));right:calc(18px + var(--safe-r,0px));height:50px;font-size:27px} #dt2Tap.on ~ #dt2Col{opacity:0;transform:translateX(30px)}}
@media (min-width:700px) and (min-height:560px) and (min-aspect-ratio:106/100){body.dt2 #ta .ta-col{left:28px;top:96px} body.dt2 #dt2Col{width:156px;left:20px;bottom:24px} body.dt2 #dt2Tap{left:calc((100% - var(--dtR,50%) + 28px) / 2);top:calc(var(--dtQ,170px) + 18px)}}`;
function makeColumn() {
  const st = document.createElement('style'); st.id = 'dt2Css'; st.textContent = CSS; document.head.appendChild(st); const col = document.createElement('div'); col.id = 'dt2Col'; const tap = document.createElement('div'); tap.id = 'dt2Tap'; tap.innerHTML = '<span>TAP</span><svg viewBox="0 0 34 22" aria-hidden="true"><path d="M10 3L2.500 11 10 19M24 3l7.500 8L24 19M3 11h28" fill="none" stroke="#14102e" stroke-width="4.600" stroke-linecap="round" stroke-linejoin="round"/></svg>'; document.body.append(tap, col);
  for (const P of S.players) { const r = P.row = document.createElement('div'); r.className = 'r' + (P.me ? ' me' : ''); r.style.setProperty('--c', P.D.color); r.innerHTML = `<img alt="${esc(P.name)}" src="/sports/snow/ui/mtb/head-${P.D.head}.webp"><b>0</b><i></i>`; } S.col = col; S.tapEl = tap; column();
}
function column(P, pts) { if (!S.col) return; order().forEach((q) => { S.col.appendChild(q.row); q.row.querySelector('b').textContent = q.score; }); if (P && pts != null) { const r = P.row; r.querySelector('i').textContent = pts ? `+${pts}` : '0'; r.classList.remove('hit'); void r.offsetWidth; r.classList.add('hit'); } }
const order = () => [...S.players].sort((a, b) => b.score - a.score || (a.me ? -1 : b.me ? 1 : LANE[a.key] - LANE[b.key])), hint = (d) => { S.tapEl.className = d ? `on ${d}` : ''; };

// ---------- the two lines ----------
function makeLines() {
  const G = new THREE.Group(); G.position.z = ZT + 0.178; H.board.add(G); const glow = (c) => TK.toyMaterial('glow', { color: c, own: true }), add = (m) => { m.userData.noCast = true; m.castShadow = false; return m; };
  const line = (col) => { const g = new THREE.Group(), M = glow(col), I = new THREE.MeshBasicMaterial({ color: 0x14102e, fog: false }), core = add(new THREE.Mesh(new THREE.BoxGeometry(0.020, 1.40, 0.012), M)), edge = add(new THREE.Mesh(new THREE.BoxGeometry(0.040, 1.42, 0.006), I)); edge.position.z = -0.006; g.add(core, edge); for (const s of [-1, 1]) { const a = add(new THREE.Mesh(new THREE.ConeGeometry(0.062, 0.10, 4), M)), b = add(new THREE.Mesh(new THREE.ConeGeometry(0.086, 0.14, 4), I)); a.position.y = s * 0.745; b.position.set(0, s * 0.749, -0.03); a.rotation.z = b.rotation.z = s > 0 ? Math.PI : 0; a.scale.z = b.scale.z = 0.4; g.add(b, a); } g.visible = false; g.M = M; G.add(g); return g; };
  const x = line(0xffffff), y = line(0xffffff); y.rotation.z = Math.PI / 2; const ring = new THREE.Group(); ring.position.z = 0.07; for (const [r, w, c, z] of [[0.060, 0.013, 0x14102e, 0], [0.060, 0.0075, 0xff9130, 0.006]]) { const m = add(new THREE.Mesh(new THREE.TorusGeometry(r, w, 6, 28), c === 0x14102e ? new THREE.MeshBasicMaterial({ color: c, fog: false }) : glow(c))); m.scale.z = 0.4; m.position.z = z; ring.add(m); } ring.visible = false; G.add(ring); return { x, y, ring };
}
function lines(sw, v) { const lk = S.phase === 'throw' && !S.me.landed && !(S.me.fly && S.me.fly.u > 0.8), ln = lk && !(S.shot === 'fly' && S.st > 0.1); LN.x.visible = sw === 'x' || sw === 'y' || ln; LN.y.visible = sw === 'y' || ln; LN.ring.visible = sw === 'y' || lk; if (sw === 'x') { LN.x.position.x = v; LN.x.M.color.set(0x7dffcf); } else { LN.x.position.x = S.lockX; LN.x.M.color.set(0xff9130); } if (LN.y.visible) { const w = sw === 'y' ? v : S.lockY; LN.y.position.y = w; LN.y.M.color.set(sw === 'y' ? 0x7dffcf : 0xff9130); LN.ring.position.set(S.lockX, w, 0.07); } }

export default {
  id: 'darts', look2: true, mood: 'toy-hall', blurb: 'Stop the line left to right, then up and down: hit the ring in the colour of the right word!', bestShown: (s) => `${s} points`,
  light: { sunDir: HALL_SUN.toArray(), fog: [14, 60], fogColor: 0x17123f, flakes: 0, flakeA: 0 },
  async build(E, prog) {
    THREE = E.THREE; [a1, a2, a3] = [0, 0, 0].map(() => new THREE.Vector3()); q1 = new THREE.Quaternion(); q2 = new THREE.Quaternion(); P0.p = new THREE.Vector3(); P0.l = new THREE.Vector3(); document.body.classList.add('dt2');
    prog(8, 'Switching on the lamps…'); await PK.fontsReady(); Object.assign(E.sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 40, far: 130 }); E.sun.shadow.camera.updateProjectionMatrix(); E.sun.shadow.normalBias = 0.012;
    TW = TK.toyWorld(E, 'hall', { fog: [14, 60] }); H = await makeHall(E, TK, { low: LOW }); E.drawDist = 400; S.tower = []; H.root.traverse((o) => { if (o.name === 'shadow' && o.castShadow && !/^dart_/.test(o.parent.name)) S.tower.push(o); });
    prog(55, 'Sharpening the soft darts…'); S.mp = !!(E.MP && E.MP.on); const keys = S.mp ? ['me', 'friend', 'rob', 'holly'] : ['me', 'rob', 'bruno', 'holly']; S.players = await Promise.all(keys.map((k) => makePlayer(E, k, k === 'friend' ? (E.MP.fname || 'Friend').slice(0, 12) : null))); S.me = S.players[0]; S.friend = S.players.find((P) => P.friend) || null; S.face = E.faceRig ? E.faceRig(S.me.sc) : null; if (S.face && !S.face.ok) S.face = null; S.lid = []; S.me.sc.traverse((o) => { const i = o.isMesh && o.morphTargetDictionary ? o.morphTargetDictionary.EyeClosedL : null; if (i != null) S.lid.push([o, i]); });
    if (S.mp) E.onMp = (m) => { if (!m) return; if (m.t === 'dq') S.dq.set(m.i, m); if (m.t === 'dt') S.dt.set(m.i, m); };
    prog(80, 'Hanging up the board…'); T = [0, 1, 2].map((k) => { const g = new THREE.Group(), t = H.target(k, 0, 0), cv = document.createElement('canvas'); cv.width = cv.height = 128; const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.15), new THREE.MeshBasicMaterial({ map: tx, transparent: true, fog: false })); m.position.set(0, 0.205, 0.095); m.userData.noCast = true; m.renderOrder = 2; m.visible = false; t.scale.setScalar(TS); t.position.z = 0.09; t.add(m); g.add(t); H.board.add(g); g.visible = false; return { g, t, cv, tx, m, pop: 1, pulse: 0 }; });
    LN = makeLines(); S.cam = E.camera; [S.p1, S.p2, S.p3] = [0, 0, 0].map(() => new THREE.Vector3()); UI = makeScreens(E, { game: 'darts' }); FA = makeFastAsk(E, { total: NQ, burst: 'confetti', gap: 0, onPick: (k) => { if (T[k] && T[k].g.visible) T[k].pulse = 1; } });   // (a tap on a card shows where its ring hangs)
    if (FA.warmFx) FA.warmFx(); FX = makeToyFx(E, { low: LOW }); FX.warm(); SND = makeSound(); BL = TK.makeBlobs(E.scene, 6, { opacity: 0.45 }); POD = makePodium(E, { x: 0, y: 0, z: 2.5, yaw: 0, FX }); makeColumn();
    addEventListener('pointerdown', (e) => { if (e.target && e.target.closest && e.target.closest('button, .packcard, #start, #end, .fsq')) return; S.tapQ = true; }, { passive: true }); addEventListener('keydown', (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) S.tapQ = true; });
    S.marks = Array.from({ length: NQ - 1 }, (_, i) => (i + 1) / NQ); await (H.crowd && H.crowd.ready); try { POD.show(S.players.map((P) => ({ name: P.me ? 'Foxino' : P.name, me: P.me, val: '0 pts', face: P.D.head === 'bear' ? 'bruno' : P.D.head === 'hare' ? 'holly' : P.D.head }))); POD.hide(); } catch (e) { console.warn('podium', e); }   /* (its steps and name plates are built here, so the warm-up behind the loading screen draws them once too: Coder 2) */ this.reset(E); window.DT2 = { S, H, FA, FX, UI, SND, POD, T, LN, V: measure, E, cut: (n) => cut(E, n), play };
  },
  reset(E) {
    Object.assign(S, { phase: 'menu', qi: 0, q: null, tapQ: false, sweep: null, guest: null, walking: false, showQ: S.players.filter((P) => P.ai), log: [], star: 0, wait: '' }); S.dq.clear(); S.dt.clear(); E.slow = 1; if (FA) FA.reset(); if (POD) POD.hide(); if (FX) FX.clear();
    for (const P of S.players) { P.score = P.streak = 0; P.last = P.mpPts = P.style = null; P.ct = null; P.hand.visible = false; P.root.visible = true; play(P, 'stand', 0); } clearBoard(); hint(''); if (S.col) S.col.classList.remove('on'); column(); H.sign(''); H.show('calm', { again: true }); H.ring(0xfff0d8); S.V = null; cut(E, 'menu'); measure(); S.players.forEach((P, i) => play(P, i ? 'stand' : 'wave', 0)); home(); camera(E, 0);
  },
  firstPaint(E, k) { const b = document.getElementById('podBoard'); if (b) b.className = k < 2 ? 'on' : ''; },   // (the board of the podium on an upright phone: painted once behind the loading screen)
  menu(E) { S.phase = 'menu'; if (E) { cut(E, 'menu'); home(); } },
  order,
  // (a) he walks through the light to the stage: from the front, then over his shoulder; a tap jumps on
  async walkOn(E) {
    const P = S.me; S.phase = 'walk'; S.walking = true; S.tapQ = false; S.wz = 13.6; P.root.position.set(0, 0, S.wz); P.root.rotation.set(0, Math.PI, 0); play(P, 'walk', 0); if (S.face) S.face.smile(3.2); H.sign('FOXINO!'); H.show('walk', { at: P.root.position, again: true }); SND.crowd(0.6); SND.cheer(0.8); cut(E, 'walk'); E.banner('DARTS!', 'Hit the colour of the right word', 1500);
    const t0 = E.T, skip = () => S.tapQ || !S.walking; await E.until(() => skip() || E.T - t0 > 1.75); if (!S.tapQ) { S.wz = 7.6; cut(E, 'walk2'); const t1 = E.T; await E.until(() => skip() || E.T - t1 > 1.2); }
    S.walking = false; S.tapQ = false; home(); play(P, 'stand', 0); H.sign(''); H.show('calm');
  },
  async run(E) {
    this.reset(E); SND.start(); SND.crowd(0.2); S.col.classList.remove('on'); if (HOLD !== 'aim' && AT < 2 && !QS.get('nowalk')) await this.walkOn(E); S.walking = false; S.phase = 'set'; home(); play(S.me, 'stand', 0); cut(E, 'aim');
    for (S.qi = Math.min(NQ, AT) - 1; S.qi < NQ; S.qi++) {
      const last = S.qi === NQ - 1 && NQ > 1; if (last) await this.lastOn(E);
      // the question: the host makes it (and sends it), the friend waits for it; alone, our own
      let q = null, L = null, perm = null; S.riv = null; S.tell = ''; clearBoard(); H.sign('');
      if (S.mp && E.MP.alive && !E.MP.host) { const t0 = E.T; await E.until(() => S.dq.has(S.qi) || !E.MP.alive || E.T - t0 > 8); const m = S.dq.get(S.qi); if (m) { q = m.q; L = m.lay; perm = m.perm; S.riv = m.riv || null; } }
      if (!q) { q = makeQ(E); L = makeLayout(); perm = shuffle(q.words.length); } setQuestion(q, L, perm);
      for (const P of S.players) if (P.ai) { const right = Math.random() < P.ai.p, w = right ? q.correct : (q.correct + 1 + Math.floor(Math.random() * (q.words.length - 1))) % q.words.length; P.plan = { word: w }; P.aim = spot(P, w); }
      if (S.mp && S.riv) for (const P of S.players) { const r = P.ai && S.riv[LANE[P.key]]; if (r) { P.plan = { word: r.w }; P.aim = { x: r.x, y: r.y }; } }   // (the host's rivals: the same race on both phones)
      if (S.mp && E.MP.alive && E.MP.host) { const riv = {}; for (const P of S.players) if (P.ai) riv[LANE[P.key]] = { w: P.plan.word, d: 0.3, x: +P.aim.x.toFixed(4), y: +P.aim.y.toFixed(4) }; E.MP.send({ t: 'dq', i: S.qi, q, lay: L, perm, riv }); }
      // the panel and its three cards; none of them is lit, he aims with the dart, not with a card
      const words = perm.map((w) => ({ text: q.words[w].text })), done = FA.ask({ how: 'steer', q: { ...q, words, correct: perm.indexOf(q.correct) }, tag: last ? 'LAST DART' : `${S.qi + 1} / ${NQ}`, left: () => (S.sweep === 'x' || S.sweep === 'y' ? 1 - S.phT / LOCK_AFTER : S.sweep ? 0 : 1), hold: { ok: 900, no: 2300 } }); { const ta = document.getElementById('ta'); ta.classList.remove('lit'); for (const c of ta.querySelectorAll('.ta-c.me')) c.classList.remove('me'); S.foot = Math.round(FA.bottom()) - 8; }
      S.botAim = null; S.phase = 'aim'; S.sweep = 'x'; S.phT = -0.35; S.s0 = Math.random() < 0.5 ? 0 : 1; S.tapQ = false; S.qT0 = E.T; S.me.hand.visible = true; play(S.me, 'aim'); if (!last) H.show('aim'); SND.crowd(last ? 0 : 0.1); glide('aim'); hint('x');
      await E.until(() => S.sweep === 'done'); hint(''); S.phase = 'throw'; S.me.aim = { x: S.lockX, y: S.lockY }; S.me.thrown = true; play(S.me, 'throw', 0.06); await done; const me = S.me.last;
      await E.wait(me.ok ? (me.ring === 'bull' ? 0.95 : 0.8) : 1.35);
      // (c) three in a row, or (e) one of the others comes to the line; then everybody's darts are in the board
      const row3 = me.ok && S.me.streak % 3 === 0 && !last; if (row3) await this.wild(E, S.me.streak); else if (S.qi % 3 === 1 && S.showQ.length && !last) await this.rival(E, S.showQ.shift());
      glide('board'); let i = 0; for (const P of S.players) if (P.ai && !P.thrown) { P.thrown = true; P.go = E.T + 0.16 + 0.2 * i++; } S.phase = 'next';
      const tw = E.T; await E.until(() => S.players.every((P) => P.landed || (P.friend && (!E.MP.alive || E.T - S.qT0 > 2 * LOCK_AFTER + 9)))); S.wait = ''; E.send({ p: (S.qi + 1) / NQ, v: `${S.me.score} pts` }); await E.wait(0.55);
      play(S.me, 'stand');
    }
    S.qi = NQ - 1; S.phase = 'done'; hint(''); const L = order(), place = L.indexOf(S.me) + 1; if (S.me.last && S.me.last.ok) { FX.confetti(a1.set(-0.6, 2.4, 1.2), 1, 40); FX.confetti(a1.set(0.7, 2.6, 1.2), 1, 40); } H.show(place === 1 ? 'wild' : 'calm', { again: true }); SND.finish(place <= 2); H.sign(place === 1 ? 'YOU WIN!' : `${PK.ord(place).toUpperCase()} PLACE`); if (!V_().up) E.banner(place === 1 ? 'YOU WIN!' : `${PK.ord(place).toUpperCase()} PLACE`, `${S.me.score} points`, 1800); await E.wait(1.9);
    S.col.classList.remove('on'); clearBoard(); FA.reset(); UI.result({ place, of: S.players.length, right: E.right, total: E.asked }); E.medalFor = () => [0, 3, 2, 1, 0][place] || 0;   // (a contest: the medal goes by place; the card still says how many were right)
    await E.finish({ score: S.me.score, shown: String(S.me.score), unit: 'points', better: 'high', line: `${PK.ord(place)} of ${S.players.length}` });
  },
  // (c) the hall goes wild: from the board back to him, his arms up, all the people jump behind him
  async wild(E, n) { for (const P of S.players) if (!P.me) play(P, 'clap'); H.show('wild', { again: true }); H.sign(`${n} IN A ROW!`); SND.cheer(1.2); SND.crowd(0.9); play(S.me, 'cheer', 0.1); faceTo(S.me, S.x0 + 0.7, 0.4); cut(E, 'wild'); E.banner(`${n} IN A ROW!`, '', 1500); FX.confetti(a1.set(S.x0 - 0.3, 2.3, FEET + 0.5), 1, 36); await E.wait(0.5); FX.confetti(a1.set(S.x0 + 0.7, 2.4, FEET + 0.8), 1, 30); await E.wait(1.45); home(); play(S.me, 'stand', 0); H.show('calm'); SND.crowd(0.25); cut(E, 'board'); for (const P of S.players) if (!P.me) play(P, 'stand'); },
  // (e) one of the others throws, in their own way
  async rival(E, P) {
    const X = STYLES[P.key]; S.guest = P; P.thrown = true; S.me.root.visible = false; P.root.position.set(-0.12, 0, FEET); faceTo(P, 0, 0.2); play(P, 'throw', 0); P.ct = 0; P.hand.visible = true; let t = 0, gone = false; P.style = (p, dt) => { t += dt; p.ct = X.ct(t); p.C.g.position.set(0, 0, 0); p.C.g.rotation.set(0, 0, 0); X.body(p, t); if (!gone && t >= X.rel) { gone = true; p.root.updateMatrixWorld(true); p.go = -1; if (P.key === 'bruno') { E.shake(0.55); SND.lamps(); } SND.throwIt(); } };
    { const V = V_(), b = FA.bottom(); document.body.style.setProperty('--bt', b ? `${Math.max(V.H * 0.24, b + (V.H < 520 ? 48 : 62)).toFixed(0)}px` : '24%'); }   // (his name under the question that is still there)
    E.banner(`${P.name.toUpperCase()}!`, '', 900); if (P.lod) P.lod(LOW ? 1 : 0); P.root.traverse((o) => { if (o.isSkinnedMesh) o.castShadow = true; }); cut(E, 'rival'); await E.until(() => t >= X.rel + 0.22 || S.phase === 'menu'); P.style = null; P.ct = null; S.guest = null; if (P.lod) P.lod(LOW ? 2 : 1); P.root.traverse((o) => { if (o.isSkinnedMesh) o.castShadow = false; }); play(P, 'stand', 0); S.me.root.visible = true; home(); cut(E, 'board'); document.body.style.removeProperty('--bt'); await E.until(() => P.landed);
  },
  // (d) the last dart: the hall goes dark, one light on him, his heart
  async lastOn(E) { S.phase = 'last'; clearBoard(); H.sign('LAST DART'); H.show('dark'); SND.lamps(); SND.crowd(0); SND.ooh(0.5); play(S.me, 'aim', 0); S.me.hand.visible = true; cut(E, 'last'); await E.wait(0.4); H.show('last', { at: a1.copy(S.me.root.position), again: true }); SND.lamps(); E.banner('LAST DART!', '', 1300); SND.heart(); await E.wait(0.8); SND.heart(); await E.wait(0.75); cut(E, 'aim'); H.sign(''); },
  update(E, dt, rdt) {
    if (!S.me) return; const t = E.T, me = S.me; TW.update(rdt);
    if (POD.on) { POD.update(rdt); for (const P of S.players) P.hand.visible = false; } else {
      // the line: X, then Y; a tap stops it; after LOCK_AFTER seconds it stops by itself (two players stay together)
      let v = 0; if (S.phase === 'aim' && (S.sweep === 'x' || S.sweep === 'y')) {
        S.phT += dt; S.v = v = tri(Math.max(0, S.phT), period(), S.s0) * SWEEP; const qb = Math.round(FA.bottom()) - 8; if (qb !== S.qb && qb > 40) { document.body.style.setProperty('--dtQ', `${S.qb = qb}px`); S.foot = qb; } if (BOT && BOT !== 'idle' && !S.botAim) { const n = S.qi, c = PAT[n % (PAT.length || 1)], bad = BOT === 'wrong' || (BOT === '1' && (n + 1) % 4 === 0) || c === 'w'; S.botAim = c === 'm' ? { x: 0.02, y: 0.6 } : c === 'o' ? { x: 0.7, y: 0.3 } : spot(me, bad ? (S.q.correct + 1) % S.q.words.length : S.q.correct, 0.04); }
        const bt = S.botAim && S.phT > 0.5 && Math.abs(v - S.botAim[S.sweep]) < 0.035; if ((S.tapQ && S.phT > 0) || bt || S.phT >= LOCK_AFTER) { S.tapQ = false; try { navigator.vibrate && navigator.vibrate(18); } catch (e) { /* no motor */ } if (S.sweep === 'x') { SND.lock(0); S.lockX = v; S.sweep = 'y'; S.phT = 0; S.s0 = Math.random() < 0.5 ? 0 : 1; hint('y'); v = tri(0, period(), S.s0) * SWEEP; } else { SND.lock(1); S.lockY = v; S.sweep = 'done'; } }
        if (S.mp) E.mpSend({ i: S.qi, sw: S.sweep, v: +v.toFixed(3), lx: +(S.lockX || 0).toFixed(3) });
      } else if (S.phase !== 'walk') S.tapQ = false;
      lines(S.phase === 'aim' ? S.sweep : '', v); if (S.phase === 'aim' && S.qi === NQ - 1 && NQ > 1) { S.beat = (S.beat || 0) - rdt; if (S.beat <= 0) { S.beat = 0.95; SND.heart(); } }
      // his dart leaves his hand, the lens goes with it, slow at the board
      if (S.phase === 'throw' && !me.fly && !me.landed && me.at >= REL) { launch(E, me, me.hand.position, { T: 0.44, arc: 0.12 }); S.eye0 = E.camera.position.clone(); S.look0 = P0.l.clone(); S.fov0 = E.camera.fov; glide('fly'); }
      if (me.fly && !me.fly.in) { const last = S.qi === NQ - 1 && NQ > 1; E.slow = me.fly.u > (last ? 0.3 : 0.5) ? (last ? 0.2 : 0.34) : 0.8; }
      // the friend's dart when it comes, the others' after his own
      if (S.friend && !S.friend.thrown && S.q && S.phase === 'next') { const m = S.dt.get(S.qi); if (m) { S.friend.thrown = true; S.friend.aim = { x: m.x, y: m.y }; S.friend.mpPts = m.pts; S.friend.go = t; } else if (!S.wait && E.MP.alive) { S.wait = S.friend.name; UI.part(`WAITING FOR ${S.friend.name.toUpperCase()}`); } }
      for (const P of S.players) if (!P.me && P.go && t >= P.go) { const g = P === S.guest; P.go = 0; if (g) launch(E, P, P.hand.position, { T: 0.42, arc: 0.12 }); else launch(E, P, a1.set(P.aim.x * 0.3 + 0.5 * (LANE[P.key] - 1.4), 1.15, 4.6), { T: 0.3, arc: 0.12 }); }
    }
    minds(rdt); for (const P of S.players) { if (S.walking && P.me) { S.wz -= dt * WALK.v; P.root.position.z = S.wz; H.at.copy(P.root.position); } if (!POD.on) pose(P, dt, t, rdt); fly(E, P, dt); }
    if (S.tell && S.shot === 'board' && S.st > 0.35 && S.phase !== 'aim' && !FA.bottom()) { H.sign(S.tell); S.tell = ''; }
    { const see = S.shot === 'aim' || S.shot === 'board'; S.col.classList.toggle('on', E.running && see && S.phase !== 'walk' && S.phase !== 'done' && !POD.on); if (!POD.on) for (const P of S.players) if (!P.me) P.root.visible = P === S.guest || !(V_().up && (see || S.shot === 'fly')); }
    S.players.forEach((P, i) => { if (P.root.visible && !POD.on) BL.set(i, P.root.position.x, P.root.position.y, P.root.position.z, 0.36, P.C.g.position.y * 3); else BL.hide(i); });
    for (const o of T) { if (!o.g.visible) continue; if (o.pop < 1) o.pop = Math.min(1, o.pop + rdt * 4.6); if (o.pulse > 0) o.pulse = Math.max(0, o.pulse - rdt * 0.9); const s = o.pop < 1 ? ease(o.pop) * (1 + 0.35 * Math.sin(Math.PI * o.pop)) : 1 + 0.07 * Math.abs(Math.sin(o.pulse * 9)) * o.pulse; o.g.scale.setScalar(Math.max(0.001, s)); }
    if (S.star > 0) { S.star = Math.max(0, S.star - rdt * 0.6); H.star.rotation.y = 0; } H.update(rdt, E.camera, me.fly && !me.fly.in ? me.fly.d.position : null); if (S.star > 0) H.star.rotation.y = S.star * S.star * 26;
    if (S.face) { S.face.auto(me.act === 'cheer' ? 'cheer' : me.act); S.face.update(Math.min(0.1, rdt)); const K = me.k, w = me.act === 'aim' && !POD.on && (S.shot !== 'last' || S.st > 0.55) || (me.act === 'throw' && me.at < REL) ? 1 : 0; K.lid += (w - K.lid) * (1 - Math.exp(-16 * rdt)); for (const [m, i] of S.lid) m.morphTargetInfluences[i] = Math.max(0, 0.92 * K.lid - S.face.eye); } FX.update(dt); FA.update(rdt);
    if (E.running && S.phase !== 'walk' && !POD.on && S.phase !== 'menu') UI.ride({ place: 1 + order().indexOf(me), of: S.players.length, pts: me.score, streak: me.streak, p: (S.qi + (me.landed ? 1 : 0)) / NQ, marks: S.marks }); else UI.ride(null);
    SND.music(E.running && !POD.on ? { streak: S.phase === 'walk' ? 5 : me.streak, slow: E.timeScale, ask: S.phase === 'aim' } : null); { const fr = !POD.on && FRONT[S.shot]; if (fr) { const P = S.shot === 'rival' ? S.guest || me : me; E.focusAt = null; E.sun.target.position.set(P.root.position.x, 0.8, P.root.position.z); E.sun.position.set(...fr).normalize().multiplyScalar(90).add(E.sun.target.position); } else (E.focusAt ||= new THREE.Vector3()).set(0, 1, S.walking ? me.root.position.z : 1.7); { const off = !!fr || S.shot === 'walk2'; if (S.fr !== off) { S.fr = off; for (const m of S.tower) m.castShadow = !off; } } } if (!POD.on) camera(E, rdt);
  },
  async podium(E) {
    S.phase = 'podium'; const L = order(); for (const P of S.players) { P.hand.visible = false; P.style = null; for (const d of P.darts) d.visible = false; } H.show('wild', { again: true }); SND.cheer(1); H.sign('');
    const R = (P) => ({ root: P.root, play: (w) => play(P, w === 'cheer' ? 'cheer' : w === 'sad' ? 'sad' : 'clap'), tick: (dt) => pose(P, dt, E.T) }); await POD.show(L.map((P) => ({ name: P.me ? 'Foxino' : P.name, R: R(P), me: P.me, val: `${P.score} pts`, face: P.D.head === 'bear' ? 'bruno' : P.D.head === 'hare' ? 'holly' : P.D.head }))); POD.hide(); cut(E, 'menu'); S.phase = 'menu'; home(); S.phase = 'end'; for (const P of S.players) play(P, 'stand', 0); H.show('calm');
  },
};
