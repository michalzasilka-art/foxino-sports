// HALFPIPE EXTREME (22 Dec 2026, Michal: "comepletly redo HalfPipe", "make it extreme make it actionate"): one run from the summit to the arena, evening gold to floodlit night.
// 17 questions, each one opens as he leaves the snow, in slow motion (Michal: "Ask the question once you jump, not before"); right = the trick, wrong or late = a slam.
// The course is data (models/hp3/course.json, made by blender/hp3/course.cjs), its maths hp3track.js, the world hp3world.js; cameras, tricks, slams, his line through the pipe and the
// four moments: hp3act.js (Coder 5); cards, light, effects, screens, music: Coder 3's kit. The games before it: halfpipe.js (?hp=sky, ?hp=old, and the class race).
// Tests: ?bot=2 all right, ?bot=wrong all wrong, ?bot=1 every fourth wrong, ?bot=idle no answers; &botms=2500 how long the bot thinks; &solo=1 without the others; &at=700 starts there.
import * as THREE_ from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { makeFastAsk } from '../toy/toyask.js?v=2';
import { WORLDS, toyWorld, applyToy, makeBlobs, makeShade } from '../toy/toykit.js?v=3';
import { makeToyFx } from '../toy/toyfx.js?v=3';
import { addSnow } from '../toy/toysnow.js?v=1';
import { makeTrack, sstep } from './hp3track.js?v=1';
import { bootsOn, carver } from './models/hp3/boots.js?v=1';
import { makeWorld, makeTrail } from './hp3world.js?v=1';
import { addMountain } from './hp3mountain.js?v=4';
import { addRavine } from './hp3ravine.js?v=1';
import * as ACTION from './hp3act.js?v=1';
import { makeUI } from './hp3ui.js?v=1';
import { makePodium } from './podium-hp3.js?v=1';
import { makeSound } from './hp3snd.js?v=1';

const QS = new URLSearchParams(location.search), COURSE_V = 1.2, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), mix = (a, b, t) => a + (b - a) * t, ORD = ['st', 'nd', 'rd', 'th'], TAU = Math.PI * 2;
const mulb = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const world = (n, alt) => (WORLDS[n] ? n : alt), GOLD = world('alps-gold', 'snow'), BLUE = world('alps-blue', 'snow'), NIGHT = world('alps-night', 'night');   // (Coder 3's three Alpine lights; until they are there the kit's snow and night)
const KITS = QS.get('kits') === '0' ? [] : [['arena', 'arena-kit.glb', 'arena-kit.json'], ['houses', 'hp3-houses.glb', 'hp3-village.json', 'hp3-houses'], ['train', 'hp3-train.glb', 'hp3-village.json', 'hp3-train'], ['church', 'hp3-church.glb', 'hp3-village.json', 'hp3-church'], ['trunk', 'hp3-trunk.glb', 'hp3-village.json', 'hp3-trunk'], ['crags', 'crags.glb', null], ['street', 'hp3-street.glb', 'hp3-village.json', 'hp3-street'], ['forest', 'hp3-forest.glb', 'hp3-village.json', 'hp3-forest']], KIT_V = 6;   // (the pieces of the Blender lanes; what is missing is drawn with my simple shapes)
const RIDER = { file: 'models/hp3/foxino-hp3.glb?v=3', old: 'models/foxino-snowrider.glb?v=5', h: 1.3 };   // (old: the clips that the new file does not have; not loaded any more as soon as hp3act.js says OWNCLIPS = true)
// the others: know = how often they know the word, lane = their side of the middle (- left), tint until their own models arrive (Blender E)
const OWNRIDERS = true;   // (Blender E's three in models/hp3; false = Foxinos in other jackets. The friend of a game for two rides as Holly, as in the Mountain Bike, so nobody mixes the two up)
const RIVALS = [{ name: 'Rob', file: 'models/hp3/rob-hp3.glb?v=2', h: 1.14, know: 0.5, lane: -1.3, end: [-2.4, 1.5], tint: 0x9fd0ff, slot: 0 }, { name: 'Bruno', file: 'models/hp3/bear-hp3.glb?v=2', h: 1.36, know: 0.6, lane: 1.3, end: [2, 0.5], tint: 0xffc07a, slot: 2 }, { name: 'Holly', file: 'models/hp3/hare-hp3.glb?v=2', h: 1.48, know: 0.72, lane: 1.3, end: [3.9, -1.5], tint: 0xf2a8e0, slot: 3 }];   // (end: where they stop beside him behind the finish)
const ONCE = { has: (n) => n !== 'rail_wait' && /^(land|pop|wobble|look_back|brake|wipeout|windup|slam|trick|rail_)/.test(n) };
const NEED = { right: 1.15, wrong: 0.8 }, SLAM = () => (ACTION.N && ACTION.N.slam && ACTION.N.slam.end) || 2;   // (seconds in the air after the answer; how long a slam takes until he rides again)
const S = { phase: 'menu', me: null, racers: [], q: null, log: [], pts: 0, clock: 0, time: 0 };
export const _S = S;
let THREE = THREE_, T = null, C = null, W = null, MT = null, ACT = null, PIPE = null, MOM = null, FA = null, FX = null, TW = null, SH = null, BL = null, TK = null, QL = [], TOTAL = 5.5, LAST = 0, _v = null, _w = null;
const _a = {}, _b = {}, FQ = new THREE_.Quaternion(), FE = new THREE_.Euler(0, 0, 0, 'YXZ');
function raceSeed() { if (QS.get('seed')) return +QS.get('seed') >>> 0; if (QS.get('party') === '1' || /^(host|join)$/.test(QS.get('mp') || '')) { const k = `${QS.get('mps') || ''}|${QS.get('mpr') || 0}|${QS.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; } return (Math.random() * 4294967295) >>> 0; }

// ---------- a rider on his board ----------
// root = where the board touches the snow, +Z = the way he rides, +Y = away from the snow; body = the group that hp3act.js turns in the tricks
let OLDCLIPS = null;
async function makeRider(E, def) {
  const own = !!def && OWNRIDERS, LD = () => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), g = await LD().loadAsync(own ? def.file : RIDER.file), sc = g.scene, more = ACTION.OWNCLIPS ? [] : (await (OLDCLIPS = OLDCLIPS || LD().loadAsync(RIDER.old).then((x) => x.animations).catch(() => []))).filter((c) => !g.animations.some((d) => d.name === c.name) && !/^carve/.test(c.name)), root = new THREE.Group(), body = new THREE.Group(); sc.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(sc), k = (own ? def.h : RIDER.h) / Math.max(0.1, bx.max.y - bx.min.y);
  sc.scale.setScalar(k); sc.rotation.y = -Math.PI / 2; body.add(sc); root.add(body); E.scene.add(root);   // (in the file he looks to +Z and the nose of the board to +X: turned, so that he stands sideways and the nose points down the hill)
  const me = !def; sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = me; if (!me) o.userData.noCast = true; o.receiveShadow = false; o.frustumCulled = false; if (def && !own) { o.material = o.material.clone(); o.material.color.set(def.tint); } }); applyToy(sc, { cast: me ? undefined : false });
  const mixer = new THREE.AnimationMixer(sc), acts = {}; for (const c of [...g.animations, ...more]) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const boots = bootsOn(sc, THREE), steer = acts.carve_right ? carver(acts) : () => 0;
  const R = { root, body, sc, mixer, acts, own: 0, cur: '', curT: 0, dur: (n) => (acts[n] ? acts[n].getClip().duration : 1.2),
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return; if (name === R.cur && !ONCE.has(name)) { a.timeScale = speed; a.paused = false; return; } const old = acts[R.cur]; a.reset(); a.enabled = true; a.timeScale = speed; a.setEffectiveWeight(1); a.play(); if (old && old !== a) a.crossFadeFrom(old, Math.max(0.001, fade), false); R.cur = name; R.curT = 0; },
    busy() { const a = acts[R.cur]; return !!a && ONCE.has(R.cur) && a.time < a.getClip().duration - 0.04; } };
  R.face = E.faceRig && !own ? E.faceRig(sc) : null; if (R.face && !R.face.ok) R.face = null; R.smile = (t) => { if (R.face) R.face.smile(t); };
  R.tick = (dt) => { steer(R.own, dt, (R.cur !== 'ride' && ONCE.has(R.cur)) || /^(grab|boardslide|noseslide|press|shifty)/.test(R.cur)); mixer.update(dt); boots(); R.curT += dt; if (R.face) { R.face.auto(R.cur); R.face.update(Math.min(0.1, dt)); } };
  R.play('stance_idle', 0); return R;
}

// ---------- the ride: one step, the same rules for all four ----------
// st: s, off (metres beside the carving line), d, v, y, lean, pitch, yaw · air { J, f, u, T, ok, u0, liftU, lift } · rail = the same object while he slides · pipe = his place on the line
// through the pipe (hp3act.js), px = metres along it · fall { t } · streak
const newState = (o = {}) => ({ s: C.start.s, off: 0, d: 0, v: 0, y: 0, lean: 0, pitch: 0, yaw: 0, bankA: 0, air: null, rail: null, pipe: null, pt: 0, fall: null, fin: false, finT: 0, boostT: 0, streak: 0, res: {}, me: false, kmh: 0, px: -1, hit: -1, pk: 1, ...o });
const dAt = (st, s) => T.weave(s) + st.off;
const airY = (A, u) => { let y = A.path ? A.path(u) : A.f.y(u); if (A.lift && u > A.liftU) { const w = (u - A.liftU) / Math.max(1e-6, 1 - A.liftU); y += 4 * A.lift * w * (1 - w); } return y; };
function jumpOff(st, J, ev) { const f = T.flight(J), beside = J.kind === 'rail' && !st.me; let g = f; if (beside && J.id !== 'q6') { const y0 = T.ride(J.lip - 0.001), y1 = T.ride(J.landS), H = f.H; g = { ...f, y: (u) => y0 + (y1 - y0) * u + 4 * H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * H * (1 - 2 * u)) / f.T, mode: () => 'air' }; }   // (the trunk and the handrail are his: the others fly beside them)
  st.air = { J, f: g, u: 0, u0: 0, t: 0, T: 0, ok: J.noQ ? true : null, plain: !!J.noQ, liftU: 0, lift: 0, more: !!J.big, off0: st.off, offTo: !st.me && J.kind === 'rail' ? Math.sign(st.off || 1) * (J.id === 'q6' ? 2.3 : 1.95) : st.off, oks: [] }; if (J.kind === 'rail' && !J.noQ) st.rail = st.air; ev('takeoff', st.air); }   // (st.rail: from the lip to the landing, as long as it goes well)
function land(st, A, ev) { st.air = null; st.rail = null; if (!A.pipe) { st.s = A.f.s1; st.v = Math.min(Math.max(st.v, 12), 19); } if (A.ok === false) { st.fall = { t: 0, J: A.J, pipe: !!A.pipe }; st.streak = 0; ev('slam', A); } else ev('land', A); }
function step(st, dt, vt, ev) {
  st.boostT = Math.max(0, st.boostT - dt); if (st.stand) { st.v = 0; return; }
  if (st.fall) { const F = st.fall; F.t += dt; if (F.t >= SLAM()) { st.fall = null; ev('up', F); } }
  // ---- in the pipe: along Coder 5's line (px = metres along it; in a flight it runs evenly with the time) ----
  if (st.pipe) {
    const A = st.air; let k = 1; if (A) { A.t += dt; A.u = Math.min(1, A.u + dt / (A.T || A.f.T)); st.px = mix(A.J.x0, A.J.x1, A.u); k = A.T ? A.f.T / A.T : 1; if (A.u >= 1) land(st, A, ev); }
    else { const J = C.jumps.find((x) => x.kind === 'pipe' && x.hit > st.hit), sp = Math.max(2, PIPE.speed(st.px)); k = st.hold || 1; if (st.fall) k *= J ? cl((J.x0 - st.px) / sp / Math.max(0.1, SLAM() - st.fall.t + 0.12), 0.25, 1) : 0.8; st.pk += (1 - st.pk) * ease(3, dt); st.px += sp * dt * k * st.pk;   // (after a slam he is on his feet again before the next wall)
      if (J && st.px >= J.x0) { st.px = J.x0; st.hit = J.hit; if (st.fall) { st.fall = null; ev('up', {}); } st.air = { J, pipe: true, f: T.flight(J), u: 0, u0: 0, t: 0, T: 0, ok: null, liftU: 0, lift: 0, off0: 0, offTo: 0, oks: [] }; ev('takeoff', st.air); } }
    if (st.px >= PIPE.length - 0.05) { const p = st.pipe; st.s = p.s; st.off = p.d - T.weave(p.s); st.v = cl(p.v || 17, 12, 20); st.pipe = null; st.air = null; ev('out'); }
    else { const p = st.pipe = PIPE.at(st.px, st.pipe); st.s = p.s; st.d = p.d; st.v = p.v * k; st.y = p.y; st.lean = p.lean || 0; return; } }
  if (st.air) { const A = st.air, f = A.f; A.t += dt; const u0 = A.u; A.u = Math.min(1, A.u + dt / (A.T || f.T)); if (A.more && A.u >= 0.5) { A.u = Math.max(0.5, Math.min(A.u, 0.52)); A.more = false; A.half = true; A.T = 0; A.u0 = 0.5; if (A.ok != null || !st.me) A.oks[0] = A.ok; A.ok = null; ev('second', A); }
    st.s = f.s0 + f.D * A.u; st.v = f.D / (A.T || f.T); st.off = mix(A.off0, A.offTo, sstep(0, 0.16, A.u)); if (A.side) st.off += A.side * sstep(A.liftU, A.liftU + 0.25, A.u);
    const m = f.mode(A.u) === 'rail' && A.ok !== false; if (m && !A.on) { A.on = true; ev('rail', A); } else if (!m && A.on) { A.on = false; if (A.ok !== false && f.mode(u0) === 'rail') ev('off', A); } if (A.ok === false) st.rail = null;   // (A.on: the board touches the rail)
    if (A.u >= 1) { const o = st.off; land(st, A, ev); st.off = o; } }
  else {
    if (st.fall) { const t = st.fall.t, want = t < 0.95 ? 7 : t < 1.4 ? 3.2 : 8; st.v += (want - st.v) * ease(t < 0.95 ? 3.4 : 6, dt); } else st.v += (vt - st.v) * ease(vt < st.v ? 1.6 : st.s < 30 ? 1.6 : 2.4, dt);
    const s0 = st.s; st.s += st.v * dt;
    if (PIPE && s0 < C.pipe.in && st.s >= C.pipe.in) { if (st.fall) { st.fall = null; ev('up', {}); } st.px = Math.max(0, PIPE.xOf(st.s)); st.hit = -1; st.pk = cl(st.v / 16.5, 0.35, 1.1); st.offIn = dAt(st, st.s); st.in = 0; st.pipe = PIPE.at(st.px, {}); st.d = st.pipe.d; st.y = st.pipe.y; ev('in'); return; }
    for (const J of C.jumps) if (J.kind !== 'pipe' && s0 < J.lip && st.s >= J.lip) { if (st.fall) { st.fall = null; ev('up', {}); } st.s = J.lip; jumpOff(st, J, ev); break; } }
  const A = st.air; st.d = dAt(st, st.s); st.y = A ? airY(A, A.u) : T.ride(st.s, st.d);
}
// the tricks until Coder 5's list is there: three for every level of the streak, never more than 1080
const TR = { jump: [['METHOD', 0, 0, 0, 'method'], ['INDY GRAB', 0, 0, 0, 'indy'], ['360 MELON', 1, 0, 0, 'melon'], ['BACKFLIP', 0, 1, 0, 'indy'], ['540 MUTE', 1.5, 0, 0, 'mute'], ['FRONTFLIP', 0, -1, 0, 'nose'], ['720 STALEFISH', 2, 0, 0, 'stale'], ['CORK 720', 2, 0, 1, 'japan'], ['BACKSIDE 720', -2, 0, 0, 'melon'], ['CORK 900', 2.5, 0, 1, 'melon'], ['DOUBLE BACKFLIP', 0, 2, 0, 'indy'], ['RODEO 720', -2, 0, 1, 'nose'], ['CORK 1080', 3, 0, 1, 'japan'], ['BACKSIDE 1080', -3, 0, 0, 'mute'], ['DOUBLE CORK', 2, 0, 1, 'method']],
  rail: [['BOARDSLIDE', 90, 'boardslide'], ['NOSESLIDE', 90, 'noseslide'], ['50-50 PRESS', 0, 'press'], ['TAILSLIDE', -90, 'noseslide'], ['LIPSLIDE', -90, 'boardslide'], ['NOSE PRESS', 0, 'press']] };
const trickAt = (J, streak, n) => { if (ACTION.trickAt) return ACTION.trickAt(J, streak, n); if (J.kind === 'rail') { const r = TR.rail[(Math.min(1, streak >> 1) * 3 + n) % 6]; return KEPT[r[0]] || (KEPT[r[0]] = { name: r[0], spin: 0, flip: 0, cork: 0, rail: r[2], railYaw: r[1], clip: 'grab_indy' }); } return TR.jump[Math.min(4, J.big ? Math.max(2, streak) : streak) * 3 + n % 3]; }, KEPT = {}, nameOf = (t) => (Array.isArray(t) ? t[0] : t && t.name) || null;
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
function pose(st, R, dt, snap) {
  if (st.pipe) { const p = st.pipe; R.own = st.air || st.fall ? 0 : p.own || 0; st.tiltS = 0; R.root.position.copy(p.pos); R.root.quaternion.copy(p.quat); st.in = Math.min(1, (st.in ?? 0) + dt * 2.2); if (st.in < 1) { const k = sstep(0, 1, st.in), h = T.heading(p.s), e = (st.offIn || 0) * (1 - k); if (st.q0) R.root.quaternion.slerpQuaternions(st.q0, p.quat, k); R.root.position.x -= Math.cos(h) * e; R.root.position.z += Math.sin(h) * e; } _v.set(0, 0, 1).applyQuaternion(p.quat); st.yaw = Math.atan2(_v.x, _v.z); st.pitch = Math.asin(cl(_v.y, -1, 1)); st.up = _w.set(0, 1, 0).applyQuaternion(p.quat).clone(); return; }
  st.in = 0; const s = st.s, A = st.air, e = 0.5, at = (q) => (st.stand ? st.off : dAt(st, q)); T.pos(s - e, at(s - e), _a); T.pos(s + e, at(s + e), _b); const yaw = Math.atan2(_b.x - _a.x, _b.z - _a.z); st.yaw = snap ? yaw : st.yaw + wrap(yaw - st.yaw) * ease(16, dt);
  const h = (q) => { T.pos(q - 0.6, at(q - 0.6), _a); T.pos(q + 0.6, at(q + 0.6), _b); return Math.atan2(_b.x - _a.x, _b.z - _a.z); }, k = wrap(h(s + 1.8) - h(s - 0.6)) / 2.4, bank = A || st.stand ? 0 : -Math.atan(T.bank(s)), carve = A || st.fall || st.stand ? 0 : -cl(Math.atan(st.v * st.v * k / 9.8), -1.05, 1.05); st.bankA = bank;   // (k = curvature, + = to the left. He lies into the bend; where the snow is banked it already does half of it)
  const lean = bank + (carve - bank) * 0.62; st.lean += ((A ? 0 : lean) - st.lean) * (snap ? 1 : ease(A ? 5 : 9, dt)); st.tiltS = (st.tiltS || 0) + ((A ? 0 : bank) - (st.tiltS || 0)) * (snap ? 1 : ease(A ? 5 : 12, dt)); R.own = A || st.fall || st.stand ? 0 : carve - bank;   // (the figure gets only the slope of the snow; how far he lies over is in the carve clips)
  const pg = st.stand ? 0 : A ? Math.atan2(A.path ? (airY(A, Math.min(1, A.u + 0.02)) - airY(A, Math.max(0, A.u - 0.02))) / (0.04 * A.f.T) : A.f.dy(A.u), Math.max(6, A.f.v)) * 0.9 : Math.atan2(T.ride(s + 0.55, at(s + 0.55)) - T.ride(s - 0.55, at(s - 0.55)), 1.1); st.pitch += (pg - st.pitch) * (snap ? 1 : ease(A ? 9 : 20, dt));
  T.pos(s, at(s), _a); R.root.position.set(_a.x, st.y, _a.z); R.root.rotation.set(-st.pitch, st.yaw, st.tiltS, 'YXZ'); st.q0 = R.root.quaternion.clone(); st.p0 = st.y; st.up = null;
}
// what his body does on the snow; in the air, at a landing and in a slam hp3act.js has him (ACT.owns)
function clips(st, R) {
  if (S.phase === 'menu' || S.phase === 'start') { if (R.cur !== 'stance_idle') R.play('stance_idle', 0.3); return; } if (st.fin && st.v < 9) { if (R.cur !== 'cheer' && R.cur !== 'brake') R.play('brake', 0.15); else if (R.cur === 'brake' && !R.busy()) R.play('cheer', 0.1); return; }
  if (st.air || st.fall || R.busy()) return; let want = 'ride'; if (st.pipe) want = st.pipe.seg === 'down' || st.pipe.seg === 'flat' ? 'pump' : 'ride'; else { const J = C.jumps.find((j) => j.kind !== 'pipe' && st.s > j.lip - 7.5 && st.s < j.lip); if (J && J.lip - st.s < st.v * 0.24 && J.kind !== 'rail') want = 'pop'; else want = J ? 'crouch' : st.pitch < -0.5 ? 'steep' : st.v > 20.5 && Math.abs(R.own) < 0.2 ? 'tuck' : 'ride'; }
  if (want !== R.cur && (R.curT > 0.22 || want === 'pop' || R.cur === 'stance_idle')) R.play(want, want === 'pop' ? 0.08 : 0.22, 1);
}

export default {
  id: 'halfpipe', blurb: '', bestKey: 'hp3run', bestShown: (s) => `${s} points`,   // (its own best score: the games before it keep theirs)
  look2: true, mood: 'toy-' + GOLD, light: { sky: 'day', skyYaw: 0.3, sunDir: [0.86, 0.30, 0.42], sun: 0xffe0b0, sunI: 2.5, hemiSky: 0xbfd6ff, hemiGround: 0x8a8fd0, hemi: 1.0, rim: 0xffe4c0, rimI: 0.5, exposure: 1.0, fog: [60, 330], fogColor: 0xe4f0ff, env: 0.4, flakes: 120, flakeA: 0.35 },
  async build(E, prog) {
    THREE = E.THREE; _v = new THREE.Vector3(); _w = new THREE.Vector3(); document.body.classList.add('mtb2', 'hp3'); if (!document.getElementById('hp3Css')) { const st = document.createElement('style'); st.id = 'hp3Css'; st.textContent = CSS; document.head.appendChild(st); }
    prog(5, 'Flying to the summit…'); C = await (await fetch(`models/hp3/course.json?v=${COURSE_V}`)).json(); T = makeTrack(C); TOTAL = C.ride.answer.total; QL = []; for (const J of C.jumps) if (J.qs) J.qs.forEach((q, i) => QL.push({ id: q.id, J, u0: q.u0, u1: q.u1, part: i })); else if (!J.noQ) QL.push({ id: J.id, J, u0: 0, u1: 1, part: 0 }); LAST = QL[QL.length - 1].J.landS;
    E.scene.traverse((x) => { if (x.isDirectionalLight && x.castShadow) S.sun = x; }); if (!E.sun) E.sun = S.sun;
    ACT = S.act = ACTION.makeAct(E, { T, C, low: LOW }); PIPE = ACT.pipe || null;
    prog(20, 'Grooming the snow…'); const FOGS = { [GOLD]: [70, 360], [BLUE]: [40, 260], [NIGHT]: [45, 270] }; TW = toyWorld(E, GOLD, { fog: FOGS[GOLD], fogs: FOGS, ahead: new THREE.Vector3(0, 0, 1) }); SH = makeShade(E); const kits = Object.fromEntries((await Promise.all(KITS.map(async ([n, glb, json, part]) => { try { const [g, i] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`models/hp3/${glb}?v=${KIT_V}`), json ? fetch(`models/hp3/${json}?v=${KIT_V}`).then((r) => r.json()) : { pieces: {} }]), pieces = i.pieces || i[part]; for (const p of Object.values(pieces)) if (p.box) [p.min, p.max] = p.box; return [n, { scene: g.scene, info: { ...i, pieces } }]; } catch (e) { console.warn('halfpipe: no kit', n, String(e).slice(0, 120)); return null; } }))).filter(Boolean)); W = await makeWorld(E, T, { low: LOW, shade: SH, kits, mountain: KITS.length > 0 }); if (KITS.length) MT = await addMountain(E, T, W, { low: LOW, part2: false, only: ['cornice', 'cliff-1', 'towers', 'crevasse', 'crags', 'helicopter', 'slabs', 'close', 'far'] }); await addRavine(E, T, W, { low: LOW, shade: SH });   /* (part 2 is Blender D's) */   ACT.solids = W.solids; TK = makeTrail(E, W.mats.ground, LOW ? [30, 16, 16, 16] : undefined); E.groundAt = null; E.drawDist = 1600;
    prog(60, 'Waxing the boards…'); const [me, ...rs] = await Promise.all([makeRider(E, null), ...(QS.get('solo') === '1' ? [] : RIVALS.map((r) => makeRider(E, r).catch(() => null)))]); S.me = me; S.racers = rs.map((R, i) => (R ? { R, def: RIVALS[i], name: RIVALS[i].name, st: null } : null)).filter(Boolean);
    if (/[?&]party=1/.test(location.search) && window.parent !== window && S.racers.length > 2) { const fr = S.racers[2]; fr.friend = true; fr.name = (QS.get('fname') || 'Friend').slice(0, 12); for (const r of S.racers) if (r !== fr) r.def = { ...r.def, lane: -1.3, end: r.def.lane > 0 ? [3.9, -1.5] : r.def.end }; }   // (two players: the friend takes Holly's place and has the right side for himself)
    FA = makeFastAsk(E, { total: QL.length, burst: 'drops', gap: 0 }); if (FA.warmFx) FA.warmFx(); FX = addSnow(makeToyFx(E, { low: LOW }), E, { low: LOW }); FX.warm(); BL = makeBlobs(E.scene, 4); S.ui = makeUI(E, { name: 'HALFPIPE' }); S.snd = makeSound(E); S.snow = S.snd.avalanche ? 'snow' : 'earth';
    MOM = ACTION.makeMoments ? await ACTION.makeMoments(E, { T, C, act: ACT, FX, snd: S.snd, low: LOW, find: W.find }) : null; S.marks = QL.map((Q) => cl((Q.J.lip + (Q.part ? 25 : 0)) / C.finish.s, 0, 1));
    { const s = C.finish.podium, p = T.pos(s, 0, {}); S.pod = makePodium(E, { x: p.x, y: T.ride(s, 0), z: p.z, yaw: T.heading(s) + Math.PI, FX, stump: W.arena && W.arena.podium }); }
    this.reset(E); window.HP3 = { S, T, C, W, MT, FA, FX, TW, SH, ACT, PIPE, MOM, QL }; prog(98, 'Ready to drop!');
  },
  all: () => [[S.st, S.me], ...S.racers.map((r) => [r.st, r.R])],
  reset(E) {
    const seed = raceSeed(), rng = mulb(seed), at = +(QS.get('at') || 0); if (FA) FA.reset(); if (FX) FX.clear(); if (S.pod) S.pod.hide(); W.reset(); ACT.reset(); if (MOM) MOM.reset(); Object.assign(S, { phase: 'menu', q: null, qn: 0, pts: 0, clock: 0, time: 0, race: 0, log: [], falls: 0, tricks: 0, camWas: 0, cam: null, light: 0, sprayT: 0, uT: 0, t3: 0, kmh: 0 });
    const h0 = T.ride(C.start.s) + C.start.up; S.st = newState({ off: C.start.slots[1], stand: true, y: h0, me: true }); for (const r of S.racers) { r.st = newState({ off: C.start.slots[r.def.slot], stand: true, y: h0 }); r.pts = 0; r.side = 0; r.jit = rng() * 9; r.net = null; r.plan = Object.fromEntries(QL.map((Q) => [Q.id, rng() < r.def.know])); }
    if (at > 0) for (const [st, i] of this.all().map(([x], i) => [x, i])) { st.s = at + [0, 6, 12, -5][i]; st.stand = false; st.off = i ? RIVALS[i - 1].lane : 0; st.v = 15; if (i) st.s = Math.max(at - 5, st.s); }
    TK.reset(); TW.fadeTo(GOLD, 0.01); S.world = GOLD; W.tint(0); E.slow = 1; for (const [st, R] of this.all()) { R.body.rotation.set(0, 0, 0); R.body.position.set(0, 0, 0); if (!st.stand) step(st, 0, 0, () => {}); pose(st, R, 0, true); R.play('stance_idle', 0); R.root.visible = true; } this.camera(E, 0, true); E.snapCam();
  },
  menu() { S.phase = 'menu'; S.cam = null; },
  async run(E) {
    const at = +(QS.get('at') || 0); this.reset(E); S.phase = 'start'; S.t3 = 0; if (MOM && MOM.count) MOM.count(0); E.snapCam(); S.snd.start(); if (!at) for (const n of ['3', '2', '1']) { E.banner(n, '', 600); await E.wait(0.7); }
    E.banner('GO!', '', 900); S.phase = 'ride'; if (MOM && MOM.go) MOM.go(); S.snd.boost();
    if (!at) for (const [i, [st]] of this.all().entries()) { const D = C.start.land - C.start.s, y0 = st.y, y1 = T.ride(C.start.land), T0 = C.moments.heli.T, H = 0.35, J = { id: 'start', kind: 'jump', noQ: true, lip: C.start.s, landS: C.start.land }; st.stand = false; st.air = { J, start: true, plain: true, f: { T: T0 * [1, 0.92, 1.1, 1.02][i], D, H, s0: C.start.s, s1: C.start.land, v: D / T0, y: (u) => y0 + (y1 - y0) * u * u + 4 * H * u * (1 - u), dy: (u) => (2 * (y1 - y0) * u + 4 * H * (1 - 2 * u)) / T0, mode: () => 'air' }, u: 0, u0: 0, t: 0, T: 0, ok: true, liftU: 0, lift: 0, off0: st.off, offTo: i ? RIVALS[i - 1].lane * 1.1 : 0, oks: [] }; }   // (off the helicopter's skid)
    for (const Q of QL) { if (Q.J.lip < at) { S.qn++; continue; } await E.until(() => S.st.air && S.st.air.J === Q.J && S.st.air.u >= Q.u0 && (!Q.part || S.st.air.half)); await this.ask(E, Q); }
    await E.until(() => S.st.fin); S.snd.finish(this.place()); E.banner('FINISH!', `${S.pts} points`, 1900); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) { /* no sound */ }
    await E.until(() => S.st.v < 0.4); await E.wait(1.4); const place = this.place(); S.ui.result({ place, of: S.racers.length + 1, time: S.st.finT, tricks: S.tricks }); S.snd.stop(true); E.medalFor = () => [0, 3, 2, 1, 0][place] || 0;
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${place}${ORD[place - 1]} of ${S.racers.length + 1} · ${E.fmtTime(S.st.finT)} s` });
  },
  // a contest: the place goes by points
  order: () => [{ me: true, name: 'Foxino', pts: S.pts, st: S.st, R: S.me }, ...S.racers.map((r) => ({ name: r.name, pts: r.pts, st: r.st, R: r.R, r }))].sort((a, b) => b.pts - a.pts || (a.me ? -1 : b.me ? 1 : 0)),
  place() { return this.order().findIndex((o) => o.me) + 1; },
  podium(E) {
    S.phase = 'podium'; ACT.off(); const L = this.order().map((o) => ({ name: o.name, R: o.R, me: o.me, pts: o.pts, face: o.r && o.r.friend ? '/sports/snow/ui/mtb/head-hare.webp' : undefined })); for (const [st, R] of this.all()) { st.fall = st.air = st.rail = st.pipe = null; R.body.rotation.set(0, 0, 0); R.body.position.set(0, 0, 0); R.root.rotation.set(0, 0, 0); R.root.visible = true; } for (let i = 0; i < 4; i++) BL.hide(i); FX.clear(); TK.reset(); return S.pod.show(L);
  },
  // ---------- a question: it opens in the air. The flight sinks into slow motion, so slowly that he is over the highest point when his time is over ----------
  async ask(E, Q) {
    const st = S.st, A = st.air, q = S.q = { Q, t: 0 }; S.qn++; const L = { id: Q.id, s: +st.s.toFixed(1), at: +S.clock.toFixed(2), v: +st.v.toFixed(1) }; S.log.push(L); q.L = L;
    const r = await FA.ask({ how: 'tap', tag: `${S.qn} / ${QL.length}`, left: () => 1 - q.t / TOTAL }); q.res = r; r.late = !!r.timedOut || r.k == null || r.k < 0; L.answered = +q.t.toFixed(2); L.ok = r.ok; L.late = r.late; S.q = null; E.slow = 1; if (r.cancelled) return; st.res[Q.id] = r.ok; this.score(E, r); if (st.air !== A || !A) return;
    const end = A.more ? 0.5 : 1, left = Math.max(0.03, (end - A.u) * A.f.T), need = Math.max(left, r.ok ? (A.more ? 1.0 : NEED.right) : A.more ? 0.9 : NEED.wrong); A.ok = r.ok; A.oks[Q.part] = r.ok; A.T = A.f.T * need / left; A.liftU = A.u; L.u = +A.u.toFixed(3); L.air = +need.toFixed(2);
    if (r.ok) { st.streak++; S.tricks++; S.me.smile(1.4); if (!A.pipe && !A.more && !st.rail) A.lift = 0.5 + (need - left) * 0.9; ACT.on('answer', A); const word = nameOf(A.trick); if (word) setTimeout(() => { if (st.air === A) E.pop(word + '!', this.wordAt(E, 0.4), 'perfect'); }, 260); return; }
    st.rail = null; E.pop(r.late ? 'TOO SLOW!' : 'OOPS!', this.wordAt(E), 'bad'); st.streak = 0; S.falls += A.more ? 0 : 1; if (A.J.kind === 'rail') { const u0 = A.u, y0 = airY(A, u0), y1 = A.f.y(1), D = 1 - u0, H = 9.8 * need * need / 8 * 0.8; A.path = (u) => { const w = cl((u - u0) / D, 0, 1); return u < u0 ? A.f.y(u) : y0 + (y1 - y0) * w + 4 * H * w * (1 - w); }; A.side = 0.95; }   // (wrong on a rail: he slips off it and falls beside it)
    ACT.on('answer', A);
  },
  wordAt(E, more = 0) { const p = S.me.root.position.clone(); p.y += (innerWidth > innerHeight ? 1.5 : 2.2) + more; E.camera.updateMatrixWorld(); const v = p.clone().project(E.camera), top = Math.min(0.64, 1 - 200 / innerHeight); if (v.y > top) { v.y = top; p.copy(v.unproject(E.camera)); } return p; },
  score(E, r) { if (!r.ok || r.skipped) return; const run = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || 9) / 9)); S.pts += 100 + 50 * run + fast; },   // (a bigger streak is worth more, a fast answer a little)
  spray(p, k = 1) { if (FX.powder) FX.powder(p, Math.min(1.6, k)); else FX.dust(p, k, [0xffffff, 0xeaf3ff, 0xd4e4fa]); },
  // what happens to him on the way
  event(E, name, A) {
    const st = S.st, P = S.me.root.position; if ((name === 'takeoff' || name === 'second') && !A.plain) A.trick = trickAt(A.J, st.streak + (name === 'second' ? 1 : 0), name === 'second' ? 17 : A.J.q); if (name !== 'rail' && name !== 'off') ACT.on(name === 'takeoff' && st.rail === A ? 'rail' : name, A);   // (for his camera a slide begins at the lip)
    if (name === 'takeoff') { S.snd.takeoff(); this.spray(_v.set(P.x - Math.sin(st.yaw) * 1.2, P.y - 0.1, P.z - Math.cos(st.yaw) * 1.2), 0.45); }   // (behind him: the question opens now, nothing may cover him)
    else if (name === 'rail') { S.snd.hit(0.5); }
    else if (name === 'land') { const k = A.J.big ? 1.7 : A.plain ? 0.8 : 1.15; S.snd.land(k); S.snd.hit(A.J.big ? 1.3 : 0.9); this.spray(P, 1.3 * k); if (A.J.big && FX.snowCloud) FX.snowCloud(P, 0.8); if (!A.plain) { st.boostT = 1.1; S.snd.boost(); if (A.J.big) E.pop('STOMPED IT!', this.wordAt(E), 'perfect'); } const L = S.log.find((x) => x.id === A.J.id); if (L) L.land = +S.clock.toFixed(2); }
    else if (name === 'slam') { (S.snd.crash || S.snd.land)(1); S.snd.hit(1); this.spray(P, 2.4); if (FX.snowCloud) FX.snowCloud(P, 1); try { navigator.vibrate && navigator.vibrate([50, 40, 90]); } catch (e) { /* no motor */ } }
    else if (name === 'up') { S.snd.land(0.5); this.spray(P, 1); }
  },
  // the speed he aims for
  target(st) {
    const P = C.ride.pace, s = st.s; if (st.fin) return Math.max(0, (C.finish.stop - s) * 0.62); if (s < 10) return P.ridge; for (const J of C.jumps) if (J.kind !== 'pipe' && s > J.lip - 10 && s < J.lip) return J.right.D ? J.right.D / J.right.T : (J.landS - J.lip) / J.right.T;   // (the last metres before a lip: the speed of the flight)
    if (s < 98) return P.face; if (s > 1130 && s < 1200) return P.inrun; if (s > 1112) return P.run; return st.boostT > 0 ? P.boost : s > 592 && s < 928 ? P.village : P.run;
  },
  update(E, dt, rdt) {
    if (!S.me || !S.st) return; const st = S.st; if (S.pod.on) { const s = C.finish.podium; S.pod.update(rdt); FA.update(rdt); FX.update(dt); TW.update(rdt); W.update(rdt, s); W.draw(s - 30, E.camera); S.snd.ride({ v: 0, leaves: 0 }); return; } S.uT += dt; S.ts = (S.ts || 0) + rdt; const q = S.q, riding = S.phase === 'ride' || S.phase === 'done';
    if (S.phase === 'ride' && q && !q.res) { q.t += rdt; const left = Math.max(0.05, TOTAL - q.t), a = q.Q.u0, b = q.Q.u1, u1 = a + (b - a) * ((ACT.N && ACT.N.creep) || 0.6); if (st.air) E.slow = ACT.slow(st, left, u1); if (q.t >= TOTAL) FA.pass(-1); } else if (S.phase === 'ride') E.slow = MOM && MOM.slow ? MOM.slow : 1;
    for (const r of S.racers) if (r.friend && S.phase !== 'menu') this.friendFrom(E, r, rdt);
    if (S.phase === 'start') { S.t3 += rdt; if (MOM && MOM.count) MOM.count(S.t3); } if (MOM) MOM.update({ st, phase: S.phase, others: S.racers.map((r) => r.st) }, dt, rdt); else this.plainMoments(dt);
    if (riding) { S.race += dt; if (!st.fin) { S.clock += rdt; S.time += dt; } const w0 = T.part(st.s).id, px = S.me.root.position.clone(); step(st, dt, this.target(st), (n, A) => this.event(E, n, A)); const w1 = T.part(st.s).id; if (w1 !== w0) { S.ui.part(C.parts[w1 - 1].name); S.log.push({ part: w1, at: +S.clock.toFixed(2) }); }
      if (!st.air && !st.pipe && !st.fall) st.off += (0 - st.off) * ease(1.4, dt); if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; S.phase = 'done'; } for (const r of S.racers) this.rival(E, r, dt); void px; }
    for (const [x, R] of this.all()) { const r = S.racers.find((q) => q.st === x); if (r && r.net && r.net.on) { this.friendPose(r, dt); R.tick(dt); continue; } pose(x, R, dt); clips(x, R); if (x === st) ACT.body(st, R, dt, rdt); else this.rivalBody(x, R, dt, rdt); R.tick(dt); }
    { const v = S.phase === 'ride' && dt > 1e-5 ? S.me.root.position.distanceTo(S.lastP || S.me.root.position) / dt : st.v; if (v < 60) S.kmh += (v * 3.6 - S.kmh) * ease(4, rdt); (S.lastP = S.lastP || new THREE.Vector3()).copy(S.me.root.position); st.kmh = S.kmh; }
    FA.update(rdt); this.fx(E, dt, rdt); this.camera(E, rdt, false); const e = S.cam && S.cam.behind ? S.cam.behind : 0; W.update(rdt, st.s, S.me && S.me.root.position); W.draw(st.s - e, E.camera); if (TK && W.mats.deck) TK.mesh.material = st.s > 944 ? W.mats.deck : W.mats.ground;
    for (const r of S.racers) { const d = r.st.s - st.s, m = S.phase === 'menu' || S.phase === 'start'; r.R.root.visible = m || st.fin || (d > -14 && d < 150 && !ACT.covers(r.R.root.position) && !(r.friend && (st.pipe || S.q) && r.R.root.position.distanceTo(S.me.root.position) < 1.3)); } this.hud(E);
  },
  // ---------- two players: the friend's phone sends where he is, how he lies in the air and his clip six times a second; here he follows a third of a second later, smoothly.
  // Each phone has its own slow motion, so he is simply where his own phone says; on this phone he keeps to the right of the line
  packet(E, p) { const st = S.st, R = S.me, r = (v, k = 1000) => Math.round(v * k) / k, P = R.root.position, Q = R.root.quaternion, B = R.body; return { p, v: `${S.pts}`, s: r(st.s, 100), vv: r(st.v, 10), ts: r(S.ts || 0), fin: st.fin, finT: r(st.finT, 100), pts: S.pts, right: E.right, P: [P.x, P.y, P.z].map((x) => r(x)), Q: Q.toArray().map((x) => r(x)), B: B.quaternion.toArray().map((x) => r(x)), b: B.position.toArray().map((x) => r(x)), c: R.cur, ct: R.acts[R.cur] ? r(R.acts[R.cur].time, 100) : 0, a: !!(st.air || st.pipe) }; },
  friendFrom(E, r, rdt) { const f = E.friend; if (!f || !f.P || f.ts == null) return; const N = r.net = r.net || { L: [], t: f.ts - 0.4, on: false }, L = N.L; if (!L.length || L[L.length - 1].ts !== f.ts) { if (L.length && f.ts < L[L.length - 1].ts) L.length = 0; L.push({ ...f }); if (L.length > 12) L.shift(); } const want = L[L.length - 1].ts - 0.32; if (Math.abs(want - N.t) > 1.5) N.t = want; N.t += rdt + (want - N.t) * ease(1.2, rdt); while (L.length > 2 && L[1].ts <= N.t) L.shift(); N.on = true; const a = L[0], b = L[1] || a, k = N.k = b === a ? 1 : cl((N.t - a.ts) / Math.max(0.01, b.ts - a.ts), 0, 1.15), st = r.st; st.s = mix(a.s, b.s, k); st.v = b.vv; st.stand = false; st.fin = !!b.fin; st.finT = b.finT; r.pts = b.pts; st.far = b.a; },
  friendPose(r, dt) { const L = r.net.L, a = L[0], b = L[1] || a, k = r.net.k, R = r.R, st = r.st, P = R.root.position; P.set(mix(a.P[0], b.P[0], k), mix(a.P[1], b.P[1], k), mix(a.P[2], b.P[2], k)); R.root.quaternion.fromArray(a.Q).slerp(FQ.fromArray(b.Q), Math.min(1, k)); R.body.quaternion.fromArray(a.B).slerp(FQ.fromArray(b.B), Math.min(1, k)); R.body.position.fromArray(a.b).lerp(_w.fromArray(b.b), Math.min(1, k)); const near = sstep(14, 5, Math.abs(st.s - S.st.s)) * (S.st.s > C.pipe.in - 20 && S.st.s < C.pipe.out ? 0 : 1); st.sideX = (st.sideX || 0) + (near - (st.sideX || 0)) * ease(3, dt); const h = T.heading(st.s); P.x -= Math.cos(h) * 1.35 * st.sideX; P.z += Math.sin(h) * 1.35 * st.sideX; { const g = st.s - S.st.s, inP = S.st.s > C.pipe.in - 4 && S.st.s < C.pipe.out && st.s > C.pipe.in - 4; if (!inP || Math.abs(g) > 3.2) st.lead = 0; else if (!st.lead) st.lead = g > 0 ? 1 : -1; const to = st.lead ? st.lead * 3.2 - g : 0; st.ahead = (st.ahead || 0) + (to - (st.ahead || 0)) * ease(st.lead ? 9 : 3, dt); if (Math.abs(st.ahead) > 0.01) { P.x += Math.sin(h) * st.ahead; P.z += Math.cos(h) * st.ahead; P.y += T.y(st.s + st.ahead) - T.y(st.s); } } st.d = 1.35 * st.sideX;   // (in the pipe both ride one line: there he is shown 3 m ahead or behind, never inside the other)
    st.y = P.y; if (R.cur !== b.c) { R.play(b.c, 0.15, 1); if (R.acts[b.c]) R.acts[b.c].time = b.ct; } },
  // until Coder 5's moments are there: the helicopter's rotor turns and it banks away, the train runs under him
  plainMoments(dt) { ACT.view = S.phase === 'ride' && S.race < 2 && S.st.s < 20 ? { w: 1 - sstep(0.75, 1.9, S.race), az: 152, el: 4, share: 0.24, ls: 0.3, fov: 58, level: true, y: -0.1 } : null; const h = W.find('helicopter'), r = W.find('Rotor'), t = W.find('train'), s = S.st.s, M = C.moments; if (r) r.rotation.y += dt * 26; if (h) { const x = S.phase === 'ride' ? S.race : 0, p = T.pos(M.heli.s - x * x * 2, -x * x * 5, {}); h.position.set(p.x, T.ride(M.heli.s) + M.heli.up + x * x * 1.6, p.z); h.rotation.z = Math.min(0.5, x * 0.3); h.visible = x < 6; } if (t) { const d = M.train.k * (s - M.train.s), p = T.pos(M.train.s, d, {}); t.position.x = p.x; t.position.z = p.z; } },
  fx(E, dt, rdt) {
    const st = S.st, P = S.me.root.position, on = !st.air && !st.fall && st.v > 5 && (S.phase === 'ride' || S.phase === 'done'), surf = st.pipe ? (st.air ? 'air' : 'snow') : st.air ? (st.air.on ? st.air.J.rail.on : 'air') : T.surface(st.s), own = S.snow === 'snow', o = own ? (surf === 'snow' && st.s > 14 && st.s < C.powderTo ? 'powder' : surf) : surf === 'air' ? 'air' : surf === 'wood' || surf === 'steel' ? 'wood' : 'earth', dig = on ? cl(Math.abs(st.lean) / 0.7, 0, 1) : 0;
    if (S.snd.wind) S.snd.wind(mix(0.8, 0.3, sstep(120, 560, st.s)) * (S.phase === 'menu' ? 0.7 : 1)); S.snd.ride({ v: st.v, on: o, brook: st.s > 340 && st.s < 480 ? 0.7 : 0, leaves: 0, slow: E.timeScale ?? E.slow, dig }); if (S.phase === 'ride') { S.snd.music({ streak: Math.max(0, E.combo || 0), slow: E.timeScale ?? E.slow, kmh: S.kmh, ask: !!(S.q && !S.q.res) }); S.snd.crowd(Math.max(sstep(940, 970, st.s) * (1 - sstep(1110, 1140, st.s)) * 0.6, sstep(1160, 1200, st.s))); }
    // the edge cuts on the inner side of the bend and throws the snow to the outside, a little backwards; in the powder also straight on; at the stop a whole wall
    { const sn = Math.sin(st.yaw), cs = Math.cos(st.yaw), sd = Math.sign(st.lean) || 1; if (on && FX.spray) { const pow = st.s < C.powderTo && st.s > 14, k = st.fin && st.v > 5 ? 1.3 : Math.max(pow ? 0.5 : 0.3, dig) * sstep(4, 11, st.v); _v.set(P.x - sn * 0.35 - cs * sd * 0.14, P.y + 0.06, P.z - cs * 0.35 + sn * sd * 0.14); FX.spray(_v, _w.set(cs * sd * (0.25 + dig) - sn * 0.6, 0.5, -sn * sd * (0.25 + dig) - cs * 0.6), k); }
      if (st.rail && st.rail.on && st.rail.J.rail.on === 'steel' && FX.sparks) FX.sparks(_v.set(P.x - sn * 0.5, P.y, P.z - cs * 0.5), _w.set(-sn, 0.4, -cs), 1); if (FX.crystals) FX.crystals(S.phase === 'menu' ? 0.4 : S.light > 1.5 ? 1 : S.light > 0.6 ? 0.4 : 0.6); }
    this.all().forEach(([x, R], i) => { const Q = R.root.position; R.sc.position.y += ((x.air || x.stand ? 0 : 0.034) - R.sc.position.y) * 0.4;   /* (the board lies on the floor of its groove, not in it) */ TK.at(i, Q, x.pipe ? R.root.quaternion : FQ.setFromEuler(FE.set(-(x.pitch || 0), x.yaw || 0, x.bankA || 0)), R.root.visible && !x.air && !x.fall && x.v > 1.5 && S.phase !== 'menu' && !T.inVoid(x.s) && !(x.stand), cl(Math.abs(x.lean || 0) / 0.6 + (x.fin ? 0.6 : 0), 0, 1)); }); TK.done();
    if (FX.speedLines) FX.speedLines(S.phase === 'ride' && !S.q && !st.fall ? sstep(15, 23, S.kmh / 3.6) : 0); const h = S.cam ? S.cam.yaw : st.yaw; TW.canopy(0); TW.ahead(_v.set(Math.sin(h), 0, Math.cos(h))); TW.push(P.x, st.y, P.z); TW.update(rdt); FX.update(dt); SH.update(P.x, P.z, Math.sin(h), Math.cos(h));
    // the light: gold, blue hour from the end of the ravine, floodlit night from the last roof
    const L = C.lights, w = st.s > L.nightFrom ? NIGHT : st.s > L.blueFrom ? BLUE : GOLD; if (w !== S.world) { const jump = S.world == null || S.clock < 0.5; S.world = w; TW.fadeTo(w, jump ? 0.01 : w === NIGHT ? 3.5 : 5); if (jump) S.light = -9; } const want = sstep(L.gold[1], L.blue, st.s) + sstep(L.nightFrom, L.night + 10, st.s); if (Math.abs(want - S.light) > 0.002) { S.light = S.light < 0 ? want : S.light + (want - S.light) * ease(1.5, rdt); W.tint(S.light); }
    this.all().forEach(([x, R], i) => { const Q = R.root.position; if (x.pipe || x.fall || (x.stand && !R.root.visible)) { if (!x.pipe || x.air) { BL.hide(i); return; } BL.set(i, Q.x, Q.y, Q.z, 0.8, 0, x.up || undefined); return; } const V = T.inVoid(x.s), y = V || (x.air && x.air.on) ? -999 : T.ride(x.s, x.stand ? 0 : x.d); if (y < -900) { BL.hide(i); return; } const g = (T.ride(x.s + 0.6, x.d) - T.ride(x.s - 0.6, x.d)) / 1.2, b = T.bank(x.s), a = T.heading(x.s), n = _w.set(-g * Math.sin(a) + b * Math.cos(a), 1, -g * Math.cos(a) - b * Math.sin(a)).normalize(); BL.set(i, Q.x, y, Q.z, 0.85, Math.max(0, Q.y - y), n); });
  },
  // ---------- the others: the same steps and the same jumps, their own answers. Who has more points rides ahead of him, who has fewer behind; who is close in points fights beside him ----------
  rival(E, r, dt) { if (r.friend) return;
    const st = r.st, me = S.st, L = this.order(), i = L.findIndex((o) => o.r === r), m = L.findIndex((o) => o.me), n = m - i, tight = (me.s > 850 && me.s < 1134) || C.jumps.some((J) => J.kind === 'rail' && me.s > J.lip - 34 && me.s < J.landS), sw = Math.sin(S.race * 0.55 + r.jit);
    let gap = n > 0 ? (tight ? 9 * n : 3.2 + 6 * (n - 1) + 1.6 * sw) : (tight ? 8.5 * n : -1.6 + 5.5 * (n + 1) + 1.2 * sw); if (S.race < 9) gap = [4, 9.5, 14][S.racers.indexOf(r)] * sstep(0, 5, S.race);   // (the first seconds: they shoot down the face in front of him)
    if (me.fin) gap = -1e3; const ds = st.s - me.s, e = gap - ds; let vt = st.fin ? Math.max(0, (C.finish.stop + r.def.end[1] - st.s) * 0.62) : me.fin ? 18 : cl((me.air || me.fall ? (me.fall ? 12 : 17) : me.v) + e * 0.55, 7, 27);
    // the side he takes: his own, unless somebody rides there within five metres (also one who has just fallen); two on one side keep four metres
    const own = r.def.lane, side = r.side || own, full = (d) => { let k = d === own ? 0 : 0.6; if (d !== side) for (const [o] of this.all()) if (o !== st && (o === me || S.racers.some((x) => x.friend && x.st === o)) && Math.abs(o.s - st.s) < 5) k += 20;   /* (never across the player's nose) */ for (const x of S.racers) if (x !== r) { const g = Math.abs(x.st.s - st.s); if (g < 6 && Math.abs((x.side || x.def.lane) - d) < 1) k += 6 - g; } return k + (d === side ? 0 : 0.8); }; r.side = full(-side) < full(side) ? -side : side;
    for (const x of S.racers) if (x !== r && Math.abs((x.side || x.def.lane) - r.side) < 1) { const g = x.st.s - st.s; if (g > 0 && g < 4.2) vt = Math.min(vt, x.st.v - (4.2 - g) * 3); }
    st.hold = 1; if (st.pipe) for (const [o] of this.all()) if (o !== st && o.pipe) { const g = o.px - st.px; if (g > 0 && g < 8) st.hold = Math.min(st.hold, g < 2.5 ? 0.08 : g < 4.5 ? 0.4 : 0.72); }   // (in the pipe all ride one line, 8 metres apart)
    if (PIPE && !st.pipe && !st.air && st.s < C.pipe.in && st.s > C.pipe.in - 12) for (const [o] of this.all()) if (o !== st && o.pipe && o.px < 9) vt = Math.min(vt, 5);
    step(st, dt, vt, (name, A) => { if (name === 'takeoff' && !A.plain) { const ids = QL.filter((Q) => Q.J === A.J), ok = r.plan[ids[0].id]; if (!A.more) A.ok = ok; r.run = ok ? (r.run || 0) + 1 : 0; if (ok) r.pts += 100 + 50 * Math.min(9, r.run - 1) + 22; A.liftU = 0.15; A.trick = trickAt(A.J, Math.min(4, r.run), A.J.q + r.def.slot); } else if (name === 'second') { const ok = r.plan.q17; A.ok = ok; A.liftU = 0.55; r.run = ok ? (r.run || 0) + 1 : 0; if (ok) r.pts += 100 + 50 * Math.min(9, r.run - 1) + 22; } });
    if (!st.air && !st.pipe) { const w = st.s < C.pipe.in ? 1 - sstep(C.pipe.in - 34, C.pipe.in - 8, st.s) : sstep(C.pipe.out + 2, C.pipe.out + 24, st.s); st.off += ((st.fin ? r.def.end[0] : r.side * w) - st.off) * ease(st.fall ? 0.5 : w < 1 ? 4 : 2, dt); } if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; }
    // somebody comes very close all the same (a fall in front, two landings together): he makes room sideways, also in the air
    if (!st.pipe && !st.fin) for (const [o] of this.all()) { if (o === st || o.pipe || Math.abs(o.s - st.s) > 2.4 || Math.abs(o.y - st.y) > 1.8) continue; const e = st.off - o.off, g = 1.15 - Math.abs(e); if (g <= 0) continue; const to = (e ? Math.sign(e) : r.side || 1) * g * ease(6, dt), A = st.air; if (Math.abs(st.off + to) > 2.6) continue; st.off += to; if (A) { A.off0 += to; A.offTo += to; } }
  },
  rivalBody(st, R, dt, rdt) { if (ACT.bodyOf) ACT.bodyOf(st, R, dt, rdt); else { const A = st.air, G = R.body; if (A && !A.plain && A.ok) { const w = sstep(0.12, 0.85, A.u); G.rotation.set(0, w * TAU * (A.J.q % 2 ? 1 : -1), 0); } else if (st.fall || (A && A.ok === false)) { const t = st.fall ? 0.5 + st.fall.t / 2 : A.u * 0.5; G.rotation.set(TAU * sstep(0, 1, t), 0, 0); G.position.y = 0.4 * Math.sin(Math.PI * cl(t, 0, 1)); } else { G.rotation.set(0, 0, 0); G.position.set(0, 0, 0); } } },
  hud(E) {
    const st = S.st, riding = S.phase === 'ride' || S.phase === 'done'; E.hud(String(S.pts), riding ? `${T.part(st.s).name} · ${E.fmtTime(S.time)}` : 'HALFPIPE'); const p = cl(st.s / C.finish.s, 0, 1); E.progress(p); S.ui.ride(riding ? { place: this.place(), of: S.racers.length + 1, pts: S.pts, streak: E.combo, kmh: Math.round(S.kmh), p, others: S.racers.map((r) => ({ p: cl(r.st.s / C.finish.s, 0, 1), c: '#' + (r.def.tint).toString(16).padStart(6, '0') })), marks: S.marks } : null);
    if (S.phase !== 'menu') E.send(this.packet(E, p));
  },
  camera(E, rdt, snap) {
    const st = S.st, pt = innerWidth < innerHeight, P = S.me.root.position; if ((S.phase === 'menu' || S.phase === 'start') && st.stand) { ACT.off(); S.camWas = 0; S.cam = { yaw: T.heading(C.start.s), behind: 40, back: 0 }; const u = S.phase === 'start' ? Math.min(1, S.t3 / 2.1) : 0, h = T.heading(C.start.s), a = 0.32 - 0.7 * u, far = (pt ? 9.1 * cl(0.53 * innerHeight / innerWidth, 1, 1.2) : 6.2) - 1.6 * u, y = T.ride(C.start.s) + C.start.up, p = T.pos(C.start.s, pt ? -0.12 * (1 - u) : 0, {}); E.focusAt = null; E.cam(new THREE.Vector3(p.x + Math.sin(h + a) * far, y + 0.5 - 0.5 * u, p.z + Math.cos(h + a) * far), new THREE.Vector3(p.x, y + (pt ? 1.1 : 0.9), p.z), 3, 50); return; }   // (they stand on the skid of the helicopter, the Alps behind them)
    if (st.fin && st.v < 3) { ACT.off(); const h = st.yaw; E.cam(new THREE.Vector3(P.x + Math.sin(h) * 5.2 + Math.cos(h) * 1.6, P.y + 1.7, P.z + Math.cos(h) * 5.2 - Math.sin(h) * 1.6), new THREE.Vector3(P.x, P.y + 0.95, P.z), S.camWas === 2 ? 3 : 1e4, 50); S.camWas = 2; return; }   // (a cut, not a swing through him)
    S.cam = ACT.camera({ st, P, q: S.q, others: S.racers.map((r) => r.st), snap: snap || S.camWas !== 1 }, rdt); S.camWas = 1;
  },
};

const CSS = `
body.hp3 #startSub { display: none; }
`;
