// TENNIS 2 · centre court final (Coder 3, 23 Dec 2026; Michal: "Redo all the games in foxino sports in this style"). The rules, the taps, the points, the times and the messages between two
// phones are those of tennis.js (it stays for ?tennis=old and for the class: ?cls=1, ?remote=1); new are the court of Foxino's size, the light, the cards, the gates over the net, the players'
// moves, the lens and the moments between the questions: serve, long rally, dive, smash, match point.
import * as THREE from '/penalty/lib/three.module.min.js';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeStage } from '../toy/toystage.js?v=2';
import { firstPaint } from '../firstpaint.js?v=1';
import { makeScreens, toyPage } from '../toy/toyui.js?v=2';
import { toyWorld } from '../toy/toykit.js?v=4';
import { makeToyFx } from '../toy/toyfx.js?v=5';
import { makeFastAsk } from '../toy/toyask.js?v=3';
import { makePodium } from '../toy/toypodium.js?v=3';
import { nameHTML, nameReady } from '../toy/toyname.js?v=1';
import { mountQuality } from '../quality-ui.js?v=5';
import { QL } from '../perf.js?v=4';
import { MP } from '../mp.js?v=3';
import { WayPeer } from '/shared/future/waypeer.js?v=2';   // (24 Dec 2026: as PeerJS, but through every network: two homes, Wi-Fi and mobile data)
import { sfx, unlock, isMuted, setMuted } from '/penalty/sound.js';
import { makeStadium } from '../toy/toystad.js?v=1';
import { makeCourt, C } from './tennis2world.js?v=5';
import { makeFox, makeRobot, useRacket } from './tennis2fig.js?v=9';
import { course, timeLeft } from './tennis2move.js?v=1';

const $ = (id) => document.getElementById(id), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt)), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, rand = (a, b) => a + Math.random() * (b - a);
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const QS = new URLSearchParams(location.search), LIST = QS.get('list') === '1', BOT = QS.get('bot'), upright = () => innerHeight > innerWidth;

// ---------- the page
let gamesToWin = store.get('tennis-len', 2);
const PG = toyPage({ name: 'TENNIS', sub: 'Tap the right word and hit the ball!', seg: { label: 'Games', values: [1, 2, 3], on: gamesToWin, pick: (v) => { gamesToWin = +v; store.set('tennis-len', gamesToWin); sfx.click(); } }, sides: [['friendBtn', 'PLAY A FRIEND']] });
document.body.insertAdjacentHTML('beforeend', `<section id="friend" class="screen hidden" aria-label="Play a friend"><div class="panel tu-form"><h2>Play a friend</h2><label>Your name<input id="fName" maxlength="12" placeholder="Your name" autocomplete="off"></label>
<div id="fHome"><button id="fCreate" class="bigbtn" type="button">CREATE A GAME</button><p>or join your friend's game</p><div class="row"><input id="fCode" inputmode="numeric" maxlength="7" placeholder="123 456" autocomplete="off"><button id="fJoin" class="tu-side" type="button">JOIN</button></div><p class="hint">Scan your friend's QR code with your phone's camera, or type the code from their screen.</p></div>
<div id="fHost" hidden><p>Your friend scans this</p><div class="qr" id="fQr"></div><p>or types this code</p><div class="code" id="fCodeBig"></div><p class="wait" id="fWait">Waiting for your friend…</p></div><p class="err" id="fErr"></p><button id="fBack" class="tu-side" type="button">BACK</button></div></section>
<div id="ballRing" aria-hidden="true"><svg viewBox="0 0 58 58"><circle class="bg" cx="29" cy="29" r="24"/><circle class="fg" cx="29" cy="29" r="24"/><circle class="ba" cx="29" cy="29" r="9"/></svg></div><div id="hushVig"></div>`);
{ const st = document.createElement('style'); st.textContent = `
#ballRing { position: fixed; left: 0; top: 0; width: 60px; height: 60px; margin: -30px 0 0 -30px; z-index: 1; pointer-events: none; opacity: 0; transition: opacity .15s; } #ballRing circle { fill: none; stroke-width: 6; stroke-linecap: round; } #ballRing .bg { stroke: #14102e; stroke-width: 10; } #ballRing .fg { stroke: #ffc928; stroke-dasharray: 150.8; transform: rotate(-90deg); transform-origin: 50% 50%; } #ballRing.low .fg { stroke: #ff5a4a; } #ballRing .ba { fill: #cdea35; stroke: #14102e; stroke-width: 3; opacity: 0; transition: opacity .15s; } #ballRing.by .ba { opacity: 1; } #ballRing.try { opacity: 1 !important; }
#hushVig { position: fixed; inset: 0; z-index: 1; pointer-events: none; opacity: 0; transition: opacity .5s; background: radial-gradient(ellipse at 50% 46%, rgba(12, 8, 44, 0) 34%, rgba(12, 8, 44, .82) 100%); } #hushVig.on { opacity: 1; }
#friend { justify-content: center; background: rgba(16, 12, 40, .5); } #friend .panel, #fHome, #fHost { grid-template-columns: minmax(0, 1fr); } #friend input { width: 100%; box-sizing: border-box; } #friend .panel { --cut: 26px; position: relative; isolation: isolate; padding: 22px 20px 20px; border-radius: 0; background: none; color: #fff; box-shadow: none; display: grid; gap: 12px; } #friend .panel::before, #friend .panel::after { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(180deg, var(--f0), var(--f1) 34%, var(--f2)); clip-path: polygon(0 0, calc(100% - var(--cut)) 0, 100% var(--cut), 100% 100%, var(--cut) 100%, 0 calc(100% - var(--cut))); } #friend .panel::before { inset: -4px; z-index: -2; background: linear-gradient(135deg, var(--gold), var(--hot) 52%, var(--g2)); }
#friend h2 { margin: 0; color: #fff; font-size: 30px; transform: skewX(-6deg); } #friend label { display: grid; gap: 5px; text-align: left; font: 400 16px/1 'Lilita One', Nunito, sans-serif; color: var(--t-pale); } #friend input { min-width: 0; border: 0; border-radius: 6px; padding: 12px 13px; font: 900 20px/1 Nunito, sans-serif; color: var(--t-ink); background: #fff3da; box-shadow: inset 0 3px 0 #e4cb98, 0 0 0 3px var(--t-ink); outline: none; -webkit-user-select: text; user-select: text; } #friend input:focus { box-shadow: inset 0 3px 0 #e4cb98, 0 0 0 3px var(--gold); }
#fHome, #fHost { display: grid; gap: 12px; } #fHome[hidden], #fHost[hidden] { display: none; } #friend p { margin: 0; font: 800 15px/1.3 Nunito, sans-serif; color: var(--t-pale); } #friend .bigbtn { height: 58px; font-size: 25px; margin: 0 5px; } #friend .row { display: flex; gap: 14px; } #friend .row input { flex: 1.5; font: 400 25px/1 'Lilita One', Nunito, sans-serif; letter-spacing: .1em; text-align: center; } #friend .hint { font-size: 13px; } #friend .qr { width: min(210px, 54vw); aspect-ratio: 1; margin: 0 auto; background: #fff; box-shadow: 0 0 0 4px var(--t-ink); } #friend .qr svg { width: 100%; height: 100%; display: block; } #friend .code { font: 400 46px/1 'Lilita One', Nunito, sans-serif; letter-spacing: .08em; color: var(--gold); } #friend .err { min-height: 1.2em; color: #ff9a8a; } #friend .tu-side { width: calc(100% - 10px); margin: 0 5px; }
body.list #againBtn, body.list #menuBtn { display: none; } body.ta-open #tuSpeed { opacity: 0; }
@media (max-height: 520px) { #friend .panel { width: min(620px, 100%); gap: 8px; padding: 12px 22px; } #friend .hint { display: none; } #fHost { grid-template-columns: 1fr 1fr; align-items: center; } #friend .qr { width: 130px; grid-row: 1 / 4; } }`; document.head.appendChild(st); }
if (LIST) document.body.classList.add('list'); await PG.ready;
const bar = (p, t) => { const f = $('loadFill'), x = $('loadText'); if (f) f.style.width = `${p}%`; if (x && t) x.textContent = t; };

// ---------- the stage, the light, the kit
const E = makeStage({ shadow: 14, far: 300 }), low = E.low, WD = toyWorld(E, 'stadium', { fog: [60, 240], ahead: V(0, 0, -1) }), FX = makeToyFx(E, { low }), UI = makeScreens(E, { game: 'tennis' }), FA = makeFastAsk(E, { total: 99, burst: 'tennis' });
E.focusAt.set(0, 0, 1); const SND = makeStadium(), crowd = (k) => SND.crowd(k);
addEventListener('pointerdown', () => { unlock(); SND.start(); }, { capture: true });
const PACKS = window.FSQ ? FSQ.packs() : []; let packIds = (store.get('tennis-packs', []) || []).filter((id) => PACKS.some((p) => p.id === id)); if (!packIds.length && PACKS.length) packIds = [(PACKS.find((p) => p.level === 'A1') || PACKS[0]).id];

// waits run on the frames (a slow phone never races, a test can step through): after(seconds, what). GEN: a new match forgets the old one's waits
let RT = 0, GEN = 0; const LATER = []; const after = (s, fn) => { LATER.push({ t: RT + s, fn, g: GEN }); }; const forget = () => { GEN++; LATER.length = 0; };
function later() { for (let i = 0; i < LATER.length; i++) { const w = LATER[i]; if (w.g !== GEN) { LATER.splice(i--, 1); continue; } if (RT >= w.t) { LATER.splice(i--, 1); w.fn(); i = -1; } } }

const GL = new GLTFLoader(); GL.setMeshoptDecoder(MeshoptDecoder);
// the score: the plate on the screen and the big board behind Rob
const scoreBoard = (d) => { UI.score(d); if (d) CT.board({ me: COURT.names.a, him: COURT.names.b, a: d.a, b: d.b, na: d.na, nb: d.nb }); };

// ---------- the players
const P = { a: null, b: null }, side = (w) => (w === 'a' ? 1 : -1), other = (w) => (w === 'a' ? 'b' : 'a'), BODY = {};   // (a = you, near, looking toward -z; b = the far one)
async function setOpponent(kind) { if (kind === 'fox' && !BODY.friend) BODY.friend = await makeFox({ E, low, kit: 'orange', far: true }); if (kind === 'rob' && !BODY.rob) BODY.rob = await makeRobot({ E, low, gltf: GL }); for (const k of ['rob', 'friend']) if (BODY[k]) BODY[k].root.visible = BODY[k].racket.visible = false; const f = kind === 'fox' ? BODY.friend : BODY.rob; f.root.visible = true; P.b.f = f; P.b.kind = kind; f.root.rotation.y = 0; }
const mk = (w) => ({ w, f: null, x: 0, z: side(w) * C.BASE, tx: 0, tz: side(w) * C.BASE, vx: 0, vz: 0, mood: '', stroke: 'fore', yaw: 0, hold: false });
// the world place of the strings at the hit, for a player standing at (0, 0) and looking over the net
const reach = (w, n) => { const p = P[w].f.hit(n).p, s = side(w), y = P[w].yaw, x = p.x * Math.cos(y) + p.z * Math.sin(y), z = -p.x * Math.sin(y) + p.z * Math.cos(y); return V(-x * s, p.y, -z * s); };
// how they run, turn, hop and swing: tennis2move.js (Blender E). Here: where each one goes, what he does while nothing is played, where he looks
function movePlayers(dt) {
  const to = B.mode === 'fly' ? B.to : null, left = to ? timeLeft(B) : 9, ready = !!(to && B.pending && !B.missed), toss = B.mode === 'toss' && P[B.holder].f ? P[B.holder].f.hit('serve').t - P[B.holder].f.t : 9;
  for (const w of ['a', 'b']) {
    const p = P[w], f = p.f; if (!f || POD.on) continue;   // (on the podium the podium moves them)
    f.slow = E.timeScale; f.look = B.mode === 'dead' || p.mood ? null : ball; if (to === w) f.to = B.hit; f.hold = p.mood ? 0 : 1;
    if (p.free) { f.update(dt); continue; }   // (a moment places him itself)
    const mine = to === w, his = B.from === w && to === other(w); if (his && p.arc !== B.arcs) { p.arc = B.arcs; p.rest = 0.3; } if (his && p.rest > 0 && (p.rest -= dt) <= 0) { p.tx = p.x * 0.4; p.tz = side(w) * C.BASE; }   // (after his stroke he goes back to the middle)
    course(p, dt, mine && ready ? left : null, mine ? 3.8 : B.mode === 'hold' ? 5 : 2.6); const s = side(w), sp = Math.hypot(p.vx, p.vz);
    f.root.position.set(p.x, 0, p.z); const a0 = w === 'a' ? Math.PI : 0; f.root.rotation.y = a0 + damp(f.root.rotation.y - a0, p.yaw, 12, dt); const c = Math.cos(f.root.rotation.y), n = Math.sin(f.root.rotation.y); f.go(p.vx * c - p.vz * n, p.vx * n + p.vz * c, (p.ax || 0) * c - (p.az || 0) * n, (p.ax || 0) * n + (p.az || 0) * c);
    if (!f.busy && ((to === other(w) && ready && left < 0.2) || (B.holder !== w && toss > 0 && toss < 0.2)) && p.hopped !== B.arcs) { p.hopped = B.arcs; f.hop(); }   // (the other one hits now: the small hop, then he can go to either side)
    const st = p.stroke === 'back' ? 'back' : 'fore', get = mine && !B.missed && p.stroke !== 'smash'; f.loop(p.mood || (get ? ((p.aim ?? 0) > 0.7 ? 'load_' : 'wait_') + st : p.idle === 'bounce' && sp > 0.4 ? 'ready' : p.idle || 'ready')); f.arms = get ? 0.7 : 0;
    if (sp > 3.4 && w === 'a' && (p.step = (p.step || 0) + dt) > 0.23) { p.step = 0; FX.dust(tmp.set(p.x, 0.05, p.z), 0.35, [0xdfeeff, 0xbcd8ff]); if (Math.random() < 0.6) SND.squeak(); }
    f.update(dt); CT.blobs.set(w === 'a' ? 0 : 1, p.x, 0.03, p.z, 0.5);
  }
}
const tmp = V(), tm2 = V();

// ---------- the ball. A flight is a list of arcs { a, b, h, cx, d }: from a to b in d seconds, h metres over the straight line in the middle, cx sideways (it curls through the gate).
// (Michal, 25 Nov) the answer time IS the ball's flight: while his question is up it comes in slow motion, worked out every frame from the way still to go and the time still left
const B = { arcs: [], i: 0, u: 0, mode: 'hold', to: null, from: 'a', holder: 'a', pending: null, queued: null, scale: 1, rate: 1, hit: null, missed: false, km: 0 }, ASKT = { on: false, w: null, end: 0, secs: 1 };
const ballM = (() => { const g = new THREE.SphereGeometry(C.BALL, low ? 16 : 22, low ? 10 : 14), m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xdcf23a, emissive: 0x7c9a10, emissiveIntensity: 0.55 })); m.castShadow = true; const seam = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 40 }, (_, i) => { const t = i / 40 * Math.PI * 2, a = 0.44, p = V(a * Math.sin(t) + (1 - a) * Math.sin(3 * t) * 0.35, a * Math.cos(t) - (1 - a) * Math.cos(3 * t) * 0.35, 0.72 * Math.sin(2 * t)); return p.normalize().multiplyScalar(C.BALL * 0.985); }), true), low ? 40 : 64, 0.0075, 5, true), new THREE.MeshBasicMaterial({ color: 0xffffff })); seam.userData.noCast = true; const G = new THREE.Group(); G.add(m, seam); E.scene.add(G); return G; })();
const ball = ballM.position, arcPos = (A, u, o) => { const q = 4 * u * (1 - u); return o.set(lerp(A.a.x, A.b.x, u) + (A.cx || 0) * q, lerp(A.a.y, A.b.y, u) + A.h * q, lerp(A.a.z, A.b.z, u)); };
let CT = null; const LAND = [-2.35, 0, 2.35];
function launch(arcs, to, from) { B.arcs = arcs; B.i = 0; B.u = 0; B.mode = 'fly'; B.to = to; B.from = from || B.from; B.pending = null; B.missed = false; B.waitT = 0; }
function arcOver(a, b, d, yNet, xNet = null) { const un = cl(Math.abs(a.z) / (Math.abs(a.z) + Math.abs(b.z)), 0.08, 0.92), q = 4 * un * (1 - un), A = { a, b, d, h: Math.max(0, (yNet - lerp(a.y, b.y, un)) / q), cx: 0 }; if (xNet != null) A.cx = cl((xNet - lerp(a.x, b.x, un)) / q, -2.2, 2.2); return A; }
// which stroke the receiver plays, and where he has to stand for it
function receive(to, H, stroke) { const p = P[to], s = side(to); if (!stroke) stroke = (H.x - p.x) * s >= -0.12 ? 'fore' : 'back'; p.stroke = stroke; const r = reach(to, stroke); H.y = r.y; p.tx = H.x - r.x; p.tz = H.z - r.z; p.aim = null; }
// a shot from the strings at A to the other side: bounce, then up to where the other one meets it
function shotTo(w, A, k, o = {}) {
  const s = side(w), to = other(w), tx = cl((k >= 0 ? LAND[k] : rand(-2.4, 2.4)) + rand(-0.25, 0.25), -C.SW + 0.35, C.SW - 0.35), bz = -s * (o.serve ? rand(3.3, 4.3) : rand(5.0, 7.0)), D = V(tx, C.BALL, bz), hx = cl(tx * 1.22 + rand(-0.3, 0.3), -3.5, 3.5), H = V(hx, 1, -s * (C.BASE - 0.6)), hole = w === 'a' && k >= 0 && o.gate !== false ? CT.gates.goal(k) : null, yN = hole ? hole.y : rand(1.05, 1.35);
  receive(to, H); launch([arcOver(A, D, (o.serve ? 0.62 : 0.84) / B.rate, yN, hole ? hole.x : null), { a: D, b: H, h: 0.5, d: 0.44 / B.rate }], to, w); B.hit = H;
  if (B.queued && B.queued.w === to) { const q = B.queued; B.queued = null; if (q.k < 0) B.missed = true; else B.pending = q; }   // (the other one's answer came in before this shot)
}
// the strings meet the ball
function doHit(w, k, ok, o = {}) {
  const p = P[w], A = o.at || B.hit || V(p.x, 1, p.z); p.aim = null;
  if (!ok) { if (o.serve) { launch([{ a: A.clone(), b: V(p.x + 0.1 * side(w), p.f.head(tmp).y + 0.22, p.z - 0.05), h: 0.1, d: 0.28 }, { a: V(p.x, p.f.head(tmp).y + 0.22, p.z), b: V(p.x + 0.7, C.BALL, p.z - 0.9), h: 0.5, d: 0.5 }, { a: V(p.x + 0.7, C.BALL, p.z - 0.9), b: V(p.x + 1.4, C.BALL, p.z - 1.6), h: 0.25, d: 0.4 }], null, w); B.bonk = 1; } else launch([{ a: A.clone(), b: V(A.x * 1.12, C.BALL, side(w) * 11.2), h: 0.35, d: 0.42 }, { a: V(A.x * 1.12, C.BALL, side(w) * 11.2), b: V(A.x * 1.16, 0.7, side(w) * 12), h: 0.2, d: 0.16 }, { a: V(A.x * 1.16, 0.7, side(w) * 12), b: V(A.x * 1.12, C.BALL, side(w) * 11.2), h: 0.1, d: 0.4 }], null, w); return; }
  const hard = o.serve || o.smash || B.rate > 1.2 || (w === 'a' && E.combo >= 4); SND.pock(hard ? 1.25 : 0.85, o.serve || o.smash); FX.hit(A, hard ? 0.62 : 0.42); squash = 1; if (w === 'a') { E.shake(hard ? 0.4 : 0.22); vib(18); } B.km = o.km || Math.round((o.serve ? 118 : 84) + 9 * Math.min(6, E.combo) + rand(-6, 9)); CT.mood(cl(0.14 + 0.09 * ((B.n = (B.n || 0) + 1)), 0, 0.7));
  if (o.custom) o.custom(A); else shotTo(w, A.clone(), k, o); if (COURT.onHit) COURT.onHit(w, k, !!o.serve);
}
let squash = 0;
function moveBall(dt) {
  const p = P[B.holder];
  if (B.mode === 'hold') {   // before the serve: he bounces it with his left hand
    if (!p || !p.f) return; p.idle = 'bounce'; const f = p.f; if (f.kind === 'fox') { const t = (f.bt % 1 + 1) % 1; if (f.base === 'bounce' && !f.name && f.ball(tmp)) ball.copy(tmp); else { f.hand(tmp); ball.set(tmp.x, Math.max(C.BALL, tmp.y - 0.08), tmp.z - side(B.holder) * 0.1); } if (f.base === 'bounce' && t > 0.46 && B.lastT <= 0.46) SND.bounce(0.55); B.lastT = t; CT.trail(ball, 0); return; }   // (he bounces it: Blender E's move has the ball in it)
    const h = f.hand(tmp), t = ((f.base === 'bounce' ? f.bt : RT) % 1 + 1) % 1, y = f.kind === 'fox' ? Math.abs(Math.cos(t * Math.PI)) : 1; ball.set(h.x, f.kind === 'fox' ? lerp(C.BALL, Math.max(0.3, h.y - 0.1), 1 - (1 - y) * (1 - y) * 0.98) : h.y + 0.13, h.z - side(B.holder) * 0.12); if (f.kind === 'fox' && t > 0.46 && B.lastT <= 0.46) { SND.bounce(0.55); } B.lastT = t; CT.trail(ball, 0);
  } else if (B.mode === 'toss') {   // the clip leads: the ball leaves the left hand, and is where the strings will be at the hit
    const f = p.f, H = f.hit('serve'), s = side(B.holder), r = reach(B.holder, 'serve'), at = tm2.set(p.x + r.x, r.y, p.z + r.z), t0 = f.kind === 'fox' ? 0.5 : 0.55; if (f.kind === 'fox' && f.ball(tmp)) { ball.copy(tmp); B.t0 = null; } else if (f.t < t0 || !f.name || !B.t0) { f.hand(tmp); B.t0 = V(tmp.x, tmp.y + 0.12, tmp.z - s * 0.05); ball.copy(B.t0); } else { const u = cl((f.t - t0) / (H.t - t0), 0, 1); ball.lerpVectors(B.t0, at, u); ball.y += 4 * 0.95 * u * (1 - u); }
    if (f.t >= H.t && f.name) { f.t = H.t; f.update(0); }
    if (f.t >= H.t || (!f.name && B.tossed)) { const q = B.tossq; B.mode = 'fly'; if (q.k < 0) { B.arcs = []; B.mode = 'dead'; } else doHit(B.holder, q.k, q.ok, { serve: true, at: at.clone(), km: q.km }); }
    B.tossed = !!f.name; CT.trail(ball, 0);
  } else if (B.mode === 'fly') {
    const A = B.arcs[B.i]; if (!A) { B.mode = 'dead'; return; } const lastA = B.i === B.arcs.length - 1, R = B.to ? P[B.to] : null, waiting = B.to && !B.pending && !B.missed, mine = waiting && ASKT.on && ASKT.w === B.to; let sc = 1;
    if (mine) { let rb = A.d * (1 - B.u); for (let j = B.i + 1; j < B.arcs.length; j++) rb += B.arcs[j].d; sc = cl(rb / Math.max(0.05, ASKT.end - RT), 0.02, 1); R.aim = cl(1 - (ASKT.end - RT) / ASKT.secs, 0, 1) ** 0.7; }
    else if (waiting && (B.i > 0 || B.u > 0.5)) sc = 0.12;   // (the question is on its way from the other phone)
    if (B.to && B.pending) sc = 1.3; B.scale = damp(B.scale, sc, waiting ? 5 : 9, dt);
    // the swing: he starts it so that the strings are there when the ball is; if the ball is first it waits the last few hundredths
    if (R && B.pending && B.pending.k >= 0 && !B.swung) { const f = R.f, st = B.pending.ok ? R.stroke : 'miss', H = f.hit(st).t, left = timeLeft(B); if (left <= H + dt) { B.swung = st; R.aim = null; B.whoosh = true; const go = Math.max(left, B.pending.ok ? 0.1 : 0.3); f.play(st, { at: Math.max(0, H - go), soft: cl(go * (B.pending.ok ? 0.8 : 1), 0.1, 0.32) }); } }
    if (R && B.whoosh && B.swung === R.f.name) { const f = R.f, H = f.hit(B.swung).t, left = timeLeft(B); f.speed = f.t < H ? cl((H - f.t) / Math.max(left, 0.03), 0.5, 1.7) : 1; if (H - f.t < 0.16) { B.whoosh = false; SND.swing(B.to === 'a' ? 0.9 : 0.4); } } else if (R && !B.swung) B.whoosh = false;   // (racket and ball stay in step up to the hit)
    if (R && B.missed && lastA && !B.swung && B.u > 0.5) { B.swung = true; R.aim = null; const far = Math.abs(B.hit.x - R.x); if (B.to === 'b' && !B.late) R.f.play((B.hit.x - R.x) * -1 > 0 ? 'reach_R' : 'reach_L'); else R.f.play('late'); void far; }
    B.u += dt * B.scale / A.d; const f2 = R && R.f, ready = !B.swung || !f2.name || f2.t >= f2.hit(B.pending && B.pending.ok ? R.stroke : 'miss').t - 0.004;
    if (B.u >= 1 && lastA && ready && B.pending && B.pending.ok && f2 && f2.name === R.stroke && !waiting) { f2.t = f2.hit(R.stroke).t; f2.speed = 1; f2.update(0); }   // (in the picture of the hit the strings are exactly there)
    if (B.u >= 1 && lastA && B.to && !B.missed && (waiting ? (mine || (B.waitT = (B.waitT || 0) + dt) < 3) : !ready)) B.u = 1;
    else if (B.u >= 1) {
      const end = A.b.clone(); B.i++; B.u = 0; if (end.y < 0.2) { SND.bounce(0.9); CT.mark(end.x, end.z); FX.dust(tmp.set(end.x, 0.05, end.z), 0.42, [0xe8f3ff, 0xc4ddff, 0xffffff]); squash = 0.7; } if (B.bonk && B.i === 1) { B.bonk = 0; SND.bonk(); FX.hit(end, 0.5); }
      if (B.i >= B.arcs.length) { const q = B.pending; B.swung = false; if (B.to && q) { doHit(B.to, q.k, q.ok, q.o || {}); return; }
        if (B.to && B.missed) { const s = side(B.to), X = V(end.x * 1.12, C.BALL, s * 11.3); launch([{ a: end, b: X, h: 0.45, d: 0.5 }, { a: X, b: V(X.x * 1.02, 0.8, s * 12), h: 0.2, d: 0.16 }, { a: V(X.x * 1.02, 0.8, s * 12), b: X.clone(), h: 0.1, d: 0.45 }], null); return; } B.mode = 'dead'; if (B.onEnd) { const g = B.onEnd; B.onEnd = null; g(); } return; }
    }
    arcPos(B.arcs[B.i] || A, B.i < B.arcs.length ? B.u : 1, ball); if (CT.gates.armed >= 0 && B.from === 'a' && B.i === 0 && B.to !== 'a' && ball.z < 0.15) { const g = CT.gates.pop(); if (g) { sfx.pop(true); FX.reward(tmp.copy(g), 1.1); FX.splash(tmp.copy(g).setY(g.y - 0.2), 0.7, [0xffffff, 0xfff0b8, 0xffd23c]); } } if (B.tape && B.i === 0 && B.u > 0.5) { B.tape = 0; CT.tape(ball.x, 1); SND.net(1); } ballM.rotation.x += dt * 16 * B.scale * side(B.from) * -1; CT.trail(ball, B.scale > 0.6 ? cl(0.4 + 0.5 * (B.rate - 0.6), 0.4, 1.1) : 0);
  } else { ball.y = Math.max(C.BALL, ball.y - dt * 3); CT.trail(ball, 0); }
  squash = Math.max(0, squash - dt * 7); ballM.scale.set(1 + 0.28 * squash, 1 - 0.3 * squash, 1 + 0.28 * squash); CT.blobs.set(2, ball.x, 0.028, ball.z, cl(0.3 - ball.y * 0.04, 0.12, 0.3));
}
const vib = (p) => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) {} }, RING = $('ballRing'), RFG = RING.querySelector('.fg'), HV = $('hushVig');
// the ball's clock: a ring round the ball that empties. While the ball is hidden behind Foxino it stands beside him, with a small ball in it (Michal's picture: an empty ring on the back of his head)
const RG = { side: 0, dx: 0, on: false };
function beside(x, y, rdt) {
  const f = P.a.f; f.head(tmp); const deep = E.camera.position.distanceTo(ball) > E.camera.position.distanceTo(tmp) - 0.1; tmp.project(E.camera); const hx = (tmp.x * 0.5 + 0.5) * innerWidth, hy = (-tmp.y * 0.5 + 0.5) * innerHeight; f.root.getWorldPosition(tmp).project(E.camera); const fy = (-tmp.y * 0.5 + 0.5) * innerHeight, m = (fy - hy) / 1.18, up = y - (hy - 0.52 * m), hw = up < 0 || y > fy ? 0 : y < hy + 0.34 * m ? 0.4 * m : 0.27 * m;   /* (m = pixels for one metre at his place; hw = half of what he covers at the ball's height: ears and head, below it the body) */
  let to = 0; if (deep && hw && Math.abs(x - hx) < hw + 6) { if (!RG.side) RG.side = Math.abs(x - hx) > 8 ? Math.sign(x - hx) : P.a.stroke === 'back' ? 1 : -1; if (hx + RG.side * (hw + 34) < 34 || hx + RG.side * (hw + 34) > innerWidth - 34) RG.side *= -1; to = hx + RG.side * (hw + 34) - x; } else RG.side = 0;
  RG.dx = RG.on ? damp(RG.dx, to, 14, rdt) : to; RING.classList.toggle('by', !!to); return x + RG.dx;
}
function ring(rdt = 0.016) { let on = ASKT.on && B.mode === 'fly' && B.to === ASKT.w && !B.pending && !B.missed && ASKT.w === 'a'; if (on) { const left = cl((ASKT.end - RT) / ASKT.secs, 0, 1); tmp.copy(ball).project(E.camera); const y = (-tmp.y * 0.5 + 0.5) * innerHeight, x = beside((tmp.x * 0.5 + 0.5) * innerWidth, y, rdt); on = !CT.gates.over(x, y, 31);   /* (the ball's clock never lies on a word) */ RING.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; RFG.setAttribute('stroke-dashoffset', (150.8 * (1 - left)).toFixed(1)); RING.classList.toggle('low', left < 0.3); } RG.on = on; RING.style.opacity = on ? '1' : '0'; }

// ---------- the lens. Every view gives [place, look-at, opening upright, opening sideways]; view(name) cuts to it
const VIEW = { n: 'menu', t: 0, x: 0 }, LOOKSBACK = { menu: 1, serve: 1, smash: 1, win: 1, pod: 1 };
// the sun stands so that it lights what the lens looks at, as in a film: behind your left shoulder when you look at Rob and the far stand, half left behind him when you look at Foxino's face. A cut hides the change
const SUN = { front: V(-0.62, 0.6, 0.5).normalize(), back: V(-0.78, 0.5, -0.38).normalize() };
function view(n, o = {}) { if (VIEW.n === n && !o.force) return; VIEW.n = n; VIEW.t = 0; VIEW.o = o; if (o.cut !== false) E.snapCam(); const bk = !!LOOKSBACK[n] || !!o.near; CT.near(bk); E.sunDir.copy(bk ? SUN.back : SUN.front); CT.roof(n !== 'serve'); }
// a wide screen: how far down and how wide open the lens looks so that the top of Rob comes to T and Foxino's feet to F (parts of the height), for a lens h metres high and d metres behind him
const camX = (q = 0) => (upright() ? VIEW.x * lerp(0.84, 0.8, q) - 0.18 : VIEW.x * 0.62 - (VIEW.off ?? 0.8));   // (where the lens stands for his place VIEW.x; on a wide screen always a little to the middle's side of him, so that he hides neither Rob nor the ball)
// the band of the bubbles, in pixels: from the foot of the question (measured when it opens: it may have three lines) down to the top of Rob's head. The lens keeps Rob below it, also between two
// questions, so that the picture does not tip up and down with every shot
const short = () => innerHeight <= 520 && !upright(), band = () => { const H = innerHeight, up = upright(), sh = short(), top = (VIEW.qb ? VIEW.qb * H : up ? 123 : sh ? 60 : H * 0.18) + (up ? 10 : sh ? 7 : 14), h = up ? cl(H * 0.235, 140, 240) : sh ? cl(H * 0.27, 90, 130) : cl(H * 0.235, 140, 260); return { top, bottom: top + h }; }, robT = () => (band().bottom + (short() ? 4 : 10)) / innerHeight;
function fitLens(h, d, T, F) { const a1 = Math.atan((h - 1.95) / (d + 18)), a2 = Math.atan(h / d); let lo = -0.4, hi = 0.7; for (let i = 0; i < 30; i++) { const p = (lo + hi) / 2, r = (Math.tan(a2 - p) - Math.tan(a1 - p)) * (T - 0.5) - Math.tan(a1 - p) * (F - T); if (r > 0) hi = p; else lo = p; } const p = (lo + hi) / 2, f = (F - T) / (Math.tan(a2 - p) - Math.tan(a1 - p)); return [p, 2 * Math.atan(0.5 / f) * 57.2958]; }
const _p = V(), _l = V();
function lens(rdt) {
  if (POD.on) return; VIEW.t += rdt; const p = P.a, up = upright(), t = VIEW.t, o = VIEW.o || {}; let f = up ? 44 : 26, k = 30;
  if (VIEW.n === 'play') {   // behind him: he stands above the cards, Rob and the gates in the middle of the picture; without a question the lens comes a little closer
    const q = VIEW.q = damp(VIEW.q ?? 0, ASKT.on || FA.open ? 0 : 1, 3, rdt), hx = cl((p.x + p.tx) / 2, -3.4, 3.4); VIEW.x = VIEW.fresh === false ? damp(VIEW.x, hx, 5.5, rdt) : hx; { const to = hx > 0.35 ? 0.8 : hx < -0.35 ? -0.8 : Math.sign(VIEW.off || 1) * 0.8; VIEW.off = VIEW.fresh === false ? damp(VIEW.off ?? to, to, 4, rdt) : to; } VIEW.T = VIEW.fresh === false ? damp(VIEW.T ?? robT(), robT(), 4, rdt) : robT(); VIEW.fresh = false; k = 60; const T = VIEW.T - 0.05 * q;
    if (up) {   // (while he reads Rob and he himself are in the picture, wherever he had to run: the lens turns and opens just so far)
      const keep = lerp(9, 0.66, q), cx = cl(camX(q), p.x - keep, p.x + keep),   /* (in a rally he may run as he likes, he stays in the picture) */ cz = 15.0 - 0.4 * q, as = innerWidth / innerHeight, b = P.b, h = 2.35 - 0.1 * q, A = [Math.atan((b.x - 0.7 - cx) / (cz - b.z)), Math.atan((b.x + 0.7 - cx) / (cz - b.z)), Math.atan((VIEW.x - (p.stroke === 'back' ? 0.8 : 0.5) - cx) / (cz - C.BASE)), Math.atan((VIEW.x + (p.stroke === 'back' ? 0.5 : 0.8) - cx) / (cz - C.BASE))], lo = Math.min(...A), hi = Math.max(...A), need = 2 * Math.atan(Math.tan((hi - lo) / 2 + 0.006) / as) * 57.3;
      f = lerp(cl(Math.max(need, fitLens(h, cz - C.BASE, T, 0.945)[1]), 38, 55), 40, q); const pt = Math.atan((h - 1.95) / (cz + 9)) - Math.atan((T - 0.5) * 2 * Math.tan(f / 114.5916)); _p.set(cx, h, cz); _l.set(lerp(cx + Math.tan((lo + hi) / 2) * (cz + 2), cx, q), h - Math.tan(pt) * (cz + 2), -2); } else { const h = 1.9, d = 8.2, [pt, fv] = fitLens(h, d, T, short() ? 0.95 : 0.93), cx = camX(q); _p.set(cx, h, C.BASE + d); _l.set(cx + (VIEW.off || 0.8) * 0.44, h - Math.tan(pt) * 20, C.BASE + d - 20); f = fv; }
  } else if (VIEW.n === 'serve') { const s = p.x >= 0 ? -1 : 1; _p.set(p.x + s * (1.9 - t * 0.25), 0.42, p.z - (up ? 3.1 : 2.7)); _l.set(p.x + s * 0.05, (up ? 1.55 : 1.22) + 0.25 * sm(t / 1), p.z); f = up ? 56 : 54; }
  else if (VIEW.n === 'smash') { _p.set(p.tx * 0.35 + 1.1, 1.05, 0); _l.set(p.x, 1.2, p.z); tmp.set(ball.x, ball.y, Math.max(ball.z, p.z - 1.4)); _l.lerp(tmp, 0.36); f = up ? 58 : 48; k = 9;
    p.f.head(tmp); const a = Math.atan2(tmp.y + 0.1 - _p.y, Math.hypot(tmp.x - _p.x, tmp.z - _p.z)) + Math.atan(0.44 * Math.tan(f / 114.5916)); _l.y = Math.min(_l.y, _p.y + Math.tan(a) * Math.hypot(_l.x - _p.x, _l.z - _p.z)); }   // (up to the ball, but never so far that he drops out of the picture; at the start the ball is still behind the lens)
  else if (VIEW.n === 'over') { _p.set(p.x + 0.55, 2.0, p.z + (up ? 5.0 : 4.4) + t * 0.12); _l.set(p.x * 0.55, up ? 0.85 : 0.75, -6); f = up ? 50 : 36; }   // (over his shoulder: what his smash did to Rob)
  else if (VIEW.n === 'dive') { const s = o.s || 1; _p.set(o.x + s * 0.4, 0.38, C.BASE - (up ? 4.1 : 3.4)); _l.set(lerp(p.x, o.x, 0.5), 0.62, p.z - 0.3); f = up ? 50 : 38; k = 12; }
  else if (VIEW.n === 'match') { const u = sm(t / 1.8); _p.set(lerp(4.4, 0.7, u), lerp(9.4, 5.6, u), lerp(17.4, 18.6, u)); _l.set(0, 0.2, lerp(0.5, -0.5, u)); f = up ? 48 : 32; }
  else if (VIEW.n === 'win') { const a = 0.42 - t * 0.16; _p.set(p.x + Math.sin(a) * 3.6, 0.75 + t * 0.1, p.z - Math.cos(a) * 3.6); _l.set(p.x, up ? 1.05 : 0.95, p.z); f = up ? 46 : 36; }
  else if (VIEW.n === 'rob') { const b = P.b; _p.set(b.x + 1.5, 0.9, b.z + 3.7); _l.set(b.x, 1.05, b.z); f = up ? 48 : 36; }
  else { const a = 0.32 + 0.1 * Math.sin(t * 0.35); _p.set(p.x + Math.sin(a) * 4.1, 0.95, p.z - Math.cos(a) * 4.1); _l.set(p.x, up ? 0.72 : 0.9, p.z); f = up ? 50 : 34; if (!up) { const s = -1.15; _l.x += s * Math.cos(a); _l.z += s * Math.sin(a); _p.x += s * 0.2; } }
  E.cam(_p, _l, k, f); E.focus = 8;
}

// ---------- the court's actions: the same for the game against Rob and against a friend
const COURT = {
  names: { a: 'YOU', b: 'ROB' }, onHit: null, pointN: 0,
  resetForServe(w) { for (const k of ['a', 'b']) { const p = P[k]; p.tx = (k === w ? 0.75 : -0.75) * (COURT.pointN % 2 ? -1 : 1); p.tz = side(k) * (k === w ? C.BASE - 0.05 : C.BASE); p.mood = ''; p.aim = null; p.free = false; p.yaw = 0; p.fast = 0; p.idle = ''; if (p.f) { p.f.stop(); if (p.kind === 'rob' && p.f.base === 'sad' && p.f.clips.tn_sad_up) p.f.play('sad_up'); } } ASKT.on = false; Object.assign(B, { mode: 'hold', holder: w, arcs: [], to: null, pending: null, queued: null, missed: false, late: false, swung: false, hit: null, rate: 1, scale: 1, n: 0, bonk: 0, onEnd: null }); },
  ask(w, secs, serve) { if (FA.open) VIEW.qb = FA.foot() / innerHeight; if (serve) this.resetForServe(w); this.who = w; Object.assign(ASKT, { w, secs, end: RT + secs, on: !serve }); if (w === 'a') CT.gates.show(FA.q, band()); sfx.bubble(); },
  hit(w, k, ok, o) {
    if (ASKT.w === w) ASKT.on = false; if (w === 'a' && CT.gates.on) { if (ok) CT.gates.hit(k); else CT.gates.right(this.right ?? 1, k); } P[other(w)].idle = '';
    if (B.mode === 'hold' && B.holder === w) { const p = P[w]; p.idle = ''; B.mode = 'toss'; B.tossq = { k, ok, km: o && o.km }; B.tossed = false; if (k < 0) { p.f.play('late'); B.mode = 'dead'; launch([{ a: ball.clone(), b: V(p.x + 0.9, C.BALL, p.z - 1.4), h: 0.2, d: 0.6 }, { a: V(p.x + 0.9, C.BALL, p.z - 1.4), b: V(p.x + 1.8, C.BALL, p.z - 2.6), h: 0.08, d: 0.7 }], null, w); } else p.f.play('serve'); }
    else if (B.mode === 'fly' && B.to === w) { if (k < 0) { B.missed = true; B.late = true; } else B.pending = { w, k, ok, o }; }
    else if (B.mode === 'fly' || B.mode === 'toss') B.queued = { w, k, ok, o };
    else if (k >= 0) doHit(w, k, ok, o);
  },
  point(w, label, sub) { CT.gates.hide(); if (label) E.banner(label, sub || '', 1350, w === 'b'); CT.cheer(w === 'a' ? 1 : 0.55); CT.mood(0.14); if (w === 'a') SND.cheer(label === 'GAME!' ? 1.1 : 0.75); else SND.clap(0.6, 1.6); crowd(0.3); after(1.3, () => crowd(0.16)); for (const k of ['a', 'b']) if (P[k].f && !P[k].free) { P[k].aim = null; if (!P[k].f.busy || /ready|fore|back/.test(P[k].f.name)) { if (k === w) P[k].f.play('fist'); else if (P[k].kind === 'rob' && w === 'a' && /ACE|WINNER|SMASH|GAME/.test(label || '')) P[k].f.play('wow'); else P[k].mood = 'sad'; } } COURT.pointN++; },
  idle() { UI.score(null); CT.gates.hide(); FA.reset(); ASKT.on = false; this.resetForServe('a'); },
};

// ---------- against Rob
const CALL = ['0', '15', '30', '40'], robAim = (k) => { if (k == null || k < 0 || Math.random() < 0.25) return Math.floor(Math.random() * 3); return k === 1 ? (Math.random() < 0.5 ? 0 : 2) : 2 - k; };   // (Rob plays away from where you just hit, now and then straight back)
const clearScreens = () => { for (const s of ['start', 'end', 'friend']) $(s).classList.add('hidden'); };
const SOLO = {
  on: false, pts: [0, 0], games: [0, 0], server: 'a', rally: 0, right: 0, asked: 0, missed: [], long: 0, top: 0, wins: 0,
  async start() {
    podHide(); forget(); unlock(); sfx.click(); await setOpponent('rob'); FA.reset(); E.newGame(); Object.assign(SOLO, { on: true, pts: [0, 0], games: [0, 0], server: 'a', rally: 0, right: 0, asked: 0, missed: [], long: 0, top: 0, wins: 0, auto: 0, plan: null }); clearScreens(); HV.classList.remove('on'); COURT.names = { a: 'YOU', b: 'ROB' }; COURT.pointN = 0; COURT.onHit = SOLO.onHit; COURT.resetForServe('a'); P.a.x = P.a.tx; P.a.z = P.a.tz; P.b.x = P.b.tx; P.b.z = P.b.tz; VIEW.fresh = true; view('play', { force: true }); SOLO.score(); SND.start(); SND.clap(0.8, 1.6); crowd(0.18); after(0.35, () => SOLO.serve());
  },
  score() { const [a, b] = SOLO.pts; scoreBoard({ me: 'foxino', him: 'rob', a: CALL[Math.min(3, a)], b: CALL[Math.min(3, b)], na: SOLO.games[0], nb: SOLO.games[1], serve: SOLO.server, streak: E.combo }); },
  // one point away from the end of the match, for either of them
  matchPoint() { const [a, b] = SOLO.pts, [ga, gb] = SOLO.games; return (a === 3 && ga === gamesToWin - 1) || (b === 3 && gb === gamesToWin - 1); },
  serve() {
    if (!SOLO.on) return; SOLO.rally = 0; SOLO.auto = 0; SOLO.plan = null; COURT.resetForServe(SOLO.server); view('play'); const go = () => { if (!SOLO.on) return; if (SOLO.server === 'a') SOLO.ask(true); else after(0.55, () => { if (!SOLO.on) return; const ok = Math.random() > 0.06; SOLO.fault = !ok; COURT.hit('b', robAim(), ok); if (!ok) after(1.5, () => SOLO.point(0, 'FAULT!')); }); };
    if (SOLO.matchPoint()) { HV.classList.add('on'); CT.hush(true); crowd(0); UI.part('Match point'); view('match'); heart(); after(1.7, () => { view('play'); go(); }); } else go();
  },
  ask(serve) {
    if (!SOLO.on) return; const q = FSQ.make(PACKS, packIds, { n: 3, count: SOLO.asked }); if (!q) return; const secs = Math.max(3, (10.5 - SOLO.rally * 0.6 - Math.min(10, E.combo) * 0.45) * 2 / 3);   // (tennis.js' times: less with every shot of the rally and with the streak, at least 3 s)
    SOLO.q = q; COURT.right = q.correct; FA.ask({ how: 'tap', q, n: 3, timeout: secs, tag: serve ? 'YOUR SERVE' : `SHOT ${SOLO.rally + 1}` }).then((r) => { if (!r.cancelled) SOLO.answer(r); }); COURT.ask('a', secs, serve);
  },
  answer({ k, ok, secs }) {
    if (!SOLO.on) return; SOLO.asked++; if (ok) SOLO.right++; else SOLO.missed.push(SOLO.q); if (k >= 0) sfx.pick(); juice(ok, secs, k); SOLO.score(); const serve = B.mode === 'hold', left = 1 - secs / ASKT.secs;
    if (!ok) { COURT.hit('a', k, false); after(k < 0 ? 1.5 : 1.9, () => SOLO.point(1)); return; }
    SOLO.rally++; SOLO.top = Math.max(SOLO.top, SOLO.rally);
    // Rob returns about three in four; a fast answer (a hard shot) and a long rally make him miss more (tennis.js' numbers)
    const fresh = serve && SOLO.aced; SOLO.aced = false; const pMiss = fresh ? 0 : 0.18 + (secs < 2.5 ? 0.12 : secs < 4 ? 0.06 : 0) + Math.min(0.12, SOLO.rally * 0.02), robOk = Math.random() > pMiss; if (serve && !robOk) SOLO.aced = true;   /* (never two aces in a row: the next serve comes back) */ SOLO.plan = robOk ? 'back' : serve ? 'ace' : SOLO.wins % 2 ? 'pass' : 'smash'; SOLO.auto = robOk && !serve && E.combo >= 3 && E.combo % 3 === 0 ? 2 + Math.min(2, Math.floor(E.combo / 3) - 1) * 1 : 0; if (SOLO.auto) SOLO.auto = Math.min(4, SOLO.auto);
    const km = serve ? Math.round(112 + Math.max(0, 1 - secs / 5) * 44 + Math.min(8, E.combo) * 3) : 0; if (serve) { E.slow = 1; COURT.hit('a', k, true, { km }); after(0.34, () => { if (SOLO.on && B.mode === 'toss') view('serve'); });   /* (first the tick on his bubble, then the cut) */ } else if (left < 0.22 && B.mode === 'fly' && B.to === 'a') SOLO.dive(k); else COURT.hit('a', k, true);
  },
  // the strings have met the ball: what comes next
  onHit(w, k, serve) {
    if (!SOLO.on) return;
    if (w === 'a') {
      if (serve) { UI.speed(B.km); CT.cheer(0.4); SND.hit(0.8); after(0.12, () => { VIEW.fresh = true; view('play'); }); }
      const pl = SOLO.plan; if (SOLO.auto > 0 || pl === 'back') { if (SOLO.auto > 0) { B.rate = Math.min(1.5, B.rate + 0.14); } COURT.hit('b', robAim(k), true); }
      else if (pl === 'smash') { COURT.hit('b', 1, true, { custom: (A) => SOLO.lob(A) }); } else { B.missed = true; P.b.tx = P.b.x + cl(P.b.tx - P.b.x, -1.1, 1.1); SOLO.wins++; after(1.05, () => SOLO.point(0, pl === 'ace' ? 'ACE!' : 'WINNER!')); }
      if (SOLO.auto > 0) { SOLO.long++; }
    } else if (SOLO.plan !== 'smash') { if (SOLO.auto > 0) { SOLO.auto--; SOLO.rally++; SOLO.top = Math.max(SOLO.top, SOLO.rally); CT.mood(0.5); crowd(Math.min(0.75, 0.3 + SOLO.rally * 0.06)); if (SOLO.auto === 0) { CT.cheer(0.5, null, 0.8); SND.clap(0.6, 1.2); } COURT.hit('a', Math.floor(Math.random() * 3), true, { gate: false }); } else { B.rate = 1; after(0.12, () => SOLO.ask(false)); } }
  },
  // a right answer in the last moment: the ball swerves away, he throws himself and just reaches it
  dive(k) {
    const p = P.a, s = ball.x >= p.x - 0.05 ? 1 : -1, nm = s > 0 ? 'dive_R' : 'dive_L'; p.yaw = 0; const r = reach('a', nm), H = V(cl(p.x + s * 2.0, -4.4, 4.4), r.y, C.BASE - 0.5), from = V(p.x, 0, p.z), to = V(H.x - r.x, 0, H.z - r.z), f = p.f, q = { w: 'a', k, ok: true };
    CT.gates.hit(k); ASKT.on = false; p.free = true; p.aim = null; f.play(nm); SND.ooh(1); SND.swing(1); view('dive', { x: H.x, s, near: true }); E.slow = 0.42; E.timeScale = 0.5; launch([{ a: ball.clone(), b: H, h: 0.35, d: 0.53 }], 'a', 'b'); B.scale = 1; B.hit = H; B.pending = q; B.swung = true; p.stroke = nm; SOLO.dives = (SOLO.dives || 0) + 1;
    p.tick = (dt) => { const u = sm(f.t / 0.5), sl = f.t > 0.75 ? 0.35 * (1 - Math.exp(-(f.t - 0.75) * 5)) : 0; f.root.rotation.y = Math.PI + damp(f.root.rotation.y - Math.PI, f.t < 1.2 ? p.yaw : 0, 14, dt); p.x = lerp(from.x, to.x, u) + s * sl; p.z = lerp(from.z, to.z, u) - 0.25 * sl; f.root.position.set(p.x, 0, p.z); if (f.t > 0.7 && f.t < 0.72 + dt) { FX.dust(tmp.set(p.x, 0.05, p.z), 0.9, [0xe8f3ff, 0xc4ddff]); SND.slide(1); }
      if (f.t > 0.62 && E.slow < 1) { E.slow = 1; CT.cheer(0.8); SND.cheer(0.8); } if (f.t > 0.95 && VIEW.n === 'dive') { VIEW.fresh = true; view('play'); } if (!f.name) { p.free = false; p.tick = null; p.yaw = 0; p.vx = p.vz = 0; } }; E.pop('WHAT A SAVE!', tmp.set(p.x, 1.6, p.z), 'perfect');
  },
  // the point is his: Rob's ball comes short and high, he runs in, jumps and smashes it; seen from the net
  lob(A) {
    const p = P.a, r = reach('a', 'smash'), H = V(cl(p.x * 0.35, -1.2, 1.2), r.y, 2.75), X = V((H.x > 0 ? -1 : 1) * 2.1, C.BALL, -5.6), out = V(X.x * 1.5, 1.5, -11.4); p.tx = H.x - r.x; p.tz = H.z - r.z; p.fast = 6.8; p.stroke = 'smash'; SOLO.wins++;
    SND.ooh(0.8); launch([{ a: A.clone(), b: H, h: 3.1, d: 1.55 }], 'a', 'b'); B.hit = H; B.rate = 1; E.pop('SMASH IT!', tmp.set(P.b.x, 2, P.b.z), 'good'); after(0.28, () => { if (SOLO.on) view('smash'); });
    B.pending = { w: 'a', k: 1, ok: true, o: { smash: true, km: Math.round(132 + rand(0, 26)), custom: (Q) => { launch([{ a: Q.clone(), b: X, h: 0, d: 0.3 }, { a: X.clone(), b: out, h: 0.9, d: 0.55 }], null, 'a'); B.rate = 1.6; E.slow = 0.3; E.timeScale = 0.3; UI.speed(B.km); SND.hit(1.4); E.shake(0.7); P.b.f.play('oops'); P.b.mood = 'oops'; after(0.42, () => { E.slow = 1; view('over'); }); after(1.35, () => { p.fast = 0; SOLO.point(0, 'SMASH!'); }); } } }; B.swung = false;
  },
  point(w, why) {
    if (!SOLO.on) return; E.slow = 1; SOLO.pts[w]++; let label = why || '', sub = ''; const g = SOLO.pts[w] >= 4; HV.classList.remove('on'); CT.hush(false);
    if (g) { SOLO.games[w]++; SOLO.pts = [0, 0]; SOLO.server = other(SOLO.server); label = w === 0 ? 'GAME!' : 'GAME ROB'; sub = `${SOLO.games[0]} : ${SOLO.games[1]}`; } else { sub = SOLO.pts[0] === 3 && SOLO.pts[1] === 3 ? 'deuce' : `${CALL[SOLO.pts[0]]} : ${CALL[SOLO.pts[1]]}`; if (!label) { label = sub === 'deuce' ? 'DEUCE' : sub; sub = ''; } }
    COURT.point(w === 0 ? 'a' : 'b', label, sub); if (w === 1) after(0.1, () => SND.aww(0.8)); if (g) CT.wave(3.5); SOLO.score();
    if (SOLO.games[w] >= gamesToWin) { SOLO.on = false; SOLO.ending = true; after(0.9, () => SOLO.finish(w === 0)); return; } after(g ? 1.7 : 1.25, () => SOLO.serve());
  },
  async finish(won) {
    const [ga, gb] = SOLO.games, who = won ? 'a' : 'b'; UI.score(null); for (const w of ['a', 'b']) { P[w].f.stop(); P[w].mood = w === who ? 'win' : 'sad'; } view(won ? 'win' : 'rob'); CT.cheer(1); CT.mood(0.9); FX.confetti(tmp.set(P[who].x, 2.6, P[who].z), 1, 40); E.banner(won ? 'YOU WIN!' : 'ROB WINS', '', 1700, !won); low2(); SND.finish(won); SOLO.ending = false; crowd(0.6);
    after(2.3, async () => { await podium(won, ga, gb, 'Foxino', 'Rob', SOLO.right, SOLO.asked); SOLO.finishEnd(won); });
  },
  finishEnd(won) {
    const [ga, gb] = SOLO.games, best = store.get('tennis-best', { wins: 0 }); if (won) { best.wins = (best.wins || 0) + 1; store.set('tennis-best', best); } P.a.yaw = 0;
    UI.finish({ title: won ? 'You beat Rob!' : 'Rob won this time!', medal: won ? 3 : 2, score: `${ga} : ${gb}`, unit: 'games', tiles: [[`${SOLO.right}/${SOLO.asked}`, 'right words'], [SOLO.top, 'best rally'], [won ? best.wins : best.wins || 0, best.wins === 1 ? 'win' : 'wins']], missed: SOLO.missed }); $('againBtn').textContent = 'PLAY AGAIN'; renderStart(); crowd(0.12);
    if (LIST && window.parent !== window) window.parent.postMessage({ ft: 'finished', won, games: [ga, gb], right: SOLO.right, asked: SOLO.asked }, '*');
  },
};
const low2 = () => { const b = $('banner'); b.style.top = '76%'; after(1.9, () => { b.style.top = ''; }); };   // (the last word below him, not over his face)
function heart() { for (let i = 0; i < 3; i++) after(0.15 + i * 0.6, () => { SND.heart(); vib(20); }); }
// the answer: a word by speed, a light in the picture, the small balls burst out of the card (toyask does that)
function juice(ok, secs, k) { const at = k >= 0 ? CT.gates.at(k) : tmp.set(P.a.x, 1.7, P.a.z), low = k >= 0 ? CT.gates.under(k, tm2, ok) : at;   /* (the word under the bubble, never over the answer) */ if (ok) { E.pop(secs < 2.5 ? 'PERFECT!' : secs < 5 ? 'GREAT!' : 'GOOD!', low, secs < 2.5 ? 'perfect' : 'good'); E.flash('rgba(255,214,110,.45)'); sfx.star(Math.min(2, E.combo - 1)); FX.reward(at, 0.7); CT.cheer(Math.min(0.8, 0.3 + E.combo * 0.1), null, 0.9); } else { E.pop(k < 0 ? 'TOO SLOW!' : 'OOPS!', low, 'bad'); E.flash('rgba(255,90,80,.5)'); vib([70, 40, 70]); E.shake(0.3); } }

// ---------- play a friend: two phones over PeerJS, or two in a party through the lobby (MP). The one who creates the game is the referee. The messages are tennis.js' own (begin, ask, hit, point,
// end · hello, ans, again), so a phone with the old game and one with the new can play each other. On each phone you are the near Foxino, your friend is the one in orange
const FR = {
  on: false, host: false, peer: null, conn: null, code: '', names: { h: '', g: '' }, games: 2, pts: [0, 0], gms: [0, 0], server: 'h', rally: 0, turn: null, my: null, n: 0, right: 0, asked: 0, missed: [], libs: null,
  me: () => (FR.host ? 'h' : 'g'), them: () => (FR.host ? 'g' : 'h'), loc: (who) => (who === FR.me() ? 'a' : 'b'),
  load: (src) => new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.appendChild(s); }),
  async libsReady() { return FR.libs || (FR.libs = Promise.all([window.Peer ? 0 : FR.load('https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js'), window.qrcode ? 0 : FR.load('https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.js')]).catch((e) => { FR.libs = null; throw e; })); },
  name() { const n = $('fName').value.trim().replace(/\s+/g, ' ').slice(0, 12); if (n) store.set('tennis-name', n); return n; }, err(t, calm) { $('fErr').textContent = t || ''; $('fErr').style.color = calm ? '#44508c' : ''; },
  open(code) { unlock(); clearScreens(); $('friend').classList.remove('hidden'); $('fName').value = store.get('tennis-name', '') || ''; $('fHome').hidden = false; $('fHost').hidden = true; FR.err(''); if (code) { $('fCode').value = code.replace(/(\d{3})(\d{3})/, '$1 $2'); if ($('fName').value) FR.join(); else $('fName').focus(); } },
  close() { FR.on = false; clearTimeout(FR.tmo); clearTimeout(FR.selfT); try { FR.conn && FR.conn.close(); } catch (e) {} try { FR.peer && FR.peer.destroy(); } catch (e) {} FR.conn = FR.peer = FR.turn = FR.my = null; },
  back() { sfx.click(); FR.close(); COURT.onHit = null; forget(); clearScreens(); COURT.idle(); setOpponent('rob'); menu(); },
  async create(fixed) {
    const nm = fixed ? FR.fixedName : FR.name(); if (!nm) { FR.err('Type your name first.'); $('fName').focus(); return; } FR.err(''); try { await FR.libsReady(); } catch (e) { /* without them the public servers do it alone */ } FR.close(); FR.host = true; FR.names = { h: nm, g: '' }; FR.games = gamesToWin;
    const go = () => { FR.code = fixed || String(Math.floor(100000 + Math.random() * 900000)); const peer = new WayPeer('fugio-tennis-' + FR.code, { name: nm, again: !!fixed }); FR.peer = peer;
      peer.on('open', () => { $('fHome').hidden = true; $('fHost').hidden = false; $('fCodeBig').textContent = FR.code.replace(/(\d{3})(\d{3})/, '$1 $2'); $('fWait').textContent = 'Waiting for your friend…'; if (!window.qrcode) return; const qr = qrcode(0, 'M'); qr.addData(`${location.origin}/sports/tennis/?join=${FR.code}`); qr.make(); $('fQr').innerHTML = qr.createSvgTag({ cellSize: 6, margin: 2, scalable: true }); });
      peer.on('connection', (conn) => { if (FR.conn && FR.conn.open) { conn.on('open', () => { conn.send({ t: 'full' }); setTimeout(() => conn.close(), 300); }); return; } FR.conn = conn; FR.wire(conn); });
      peer.on('disconnected', () => { if (FR.peer === peer && !peer.destroyed) peer.reconnect(); });
      peer.on('error', (e) => { if (FR.peer !== peer) return; if (e.type === 'unavailable-id') { peer.destroy(); if (fixed) setTimeout(go, 1500); else go(); } else if (!FR.on) FR.err('Connection problem. Try again.'); }); }; go();
  },
  async join(fixed, tries = 0) {
    const nm = fixed ? FR.fixedName : FR.name(); if (!nm) { FR.err('Type your name first.'); $('fName').focus(); return; } const code = fixed || $('fCode').value.replace(/\D/g, ''); if (!fixed && code.length !== 6) { FR.err("Type your friend's 6-number code."); return; }
    FR.err('Joining…'); try { await FR.libsReady(); } catch (e) { /* without them the public servers do it alone */ } FR.close(); FR.host = false; FR.code = code; FR.names = { h: 'Friend', g: nm }; const peer = new WayPeer({ name: nm }); FR.peer = peer; peer.on('waiting', () => { if (FR.peer === peer && !FR.on) FR.err('Waiting for your friend. Is the game open on the other phone?', true); });
    peer.on('error', (e) => { if (FR.peer !== peer) return; if (fixed && e.type === 'peer-unavailable' && tries < 20) { setTimeout(() => FR.join(fixed, tries + 1), 1500); return; } if (e.type === 'peer-unavailable') { FR.err(`Nobody there yet. Is the game open on the other phone? Check the numbers: ${String(code).replace(/(\d{3})(?=\d)/, '$1 ')}`, true); return; }   /* (his phone may only sleep: never "wrong code", and he goes on calling) */ FR.err('Connection problem. Try again.'); });
    peer.on('open', () => { const conn = peer.connect('fugio-tennis-' + code, { reliable: true }); FR.conn = conn; FR.wire(conn); conn.on('open', () => conn.send({ t: 'hello', name: nm })); });
  },
  wire(conn) { conn.on('name', (n) => { FR.names[FR.them()] = n; });   /* (his typed name: only the direct line carries it) */
    conn.on('data', (m) => { if (m && typeof m === 'object') FR.msg(m, true); }); conn.on('close', () => { if (FR.conn !== conn) return; const was = FR.on || !$('friend').classList.contains('hidden'); FR.close(); if (was) { E.banner('FRIEND LEFT', '', 1600, true); setTimeout(() => FR.back(), 1800); } }); },
  async viaMP_start() {
    FR.viaMP = true; FR.host = MP.host; FR.names = { h: MP.host ? MP.name : MP.fname, g: MP.host ? MP.fname : MP.name }; MP.listen((m) => FR.msg(m, true));
    MP.onLost(() => { if (!FR.on) { if (!FR.started) { FR.viaMP = false; SOLO.start(); } return; } clearTimeout(FR.tmo); clearTimeout(FR.selfT); E.banner('FRIEND LEFT', 'the match ends here', 1700, true); const g = FR.gms.slice(), mine = FR.host ? g[0] : g[1], theirs = FR.host ? g[1] : g[0]; setTimeout(() => FR.finish(mine >= theirs, g), 1800); });
    const ok = await MP.ready(90000); if (!ok) { FR.viaMP = false; SOLO.start(); return; } FR.started = true; if (!FR.host) { FR.send({ t: 'hello', name: MP.name }); setTimeout(() => { if (!FR.on && FR.viaMP) MP.giveUp(); }, 40000); }
  },
  send(m) { if (FR.viaMP) { MP.send(m); return; } try { if (FR.conn && FR.conn.open) FR.conn.send(m); } catch (e) {} }, cast(m) { FR.send(m); FR.apply(m); },
  msg(m, remote) { if (m.t === 'full') { FR.err('That game already has two players.'); return; } if (FR.host && remote) { if (m.t === 'hello') { FR.names.g = String(m.name || 'Friend').slice(0, 12); $('fWait').textContent = `${FR.names.g} joined!`; if (FR.viaMP && FR.on) return; setTimeout(() => FR.startMatch(), FR.viaMP ? 300 : 700); } else if (m.t === 'ans') FR.resolve('g', m.id, +m.k, +m.ms); else if (m.t === 'again') FR.startMatch(); return; } FR.apply(m); },
  startMatch() { Object.assign(FR, { pts: [0, 0], gms: [0, 0], server: 'h', rally: 0, n: 0, streak: { h: 0, g: 0 } }); FR.cast({ t: 'begin', names: FR.names, games: FR.games }); setTimeout(() => FR.serveNext(), 1000); },
  serveNext() { if (!FR.on) return; FR.rally = 0; FR.askTurn(FR.server, true); },
  askTurn(who, serve) {
    if (!FR.on) return; const q = FSQ.make(PACKS, packIds, { n: 3, count: FR.n++ }); if (!q) return; const s0 = (FR.streak || (FR.streak = { h: 0, g: 0 }))[who] || 0, secs = Math.max(3, (11 - FR.n * 0.15 - FR.rally * 0.25 - Math.min(10, s0) * 0.45) * 2 / 3), id = (FR.turn ? FR.turn.id : 0) + 1;
    FR.turn = { who, q, id, done: false }; FR.cast({ t: 'ask', who, q, secs, serve, id }); clearTimeout(FR.tmo); FR.tmo = setTimeout(() => FR.resolve(who, id, -1, Infinity), secs * 1000 + (who === 'h' ? 200 : 4000));
  },
  resolve(who, id, k, ms) { const T = FR.turn; if (!T || T.id !== id || T.done || T.who !== who) return; T.done = true; clearTimeout(FR.tmo); const ok = k === T.q.correct; FR.streak = FR.streak || { h: 0, g: 0 }; FR.streak[who] = ok ? (FR.streak[who] || 0) + 1 : 0; FR.cast({ t: 'hit', who, id, k: k >= 0 && k < 3 ? k : -1, ok, right: T.q.right, ms: Math.round(Math.min(ms, 99999)) }); if (ok) { FR.rally++; setTimeout(() => FR.askTurn(who === 'h' ? 'g' : 'h', false), 950); } else setTimeout(() => FR.point(who === 'h' ? 'g' : 'h'), k < 0 ? 1600 : 1100); },
  point(w) {
    if (!FR.on) return; const i = w === 'h' ? 0 : 1; FR.pts[i]++; let label, game = false; if (FR.pts[i] >= 4) { game = true; FR.gms[i]++; FR.pts = [0, 0]; FR.server = FR.server === 'h' ? 'g' : 'h'; label = `GAME ${FR.names[w].toUpperCase()}`; } else label = FR.pts[0] === 3 && FR.pts[1] === 3 ? 'DEUCE' : `${CALL[FR.pts[0]]} – ${CALL[FR.pts[1]]}`;
    const over = FR.gms[i] >= FR.games; FR.cast({ t: 'point', w, label, game, pts: FR.pts.slice(), gms: FR.gms.slice() }); if (over) setTimeout(() => FR.cast({ t: 'end', w, gms: FR.gms.slice() }), 1800); else setTimeout(() => FR.serveNext(), game ? 1800 : 1400);
  },
  apply(m) {
    const me = FR.me(), them = FR.them();
    if (m.t === 'begin') { FR.on = true; if (m.names) FR.names = m.names; FR.games = m.games; podHide(); Object.assign(FR, { right: 0, asked: 0, missed: [], top: 0, ral: 0, turnShown: 0 }); forget(); FA.reset(); E.newGame(); SOLO.on = false; COURT.onHit = FR.onHit; clearScreens(); HV.classList.remove('on'); setOpponent('fox'); COURT.names = { a: FR.names[me] || 'YOU', b: FR.names[them] || 'FRIEND' }; COURT.pointN = 0; COURT.resetForServe(FR.loc('h')); VIEW.fresh = true; view('play', { force: true }); FR.scoreLine([0, 0], [0, 0]); E.banner(`YOU vs ${FR.names[them].toUpperCase()}`, `first to ${m.games} game${m.games > 1 ? 's' : ''}`, 900); SND.start(); SND.clap(0.8, 1.6); crowd(0.18); return; }
    if (!FR.on) return;
    if (m.t === 'ask') { const mine = m.who === me; if (FA.open) FA.cancel(); COURT.right = m.q.correct; if (m.serve) FR.ral = 0; view('play'); clearTimeout(FR.selfT); FR.my = mine ? { id: m.id, q: m.q, done: false } : null; FR.srv = FR.loc(m.who); if (m.serve) FR.scoreLine();
      if (mine) { const M = FR.my; FA.ask({ how: 'tap', q: m.q, n: 3, timeout: m.secs, tag: m.serve ? 'YOUR SERVE' : 'YOUR SHOT' }).then((r) => { if (!r.cancelled && FR.my === M) FR.tap(r.k, r.secs); }); } else UI.part(m.serve ? `${FR.names[them]} serves` : `${FR.names[them]} is reading`); COURT.ask(FR.loc(m.who), m.secs, m.serve); }
    if (m.t === 'hit') { const w = FR.loc(m.who), own = m.who === me && FR.shown === m.id; if (!own) { if (w === 'a') { if (FA.open) FA.pass(m.k); FR.count(m.ok, m.ms / 1000, m.k); } COURT.hit(w, m.k, m.ok); if (w === 'b' && m.ok) CT.cheer(0.4); } }
    if (m.t === 'point') { const w = FR.loc(m.w); COURT.point(w, m.game ? (w === 'a' ? 'GAME!' : m.label) : m.label === 'DEUCE' ? 'DEUCE' : FR.flip(m.pts), m.game ? FR.mine(m.gms) : ''); if (w !== 'a') SND.aww(0.7); FR.scoreLine(m.pts, m.gms); }
    if (m.t === 'end') FR.finish(m.w === me, m.gms);
  },
  onHit(w, k, serve) { FR.ral++; FR.top = Math.max(FR.top || 0, FR.ral); if (serve && w === 'a') UI.speed(B.km); },
  mine: (g) => (FR.host ? `${g[0]} : ${g[1]}` : `${g[1]} : ${g[0]}`), flip: (p) => { const [a, b] = FR.host ? p : [p[1], p[0]]; return `${CALL[Math.min(3, a)]} : ${CALL[Math.min(3, b)]}`; },
  scoreLine(p = FR.lp, g = FR.lg) { FR.lp = p; FR.lg = g; const [a, b] = FR.host ? p : [p[1], p[0]], [ga, gb] = FR.host ? g : [g[1], g[0]]; scoreBoard({ me: 'foxino', him: 'fox', a: CALL[Math.min(3, a)], b: CALL[Math.min(3, b)], na: ga, nb: gb, serve: FR.srv || 'a', streak: E.combo }); },
  count(ok, secs, k) { FR.asked++; if (ok) FR.right++; else if (FR.my) FR.missed.push(FR.my.q); juice(ok, secs, k); FR.scoreLine(); },
  tap(k, secs) { const M = FR.my; if (!M || M.done) return; M.done = true; if (k >= 0) sfx.pick(); const ok = k >= 0 && k === M.q.correct; if (FR.host) FR.resolve('h', M.id, k, secs * 1000); else { FR.send({ t: 'ans', id: M.id, k, ms: Math.round(secs * 1000) }); FR.shown = M.id; FR.count(ok, secs, k); COURT.hit('a', k >= 0 && k < 3 ? k : -1, ok); } },
  finish(won, gms) { FR.on = false; FR.my = null; if (FA.open) FA.cancel(); const [ga, gb] = FR.host ? gms : [gms[1], gms[0]], who = won ? 'a' : 'b'; UI.score(null); for (const w of ['a', 'b']) { P[w].f.stop(); P[w].mood = w === who ? 'win' : 'sad'; } view(won ? 'win' : 'rob'); CT.cheer(1); FX.confetti(tmp.set(P[who].x, 2.6, P[who].z), 1, 40); E.banner(won ? 'YOU WIN!' : `${FR.names[FR.them()].toUpperCase()} WINS`, '', 1700, !won); low2(); SND.finish(won); crowd(0.6); after(2.2, async () => { await podium(won, ga, gb, FR.names[FR.me()] || 'You', FR.names[FR.them()] || 'Friend', FR.right, FR.asked); FR.finishEnd(won, ga, gb); }); },
  finishEnd(won, ga, gb) { P.a.yaw = 0; UI.finish({ title: won ? 'You won!' : `${FR.names[FR.them()]} won!`, medal: won ? 3 : 2, score: `${ga} : ${gb}`, unit: 'games', tiles: [[`${FR.right}/${FR.asked}`, 'right words'], [FR.top || 0, 'best rally']], missed: FR.missed }); $('againBtn').textContent = 'REMATCH'; if (LIST && window.parent !== window) window.parent.postMessage({ ft: 'finished', won, games: [ga, gb], right: FR.right, asked: FR.asked, friend: true }, '*'); },
};

// ---------- the podium at the end, on the court before the near stand
let POD = { on: false, hide() {} };
async function podium(won, ga, gb, me, them, right, asked) {
  if (QS.get('podium') === '0') return; const R = (f) => ({ root: f.root, play(w) { f.stop(); f.loop(w === 'cheer' ? 'win' : w === 'sad' ? 'sad' : 'stand'); }, tick: (dt) => f.update(dt) }), g = (n) => `${n} game${n === 1 ? '' : 's'}`, A = { name: me, R: R(P.a.f), scale: 1.14, me: true, val: `${right}/${asked} right`, face: 'foxino' }, Z = { name: them, R: R(P.b.f), scale: P.b.kind === 'rob' ? 0.92 : 1.14, val: g(gb), face: P.b.kind === 'rob' ? 'rob' : 'fox' }; A.val = `${g(ga)}`;
  CT.gates.hide(); CT.net(false); CT.near(true); VIEW.n = 'pod'; ballM.visible = false; for (let i = 0; i < 3; i++) CT.blobs.hide(i); await POD.show(won ? [A, Z] : [Z, A]); }
const podHide = () => { if (!POD.on) return; POD.hide(); CT.net(true); ballM.visible = true; P.a.f.root.rotation.set(0, Math.PI, 0); P.b.f.root.rotation.set(0, 0, 0); };   // (a half turn that comes back from a quaternion may come back as two others: set plainly)

// ---------- menu and buttons
function renderStart() { const ps = packIds.map((id) => PACKS.find((p) => p.id === id)).filter(Boolean), label = (p) => (window.FugioPacks && FugioPacks.label ? FugioPacks.label(p) : p.level); $('packBtn').innerHTML = ps.length ? `<small>${esc(ps.map(label).join(' · '))} · change the words ›</small>${esc(ps.length > 1 ? `${ps.length} packages` : ps[0].title)}` : 'Choose the words ›'; const best = store.get('tennis-best', { wins: 0 }); $('bestLine').textContent = best.wins ? `You have beaten Rob ${best.wins} time${best.wins > 1 ? 's' : ''}!` : ''; }
function menu() { podHide(); forget(); SOLO.on = SOLO.ending = false; COURT.onHit = null; COURT.idle(); clearScreens(); HV.classList.remove('on'); Object.assign(P.a, { x: 0, z: 6.4, tx: 0, tz: 6.4, yaw: 0, mood: 'stand' }); P.b.x = P.b.tx = 0.6; B.mode = 'dead'; ball.set(0.55, C.BALL, 5.9); CT.hush(false); CT.mood(0.2); renderStart(); $('start').classList.remove('hidden'); view('menu', { force: true }); }
$('playBtn').onclick = () => SOLO.start(); $('friendBtn').onclick = () => { sfx.click(); FR.open(); }; $('fCreate').onclick = () => FR.create(); $('fJoin').onclick = () => FR.join(); $('fBack').onclick = () => FR.back();
$('againBtn').onclick = () => { if (FR.conn && FR.conn.open) { if (FR.host) FR.startMatch(); else { FR.send({ t: 'again' }); $('endTitle').textContent = 'Waiting for your friend…'; } } else SOLO.start(); }; $('menuBtn').onclick = () => { sfx.click(); if (FR.conn) { FR.back(); return; } menu(); };
$('fCode').addEventListener('input', (e) => { const d = e.target.value.replace(/\D/g, '').slice(0, 6); e.target.value = d.length > 3 ? d.slice(0, 3) + ' ' + d.slice(3) : d; });
$('packBtn').onclick = async () => { if (!window.FugioPacks) return; const ids = await FugioPacks.open(PACKS, packIds, { theme: 'gummy' }); if (ids && ids.length) { packIds = ids; store.set('tennis-packs', ids); renderStart(); } };
$('leaveBtn').onclick = () => { sfx.click(); FR.close(); if (/[?&]from=sports/.test(location.search)) { location.href = '/sports/'; return; } if (window.parent !== window) window.parent.postMessage({ fugio: 'leave' }, '*'); else location.href = '/'; };
{ const m = $('muteBtn'); m.classList.toggle('muted', isMuted()); m.onclick = () => { unlock(); setMuted(!isMuted()); m.classList.toggle('muted', isMuted()); }; }
// the screen was turned: the question has another height, the bubbles another place
addEventListener('resize', () => { if (!FA.open || !CT || !CT.gates.on) return; VIEW.qb = FA.foot() / innerHeight; VIEW.fresh = true; CT.gates.lay(band()); });

// behind the loading screen: one picture through every lens the match will use, with the bubbles, the words and the plates on, so that nothing has to be built, sent to the graphics chip or painted for the
// first time while he plays (without this the first PLAY and the podium stood still for a quarter to half a second)
async function rehearse() {
  const wait = () => new Promise((r) => { let d = 0; const g = () => { if (!d) { d = 1; r(); } }; requestAnimationFrame(g); setTimeout(g, 120); }), pic2 = async (n, x, o = {}) => { P.a.x = P.a.tx = x; P.a.z = P.a.tz = o.z || C.BASE; view(n, { force: true, x: x + 1.5, s: 1, ...o }); VIEW.t = o.t || 0; VIEW.fresh = true; E.step(0.02, frame); E.draw(); await wait(); };
  try {   /* (the loading screen a breath see-through: what lies behind a closed one is never painted, and the first big word then cost the first point 0.2 to 0.6 s) */
    $('loading').style.opacity = '.985'; E.flash('rgba(255,214,110,.45)'); SOLO.score(); const words = (...w) => { CT.gates.show({ words: w.map((text) => ({ text })) }, band()); E.step(0.12, frame); E.draw(); }; words('is', 'were running', 'are'); await wait(); E.step(0.3, frame); let rk = 0; const ringAt = () => { rk++; RING.className = ['try', 'try by', 'try by low', 'try low', 'try'][rk % 5]; RING.style.transform = `translate(${innerWidth * 0.3 + rk * 17.3}px, ${innerHeight * 0.5 + rk * 9.7}px)`; RFG.setAttribute('stroke-dashoffset', (rk * 17.1 % 150).toFixed(1)); };   /* (the ball's clock: its arc has a shader of its own, 0.1 s at the first rally) */ for (const x of [-2.5, -1.7, -0.8, 0, 0.8, 1.7, 2.5]) { ringAt(); await pic2('play', x); } RING.className = ''; words('I', 'he', 'they'); await wait(); await pic2('play', 0.5); CT.gates.right(1, 0); await pic2('play', 0); await wait(); CT.gates.hide(); UI.speed(100); await firstPaint({ E, UI, ask: 'tap', extra: (k) => { SOLO.pts = [k, k]; SOLO.score(); } }); SOLO.pts = [0, 0]; $('loading').style.opacity = '.985';   /* (words, plates, question, end screen: ../firstpaint.js) */ UI.part('Match point'); for (const x of [-0.7, 0.7]) await pic2('serve', x); for (const x of [-3, 3]) await pic2('dive', x, { near: true, s: Math.sign(x) }); await pic2('smash', 0.5, { z: 3 }); await pic2('over', 0.5, { z: 3 }); for (const t of [0.1, 1.7]) await pic2('match', 0.7, { t }); await pic2('win', 0.7); await pic2('rob', 0);
    const done = podium(true, 1, 0, 'Foxino', 'Rob', 1, 1); for (const t of [0.3, 1.9, 2.3, 2.6, 3.2]) { POD.t = t; E.step(0.02, frame); E.draw(); await wait(); } podHide(); await done;
  } catch (e) { console.warn('rehearse', e); } $('loading').style.opacity = ''; menu(); $('start').classList.add('hidden'); E.maxTris = 0; FX.clear(); $('fxText').innerHTML = ''; $('banner').hidden = true; for (const id of ['tuPart', 'tuSpeed']) $(id).className = ''; HV.classList.remove('on'); CT.hush(false); CT.mood(0.2);   /* (nothing of the rehearsal is left) */
}

// ---------- the frame
let quiet = false; function frame(dt, rdt) { RT += rdt; later(); if ((SOLO.on || SOLO.ending || FR.on) && !HV.classList.contains('on')) { SND.music({ streak: E.combo, ask: FA.open, slow: E.timeScale }); quiet = false; } else if (!quiet) { quiet = true; SND.music(null); } movePlayers(dt); if (P.a.tick) P.a.tick(dt); moveBall(dt); lens(rdt); ring(rdt); CT.update(dt, E.camera, B.mode === 'fly' ? ball : null); WD.update(rdt); FX.update(dt); FA.update(rdt); if (POD.on) POD.update(rdt); }
(async () => {
  bar(12, 'Calling the players…'); P.a = mk('a'); P.b = mk('b');
  try { useRacket((await GL.loadAsync(new URL('./models2/racket.glb?v=1', import.meta.url).href)).scene, low); } catch (e) { console.warn('racket', e); }
  const [court, fox] = await Promise.all([makeCourt(E, { low, gltf: GL, ask: () => FA }), makeFox({ E, low, kit: 'violet' }), setOpponent('rob')]); CT = court; { const d = E.draw; E.draw = () => { CT.gates.place(); d(); }; }   /* (the bubbles and their words, for the lens as it stands in this picture; the people see to it themselves) */ P.a.f = fox; fox.root.rotation.y = Math.PI; bar(70, 'Painting the lines…'); COURT.resetForServe('a'); menu(); $('start').classList.add('hidden'); POD = makePodium(E, { x: 0, z: 7.4, yaw: Math.PI, FX, hold: 6 }); frame(0.016, 0.016); E.step(0.016); FX.warm(); FA.warmFx(); SND.prepare(); await nameReady();
  CT.near(true); await E.warm((t) => bar(90, t)); bar(96, 'The last practice balls…'); await rehearse(); bar(100, 'Ready!'); E.run(frame, { menu: () => !$('start').classList.contains('hidden') }); $('loading').classList.add('gone'); const jc = (QS.get('join') || '').replace(/\D/g, '');
  window.TN = { E, SND, SOLO, FR, COURT, B, P, FA, UI, CT, FX, WD, VIEW, view, menu, C, THREE, POD, get RT() { return RT; }, ball, tick(d) { E.step(d, frame); }, step(s, d = 1 / 30) { for (let t = 0; t < s; t += d) E.step(d, frame); E.draw(); return [E.tris, E.calls]; } };
  if (LIST) { const fm = QS.get('friend'), room = QS.get('room'); FR.fixedName = (QS.get('name') || 'Player').slice(0, 12); if (MP.on) FR.viaMP_start(); else if (fm && room) { try { await FR.libsReady(); } catch (e) {} if (fm === 'host') FR.create(room); else FR.join(room); } else SOLO.start(); }
  else if (jc.length === 6) FR.open(jc); else $('start').classList.remove('hidden');
  mountQuality($('start'), { top: true, picked: QL.auto ? QL.level : '' });
})().catch((e) => { console.error(e); bar(100, 'Could not load: ' + e.message); });
