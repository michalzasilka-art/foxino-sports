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
import { WORLDS, toyWorld, applyToy, makeBlobs, makeShade } from '../toy/toykit.js?v=1';
import { makeToyFx } from '../toy/toyfx.js?v=1';
import { makeTrack, sstep } from './hp3track.js?v=1';
import { makeWorld } from './hp3world.js?v=1';
import * as ACTION from './hp3act.js?v=1';
import { makeUI } from './mtb2ui.js?v=3';
import { makePodium } from './podium-mtb2.js?v=2';
import { makeSound } from './mtb2snd.js?v=2';

const QS = new URLSearchParams(location.search), COURSE_V = 1, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), mix = (a, b, t) => a + (b - a) * t, ORD = ['st', 'nd', 'rd', 'th'], TAU = Math.PI * 2;
const mulb = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const world = (n, alt) => (WORLDS[n] ? n : alt), GOLD = world('alps-gold', 'snow'), BLUE = world('alps-blue', 'snow'), NIGHT = world('alps-night', 'night');   // (Coder 3's three Alpine lights; until they are there the kit's snow and night)
const RIDER = { file: 'models/foxino-snowrider.glb?v=5', h: 1.3 };
// the others: know = how often they know the word, lane = their side of the middle (- left), tint until their own models arrive (Blender E)
const RIVALS = [{ name: 'Rob', know: 0.5, lane: -1.25, tint: 0x9fd0ff, slot: 0 }, { name: 'Bruno', know: 0.6, lane: 1.3, tint: 0xffc07a, slot: 2 }, { name: 'Holly', know: 0.72, lane: 1.3, tint: 0xf2a8e0, slot: 3 }];
const ONCE = new Set(['land', 'wipeout', 'wipeout_back', 'cheer', 'windup_spin', 'windup_flip', 'slam_air', 'slam_roll']);
const NEED = { right: 1.15, wrong: 0.8 }, SLAM = () => (ACTION.N && ACTION.N.slam && ACTION.N.slam.end) || 2;   // (seconds in the air after the answer; how long a slam takes until he rides again)
const S = { phase: 'menu', me: null, racers: [], q: null, log: [], pts: 0, clock: 0, time: 0 };
export const _S = S;
let THREE = THREE_, T = null, C = null, W = null, ACT = null, PIPE = null, MOM = null, FA = null, FX = null, TW = null, SH = null, BL = null, QL = [], TOTAL = 5.5, LAST = 0, _v = null, _w = null;
const _a = {}, _b = {};
function raceSeed() { if (QS.get('seed')) return +QS.get('seed') >>> 0; if (QS.get('party') === '1' || /^(host|join)$/.test(QS.get('mp') || '')) { const k = `${QS.get('mps') || ''}|${QS.get('mpr') || 0}|${QS.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; } return (Math.random() * 4294967295) >>> 0; }

// ---------- a rider on his board ----------
// root = where the board touches the snow, +Z = the way he rides, +Y = away from the snow; body = the group that hp3act.js turns in the tricks
async function makeRider(E, def) {
  const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(RIDER.file), sc = g.scene, root = new THREE.Group(), body = new THREE.Group(); sc.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(sc), k = RIDER.h / Math.max(0.1, bx.max.y - bx.min.y);
  sc.scale.setScalar(k); sc.rotation.y = -Math.PI / 2; body.add(sc); root.add(body); E.scene.add(root);   // (in the file he looks to +Z and the nose of the board to +X: turned, so that he stands sideways and the nose points down the hill)
  const me = !def; sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = me; if (!me) o.userData.noCast = true; o.receiveShadow = false; o.frustumCulled = false; if (def) { o.material = o.material.clone(); o.material.color.set(def.tint); } }); applyToy(sc, { cast: me ? undefined : false });
  const mixer = new THREE.AnimationMixer(sc), acts = {}; for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const R = { root, body, sc, mixer, acts, cur: '', curT: 0, dur: (n) => (acts[n] ? acts[n].getClip().duration : 1.2),
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return; if (name === R.cur && !ONCE.has(name)) { a.timeScale = speed; a.paused = false; return; } const old = acts[R.cur]; a.reset(); a.enabled = true; a.timeScale = speed; a.setEffectiveWeight(1); a.play(); if (old && old !== a) a.crossFadeFrom(old, Math.max(0.001, fade), false); R.cur = name; R.curT = 0; },
    busy() { const a = acts[R.cur]; return !!a && ONCE.has(R.cur) && a.time < a.getClip().duration - 0.04; } };
  R.face = E.faceRig ? E.faceRig(sc) : null; if (R.face && !R.face.ok) R.face = null; R.smile = (t) => { if (R.face) R.face.smile(t); };
  R.tick = (dt) => { mixer.update(dt); R.curT += dt; if (R.face) { R.face.auto(R.cur); R.face.update(Math.min(0.1, dt)); } };
  R.play('stance_idle', 0); return R;
}

// ---------- the ride: one step, the same rules for all four ----------
// st: s, off (metres beside the carving line), d, v, y, lean, pitch, yaw · air { J, f, u, T, ok, u0, liftU, lift } · rail = the same object while he slides · pipe = his place on the line
// through the pipe (hp3act.js), pt = seconds on it · fall { t } · streak
const newState = (o = {}) => ({ s: C.start.s, off: 0, d: 0, v: 0, y: 0, lean: 0, pitch: 0, yaw: 0, bankA: 0, air: null, rail: null, pipe: null, pt: 0, fall: null, fin: false, finT: 0, boostT: 0, streak: 0, res: {}, me: false, kmh: 0, ...o });
const dAt = (st, s) => T.weave(s) + st.off;
const airY = (A, u) => { let y = A.path ? A.path(u) : A.f.y(u); if (A.lift && u > A.liftU) { const w = (u - A.liftU) / Math.max(1e-6, 1 - A.liftU); y += 4 * A.lift * w * (1 - w); } return y; };
function jumpOff(st, J, ev) { const f = T.flight(J), beside = J.kind === 'rail' && !st.me; let g = f; if (beside && J.id !== 'q6') { const y0 = T.ride(J.lip - 0.001), y1 = T.ride(J.landS), H = f.H; g = { ...f, y: (u) => y0 + (y1 - y0) * u + 4 * H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * H * (1 - 2 * u)) / f.T, mode: () => 'air' }; }   // (the trunk and the handrail are his: the others fly beside them)
  st.air = { J, f: g, u: 0, u0: 0, t: 0, T: 0, ok: J.noQ ? true : null, plain: !!J.noQ, liftU: 0, lift: 0, more: !!J.big, off0: st.off, offTo: !st.me && J.kind === 'rail' ? Math.sign(st.off || 1) * (J.id === 'q6' ? 2.3 : 1.95) : st.off, oks: [] }; if (st.me) st.air.trick = null; ev('takeoff', st.air); }
function land(st, A, ev) { st.air = null; if (st.rail) { st.rail = null; } if (!A.pipe) { st.s = A.f.s1; st.v = Math.min(Math.max(st.v, 12), 19); } if (A.ok === false) { st.fall = { t: 0, J: A.J, pipe: !!A.pipe }; st.streak = 0; ev('slam', A); } else ev('land', A); }
function step(st, dt, vt, ev) {
  st.boostT = Math.max(0, st.boostT - dt); if (st.stand) { st.v = 0; return; }
  if (st.fall) { const F = st.fall; F.t += dt; if (F.t >= SLAM()) { st.fall = null; ev('up', F); } }
  // ---- in the pipe: along Coder 5's line, by the seconds he is in it ----
  if (st.pipe) {
    const L = PIPE.lips, A0 = st.air; let k = 1; if (A0 && A0.T) k = A0.f.T / A0.T; else if (st.fall) { const nx = L.find((x) => x.t0 > st.pt), left = SLAM() - st.fall.t + 0.35; k = nx ? cl((nx.t0 - st.pt) / Math.max(0.1, left), 0.25, 1) : 0.8; } if (st.hold) k *= st.hold; st.pk += (1 - st.pk) * ease(3, dt); st.pt += dt * k * (A0 ? 1 : st.pk);
    if (st.pt >= PIPE.secs - 0.02 || st.pipe.s >= C.pipe.out) { const p = st.pipe; st.s = p.s; st.off = p.d - T.weave(p.s); st.v = cl(p.v || 17, 12, 20); st.pipe = null; st.air = null; ev('out'); }
    else { const p = st.pipe = PIPE.at(st.pt, st.pipe); st.s = p.s; st.d = p.d; st.v = (p.v || 16) * k; st.y = p.pos.y; st.lean = p.lean || 0; const i = L.findIndex((x) => st.pt >= x.t0 && st.pt < x.t1);
      if (i >= 0 && !st.air) { const J = C.jumps.find((x) => x.kind === 'pipe' && x.hit === i), l = L[i], D = l.D || (p.vs || 7.6) * l.T, y0 = p.pos.y; st.air = { J, pipe: true, f: { T: l.T || l.t1 - l.t0, D, H: l.H, s0: l.s, s1: l.s + D, v: D / l.T, y: (u) => y0 + 4 * l.H * u * (1 - u), dy: (u) => 4 * l.H * (1 - 2 * u) / l.T, mode: () => 'air' }, u: 0, u0: 0, t: 0, T: 0, ok: null, liftU: 0, lift: 0, oks: [] }; ev('takeoff', st.air); }
      if (st.air) { const A = st.air; A.t += dt; A.u = i >= 0 ? cl((st.pt - L[i].t0) / (L[i].t1 - L[i].t0), 0, 1) : 1; if (i < 0) land(st, A, ev); } }
    if (st.pipe) return; }
  if (st.air) { const A = st.air, f = A.f; A.t += dt; const u0 = A.u; A.u = Math.min(1, A.u + dt / (A.T || f.T)); if (A.more && A.u >= 0.5) { A.u = Math.max(0.5, Math.min(A.u, 0.52)); A.more = false; A.half = true; A.T = 0; A.u0 = 0.5; if (A.ok != null || !st.me) A.oks[0] = A.ok; A.ok = null; ev('second', A); }
    st.s = f.s0 + f.D * A.u; st.v = f.D / (A.T || f.T); st.off = mix(A.off0, A.offTo, sstep(0, 0.16, A.u)); if (A.side) st.off += A.side * sstep(A.liftU, A.liftU + 0.25, A.u);
    const m = f.mode(A.u) === 'rail' && !(A.ok === false); if (m && !st.rail) { st.rail = A; ev('rail', A); } else if (!m && st.rail) { st.rail = null; if (A.u < 1 && f.mode(u0) === 'rail' && A.ok !== false) ev('off', A); }
    if (A.u >= 1) { const o = st.off; land(st, A, ev); st.off = o; } }
  else {
    if (st.fall) { const t = st.fall.t, want = t < 0.95 ? 7 : t < 1.4 ? 3.2 : 8; st.v += (want - st.v) * ease(t < 0.95 ? 3.4 : 6, dt); } else st.v += (vt - st.v) * ease(vt < st.v ? 1.6 : st.s < 30 ? 1.6 : 2.4, dt);
    const s0 = st.s; st.s += st.v * dt;
    if (PIPE && s0 < PIPE.s0 + 0.5 && st.s >= PIPE.s0) { if (st.fall) st.s = PIPE.s0 - 0.01; else if (Math.abs(dAt(st, st.s)) > 0.06) st.off *= Math.exp(-14 * dt); if (!st.fall) { st.pt = Math.max(0, (st.s - PIPE.s0) / 16.5); st.pk = cl(st.v / 16.5, 0.35, 1); st.pipe = PIPE.at(st.pt, {}); ev('in'); return; } }
    for (const J of C.jumps) if (J.kind !== 'pipe' && s0 < J.lip && st.s >= J.lip) { if (st.fall) { st.fall = null; ev('up', {}); } st.s = J.lip; jumpOff(st, J, ev); break; } }
  const A = st.air; st.d = dAt(st, st.s); st.y = A ? airY(A, A.u) : T.ride(st.s, st.d);
}
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
function pose(st, R, dt, snap) {
  if (st.pipe) { const p = st.pipe; R.root.position.copy(p.pos); R.root.quaternion.copy(p.quat); st.in = Math.min(1, (st.in ?? 0) + dt * 2.2); if (st.in < 1) { const k = sstep(0, 1, st.in); R.root.quaternion.slerpQuaternions(st.q0 || p.quat, p.quat, k); if (st.p0) R.root.position.y = mix(st.p0, p.pos.y, k); } _v.set(0, 0, 1).applyQuaternion(p.quat); st.yaw = Math.atan2(_v.x, _v.z); st.pitch = Math.asin(cl(_v.y, -1, 1)); st.up = _w.set(0, 1, 0).applyQuaternion(p.quat).clone(); return; }
  st.in = 0; const s = st.s, A = st.air, e = 0.5, at = (q) => (st.stand ? st.off : dAt(st, q)); T.pos(s - e, at(s - e), _a); T.pos(s + e, at(s + e), _b); const yaw = Math.atan2(_b.x - _a.x, _b.z - _a.z); st.yaw = snap ? yaw : st.yaw + wrap(yaw - st.yaw) * ease(16, dt);
  const h = (q) => { T.pos(q - 0.6, at(q - 0.6), _a); T.pos(q + 0.6, at(q + 0.6), _b); return Math.atan2(_b.x - _a.x, _b.z - _a.z); }, k = wrap(h(s + 1.8) - h(s - 0.6)) / 2.4, bank = A || st.stand ? 0 : -Math.atan(T.bank(s)), carve = A || st.fall || st.stand ? 0 : -cl(Math.atan(st.v * st.v * k / 9.8), -1.05, 1.05); st.bankA = bank;   // (k = curvature, + = to the left. He lies into the bend; where the snow is banked it already does half of it)
  const lean = bank + (carve - bank) * 0.62; st.lean += ((A ? 0 : lean) - st.lean) * (snap ? 1 : ease(A ? 5 : 9, dt));
  const pg = st.stand ? 0 : A ? Math.atan2(A.path ? (airY(A, Math.min(1, A.u + 0.02)) - airY(A, Math.max(0, A.u - 0.02))) / (0.04 * A.f.T) : A.f.dy(A.u), Math.max(6, A.f.v)) * 0.9 : Math.atan2(T.ride(s + 0.55, at(s + 0.55)) - T.ride(s - 0.55, at(s - 0.55)), 1.1); st.pitch += (pg - st.pitch) * (snap ? 1 : ease(A ? 9 : 20, dt));
  T.pos(s, at(s), _a); R.root.position.set(_a.x, st.y, _a.z); R.root.rotation.set(-st.pitch, st.yaw, st.lean, 'YXZ'); st.q0 = R.root.quaternion.clone(); st.p0 = st.y; st.up = null;
}
// what his body does on the snow; in the air, at a landing and in a slam hp3act.js has him (ACT.owns)
function clips(st, R) {
  if (S.phase === 'menu' || S.phase === 'start') { if (R.cur !== 'stance_idle') R.play('stance_idle', 0.3); return; } if (st.fin && st.v < 2.5) { if (R.cur !== 'cheer') R.play('cheer', 0.3); return; }
  if (st.air || st.fall || R.busy()) return; let want = 'ride'; if (st.pipe) want = st.pipe.seg === 'down' || st.pipe.seg === 'flat' ? 'pump' : 'ride'; else { const J = C.jumps.find((j) => j.kind !== 'pipe' && st.s > j.lip - 5.5 && st.s < j.lip), b = st.lean - st.bankA * 0.55; want = J ? 'pump' : b < -0.13 ? 'carve_left' : b > 0.13 ? 'carve_right' : 'ride'; }
  if (want !== R.cur && (R.curT > 0.22 || R.cur === 'stance_idle')) R.play(want, 0.22, 1);
}

export default {
  id: 'halfpipe', blurb: '', bestKey: 'hp3run', bestShown: (s) => `${s} points`,   // (its own best score: the games before it keep theirs)
  look2: true, mood: 'toy-' + GOLD, light: { sky: 'day', skyYaw: 0.3, sunDir: [0.84, 0.36, -0.34], sun: 0xffe0b0, sunI: 2.5, hemiSky: 0xbfd6ff, hemiGround: 0x8a8fd0, hemi: 1.0, rim: 0xffe4c0, rimI: 0.5, exposure: 1.0, fog: [60, 330], fogColor: 0xe4f0ff, env: 0.4, flakes: 120, flakeA: 0.35 },
  async build(E, prog) {
    THREE = E.THREE; _v = new THREE.Vector3(); _w = new THREE.Vector3(); document.body.classList.add('mtb2', 'hp3'); if (!document.getElementById('hp3Css')) { const st = document.createElement('style'); st.id = 'hp3Css'; st.textContent = CSS; document.head.appendChild(st); }
    prog(5, 'Flying to the summit…'); C = await (await fetch(`models/hp3/course.json?v=${COURSE_V}`)).json(); T = makeTrack(C); TOTAL = C.ride.answer.total; QL = []; for (const J of C.jumps) if (J.qs) J.qs.forEach((q, i) => QL.push({ id: q.id, J, u0: q.u0, u1: q.u1, part: i })); else if (!J.noQ) QL.push({ id: J.id, J, u0: 0, u1: 1, part: 0 }); LAST = QL[QL.length - 1].J.landS;
    E.scene.traverse((x) => { if (x.isDirectionalLight && x.castShadow) S.sun = x; }); if (!E.sun) E.sun = S.sun;
    ACT = S.act = ACTION.makeAct(E, { T, C, low: LOW }); PIPE = ACT.pipe || null;
    prog(20, 'Grooming the snow…'); const FOGS = { [GOLD]: [70, 360], [BLUE]: [40, 260], [NIGHT]: [45, 270] }; TW = toyWorld(E, GOLD, { fog: FOGS[GOLD], fogs: FOGS, ahead: new THREE.Vector3(0, 0, 1) }); SH = makeShade(E); W = await makeWorld(E, T, { low: LOW, shade: SH }); ACT.solids = W.solids; E.groundAt = null; E.drawDist = 1600;
    prog(60, 'Waxing the boards…'); const [me, ...rs] = await Promise.all([makeRider(E, null), ...(QS.get('solo') === '1' ? [] : RIVALS.map((r) => makeRider(E, r).catch(() => null)))]); S.me = me; S.racers = rs.map((R, i) => (R ? { R, def: RIVALS[i], name: RIVALS[i].name, st: null } : null)).filter(Boolean);
    FA = makeFastAsk(E, { total: QL.length, burst: 'drops', gap: 0 }); if (FA.warmFx) FA.warmFx(); FX = makeToyFx(E, { low: LOW }); FX.warm(); BL = makeBlobs(E.scene, 4); S.ui = makeUI(E, { name: 'HALFPIPE' }); S.snd = makeSound(E); S.snow = S.snd.avalanche ? 'snow' : 'earth';
    MOM = ACTION.makeMoments ? await ACTION.makeMoments(E, { T, C, act: ACT, FX, snd: S.snd, low: LOW, find: W.find }) : null; S.marks = QL.map((Q) => cl((Q.J.lip + (Q.part ? 25 : 0)) / C.finish.s, 0, 1));
    { const s = C.finish.podium, p = T.pos(s, 0, {}); S.pod = makePodium(E, { x: p.x, y: T.ride(s, 0), z: p.z, yaw: T.heading(s) + Math.PI, FX }); }
    this.reset(E); window.HP3 = { S, T, C, W, FA, FX, TW, SH, ACT, PIPE, MOM, QL }; prog(98, 'Ready to drop!');
  },
  all: () => [[S.st, S.me], ...S.racers.map((r) => [r.st, r.R])],
  reset(E) {
    const seed = raceSeed(), rng = mulb(seed), at = +(QS.get('at') || 0); if (FA) FA.reset(); if (FX) FX.clear(); if (S.pod) S.pod.hide(); W.reset(); ACT.reset(); if (MOM) MOM.reset(); Object.assign(S, { phase: 'menu', q: null, qn: 0, pts: 0, clock: 0, time: 0, race: 0, log: [], falls: 0, tricks: 0, camWas: 0, cam: null, light: 0, sprayT: 0, uT: 0, t3: 0, kmh: 0 });
    const h0 = T.ride(C.start.s) + C.start.up; S.st = newState({ off: C.start.slots[1], stand: true, y: h0, me: true }); for (const r of S.racers) { r.st = newState({ off: C.start.slots[r.def.slot], stand: true, y: h0 }); r.pts = 0; r.jit = rng() * 9; r.plan = Object.fromEntries(QL.map((Q) => [Q.id, rng() < r.def.know])); }
    if (at > 0) for (const [st, i] of this.all().map(([x], i) => [x, i])) { st.s = at + [0, 6, 12, -5][i]; st.stand = false; st.off = i ? RIVALS[i - 1].lane : 0; st.v = 15; if (i) st.s = Math.max(at - 5, st.s); }
    TW.fadeTo(GOLD, 0.01); S.world = GOLD; W.tint(0); E.slow = 1; for (const [st, R] of this.all()) { R.body.rotation.set(0, 0, 0); R.body.position.set(0, 0, 0); if (!st.stand) step(st, 0, 0, () => {}); pose(st, R, 0, true); R.play('stance_idle', 0); R.root.visible = true; } this.camera(E, 0, true); E.snapCam();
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
    S.phase = 'podium'; ACT.off(); const L = this.order().map((o) => ({ name: o.name, R: o.R, me: o.me, pts: o.pts })); for (const [st, R] of this.all()) { st.fall = st.air = st.rail = st.pipe = null; R.body.rotation.set(0, 0, 0); R.body.position.set(0, 0, 0); R.root.rotation.set(0, 0, 0); R.root.visible = true; } for (let i = 0; i < 4; i++) BL.hide(i); FX.clear(); return S.pod.show(L);
  },
  // ---------- a question: it opens in the air. The flight sinks into slow motion, so slowly that he is over the highest point when his time is over ----------
  async ask(E, Q) {
    const st = S.st, A = st.air, q = S.q = { Q, t: 0 }; S.qn++; const L = { id: Q.id, s: +st.s.toFixed(1), at: +S.clock.toFixed(2), v: +st.v.toFixed(1) }; S.log.push(L); q.L = L;
    const r = await FA.ask({ how: 'tap', tag: `${S.qn} / ${QL.length}`, left: () => 1 - q.t / TOTAL }); q.res = r; r.late = !!r.timedOut || r.k == null || r.k < 0; L.answered = +q.t.toFixed(2); L.ok = r.ok; L.late = r.late; S.q = null; E.slow = 1; if (r.cancelled) return; st.res[Q.id] = r.ok; this.score(E, r); if (st.air !== A || !A) return;
    const end = A.more ? 0.5 : 1, left = Math.max(0.03, (end - A.u) * A.f.T), need = Math.max(left, r.ok ? (A.more ? 1.0 : NEED.right) : A.more ? 0.9 : NEED.wrong); A.ok = r.ok; A.oks[Q.part] = r.ok; A.T = A.f.T * need / left; A.liftU = A.u; L.u = +A.u.toFixed(3); L.air = +need.toFixed(2);
    if (r.ok) { st.streak++; S.tricks++; S.me.smile(1.4); if (!A.pipe && !A.more && !st.rail) A.lift = 0.5 + (need - left) * 0.9; ACT.on('answer', A); const word = A.trick && A.trick.name ? A.trick.name : null; if (word) setTimeout(() => { if (st.air === A) E.pop(word + '!', this.wordAt(E, 0.4), 'perfect'); }, 260); return; }
    E.pop(r.late ? 'TOO SLOW!' : 'OOPS!', this.wordAt(E), 'bad'); st.streak = 0; S.falls += A.more ? 0 : 1; if (A.J.kind === 'rail') { const u0 = A.u, y0 = airY(A, u0), y1 = A.f.y(1), D = 1 - u0, H = 9.8 * need * need / 8 * 0.8; A.path = (u) => { const w = cl((u - u0) / D, 0, 1); return u < u0 ? A.f.y(u) : y0 + (y1 - y0) * w + 4 * H * w * (1 - w); }; A.side = 0.95; }   // (wrong on a rail: he slips off it and falls beside it)
    ACT.on('answer', A);
  },
  wordAt(E, more = 0) { const p = S.me.root.position.clone(); p.y += (innerWidth > innerHeight ? 1.5 : 2.2) + more; E.camera.updateMatrixWorld(); const v = p.clone().project(E.camera), top = Math.min(0.64, 1 - 200 / innerHeight); if (v.y > top) { v.y = top; p.copy(v.unproject(E.camera)); } return p; },
  score(E, r) { if (!r.ok || r.skipped) return; const run = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || 9) / 9)); S.pts += 100 + 50 * run + fast; },   // (a bigger streak is worth more, a fast answer a little)
  spray(p, k = 1, dir = null) { if (FX.spray && dir) FX.spray(p, dir, k); else if (FX.powder) FX.powder(p, k); else FX.dust(p, k, [0xffffff, 0xeaf3ff, 0xd4e4fa]); },
  // what happens to him on the way
  event(E, name, A) {
    const st = S.st, P = S.me.root.position; ACT.on(name, A); if (name === 'takeoff') { S.snd.takeoff(); this.spray(P, 1); if (!A.trick && !A.plain && ACTION.trickAt) A.trick = ACTION.trickAt(A.J, st.streak, A.J.q); }
    else if (name === 'second') { if (ACTION.trickAt) A.trick = ACTION.trickAt(A.J, st.streak + 1, 17); }
    else if (name === 'rail') { S.snd.hit(0.5); if (FX.sparks && A.J.rail.on === 'steel') FX.sparks(P, 1); }
    else if (name === 'land') { const k = A.J.big ? 1.7 : A.plain ? 0.8 : 1.15; S.snd.land(k); S.snd.hit(A.J.big ? 1.3 : 0.9); this.spray(P, 1.3 * k); if (FX.land) FX.land(P, 0.8 * k); if (!A.plain) { st.boostT = 1.1; S.snd.boost(); if (A.J.big) E.pop('STOMPED IT!', this.wordAt(E), 'perfect'); } const L = S.log.find((x) => x.id === A.J.id); if (L) L.land = +S.clock.toFixed(2); }
    else if (name === 'slam') { (S.snd.crash || S.snd.land)(1); S.snd.hit(1); this.spray(P, 2.4); if (FX.snowCloud) FX.snowCloud(P, 1); try { navigator.vibrate && navigator.vibrate([50, 40, 90]); } catch (e) { /* no motor */ } }
    else if (name === 'up') { S.snd.land(0.5); this.spray(P, 1); }
  },
  // the speed he aims for
  target(st) {
    const P = C.ride.pace, s = st.s; if (st.fin) return Math.max(0, (C.finish.stop - s) * 0.62); if (s < 10) return P.ridge; for (const J of C.jumps) if (J.kind !== 'pipe' && s > J.lip - 10 && s < J.lip) return J.right.D ? J.right.D / J.right.T : (J.landS - J.lip) / J.right.T;   // (the last metres before a lip: the speed of the flight)
    if (s < 98) return P.face; if (s > 1130 && s < 1200) return P.inrun; if (s > 1112) return P.run; return st.boostT > 0 ? P.boost : s > 592 && s < 928 ? P.village : P.run;
  },
  update(E, dt, rdt) {
    if (!S.me || !S.st) return; const st = S.st; if (S.pod.on) { const s = C.finish.podium; S.pod.update(rdt); FA.update(rdt); FX.update(dt); TW.update(rdt); W.update(rdt, s); W.draw(s - 30, E.camera); S.snd.ride({ v: 0, leaves: 0 }); return; } S.uT += dt; const q = S.q, riding = S.phase === 'ride' || S.phase === 'done';
    if (S.phase === 'ride' && q && !q.res) { q.t += rdt; const left = Math.max(0.05, TOTAL - q.t), a = q.Q.u0, b = q.Q.u1, u1 = a + (b - a) * ((ACT.N && ACT.N.creep) || 0.6); if (st.air) E.slow = ACT.slow(st, left, u1); if (q.t >= TOTAL) FA.pass(-1); } else if (S.phase === 'ride') E.slow = MOM && MOM.slow ? MOM.slow : 1;
    if (S.phase === 'start') { S.t3 += rdt; if (MOM && MOM.count) MOM.count(S.t3); } if (MOM) MOM.update({ st, phase: S.phase, others: S.racers.map((r) => r.st) }, dt, rdt); else this.plainMoments(dt);
    if (riding) { S.race += dt; if (!st.fin) { S.clock += rdt; S.time += dt; } const w0 = T.part(st.s).id, px = S.me.root.position.clone(); step(st, dt, this.target(st), (n, A) => this.event(E, n, A)); const w1 = T.part(st.s).id; if (w1 !== w0) { S.ui.part(C.parts[w1 - 1].name); S.log.push({ part: w1, at: +S.clock.toFixed(2) }); }
      if (!st.air && !st.pipe && !st.fall) st.off += (0 - st.off) * ease(1.4, dt); if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; S.phase = 'done'; } for (const r of S.racers) this.rival(E, r, dt); void px; }
    for (const [x, R] of this.all()) { pose(x, R, dt); clips(x, R); if (x === st) ACT.body(st, R, dt, rdt); else this.rivalBody(x, R, dt, rdt); R.tick(dt); }
    { const v = S.phase === 'ride' && dt > 1e-5 ? S.me.root.position.distanceTo(S.lastP || S.me.root.position) / dt : st.v; if (v < 60) S.kmh += (v * 3.6 - S.kmh) * ease(4, rdt); (S.lastP = S.lastP || new THREE.Vector3()).copy(S.me.root.position); st.kmh = S.kmh; }
    FA.update(rdt); this.fx(E, dt, rdt); this.camera(E, rdt, false); const e = S.cam && S.cam.behind ? S.cam.behind : 0; W.update(rdt, st.s); W.draw(st.s - e, E.camera);
    for (const r of S.racers) { const d = r.st.s - st.s, m = S.phase === 'menu' || S.phase === 'start'; r.R.root.visible = m || st.fin || (d > -14 && d < 150 && !ACT.covers(r.R.root.position)); } this.hud(E);
  },
  // until Coder 5's moments are there: the helicopter's rotor turns and it banks away, the train runs under him
  plainMoments(dt) { const h = W.find('helicopter'), r = W.find('Rotor'), t = W.find('train'), s = S.st.s, M = C.moments; if (r) r.rotation.y += dt * 26; if (h) { const x = S.phase === 'ride' ? S.race : 0, p = T.pos(M.heli.s - x * x * 2, -x * x * 5, {}); h.position.set(p.x, T.ride(M.heli.s) + M.heli.up + x * x * 1.6, p.z); h.rotation.z = Math.min(0.5, x * 0.3); h.visible = x < 6; } if (t) { const d = M.train.k * (s - M.train.s), p = T.pos(M.train.s, d, {}); t.position.x = p.x; t.position.z = p.z; } },
  fx(E, dt, rdt) {
    const st = S.st, P = S.me.root.position, on = !st.air && !st.fall && st.v > 5 && (S.phase === 'ride' || S.phase === 'done'), surf = st.pipe ? (st.air ? 'air' : 'snow') : st.air ? (st.rail ? st.rail.J.rail.on : 'air') : T.surface(st.s), own = S.snow === 'snow', o = own ? surf : surf === 'air' ? 'air' : surf === 'wood' || surf === 'steel' ? 'wood' : 'earth', dig = on ? cl(Math.abs(st.lean) / 0.7, 0, 1) : 0;
    S.snd.ride({ v: st.v, on: o, brook: st.s > 340 && st.s < 480 ? 0.7 : 0, leaves: 0, slow: E.timeScale ?? E.slow, dig }); if (S.phase === 'ride') { S.snd.music({ streak: Math.max(0, E.combo || 0), slow: E.timeScale ?? E.slow, kmh: S.kmh, ask: false }); S.snd.crowd(Math.max(sstep(940, 970, st.s) * (1 - sstep(1110, 1140, st.s)) * 0.6, sstep(1160, 1200, st.s))); }
    if (on && (S.sprayT -= dt) <= 0) { S.sprayT = 0.07; const pow = st.s < C.powderTo && st.s > 14, k = (pow ? 0.75 : 0.25) + 0.6 * dig + (st.fin ? 0.8 : 0); if (k > 0.35) { _v.set(P.x - Math.sin(st.yaw) * 0.7, P.y + 0.1, P.z - Math.cos(st.yaw) * 0.7); this.spray(_v, 0.55 * k, _w.set(-Math.sin(st.yaw), 0.4, -Math.cos(st.yaw))); } }
    if (FX.speedLines) FX.speedLines(S.phase === 'ride' && !S.q && !st.fall ? sstep(15, 23, S.kmh / 3.6) : 0); const h = S.cam ? S.cam.yaw : st.yaw; TW.canopy(0); TW.ahead(_v.set(Math.sin(h), 0, Math.cos(h))); TW.push(P.x, st.y, P.z); TW.update(rdt); FX.update(dt); SH.update(P.x, P.z, Math.sin(h), Math.cos(h));
    // the light: gold, blue hour from the end of the ravine, floodlit night from the last roof
    const L = C.lights, w = st.s > L.nightFrom ? NIGHT : st.s > L.blueFrom ? BLUE : GOLD; if (w !== S.world) { S.world = w; TW.fadeTo(w, w === NIGHT ? 3.5 : 5); } const want = sstep(L.gold[1], L.blue, st.s) + sstep(L.nightFrom, L.night + 10, st.s); if (Math.abs(want - S.light) > 0.002) { S.light += (want - S.light) * ease(1.5, rdt); W.tint(S.light); }
    this.all().forEach(([x, R], i) => { const Q = R.root.position; if (x.pipe || x.fall || (x.stand && !R.root.visible)) { if (!x.pipe || x.air) { BL.hide(i); return; } BL.set(i, Q.x, Q.y, Q.z, 0.8, 0, x.up || undefined); return; } const V = T.inVoid(x.s), y = V || x.rail ? -999 : T.ride(x.s, x.stand ? 0 : x.d); if (y < -900) { BL.hide(i); return; } const g = (T.ride(x.s + 0.6, x.d) - T.ride(x.s - 0.6, x.d)) / 1.2, b = T.bank(x.s), a = T.heading(x.s), n = _w.set(-g * Math.sin(a) + b * Math.cos(a), 1, -g * Math.cos(a) - b * Math.sin(a)).normalize(); BL.set(i, Q.x, y, Q.z, 0.85, Math.max(0, Q.y - y), n); });
  },
  // ---------- the others: the same steps and the same jumps, their own answers. Who has more points rides ahead of him, who has fewer behind; who is close in points fights beside him ----------
  rival(E, r, dt) {
    const st = r.st, me = S.st, L = this.order(), i = L.findIndex((o) => o.r === r), m = L.findIndex((o) => o.me), n = m - i, tight = (me.s > 850 && me.s < 1134) || C.jumps.some((J) => J.kind === 'rail' && me.s > J.lip - 34 && me.s < J.landS), sw = Math.sin(S.race * 0.55 + r.jit);
    let gap = n > 0 ? (tight ? 9 * n : 3.2 + 6 * (n - 1) + 1.6 * sw) : (tight ? 8.5 * n : -1.6 + 5.5 * (n + 1) + 1.2 * sw); if (S.race < 9) gap = [4, 9.5, 14][S.racers.indexOf(r)] * sstep(0, 5, S.race);   // (the first seconds: they shoot down the face in front of him)
    if (me.fin) gap = -1e3; const ds = st.s - me.s, e = gap - ds; let vt = st.fin ? Math.max(0, (C.finish.stop + r.def.lane * 2.4 - st.s) * 0.62) : me.fin ? 18 : cl((me.air || me.fall ? (me.fall ? 12 : 17) : me.v) + e * 0.55, 7, 27);
    for (const x of S.racers) if (x !== r && Math.sign(x.def.lane) === Math.sign(r.def.lane)) { const g = x.st.s - st.s; if (g > 0 && g < 4.2) vt = Math.min(vt, x.st.v - (4.2 - g) * 2); }   // (two on the same side keep 4 m)
    st.hold = 1; if (st.pipe) for (const [o] of this.all()) if (o !== st && o.pipe) { const g = o.pt - st.pt; if (g > 0 && g < 0.75) st.hold = Math.min(st.hold, 0.72); }   // (in the pipe all ride one line, three quarters of a second apart)
    if (PIPE && !st.pipe && !st.air && st.s < PIPE.s0 && st.s > PIPE.s0 - 12) for (const [o] of this.all()) if (o !== st && o.pipe && o.pt < 0.8) vt = Math.min(vt, 5);
    step(st, dt, vt, (name, A) => { if (name === 'takeoff' && !A.plain) { const ids = QL.filter((Q) => Q.J === A.J), ok = r.plan[ids[0].id]; if (!A.more) A.ok = ok; r.run = ok ? (r.run || 0) + 1 : 0; if (ok) r.pts += 100 + 50 * Math.min(9, r.run - 1) + 22; A.liftU = 0.15; A.trick = ACTION.trickAt ? ACTION.trickAt(A.J, Math.min(4, r.run), A.J.q + r.def.slot) : null; } else if (name === 'second') { const ok = r.plan.q17; A.ok = ok; A.liftU = 0.55; r.run = ok ? (r.run || 0) + 1 : 0; if (ok) r.pts += 100 + 50 * Math.min(9, r.run - 1) + 22; } });
    if (!st.air && !st.pipe) st.off += (r.def.lane * (Math.abs(ds) < 5 ? 1.08 : 1) - st.off) * ease(st.fall ? 0.5 : 1.6, dt); if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; }
  },
  rivalBody(st, R, dt, rdt) { if (ACT.bodyOf) ACT.bodyOf(st, R, dt, rdt); else { const A = st.air, G = R.body; if (A && !A.plain && A.ok) { const w = sstep(0.12, 0.85, A.u); G.rotation.set(0, w * TAU * (A.J.q % 2 ? 1 : -1), 0); } else if (st.fall || (A && A.ok === false)) { const t = st.fall ? 0.5 + st.fall.t / 2 : A.u * 0.5; G.rotation.set(TAU * sstep(0, 1, t), 0, 0); G.position.y = 0.4 * Math.sin(Math.PI * cl(t, 0, 1)); } else { G.rotation.set(0, 0, 0); G.position.set(0, 0, 0); } } },
  hud(E) {
    const st = S.st, riding = S.phase === 'ride' || S.phase === 'done'; E.hud(String(S.pts), riding ? `${T.part(st.s).name} · ${E.fmtTime(S.time)}` : 'HALFPIPE'); const p = cl(st.s / C.finish.s, 0, 1); E.progress(p); S.ui.ride(riding ? { place: this.place(), of: S.racers.length + 1, pts: S.pts, streak: E.combo, kmh: Math.round(S.kmh), p, others: S.racers.map((r) => ({ p: cl(r.st.s / C.finish.s, 0, 1), c: '#' + (r.def.tint).toString(16).padStart(6, '0') })), marks: S.marks } : null);
    if (riding) E.send({ p, v: `${S.pts}`, s: st.s, fin: st.fin, t: S.time, pts: S.pts, right: E.right });
  },
  camera(E, rdt, snap) {
    const st = S.st, pt = innerWidth < innerHeight, P = S.me.root.position; if ((S.phase === 'menu' || S.phase === 'start') && st.stand) { ACT.off(); S.camWas = 0; S.cam = { yaw: T.heading(C.start.s), behind: 40, back: 0 }; const u = S.phase === 'start' ? Math.min(1, S.t3 / 2.1) : 0, h = T.heading(C.start.s), a = 0.32 - 0.7 * u, far = (pt ? 8.6 : 6.2) - 1.6 * u, y = T.ride(C.start.s) + C.start.up, p = T.pos(C.start.s, 0, {}); E.focusAt = null; E.cam(new THREE.Vector3(p.x + Math.sin(h + a) * far, y + 0.5 - 0.5 * u, p.z + Math.cos(h + a) * far), new THREE.Vector3(p.x, y + (pt ? 1.1 : 0.9), p.z), 3, 50); return; }   // (they stand on the skid of the helicopter, the Alps behind them)
    if (st.fin && st.v < 3) { ACT.off(); S.camWas = 0; const h = st.yaw; E.cam(new THREE.Vector3(P.x + Math.sin(h) * 5.2 + Math.cos(h) * 1.6, P.y + 1.7, P.z + Math.cos(h) * 5.2 - Math.sin(h) * 1.6), new THREE.Vector3(P.x, P.y + 0.95, P.z), 3, 50); return; }
    S.cam = ACT.camera({ st, P, q: S.q, others: S.racers.map((r) => r.st), snap: snap || S.camWas !== 1 }, rdt); S.camWas = 1;
  },
};

const CSS = `
body.hp3 #startSub { display: none; }
`;
