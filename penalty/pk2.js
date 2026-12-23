// PENALTY STAR in the new style (23 Dec 2026, C2): the cup final. The game itself is the one of game.js: five kicks each, sudden death, four bubbles, shoot, then keep the goal, less time each round.
// The old look stays at ?penalty=old, and a class (?remote=1) plays on it. Files: pk2logic (rules, questions), pk2cam (sizes), pk2world (stadium), pk2act (movements), pk2shot (kicks and cameras), pk2ask (panel).
import * as THREE from './lib/three.module.min.js';
import { makeStage } from '/sports/toy/toystage.js?v=2';
import { toyWorld, toyMaterial } from '/sports/toy/toykit.js?v=4';
import { makeToyFx } from '/sports/toy/toyfx.js?v=5';
import { makeBubbles } from '/sports/toy/toybubbles.js?v=1';
import { makeScreens, toyPage } from '/sports/toy/toyui.js?v=2';
import { QL } from '/sports/perf.js?v=4';
import { mountQuality } from '/sports/quality-ui.js?v=5';
import { MP } from '/sports/mp.js?v=3';
import { sfx, unlock, isMuted, setMuted } from './sound.js';
import { makeStadium } from '/sports/toy/toystad.js?v=1';
import * as C from './pk2cam.js?v=1';
import * as L from './pk2logic.js?v=1';
import { makeWorld } from './pk2world.js?v=3';
import { makeFox } from './pk2fox.js?v=4';
import { makeFoxActor } from './pk2act.js?v=3';
import { loadMoves } from './foxmoves.js?v=5';
import { makePodium } from '/sports/toy/toypodium.js?v=3';
import { makeRobot } from './pk2rob.js?v=3';
import { makeShots } from './pk2shot.js?v=4';
import { makeAsk } from './pk2ask.js?v=2';
import { makeLocker } from './pk2locker.js?v=2';

const Q = new URLSearchParams(location.search), LIST = Q.get('list') === '1', PARTY = LIST && MP.on, HOLD = Q.get('hold') === '1', $ = (id) => document.getElementById(id), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };
const step = (t, k) => { const x = $('loadText'), f = $('loadFill'); if (x) x.textContent = t; if (f && k) f.style.width = k + '%'; };

// ---------- the page and the stage
const page = toyPage({ name: 'PENALTY STAR', sub: 'Tap the bubble with the right word!', sides: [['lockerBtn', 'LOCKER ROOM']] }); await page.ready;
const E = makeStage({ shadow: 13, sunDir: new THREE.Vector3(-0.8, 0.52, 0.34).normalize() }), UI = makeScreens(E, { game: 'penalties', name: 'PENALTY STAR' }), TW = toyWorld(E, 'stadium', { fog: [70, 260], ahead: new THREE.Vector3(0, 0, -1) });
step('Building the stadium…', 40);
const kit = Promise.all([makeWorld(E, { xmas: Q.get('xmas') !== '0' }), makeFox(E), loadMoves('/penalty/models/pk2/foxino-ball2.bin?v=1').catch((e) => { console.warn('moves', e); return null; }), makeRobot(E, { height: C.ROB_H, low: E.low })]);
const SND = makeStadium(); if (!HOLD) await new Promise((r) => setTimeout(r, 0)); SND.prepare();   // (the stadium's sound is made while the models are on their way)
const [W, foxM, MV, R] = await kit; step('Rob puts his gloves on…', 78);
const F = makeFoxActor(foxM, foxM.root.scale.x, MV);
// a white ball with indigo pentagons and fine seams, painted once
function makeBall() {
  const w = 512, h = 256, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), I = g.createImageData(w, h), P = (1 + Math.sqrt(5)) / 2, N = []; for (const s of [-1, 1]) for (const t of [-1, 1]) N.push([0, s, t * P], [s, t * P, 0], [t * P, 0, s]);
  const M = N.map((v) => new THREE.Vector3(...v).normalize().toArray()), ss = (a, b, v) => { const t = cl((v - a) / (b - a)); return t * t * (3 - 2 * t); };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const th = (y + 0.5) / h * Math.PI, ph = (x + 0.5) / w * Math.PI * 2, X = -Math.cos(ph) * Math.sin(th), Y = Math.cos(th), Z = Math.sin(ph) * Math.sin(th); let a = M[0], b = a, e = a, da = -2, db = -2, de = -2; for (const m of M) { const d = m[0] * X + m[1] * Y + m[2] * Z; if (d > da) { e = b; de = db; b = a; db = da; a = m; da = d; } else if (d > db) { e = b; de = db; b = m; db = d; } else if (d > de) { e = m; de = d; } }
    let q0 = b[0] + e[0], q1 = b[1] + e[1], q2 = b[2] + e[2]; const k0 = q0 * a[0] + q1 * a[1] + q2 * a[2]; q0 -= a[0] * k0; q1 -= a[1] * k0; q2 -= a[2] * k0; const pent = 1 - ss(0.265, 0.285, (X * q0 + Y * q1 + Z * q2) / Math.hypot(q0, q1, q2)), r0 = a[1] * b[2] - a[2] * b[1], r1 = a[2] * b[0] - a[0] * b[2], r2 = a[0] * b[1] - a[1] * b[0], seam = 1 - ss(0.012, 0.026, Math.abs(X * r0 + Y * r1 + Z * r2) / Math.hypot(r0, r1, r2)), k = Math.max(pent, seam * 0.55), i = (y * w + x) * 4; I.data[i] = 255 + (52 - 255) * k; I.data[i + 1] = 255 + (42 - 255) * k; I.data[i + 2] = 255 + (124 - 255) * k; I.data[i + 3] = 255; }
  g.putImageData(I, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = THREE.RepeatWrapping; const m = new THREE.Mesh(new THREE.SphereGeometry(C.G.ball, 30, 20), toyMaterial('shiny', { map: t, keep: 1, own: true })); m.castShadow = true; m.name = 'Ball'; E.scene.add(m); return m; }
const ball = makeBall(), FX = makeToyFx(E, { low: E.low });

// ---------- the state of a game
const S = { phase: 'menu', qi: -1, q: null, gk: false, questions: [], results: [], ans: [], picks: [], streak: 0, lastPower: 0, saves: 0, stops: 0, joys: 0, chosen: -1, playing: false, best: 0 };
let RT = 0; const clock = () => (HOLD ? RT : performance.now() / 1000), rest = (s) => { const t = clock() + s; return E.until(() => clock() >= t); };
const MPG = { on: PARTY, picks: {}, done: {}, kicks: {}, got: false, safety: 0 };
const me = () => (MPG.on && !MP.host ? 1 : 0), foe = () => (MPG.on ? MP.fname.toUpperCase().slice(0, 9) : 'ROB');
const wake = () => { unlock(); SND.start(); };
const snd = { step: () => sfx.step(), kick: (t) => SND.kick(t === 'power' ? 1.25 : t === 'chip' ? 0.6 : 1), bounce: (k) => { if (k > 0.2) SND.bounce(k * 0.8); }, net: () => SND.net(1), glove: () => SND.glove(1), post: () => SND.post(1), bonk: () => SND.bonk(), clap: () => SND.clap(0.9, 1.4), charge: () => sfx.star(1), heart: () => SND.heart(), lamp: (u) => { if (performance.now() - lampT > 90) { lampT = performance.now(); clack(u); } } }; let lampT = 0;
// a big lamp goes on: a heavy switch and a short hum, higher from lamp to lamp
function clack(u) { const A = SND.ctx, N = SND.nodes; if (!A || !N || isMuted()) return; const t = A.currentTime; for (const [type, f0, f1, len, v] of [['square', 150, 60, 0.05, 0.3], ['sine', 92, 58, 0.16, 0.7], ['triangle', 520 + 320 * u, 500 + 320 * u, 0.22, 0.1]]) { const o = A.createOscillator(), g = A.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + len); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + len); o.connect(g); g.connect(N.fx); o.start(t); o.stop(t + len + 0.02); } }
const say = { speed: (v) => { if (v) UI.speed(v); } };
const B = makeBubbles(E, { n: 4, onPick: (k) => pick(k) }), ASK = makeAsk();
const X = { E, W, F, R, ball, B, FX, snd, say, pop: (k, good) => { const p = B.pos(k); B.burst(k); B.fade(k); sfx.pop(good); if (good) FX.reward(p, 0.9); }, result: (good) => result(good), bonk: () => new THREE.Vector3(0.3, 1.6, 7) };
// the light of the last kick (pk2world.js has the two worlds) and back to the late sun
X.dusk = () => { W.lamps(0); W.tickLamps(9, E.camera); TW.fadeTo('pkdusk', 0.7); }; X.floods = () => TW.fadeTo('pkfinal', 1.5); const day = () => { W.lamps(1); W.shine = 0.42; TW.fadeTo('stadium', 0.01); };
const SH = makeShots(X);

// ---------- the score at the top: mine always on the left
function board(shooting = null) {
  const T = L.tally(S.results), m = me(), D = [[], []], from = Math.max(0, Math.ceil(Math.max(S.qi + 1, S.results.length) / 2) - L.REG); for (const t of [0, 1]) for (let i = from; i < from + L.REG; i++) { const r = S.results[i * 2 + t]; D[t].push(r == null ? null : r === 'goal' || r === 'let' ? 1 : 0); }
  UI.score({ me: 'foxino', him: 'rob', a: m ? T.b : T.a, b: m ? T.a : T.b, serve: shooting == null ? '' : shooting === m ? 'a' : 'b', streak: S.streak, dots: [D[m], D[1 - m]] }); W.screen(m ? T.b : T.a, m ? T.a : T.b); }
// the kick is decided: at the net or at the glove
let noise = 0.3, noiseTo = 0.3; const crowdUp = (k) => { noise = Math.max(noise, k); };
function result(good) {
  const p = S.plan; if (!p || S.results[S.qi]) return; S.results[S.qi] = S.gk ? (p.goal ? 'let' : 'stop') : p.goal ? 'goal' : 'save'; board(); SND.hit(good ? 1 : 0.5); if (good) { SND.cheer(1); crowdUp(1); } else { SND.aww(1); crowdUp(0.35); }
  const T = S.gk ? (p.goal ? ['GOAL!', true] : [p.save === 'catch' ? 'CAUGHT IT!' : p.save === 'post' ? 'OFF THE POST!' : 'WHAT A SAVE!', false]) : p.goal ? [p.type === 'power' ? 'POWER SHOT!' : p.type === 'chip' ? 'CHEEKY!' : p.type === 'curl' ? 'WHAT A CURL!' : 'GOAL!', false] : ['SAVED!', true]; E.banner(T[0], '', 1050, T[1]); E.flash(good ? '#ffd84a' : '#ff5a4a'); }

// ---------- one question: resolves with { k, t } (k = -1: too slow)
let answerNow = null, askT0 = 0;
function pick(k) { if (!answerNow || S.phase !== 'aim' || !S.q || !S.q.opts[k]) return; answerNow({ k, t: Math.min(L.ansSecs(S.qi), clock() - askT0) }); }
const askTag = () => `${S.qi >= 2 * L.REG ? 'SUDDEN DEATH · ' : ''}${S.gk ? 'YOU ARE IN GOAL' : 'YOU SHOOT'} · ${Math.floor(S.qi / 2) + 1}`;
function askOne() {
  const q = S.q, secs = L.ansSecs(S.qi); S.phase = 'aim'; S.u = 0; board(S.qi % 2); ASK.show({ tag: askTag(), q }); B.top = ASK.foot + 6; B.show(SH.bubbleItems(q, S.gk), 0.06); sfx.bubble(); noiseTo = 0.12; askT0 = clock();
  return new Promise((res) => { answerNow = (a) => { answerNow = null; res(a); }; E.until(() => { if (!answerNow || S.q !== q) return true; const u = (clock() - askT0) / secs; S.u = cl(u); ASK.time(1 - u); if (u >= 1 || (MPG.on && MPG.kicks[S.qi])) { answerNow({ k: -1, t: secs }); return true; } return false; }); }); }

// the phone is turned during a question or an answer: the bubbles go to their places in the new picture
let laidOut = 0; const relay = () => { const a = E.camera.aspect; if (Math.abs(a - laidOut) < 0.01) return; laidOut = a; if (!S.q || !['aim', 'wait', 'answer'].includes(S.phase)) return; B.top = ASK.foot + 6; SH.bubbleItems(S.q, S.gk).forEach((n, i) => { const c = B.list[i]; if (c && c.it) Object.assign(c.it, { x: n.x, y: n.y, z: n.z, r: n.r }); }); };   // (the phone was turned: asked every frame, the picture may be ready later than the event)

// ---------- one kick, from the question to the last cheer
async function kick() {
  const q = S.q, keep = S.gk; S.plan = null; if (!S.final && L.decides(S.results, S.qi) && Q.get('intro') !== '0') { S.final = true; S.phase = 'last'; E.banner(keep ? 'STOP THIS ONE!' : 'THE LAST KICK?', 'it can decide the cup', 1900); await SH.last(keep); } SH.ask(keep); SND.whistle(); const a = await askOne(), wrong = (k) => (k >= 0 ? k : (q.correct + 1) % q.opts.length); S.phase = 'wait'; B.lock(); let mine = a.k, theirs = null;
  if (mine >= 0) { B.pick(mine); sfx.pick(); q.opts.forEach((o, i) => { if (i !== mine && !(keep && i === q.correct)) B.fade(i); }); }
  if (MPG.on) { const m = await friendKick(S.qi, a); mine = MP.host ? m.h : m.g; theirs = MP.host ? m.g : m.h; S.ans[S.qi] = { h: { ok: m.h === q.correct, t: m.ht }, g: { ok: m.g === q.correct, t: m.gt } }; } else S.ans[S.qi] = { h: { ok: mine === q.correct, t: a.t } };
  const o = L.outcome(q, { keep, mine, theirs }); S.chosen = wrong(mine); S.picks[S.qi] = mine >= 0 ? q.opts[mine].text : ''; E.asked++; if (o.me) E.right++; S.streak = o.me ? S.streak + 1 : 0; if (!o.me) S.lastPower = 0; S.best = Math.max(S.best, S.streak);
  // the longer the row of right answers, the finer the shot; every third is the power shot
  let type = 'normal'; if (!keep && o.goal) { if (S.streak - S.lastPower >= 3) { type = 'power'; S.lastPower = S.streak; } else if (S.streak >= 2) type = S.joys % 2 ? 'chip' : 'curl'; }
  const hi = C.BUBBLES[o.shot][1] > 1.4, save = o.goal ? '' : keep ? ['catch', hi ? 'tip' : 'catch', 'post'][S.stops++ % 3] : ['post', hi ? 'tip' : 'catch', 'catch'][S.saves++ % 3];
  const p = (S.plan = { ...o, q, type, save, kmh: type === 'power' ? 118 + Math.min(30, S.streak * 3) : 0 }); S.phase = 'shot'; noiseTo = 0.45;
  if (mine < 0) E.banner('TOO SLOW!', '', 700, true); const seen = keep ? [q.correct, o.shot, o.dive] : [o.shot]; q.opts.forEach((_, i) => { if (!seen.includes(i)) B.fade(i); });
  SH.set(); await rest(0.24); ASK.hide();
  if (keep) await SH.keep(p); else await SH.shoot(p);
  B.hide(); const good = keep ? !o.goal : o.goal, learn = !o.me;
  if (!learn) ASK.reveal({ q, tag: 'RIGHT!', note: good ? '' : `${MP.fname} knew it too!` });
  if (keep) { if (o.goal) await SH.robScored(); else await SH.keepJoy(p, S.stops); } else if (o.goal) { await SH.joy(S.joys++, 1.7); if (type !== 'normal' && !S.final) await SH.robWow(); } else await SH.robSaved(p);
  if (learn) { SH.answer(keep); ASK.reveal({ q, tag: mine < 0 ? 'TOO SLOW' : 'THE RIGHT WORD', note: theirs != null && good ? `${MP.fname} missed it too!` : '' }); B.top = ASK.foot + 6; B.show(SH.bubbleItems(q, keep), 0); B.lock(); B.right(q.correct); if (mine >= 0) B.wrong(mine); q.opts.forEach((_, i) => { if (i !== q.correct && i !== mine) B.fade(i); }); E.missed.push({ before: q.before, right: q.right, after: q.after }); S.phase = 'answer'; await ASK.next(MPG.on ? 3.2 : 9); sfx.click(); }
  ASK.hide(); B.hide(); S.phase = 'between'; }

// ---------- a whole shoot-out
async function play(qs) {
  if (S.playing) return; S.playing = true; E.newGame(); $('end').classList.add('hidden'); $('start').classList.add('hidden'); LK.close(true); document.body.classList.add('pk-play'); if (!qs) L.forgetUsed();
  Object.assign(S, { phase: 'intro', qi: -1, results: [], ans: [], picks: [], streak: 0, lastPower: 0, saves: 0, stops: 0, joys: 0, best: 0, questions: qs || L.buildQuestions(packNow()) }); S.final = false; day(); MPG.picks = {}; MPG.done = {}; if (!qs || MP.host) MPG.kicks = {}; noiseTo = 0.5; if (Q.get('intro') !== '0') { board(); await SH.intro(); }
  for (;;) { if (S.qi >= 0 && !S.endless && L.shootoutOver(S.results)) break; if (S.qi + 1 >= L.KMAX || !S.questions[S.qi + 1]) break; S.qi++; S.gk = S.qi % 2 !== me(); S.q = S.questions[S.qi]; if (S.qi === 2 * L.REG) { E.banner('SUDDEN DEATH!', 'the next goal can win it', 1300); await rest(0.9); } await kick(); }
  await finish(); S.playing = false; }

// ---------- the podium in front of the goal: the winner on the high step (?podium=0 = straight to the result)
const POD = makePodium(E, { x: 0, y: 0, z: 5.2, yaw: 0, FX, plates: true, hold: 5.5 }), onStep = (A, acts) => { let y = 0, t = 0, what = 'idle'; return { root: A.root, play(w) { y = A.root.position.y; t = 0; what = w; }, tick(dt) { t += dt; const p = A.root.position, x = p.x, z = p.z; acts[what](t, dt); p.set(x, p.y + y, z); A.root.updateMatrixWorld(true); } }; };
const foxStep = onStep(F, { cheer: (t, dt) => { F.do('cup', t, 16, dt, t % 2.6 > 1.3 ? 0.2 * Math.abs(Math.sin((t % 2.6 - 1.3) / 1.3 * Math.PI * 3)) : null); F.fox.face('happy'); cupAt('both'); }, idle: (t, dt) => F.do('idle', t, 10, dt), sad: (t, dt) => { F.do('s_head', t < 0.8 ? t : 0.69 + 0.11 * Math.cos((t - 0.8) * 2.4), 8, dt);   /* (from 0.85 s on the move turns his back to us: on the podium he stays before that, and his head and arms go slowly down and up) */ F.fox.face(t % 5 < 3.4 ? 'oops' : 'happy'); } });
const robStep = onStep(R, { cheer: (t, dt) => { R.face('happy'); R.do('hold', t, 14, dt); cupAt('top'); }, idle: (t, dt) => R.do('idle', t, 10, dt), sad: (t, dt) => { if (t < 2.4) R.do('sad', t, 10, dt); else if (t < 3.6) R.do('sad_up', t - 2.4, 12, dt); else R.do('wave', t - 3.6, 8, dt); } });
// the cup of the final: the winner holds it up (Foxino: its foot stands on his right hand, high beside his head, its handles turned away from his ear; Rob: over his head)
let cup = null; const hv = new THREE.Vector3(), cupV = new THREE.Vector3(), cupAt = (how) => { if (!cup) return; if (how === 'top') R.top(cupV); else F.hand('palm', cupV); cup.userData.how = how; cup.visible = true; };
const cupTick = () => { if (!cup || !cup.visible) return; if (cup.userData.how === 'top') R.top(cupV).y -= 0.2; else F.hand('palm', cupV); const one = cup.userData.how !== 'top'; cup.position.copy(cupV); cup.rotation.set(0, (one ? 1.15 : 0) + 0.25 * Math.sin(RT * 1.7), one ? 0.13 + 0.03 * Math.sin(RT * 2.6) : 0, 'ZYX'); };
const cannons = () => { for (const m of W.muzzles) for (const d of [0.6, 2.4]) FX.confetti(cupV.copy(m.at).addScaledVector(m.dir, d), 1.25, 26); SND.kick(1.3); };
async function podium(won, a, b) { if (Q.get('podium') === '0') return; S.phase = 'podium'; F.keeper(false); F.root.rotation.set(0, 0, 0); ball.visible = false; W.show('back', true); W.net.look(1); const g = (n) => `${n} goal${n === 1 ? '' : 's'}`, me1 = { name: MPG.on ? MP.name : 'Foxino', R: foxStep, me: true, val: g(a), face: 'foxino' }, him1 = { name: MPG.on ? MP.fname : 'Rob', R: robStep, val: g(b), face: 'rob' };
  if (!cup) { cup = W.piece('Trophy'); if (cup) { cup.visible = false; E.scene.add(cup); } } const t0 = E.T; E.until(() => !POD.on && E.T - t0 > 1 || E.T - t0 > 1.2).then(() => { if (POD.on) cannons(); });
  await POD.show(won ? [me1, him1] : [him1, me1]); POD.hide(); E.camTargetPos = null; E.snapCam();   /* (the podium's lens lets go, or it would hold the picture for the whole next game) */ if (cup) cup.visible = false; ball.visible = true; }

async function finish() {
  const w = L.shootoutWinner(S.results, S.ans, MPG.on), m = me(), won = w.w === m, kicks = w.na + w.nb, a = m ? w.b : w.a, b = m ? w.a : w.b; let right = 0; for (let k = 0; k < kicks; k++) { const x = S.ans[k] || {}, y = m ? x.g : x.h; if (y && y.ok) right++; }
  const share = kicks ? right / kicks : 0, stars = L.starsOf(share); S.phase = 'cheer'; S.end = { ...w, won, right, kicks, stars }; S.q = null; UI.score(null); document.body.classList.remove('pk-play');
  SND.whistle(true); SND.music(null); SND.finish(won); W.cheer(1, won ? 0 : 1, 6); if (won) { await SH.joy(0, 2.4); } else await SH.robScored(); await podium(won, a, b); S.phase = 'end'; SH.end(won);
  const all = store.get('penalty-best', {}), key = setKey(), prev = all[key], ps = prev && prev.kicks ? prev.right / prev.kicks : -1, fresh = !prev || stars > (prev.stars || 0) || (stars === (prev.stars || 0) && share > ps); if (fresh) { all[key] = { stars, right, kicks, won, score: `${w.a}–${w.b}`, v: 2 }; store.set('penalty-best', all); }
  const how = w.how === 'goals' ? (kicks > 2 * L.REG ? 'in sudden death' : 'on penalties') : w.how === 'right' ? 'on right answers' : 'on faster answers'; UI.finish({ title: won ? 'YOU WIN!' : `${foe()} WINS`, medal: stars, score: `${a} : ${b}`, unit: how, best: fresh ? (won ? 'NEW BEST!' : '') : prev && prev.kicks ? `${prev.right}/${prev.kicks}` : '', tiles: [[`${right}/${kicks}`, fresh && !won && right ? 'right words · your best' : 'right words'], [String(S.best), 'in a row']], missed: E.missed }); packCard();
  if (LIST && window.parent !== window) window.parent.postMessage({ fs: 'finished', shootout: true, goals: a, vs: b, won, how: w.how, stars, right, of: kicks }, '*'); }

// ---------- the packages of questions
const FP = window.FugioPacks, PACKS = FP ? FP.sort(window.GUMMY_PACKAGES || []) : window.GUMMY_PACKAGES || []; let ids = store.get('penalty-packs', []).filter((id) => PACKS.some((p) => p.id === id)); if (!ids.length && PACKS.length) ids = [PACKS[0].id];
const packNow = () => (FP ? FP.merge(PACKS, ids) : PACKS.find((p) => p.id === ids[0])) || PACKS[0], setKey = () => ids.slice().sort().join('+');
function packCard() { const s = FP ? FP.summary(PACKS, ids) : { title: 'Questions', sub: '', level: '' }; $('packBtn').innerHTML = `<small>ENGLISH QUESTIONS${s.level ? ` · ${esc(s.level)}` : ''}</small>${esc(s.title)}`; const b = store.get('penalty-best', {})[setKey()]; $('bestLine').textContent = b ? (b.kicks ? `BEST ${b.right}/${b.kicks} ${'★'.repeat(b.stars || 1)}` : `BEST ${b.goals}/10`) : ''; }
$('packBtn').onclick = async () => { if (!FP) return; unlock(); sfx.click(); const r = await FP.open(PACKS, ids, { theme: 'gummy', kicker: 'CHOOSE THE QUESTIONS' }); if (r && r.length) { ids = r; store.set('penalty-packs', r); L.forgetUsed(); packCard(); } };

// ---------- buttons
function toMenu() { S.phase = 'menu'; day(); $('end').classList.add('hidden'); $('start').classList.remove('hidden'); packCard(); SH.menu(); noiseTo = 0.25; }
const leave = () => { sfx.click(); if (Q.get('from') === 'sports') { location.href = '/sports/'; return; } if (window.parent !== window) window.parent.postMessage({ fugio: 'leave' }, '*'); else location.href = '/'; };
$('leaveBtn').onclick = leave; $('playBtn').onclick = () => { wake(); sfx.click(); play(); }; $('againBtn').onclick = () => { wake(); sfx.click(); play(); }; $('menuBtn').onclick = () => { if (LIST) leave(); else { sfx.click(); toMenu(); } };
const mute = $('muteBtn'), mark = () => mute.classList.toggle('muted', isMuted()); mark(); mute.onclick = () => { unlock(); setMuted(!isMuted()); mark(); if (!isMuted()) sfx.click(); };
const LK = makeLocker({ E, W, F, R, SH, store, sfx, unlock, open: () => { S.phase = 'locker'; F.do('idle', 0, Infinity, 0); $('start').classList.add('hidden'); }, close: () => toMenu() }); $('lockerBtn').onclick = () => { sfx.click(); LK.open(); };

// ---------- with a friend: the host is the referee; both answer the same question, the kick runs when both have tapped (the rules and messages of game.js)
const bot = (qi) => { const q = S.questions[qi]; return Math.random() < 0.65 ? q.correct : (q.correct + 1 + Math.floor(Math.random() * (q.opts.length - 1))) % q.opts.length; };
function referee(qi) {
  const P = MPG.picks[qi]; if (!P || MPG.done[qi]) return;
  if (P.h != null && P.g != null) { MPG.done[qi] = 1; clearTimeout(MPG.safety); const m = { t: 'kick', qi, h: P.h, g: P.g, ht: P.ht ?? L.ansSecs(qi), gt: P.gt ?? L.ansSecs(qi) }; MP.send(m); MPG.kicks[qi] = m; return; }
  if (P.h != null) { clearTimeout(MPG.safety); MPG.safety = setTimeout(() => { if (!MPG.done[qi]) { P.g = -1; referee(qi); } }, L.ansSecs(qi) * 1000 + 6000); } }
async function friendKick(qi, a) {
  if (MP.alive && !MPG.kicks[qi]) { if (MP.host) { const P = (MPG.picks[qi] = MPG.picks[qi] || {}); P.h = a.k; P.ht = a.t; referee(qi); } else MP.send({ t: 'pick', qi, k: a.k, ms: a.t }); if (!MPG.kicks[qi]) ASK.note(`Waiting for ${MP.fname}…`); await E.until(() => MPG.kicks[qi] || !MP.alive); }
  if (MPG.kicks[qi]) return MPG.kicks[qi]; const b = bot(qi); return MP.host ? { h: a.k, g: b, ht: a.t, gt: a.t } : { h: b, g: a.k, ht: a.t, gt: a.t }; }
async function friends() {
  window.MPBOT = { q: () => (S.phase === 'aim' && S.q && answerNow ? { id: 'p' + S.qi, correct: S.q.correct, n: S.q.opts.length } : null), answer: (k) => pick(k), state: () => ({ qi: S.qi, gk: S.gk, goals: S.results.length, phase: S.phase }) };
  MP.listen((m) => { if (m.t === 'qs' && !MP.host && !MPG.got) { MPG.got = true; play(m.qs); } else if (m.t === 'pick' && MP.host) { const P = (MPG.picks[m.qi] = MPG.picks[m.qi] || {}); P.g = m.k; P.gt = m.ms; referee(m.qi); } else if (m.t === 'kick' && !MP.host) MPG.kicks[m.qi] = m; });
  MP.onLost(() => { E.banner(`${foe()} LEFT`, 'you play on', 1500, true); if (!S.playing && S.phase !== 'end') play(); }); const ok = await MP.ready(90000); if (!ok) { MPG.on = false; play(); return; }
  if (MP.host) { const qs = L.buildQuestions(packNow()); MP.send({ t: 'qs', qs }); play(qs); } else setTimeout(() => { if (!MPG.got) { MPG.got = true; MP.giveUp(); play(); } }, 40000); }

// ---------- every frame
const him = new THREE.Vector3();
const frame = (dt, rdt) => {
  RT += rdt; F.rdt = R.rdt = rdt; relay(); if (POD.on) { POD.update(rdt); if (POD.on && innerWidth < innerHeight) { const k = Math.min(1, Math.max(0, (POD.t - 1.4) / 1.5)), e = k * k * (3 - 2 * k); E.camTargetPos.y -= 0.65 * e; E.camTargetLook.y += 0.62 * e; } else if (POD.on && innerHeight <= 520) { const e = Math.min(1, Math.max(0, POD.t / 2.6)); E.camTargetPos.z += 0.5 * e; E.camTargetLook.y += 0.34; E.camTargetPos.y += 0.1; } cupTick(); R.update(rdt, RT, E.camera); him.set(0, 1, 5); W.update(dt, E.camera, him); TW.update(dt); FX.update(dt); E.focusAt.set(0, 0, 5); E.focus = 8; SND.crowd(0.8); return; }
  const calm = S.phase === 'menu' || S.phase === 'locker' || S.phase === 'end'; if (S.phase === 'aim' || S.phase === 'wait') { E.timeScale = E.slow = 0.3; SH.askTick(rdt); } SH.update(dt, rdt); R.update(rdt, RT, E.camera); LK.update(rdt); if (calm) him.set(0, 1, 8); else him.copy(ball.position); W.update(dt, E.camera, him); TW.update(dt); FX.update(dt); B.update(rdt);
  E.focusAt.set(0, 0, calm ? 8 : 5); E.focus = E.camera.position.distanceTo(F.root.position); noise += (noiseTo - noise) * Math.min(1, rdt * 0.9); SND.crowd(S.phase === 'last' ? 0.02 : noise); if (S.playing && S.phase !== 'cheer' && S.phase !== 'end') SND.music({ streak: S.streak, ask: S.phase === 'aim' || S.phase === 'wait' || S.phase === 'answer', slow: S.phase === 'last' || E.slow < 0.6 && S.phase === 'shot' }); };

// ---------- start
// every shader of the first picture is built in the background, all at the same time; the first picture then finds them ready. (Drawing at once would wait for one after the other: 2.5 s on the PC.)
async function shaders() { const r = E.renderer, G = E.post.GFX, L = E.scene.children.map((o) => [o, o.visible]), sh = r.shadowMap.enabled; try { for (const [o] of L) o.visible = false; G.t = 0; E.draw(); for (const [o, v] of L) o.visible = v;   /* (an empty picture: look.js only marks who throws and gets a shadow) */
    r.shadowMap.enabled = G.level > 0; r.setRenderTarget(E.post.target()); const all = r.compileAsync(E.scene, E.camera); r.setRenderTarget(null); r.shadowMap.enabled = sh; await Promise.race([all, new Promise((ok) => setTimeout(ok, 8000))]); } catch (e) { for (const [o, v] of L) o.visible = v; r.setRenderTarget(null); console.warn('shaders', e); } }
// the big words and a number that changes: the browser builds shaders of its own for these too (0.2 to 0.6 s at the first goal, measured in Tennis by Coder 3). The loading screen a breath see-through meanwhile: what lies behind a closed one is never painted
async function words() { const see = (ms) => new Promise((r) => setTimeout(r, ms)), LD = $('loading'); try { LD.style.opacity = '.985'; const D = [null, null, null, null, null]; UI.score({ me: 'foxino', him: 'rob', a: 0, b: 0, serve: 'a', streak: 0, dots: [D, D] }); E.flash('#ffd84a'); E.banner('GOAL! SHOT!', 'it can decide the cup', 900); await see(240); UI.score({ me: 'foxino', him: 'rob', a: 1, b: 1, serve: 'b', streak: 2, dots: [[1, 0, null, null, null], [1, 0, null, null, null]] }); UI.speed(88); E.flash('#ff5a4a'); E.banner('SAVED!', '', 900, true); await see(260); } catch (e) { console.warn('words', e); } LD.style.opacity = ''; $('banner').hidden = true; { const v = $('tuSpeed'); if (v) v.className = ''; } UI.score(null); }
// the panels of the game are painted once too, under the loading screen: the browser builds its own shaders for them, and that was 0.4 s at the tap on PLAY
async function panels() { try { const q = { before: 'I am ', right: 'ten', after: '.', opts: ['a', 'b', 'c', 'd'].map((text, i) => ({ text, i })), correct: 0 }; board(0); ASK.show({ tag: 'YOU SHOOT', q }); $('pkNext').classList.add('on'); E.banner('READY', 'go', 200); const wait = (ms) => new Promise((r) => setTimeout(r, ms)), go = () => { for (let i = 0; i < 12; i++) B.update(0.05); }; B.top = ASK.foot + 6; B.show(SH.bubbleItems(q, false), 0); go(); await wait(200); ASK.reveal({ q, note: 'ok' }); B.right(0); B.wrong(1); go(); $('podBoard').className = 'on'; await wait(160); } catch (e) { console.warn('panels', e); } $('podBoard').className = ''; B.hide(); $('pkNext').classList.remove('on'); ASK.hide(); UI.score(null); }
async function begin() {
  try { POD.show([{ name: 'Foxino', me: true, val: '3 goals', face: 'foxino' }, { name: 'Rob', val: '0 goals', face: 'rob' }]); POD.hide(); E.camTargetPos = null; } catch (e) { console.warn('podium', e); }   /* (its steps and name plates are built here, so E.warm draws them once too: at the first podium that was a stop of 0.1 s) */
  packCard(); SH.menu(); LK.wear(); E.step(0.016, frame); if (FX.warm) FX.warm(); try { cup = W.piece('Trophy'); if (cup) { cup.visible = false; E.scene.add(cup); } X.dusk(); E.step(0.8, () => TW.update(0.8)); X.floods(); E.step(1.6, () => TW.update(1.6)); day(); E.step(0.02, frame); } catch (e) { console.warn('early', e); }   /* (the evening's skies and the cup: made behind the loading screen, so nothing jerks later) */ step('Almost ready…', 92); await Promise.all([shaders(), panels()]); await words(); await E.warm((t) => step(t)); step('Ready!', 100); if (!HOLD) E.run(frame, { menu: () => S.phase === 'menu' || S.phase === 'end' });
  setTimeout(() => { $('loading').classList.add('gone'); window.PS.ready = true; if (LIST) { wake(); addEventListener('pointerdown', wake, { once: true }); if (PARTY) friends(); else play(); return; } $('start').classList.remove('hidden'); mountQuality($('start'), { top: true, picked: QL.auto ? QL.level : '' }); }, 60); }

// ---------- test hooks (the names of the old game, so its test tools still work)
const yieldNow = () => new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });
window.PS = { ready: false, S, E, W, F, R, B, SH, ASK, LK, FX, UI, THREE, renderer: E.renderer,
  state: () => ({ phase: S.phase, q: S.qi + 1, total: L.KMAX, results: S.results.slice(), gk: S.gk, board: L.tally(S.results), over: L.shootoutOver(S.results), end: S.end || null, secs: S.q ? L.ansSecs(S.qi) : 0, sentence: S.q ? `${S.q.before}___${S.q.after}` : null, right: S.q && S.q.right, options: S.q && S.q.opts.map((o) => o.text), correct: S.q ? S.q.correct : -1, chosen: S.chosen, packs: ids.slice() }),
  start: (x) => { if (x) { ids = x; packCard(); } unlock(); play(); return true; }, answer: (right = true) => { if (S.phase !== 'aim') return false; const n = S.q.opts.length, k = right ? S.q.correct : (S.q.correct + 1 + Math.floor(Math.random() * (n - 1))) % n; pick(k); return k; }, tap: pick, next: () => ASK.press(),
  info: () => ({ triangles: E.tris, calls: E.calls, max: E.maxTris, world: W.tris, crowd: W.crowds.map((c) => c.tris) }),
  // (?hold=1: the game stands still and a test moves it: run(seconds, { every, shot, until }) steps it at 60 a second and calls shot() for pictures)
  run: async (secs, o = {}) => { const n = Math.round(secs * 60); for (let i = 0; i < n; i++) { E.step(1 / 60, frame); for (let j = 0; j < 4; j++) await Promise.resolve(); if (i % 2 === 0) await yieldNow(); if (o.until && o.until()) { E.draw(); return i / 60; } if (o.every && i % o.every === 0) { E.draw(); o.shot(i / 60); } } E.draw(); return secs; } };
if (HOLD) import('./pk2-film.js').catch(() => {});
begin().catch((e) => { console.error(e); step('Something went wrong. Please try again.'); });
