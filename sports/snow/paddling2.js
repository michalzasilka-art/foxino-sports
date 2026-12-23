// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1; Michal: "Redo all the games in foxino sports in this style … make sure each model is perfect … keep the image generated").
// Five dragon boats race down an icy fjord on a cold bright morning: start bay, pines, rapids, the glacier, the narrows, the final sprint. Played as before: ten questions, six seconds each, and the
// answer counts most when the salmon is in the green part of the bar. The old game is paddling.js: ?paddling=old, and the class race.
// The course and all rules in numbers: pd2course.js · water: pd2water.js · boats and crews: pd2boat.js, pd2row.js · rhythm bar: pd2bar.js · light, cards, screens, effects: Coder 3's toy kit.
// Tests: ?bot=2 all right in the green, ?bot=wrong, ?bot=1 every fourth wrong, ?bot=idle; &botms=2600 how long the bot thinks.
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { LOW } from '/sports/perf.js?v=4';
import { MOODS } from '../mood.js?v=4';
import { WORLDS, toyWorld, applyToy } from '../toy/toykit.js?v=4';
import { makeFastAsk } from '../toy/toyask.js?v=3';
import { makeToyFx } from '../toy/toyfx.js?v=5';
import { makeScreens } from '../toy/toyui.js?v=2';
import * as C from './pd2course.js?v=1';
import { makeWater } from './pd2water.js?v=2';
import { makeFleet, SEAT } from './pd2boat.js?v=3';
import { loadFoxino } from './pd2fox.js?v=3';
import { makeSpray } from './pd2spray.js?v=1';
import { makeBig } from './pd2big.js?v=1';
import { makePdSound } from './pd2snd.js?v=1';
import { makeEnd } from './pd2end.js?v=2';
import { makeWorld } from './pd2world.js?v=4';
import { loadKit } from './pd2kit.js?v=2';
import { makeBar } from './pd2bar.js?v=2';
import { nameFont, nameReady } from '../toy/toyname.js?v=1';

const QS = new URLSearchParams(location.search);
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, ORD = ['st', 'nd', 'rd', 'th', 'th'];
const { L, QN, T_ANS, MARKS } = C;

// the fjord's light: a cold bright morning, the sun low on his left, warm on the snow, blue shadows, turquoise below
WORLDS.fjord = { ground: 0xeaf4ff, second: 0xb9d4f2, structure: 0x8a5a3a, accent: 0xff6b5e, sky: 0x8fd0f5, shadow: 0x3f63cc, sun: [0xffe6bd, 34], skies: [0x1f72d6, 0x7cc8f6, 0xe6f5ff], cloud: 0xffffff, clouds: 0.6, soft: 0.95, lean: 0.24, air: 0.5, warm: 0.1, rim: 1.6, vig: 0.4, grade: [0.1, 0.0, 0.16, 0.1] };
{ const w = WORLDS.fjord; MOODS['toy-fjord'] = { ...MOODS['toy-wild'], top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunEl: Math.sin(w.sun[1] * Math.PI / 180), grade: { sat: 1, warm: 0, gold: 0, vig: w.vig, con: 0, blur: 0, glow: 0 } }; }

const S = { phase: 'menu', time: 0, clock: 0, pc: C.C0, inR: 0, streak: 0, ask: null, cam: {} };
export const _S = S;
let _V = null; const THREE_cam = () => S.E.camera.position;
let THREE = null, W = null, F = null, FA = null, FX = null, TW = null, UI = null, BAR = null, SP = null, SND = null, BIG = null, END = null, LAND = null;
const partySeed = () => { if (!/^(host|join)$/.test(QS.get('mp') || '')) return null; const k = `${QS.get('mps') || ''}|${QS.get('mpr') || 0}|${QS.get('mpi') || 0}`; let h = 2166136261; for (const ch of k) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };

// (places after the finish go by the tenths that are shown: the friend's time arrives rounded, mine is not, and in a near dead heat both phones put the other one first. Equal tenths = the same place for both, as in the lobby's "It's a draw!")
const tenth = (t) => Math.round(t * 10), byTime = (a, b) => tenth(a.eta) - tenth(b.eta) || (b === S.me) - (a === S.me);
// two players: the friend's name over his boat, his own time as soon as his phone sends it
const friendName = (E) => String((E.friend && E.friend.name) || QS.get('fname') || 'FRIEND').slice(0, 12).toUpperCase(), friendTime = (E) => (E.friend && E.friend.done && E.friend.score > 0 ? E.friend.score : 0);
// (č ď ě ň ř ť ů are not in the big font: such a name is written completely in Nunito; drawn once more when the fonts have come)
function nameTag(E, name) { const c = document.createElement('canvas'), g = c.getContext('2d'), F = nameFont(name, 46), draw = () => { g.font = F; const w = Math.ceil(g.measureText(name).width) + 56; c.width = w; c.height = 76; g.font = F; g.fillStyle = '#1b1440'; g.beginPath(); g.moveTo(16, 4); g.lineTo(w - 4, 4); g.lineTo(w - 16, 72); g.lineTo(4, 72); g.closePath(); g.fill(); g.lineWidth = 5; g.strokeStyle = '#ff9a3d'; g.stroke(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(name, w / 2, 41); return w / 76; }, k = draw(), t = new E.THREE.CanvasTexture(c); t.colorSpace = E.THREE.SRGBColorSpace; const s = new E.THREE.Sprite(new E.THREE.SpriteMaterial({ map: t, fog: false, toneMapped: false, transparent: true })); s.name = 'pdName'; s.userData.k = k; nameReady().then(() => { t.dispose(); s.userData.k = draw(); t.needsUpdate = true; }); s.position.set(0, 2.35, 0.6); return s; }
export default {
  id: 'paddling', blurb: '', bestShown: (s) => `${s.toFixed(1)} s`,
  look2: true, mood: 'toy-fjord', light: { sky: 'day', skyYaw: 0.3, sunDir: [0.78, 0.55, 0.34], sun: 0xfff3da, sunI: 2.4, hemiSky: 0xc4e6ff, hemiGround: 0x8488d8, hemi: 1.0, rim: 0xffedc7, rimI: 0.4, exposure: 1.0, fog: [70, 420], fogColor: 0xe6f5ff, env: 0.4, flakes: 0, flakeA: 0 },
  async build(E, prog) {
    THREE = E.THREE; S.E = E; _V = new THREE.Vector3(); document.body.classList.add('pd2'); if (!document.getElementById('pd2Css')) { const st = document.createElement('style'); st.id = 'pd2Css'; st.textContent = CSS; document.head.appendChild(st); }
    E.scene.traverse((x) => { if (x.isDirectionalLight && x.castShadow) E.sun = x; });
    prog(10, 'Melting the ice…'); TW = toyWorld(E, 'fjord', { fog: [70, 420], ahead: new THREE.Vector3(0, 0, 1) }); W = makeWater(E, C, { low: LOW }); E.groundAt = null; E.drawDist = 900;
    prog(30, 'Painting the dragons…'); const GL = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), KIT = await loadKit(E, GL, { low: LOW, have: { boats: true, crew: true, paddles: true, ice: true } }); const party = /[?&]party=1/.test(location.search) && window.parent !== window, teams = party ? ['fox', 'friend', 'rob', 'bear', 'hare'] : ['fox', 'rob', 'hare', 'bear', 'owl']; F = makeFleet(E, C, W, { teams, low: LOW, kit: KIT }); S.boats = F.boats; S.me = F.boats[0]; S.friend = party ? F.boats[1] : null;
    if (S.friend) S.friend.g.add(S.tag = nameTag(E, friendName(E))); await this.fox(E, GL); prog(55, 'Growing the pines…'); LAND = await makeWorld(E, { C, GL, low: LOW, winter: true, W });
    FA = makeFastAsk(E, { total: QN, burst: 'drops', gap: 0 }); if (FA.warmFx) FA.warmFx(); BAR = makeBar(); FX = makeToyFx(E, { low: LOW }); FX.warm(); UI = S.ui = makeScreens(E, { game: 'paddling' }); SP = makeSpray(E, W, { low: LOW }); SND = makePdSound(E); BIG = makeBig(E, { C, W, S, SP, FX, SND, low: LOW, find: LAND.find }); LAND.big = () => BIG.id; END = makeEnd(E, { C, S, FX, SP, SND }); LAND.SP = SP; LAND.wave = (x, z) => W.wave(x, z); LAND.crowd.build([[0, 2.5, -10], [0, 2.5, 440]]);
    this.reset(E); window.PD2 = { S, C, W, F, FA, FX, TW, UI, SP, SND, BIG, END, LAND, game: this }; prog(98, 'Ready to paddle!');
  },
  // Foxino at the back of his boat (pd2fox.js)
  async fox(E, GL) { const f = await loadFoxino(E, GL, { size: 1.78, y: SEAT.back.y, z: SEAT.back.z }); S.me.body.add(f.g); S.fox = S.me.hero = { g: f.g, R: f.R, side: -1, off: 0, look: 0 }; S.foxInfo = f.info; },
  reset(E) {
    if (END) END.hide(); if (FA) FA.reset(); if (FX) FX.clear(); if (SP) SP.clear(); if (SND) SND.stop(); Object.assign(S, { phase: 'menu', time: 0, clock: 0, pc: C.C0, inR: 0, streak: 0, ask: null, cam: {}, sinceAsk: 0, log: [], part: 0, early: 0, lateN: 0 }); if (BAR) BAR.hint('');
    S.boats.forEach((b, i) => Object.assign(b, { s: -SEAT.bow - 1.6, d: C.LANES[i], v: 0, c: 0.6, ph: 0.52 + i * 0.03, push: 0, ms: 0, am: 0.35, fin: false, finT: 0, cheer: 0, power: 1, rock: 0, sprint: 1, lean: 0, y: 0, pitch: 0, roll: 0, mess: 0, so: 0, dd: 0, yaw: 0 })); E.slow = 1; if (BIG) BIG.reset(); W.ring(0, 0, 0, 0); F.update(0.2, 0); this.camera(E, 0, true); E.snapCam();
  },
  menu() { S.phase = 'menu'; if (S.E && S.E.friend) Object.assign(S.E.friend, { p: null, done: false, score: null }); },
  async run(E) {
    this.reset(E); S.phase = 'start'; S.t3 = 0; BIG.count(0); E.snapCam(); SND.start(); for (const n of ['3', '2', '1']) { E.banner(n, '', 700); SND.count(false); await E.wait(0.8); }
    E.banner('GO!', 'TAP IN THE GREEN!', 1300); S.phase = 'race'; SND.count(true); LAND.crowd.cheer(1); const seed = partySeed();
    for (let i = 0; i < QN; i++) { await E.until(() => S.me.s + SEAT.bow >= MARKS[i]); const r = await this.ask(E, i, seed); if (!r.cancelled) this.rhythm(E, r); }
    await E.until(() => S.me.fin); S.phase = 'done'; UI.ride(null); let pl = this.order().indexOf(S.me) + 1; E.banner(`${pl}${ORD[pl - 1].toUpperCase()}!`, `${E.fmtTime(S.me.finT)} s`, 2000); SND.finish(pl); LAND.crowd.cheer(1, null, 4); for (let k = 0; k < 3; k++) { const q = C.at(L, [-7, 0, 7][k], {}); FX.confetti(new THREE.Vector3(q.x, 6.5, q.z), 1.5, 40); } if (pl === 1) try { E.sfx.cheer && E.sfx.cheer(); } catch (e) { /* no sound */ }
    await E.wait(3.4); S.order = this.order(); pl = S.order.indexOf(S.me) + 1; const total = Math.round(S.me.finT * 10) / 10; UI.result({ place: pl, of: S.boats.length, time: S.me.finT }); E.medalFor = () => [0, 3, 2, 1, 0, 0][pl] || 0;
    await E.finish({ score: total, shown: `\u200b${total.toFixed(1)}`, unit: 'seconds', better: 'low', line: `${pl}${ORD[pl - 1]} of ${S.boats.length} boats · ${S.inR} of ${QN} in rhythm` });   // (the invisible sign in front: 55.7 is shown as it is, a count-up would end at 55)
    setTimeout(() => { const t = document.getElementById('tuTiles'); if (t && S.phase === 'done') t.innerHTML = [[E.right, `/${E.asked}`, 'right words'], [S.inR, `/${QN}`, 'in rhythm']].map(([a, b, c]) => `<div><b>${a}<small>${b}</small></b><span>${c}</span></div>`).join(''); }, 0);
  },
  // the end: the five boats in front of the stand (the engine calls this before its own end screen)
  async podium(E) {
    S.order = S.order || this.order(); SND.start(); S.board = () => { const o = S.order.slice(); if (S.friend) { const t = friendTime(E); if (t) S.friend.eta = t; o.sort(byTime); } return o.map((b) => ({ b, pl: 1 + o.filter((x) => tenth(x.eta || x.finT) < tenth(b.eta || b.finT)).length, me: b === S.me, name: b === S.me ? 'YOU' : b === S.friend ? friendName(E) : b.T.name, time: E.fmtTime(b.eta || b.finT) })); }; await END.show(S.board()); SND.stop();
  },
  // Christmas (from 24 November, the engine calls this with the shared kit): two big trees and a snowman at the start and at the finish, strings of lights over both gates
  async xmas(E, X) {
    if (!X.ok || !LAND) return; const V = (s, d, y = 0) => { const q = C.at(s, d, {}); return new THREE.Vector3(q.x, y, q.z); };
    for (const [s, a, b, y] of [[0, -12.6, -5.6, 7.75], [0, 5.6, 12.6, 7.75], [L, -12, 12, 6.8]]) { const P = [], n = Math.round((b - a) / 4) || 1; for (let i = 0; i <= n; i++) P.push(V(s - 0.45, a + (b - a) * i / n, y)); X.lights(P, { sag: 0.4, per: 5, size: 0.2, glow: 1.2 }); }   // (at the start the dragons' heads stay free)
    for (const [n, s, sd, off, k] of [['XmasTree_Big', 54, 1, 5, 1.5], ['XmasTree_Small', 50, -1, 5, 1.7], ['Snowman', -9, 1, 3, 1.3], ['XmasTree_Big', 464, -1, 6, 1.5], ['XmasTree_Small', 462, 1, 5, 1.7], ['Snowman', 398, -1, 2.6, 1.3]]) { const light = LOW && n === 'XmasTree_Big'; const d = sd * ((sd > 0 ? C.shoreL(s) : C.shoreR(s)) + off), p = V(s, d); p.y = LAND.heightAt(p.x, p.z); const o = X.put(light ? 'XmasTree_Small' : n, p, C.heading(s) + (sd > 0 ? -1.9 : 1.9), light ? k * 1.5 : k); if (o) { (LAND.xmas = LAND.xmas || []).push(o); o.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.noCast = true; } }); } }
  },
  // one question: six real seconds; the world runs at half speed while he reads (as before)
  async ask(E, i, seed) {
    const R = Math.random; if (seed != null) { let a = (seed + i * 7919) >>> 0; Math.random = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }   // (two players: the same question on both phones)
    const q = S.ask = { t: 0, i }; let p; try { p = FA.ask({ how: 'tap', tag: `STROKE ${i + 1} / ${QN}`, timeout: T_ANS }); } finally { Math.random = R; } BAR.show(); E.slow = 0.5;
    const r = await p; S.ask = null; S.sinceAsk = 0; E.slow = 1; r.u = cl(r.secs / T_ANS, 0, 1); r.zone = r.timedOut ? 'timeout' : C.zoneOf(r.u); BAR.stop(r.ok && r.zone === 'green'); return r;
  },
  // an answer → how well the crew paddles together = the boat's speed (all numbers as before)
  rhythm(E, r) {
    const z = r.ok ? r.zone : r.timedOut ? 'timeout' : 'wrong', b = S.me; S.pc = cl(S.pc + C.GAIN[z], 0.1, 1); b.v = Math.max(0.9, b.v + C.K * C.KICK[z]); if (/E$/.test(z)) { S.early = (S.early || 0) + 1; S.lateN = 0; } else if (/L$|timeout/.test(z)) { S.lateN = (S.lateN || 0) + 1; S.early = 0; } else if (z === 'green') S.early = S.lateN = 0; const again = S.early > 1 ? 'wait for the green' : S.lateN > 1 ? 'tap in the green' : ''; BAR.hint(S.early > 1 ? 'early' : S.lateN > 1 ? 'late' : '');   /* (the second time in a row the bar itself says what to do) */ const at = new THREE.Vector3(b.x, 2.1, b.z);
    if (r.ok) b.push = z === 'green' ? 1 : 0.55;   /* (they pull harder) */ if (z === 'green') { S.streak++; S.inR++; SND.good(S.streak); LAND.crowd.cheer(0.6); S.boost = 1; for (const w of b.blades) SP.burst(w.p.x, 0.1, w.p.z, { n: 9, up: 3.4, out: 1.1, size: 0.16, life: 0.8 }); E.pop('IN RHYTHM!', at, 'perfect', S.streak > 1 ? `${S.streak} in a row` : ''); } else { S.streak = 0; E.pop({ yelE: 'TOO FAST!', yelL: 'TOO LATE!', redE: 'WAY TOO FAST!', redL: 'WAY TOO LATE!', timeout: 'TOO SLOW!', wrong: 'OUT OF RHYTHM!' }[z], at, /yel/.test(z) ? 'good' : 'bad', again && z !== 'wrong' ? again : /yel/.test(z) ? 'aim for the green' : ''); if (!/yel/.test(z)) { b.rock = z === 'wrong' ? 1 : 0.6; b.mess = z === 'wrong' ? 1 : 0.7; { const a = Math.floor(Math.random() * 6); b.late = [a, z === 'wrong' ? (a + 1 + Math.floor(Math.random() * 5)) % 6 : -1]; } SND.oops(); this.soak(b); E.shake(0.3); } }
    S.log.push({ i: S.log.length, z, s: +b.s.toFixed(1), c: +S.pc.toFixed(2), t: +S.time.toFixed(1) });
  },
  // between two questions he looks over at the boat beside him now and then; while a word is open he looks ahead
  glance(rdt) { const h = S.fox, b = S.me; if (!h) return; let to = 0; if (S.phase === 'race' && !S.ask && !b.fin && (S.clock + 1.2) % 4.6 < 1.5) { let best = 11; for (const o of S.boats) { if (o === b || o.on === false) continue; const x = o.x - b.x, z = o.z - b.z, d = Math.hypot(x, z); if (d < best) { best = d; const f = Math.sin(b.a), c = Math.cos(b.a); to = cl(Math.atan2(x * c - z * f, x * f + z * c) * 0.55, -0.75, 0.75); } } } h.look += (to - h.look) * ease(5, rdt); },
  // out of time: the paddles hit each other and a big splash comes down on the crew
  soak(b) { const f = Math.sin(b.a), h = Math.cos(b.a); for (const [x, z, n] of [[1, 1.2, 16], [-1, 0, 16], [0.9, -2.2, 12]]) { SP.burst(b.x + h * x + f * (z + 1.5), 0.1, b.z - f * x + h * (z + 1.5), { n, up: 6.2, out: 0.7, dir: [-h * x * 0.75 + f * b.v * 0.7, f * x * 0.75 + h * b.v * 0.7], size: 0.24, life: 1.25, wide: 0.4 }); SP.ring(b.x + h * x + f * z, b.z - f * x + h * z, 0.4, 1.7, 1); } },
  order() { const ft = S.friend && S.me.fin ? friendTime(S.E) : 0, eta = (b) => (b === S.friend && ft ? ft : b.fin ? b.finT : S.time + (L - b.s - SEAT.bow) / Math.max(1, b.v)); S.boats.forEach((b) => { b.eta = eta(b); }); return [...S.boats].sort(S.me.fin ? byTime : (a, b) => a.eta - b.eta); },
  update(E, dt, rdt) {
    const racing = S.phase === 'race' || S.phase === 'done'; if (racing) S.time += dt; S.clock += dt; if (S.phase === 'start') BIG.count(S.t3 += rdt); if (!S.ask) S.sinceAsk += rdt;
    if (S.tag) { const d = E.camera.position.distanceTo(S.friend.g.position), h = Math.max(0.3, d * 0.034); S.tag.scale.set(h * S.tag.userData.k, h, 1); S.tag.visible = !END.on && S.phase === 'race' && !BIG.id && d > 4 && d < 90; }
    if (END.on) { if (S.friend && S.friend.eta !== friendTime(E) && friendTime(E) && S.board) END.rows(S.board()); S.boats.forEach((b) => { b.v = 0; }); (F.menu = S.phase === 'menu', F.big = BIG.id), F.update(dt, S.clock); END.update(rdt); FX.update(dt); SP.update(rdt); TW.update(dt); this.camera(E, rdt); W.update(dt, E.camera); LAND.update(dt, E.camera, S); return; }
    for (const b of S.boats) {
      const u = cl((b.s + SEAT.bow) / L, 0, 1); if (b === S.me) b.c += (S.pc - b.c) * ease(3, dt); else if (b === S.friend && E.friend && E.friend.c != null) b.c = E.friend.c; else b.c = C.RIVALS[b.team === 'friend' ? 'owl' : b.team](u); const net = b === S.friend && E.friend && E.friend.p != null;   // (a friend's boat is where the friend is)
      const want = !racing ? 0 : b.fin ? 1.2 : C.speedOf(b.c); b.v += (want - b.v) * ease(b.fin ? 0.5 : 1.1, dt); if (net && !b.fin) { const p = E.friend.p; if (p !== b.np) { b.np = p; b.nt = 0; } b.nt = Math.min(0.5, b.nt + dt); b.s += b.v * dt; b.s += (p * L - SEAT.bow + b.v * b.nt - b.s) * ease(3, dt); } else b.s += b.v * dt; b.cheer += ((b.fin ? 1 : 0) - b.cheer) * ease(3, dt);
      if (racing && !b.fin && b.s + SEAT.bow >= L) { b.fin = true; b.finT = S.time; }
    }
    const sprint = S.phase === 'race' && S.me.s > C.SPRINT.s0 && !S.ask; for (const b of S.boats) { b.sprint += ((sprint && !b.fin ? 1.5 : 1) - b.sprint) * ease(3, dt); b.power += ((sprint ? 1.35 : 1) - b.power) * ease(3, dt); }
    this.glance(rdt); (F.menu = S.phase === 'menu', F.big = BIG.id, F.ready = S.phase === 'start'), F.update(dt, S.clock); BIG.update(dt, rdt); if (F.big === 'duel' && !BIG.id) F.light(); if (!S.ask) E.slow = BIG.slow; this.splashes(dt); if (S.ask) { S.ask.t += rdt; const beat = Math.sin(S.me.ph * Math.PI * 4); BAR.set(cl(S.ask.t / T_ANS, 0, 1), beat); }
    FA.update(rdt); FX.update(dt); SP.update(rdt); TW.update(dt); this.camera(E, rdt); W.update(dt, E.camera); LAND.update(dt, E.camera, S); const b = S.me; SND.update({ v: b.v, rough: C.rough(b.s), ph: b.ph, c: b.c, streak: S.streak, ask: !!S.ask, slow: E.timeScale ?? 1, sprint: b.sprint, race: S.phase === 'race' }, rdt); SND.crowd(LAND.loud * (S.ask ? 0.5 : 1)); this.hud(E);
  },
  // the water that paddles and bows throw up, only where the lens can see it; his own stroke is heard
  splashes(dt) {
    const cam = _V.copy(THREE_cam()), me = S.me, p0 = Math.floor(S.ph0 ?? 0), p1 = Math.floor(me.ph - 0.02); for (const b of S.boats) { const d = Math.hypot(b.x - cam.x, b.z - cam.z); if (d < 34) SP.boat(b, dt, b === me ? 1 : d < 14 ? 0.8 : 0.5); }
    if (p1 !== p0 && S.ph0 != null && me.v > 1) SND.blade(S.ask ? 0.5 : 1); S.ph0 = p1;
  },
  hud(E) {
    const riding = S.phase === 'race', b = S.me, p = cl((b.s + SEAT.bow) / L, 0, 1); E.hud(E.fmtTime(S.phase === 'done' ? b.finT : S.time), 'PADDLING'); E.progress(p);
    UI.ride(riding ? { place: 1 + S.boats.filter((x) => x !== b && x.s > b.s).length,   /* (while they race: who is ahead now. Only the places at the end go by the time) */
       of: S.boats.length, pts: 0, streak: S.streak, p, others: S.boats.filter((x) => x !== b).map((x) => ({ p: cl((x.s + SEAT.bow) / L, 0, 1), c: `#${x.T.hull.toString(16).padStart(6, '0')}` })), marks: MARKS.map((m) => m / L), kmh: Math.round(b.v * 3.6) } : null); if (riding) { const el = S.ptEl || (S.ptEl = document.querySelector('#tuLine .pt i')), tx = E.fmtTime(Math.floor(S.time * 10) / 10); if (el && el.textContent !== tx) el.textContent = tx; const k = C.PARTS.findIndex(([s0], i) => b.s >= s0 && !(C.PARTS[i + 1] && b.s >= C.PARTS[i + 1][0])); if (k !== S.part && k > 0) { if (b.s - C.PARTS[k][0] > 14) S.part = k; else if (!S.ask && !BIG.id) { S.part = k; UI.part(C.PARTS[k][1]); } } }
    if (riding) E.send({ p, v: E.fmtTime(S.time), c: S.pc });
  },
  camera(E, rdt, snap) {
    const b = S.me, pt = innerWidth < innerHeight, V = (x, y, z) => new THREE.Vector3(x, y, z), f = Math.sin(b.a), h = Math.cos(b.a), P = V(b.x, b.y, b.z), W1 = (x, y, z) => V(b.x + h * x + f * z, y, b.z - f * x + h * z);   // (W1: a place in the boat's metres: x left, z ahead)
    const set = (p, l, k, fov, cut) => { E.cam(p, l, k, fov); if (cut) { E.snapCam(); const c = E.camera; c.fov = pt ? fov : fov * 0.78; c.updateProjectionMatrix(); } E.focusAt = P; E.focus = E.camera.position.distanceTo(P); }, T = window.PDCAM;
    if (T) { set(T[3] ? V(...T[0]) : W1(...T[0]), T[3] ? V(...T[1]) : W1(...T[1]), 60, T[2] || 50, true); return; }   // (tests)
    if (END && END.on) { END.camera((p, l, fov, cut) => set(p, l, 60, fov, cut)); return; }
    if (S.phase === 'menu') { const w = 0.35 * Math.sin(S.clock * 0.25); if (!pt && innerHeight < 520) { set(W1(2.7 + w * 0.5, 2.3, 10.5), W1(2.5, 1.1, 0), 3, 54); return; }   /* (a phone held sideways: his whole boat stands free on the left of the button) */
      set(W1((pt ? -4.6 : -5.4) + w, 1.7, pt ? 11 : 10), W1(pt ? 0.8 : 2.4, 1.3, 1), 3, pt ? 62 : 58); return; }
    const v = BIG && BIG.view, cut = !!(BIG && BIG.cut) || !!snap; if (BIG) BIG.cut = false;
    if (v) { const y = b.y * (v.y ?? 0.6); set(v.w ? V(...v.p) : W1(v.p[0], v.p[1] + y, v.p[2]), v.w ? V(...v.l) : W1(v.l[0], v.l[1] + y, v.l[2]), 40, v.fov, cut); return; }
    // behind him, low over the water; while he does not read it comes a little closer and sways with the boat, faster = wider
    const y = b.y * 0.6, k = S.close = (S.close || 0) + ((S.ask ? 0 : 1) - (S.close || 0)) * ease(2.5, rdt), sway = 0.5 * b.roll * k, wide = cl((b.v - 6) / 5, 0, 1) * 5 * k + (S.boost = Math.max(0, (S.boost || 0) - rdt * 1.3)) * 4;
    set(pt ? W1(sway, 2.75 - 0.35 * k + y, -6.6 + 0.35 * k) : W1(sway, 2.5 - 0.35 * k + y, -6.9 + 0.5 * k), pt ? W1(0, 0.95 + y, 3) : W1(0, 1.15 + y, 3), 14, (pt ? 72 : 66) + wide, cut);
  },
};

const CSS = `
body.pd2 #startSub { display: none; }
body.pd2 .missed { scrollbar-width: thin; scrollbar-color: rgba(255, 255, 255, .35) transparent; }
body.pd2 #tuLine .bar em { background-image: url(/sports/snow/ui/pd2/head-foxino.webp); background-size: 112%; }
`;
