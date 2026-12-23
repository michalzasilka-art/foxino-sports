// EXTREME (22 Dec 2026, evening, Michal: "do not make the MTB childish make it extreme make it actionate"): fast, low, dirty, rivals beside him. Cameras, slow motion, hits: Coder 1's mtb2act.js. Plan: MTB-EXTREME.md.
// MOUNTAIN BIKE: the new one (22 Dec 2026, Michal: "completly redesign MTB game to this guide but keep the old one as a back up").
// One fixed ride down through a normal green forest (Michal, the same day): forest edge, pine forest, brook and rocks, birch park; 14 questions (10 jumps, 4 forks).
// The course is data (models/mtb2/course.json, made by blender/mtb2/course.cjs), its maths mtb2track.js, the world mtb2world.js. The old game is mtb.js: ?mtb=old,
// and the class race. A jump's question opens as he leaves the lip, in slow motion (Michal: "make it ask you the question once you jump, not before"); a fork's on
// the run-in. Wrong or late at a jump = a funny fall. Cards, light, material and effects: Coder 3's toy kit (sports/toy/). The riders on their toy bikes and
// the clips: models/mtb2/foxino-ride, for the rivals the light *-lite (Blender A; how they mix: blender/toy-bikes/README.md). Tests: ?bot=2 all right, ?bot=wrong all wrong, ?bot=1 every fourth wrong, ?bot=idle no answers; &botms=2500 how long the bot thinks.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { makeFastAsk } from '../toy/toyask.js?v=2';
import { toyWorld, applyToy, makeBlobs, makeShade } from '../toy/toykit.js?v=4';
import { toyMaterial } from '../toy/toykit.js?v=4';
import { makeToyFx, makeBeams } from '../toy/toyfx.js?v=4';
import { makeTrack, sstep } from './mtb2track.js?v=6';
import { makeWorld } from './mtb2world.js?v=19';
import { makeMap, DOT } from './mtb2map.js?v=4';
import { makeUI } from './mtb2ui.js?v=4';
import { makePodium } from './podium-mtb2.js?v=6';
import { makeSound } from './mtb2snd.js?v=2';
import { makeAct } from './mtb2act.js?v=3';
import { makeBig, places } from './mtb2big.js?v=3';
import { makeBikeLife } from './mtb2life.js?v=1';
import { clsPhone } from './clsphone.js?v=2';

const QS = new URLSearchParams(location.search), MOB = LOW ? '-m' : '', RIDER_K = 1.3, COURSE_V = 6, SIDE = 1.12;
// the two hard crashes (Blender A's clips, 2 s each): 1 = over the bars, 2 = the bike slides away under him. sit = the second hit, hop = up and running, back = he lands on his bike again;
// v = how fast the whole rider moves [seconds after the hit, metres a second], so that his hands and feet do not slide over the ground
const FALL = { 1: { air: 'wipeout_air', clip: 'wipeout_fall', sit: 0.3, hop: 1.06, back: 1.74, end: 2, v: [[0, 8.5], [0.3, 7], [0.6, 5.6], [0.9, 3.2], [1.1, 1.9], [1.3, 2.2], [1.55, 3], [1.74, 4.6], [2, 8]], w: [[0, 0], [0.07, 0.02], [0.42, 0.3], [0.87, 0.63], [1.02, 0.81], [1.25, 1.04], [1.63, 1.5], [1.81, 1.74], [2, 2]] },
  2: { air: 'wipeout_air_b', clip: 'wipeout_fall_b', sit: 0.52, hop: 1.08, back: 1.72, end: 2, v: [[0, 8.5], [0.25, 7], [0.5, 5], [0.76, 4], [1, 2.4], [1.14, 2], [1.35, 2.8], [1.55, 3.6], [1.72, 4.8], [2, 8]], w: [[0, 0], [0.07, 0.03], [0.4, 0.34], [0.52, 0.47], [0.98, 0.82], [1.1, 0.93], [1.27, 1.08], [1.61, 1.5], [1.8, 1.72], [2, 2]] } };   // (w: the clip's own clock, [seconds of the fall, seconds of the clip]: the blow stands for a moment and the tumble takes a third longer, so he has weight; getting up and running go faster, the whole fall stays 2 s)
const along = (L, t) => { let i = 1; while (i < L.length - 1 && t > L[i][0]) i++; const [a, x] = L[i - 1], [b, y] = L[i]; return x + (y - x) * cl((t - a) / (b - a), 0, 1); };
const LAND_V = 19;   // (m/s: the most he keeps after a landing; all other speeds are in course.json, ride.pace)
const DIRT = [0x8a5a3c, 0x6f4630, 0xa87a54];   // (the colours of the earth that flies)
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, ORD = ['st', 'nd', 'rd', 'th'];
const LAYOUTS = ['places', 'extreme', 'raw'];   // (where the lanes' set pieces stand: models/mtb2/layout-<name>.json)
// a pupil's phone in the class race (clsphone.js; opened by /sports/mtbclass/): his own rider, no rivals, START, questions, place and podium from the teacher's page. null in the game alone
const CLR = { fox: 'foxino-ride', rob: 'rob-lite', bear: 'bear-lite', hare: 'hare-lite', cat: 'cat-lite', raccoon: 'raccoon-lite', otter: 'otter-lite', panda: 'panda-lite' }, CL = clsPhone({ riders: CLR }), CAST = QS.get('cast') === '1';   // (CAST: the teacher's board, mtb2cast.js)
const TRICKS = ['TABLE TOP', 'NO-HANDER', 'SUPERMAN', '360', 'TAILWHIP', 'BACKFLIP', 'SUPERMAN 360', 'FRONTFLIP', '720', 'BACKFLIP NO-HANDER'], TRICK_CLIPS = ['trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360', 'trick_tailwhip', 'trick_backflip', 'trick_superman', 'trick_frontflip', 'trick_720', 'trick_backflip_nohander'];
// (the trick of his 1st, 2nd … right jump in a row; THE BIG ONE is always a backflip without hands)
const TWIST = 6, POSE = new Set(['trick_tabletop', 'trick_nohander', 'trick_superman']), HANG = [0.45, 0.85], OPEN = 0.48, BACK = { trick_tabletop: 0.22, trick_nohander: 0.14, trick_superman: 0.1 };   // (TWIST: the superman who also turns round once; HANG: the seconds of every trick clip in which he is stretched out, or upside down, and hardly moves)
const BENDS_WITH = new Set(['ready', 'cruise', 'steep', 'tuck_low', 'pump_roll', 'crouch', 'land', 'land_deep', 'land_drop', 'idle_start']);   // (the clips the bend may be mixed with: in all others hands and feet would leave the bike)
const ONCE = new Set(['takeoff', 'land', 'land_deep', 'land_drop', 'spring', ...TRICK_CLIPS, 'wipeout_air', 'wipeout_fall', 'wipeout_air_b', 'wipeout_fall_b', 'wobble', 'bush_land', 'cheer', 'spot_left', 'spot_right', 'look_back']);
// the rivals: know = how often he knows the word, think = how long he needs at a fork, lane = his side of the trail (-1 left, 1 right; the middle is the player's), lead = metres he is ahead by the first jump, so there is somebody to overtake and nobody rides between him and the lens
const RIVALS = [{ file: 'rob-ride', name: 'Rob', know: 0.5, think: 3.2, pace: 0.985, lane: -1, lead: 5, slot: 0 }, { file: 'bear-ride', name: 'Bruno', know: 0.6, think: 3.4, pace: 0.97, lane: 1, lead: 10.5, slot: 2 }, { file: 'hare-ride', name: 'Holly', know: 0.72, think: 2.6, pace: 1.0, lane: 1, lead: 7.5, slot: 3 }];
const S = { slot: 1, phase: 'menu', me: null, racers: [], q: null, log: [], pts: 0, clock: 0, time: 0 };
export const _S = S;
let THREE = null, T = null, W = null, C = null, QL2 = [], FA = null, FX = null, TW = null, SH = null, BL = null, TOTAL = 9;
const mulb = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
function raceSeed() { if (CL && CL.seed != null) return CL.seed; if (QS.get('seed')) return +QS.get('seed') >>> 0; if (QS.get('party') === '1' || /^(host|join)$/.test(QS.get('mp') || '')) { const k = `${QS.get('mps') || ''}|${QS.get('mpr') || 0}|${QS.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; } return (Math.random() * 4294967295) >>> 0; }

// fork and rear shock (Blender A's suspension.js): front, rear = how far they are pushed in, 0 .. 0.045 m of the bike's own size; back comes how far the rider sinks and nods
const SIZE = { foxino: 0.795, rob: 0.66, bear: 0.825, hare: 0.902, cat: 1.05, raccoon: 0.902, otter: 1.0, panda: 1.09 };
function suspension(sc, who) {
  const n = (x) => sc.getObjectByName(x), slide = n('fork_slide'), swing = n('swing'), shock = n('shock'); if (!slide || !swing) return null; const y0 = slide.position.y, z0 = slide.position.z, K = (SIZE[who] || 0.8) * RIDER_K, out = { down: 0, pitch: 0 };
  return (f, r) => { f = cl(f, 0, 0.045); r = cl(r, 0, 0.045); slide.position.y = y0 + 0.941 * f; slide.position.z = z0 + 0.3386 * f; const a = r / 0.2539, c = Math.cos(a), s = Math.sin(a), y = 0.128 - 0.096 * c - 0.06 * s, z = 0.108 - 0.096 * s + 0.06 * c; swing.rotation.x = -a; if (shock) { shock.rotation.x = Math.atan2(y, z); shock.scale.z = Math.hypot(y, z) / 0.17102; } out.down = K * (0.941 * f + r) / 2; out.pitch = (0.941 * f - r) / 0.614; return out; };
}
// Foxino's shadow is drawn from a coarse copy of his body: the same points and bones, about a fifth of the triangles, only in the sun's pass (as shadowTwin in climb.js). The body itself stays as it is
let twinM = null;
function shadowTwin(o, cells = 30) {
  const g = o.geometry, p = g.attributes.position, j = g.attributes.skinIndex, w = g.attributes.skinWeight, I = g.index, box = new THREE.Box3().setFromBufferAttribute(p), sz = box.getSize(new THREE.Vector3()), h = Math.max(sz.x, sz.y, sz.z) / cells, first = new Map(), to = new Int32Array(p.count), out = [], seen = new Set();
  for (let i = 0; i < p.count; i++) { let b = 0; for (let k = 1; k < 4; k++) if (w.getComponent(i, k) > w.getComponent(i, b)) b = k; const key = `${Math.floor((p.getX(i) - box.min.x) / h)},${Math.floor((p.getY(i) - box.min.y) / h)},${Math.floor((p.getZ(i) - box.min.z) / h)},${j.getComponent(i, b)}`; if (!first.has(key)) first.set(key, i); to[i] = first.get(key); }
  for (let i = 0; i < I.count; i += 3) { const a = to[I.getX(i)], b = to[I.getX(i + 1)], c = to[I.getX(i + 2)]; if (a === b || b === c || a === c) continue; const m = Math.min(a, b, c), k = m === a ? `${a},${b},${c}` : m === b ? `${b},${c},${a}` : `${c},${a},${b}`; if (!seen.has(k)) { seen.add(k); out.push(a, b, c); } }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', p); G.setAttribute('skinIndex', j); G.setAttribute('skinWeight', w); G.setIndex(out); G.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); G.setDrawRange(0, 0);
  const t = new THREE.SkinnedMesh(G, twinM ||= new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); t.name = 'ShadowTwin'; t.bind(o.skeleton, o.bindMatrix); t.castShadow = true; t.receiveShadow = false; t.frustumCulled = false; t.onBeforeShadow = () => G.setDrawRange(0, Infinity); t.onBeforeRender = () => G.setDrawRange(0, 0); o.add(t); o.castShadow = false; o.userData.noCast = true; return t;
}
// ---------- a rider on his downhill bike, with his clips ----------
// given: the teacher's board has 20 riders, it loads each file once and brings a copy. helm: the number of his helmet's colour in the class (0 = his own), own: materials of his own (a classmate who fades)
const MODEL_V = { 'rob-lite': 6, 'bear-lite': 6 }, modelV = (file) => MODEL_V[file.replace(/-m$/, '')] || 5;   // (the number behind ?v= of a rider's file)
let HELM = null; const helmMat = (m) => toyMaterial('plastic', { map: m.map, side: m.side, own: true, kick: 0.9, cap: 0.1 });
async function makeRider(E, file, cast, given, helm, own) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const at = cast ? file + MOB : `${file === 'foxino-ride' ? file : file.replace('-ride', '-lite')}-m`, g = given || await L.loadAsync(`models/mtb2/${at}.glb?v=${modelV(at)}`), sc = g.scene, root = new THREE.Group(), body = new THREE.Group(), who = file.replace(/ino-ride|-lite/, ''); if (HELM && helm != null) HELM.helmPrep(THREE, sc, who); sc.scale.setScalar(RIDER_K); body.add(sc); root.add(body); E.scene.add(root);
  sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = cast && o.isSkinnedMesh; if (!o.castShadow) o.userData.noCast = true; o.receiveShadow = false; if (o.isSkinnedMesh) o.frustumCulled = false; }); applyToy(sc, { cast: cast ? undefined : false, own }); if (cast) { const L = []; sc.traverse((o) => { if (o.isSkinnedMesh) L.push(o); }); const n = (o) => (o.geometry.index ? o.geometry.index.count : 0), top = Math.max(...L.map(n)); for (const o of L) if (n(o) > 9000) shadowTwin(o); else if (n(o) < top || top > 9000) { o.castShadow = false; o.userData.noCast = true; } }
  const n = (nm) => sc.getObjectByName(nm), bikeN = n('mtb_bike'), bs = bikeN ? bikeN.scale.x : 0.8, fork = n('fork_bars'), rest = fork ? fork.quaternion.clone() : null, axis = new THREE.Vector3(0, 0.941, 0.337).normalize(), q = new THREE.Quaternion(), wF = n('wheel_front'), wR = n('wheel_rear');
  const levels = [[], [], []]; sc.traverse((o) => { const m = /_LOD(\d)$/.exec(o.name); if (m) levels[+m[1]].push(o); }); const glow = n('HeadGlow'); if (glow) glow.visible = false;
  const mixer = new THREE.AnimationMixer(sc), acts = {}; for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  if (cast || given) for (const [k, b] of [['trick_frontflip', 'trick_backflip'], ['trick_720', 'trick_360'], ['trick_backflip_nohander', 'trick_backflip']]) if (!acts[k] && acts[b]) acts[k] = acts[b];   // (a light rider without the three newest tricks shows the nearest one)
  const R = { root, body, sc, mixer, acts, cur: '', curT: 0, cv: 0, lv: -1,
    lod(l) { if (l === R.lv) return; R.lv = l; levels.forEach((L, i) => L.forEach((o) => { o.visible = i === l; })); }, lamp(on) { if (glow) glow.visible = on; },   // (one level of the bike is drawn: 0 = the player's, 1 = near, 2 = far)
    wb: 0.614 * bs * RIDER_K, wr: 0.19 * bs * RIDER_K, dur: (nm) => (acts[nm] ? acts[nm].getClip().duration : 1.2),
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return; a.timeScale = speed; if (name === R.cur && !ONCE.has(name)) return; const old = acts[R.cur]; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); if (R.B) { if (old && old !== a) old.stop(); if (fade > 0) R.B.over(name); else R.B.cut(); } else if (old && old !== a) a.crossFadeFrom(old, fade, false); R.cur = name; R.curT = 0; },
    busy() { const a = acts[R.cur]; return !!a && ONCE.has(R.cur) && a.time < a.getClip().duration - 0.04; }, steer(v) { if (fork) fork.quaternion.copy(rest).multiply(q.setFromAxisAngle(axis, cl(v, -0.3, 0.3))); }, spin(v, dt) { const w = v / R.wr * dt; if (wF) wF.rotation.x -= w; if (wR) wR.rotation.x -= w; } };
  R.face = E.faceRig ? E.faceRig(sc) : null; if (R.face && !R.face.ok) R.face = null; R.smile = (t) => { if (R.face) R.face.smile(t); };
  R.tick = (dt, rdt = dt, o = R.o || IDLE) => { if (R.B) R.B.tick(dt, rdt, o); else mixer.update(dt); R.curT += dt; if (R.face) { R.face.auto(R.cur); R.face.update(Math.min(0.1, dt)); } };
  for (const k of ['carve_left', 'carve_right']) if (acts[k]) { acts[k].play(); acts[k].weight = 0; }
  // the bend, mixed into whatever runs: + = left. The fork turns by exactly the angle the hands of the clip expect
  R.carve = (lean, dt, wob) => { const c = R.cv += ((BENDS_WITH.has(R.cur) ? cl(-lean / 0.46, -1, 1) : 0) - R.cv) * ease(BENDS_WITH.has(R.cur) ? 6 : 14, dt), l = Math.max(0, c), r = Math.max(0, -c); for (const k in acts) acts[k].weight = 1 - l - r; acts.carve_left.weight = l; acts.carve_right.weight = r; R.steer(10 * Math.PI / 180 * (l - r) + wob); };
  R.sus = suspension(sc, /^foxino/.test(file) ? 'foxino' : file.split('-')[0]);
  R.helm = 0; R.wear = (h) => { if (HELM && helm != null) HELM.helmSet(R, who, h, false, helmMat); }; if (helm) R.wear(helm);
  R.lod(cast && !LOW ? 0 : 1); R.play('idle_start', 0); return R;
}
// alive on top of the clips (mtb2life.js): the player, the rivals and the classmates beside him; the teacher's board with its twenty does without
const IDLE = { wait: true, look: null }, alive = (R, seed, mass = 1) => { if (!R || !R.acts.ready) return R; const c = R.cur, B = makeBikeLife(THREE, R, { seed, mass }); for (const k in R.acts) R.acts[k].stop(); for (const k of ['carve_left', 'carve_right']) if (R.acts[k]) { R.acts[k].play(); R.acts[k].weight = 0; } if (B.ok) R.B = B; R.cur = ''; R.play(c || 'idle_start', 0); return R; };
// what he has in his mind: the bend that comes, and what he looks at. The cards stand round the lens; in the air he looks at his landing, else down the trail, a moment earlier than he turns; a rival now and then at the one beside him
const bendAt = (s, v) => { const a = T.heading(Math.min(T.S1, s + 2.5)) - T.heading(Math.max(T.S0, s - 2.5)), k = Math.atan2(Math.sin(a), Math.cos(a)) / 5; return cl(Math.atan(v * v * k / 9.8) * 0.82 / 0.46, -1, 1); };
function mind(E, st, R, rdt) {
  const o = R.o || (R.o = { st, see: null, P: [0, 1, 2].map(() => new THREE.Vector3()), W: [0, 1, 2].map(() => new THREE.Vector3()) }), me = st === S.st, c = E.camera, e = c.matrixWorld.elements, P = R.root.position, d = c.position.distanceTo(P), A = st.air, q = !!S.q && !S.q.res; o.st = st; o.me = me; o.wait = S.phase === 'menu' || S.phase === 'start' || (st.fin && st.v < 2.5);
  o.far = !me && !o.wait && d > (o.far ? 21 : 24); if (o.far) return o; o.q = q && (me || !!A); o.bend = A ? 0 : bendAt(st.s + 1 + st.v * 0.5, st.v); o.now = R.cv; o.push = !A && Math.abs(o.bend) < 0.3 && Math.abs(st.lean) < 0.08 && Math.abs(st.pitch) < 0.3 && !C.jumps.some((j) => st.s > j.foot - 16 && st.s < j.lip); o.look = null; o.lookK = 1;
  const f = R.B ? R.B.L.facing(c.position) : 0; o.see = R.cur !== 'trick_superman' && (f > 0.12 || (o.see && f > -0.15));   /* (stretched out flat he looks where he flies: to the lens his neck would have to turn right over) */
  if ((o.wait || (o.q && me)) && o.see) { const w = o.wait ? 0.28 : 0.2; o.W.forEach((x, i) => { const a = (i - 1) * d * w; x.set(c.position.x + e[0] * a - e[4] * d * 0.1, c.position.y + e[1] * a - e[5] * d * 0.1, c.position.z + e[2] * a - e[6] * d * 0.1); }); o.look = o.W; o.lookK = o.wait ? 0.8 : 1; return o; }
  if (o.wait) return o; const s = A ? (A.f.s1 ?? st.s + 5) + 3 : st.s + cl(st.v * 0.85, 5, 15); T.pos(Math.min(T.S1, s), dOf(st, Math.min(T.S1, s)), _b); const y = T.ride(Math.min(T.S1, s)) + (A ? 0.2 : 0.9); o.P[0].set(_b.x, y, _b.z); o.P[1].copy(o.P[0]); o.look = o.P[0]; o.lookK = A ? 0.7 : 0.85;
  if (!me) { const M = S.me.root.position; if (!A && P.distanceTo(M) < 5 && R.B && R.B.L.facing(M) > 0.05) { o.P[2].set(M.x, M.y + 1, M.z); o.look = o.P; } }
  return o;
}
// where a rider is and what he does; the same rules move the player and the rivals. res: his answers, by question id: { ok, k (the path he takes) }
const wordAt = (E, more = 0) => { const p = S.me.root.position.clone(); p.y += (innerWidth > innerHeight ? 1.5 : 2.2) + more; E.camera.updateMatrixWorld(); const v = p.clone().project(E.camera); const top = Math.min(0.64, 1 - 200 / innerHeight); if (v.y > top) { v.y = top; p.copy(v.unproject(E.camera)); } return p; };   // (where a word pops up: over him, never over the top bar or the question)
const newState = (o = {}) => ({ s: C.start.riders, v: 0, off: 0, k: 1, bonus: false, air: null, y: 0, vy: 0, lean: 0, pitch: 0, yaw: 0, steer: 0, wob: 0, slowT: 0, boostT: 0, fall: null, sq: 0, sqV: 0, sprint: 0, falls: 0, su: [0, 0], suV: [0, 0], forkEnd: 0, fin: false, finT: 0, res: {}, ...o });
const WAVE = 6;   // (metres from one roller to the next, as in course.json)
const dOf = (st, s) => T.pathD(s, st.k) + st.off * (1 - 0.35 * T.spread(s));

// one step of a ride. want(st) = the speed he aims for; ev(name, data) tells the game what happened
function step(st, dt, vt, ev) {
  st.wob = Math.max(0, st.wob - dt); st.boostT = Math.max(0, st.boostT - dt); st.slowT = Math.max(0, st.slowT - dt); st.sprint = Math.max(0, st.sprint - dt);
  if (st.fall && !st.air) { const Q = st.fall, t0 = Q.t, L = FALL[Q.kind]; Q.t += dt; const c0 = along(L.w, t0), c1 = along(L.w, Q.t); for (const n of ['sit', 'hop', 'back']) if (c0 < L[n] && c1 >= L[n]) ev(n, Q); st.v += (along(L.v, Q.t) - st.v) * ease(24, dt); st.s += st.v * dt; if (Q.t >= L.end) { st.fall = null; st.v = Math.max(st.v, 8); st.sprint = 1.3; ev('up', Q); } }   // (he rolls, slides, runs after his bike, jumps on and sprints)
  else if (!st.air) {
    st.v += (vt - st.v) * ease(vt < st.v ? 1.5 : st.s < 24 ? 1.2 : 2.2, dt); const s0 = st.s; st.s += st.v * dt;
    for (const J of C.jumps) if (s0 < J.lip && st.s >= J.lip) { const r = st.res[J.id], f = T.flight(J); st.air = { J, f, u: 0, t: 0, ok: r ? r.ok : null, tu: 0.3, kind: 1 + (J.q + st.falls) % 2, lift: 0, liftU: 0 }; st.s = J.lip; ev('takeoff', st.air); }
    const F = T.fork(st.s); if (F && !st.air) for (const B of [C.fork.kick, C.fork.bonus]) { const two = B === C.fork.bonus, lip = F.s0 + B.x + B.len; if ((!two || st.bonus) && s0 < lip && st.s >= lip) { const y0 = T.ride(lip - 0.001, dOf(st, lip), two), y1 = T.ride(lip + B.D, dOf(st, lip + B.D)); st.air = { kick: F, two, f: { D: B.D, T: B.T, H: B.H, s0: lip, s1: lip + B.D, v: B.D / B.T, y: (u) => y0 + (y1 - y0) * u + 4 * B.H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * B.H * (1 - 2 * u)) / B.T }, u: 0, t: 0, ok: st.bonus, lift: 0, liftU: 0 }; st.s = lip; ev('takeoff', st.air); } }
  } else {
    const A = st.air, f = A.f; A.t += dt; A.u = Math.min(1, A.u + dt / (A.T || f.T)); st.s = f.s0 + f.D * A.u; st.v = f.D / (A.T || f.T);
    if (A.u >= 1) { st.air = null; st.s = f.s1; st.v = Math.min(st.v, LAND_V); st.sqV -= A.J && !A.ok ? 0.3 : A.J && A.J.big ? 1.2 : A.kick ? 0.4 : 0.7; if (A.J && !A.ok) { st.falls++; st.fall = { t: 0, kind: A.kind }; } else hit(st, A.J && A.J.big ? 2.6 : A.J ? 2.1 : 1.5); ev('land', A); }
  }
  // his height: on the trail or in the air (lift: a late right answer throws him up once more)
  const A = st.air; st.y = A ? A.f.y(A.u) + (A.lift ? 4 * A.lift * (() => { const w = (A.u - A.liftU) / (1 - A.liftU); return w * (1 - w); })() : 0) - (A.low ? A.low * sm(A.u / 0.2) * sm((1 - A.u) / 0.35) : 0) : T.ride(st.s, dOf(st, st.s), st.bonus && !!T.fork(st.s));
  st.sqV += (-st.sq * 190 - st.sqV * 15) * dt; st.sq = cl(st.sq + st.sqV * dt, -0.2, 0.12);   // (squash and stretch: a spring that landings push down)
}
const LEAN = 0.6;   // (so far he may lean against the ground under him: his clip lays the bike 20 degrees further, at 0.7 the inner pedal is in the earth)
const _a = {}, _b = {}; let _v = null, _n = null;
function pose(st, R, dt, snap) {
  const s = st.s, half = R.wb / 2; T.pos(s - 0.35, dOf(st, s - 0.35), _a); T.pos(s + 0.35, dOf(st, s + 0.35), _b); const yaw = Math.atan2(_b.x - _a.x, _b.z - _a.z); let dy = yaw - st.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); st.yaw = snap ? yaw : st.yaw + dy * ease(14, dt);
  const h1 = headAhead(st, s + 1.6), h0 = headAhead(st, s - 0.4); let dh = h1 - h0; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); const k = dh / 2, A = st.air;   // (curvature, 1/m: + = to the left)
  const d0 = A || st.far ? 0 : dOf(st, s), gr = A || st.far ? 0 : -Math.atan(T.ride(s, d0 + 0.5) - T.ride(s, d0 - 0.5)), lean = A || st.far ? 0 : st.fall ? gr : cl(cl(-Math.atan(st.v * st.v * k / 9.8) * 0.82, -0.8, 0.8), gr - LEAN, gr + LEAN); st.lean += (lean - st.lean) * (snap ? 1 : ease(st.fall ? 16 : 8, dt));   // (on the ground he lies as the trail lies: in a steep bend he would sink into it)
  const pg = A ? Math.atan2(A.f.dy(A.u), Math.max(5, st.v)) * 0.75 : st.far ? st.far.pi || 0 : Math.atan2(T.ride(s + half, dOf(st, s), st.bonus && !!T.fork(s)) - T.ride(s - half, dOf(st, s), st.bonus && !!T.fork(s)), R.wb); st.pitch += (pg - st.pitch) * (snap ? 1 : ease(A ? 7 : 22, dt));
  T.pos(s, dOf(st, s), _a); const wb = st.wob > 0 ? 0.24 * Math.sin(S.uT * 15) * Math.min(1, st.wob) : 0;
  R.root.position.set(_a.x, st.y, _a.z); R.root.rotation.set(-st.pitch, st.yaw + wb * 0.5, st.lean + wb, 'YXZ'); R.body.scale.set(1 - st.sq * 0.12, 1 + st.sq * 0.25, 1 - st.sq * 0.12); st.wb = wb; tumble(st, R); if (!A) R.spin(st.v, dt);
}
// the superman 360: the whole rider turns round his own middle (every other trick turns inside its clip)
function tumble(st, R) {
  if (st.turn) { const t = st.turn; R.body.rotation.set(t[0], t[1], t[2], 'YXZ'); R.body.position.set(t[3], t[4], t[5]); return; }   // (a friend: as his own phone says)
  const A = st.air, B = R.body, y = A && A.ok && A.J && A.trick === TWIST ? 2 * Math.PI * sstep(0.08, 0.88, (A.u - A.liftU) / Math.max(0.05, 1 - A.liftU)) : 0;
  if (!y) { if (B.rotation.y || B.position.y) { B.rotation.set(0, 0, 0); B.position.set(0, 0, 0); } return; }
  B.rotation.set(0, y, 0, 'YXZ'); B.position.set(0, 0, 0);
}
// where the clip of a trick stands: off the lip he throws himself into it in half a second, hangs there stretched out or upside down for as long as the question is open,
// (the three tricks he holds go half way back and open again, so he is never a picture), and a right answer lets the rest go. A rival who does not know the word falls out of it on the way down
function fly(st, R, dt, rdt) {
  const A = st.air; if (!A || !/^trick_/.test(R.cur) || st.far) return; const a = R.acts[R.cur], d = a.getClip().duration, was = A.ct || 0; let t;
  if (A.kick) t = d * A.u;
  else if (!A.ok && A.rival) { if (A.u > 0.5) { R.play(FALL[A.kind].air, 0.08, 0.5 / Math.max(0.1, (1 - A.u) * A.f.T)); return; } t = HANG[0] + (HANG[1] - HANG[0]) * A.u; t = Math.min(t, d * A.u * 2.2); }
  else if (!A.ok || A.rival) { A.hangT = (A.hangT || 0) + (A.rival ? dt : rdt); const h = A.hangT - 0.5; t = A.rival ? d * A.u : h > 0 && POSE.has(R.cur) ? OPEN + (HANG[0] - OPEN) * Math.exp(-h * 3) - BACK[R.cur] * (0.5 - 0.5 * Math.cos(h * 3)) ** 1.6 : A.hangT < 0.5 ? HANG[0] * Math.sin(A.hangT * Math.PI) : HANG[0] + (HANG[1] - HANG[0]) * (1 - Math.exp(-(A.hangT - 0.5) / 4)); }
  else { if (A.t0 == null) A.t0 = was; const w = cl((A.u - A.liftU) / Math.max(0.02, 0.97 * (1 - A.liftU)), 0, 1); if (POSE.has(R.cur)) { const h = Math.max(A.t0, HANG[1]), x = (w - 0.42) / 0.58; t = w < 0.42 ? A.t0 + (h - A.t0) * sm(w / 0.24) : h + (d - h) * (0.5 * x + 0.5 * sm(x)); } else t = A.t0 + (d - A.t0) * (0.55 * w + 0.45 * sm(w)); }
  t = cl(POSE.has(R.cur) && !A.ok && !A.rival && !A.kick ? t : Math.max(t, was), 0, d - 0.002); a.paused = false; a.timeScale = dt > 1e-6 ? (t - was) / dt : 0; a.time = was; A.ct = t;   // (the mixer adds the rest)
}
// a fall: his clip runs on its own clock (FALL.w)
function crash(st, R, dt) { const Q = st.fall, L = Q && FALL[Q.kind], a = L && R.cur === L.clip && R.acts[L.clip]; if (!a) return; const t = Math.min(along(L.w, Q.t), a.getClip().duration - 0.002), was = a.time; a.paused = false; a.timeScale = dt > 1e-6 ? cl((t - was) / dt, 0, 4) : 0; }
// fork and shock: rough ground, the crouch before a lip, free wheels in the air, a deep dip on landing. When the bike sinks he sinks with it, the wheels stay on the ground
const hit = (st, k) => { st.suV[0] += k * 0.85; st.suV[1] += k; };
function spring(st, R, dt) {
  if (!R.sus) return; const low = !st.air && !st.far && !st.fall && S.phase !== 'menu', n = (s) => 0.006 * (1 + Math.sin(s * 3.1) * 0.6 + Math.sin(s * 5.3 + 1) * 0.4) * Math.min(1, st.v / 14), base = low ? (R.cur === 'crouch' ? 0.026 : 0.006) : 0, h = dt / 2;
  for (let i = 0; i < 2; i++) { const to = base + (low && T.surface(st.s, st.k) !== 'wood' ? n(st.s + (i ? 0 : R.wb)) : 0); for (let j = 0; j < 2; j++) { st.suV[i] += (-(st.su[i] - to) * 484 - st.suV[i] * 17) * h; st.su[i] = cl(st.su[i] + st.suV[i] * h, -0.02, 0.046); } }
  const { down, pitch } = R.sus(st.su[0], st.su[1]); R.sc.position.y = -down; R.sc.rotation.x = pitch;
}
function headAhead(st, s) { T.pos(s - 0.4, dOf(st, s - 0.4), _a); T.pos(s + 0.4, dOf(st, s + 0.4), _b); return Math.atan2(_b.x - _a.x, _b.z - _a.z); }
function clips(st, R) {
  if (S.phase === 'menu' || S.phase === 'start') { if (R.cur !== 'idle_start') R.play('idle_start', 0.3); return; }
  if (st.fin && st.v < 2.5) { if (R.cur !== 'cheer') R.play('cheer', 0.3); return; } if (st.far || st.turn) return; if (st.fall || st.air || R.busy()) return;
  const s = st.s, roll = C.features.find((f) => f.kind === 'rollers' && s > f.s0 - 0.6 && s < f.s1), F = T.fork(s), J = C.jumps.find((j) => s > j.foot - 1.5 && s < j.lip), B = F && [C.fork.kick, st.bonus ? C.fork.bonus : null].find((b) => b && s > F.s0 + b.x - 1.5 && s < F.s0 + b.x + b.len), lip = J ? J.lip : B ? F.s0 + B.x + B.len : 0;
  if (lip) { if ((lip - s) / Math.max(4, st.v) < 0.24) R.play('spring', 0.05); else if (R.cur !== 'crouch') R.play('crouch', 0.28); return; }   // (up the ramp: deep and still, then he springs)
  if (roll) { if (R.cur !== 'pump_roll') R.play('pump_roll', 0.2, 0); R.acts.pump_roll.time = ((((s - roll.s0 - WAVE / 2) / WAVE) % 1) + 1) % 1 * 0.5; return; }   // (over a roller: arms and legs follow the wave)
  const bend = Math.abs(st.lean) > 0.08, soon = C.jumps.some((j) => s > j.foot - 16 && s < j.foot), sprint = !bend && !soon && st.pitch > -0.3 && (st.sprint > 0 || (st.s > 24 && st.v < 11)), pd = R.acts.pedal_sit;
  // out of the saddle, the bike swinging under him: only right after a crash and out of slow places. The clip fades in and out with the cranks level, so his feet stay on the pedals
  if (R.cur === 'pedal_sit' && pd) { const wrap = pd.time < R.pt; R.pt = pd.time; pd.timeScale = R.curT < 0.12 ? 0 : 1; if (R.curT < 0.2 || sprint || !(wrap || bend)) return; } else if (sprint && pd && R.curT > 0.12) { R.play('pedal_sit', 0.12, 0); pd.timeScale = 0; R.pt = 0; return; }
  const want = soon || bend ? 'ready' : st.pitch < -0.36 ? 'steep' : st.boostT > 0 || st.v > 19 ? 'tuck_low' : 'ready';   // (the attack position on the straights, in the bends and before the jumps; hips far back down a wall; at full speed he makes himself small)
  if (want !== R.cur && (R.curT > 0.3 || bend || ONCE.has(R.cur))) R.play(want, 0.3);
}

export default {
  id: 'mtb', blurb: '', bestKey: 'toytrail', bestShown: (s) => `${s} points`,   // (a new best-score key: the old game keeps its own)
  look2: true, mood: 'toy-wild', light: { sky: 'day', skyYaw: 0.3, sunDir: [0.84, 0.55, -0.2], sun: 0xfff1cf, sunI: 2.4, hemiSky: 0xbfe3ff, hemiGround: 0x8a78c8, hemi: 1.0, rim: 0xffedc7, rimI: 0.4, exposure: 1.0, fog: [26, 140], fogColor: 0xe6dfb4, env: 0.4, flakes: 0, flakeA: 0 },   // (Coder 3's wild forest: a low golden sun from the side, long patches of light on the trail)
  async build(E, prog) {
    THREE = E.THREE; _v = new THREE.Vector3(); _n = new THREE.Vector3(); document.body.classList.add('mtb2'); if (!document.getElementById('mtb2Css')) { const st = document.createElement('style'); st.id = 'mtb2Css'; st.textContent = CSS; document.head.appendChild(st); }
    prog(5, 'Drawing the map…'); const GL = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), load = (f) => GL.loadAsync(`models/mtb2/${f}`).then((g) => g.scene, () => null), kits = Promise.all([Promise.all([load('forest-kit.glb?v=4'), load('wild-kit.glb?v=4'), load('break-bridge.glb?v=2')]).then(([a, b, c]) => { if (a && b) a.add(...b.children); if (a && c) a.add(...c.children); return a || b; }), Promise.all([load('forest-places.glb?v=2'), load('extreme-sets.glb?v=5'), load('ramp-kit.glb?v=2'), load('raw-sets.glb?v=2')]).then((L) => { const a = L.find(Boolean); for (const x of L) if (x && x !== a) a.add(...x.children); return a; }), load('far-hills.glb?v=2'), Promise.all(LAYOUTS.map((n) => fetch(`models/mtb2/layout-${n}.json?v=7`).then((r) => r.json()).catch(() => [])))]);   // (whatever does not arrive is replaced by the simple shapes in mtb2world.js)
    C = await (await fetch(`models/mtb2/course.json?v=${COURSE_V}`)).json(); C.moments.start = { s0: 0.6, s1: C.moments.drop.s1 }; C.moments.tree.d = 6.2; T = makeTrack(C); places(C, T); S.act = makeAct(E, { T, C, dOf }); TOTAL = C.ride.answer.total; QL2 = [...C.jumps, ...C.forks].sort((a, b) => a.q - b.q);
    prog(20, 'Raking the trail…'); E.scene.traverse((x) => { if (x.isDirectionalLight && x.castShadow) S.sun = x; }); if (!E.sun) E.sun = S.sun;   // (the kit's tree shade reads the sun's side there)
    TW = toyWorld(E, 'wild', { fog: [26, 140], ahead: new THREE.Vector3(0, 0, 1) }); SH = makeShade(E); const [kit, sets, hills, layouts] = await kits; W = await makeWorld(E, T, { low: LOW, shade: SH, kit, sets, hills, layouts }); E.groundAt = null; E.drawDist = 900;
    prog(60, 'Pumping up the tyres…'); if (CL || CAST) HELM = await import('./mtb-helmet.js?v=3').catch(() => null); const [me, ...rs] = await Promise.all([CL ? makeRider(E, CL.file, true, null, CL.helm).catch(() => makeRider(E, 'foxino-ride', true, null, CL.helm)) : makeRider(E, 'foxino-ride', true), ...(CL || CAST || QS.get('solo') === '1' ? [] : RIVALS.map((r) => makeRider(E, r.file, false).catch(() => null)))]); S.me = alive(me, 4); S.racers = rs.map((R, i) => alive(R, 11 + 7 * i, RIVALS[i].name === 'Bruno' ? 1.5 : 1)).map((R, i) => (R ? { R, def: RIVALS[i], name: RIVALS[i].name, st: null } : null)).filter(Boolean);
    if (/[?&]party=1/.test(location.search) && window.parent !== window) { const fr = S.racers.find((r) => r.def.file === 'hare-ride'); if (fr) { fr.friend = true; fr.name = (QS.get('fname') || 'Friend').slice(0, 12); fr.def = { ...fr.def, lane: 1 }; for (const r of S.racers) if (r !== fr) { r.def = { ...r.def, lane: -1, slot: r.def.slot === 2 ? 1 : r.def.slot }; } S.slot = 2; } }   // (two players: the friend has the right side for himself, the two others ride on the left)
    FA = makeFastAsk(E, { total: QL2.length, burst: 'drops', gap: 0 }); if (FA.warmFx) FA.warmFx(); FX = makeToyFx(E, { low: LOW }); FX.power = FX.hit; if (FX.clods) FX.dust = (p, k = 1) => FX.clods(p, Math.min(0.9, 0.5 * k)); FX.warm();   /* (no balls in this game: sparks and torn earth) */ BL = makeBlobs(E.scene, 4); S.beams = makeBeams(E, W.beams, { low: LOW, k: 0.6, color: 0xffd894 }); S.map = makeMap(T, C); document.body.append(S.map.el); S.ui = makeUI(E, { name: 'MOUNTAIN BIKE' }); S.snd = makeSound(E); S.big = await makeBig(E, { T, C, act: S.act, W, FX, snd: S.snd, low: LOW, find: W.geo }); S.fires = W.flames; S.fi = S.smT = 0;   // (the torches at the start tower and at the monster ramp)
    { const M = C.moments, big = S.big.root.children; S.far = [[big.filter((x) => /^(Deck|Post|Chips|Rope)/.test(x.name)), M.bridge.s0 - 155, M.bridge.s1 + 9], [big.filter((x) => /^(FallingTree|StartFlap)/.test(x.name)), -1e9, M.tree.s + 30]]; } S.marks = QL2.map((Q) => (Q.lip ?? Q.s0) / C.finish.s);
    { const s = C.finish.podium, p = T.pos(s, 0, {}); const podium = sets && sets.getObjectByName('podium'); S.podFires = []; S.pod = makePodium(E, { x: p.x, y: T.ride(s, 0), z: p.z, yaw: T.heading(s) + Math.PI, FX, stump: podium }); if (podium) S.podFires = [9, 10].map((i) => sets.getObjectByName('Flare_' + i)).filter(Boolean).map((x) => { podium.add(x); return x; }); S.water = C.brook.rows.map(([a, d]) => { const b = T.pos(a, d, {}); return [b.x, b.z]; }); }
    this.reset(E); window.MTB2 = { S, T, W, C, FA, FX, TW, SH }; if (CL) { CL.onPodium = (m) => this.clsPodium(E, m); CL.onHelm = (h) => S.me.wear(h); S.mt = await import('./mtb2mates.js?v=2').then((m) => m.makeMates(E, { THREE, S, T, C, CL, CLR, BL, makeRider: async (...a) => alive(await makeRider(...a), 20 + 7 * (S.mateN = (S.mateN || 0) + 1)), modelV, newState, dOf, pose, toyMaterial, low: LOW, game: this, lift: (x, dt) => S.big.lift(x, dt) })).catch((e) => { console.warn('no classmates', e); return null; }); }   /* (the nearest three ride beside him) */ prog(98, 'Ready to ride!');
  },
  reset(E) {
    const seed = raceSeed(), rng = mulb(seed), rng2 = mulb(seed ^ 0x5bd1e995); S.slots = C.forks.map(() => Math.floor(rng2() * 3));   // (two players: the same path of a fork is the right one on both phones)
    if (FA) FA.reset(); if (FX) FX.clear(); if (S.pod) S.pod.hide(); W.reset(); S.act.reset(); if (S.big) S.big.reset(); S.camWas = 0; Object.assign(S, { phase: 'menu', q: null, qn: 0, pts: 0, clock: 0, time: 0, race: 0, over: 0, ans: '', partDue: 0, upAt: -9, log: [], falls: 0, can: 0.1, dustT: 0, cam: null, uT: 0, slowTop: 0, fovK: 0, run: 0, tricks: 0, dress: {}, wet: 0, wetT: 0, pod1: false });
    S.st = newState({ off: C.start.slots[S.slot], s: C.start.riders }); for (const r of S.racers) { r.st = newState({ off: C.start.slots[r.def.slot], s: C.start.riders }); r.lane = r.def.lane; r.pass = false; r.plan = Object.fromEntries(QL2.map((Q) => { const ok = rng() < r.def.know; return [Q.id, { ok, at: r.def.think * (0.7 + 0.7 * rng()), k: Math.floor(rng() * 3) }]; })); }
    if (S.mt) S.mt.reset(); E.slow = 1; for (const [st, R] of this.all()) { step(st, 0, 0, () => {}); pose(st, R, 0, true); R.play('idle_start', 0); } this.camera(E, 0, true); E.snapCam();
  },
  all: () => [[S.st, S.me], ...(S.mt ? S.mt.list() : S.racers.map((r) => [r.st, r.R]))],
  menu() { S.phase = 'menu'; S.cam = null; },
  async cast(E) { S.board = await (await import('./mtb2cast.js?v=2')).start(E, { THREE, S, T, W, C, FX, TW, SH, CLR, makeRider, modelV, makeBlobs, toyMaterial, newState, pose, game: this }); },
  async run(E) {
    this.reset(E); if (CL) { if (S.mt) S.mt.hello(); await CL.wait(); this.reset(E); }   // (the class: everybody starts when the teacher presses START; then the round's seed is known)
    S.phase = 'start'; S.t3 = 0; S.big.count(0); E.snapCam(); S.snd.start(); for (const n of ['3', '2', '1']) { E.banner(n, '', 600); await E.wait(0.7); }
    E.banner('GO!', '', 900); S.phase = 'ride'; S.big.go(); S.snd.boost();
    for (const Q of QL2) { await E.until(() => (Q.lip ? S.st.air && S.st.air.J === Q : S.st.s >= Q.open && (!S.st.fall || S.st.fall.t > 1.74))); await this.ask(E, Q); }   // (a fork's question waits until he is back on his bike)
    await E.until(() => S.st.fin); S.snd.finish(this.order().findIndex((o) => o === S.st) + 1); E.banner('FINISH!', `${S.pts} points`, 1900); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) { /* no sound */ }
    await E.until(() => S.st.v < 0.4); await E.wait(1.4); if (CL) { S.snd.stop(true); E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: '' }); return; }   // (the result and the podium come from the teacher's page)
    const place = this.order().findIndex((o) => o === S.st) + 1; S.ui.result({ place, of: S.racers.length + 1, time: S.st.finT, tricks: S.tricks }); S.snd.stop(true);
    E.medalFor = () => [0, 3, 2, 1, 0][place] || 0;   // (a race: the medal goes by place, as in Aqua Islands and the climb; the card still says how many were right)
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${place}${ORD[place - 1]} of ${S.racers.length + 1} · ${E.fmtTime(S.st.finT)} s` });
  },
  // the end: everybody on the stumps (podium-mtb2.js), the player's name plate bright
  podium(E) {
    if (CL) return;
    S.phase = 'podium'; const L = this.order().map((st) => { const r = S.racers.find((x) => x.st === st); return r ? { name: r.name, R: r.R, pts: r.friend && E.friend ? E.friend.pts : undefined, face: r.friend ? '/sports/snow/ui/mtb/head-hare.webp' : undefined } : { name: 'Foxino', R: S.me, me: true, pts: S.racers.some((x) => x.friend) ? S.pts : undefined }; });
    this.still(this.all()); for (const [, R] of this.all()) R.o = { wait: true, look: E.camera.position, lookK: 0.6 }; return S.pod.show(L);
  },
  still(all) { for (const [st, R] of all) { st.fall = st.air = st.far = st.turn = null; st.sq = 0; tumble(st, R); R.body.scale.setScalar(1); R.root.rotation.set(0, 0, 0); R.steer(0); R.carve(0, 1, 0); R.lod(R === S.me && !LOW ? 0 : 1); R.root.visible = true; if (R.face) R.face.hold = null; } S.me.lamp(false); for (let i = 0; i < 4; i++) BL.hide(i); FX.clear(); },
  // a question. At a fork it opens on the run-in; if he has not answered by the split, slow motion stretches the last metres until his TOTAL seconds are over.
  // At a jump it opens as he leaves the lip: his trick begins slowly and what is left of the flight is spread over what is left of the time
  async ask(E, Q) {
    const q = S.q = { Q, t: 0, slow: 0, fork: !!Q.s0 }; S.qn++; const L = { id: Q.id, open: S.st.s, at: +S.clock.toFixed(2), v: +S.st.v.toFixed(1) }; S.log.push(L); q.L = L;
    const r = await FA.ask({ how: 'tap', ...(q.fork && (CL || S.racers.some((x) => x.friend)) ? { slot: S.slots[C.forks.indexOf(Q)] } : {}), tag: `${S.qn} / ${QL2.length}`, left: () => 1 - q.t / TOTAL }); q.res = r; r.late = !!r.timedOut || r.k == null || r.k < 0; L.answered = +q.t.toFixed(2); L.ok = r.ok; L.late = r.late; S.q = null; E.slow = 1; if (r.cancelled) return; S.ans += r.ok ? 'r' : r.late ? 'l' : 'w'; if (CL && !r.ok) CL.missed(E.missed);
    const st = S.st, p = wordAt(E); this.score(E, r); if (r.ok) S.me.smile(1.4);
    if (q.fork) { const right = r.q ? r.q.correct : 1, k = r.ok ? right : r.k != null && r.k >= 0 ? r.k : [0, 1, 2].filter((x) => x !== right)[Math.floor(Math.random() * 2)]; st.k = k; st.res[Q.id] = { ok: r.ok, k }; st.bonus = r.ok; W.dress(Q, right); S.dress[Q.id] = right; st.forkEnd = Q.s1; if (!r.ok) E.pop(r.late ? 'TOO SLOW!' : 'OOPS!', p, 'bad'); return; }
    st.res[Q.id] = { ok: r.ok }; const A = st.air; S.act.on('answer', A); if (!A || A.J !== Q) return; const left = Math.max(0.05, (1 - A.u) * A.f.T), need = Math.max(left, r.ok ? 1.15 : 0.8); A.ok = r.ok; A.T = A.f.T * need / left; A.liftU = A.u; S.over += need - left;   // (over: the flight a late answer makes longer; the race clock of a class does not count it)
    if (r.ok) {   // right: thrown up once more, with air enough to finish the trick big, through three stars
      A.lift = 0.6 + (need - left) * 1.1; S.run++; S.tricks++; if (S.me.B) S.me.B.throwIt(); { const [word, more] = TRICKS[A.trick].length > 13 ? TRICKS[A.trick].split(' ') : [`${TRICKS[A.trick]}!`]; setTimeout(() => { if (st.air === A) E.pop(word, wordAt(E, 0.4), 'perfect', more ? `${more}!` : ''); }, 260); }
      W.stars(Q, Q.stars.map((u) => { const v = A.u + (1 - A.u) * u, x = T.pos(A.f.s0 + A.f.D * v, 0); return [x.x, this.flightY(A, v) + 1.1, x.z, v]; })); A.stars = Q.stars.map((u) => A.u + (1 - A.u) * u); return; }
    S.falls++; A.tu = A.u; A.lift = 0.25; S.run = 0; S.me.play(FALL[A.kind].air, 0.12, 0.5 / need); E.pop(r.late ? 'TOO SLOW!' : 'OOPS!', p, 'bad');   // (wrong or late: he falls out of his trick)
  },
  atLens(E, x, R) { const m = E.camera.matrixWorld.elements, p = R.root.position; return (m[12] - p.x) * m[8] + (m[13] - p.y - 0.6) * m[9] + (m[14] - p.z) * m[10] < (x.air || p.y > m[13] - 0.5 ? 2.6 : 2.3); },   // (a rival right before the lens is not drawn: one who rolls down a drop above it was a giant wheel in the picture)
  // does a rival behind him stand between the lens and him (on the wall ride the lens looks past the others)? Then he is not drawn until the view is free again
  before(E, x, R) { const e = x.s - S.st.s; if (e > -0.5 || e < -9) return x.hid = false; const m = E.camera.matrixWorld.elements, P = S.me.root.position, p = R.root.position, a = [P.x - m[12], P.y + 0.7 - m[13], P.z - m[14]], b = [p.x - m[12], p.y + 0.7 - m[13], p.z - m[14]], t = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); return x.hid = t > 0.05 && t < 1 && Math.hypot(b[0] - a[0] * t, b[1] - a[1] * t, b[2] - a[2] * t) < (x.hid ? 0.85 : 0.62); },
  // the last jump is his alone: a rival whose outline runs into his is not drawn again before he lands (at the other jumps mtb2act.js does this)
  alone(E, x, R) { const A = S.st.air; if (!A || !A.J || !A.J.big) return x.solo = false; if (x.solo) return true; const m = E.camera.matrixWorld.elements, P = S.me.root.position, p = R.root.position, a = [P.x - m[12], P.y + 0.7 - m[13], P.z - m[14]], b = [p.x - m[12], p.y + 0.7 - m[13], p.z - m[14]], t = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); return x.solo = t > 0.05 && Math.hypot(b[0] - a[0] * t, b[1] - a[1] * t, b[2] - a[2] * t) < 0.6 * t + 0.6; },
  behind(E, at) { const e = E.camera.matrixWorld.elements; return _v.set(at.x - e[8] * 1.7, at.y + 0.5 - e[9] * 1.7, at.z - e[10] * 1.7); },   // (a star bursts behind him as the lens sees it, so the trick stays free)
  flightY: (A, u) => { const w = A.lift ? cl((u - A.liftU) / Math.max(1e-6, 1 - A.liftU), 0, 1) : 0; return A.f.y(u) + 4 * (A.lift || 0) * w * (1 - w); },
  score(E, r) { if (!r.ok || r.skipped) return; const streak = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || 9) / 9)); S.pts += 100 + 50 * streak + fast; },   // (the old game's points)
  trick(E, A) { A.trick = A.J.big ? TRICKS.length - 1 : S.run % (TRICKS.length - 1); S.me.play(TRICK_CLIPS[A.trick], 0.03); },   // (the trick begins at the lip: he is stretched out or upside down while he reads; a right answer lets the rest of it go)
  // what happens to the player on the way
  event(E, name, A) {
    S.act.on(name, A); const st = S.st, R = S.me, p = wordAt(E); if (name === 'takeoff') { S.snd.takeoff(); this.dirt(R.root.position, 0.8); if (A.J) { const L = S.log.find((x) => x.id === A.J.id); if (L) L.lip = +S.clock.toFixed(2); this.trick(E, A); } else R.play(A.two ? 'trick_nohander' : 'trick_tabletop', 0.03); }
    else if (name === 'up') { R.play('ready', 0.05); S.upAt = S.clock; E.pop('BACK ON THE BIKE!', p, 'good'); }
    else if (name === 'sit') { S.snd.land(1.3); S.snd.rustle(); this.dirt(R.root.position, 2, 2); if (R.B) R.B.blow(st, 'sit'); }   // (the second hit)
    else if (name === 'hop') { S.snd.land(0.5); this.dirt(R.root.position, 1.1); }   // (up and after his bike)
    else if (name === 'back') { hit(st, 1.6); S.snd.land(0.9); this.dirt(R.root.position, 0.9); }   // (he jumps on)
    else { if (A.J && !A.ok) S.snd.crash(1); else S.snd.land(A.J && A.J.big ? 1.6 : A.kick ? 0.8 : 1); S.snd.hit(A.J ? (A.J.big ? 1.3 : 1) : 0.5); this.dirt(R.root.position, A.J && A.J.big ? 1.9 : A.kick ? 0.9 : 1.4, 2); if (A.J) { const L = S.log.find((x) => x.id === A.J.id); if (L) L.land = +S.clock.toFixed(2); } if (A.ok) { R.play(A.J && A.J.drop ? 'land_drop' : 'land_deep', 0.03); R.smile(1.2); st.boostT = A.kick ? 1.5 : 0.9; S.snd.boost(); if (A.kick) { FX[FX.clods ? 'clods' : 'hit'](R.root.position, 0.6); E.pop(A.two ? 'BOOST x2!' : 'BOOST!', p, 'good'); } else if (A.J.big) E.pop('STOMPED IT!', p, 'perfect'); } else if (A.kick) R.play('land_deep', 0.03);
      else { if (st.fall) R.play(FALL[st.fall.kind].clip, 0.03); if (R.B) R.B.blow(st, 'land'); S.snd.rustle(); this.dirt(R.root.position, 2.2, 3); try { navigator.vibrate && navigator.vibrate([50, 40, 90]); } catch (e) { /* no motor */ } } }
  },
  // earth in the air: Coder 3's clods and dust when they are there, else balls in the colours of the earth
  dirt(p, k = 1, n = 1) {
    if (!FX.clods) { for (let i = 0; i < n; i++) FX.dust(p, k * (1 - i * 0.25), DIRT); return; }
    const st = S.st, fx = Math.sin(st.yaw), fz = Math.cos(st.yaw); if (st.v < 9 || n > 2) { FX.clods(p, Math.min(1, k * 0.5)); if (n > 2 && FX.dustCloud) FX.dustCloud(_v.copy(p).set(p.x + fx * 0.9, p.y, p.z + fz * 0.9), 0.6); return; }
    for (const sd of [-1, 1]) FX.clods(_v.set(p.x + fx * 1.5 - fz * 1.15 * sd, p.y, p.z + fz * 1.5 + fx * 1.15 * sd), Math.min(0.62, k * 0.36));   // (he is fast and the lens flies 4 m behind him: the earth goes up left and right of him, so it never stands between them)
  },
  target(st, open) {   // the speed he aims for (open: he is reading a fork's question)
    const P = C.ride.pace, s = st.s, F = T.fork(s); if (st.fin) return Math.max(0, (C.finish.stop - s) * 0.55);
    const h = T.heading(s + 5) - T.heading(s + 1), bend = Math.sqrt(P.bend / Math.max(0.02, Math.abs(h) / 4)), most = (v) => Math.min(v, Math.max(13, bend));   // (never too fast for the bend: he leans, he does not slide)
    if (s < 26) return P.start; for (const J of C.jumps) if (s > J.lip - 9 && s < J.lip) return J.right.D / J.right.T;   // (the last metres before a lip: the speed of the flight)
    if (F && s > F.s0 && s < F.sIn + 4) { const x = s - F.s0, r = st.res[F.id]; for (const B of [C.fork.kick, st.bonus ? C.fork.bonus : null]) if (B && x > B.x - 3 && x < B.x + B.len) return B.D / B.T; if (r && !r.ok) return x > C.fork.slowAt[0] - 1.5 ? P.slowPath : P.run; }
    const down = T.y(s) - T.y(s + 4); if (st.boostT > 0) return most(P.boost); return most((open ? P.run : P.quick) + (P.chute - P.quick) * sstep(0.7, 2, down));   // (down: metres he falls on the next 4: a chute makes him fast)
  },
  update(E, dt, rdt) {
    if (!S.me || !S.st) return; if (S.pod.on) { const s = C.finish.podium; S.pod.update(rdt); { const L = S.podFires; if (L.length) FX.fire(L[S.fi = (S.fi + 1) % L.length].localToWorld((S.fireAt ||= new THREE.Vector3()).set(0, 0.36, 0)), rdt, 1.1); } FA.update(rdt); FX.update(dt); TW.canopy(0.08); TW.update(rdt); { const g = S.pod.group.position, h = T.heading(s); SH.update(g.x, g.z, Math.sin(h), Math.cos(h)); } W.update(rdt, s, E.camera); W.draw(s, E.camera); S.snd.ride({ v: 0, leaves: 0.7 }); return; } if (S.board) { S.board.update(E, dt, rdt); return; } const st = S.st, riding = S.phase === 'ride'; const q = S.q; S.uT += dt;   // (the cards count real seconds, FA.update(rdt): a tap counts at once in slow motion too)
    if (riding && q && !q.res) {   // the time to answer, in real seconds; the slow motion that keeps it fair
      q.t += rdt; const left = Math.max(0.05, TOTAL - q.t); let slow = 1;
      if (q.fork) { const m = q.Q.s0 - 0.5 - st.s; slow = m < 15 ? cl((Math.max(0.05, m) / Math.max(4, st.v)) / left, 0.02, 1) : cl((m - 14) / Math.max(4, st.v) / Math.max(0.3, 4.2 - q.t), 0.5, 1); } else if (st.air) slow = S.act.slow(st, left);   // (a fork: he keeps his full speed, the world runs a little slower while he reads)   // (the time is over just before he lands: the last moment of the flight shows what happened)
     
      E.slow = slow; if (slow < 0.95) q.L.slow = +((q.L.slow || 0) + rdt).toFixed(2); if (q.t >= TOTAL) FA.pass(-1);
    } else if (S.phase === 'ride' && S.slowTop <= 0) E.slow = q ? 1 : S.big.slow;
    { const L = S.fires.filter(([, s]) => st.s > s - 75 && st.s < s + 50); if (L.length) FX.fire(L[S.fi = (S.fi + 1) % L.length][0], rdt, 1.6); }   // (in turns)
    if (st.s > C.finish.s - 30 && W.smoke.length && (S.smT -= rdt) <= 0) { S.smT = LOW ? 0.16 : 0.09; S.smK = !S.smK; FX.dust(W.smoke[+S.smK], 1.5, S.smK ? [0xff6b5e, 0xff8a6a, 0xd9483f] : [0xffc928, 0xffd95e, 0xf0a81e]); }   // (coloured smoke on both sides of the finish)
    W.lights(S.phase === 'start' ? 2 + Math.floor((S.t3 || 0) / 0.7) : S.phase === 'ride' && st.s < 60 ? 5 : 0);
    if (S.phase === 'start') S.big.count(S.t3 += rdt); S.big.update({ st, phase: S.phase, others: S.racers.map((r) => r.st) }, dt, rdt); for (const [L, a, b] of S.far) for (const x of L) x.visible = st.s > a && st.s < b;   // (the bridge and the tree are only drawn when he is near)
    if (riding && st.air && st.air.J && st.air.J.big && st.air.ok) E.slow = st.air.u > 0.4 && st.air.u < 0.56 ? 0.45 : 1;   // (the big one: a short slow moment at the top)
    if (riding || S.phase === 'done') { S.race += dt; if (!st.fin) { S.clock += rdt; S.time += dt; }   // (race: goes on for the rivals who come in after him)
      st.vt = this.target(st, !!q); const w0 = T.part(st.s).id; step(st, dt, st.vt, (n, d) => this.event(E, n, d)); const w1 = T.part(st.s).id; if (w1 !== w0) { S.partDue = w1; S.log.push({ part: w1, at: +S.clock.toFixed(2) }); }
      if (S.partDue && !st.fall && !(st.air && st.air.J) && S.clock > S.upAt + 1.5) { S.ui.part(C.parts[S.partDue - 1].name); S.partDue = 0; }   // (the name of the new part waits while he falls, flies, and while BACK ON THE BIKE stands there)
      const F = T.fork(st.s), fr = F && st.res[F.id]; if (fr && !fr.ok && !st.air && (fr.hit || 0) < 2 && st.s > F.s0 + C.fork.slowAt[fr.hit || 0] - W.slowAhead(F, st.k, fr.hit || 0)) {   // (a wrong path slows him twice)
        const i = W.slowAt(F, st.k, fr.hit || 0), what = { q2: ['SPLAT!', 'RUSTLE!'], q5: ['RUSTLE!', 'BUMP!'], q12: ['SPLAT!', 'BUMP!'] }[F.id] || ['SPLASH!', 'BUMP!'], w = T.surface(st.s, st.k) === 'water' ? 'SPLASH!' : what[i] || 'OOPS!'; W.slowGone(F, st.k, fr.hit || 0); fr.hit = (fr.hit || 0) + 1; st.wob = 0.9; st.v *= 0.6; S.me.play('wobble', 0.12, 1.3); S.act.on('bump'); if (w === 'SPLASH!' || w === 'SPLAT!') S.snd.splash(); else S.snd.rustle(); if (w === 'SPLASH!') { for (const sd of [-1, 1, -1, 1, -1, 1, -1, 1]) FX.roost(S.me.root.position, _n.set(Math.cos(st.yaw) * sd + 0.25 * Math.sin(st.yaw), 0, -Math.sin(st.yaw) * sd + 0.25 * Math.cos(st.yaw)).normalize(), 1.6); FX.clods(S.me.root.position, 0.6); } else if (w === 'RUSTLE!' && FX.leaves) FX.leaves(S.me.root.position, _n.set(Math.sin(st.yaw), 0, Math.cos(st.yaw)), 1.6); else this.dirt(S.me.root.position, w === 'SPLAT!' ? 1.2 : 0.8); E.pop(w, wordAt(E), 'bad'); }
      if ((st.k !== 1 || st.bonus) && st.s >= st.forkEnd) { st.k = 1; st.bonus = false; }   // (he keeps his path until he has left the fork: he chose it before the split)
      st.off += (0 - st.off) * (st.s > 6 ? ease(1.2, dt) : 0); if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race - (CL ? S.over : 0); S.phase = 'done'; }
      if (st.air && st.air.stars) st.air.stars.forEach((u, i) => { if (st.air.u >= u - 0.75 / st.air.f.D) { const at = W.take(st.air.J, i); if (at) FX.reward(this.behind(E, at), 0.2); } }); if (st.air && st.air.two) for (let i = 0; i < 5; i++) if (st.air.u >= (i + 0.5) / 5 - 0.75 / st.air.f.D) { const at = W.takeFork(st.air.kick, i); if (at) FX.reward(this.behind(E, at), 0.18); }   // (0.75 m before he is there: a star never stands in front of him)
     
      for (const r of S.racers) this.rival(E, r, dt, rdt); }
    const wide = S.phase === 'menu' && innerWidth > innerHeight; if (S.phase === 'menu') for (const [x, i] of [[st, S.slot], ...S.racers.map((r) => [r.st, r.def.slot])]) x.off = wide ? [-2.35, -1.4, 1.4, 2.35][i] : C.start.slots[i];   // (a wide screen: two on each side of the PLAY button)
    if (S.mt) S.mt.update(dt, rdt);
    for (const [x, R] of this.all()) { pose(x, R, dt); clips(x, R); R.carve(x.lean, dt, x.wb || 0); if (R.face) R.face.hold = /^wipeout/.test(R.cur) ? 'closed' : null; if (x === st) S.act.move(st, R, dt); fly(x, R, dt, rdt); crash(x, R, dt); spring(x, R, dt); R.tick(dt, rdt, mind(E, x, R, rdt)); if (R === S.me && !LOW) R.lod(S.phase !== 'ride' || S.act.M.h > 0.02 || S.act.M.vw > 0.02 ? 0 : 1); if (R !== S.me) { const e = x.s - st.s, menu = S.phase === 'menu' || S.phase === 'start'; R.lod(menu || Math.abs(e) < 13 ? 1 : 2); R.root.visible = menu || st.fin || (e > -(S.slot === 2 && S.racers.some((r) => r.friend && r.st === x) ? 2.2 : (S.cam ? S.cam.back : 6) + 1.5) && e < 150 && !this.atLens(E, x, R) && !this.before(E, x, R) && !this.alone(E, x, R) && !S.act.covers(R.root.position)); if (e < 60) R.root.position.y += S.big.lift(x, dt); } } if (S.mt) S.mt.after(!!S.q || (!riding && S.phase !== 'start'));   // (a rival behind the lens is not drawn; a friend close behind him neither, he would stand in front of the player: the line and the map show where he is)
    S.me.lamp(st.s > C.log.s0 - 4 && st.s < C.log.s1 + 3);
    FA.update(rdt); this.fx(E, dt, rdt);
    W.update(rdt, S.cam ? S.cam.s : st.s, E.camera, S.cam ? S.cam.behind || 0 : 0); W.gate(S.phase !== 'menu' && !S.big.ahead); this.camera(E, rdt, false); W.draw(S.cam ? S.cam.s : st.s, E.camera); this.hud(E);
  },
  // dust, water and wind; the soft shade of the trees round him; how thick the leaves are over the four parts
  fx(E, dt, rdt) {
    const st = S.st, P = S.me.root.position; if ((S.wetT -= rdt) <= 0) { S.wetT = 0.25; let m = 1e9; for (const [x, z] of S.water) m = Math.min(m, (x - P.x) * (x - P.x) + (z - P.z) * (z - P.z)); S.wet = cl(1 - Math.sqrt(m) / 42, 0, 1); } S.snd.ride({ v: st.v, on: st.air ? 'air' : T.surface(st.s, st.k), brook: S.wet, leaves: [0.55, 1, 0.8, 0.6][T.part(st.s).id - 1], slow: E.timeScale ?? E.slow, dig: st.air ? 0 : cl(Math.abs(st.lean) / 0.5, 0, 1) }); if (S.phase === 'ride') S.snd.music({ streak: Math.max(0, E.combo || 0), slow: E.timeScale ?? E.slow, kmh: st.v * 3.6, ask: !!S.q && !st.air }); if (S.phase === 'ride') S.snd.crowd(sstep(C.finish.s - 120, C.finish.s - 10, st.s));
    const h = S.cam ? S.cam.yaw : 0, on = !st.air && st.v > 4 && S.phase !== 'menu' && S.phase !== 'start'; S.dustT -= dt;
    if (on && S.dustT <= 0) { const u = T.surface(st.s, st.k); if (u === 'water') { FX.splash(P, 0.5); S.dustT = 0.13; } else if (u !== 'wood') { const hard = Math.min(1, Math.abs(st.lean) / 0.5) + (st.wob > 0 ? 0.6 : 0) + (st.boostT > 0 ? 0.4 : 0), at = _v.set(P.x - Math.sin(st.yaw) * 0.6, P.y + 0.06, P.z - Math.cos(st.yaw) * 0.6); if (FX.roost) { const o = -0.8 * cl(st.lean / 0.5, -1, 1); FX.roost(at, _n.set(-Math.sin(st.yaw) - Math.cos(st.yaw) * o, 0, -Math.cos(st.yaw) + Math.sin(st.yaw) * o), 0.12 + 0.75 * Math.min(1.15, hard)); } else if (hard > 0.2) FX.dust(at, 0.4 + 0.35 * Math.min(1, hard), DIRT); S.dustT = FX.roost ? 0 : 0.13 - 0.05 * Math.min(1, hard); } else S.dustT = 0.05; }
    if (FX.speedLines) FX.speedLines(S.phase === 'ride' && !S.q && !S.act.view ? sstep(16, 23, st.v) : 0); else if (st.v > 16.5 && !S.q && !S.act.view) FX.speed(P, _v.set(Math.sin(st.yaw), 0, Math.cos(st.yaw)), dt, 1);
    const part = T.part(st.s).id, can = st.s > C.jumps[C.jumps.length - 1].foot - 20 || st.s < 4 ? 0.08 : [0.2, 0.4, 0.3, 0.2][part - 1]; S.can += (can - S.can) * ease(0.7, rdt); TW.canopy(S.can); S.beams.update(rdt); TW.ahead(_v.set(Math.sin(h), 0, Math.cos(h))); TW.push(P.x, st.y, P.z); TW.update(rdt); FX.update(dt); SH.update(P.x, P.z, Math.sin(h), Math.cos(h));
    const up = (s, d) => { const h = T.heading(s), g = (T.ride(s + 0.6, d) - T.ride(s - 0.6, d)) / 1.2, b = T.bank(s), sx = Math.sin(h), cz = Math.cos(h); return _n.set(-g * sx + b * cz, 1, -g * cz - b * sx).normalize(); };   // (which way the trail looks there: the soft patch lies flat on it)
    S.racers.forEach((r, i) => { const Q = r.R.root.position, y = T.inVoid(r.st.s) || S.big.gone(r.st.s) ? -99 : T.ride(r.st.s, dOf(r.st, r.st.s)); BL.set(i, Q.x, y, Q.z, 0.95, Math.max(0, Q.y - y), up(r.st.s, dOf(r.st, r.st.s))); }); { const y = T.inVoid(st.s) ? -99 : T.ride(st.s, dOf(st, st.s)); BL.set(3, P.x, y, P.z, 0.85, Math.max(0, P.y - y), up(st.s, dOf(st, st.s))); }
  },
  // a rival rides by the same rules with his own answers; a friend (2 players) comes from his own phone
  rival(E, r, dt, rdt) {
    const st = r.st; if (r.friend) { const f = E.friend; if (!f || f.s == null) return; const fs = f.s + (f.fin ? 0 : (f.vv || 0) * 0.2), near = T.fork(fs + 14) || T.fork(fs), gap = fs - S.st.s; if (!near || T.spread(fs) > 0.95) st.push = 0; else if (!st.push) st.push = gap < 0 ? -1 : 1;
      st.s += (fs + (st.push ? st.push * Math.max(0, 1.7 - Math.abs(gap)) : 0) - st.s) * ease(5, rdt);   // (where paths part two players may cross: then his friend is shown a bike length ahead or behind, never inside him)
      st.v = f.vv || 0; st.k = f.k ?? 1; st.fin = !!f.fin; st.finT = f.finT || 0; st.off += (SIDE - st.off) * ease(1.8, rdt); st.boostT = f.boost ? 0.3 : 0;
      const F = T.fork(st.s), y = T.ride(st.s, dOf(st, st.s)), k = ease(10, rdt); st.y = (f.air || F) && f.y != null ? st.y + (Math.max(y, f.y) - st.y) * k : y; st.far = f.air ? f : null;   // (in the air, and on a kicker that only his phone shows: the height he sends)
      if (f.turn) { const t = st.turn || (st.turn = [0, 0, 0, 0, 0, 0]); for (let i = 0; i < 6; i++) t[i] += (f.turn[i] - t[i]) * ease(16, rdt); } else st.turn = null;
      const a = r.R.acts[f.clip]; if (a && ONCE.has(f.clip)) { if (r.fc !== f.clip) r.R.play(f.clip, 0.12); a.timeScale = f.cs || 1; if (Math.abs(a.time - (f.ct || 0)) > 0.3) a.time = f.ct || 0; } r.fc = f.clip; return; }
    let open = false; for (const Q of QL2) { const e = Q.lip ?? Q.s0; if (st.res[Q.id] || st.s < (Q.lip ? e - 3 : Q.open) || st.s > e) continue; const P = r.plan[Q.id]; if (!Q.lip) { open = true; r.think = r.thinkQ === Q.id ? r.think + dt : 0; r.thinkQ = Q.id; } if (Q.lip || r.think >= P.at || st.s > e - (P.k !== 1 && (P.k ? 1 : -1) !== r.lane ? 15 : 2)) { st.res[Q.id] = { ok: P.ok, k: P.k }; if (Q.s0) { st.k = P.k; st.forkEnd = Q.s1; } } }
    if (T.spread(st.s) === 0) { const F = T.fork(st.s + 5); if (F && st.res[F.id]) { let lo = 0, hi = 2; for (const [o] of this.all()) if (o !== st && Math.abs(o.s - st.s) < 3.6) { if (o.off > st.off) hi = Math.min(hi, o.k); else lo = Math.max(lo, o.k); } const k = lo > hi ? st.k : cl(st.k, lo, hi); if (k !== st.k) { st.k = k; st.forkEnd = F.s1; st.res[F.id] = { ok: S.dress[F.id] === k, k }; } } }   // (just before the split: whoever rides left of somebody never takes a path to the right of him, so nobody crosses over)
    const gap = S.st.s - st.s; const near = gap > -6 && gap < 40 && !S.q && !S.st.air && !S.st.fall && S.st.s > 40 && S.st.s < C.jumps[C.jumps.length - 1].lip - 120 && T.spread(st.s) === 0 && T.spread(S.st.s) === 0 && !st.air && !st.fall && !S.racers.some((x) => x !== r && !x.friend && x.lane === r.lane && Math.abs(S.st.s - x.st.s) < Math.abs(gap)), fight = near ? cl(S.st.v + (0.3 + 1.1 * Math.sin(S.race * 0.75 + r.def.slot * 2.2) + gap) * 0.9, 6, 25) : 0;   // (between the questions the nearest one on each side comes up beside him and pushes for the line: now a wheel ahead, now a wheel behind; a right answer shakes them off)
    const base = fight || this.target(st, open) * r.def.pace * (st.s < C.jumps[0].lip ? cl(1 + (r.def.lead + gap) * 0.035, 0.85, 1.2) : gap > 0.8 && gap < 9.5 && !st.fin ? (E.combo > 0 ? 0.82 : 1.1) : gap > 16 && S.st.s < C.jumps[C.jumps.length - 1].lip - 200 ? 1.22 : gap < 0 && E.asked > 2 ? 1 - 0.13 * sstep(0.7, 0.92, E.right / E.asked) : 1);   // (nobody stays close behind him, the lens is there: they drop back while he is right, and pass him when he was wrong. Ahead of him they wait a little when he knows nearly every word: the words decide the place, not how fast he reads)
    st.vt = this.keepApart(r, st, base, dt); step(st, dt, st.vt, (n, A) => { if (n === 'takeoff') { /* he flies a little lower than the player, so in the side view nobody hangs behind him */ A.rival = true; A.low = A.J && !A.J.big ? 1.5 : 0; r.R.play(TRICK_CLIPS[A.J ? (A.J.q + r.def.slot) % 6 : 0], 0.03); } else if (n === 'land') { if (A.kick || A.ok) r.R.play('land_deep', 0.03); else r.R.play(FALL[A.kind].clip, 0.03); if (A.J && A.ok) st.boostT = 0.9; } else if (n === 'back') hit(st, 1.6); else if (n === 'up') r.R.play('ready', 0.05); });
    if ((st.k !== 1 || st.bonus) && st.s >= st.forkEnd) { st.k = 1; st.bonus = false; } { const F = T.fork(st.s); if (F && !st.bonus && S.dress[F.id] === st.k && st.s < F.s0 + C.fork.bonus.x - 1) { st.bonus = true; st.forkEnd = F.s1; } }   // (the second ramp of the right path stands there for the rivals too)
    if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; }
    const bad = st.fall || (st.air && st.air.J && st.air.ok === false), side = r.lane; let want = st.s > 5 ? side * SIDE : st.off; if (gap > 0.4 && gap < 10) want = side * 1.3; if (r.pass) want = 0; if (C.jumps.some((J) => st.s > J.lip - 24 && st.s < J.lip + J.right.D)) want = cl(want, -1.2, 1.2);   // (on the ramp, not beside it)
    if (bad) want = side * 1.8; if (st.fin) want = side * 1.9;   // (a fall goes to the outside: the lane stays free for the others)
    if (Math.abs(want - st.off) > 0.05 && !bad) for (const [o] of this.all()) if (o !== st && Math.abs(o.s - st.s) < 1.7 && Math.abs(dOf(o, st.s) - (dOf(st, st.s) + (want - st.off))) < 0.62 && Math.abs(dOf(o, st.s) - dOf(st, st.s)) > Math.abs(dOf(o, st.s) - (dOf(st, st.s) + (want - st.off)))) { want = st.off; break; }   // (never into somebody who is beside him)
    st.off += (want - st.off) * ease(bad ? 3 : 1.8, dt);
    const here = dOf(st, st.s), H = T.spread(st.s) > 0 ? 0.9 : T.hw(st.s) - 0.35; for (const [o] of this.all()) { if (o === st || Math.abs(o.s - st.s) > 2.2 || Math.abs(o.y - st.y) > 1.6) continue; const e = here - dOf(o, st.s), g = 0.78 - Math.abs(e); if (g <= 0) continue; const to = st.off + (e ? Math.sign(e) : side) * g * ease(9, dt); if (Math.abs(to) < Math.max(H, Math.abs(st.off))) st.off = to; }   // (somebody comes through very close, a friend with a boost for example: he makes room sideways)
  },
  // the riders never ride through each other: everybody has his lane, the middle is the player's; whoever would come too close to somebody waits behind him, or
  // passes in the middle when the player is far away
  keepApart(r, st, base, dt) {
    if (st.k !== 1 && T.spread(st.s) > 0.6) { const w = st.k === 0 || S.slot === 2 ? -1 : 1; if (w === r.lane || !this.all().some(([o]) => o !== st && o.k === st.k && o.s - st.s > -18 && o.s - st.s < 3.6)) r.lane = w; }   // (from a side path he comes back on that side)
    let vt = base, block = null, tail = 9; for (const [o] of this.all()) if (o !== st && (o === S.st || S.racers.some((x) => x.friend && x.st === o)) && st.s - o.s > 0.3) tail = Math.min(tail, st.s - o.s);   // (a player close behind him: between two players he rides in the middle)
    const F = T.fork(st.s), left = F ? F.s1 - st.s : 0, ord = r.ord || (r.ord = new Map());
    for (const [o] of this.all()) { if (o === st) continue; const ds = o.s - st.s; if (Math.abs(ds) > 14) { ord.delete(o); continue; }
      // the paths of a fork come together: who would cross his way there? Once, 34 m before it, the two settle who goes first, and he opens the gap early (a player on the slow path soon rides 14 m/s again: that is what he reckons with)
      if (F && left < 34 && o.k !== st.k && T.fork(o.s) === F) { const x = S.racers.find((q) => q.st === o), mine = o === S.st || (x && x.friend), to = o === S.st ? 0 : (x.friend ? 1 : x.lane) * SIDE, me1 = r.lane * SIDE, cross = (st.k - o.k) * (me1 - to) <= 0 || Math.abs(me1 - to) < 0.8;
        if (cross) { const lead = -ds + (st.v - (mine ? Math.max(o.v, 14) : o.v)) * Math.max(0, left) / Math.max(8, st.v); if (mine && left > 10 && ord.has(o) && (ord.get(o) === 'first' ? lead < -1.5 : lead > 4)) ord.delete(o); if (!ord.has(o)) { const w = !mine && x.ord && x.ord.get(st); ord.set(o, w ? (w === 'first' ? 'after' : 'first') : lead > (mine ? 1 : 0) ? 'first' : 'after'); } const f = ord.get(o) === 'first', e = f ? 3.2 + ds : 3.2 - ds; if (e > 0) { vt = f ? Math.max(vt, o.v + e * 1.7) : Math.min(vt, Math.max(5, o.v - e * 1.7)); if (!st.air) st.v += (vt - st.v) * ease(3, dt); } continue; } } else if (!F) ord.delete(o);
      if (Math.abs(ds) > 8) continue; let e = 9; for (const q of [0, 3, 6, 10, 14]) e = Math.min(e, Math.abs(dOf(o, o.s + q) - dOf(st, o.s + q))); if (e > 0.64) continue;
      const me = o === S.st || S.racers.some((x) => x.friend && x.st === o), tie = Math.abs(ds) < 0.25 && !me, behind = tie ? r.def.pace < (S.racers.find((x) => x.st === o) || r).def.pace : ds >= -0.6 && me ? true : ds > 0; if (behind) { const G = !me && C.jumps.some((J) => st.s > J.foot - 40 && st.s < J.lip + 1) ? 9 : tail < 5 ? cl((ds + tail) / 2, 2, 2.6) : 2.6; if (ds < G || o.fall) { vt = Math.min(vt, Math.max(o.fall ? (ds > 3.2 ? 3 : 0.6) : 0, o.v - (G - ds) * (G > 3 ? 0.7 : 2))); if (!st.air) st.v += (vt - st.v) * ease(5, dt); }   /* (before a jump they leave more room: in the air nobody can brake, and the one in front may fall) */ if (o !== S.st) block = o; } else if (me && ds > -2.6 - Math.max(0, o.v - st.v) * 0.9) vt = Math.max(vt, o.v + (2.6 + Math.max(0, o.v - st.v) * 0.9 + ds) * 1.6); }
    const far = Math.abs(S.st.s - st.s) > 8 && !S.racers.some((x) => x !== r && x.pass && Math.abs(x.st.s - st.s) < 8), clear = !S.racers.some((x) => x !== r && Math.abs(x.st.s - st.s) < 2.4 && Math.sign(x.st.off) === r.lane); const fox = S.st.s - st.s, busy = (fox > -3 && fox < 45) || C.jumps.some((J) => st.s > J.foot - 50 && st.s < J.lip + 1) || C.forks.some((F) => st.s > F.s0 - 40 && st.s < F.s0);   // (Foxino is close ahead, or a jump or a fork comes: no time to overtake)
    if (!st.air && !st.fall && st.s > 12 && Math.abs(st.off) < 0.75 && T.spread(st.s) === 0) { const x = S.racers.find((x) => x !== r && Math.abs(x.st.s - st.s) < 2.4 && Math.sign(x.st.off) === r.lane && Math.abs(x.st.off) > 0.6); if (x) vt = fox < 0 && fox > -8 ? Math.max(vt, x.st.v + 2.5) : busy ? Math.min(vt, Math.max(0, x.st.v - 2.5)) : Math.max(vt, x.st.v + 1.6); }   // (in the middle beside somebody: overtake quickly, or drop back behind him. The middle is the player's)
    if (!r.pass && block && far && !busy && T.spread(st.s) === 0 && base > block.v + 0.4) r.pass = true; else if (r.pass && (clear || Math.abs(S.st.s - st.s) < 12)) r.pass = false; return vt;
  },
  turned: (B) => (B.rotation.x || B.rotation.y || B.rotation.z ? [B.rotation.x, B.rotation.y, B.rotation.z, B.position.x, B.position.y, B.position.z].map((v) => +v.toFixed(2)) : 0),
  order: () => [S.st, ...S.racers.map((r) => r.st)].sort((a, b) => (a.fin && b.fin ? a.finT - b.finT : a.fin ? -1 : b.fin ? 1 : b.s - a.s)),
  hud(E) {
    const st = S.st, riding = S.phase === 'ride' || S.phase === 'done', n = !riding ? 0 : CL ? CL.place : this.order().indexOf(st) + 1, mates = CL ? this.mates(E.rdt) : null; E.hud(String(S.pts), riding ? `${T.part(st.s).name} · ${E.fmtTime(S.time)}` : 'MOUNTAIN BIKE'); E.progress(cl(st.s / C.finish.s, 0, 1));
    S.ui.ride(riding ? { place: n, of: CL ? CL.n : S.racers.length + 1, pts: S.pts, streak: E.combo, kmh: Math.round(st.v * 3.6 * (st.fin ? 1 : 1)), p: cl(st.s / C.finish.s, 0, 1), others: mates ? mates.map((m) => ({ p: m.s / C.finish.s, c: DOT[m.who] || '#ffffff' })) : S.racers.map((r) => ({ p: r.st.s / C.finish.s, c: DOT[r.friend ? 'friend' : r.def.file] })), marks: S.marks } : null);
    S.map.update(riding && st.s > 3.5, S.me.root.position, mates ? mates.map((m) => [m.at, m.who]) : S.racers.map((r) => [r.R.root.position, r.friend ? 'friend' : r.def.file]));
    if (CL) { if (riding) this.tell(E); } else if (riding) E.send({ p: cl(st.s / C.finish.s, 0, 1), v: `${S.pts}`, s: st.s, vv: +(st.v * (E.timeScale ?? 1)).toFixed(2), k: st.k, air: !!st.air, y: +st.y.toFixed(2), pi: +st.pitch.toFixed(2), turn: this.turned(S.me.body), boost: st.boostT > 0, clip: S.me.cur, ct: +(S.me.acts[S.me.cur] ? S.me.acts[S.me.cur].time : 0).toFixed(2), cs: +((S.me.acts[S.me.cur] ? S.me.acts[S.me.cur].timeScale : 1) * (E.timeScale ?? 1)).toFixed(2), fin: st.fin, finT: st.finT, t: S.time, pts: S.pts, right: E.right });
  },
  // ---- the class race
  // the others on the line and on the map: the board says once a second how far each one is; in between their dots glide
  mates(rdt) { const D = CL.dots, L = S.mates ||= new Map(), out = [], k = 1 - Math.exp(-1.8 * (rdt || 0)); if (!D) return out; D.d.forEach((p, i) => { if (i === D.i) return; const id = D.j[i] ?? i, to = C.start.riders + p * (C.finish.s - C.start.riders); let m = L.get(id); if (!m) L.set(id, m = { s: to, at: {}, who: DOT[`${D.k[i]}-ride`] ? `${D.k[i]}-ride` : D.k[i] }); m.s += (to - m.s) * k; T.pos(m.s, 0, m.at); out.push(m); }); return out; },
  // what the board has to know: s, vv = where on the trail and how fast in real time; t = the race clock (reading in slow motion hardly counts); q = the number of the open question; a = one letter for every
  // answer so far (r right, w wrong, l too late: a lost message heals itself); k = his path; in the air y, pi = height and pitch, ro = the turn of the superman 360; clip, ct, cs = his clip, where in it, how fast
  tell(E) {
    const st = S.st, a = S.me.acts[S.me.cur], ts = E.timeScale ?? 1, one = a && ONCE.has(S.me.cur);
    E.send({ s: st.s, vv: st.v * ts, t: st.fin ? st.finT : S.race - S.over, q: S.q && !S.q.res ? S.qn : 0, a: S.ans, k: st.k, bon: st.bonus ? 1 : 0, air: st.air ? 1 : 0, y: st.air ? st.y : 0, pi: st.air ? st.pitch : 0, ro: S.me.body.rotation.y || 0, clip: S.me.cur, ct: one ? a.time : 0, cs: one ? a.timeScale * ts : 0, bo: st.boostT > 0 ? 1 : 0, fin: st.fin ? 1 : 0, finT: st.finT, pts: S.pts, right: E.right, asked: S.ans.length });
  },
  // the class's podium, when the last one is home: the first three as the riders they chose
  async clsPodium(E, m) {
    if (S.phase !== 'done' || S.pod1) return; S.pod1 = true; /* (once, also when the word comes twice) */ const top = m.list.slice(0, 3), Rs = await Promise.all(top.map((o) => (o.id === m.me ? S.me : makeRider(E, CLR[o.rider] || 'foxino-ride', false, null, o.helm | 0).catch(() => makeRider(E, 'foxino-ride', true)).catch(() => null))));
    if (S.mt) S.mt.reset(); this.still([[S.st, S.me], ...Rs.filter((R) => R && R !== S.me).map((R) => [newState(), R])]); S.phase = 'podium'; if (!top.some((o) => o.id === m.me)) S.me.root.visible = false;
    await S.pod.show(top.map((o, i) => ({ name: o.name, R: Rs[i], me: o.id === m.me, pts: o.pts, face: `/sports/snow/ui/mtb/head-${CLR[o.rider] ? o.rider : 'fox'}.webp` })), { hold: 9 }); CL.podiumOver();
  },
  // the camera: the menu and the finish here, the ride and the jumps in mtb2act.js
  camera(E, rdt, snap) {
    const st = S.st, pt = innerWidth < innerHeight, P = S.me.root.position, c = S.cam || (S.cam = { yaw: 0, y: 0, back: 6.7, tilt: 0, s: st.s });
    if (S.phase === 'menu' || S.phase === 'start') { const h = T.heading(C.start.riders); T.pos(C.start.riders, 0, _a); const y = T.y(C.start.riders), far = pt ? 9.4 : 4.7, fx = Math.sin(h), fz = Math.cos(h); c.yaw = h; c.y = st.y; c.s = st.s; const u = S.phase === 'start' ? 1 : 0; void u;
      if (S.phase === 'menu') { S.act.off(); S.camWas = 0; E.focusAt = null; if (S.sun) { S.sun.position.set(_a.x + fx * 50 + fz * 38, y + 62, _a.z + fz * 50 - fx * 38); S.sun.target.position.set(_a.x, y, _a.z); }   /* (the menu looks back at them: the sun stands on the lens' side) */ E.cam(new THREE.Vector3(_a.x + fx * far, y + 1.9, _a.z + fz * far), new THREE.Vector3(_a.x - fx * 3, y + (pt ? 1.7 : 1.3), _a.z - fz * 3), 3, 50); return; } }
    if (st.fin && st.v < 3) { S.act.off(); S.camWas = 0; const hx = Math.sin(c.yaw), hz = Math.cos(c.yaw); E.cam(new THREE.Vector3(P.x + hx * 5.2 + hz * 1.6, P.y + 1.7, P.z + hz * 5.2 - hx * 1.6), new THREE.Vector3(P.x, P.y + 0.95, P.z), 3, 50); return; }
    S.cam = S.act.camera({ st, P, q: S.q, others: S.racers.map((r) => r.st), snap: snap || S.camWas !== 1, up: 1 - sstep(-1.5, 3.5, st.s) }, rdt); S.camWas = 1;   // (up: at the start line it looks up a little, the start lights are in the picture)
  },
};

const CSS = `
body.mtb2 #startSub { display: none; }
body.mtb2 #friendChip { top: calc(170px + var(--safe-t, 0px)); right: calc(12px + var(--safe-r, 0px)); max-width: 124px; overflow: hidden; white-space: nowrap; padding: 5px 10px 6px 7px; background: #fff3da; color: #221c46; box-shadow: 0 0 0 2.5px #221c46; letter-spacing: .3px; } body.mtb2 #friendChip i { flex: none; background: #2f6bff; } body.mtb2 #friendChip b { color: #b4530a; } body.toypod #friendChip { display: none; }   /* (two players: the friend's points stand under the mini map, in the colour of their dot on it) */
body.ta-open #mtb2Map, body.toypod #mtb2Map { opacity: 0; }
`;
