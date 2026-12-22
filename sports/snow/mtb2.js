// TOY TRAIL: the new Mountain Bike (22 Dec 2026, Michal: "completly redesign MTB game to this guide but keep the old one as a back up").
// One fixed ride from the hill to the beach: Sunny Meadow, Autumn Forest, Crystal Cave, Tropical Beach; 14 questions (10 jumps, 4 forks). The course is
// data (models/mtb2/course.json, made by blender/mtb2/course.cjs), its maths mtb2track.js, the world mtb2world.js. The old game is mtb.js: ?mtb=old, and the class race.
// VERSION 1: the grey run. The riders and their clips are today's files (models/mtb/*-ride); the question panel is fastask.js until the toy kit's toyask.js
// is there (the same calls). Tests: ?bot=2 all right, ?bot=wrong all wrong, ?bot=1 every fourth wrong, ?bot=idle no answers; &botms=2500 how long the bot thinks.
import { isMuted } from '/penalty/sound.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { makeFastAsk } from './fastask.js?v=1';
import { makeTrack, sstep } from './mtb2track.js?v=1';
import { makeWorld, LOOK } from './mtb2world.js?v=1';

const QS = new URLSearchParams(location.search), MOB = LOW ? '-m' : '', RIDER_K = 1.3, COURSE_V = 1;
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), ORD = ['st', 'nd', 'rd', 'th'];
const TRICKS = ['TABLE TOP', 'NO-HANDER', 'SUPERMAN', '360', 'BACKFLIP', 'SUPERMAN 360'], TRICK_CLIPS = ['trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360', 'trick_backflip', 'trick_superman'];
const LADDER = [0, 1, 2, 3, 4, 5, 4, 3, 2, 5];   // (the trick of his 1st, 2nd … right jump in a row; after the sixth it changes every time, and THE BIG ONE is a superman 360)
const ONCE = new Set(['takeoff', 'land', ...TRICK_CLIPS, 'wobble', 'bush_land', 'cheer', 'spot_left', 'spot_right', 'look_back']);
// the rivals: know = how often he knows the word, think = how long he needs, off = his side of the trail
const RIVALS = [{ file: 'rob-ride', name: 'Rob', know: 0.5, think: 3.2, pace: 0.985, off: -1.25, slot: 0 }, { file: 'bear-ride', name: 'Bruno', know: 0.6, think: 3.4, pace: 0.99, off: 1.25, slot: 2 }, { file: 'hare-ride', name: 'Holly', know: 0.72, think: 2.6, pace: 1.0, off: -1.25, slot: 3 }];
const S = { phase: 'menu', me: null, racers: [], q: null, log: [], pts: 0, clock: 0, time: 0 };
export const _S = S;
let THREE = null, T = null, W = null, C = null, QL2 = [], FA = null, TOTAL = 9;
const mulb = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
function raceSeed() { if (QS.get('seed')) return +QS.get('seed') >>> 0; if (QS.get('party') === '1' || /^(host|join)$/.test(QS.get('mp') || '')) { const k = `${QS.get('mps') || ''}|${QS.get('mpr') || 0}|${QS.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; } return (Math.random() * 4294967295) >>> 0; }

// ---------- sound: only what the old game's helpers already did in code (the full sounds come with the real worlds) ----------
let AC = null;
function whoosh(vol = 0.4) { if (isMuted()) return; try { const A = AC || (AC = new (window.AudioContext || window.webkitAudioContext)()); if (A.state === 'suspended') A.resume(); const n = Math.floor(A.sampleRate * 0.5), b = A.createBuffer(1, n, A.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / n);
  const src = A.createBufferSource(), f = A.createBiquadFilter(), g = A.createGain(), t = A.currentTime; src.buffer = b; f.type = 'bandpass'; f.Q.value = 1.3; f.frequency.setValueAtTime(320, t); f.frequency.exponentialRampToValueAtTime(2400, t + 0.4); g.gain.value = vol; src.connect(f).connect(g).connect(A.destination); src.start(t); } catch (e) { /* no sound */ } }

// ---------- a rider: today's ride file with its clips (from mtb.js, without the class race's parts) ----------
async function makeRider(E, file, cast) {
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const g = await L.loadAsync(`models/mtb/${file}${MOB}.glb?v=5`), sc = g.scene, root = new THREE.Group(), body = new THREE.Group(); sc.scale.setScalar(RIDER_K); body.add(sc); root.add(body); E.scene.add(root);
  sc.traverse((o) => { if (!o.isMesh) return; o.castShadow = cast && o.isSkinnedMesh; if (!o.castShadow) o.userData.noCast = true; o.receiveShadow = false; if (o.isSkinnedMesh) o.frustumCulled = false; if (o.material) { o.material.envMapIntensity = 0.7; if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; } });
  const n = (nm) => sc.getObjectByName(nm), bikeN = n('mtb_bike'), bs = bikeN ? bikeN.scale.x : 0.8, fork = n('fork_bars'), rest = fork ? fork.quaternion.clone() : null, axis = new THREE.Vector3(0, 0.941, 0.337).normalize(), q = new THREE.Quaternion(), wF = n('wheel_front'), wR = n('wheel_rear');
  const mixer = new THREE.AnimationMixer(sc), acts = {}; for (const c of g.animations) { const a = mixer.clipAction(c); if (ONCE.has(c.name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } acts[c.name] = a; }
  const R = { root, body, sc, mixer, acts, cur: '', curT: 0, wb: 0.614 * bs * RIDER_K, wr: 0.19 * bs * RIDER_K, dur: (nm) => (acts[nm] ? acts[nm].getClip().duration : 1.2),
    play(name, fade = 0.2, speed = 1) { const a = acts[name]; if (!a) return; a.timeScale = speed; if (name === R.cur && !ONCE.has(name)) return; const old = acts[R.cur]; a.reset(); a.enabled = true; a.setEffectiveWeight(1); a.play(); if (old && old !== a) a.crossFadeFrom(old, fade, false); R.cur = name; R.curT = 0; },
    busy() { const a = acts[R.cur]; return !!a && ONCE.has(R.cur) && a.time < a.getClip().duration - 0.04; }, steer(v) { if (fork) fork.quaternion.copy(rest).multiply(q.setFromAxisAngle(axis, cl(v, -0.3, 0.3))); }, spin(v, dt) { const w = v / R.wr * dt; if (wF) wF.rotation.x -= w; if (wR) wR.rotation.x -= w; } };
  R.face = E.faceRig ? E.faceRig(sc) : null; if (R.face && !R.face.ok) R.face = null; R.smile = (t) => { if (R.face) R.face.smile(t); };
  R.tick = (dt) => { mixer.update(dt); R.curT += dt; if (R.face) { R.face.auto(R.cur); R.face.update(Math.min(0.1, dt)); } };
  R.play('idle_start', 0); return R;
}
// where a rider is and what he does; the same rules move the player and the rivals. res: his answers, by question id: { ok, k (the path he takes) }
const newState = (o = {}) => ({ s: C.start.riders, v: 0, off: 0, k: 1, bonus: false, air: null, y: 0, vy: 0, lean: 0, pitch: 0, yaw: 0, steer: 0, wob: 0, slowT: 0, boostT: 0, sq: 0, sqV: 0, forkEnd: 0, fin: false, finT: 0, res: {}, ...o });
const dOf = (st, s) => T.pathD(s, st.k) + st.off * (1 - 0.6 * T.spread(s));

// one step of a ride. want(st) = the speed he aims for; ev(name, data) tells the game what happened
function step(st, dt, vt, ev) {
  st.wob = Math.max(0, st.wob - dt); st.boostT = Math.max(0, st.boostT - dt); st.slowT = Math.max(0, st.slowT - dt);
  if (!st.air) {
    st.v += (vt - st.v) * ease(vt < st.v ? 1.5 : st.s < 24 ? 1.05 : 1.7, dt); const s0 = st.s; st.s += st.v * dt;
    for (const J of C.jumps) if (s0 < J.lip && st.s >= J.lip) { const r = st.res[J.id], f = T.flight(J, !!(r && r.ok)); st.air = { J, f, u: 0, t: 0, ok: r ? r.ok : null, lift: 0, liftU: 0 }; st.s = J.lip; ev('takeoff', st.air); }
    const F = T.fork(st.s); if (F && st.bonus && !st.air) { const lip = F.s0 + C.fork.bonus.x + C.fork.bonus.len; if (s0 < lip && st.s >= lip) { const B = C.fork.bonus, y0 = T.ride(lip - 0.001, 0, true), y1 = T.ride(lip + B.D, 0); st.air = { bonus: F, f: { D: B.D, T: B.T, H: B.H, s0: lip, s1: lip + B.D, v: B.D / B.T, y: (u) => y0 + (y1 - y0) * u + 4 * B.H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * B.H * (1 - 2 * u)) / B.T }, u: 0, t: 0, ok: true, lift: 0, liftU: 0 }; st.s = lip; ev('takeoff', st.air); } }
  } else {
    const A = st.air, f = A.f; A.t += dt; A.u = Math.min(1, A.u + dt / (A.T || f.T)); st.s = f.s0 + f.D * A.u; st.v = f.D / (A.T || f.T);
    if (A.u >= 1) { st.air = null; st.s = f.s1; st.v = Math.min(st.v, 13.5); st.sqV -= A.J && A.J.big ? 5.5 : A.bonus ? 2.2 : 3.6; ev('land', A); }
  }
  // his height: on the trail or in the air (lift: a late right answer throws him up once more)
  const A = st.air; st.y = A ? A.f.y(A.u) + (A.lift ? 4 * A.lift * (() => { const w = (A.u - A.liftU) / (1 - A.liftU); return w * (1 - w); })() : 0) : T.ride(st.s, dOf(st, st.s), st.bonus && !!T.fork(st.s));
  st.sqV += (-st.sq * 190 - st.sqV * 15) * dt; st.sq = cl(st.sq + st.sqV * dt, -0.2, 0.12);   // (squash and stretch: a spring that landings push down)
}
const _a = {}, _b = {};
function pose(st, R, dt, snap) {
  const s = st.s, half = R.wb / 2; T.pos(s - 0.35, dOf(st, s - 0.35), _a); T.pos(s + 0.35, dOf(st, s + 0.35), _b); const yaw = Math.atan2(_b.x - _a.x, _b.z - _a.z); let dy = yaw - st.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); st.yaw = snap ? yaw : st.yaw + dy * ease(14, dt);
  const h1 = headAhead(st, s + 1.6), h0 = headAhead(st, s - 0.4); let dh = h1 - h0; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); const k = dh / 2, A = st.air;   // (curvature, 1/m: + = to the left)
  const lean = A ? 0 : -cl(Math.atan(st.v * st.v * k / 9.8), -0.46, 0.46); st.lean += (lean - st.lean) * (snap ? 1 : ease(8, dt)); st.steer += (cl(k * R.wb * 2.4, -0.3, 0.3) - st.steer) * ease(9, dt);
  const pg = A ? Math.atan2(A.f.dy(A.u), Math.max(5, st.v)) * 0.75 : Math.atan2(T.ride(s + half, dOf(st, s), st.bonus && !!T.fork(s)) - T.ride(s - half, dOf(st, s), st.bonus && !!T.fork(s)), R.wb); st.pitch += (pg - st.pitch) * (snap ? 1 : ease(A ? 7 : 22, dt));
  T.pos(s, dOf(st, s), _a); const wb = st.wob > 0 ? 0.24 * Math.sin(S.uT * 15) * Math.min(1, st.wob) : 0;
  R.root.position.set(_a.x, st.y, _a.z); R.root.rotation.set(-st.pitch, st.yaw + wb * 0.5, st.lean + wb, 'YXZ'); R.body.scale.set(1 - st.sq * 0.5, 1 + st.sq, 1 - st.sq * 0.5); R.steer(st.steer + wb); if (!A) R.spin(st.v, dt);
}
function headAhead(st, s) { T.pos(s - 0.4, dOf(st, s - 0.4), _a); T.pos(s + 0.4, dOf(st, s + 0.4), _b); return Math.atan2(_b.x - _a.x, _b.z - _a.z); }
function clips(st, R) {
  if (S.phase === 'menu' || S.phase === 'start') { if (R.cur !== 'idle_start') R.play('idle_start', 0.3); return; }
  if (st.fin && st.v < 2.5) { if (R.cur !== 'cheer') R.play('cheer', 0.3); return; } if (st.air || R.busy()) return;
  const roll = C.features.some((f) => f.kind === 'rollers' && st.s > f.s0 - 1 && st.s < f.s1), near = C.jumps.some((J) => st.s > J.lip - 16 && st.s < J.lip), rdy = R.acts.ready ? 'ready' : 'stand';
  let want = rdy; if (near) want = rdy; else if (st.v < st.vt - 1.2 || st.v < 6) want = 'pedal'; else if (roll || Math.abs(st.lean) > (R.cur === 'pump' ? 0.24 : 0.32)) want = 'pump'; else if (st.boostT > 0) want = 'tuck';
  if (want === 'pedal' && R.acts.pedal) R.acts.pedal.timeScale = cl(st.v / R.wr / (2 * Math.PI) / 2.4 * 0.8, 0.5, 2.2); if (want !== R.cur && (R.curT > 0.3 || ONCE.has(R.cur))) R.play(want, 0.25, want === 'pedal' ? R.acts.pedal.timeScale : 1);
}

export default {
  id: 'mtb', blurb: '', bestKey: 'toytrail', bestShown: (s) => `${s} points`,   // (a new best-score key: the old game keeps its own)
  light: { sky: 'day', skyYaw: 0.3, sunDir: [0.42, 0.78, -0.46], sun: 0xfff1cf, sunI: 2.1, hemiSky: 0xbfe3ff, hemiGround: 0x8a78c8, hemi: 0.95, rim: 0xffedc7, rimI: 0.35, exposure: 1.0, fog: [70, 330], fogColor: LOOK[1].haze, env: 0.35, flakes: 0, flakeA: 0 },
  async build(E, prog) {
    THREE = E.THREE; document.body.classList.add('mtb2'); if (!document.getElementById('mtb2Css')) { const st = document.createElement('style'); st.id = 'mtb2Css'; st.textContent = CSS; document.head.appendChild(st); }
    prog(5, 'Drawing the map…'); C = await (await fetch(`models/mtb2/course.json?v=${COURSE_V}`)).json(); T = makeTrack(C); TOTAL = C.ride.answer.total; QL2 = [...C.jumps, ...C.forks].sort((a, b) => a.q - b.q);
    prog(20, 'Raking the trail…'); W = await makeWorld(E, T, { low: LOW }); E.groundAt = null; E.drawDist = 900; if (E.renderer) E.renderer.toneMapping = THREE.NoToneMapping;   // (the guide's colours reach the screen as they are; the same on the halfpipe)
    E.scene.traverse((x) => { if (x.isDirectionalLight && x.castShadow) S.sun = x; });
    prog(60, 'Pumping up the tyres…'); const [me, ...rs] = await Promise.all([makeRider(E, 'foxino-ride', true), ...(QS.get('solo') === '1' ? [] : RIVALS.map((r) => makeRider(E, r.file, false).catch(() => null)))]); S.me = me; S.racers = rs.map((R, i) => (R ? { R, def: RIVALS[i], name: RIVALS[i].name, st: null } : null)).filter(Boolean);
    if (/[?&]party=1/.test(location.search) && window.parent !== window) { const fr = S.racers.find((r) => r.def.file === 'hare-ride'); if (fr) { fr.friend = true; fr.name = (QS.get('fname') || 'Friend').slice(0, 12); } }
    FA = makeFastAsk(E, { total: QL2.length, burst: 'drops', gap: 0 }); S.placeEl = document.createElement('div'); S.placeEl.id = 'mtb2Place'; S.worldEl = document.createElement('div'); S.worldEl.id = 'mtb2World'; document.body.append(S.placeEl, S.worldEl);
    this.reset(E); window.MTB2 = { S, T, W, C, FA }; prog(98, 'Ready to ride!');
  },
  reset(E) {
    const rng = mulb(raceSeed()); if (FA) FA.reset(); W.reset(); Object.assign(S, { phase: 'menu', q: null, qn: 0, pts: 0, clock: 0, time: 0, race: 0, log: [], quick: false, world: 1, cam: null, uT: 0, slowTop: 0, fovK: 0, run: 0 });
    S.st = newState({ off: C.start.slots[1], s: C.start.riders }); for (const r of S.racers) { r.st = newState({ off: C.start.slots[r.def.slot], s: C.start.riders }); r.plan = Object.fromEntries(QL2.map((Q) => { const ok = rng() < r.def.know; return [Q.id, { ok, at: r.def.think * (0.7 + 0.7 * rng()), k: Math.floor(rng() * 3) }]; })); }
    E.slow = 1; for (const [st, R] of this.all()) { step(st, 0, 0, () => {}); pose(st, R, 0, true); R.play('idle_start', 0); } this.camera(E, 0, true); E.snapCam();
  },
  all: () => [[S.st, S.me], ...S.racers.map((r) => [r.st, r.R])],
  menu() { S.phase = 'menu'; S.cam = null; },
  async run(E) {
    this.reset(E); S.phase = 'start'; E.snapCam(); for (const n of ['3', '2', '1']) { E.banner(n, '', 600); await E.wait(0.7); }
    E.banner('GO!', '', 900); S.phase = 'ride'; whoosh(0.4);
    for (const Q of QL2) { await E.until(() => S.st.s >= Q.open); await this.ask(E, Q); }
    await E.until(() => S.st.fin); E.banner('FINISH!', `${S.pts} points`, 1900); try { E.sfx.cheer && E.sfx.cheer(); } catch (e) { /* no sound */ }
    await E.until(() => S.st.v < 0.4); await E.wait(1.4); const place = this.order().findIndex((o) => o === S.st) + 1;
    E.finish({ score: S.pts, shown: String(S.pts), unit: 'points', better: 'high', line: `${place}${ORD[place - 1]} of ${S.racers.length + 1} · ${E.fmtTime(S.st.finT)} s` });
  },
  // a question: it opens on the run-in. He has TOTAL seconds; if he has not answered by the split or the lip, slow motion stretches the last metres (or the flight) until then
  async ask(E, Q) {
    const q = S.q = { Q, t: 0, slow: 0, fork: !!Q.s0 }; S.qn++; S.quick = false; const L = { id: Q.id, open: S.st.s, at: +S.clock.toFixed(2), v: +S.st.v.toFixed(1) }; S.log.push(L); q.L = L;
    const r = await FA.ask({ how: 'tap', tag: `${S.qn} / ${QL2.length}`, left: () => 1 - q.t / TOTAL }); q.res = r; r.late = !!r.timedOut || r.k == null || r.k < 0; L.answered = +q.t.toFixed(2); L.ok = r.ok; L.late = r.late; S.q = null; E.slow = 1; if (r.cancelled) return;
    const st = S.st, p = S.me.root.position.clone().add(new THREE.Vector3(0, 2.1, 0)); this.score(E, r); if (r.ok) S.me.smile(1.4); else S.run = 0;
    if (q.fork) { const right = r.q ? r.q.correct : 1, k = r.ok ? right : r.k != null && r.k >= 0 ? r.k : [0, 1, 2].filter((x) => x !== right)[Math.floor(Math.random() * 2)]; st.k = k; st.res[Q.id] = { ok: r.ok, k }; st.bonus = r.ok; W.dress(Q, right); st.forkEnd = Q.s1; if (r.ok) S.quick = true; else E.pop(r.late ? 'TOO SLOW!' : 'OOPS!', p, 'bad'); return; }
    st.res[Q.id] = { ok: r.ok }; if (r.ok) { S.quick = true; W.stars(Q, true); } const A = st.air;
    if (A && A.J === Q) {   // (answered in the air) right: thrown up once more, with enough air left for the trick; wrong: he just comes down
      if (r.ok) { A.ok = true; const left = (1 - A.u) * A.f.T, need = Math.max(left, 1.15); A.T = A.f.T * need / Math.max(0.05, left); A.liftU = A.u; A.lift = 0.6 + (need - left) * 1.1; this.trick(E, A, need); } else { A.said = true; S.me.play('bush_land', 0.12); E.pop(r.late ? 'TOO SLOW!' : 'OOPS!', p, 'bad'); } }
    else if (!r.ok) E.pop('OOPS!', p, 'bad');
  },
  score(E, r) { if (!r.ok || r.skipped) return; const streak = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || 9) / 9)); S.pts += 100 + 50 * streak + fast; const hb = document.getElementById('hudBig'); if (hb) { hb.classList.remove('bump'); void hb.offsetWidth; hb.classList.add('bump'); } },   // (the old game's points)
  trick(E, A, time) { const i = LADDER[Math.min(LADDER.length - 1, S.run++)]; A.trick = i; S.me.play(TRICK_CLIPS[i], 0.12, cl(S.me.dur(TRICK_CLIPS[i]) / Math.max(0.5, time + 0.05), 0.4, 2.2)); E.pop(`${TRICKS[i]}!`, S.me.root.position.clone().add(new THREE.Vector3(0, 2.3, 0)), 'perfect'); },
  // what happens to the player on the way
  event(E, name, A) {
    const st = S.st, R = S.me, p = R.root.position.clone().add(new THREE.Vector3(0, 2.2, 0)); if (name === 'takeoff') { whoosh(0.35); if (A.J) { const L = S.log.find((x) => x.id === A.J.id); if (L) { L.lip = +S.clock.toFixed(2); L.read = +(L.lip - L.at).toFixed(2); } if (A.J.id === 'q6') W.boing(); if (A.ok) this.trick(E, A, A.f.T); else R.play(A.ok === false ? 'bush_land' : 'air', 0.15); } else R.play('trick_tabletop', 0.1, cl(R.dur('trick_tabletop') / (A.f.T + 0.05), 0.6, 2.4)); }
    else { E.shake(A.J && A.J.big ? 0.42 : 0.18); if (A.J) { const L = S.log.find((x) => x.id === A.J.id); if (L) L.land = +S.clock.toFixed(2); } if (A.ok) { R.play('land', 0.1); R.smile(1.2); if (A.bonus) { st.boostT = 1.6; whoosh(0.45); } else if (A.J.big) E.pop('STOMPED IT!', p, 'perfect'); } else { st.wob = 1.5; st.slowT = 1.3; R.play('wobble', 0.1); if (!A.said) E.pop('WOBBLE!', p, 'bad'); } }
  },
  target(st, quick, open) {   // the speed he aims for
    const P = C.ride.pace, s = st.s, F = T.fork(s); if (st.fin) return Math.max(0, (C.finish.stop - s) * 0.55);
    for (const J of C.jumps) if (s > J.lip - 11 && s < J.lip) { const f = st.res[J.id] && st.res[J.id].ok ? J.right : J.wrong; return cl(f.D / f.T, 9, 13.8); }   // (the last metres before a lip: the speed of the flight)
    if (st.slowT > 0) return P.wobble; if (F && s > F.s0 + 6 && s < F.sIn + 4) { const r = st.res[F.id]; return r && r.ok ? P.boost : s > F.s0 + 22 ? P.slowPath : P.run; }
    if (st.boostT > 0) return P.boost; return quick ? P.quick : open ? P.run : s < 20 ? P.run : P.quick;
  },
  update(E, dt, rdt) {
    if (!S.me || !S.st) return; const st = S.st, riding = S.phase === 'ride'; S.uT += dt; const q = S.q;
    if (riding && q && !q.res) {   // the time to answer, in real seconds; the slow motion that keeps it fair
      q.t += rdt; const left = Math.max(0.05, TOTAL - q.t); let slow = 1;
      if (q.fork) { const m = q.Q.s0 - 0.5 - st.s; if (m < 15) slow = cl((Math.max(0.05, m) / Math.max(4, st.v)) / left, 0.02, 1); } else if (st.air) slow = cl(((1 - st.air.u) * st.air.f.T - 0.28) / left, 0.02, 1);   // (the time is over just before he lands: the last moment of the flight shows what happened)
     
      E.slow = slow; if (slow < 0.95) q.L.slow = +((q.L.slow || 0) + rdt).toFixed(2); if (q.t >= TOTAL) FA.pass(-1);
    } else if (S.phase === 'ride' && S.slowTop <= 0) E.slow = 1;
    if (riding && st.air && st.air.J && st.air.J.big && st.air.ok) E.slow = st.air.u > 0.4 && st.air.u < 0.56 ? 0.45 : 1;   // (the big one: a short slow moment at the top)
    if (riding || S.phase === 'done') { S.race += dt; if (!st.fin) { S.clock += rdt; S.time += dt; }   // (race: goes on for the rivals who come in after him)
      st.vt = this.target(st, S.quick, !!q); const w0 = T.world(st.s).id; step(st, dt, st.vt, (n, d) => this.event(E, n, d)); const w1 = T.world(st.s).id; if (w1 !== w0) { const el = S.worldEl; el.textContent = C.worlds[w1 - 1].name; el.classList.remove('on'); void el.offsetWidth; el.classList.add('on'); S.log.push({ world: w1, at: +S.clock.toFixed(2) }); }
      const F = T.fork(st.s); if (F && st.res[F.id] && !st.res[F.id].ok && st.s > F.s0 + 33 && !st.res[F.id].hit) { st.res[F.id].hit = true; st.wob = 1.2; S.me.play('wobble', 0.12); E.shake(0.25); E.pop(['SPLASH!', 'BUMP!'][W.slowAt(F, st.k)] || 'OOPS!', S.me.root.position.clone().add(new THREE.Vector3(0, 2.2, 0)), 'bad'); }
      if ((st.k !== 1 || st.bonus) && st.s >= st.forkEnd) { st.k = 1; st.bonus = false; }   // (he keeps his path until he has left the fork: he chose it before the split)
      st.off += (0 - st.off) * (st.s > 6 ? ease(1.2, dt) : 0); if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; S.phase = 'done'; }
      if (st.air && st.air.J && st.air.ok) st.air.J.stars.forEach((u, i) => { if (st.air.u >= u) W.take(st.air.J, i); }); if (st.air && st.air.bonus) for (let i = 0; i < 5; i++) if (st.air.u >= (i + 0.5) / 5) W.takeFork(st.air.bonus, i);
      for (const r of S.racers) this.rival(E, r, dt, rdt); }
    const wide = S.phase === 'menu' && innerWidth > innerHeight; if (S.phase === 'menu') for (const [x, i] of [[st, 1], ...S.racers.map((r) => [r.st, r.def.slot])]) x.off = wide ? [-4.5, -3.3, 3.3, 4.5][i] : C.start.slots[i];   // (a wide screen: two on each side of the PLAY button)
    for (const [x, R] of this.all()) { pose(x, R, dt); clips(x, R); R.tick(dt); }
    FA.update(rdt);
    W.update(rdt, S.cam ? S.cam.s : st.s, E.camera); this.camera(E, rdt, false); this.hud(E);
  },
  // a rival rides by the same rules with his own answers; a friend (2 players) comes from his own phone
  rival(E, r, dt, rdt) {
    const st = r.st; if (r.friend) { const f = E.friend; if (!f || f.s == null) return; st.s += (f.s + (f.fin ? 0 : (f.vv || 0) * 0.2) - st.s) * ease(5, rdt); st.v = f.vv || 0; st.k = f.k ?? 1; st.fin = !!f.fin; st.finT = f.finT || 0; st.off = 1.2; const y = T.ride(st.s, dOf(st, st.s)); st.y = f.air && f.y != null ? st.y + (f.y - st.y) * ease(10, rdt) : y; if (f.clip && f.clip !== r.R.cur && r.R.acts[f.clip]) r.R.play(f.clip, 0.2); return; }
    let quick = false, open = false; for (const Q of QL2) { if (st.s < Q.open || st.s > (Q.lip ?? Q.s0) || st.res[Q.id]) { if (st.res[Q.id] && st.s < (Q.lip ?? Q.s0)) quick = st.res[Q.id].ok; continue; } open = true; const P = r.plan[Q.id]; r.think = r.thinkQ === Q.id ? r.think + dt : 0; r.thinkQ = Q.id; if (r.think >= P.at || st.s > (Q.lip ?? Q.s0) - 2) { st.res[Q.id] = { ok: P.ok, k: P.k }; if (Q.s0) { st.k = P.k; st.forkEnd = Q.s1; } } }
    const gap = S.st.s - st.s; st.vt = this.target(st, quick, open) * r.def.pace * (gap > 0.8 && gap < 9.5 && !st.fin ? (E.combo > 0 ? 0.82 : 1.1) : gap < 0 && E.asked > 2 ? 1 - 0.13 * sstep(0.7, 0.92, E.right / E.asked) : 1);   // (nobody stays close behind him, the lens is there: they drop back while he is right, and pass him when he was wrong. Ahead of him they wait a little when he knows nearly every word: the words decide the place, not how fast he reads)
    step(st, dt, st.vt, (n, A) => { if (n === 'takeoff') r.R.play(A.ok ? TRICK_CLIPS[(A.J ? A.J.q : 0) % 3] : 'air', 0.15); else { r.R.play('land', 0.1); if (!A.ok) { st.wob = 1.2; st.slowT = 1.2; } } });
    if (st.k !== 1 && st.s >= st.forkEnd) st.k = 1; if (!st.fin && st.s >= C.finish.s) { st.fin = true; st.finT = S.race; }
    let want = st.s > 6 ? r.def.off : st.off; for (const o of S.racers) if (o !== r && Math.abs(o.st.s - st.s) < 2.6 && Math.abs(dOf(o.st, o.st.s) - dOf(st, st.s)) < 0.9 && st.s <= o.st.s) want = -Math.sign(o.st.off || 1) * 1.25; const bh = S.st.s - st.s; if (bh > 0.4 && bh < 10) want = Math.sign(r.def.off) * 2.05; if (C.jumps.some((J) => st.s > J.lip - 24 && st.s < J.lip + J.right.D)) want = cl(want, -1.45, 1.45);   // (on the ramp, not beside it)
    if (st.fin) want = r.def.off * 1.6; st.off += (want - st.off) * ease(1.6, dt);
  },
  order: () => [S.st, ...S.racers.map((r) => r.st)].sort((a, b) => (a.fin && b.fin ? a.finT - b.finT : a.fin ? -1 : b.fin ? 1 : b.s - a.s)),
  hud(E) {
    const st = S.st, riding = S.phase === 'ride' || S.phase === 'done', n = riding ? this.order().indexOf(st) + 1 : 0; E.hud(String(S.pts), riding ? `${T.world(st.s).name} · ${E.fmtTime(S.time)}` : 'TOY TRAIL'); E.progress(cl(st.s / C.finish.s, 0, 1));
    const t = n ? `<b>${n}${ORD[n - 1]}</b>` : ''; if (S.placeEl._t !== t) { S.placeEl._t = t; S.placeEl.innerHTML = t; S.placeEl.className = t ? 'on' : ''; }
    if (riding) E.send({ p: cl(st.s / C.finish.s, 0, 1), v: `${S.pts}`, s: st.s, vv: st.v, k: st.k, air: !!st.air, y: st.y, clip: S.me.cur, fin: st.fin, finT: st.finT, t: S.time, pts: S.pts, right: E.right });
  },
  // the camera: behind him, 17 degrees down, 50 degrees high; it turns round him with the trail ahead, so he stays in the middle and the way ahead comes into view
  camera(E, rdt, snap) {
    const st = S.st, pt = innerWidth < innerHeight, P = S.me.root.position, k = (r) => (snap || !S.cam ? 1 : ease(r, rdt)), c = S.cam || (S.cam = { yaw: 0, y: 0, back: 6.7, tilt: 0, s: st.s });
    if (S.phase === 'menu' || S.phase === 'start') { const h = T.heading(C.start.riders); T.pos(C.start.riders, 0, _a); const y = T.y(C.start.riders), far = pt ? 9.4 : 6.4, fx = Math.sin(h), fz = Math.cos(h); c.yaw = h; c.y = st.y; c.s = st.s; const u = S.phase === 'start' ? 1 : 0; void u;
      if (S.phase === 'menu') { E.focusAt = null; if (S.sun) { S.sun.position.set(_a.x + fx * 50 + fz * 38, y + 62, _a.z + fz * 50 - fx * 38); S.sun.target.position.set(_a.x, y, _a.z); }   /* (the menu looks back at them: the sun stands on the lens' side) */ E.cam(new THREE.Vector3(_a.x + fx * far, y + 1.9, _a.z + fz * far), new THREE.Vector3(_a.x - fx * 3, y + (pt ? 1.7 : 1.3), _a.z - fz * 3), 3, 50); return; } }
    const A = st.air, big = !!(A && A.J && A.J.big), ahead = T.heading(Math.min(T.S1, st.s + (A ? 8 : 6))); let dy = ahead - c.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); c.yaw += dy * k(4.5);
    const base = T.y(st.s) + (A ? Math.max(0, st.y - T.y(st.s)) * 0.72 : T.featUp(st.s) + (st.y - T.ride(st.s, dOf(st, st.s), false, true))); c.y += (base - c.y) * k(A ? 7 : 9); const grade = (T.y(st.s - 3) - T.y(st.s + 9)) / 12; c.tilt += (cl(grade, -0.05, 0.2) - c.tilt) * k(2.5);
    const wantBack = (pt ? 6.7 : 8.2) + (big ? 4.2 : A ? 1.1 : 0) + (st.v > 14 ? 0.7 : 0); c.back += (wantBack - c.back) * k(big ? 1.8 : 3); c.s = st.s; const down = (17 * Math.PI / 180) + c.tilt * 0.45, hx = Math.sin(c.yaw), hz = Math.cos(c.yaw), mid = 0.95 + (pt ? 0.25 : 0.55);   // (mid: the point over his wheels that the lens looks at: he stands a little under the middle)
    const lx = P.x, ly = c.y + mid, lz = P.z, pos = new THREE.Vector3(lx - hx * c.back * Math.cos(down), ly + c.back * Math.sin(down), lz - hz * c.back * Math.cos(down)); S.fovK += ((st.boostT > 0 || st.v > 14.4 ? 5 : 0) - S.fovK) * k(3);
    if (st.fin && st.v < 3) { E.cam(new THREE.Vector3(P.x + hx * 5.2 + hz * 1.6, P.y + 1.7, P.z + hz * 5.2 - hx * 1.6), new THREE.Vector3(P.x, P.y + 0.95, P.z), 3, 50); return; }
    E.cam(pos, new THREE.Vector3(lx, ly, lz), 60, (pt ? 50 : 50 / 0.78) + S.fovK); E.focusAt = P; E.focus = c.back;
  },
};

const CSS = `
body.mtb2 #startSub, body.mtb2 #bestLine { display: none; }
#mtb2Place { position: fixed; left: calc(12px + var(--safe-l, 0px)); top: calc(58px + var(--safe-t, 0px)); z-index: 2; opacity: 0; padding: 5px 12px 6px; border-radius: 14px; background: #fff3da; color: #221c46; font: 400 19px/1 'Lilita One', sans-serif; box-shadow: 0 4px 0 rgba(34, 28, 70, .25); transition: opacity .2s; pointer-events: none; }
#mtb2Place.on { opacity: 1; }
body.fa-open #mtb2Place, body.mtb2.fa-open #hudSmall { opacity: 0; }
body.mtb2 #combo { top: calc(70px + var(--safe-t, 0px)); }
#mtb2World { position: fixed; left: 50%; top: 21%; z-index: 2; opacity: 0; transform: translate(-50%, 0) scale(.85); padding: 9px 20px 10px; border-radius: 20px; background: #fff3da; color: #221c46; font: 400 24px/1 'Lilita One', sans-serif; white-space: nowrap; box-shadow: 0 5px 0 rgba(34, 28, 70, .25); pointer-events: none; }
@media (orientation: landscape) { #mtb2World { top: 35%; } }
#mtb2World.on { animation: mtb2World 1.9s ease-out; }
@keyframes mtb2World { 0% { opacity: 0; transform: translate(-50%, 0) scale(.85); } 10% { opacity: 1; transform: translate(-50%, 0) scale(1.03); } 16%, 82% { opacity: 1; transform: translate(-50%, 0) scale(1); } 100% { opacity: 0; transform: translate(-50%, -8px) scale(1); } }
`;
