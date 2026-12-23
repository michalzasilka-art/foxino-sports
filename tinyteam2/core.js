// TINY TEAM · the core (Coder 2, 23 Dec 2026): the page, the loop, two players on one or two devices, the lens (split screen), points and stars, and G, the object every level is written against (see README.md).
// Who decides: every important thing is an EVENT. G.emit() goes to the host, he gives it a number and sends it to both; so on both devices the same things happen in the same order, and a level is one piece of
// code that runs on both. Each device moves its own player and tells the other one his place 15 times a second.
// Address (tests): ?solo=1 | ?split=1 | ?net=local&role=host|join&code=111111      &level=l1   &fast=1 (no cards, no warm-up)   &hold=1 (the hand clock: TT.step(seconds))   &speed=3   &q=low|high
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeStage } from '/sports/toy/toystage.js?v=2';
import { toyWorld, applyToy, makeBlobs, PALETTE } from '/sports/toy/toykit.js?v=4';
import { material as toyMaterial, roundBox, paint, makeNight, dress, LIGHT } from './look.js?v=5';   // (the old rooms; planets with sky: [...] use future.js)
//   // (the magical look: every material, the lamps and the glow)
import { makeToyFx } from '/sports/toy/toyfx.js?v=5';
import { makeScreens, toyPage } from '/sports/toy/toyui.js?v=2';
import { nameReady } from '/sports/toy/toyname.js?v=1';
import { mountQuality } from '/sports/quality-ui.js?v=5';
import { QL, PERF, postStates, prewarm } from '/sports/perf.js?v=4';
import { sfx, unlock, isMuted, setMuted } from '/penalty/sound.js';
import { mergeGeometries } from '/penalty/lib/BufferGeometryUtils.js';
import { ROOMS } from './rooms.js?v=3';
import { makeWorld, MOVE } from './phys.js?v=1';
import { makeInput, KEYS } from './input.js?v=2';
import { makeNet } from './net.js?v=2';
import { makeHud, makeRoomScreen, WHO, FACE, STAR, esc } from './ui.js?v=6';
import { makeFigures } from './figs.js?v=4';
import { makeGate, makeDuel, makeSign, makeWall } from './play.js?v=9';
import { startScene, loadStart } from './start.js?v=7';
import { makeDay, dress as dressDay, LIGHT as LIGHT2 } from './future.js?v=1';
import { skin } from './skin.js?v=1';
import { LEVELS, MAPFILE } from './levels.js?v=14';
import { makeSound } from './sound.js?v=3';

const $ = (id) => document.getElementById(id), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a, b) => Math.max(a, Math.min(b, v)), QS = new URLSearchParams(location.search), FAST = QS.get('fast') === '1', HOLD = QS.get('hold') === '1', TAU = Math.PI * 2, PEOPLE = ['a', 'b'];
const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };
const turnTo = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; }, other = (w) => (w === 'a' ? 'b' : 'a'), num = (v, n = 3) => +(+v).toFixed(n), sum = (o) => Object.values(o).reduce((a, b) => a + b, 0);

// ---------- the page and the stage
// (Foxino's fine body, only from Medium on: fetched while the stage is made. All other files of the start page: index.html)
if (QL.level !== 'low') for (const [as, f] of [['fetch', 'fox2-tennis.glb'], ['fetch', 'fox2-tennis-shadow.glb'], ['image', 'face.webp']]) { const l = document.createElement('link'); l.rel = 'preload'; l.as = as; if (as === 'fetch') l.crossOrigin = 'anonymous'; l.href = `/sports/models/fox2/${f}?v=2`; document.head.append(l); }
const PG = toyPage({ name: 'TINY TEAM', sub: 'One van, eight planets. One has the words, one has the things. Talk!', play: 'TWO DEVICES', sides: [['oneBtn', 'ONE COMPUTER'], ['aloneBtn', 'ALONE']] }); makeRoomScreen(); await PG.ready;
document.querySelector('#start .kicker').textContent = 'FOXINO AND ROB'; const bar = (p, t) => { const f = $('loadFill'), x = $('loadText'); if (f) f.style.width = `${p}%`; if (x && t) x.textContent = t; };
const E = makeStage({ shadow: 17, far: 340, fov: 52 }), low = E.low, { scene, renderer } = E, WD = toyWorld(E, 'tt-map', { fogs: Object.fromEntries(Object.entries(ROOMS).map(([k, r]) => ['tt-' + k, r.fog])), fog: ROOMS.map.fog, ahead: V3(0, 0, 1) }), FX = makeToyFx(E, { low }), UI = makeScreens(E, { game: 'tiny', name: 'TINY TEAM', hot: '#ff9130', g2: '#8b5cf6', face: ['#5a3f9e', '#38276c', '#2a1d52'] }), HUD = makeHud(), IN = makeInput(document.body), NET = makeNet(), SND = makeSound(), BL = makeBlobs(scene, 40, { opacity: 0.42 });
E.room = (n) => { const r = ROOMS[n] ? n : 'kitchen', el = Math.sin(ROOMS[r].sun[1] * Math.PI / 180), k = Math.sqrt(1 - el * el); E.sunDir.set(-0.8 * k, el, -0.6 * k); WD.fadeTo('tt-' + r, 0.02); WD.update(0.05); };
// Every change of the room makes the reflections anew from its sky (mood.js), with two small shaders of three.js that are thrown away right after it: building them again stopped the click on ONE COMPUTER for 60 to 230 ms.
// One pair is kept here (the same shader is only built once as long as somebody has it); its pictures are given back at once
try { const pm = new THREE.PMREMGenerator(renderer), sc = new THREE.Scene(), box = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshBasicMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false })); box.frustumCulled = false; sc.add(box); pm.fromScene(sc, 0, 0.1, 200).dispose(); if (pm._pingPongRenderTarget) pm._pingPongRenderTarget.dispose(); E.keep = [pm, box]; } catch (e) { /* then they are built each time, as before */ }
skin(); { const h = $('startTitle'); h.innerHTML = 'TINY <b>TEAM</b>'; } const DAY = makeDay(E, { low }); let START = null, day = false;   // (the light of a planet: future.js; day = it is on, the rooms of the old house stay switched off)
// The shaders of everything in the scene, all at once in the background, before a picture needs them: a picture that needs one waits for it, one after the other (2.3 s of the 10 s until the start page on a slow phone).
// all = also for the plain way of drawing (a phone that is too slow for shadows goes there)
const states = () => postStates(renderer, E.post.GFX, () => E.post.target()), rest = (ms) => new Promise((r) => setTimeout(r, ms)); if (QS.get('live') === '1' || !/^(localhost|127\.)/.test(location.hostname)) renderer.debug.checkShaderErrors = false;   // (asking for errors makes the page wait for the graphics chip; on the test server they are still asked for)
const shaders = async (all) => { for (const way of all ? states() : states().slice(0, 1)) { let w = null; try { way(() => { w = renderer.compileAsync(scene, E.camera); }); await Promise.race([w, rest(12000)]); } catch (e) { console.warn('shaders', e); } } };
const NIGHT = makeNight(E, { low, fx: FX });   // the light of a level: G.mag = its lamps and glow (look.js)
const PACKS = window.FSQ ? window.FSQ.packs() : []; let packIds = (store.get('tiny-packs', []) || []).filter((id) => PACKS.some((p) => p.id === id)); if (!packIds.length && PACKS.length) packIds = [(PACKS.find((p) => p.level === 'A1') || PACKS[0]).id];
addEventListener('pointerdown', unlock, { capture: true }); addEventListener('keydown', unlock, { capture: true });

// ---------- the state of the page: menu, map, a level. phase: menu, map, build, play, end, result
const S = { mode: 'solo', me: 'ab', active: 'a', phase: 'menu', level: null, T: 0, left: 0, points: 0, paused: false, names: { a: 'Foxino', b: 'Rob' }, stars: store.get('tiny-stars', {}), wins: store.get('tiny-wins', { a: 0, b: 0 }), at: 'l1', n: 0, miss: [], ok: 0, asked: 0, end: null, err: 0 };
const W = makeWorld(), FIG = { a: null, b: null };
const man = (who) => ({ who, pos: V3(), vel: V3(), yaw: 0, ground: true, on: null, carry: null, safe: V3(), r: MOVE.r, h: MOVE.h, want: { x: 0, z: 0 }, far: false, out: 0, look: null, safeT: 0, snaps: [], off: 1e9, press: {}, frozen: false, held: false, speed: 1, pull: null, lift: 0, air: 0, jumped: false, jump: false, early: 0, leapt: 0, asked: -9, hold: false, hover: 0, hov: 0, hovers: true, twirl: 0, tw: 0, slide: null, slid: 0 });
const P = { a: man('a'), b: man('b') };
const host = () => S.mode !== 'room' || NET.host, mine = (w) => S.mode !== 'room' || S.me === w, moves = (w) => !P[w].far && (S.mode !== 'solo' || S.active === w);

// ---------- events: in one order for both. The host keeps a list, so after a broken line nothing is missing
let seq = 0, seen = 0, rid = 0, LOG = [], ASK = [], QUEUE = [], ON = {}, KEYSV = {}, WATCH = {};
const evReset = () => { seq = seen = rid = 0; S.rid = 0; LOG = []; ASK = []; QUEUE = []; ON = {}; KEYSV = {}; WATCH = {}; };
const order = (n, d, r) => { const m = { t: 'e', i: ++seq, n, d, r, g: S.n }; LOG.push(m); NET.send(m); QUEUE.push([n, d]); };
const emit = (n, d) => { if (S.mode !== 'room') { QUEUE.push([n, d]); return; } if (NET.host) order(n, d); else { const m = { t: 'E', r: ++rid, n, d, g: S.n }; ASK.push(m); NET.send(m); } };
const run = (f, ...a) => { try { return f.apply(S.level, a); } catch (e) { if (S.err++ < 5) console.error('TINY TEAM level', e); return undefined; } };
const flush = () => { for (let i = 0; QUEUE.length && i < 200; i++) { const [n, d] = QUEUE.shift(); if (n === '_set') { KEYSV[d.k] = d.v; for (const f of WATCH[d.k] || []) run(f, d.v); continue; } for (const f of ON[n] || []) run(f, d); } };

// ---------- G: what a level sees
let RND = 1, SID = 0; const rnd = () => { RND = (RND + 0x6D2B79F5) | 0; let t = Math.imul(RND ^ (RND >>> 15), 1 | RND); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const SHADE = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }), box3 = new THREE.Box3(), v1 = V3(), v2 = V3(), v3 = V3(), v4 = V3(), TOLD = {}, BOT = {}, VIEW0 = { dist: 6.4, pitch: 0.36, high: 1.3, fov: 0 };
const where = (at) => { const q = at && (at.pos || at.position || at); return q ? { x: num(q.x, 2), y: num(q.y, 2), z: num(q.z, 2) } : {}; };
const newFor = (who, html) => { if (html && S.mode === 'solo' && who !== S.active) HUD.nudge(S.active, true); };
const G = { DAY, THREE, E, W, P, FIG, S, HUD, NET, fx: FX, sfx, snd: SND, MOVE, WHO, PALETTE, mat: toyMaterial, paint, roundBox, applyToy, sign: makeSign, dress, get mag() { return NIGHT.mag; }, root: new THREE.Group(), data: {}, items: [], zones: [], named: [], later: [], _gates: [], _duels: [], _mv: [], _veil: [], quiet: false, deep: -6, view: { ...VIEW0 },
  get me() { return S.mode === 'room' ? S.me : 'ab'; }, get active() { return S.active; }, get mode() { return S.mode; }, get host() { return host(); }, get left() { return S.left; }, get T() { return S.T; }, get level() { return S.level; }, get names() { return S.names; }, get playing() { return S.phase === 'play'; }, other, mine, moves,
  // chance: the same on both devices, as long as both ask in the same order (in build, in start, inside events)
  rnd: (a = 0, b = 1) => a + rnd() * (b - a), pick: (l) => l[Math.floor(rnd() * l.length)], shuffle(l) { l = l.slice(); for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; },
  // events, shared values, later
  emit, on(n, f) { (ON[n] = ON[n] || []).push(f); }, set(k, v) { emit('_set', { k, v }); }, get: (k) => KEYSV[k], watch(k, f) { (WATCH[k] = WATCH[k] || []).push(f); }, after(s, f) { G.later.push({ t: S.T + s, f }); },
  // solids: every one is a mesh (mesh.solid = its body). x, z = the middle, y = its foot
  add(o) { G.root.add(o); return o; }, box: (o) => solid('box', o), cyl: (o) => solid('cyl', o), ramp: (o) => solid('ramp', o),
  // the shadow of a model from a few simple shapes instead of its thousands of triangles: solids = [{ t: 'box' | 'cyl', x, y, z, w, h, d, r, yaw }] in the model's own metres (parts.js gives them)
  shade(m, solids = m.userData.solids || [], k = 1 / (m.scale.x || 1)) { m.traverse((o) => { o.castShadow = false; o.userData.noCast = true; }); if (!solids.length) return m; const g = solids.map((s) => { const q = s.t === 'cyl' ? new THREE.CylinderGeometry(s.r, s.r, s.h, 12) : new THREE.BoxGeometry(s.w, s.h, s.d); if (s.yaw) q.rotateY(s.yaw); return q.translate(s.x || 0, (s.y || 0) + s.h / 2, s.z || 0); }), c = new THREE.Mesh(g.length > 1 ? mergeGeometries(g) : g[0], SHADE); c.scale.setScalar(k); c.castShadow = true; c.receiveShadow = false; m.add(c); return m; },
  // only decoration, not solid: when it comes between the lens and him it is not drawn in his picture (solid things stop the lens by themselves)
  veil(m) { m.updateWorldMatrix(true, true); const b = box3.setFromObject(m), s = { kind: 'box', mesh: m, x: (b.min.x + b.max.x) / 2, y: b.min.y, z: (b.min.z + b.max.z) / 2, w: b.max.x - b.min.x, h: b.max.y - b.min.y, d: b.max.z - b.min.z, yaw: 0, c: 1, s: 0 }; G._veil.push(s); return m; },
  // a model of parts.js (or any with userData.solids) with its solid pieces: G.thing(part('cup'), { x, y, z, yaw, name }) -> the model; the pieces are in .bodies
  thing(m, o = {}) { const yaw = o.yaw || 0, c = Math.cos(yaw), n = Math.sin(yaw), { x = 0, y = 0, z = 0 } = o; m.position.set(x, y, z); m.rotation.y = yaw; G.root.add(m); if (o.cast !== 'full') G.shade(m, o.cast === false ? [] : undefined); m.bodies = (m.userData.solids || []).map((s) => { const b = solid(s.t === 'cyl' ? 'cyl' : 'box', { ...s, x: x + s.x * c + s.z * n, y: y + s.y, z: z - s.x * n + s.z * c, yaw: yaw + (s.yaw || 0), mesh: false, safe: o.safe, cam: o.cam ?? true }); if (o.name || m.userData.word) { b.word = o.name || m.userData.word; if (o.name !== '') G.named.push(b); } return b; }); return m; },
  mover(m, path) { const s = m.solid || body(m), p = path(S.T); s.path = path; W.place(s, p.x ?? s.x, p.y ?? s.y, p.z ?? s.z, p.yaw ?? s.yaw); G._mv.push(m); return m; },
  place(m, p) { const s = m.solid; if (s) W.place(s, p.x ?? s.x, p.y ?? s.y, p.z ?? s.z, p.yaw ?? s.yaw); m.position.set(p.x ?? m.position.x, p.y ?? m.position.y, p.z ?? m.position.z); if (p.yaw != null) m.rotation.y = p.yaw; },
  free(m) { if (m.solid) { W.remove(m.solid); G.named = G.named.filter((x) => x !== m); m.solid = null; } }, remove(m) { G.free(m); m.removeFromParent(); },
  // only one player sees it (null = both)
  only(who, o) { o.traverse((x) => { x.layers.set(who === 'a' ? 1 : who === 'b' ? 2 : 0); }); return o; },
  // private words, big words, a word over one half
  tell(who, html, o = {}) { TOLD[who] = html; HUD.card(who, 'tell', html, o.tag || '', o.warn ? 'warn' : ''); newFor(who, html); }, card(who, slot, html, tag = '', cls = '') { HUD.card(who, slot, html, tag, cls); newFor(who, html); },
  say(who, text, ms) { for (const w of who === 'ab' ? PEOPLE : [who]) HUD.say(w, text, ms); }, big(t, small = '', ms = 1300) { HUD.hush(); E.banner(t, small, ms); $('banner').style.fontSize = `min(${S.mode === 'split' ? 104 : 120}px, ${(112 / Math.max(6, t.length)).toFixed(1)}vw, 17vh)`; }, hot(who, k, on) { HUD.busy(who, k, on); },
  // points and time: they count once, on the host, however many devices call it
  points(n, at) { if (host() && S.phase === 'play') emit('_pt', { n, ...where(at) }); }, lose(s, at) { if (host() && S.phase === 'play') emit('_ls', { s, ...where(at) }); }, win() { if (host() && S.phase === 'play') finish(true); },
  // moving a player: only the device he belongs to does it, so call it from code that runs on both
  launch(w, high, dir = null, keep = 1) { const p = P[w]; if (p.far) return; p.vel.y = Math.sqrt(2 * MOVE.g * high); p.vel.x *= keep; p.vel.z *= keep; if (dir) { p.vel.x += dir.x || 0; p.vel.z += dir.z || 0; } p.ground = false; p.on = null; p.jumped = true; p.pull = null; },
  pull(w, to, o = {}) { const p = P[w]; if (!p.far) p.pull = { x: to.x, y: to.y, z: to.z, v: o.speed || 9, done: o.done }; },
  put(w, to, yaw) { const p = P[w]; p.pos.set(to.x, to.y || 0, to.z); p.vel.set(0, 0, 0); p.pull = null; if (yaw != null) p.yaw = yaw; p.ground = false; p.air = 1; p.safe.copy(p.pos); p.snaps.length = 0; if (FIG[w]) FIG[w].cut(); },
  twirl: (w) => twirl(w), back(w) { const p = P[w]; if (p.far || p.out || S.T - p.asked < 1) return; p.asked = S.T; emit('_out', { w }); }, freeze(w, on = true) { P[w].frozen = on; }, speed(w, k) { P[w].speed = k; },
  // his lens turns to a place and stays there while he walks (until null): { x, z, pitch, off, low } off = a little beside it (so he does not stand in front of it), low = on a phone on its side it looks up by this much, so the thing comes out from under the card. His own turning goes first for two seconds
  look(w, to = null) { CAMS[w].look = to; },
  // the ending of a level (ends.js): { secs, from, at, start(d), play(t, dt, cam) }. ONE wide picture for both, also in split screen, with its own lens; both devices show the same; one press goes on to the card; from the second time on it starts at `from`
  film(o) { S.reel = o; },
  pose(w, n) { FIG[w].pose = n || ''; }, act(w, n) { FIG[w].act(n); }, mood(w, n) { FIG[w].mood = n || ''; },
  near(w, o, r = 1.5) { const p = P[w].pos; if (o.solid) return W.near(o.solid, p.x, p.y + 0.7, p.z) < r; const q = o.pos || o.position || o; return Math.hypot(p.x - q.x, p.y - q.y, p.z - q.z) < r; },
  // side contests: both at the same thing, it is his who stands closer:  for (const w of G.nearer(x, z)) if (G.mine(w) && …)
  nearer(x, z) { const d = (w) => Math.hypot(P[w].pos.x - x, P[w].pos.z - z); return d('b') < d('a') ? ['b', 'a'] : ['a', 'b']; },
  item: (o) => makeItem(o), zone(o, f) { const z = { ...o, f, in: new Set(), what: o.what || 'player' }; G.zones.push(z); return z; }, gate: (o) => makeGate(G, o), wall: (o) => makeWall(G, o), duel: (o) => makeDuel(G, o),
  // a test bot: a list of places [{ x, z (or to: () => a place that moves), near, jump, power, grab, wait, until, hop }], done one after the other
  bot(w, l) { BOT[w] = l.map((x) => ({ ...x })); }, get botDone() { return !(BOT.a || []).length && !(BOT.b || []).length; } };
{ const st = E.step; E.step = (t, f) => st(Math.max(0, t), f); }   // (the first picture after a long load can come "before" the clock was started: a step back in time threw the lens millions of metres away, and it needed half a second to come back)
scene.add(G.root); window.TT = { G, E, S, P, W, IN, NET, HUD, WD, UI, THREE, FIG };

function solid(kind, o) {
  const s = { kind, n: ++SID, x: o.x || 0, y: o.y || 0, z: o.z || 0, w: o.w ?? 1, h: o.h ?? 1, d: o.d ?? o.w ?? 1, r: o.r ?? 0.5, yaw: o.yaw || 0, solid: o.solid !== false, cam: o.cam ?? (o.mesh === false ? false : undefined), safe: o.safe ?? (o.slide ? false : undefined), slide: o.slide }; let m = o.mesh;   // (an invisible wall does not stop the lens)
  if (m === false) m = new THREE.Object3D(); else if (!m) {
    let g; if (kind === 'cyl') { const R = s.r, b = Math.min(o.round ?? 0.16, R * 0.4, s.h * 0.4), l = [[0.001, 0], [R - b, 0], [R - b * 0.3, b * 0.3], [R, b], [R, s.h - b], [R - b * 0.3, s.h - b * 0.3], [R - b, s.h], [0.001, s.h]]; g = new THREE.LatheGeometry(l.map(([a, c]) => new THREE.Vector2(a, c)), o.seg || (R > 1 ? 32 : 20)); }
    else if (kind === 'ramp') { const w = s.w / 2, d = s.d / 2, h = s.h, q = [[-w, 0, -d], [w, 0, -d], [w, 0, d], [-w, 0, d], [-w, h, d], [w, h, d]], pos = []; for (const f of [[0, 4, 5, 1], [2, 5, 4, 3], [0, 3, 4], [1, 5, 2]]) for (let i = 1; i < f.length - 1; i++) pos.push(...q[f[0]], ...q[f[i]], ...q[f[i + 1]]); g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); }
    else g = roundBox(s.w, s.h, s.d, o.round ?? Math.min(0.22, Math.min(s.w, s.h, s.d) * 0.22));
    m = new THREE.Mesh(paint(g, o.color ?? 0xffd9a0), toyMaterial(o.look || 'plastic', { vertexColors: true })); }
  m.position.set(s.x, s.y, s.z); m.rotation.y = s.yaw; W.add(s); s.mesh = m; m.solid = s; if (o.name) { m.word = o.name; G.named.push(m); } if (m.isMesh && (s.w > 26 || s.d > 26 || s.r > 13)) m.userData.noCast = true; G.root.add(m); return m;
}
function body(m) { m.updateMatrixWorld(true); const yaw = m.rotation.y; m.rotation.y = 0; box3.setFromObject(m); m.rotation.y = yaw; const c = box3.getCenter(v1), z = box3.getSize(v2), s = W.add({ kind: 'box', n: ++SID, x: c.x, y: box3.min.y, z: c.z, w: z.x, h: z.y, d: z.z, yaw, solid: true }); s.dx = m.position.x - s.x; s.dy = m.position.y - s.y; s.dz = m.position.z - s.z; s.mesh = m; m.solid = s; if (!m.parent) G.root.add(m); return s; }

// ---------- things to carry: { id, word, mesh, x, y, z, weight: 1 | 2, r: half its width, h: its height }. Grab picks the nearest one up or puts it down; weight 2 needs both
function makeItem(o) {
  const m = o.mesh || new THREE.Mesh(paint(roundBox(0.7, 0.7, 0.7, 0.14), o.color ?? 0xff9130), toyMaterial('plastic', { vertexColors: true })); if (!m.parent) G.root.add(m); let { r, h } = o; if (r == null || h == null) { m.position.set(0, 0, 0); m.updateMatrixWorld(true); box3.setFromObject(m).getSize(v2); r = r ?? Math.max(v2.x, v2.z) / 2; h = h ?? v2.y; }
  const it = { id: o.id ?? `i${G.items.length}`, word: o.word || '', wordFor: o.wordFor || null, fly: null, mesh: m, weight: o.weight || 1, r, h, pos: V3(o.x || 0, o.y || 0, o.z || 0), home: V3(o.x || 0, o.y || 0, o.z || 0), yaw: o.yaw || 0, vy: 0, by: [], locked: false, rest: false, data: o.data || {}, on: null, get held() { return it.by.length > 0; }, get up() { return it.by.length >= it.weight; },
    // for code that runs on both devices: a new place · back to where it was · nobody may take it · seen or not
    set(x, y, z) { drop(it); it.fly = null; it.pos.set(x, y, z); it.vy = 0; it.rest = false; it.on = null; }, 
    // it flies: to a player (into his hands, when they are empty) or to a place. secs, high = how high the arc is
    to(p, secs = 0.45, high = 1.2, done = null) { drop(it); it.fly = { w: typeof p === 'string' ? p : null, p: typeof p === 'string' ? null : V3(p.x, p.y, p.z), from: it.pos.clone(), t: 0, secs, high, done }; it.rest = false; it.on = null; }, back() { it.set(it.home.x, it.home.y + 0.6, it.home.z); }, lock(on = true) { if (on) drop(it); it.locked = on; }, show(on) { m.visible = on; it.lock(!on); } };
  G.items.push(it); m.position.copy(it.pos); m.rotation.y = it.yaw; return it;
}
const drop = (it) => { for (const w of it.by) { P[w].carry = null; HUD.busy(w, 'grab', false); } it.by = []; };
const front = (p, d, o = v3) => o.set(p.pos.x + Math.sin(p.yaw) * d, p.pos.y, p.pos.z + Math.cos(p.yaw) * d);
// on the device of the one who pressed: what does he mean? Then an event for both
function doGrab(w) {
  const p = P[w], L = S.level; if (L && L.grab && run(L.grab, G, w) === true) return;
  if (p.carry) { const it = p.carry, q = front(p, 0.55 + it.r); let y = p.pos.y; const f = W.floor(q.x, y + 1.1, q.z, 0); if (!f || W.ray({ x: p.pos.x, y: y + 0.8, z: p.pos.z }, { x: Math.sin(p.yaw), y: 0, z: Math.cos(p.yaw) }, 0.6 + it.r, 0.05) < 0.5 + it.r) q.set(p.pos.x, 0, p.pos.z); else y = Math.max(f.y, y - 0.2); emit('_dr', { w, id: it.id, x: num(q.x), y: num(y + 0.35), z: num(q.z), a: num(p.yaw) }); return; }
  let b = null, bd = 1e9; const q = front(p, 0.45); for (const it of G.items) { if (it.locked || it.fly || !it.mesh.visible || (it.weight === 1 && it.held) || it.by.includes(w)) continue; const d = Math.hypot(it.pos.x - q.x, it.pos.z - q.z) - it.r, dy = Math.abs(it.pos.y - p.pos.y); if (d < (it.weight > 1 ? 1.1 : 0.75) && dy < 1.4 && d + dy * 0.3 < bd) { bd = d + dy * 0.3; b = it; } }
  if (b) emit('_gr', { w, id: b.id }); else twirl(w);
}
// nothing there to take: he twirls once round himself, on the ground and in the air (there it stops his fall for a moment, but lifts him no higher). Everything small around him flies away; a level hears it with G.on('twirl', ({ w, x, y, z }) => …) on both devices
function twirl(w) { const p = P[w]; if (p.far || p.out || p.pull || p.held || p.frozen || p.carry || p.tw > 0) return false; p.tw = 0.45; p.twirl++; if (!p.ground) p.vel.y = Math.max(p.vel.y, 0); emit('twirl', { w, ...where(p.pos) }); return true; }
function items(dt) {
  for (const it of G.items) {
    if (it.up) {
      it.rest = false; if (it.weight === 1) { const p = P[it.by[0]]; front(p, 0.42 + it.r * 0.8, v3); v3.y = FIG[p.who].y ?? p.pos.y; it.pos.x = v3.x; it.pos.z = v3.z; it.pos.y += (v3.y + 0.62 - it.pos.y) * Math.min(1, dt * 16); it.yaw = p.yaw; }
      else { const a = P.a.pos, b = P.b.pos; it.pos.set((a.x + b.x) / 2, it.pos.y + (Math.max(a.y, b.y) + 0.6 - it.pos.y) * Math.min(1, dt * 12), (a.z + b.z) / 2); it.yaw = Math.atan2(b.x - a.x, b.z - a.z); }
    } else if (it.fly) { const f = it.fly, q = f.w ? front(P[f.w], 0.42 + it.r * 0.8, v3).setY(P[f.w].pos.y + 0.62) : v3.copy(f.p), k = f.t = Math.min(1, f.t + dt / f.secs); it.pos.lerpVectors(f.from, q, k * k * (3 - 2 * k)); it.pos.y += Math.sin(Math.PI * k) * f.high; it.yaw += dt * 9 * (1 - k); if (k >= 1) { if (!f.end) { f.end = true; f.late = 0; if (f.done) run(f.done, it); if (f.w && host()) { if (!P[f.w].carry && !P[f.w].out) emit('_gr', { w: f.w, id: it.id }); else emit('_fl', { id: it.id }); } } f.late += dt; if (!f.w || f.late > 2) { it.fly = null; it.vy = 0; } } }
    else if (it.rest && it.on && it.on.path) { const s = it.on, a = s.ma || 0, c = Math.cos(a), n = Math.sin(a), dx = it.pos.x - s.x + s.mx, dz = it.pos.z - s.z + s.mz; it.pos.set(s.x + dx * c + dz * n, it.pos.y + s.my, s.z - dx * n + dz * c); it.yaw += a; }
    else if (!it.rest) { const y0 = it.pos.y; it.vy -= MOVE.g * dt; it.pos.y += it.vy * dt; const f = W.floor(it.pos.x, y0 + 0.2, it.pos.z, 0.05); if (f && it.pos.y <= f.y) { it.pos.y = f.y; it.vy = 0; it.rest = true; it.on = f.s; } else if (it.pos.y < G.deep) { it.vy = 0; it.pos.set(it.home.x, it.home.y + 1, it.home.z); } }
    else if (it.on && !W.S.includes(it.on)) it.rest = false;   // (what it lay on is gone)
    it.mesh.position.copy(it.pos); it.mesh.rotation.y = it.yaw; }
}
// two who carry something together stay within reach of each other (ALONE: the one who waits is pulled along)
// two carry one thing: they stay as far apart as it is wide. The partner on another device is seen a sixth of a second late, so there it is a soft pull (a stiff one makes both stand still)
function together(w, dt) { const it = P[w].carry; if (!it || it.weight < 2 || !it.up) return; const p = P[w].pos, q = P[other(w)].pos, L = 0.7 + it.r * 2, d = Math.hypot(p.x - q.x, p.z - q.z) || 1e-3, k = (d - L) / d * (S.mode === 'solo' && S.active === w ? 0 : P[other(w)].far ? 1 - Math.exp(-5 * dt) : 0.5); if (Math.abs(d - L) > 0.02) { p.x += (q.x - p.x) * k; p.z += (q.z - p.z) * k; } if (S.mode === 'solo' && S.active !== w) P[w].yaw = Math.atan2(q.x - p.x, q.z - p.z); }

// in a side contest both run to the same thing: closer than a small step, both are moved aside softly (every device moves its own), so one figure does not stand in the other. Never over an edge.
// Only there. In the levels two who meet at a button, a tray or a jump must both reach the exact place: with this on everywhere the bots lost 15 % of their points in L1 and could not finish L2
function aside(w, dt) {
  const p = P[w], o = P[other(w)]; if (S.phase !== 'play' || !G._duels.some((d) => d.on) || !p.ground || p.pull || p.held || p.frozen || o.out || o.pull || o.held || Math.abs(p.pos.y - o.pos.y) > 0.7) return;
  let x = p.pos.x - o.pos.x, z = p.pos.z - o.pos.z; const d = Math.hypot(x, z), R = 0.62; if (d >= R) return; if (d < 0.02) { x = w === 'a' ? 1 : -1; z = 0; } else { x /= d; z /= d; }
  const k = (R - d) * (1 - Math.exp(-9 * dt)) * 0.5, f = W.floor(p.pos.x + x * (k + 0.2), p.pos.y + 0.3, p.pos.z + z * (k + 0.2)); if (f && Math.abs(f.y - p.pos.y) < 0.35) { p.pos.x += x * k; p.pos.z += z * k; }
}

// ---------- the core's own events (the same on both devices)
function wire() {
  const on = G.on;
  on('_pt', (d) => { S.points += d.n; HUD.points(S.points, S.level.stars); if (d.x != null) popAt(`+${d.n}`, d, ''); sfx.star(0); }); on('_ls', (d) => { S.left = Math.max(0, S.left - d.s); if (d.x != null) popAt(`-${d.s} s`, d, 'bad'); });
  on('_gr', ({ w, id }) => { const it = G.items.find((x) => x.id === id), p = P[w]; if (!it || p.carry || it.locked || it.by.includes(w) || it.by.length >= it.weight) return; it.fly = null; it.by.push(w); p.carry = it; FIG[w].act('grab'); HUD.busy(w, 'grab', true); sfx.pick(); if (it.weight > 1 && !it.up) HUD.say(w, `Heavy! ${WHO[other(w)]} must help.`); if (S.level.took) run(S.level.took, G, w, it); });
  on('_fl', ({ id }) => { const it = G.items.find((q) => q.id === id); if (it) { it.fly = null; it.vy = 0; } }); on('_dr', ({ w, id, x, y, z, a }) => { const it = G.items.find((q) => q.id === id); if (!it || !it.by.includes(w)) return; const was = it.up; drop(it); if (it.weight === 1) { it.pos.set(x, y, z); it.yaw = a; } if (was) { it.vy = 0; it.rest = false; it.on = null; } FIG[w].act('throw'); if (was && S.level.dropped) run(S.level.dropped, G, w, it); });
  on('_pw', ({ w, on: o }) => { HUD.busy(w, 'power', o); if (S.level.power) run(S.level.power, G, w, o); }); on('_zn', ({ i, w, id }) => { const z = G.zones[i]; if (z && z.f) run(z.f, w || G.items.find((x) => x.id === id), z); });
  on('_ga', (d) => G._gates[d.id] && G._gates[d.id]._on(d)); on('_du', (d) => G._duels[d.id] && G._duels[d.id]._on(d)); on('_end', (d) => ending(d)); on('_sk', () => { if (S.film && S.phase === 'end') S.endT = 0; });
  on('_out', ({ w }) => { const p = P[w]; if (p.out) return; if (p.carry) { const it = p.carry; drop(it); it.back(); } FX.dust(v1.copy(p.pos).setY(Math.max(p.pos.y, G.deep + 1)), 1); p.out = 0.62; p.vel.set(0, 0, 0); p.pull = null; FIG[w].visible(false); sfx.pop(); if (S.level.fell) run(S.level.fell, G, w); });
}
// a wrong sentence comes back at one of the next gates
G._question = () => { const again = S.miss.find((q) => !q.back && S.asked - q.no > 1); if (again) { again.back = true; return again; } return window.FSQ ? window.FSQ.make(PACKS, packIds, { n: 3, count: S.asked }) : null; };
G._turn = () => (S.turn = other(S.turn)); G._answer = (q, ok) => { S.asked++; if (ok) S.ok++; else { q.no = S.asked; if (!S.miss.includes(q)) S.miss.push(q); } };
G._pause = (on) => { S.paused = on; }; G._score = (D) => HUD.duel(D); G._won = (w) => { S.wins = { ...S.wins, [w]: (S.wins[w] || 0) + 1 }; if (host()) store.set('tiny-wins', S.wins); };
const onScreen = (v, p) => { const q = v1.copy(p).project(v.cam); if (q.z > 1 || Math.abs(q.x) > 1.05 || Math.abs(q.y) > 1.05) return null; return { x: (q.x + 1) / 2 * v.rw, y: (1 - q.y) / 2 * v.rh }; };
function popAt(t, q, cls) { for (const v of VIEWS) { const s = onScreen(v, v4.set(q.x, q.y + 1.2, q.z)); if (s) HUD.pop(t, s.x + v.rx, s.y + v.ry, cls); } }

// ---------- the lenses: one, or two halves in split screen. Behind the player, turning slowly by itself; mouse or right thumb turns it; never inside a wall
const CAMS = {}; let VIEWS = [];
for (const w of PEOPLE) CAMS[w] = { who: w, cam: E.camera, own: null, yaw: 0, pitch: 0.36, free: 0, dist: 6, at: V3(), y: 0, glide: 0, from: V3(), to: V3(), rx: 0, ry: 0, rw: 1, rh: 1 };
function layout() {
  const split = S.mode === 'split' && !S.film, wide = innerWidth > innerHeight, l = split ? (wide ? [{ who: 'a', x: 0, y: 0, w: 0.5, h: 1 }, { who: 'b', x: 0.5, y: 0, w: 0.5, h: 1 }] : [{ who: 'a', x: 0, y: 0, w: 1, h: 0.5 }, { who: 'b', x: 0, y: 0.5, w: 1, h: 0.5 }]) : [{ who: S.mode === 'room' ? S.me : S.active, x: 0, y: 0, w: 1, h: 1 }];
  VIEWS = l.map((r) => { const v = CAMS[r.who]; v.rect = r; v.rx = r.x * innerWidth; v.ry = r.y * innerHeight; v.rw = r.w * innerWidth; v.rh = r.h * innerHeight; if (split && !v.own) { v.own = new THREE.PerspectiveCamera(52, 1, 0.1, 340); scene.add(v.own); } v.cam = split ? v.own : E.camera; v.cam.layers.set(0); if (!S.film) v.cam.layers.enable(r.who === 'a' ? 1 : 2); return v; }); if (split) E.camera.layers.enableAll();
  HUD.views(l, S.mode); HUD.keys(!IN.touch, S.mode === 'split' ? KEYS : { a: KEYS.a, b: KEYS.a }); IN.half = split ? (x, y) => ((wide ? x > innerWidth / 2 : y > innerHeight / 2) ? 'b' : 'a') : () => VIEWS[0].who; }
addEventListener('resize', () => { if (VIEWS.length) layout(); });
const LENSUP = V3(0, 1, 0);
function lens(v, rdt) {
  const p = P[v.who], i = IN[v.who], L = G.view, hv = !!p.carry && p.carry.weight > 1 && p.carry.up, up = v.rw < v.rh * 0.75, fov = L.fov || (up ? 64 : v.rw < v.rh * 1.1 ? 58 : 50), sp = Math.hypot(p.vel.x, p.vel.z);
  if (i.cx || i.cy) { v.yaw -= i.cx * 0.0062; v.pitch = cl(v.pitch + i.cy * 0.004, -0.12, 1.25); v.free = 1.8; } else v.free -= rdt;
  if (v.free <= 0 && !p.pull) { const d = turnTo(v.yaw, p.yaw); const to = v.look; if (to) v.yaw += turnTo(v.yaw, Math.atan2(to.x - p.pos.x, to.z - p.pos.z) + (to.off || 0)) * (1 - Math.exp(-2.6 * rdt)); else if (sp > 0.8 && Math.abs(d) < 2.5) v.yaw += cl(d, -1, 1) * 1.15 * Math.min(1, sp / 3) * rdt; const low = v.rh < 480 && G._gates.some((g) => g.state === 'ask' && !g.away) ? Math.min(L.pitch, 0.12) : to && to.pitch != null ? to.pitch : L.pitch;   /* (a phone on its side: the cards would lie over the words on the doors) */ v.pitch += (low - v.pitch) * (1 - Math.exp(-(low < L.pitch ? 3 : 1.4) * rdt)); }
  const ty = p.pos.y; v.y += (ty - v.y) * (1 - Math.exp(-(p.ground ? 9 : ty < v.y ? 7 : 2.6) * rdt)); if (Math.abs(ty - v.y) > 6) v.y = ty; v.at.set(p.pos.x, v.y + L.high, p.pos.z); if (v.glide > 0) { v.glide = Math.max(0, v.glide - rdt / 0.45); v.at.lerp(v.from, v.glide * v.glide * (3 - 2 * v.glide)); }
  // no room behind him: the lens climbs and looks down on him, until there is room
  const far = L.dist * (up ? 1.22 : 1) * (hv ? 1.15 : 1), dir = v2, room = (k) => { const a = Math.min(1.35, v.pitch + k), cp = Math.cos(a); dir.set(-Math.sin(v.yaw) * cp, Math.sin(a), -Math.cos(v.yaw) * cp); return W.ray(v.at, dir, far, 0.28) - 0.1; }, tight = Math.min(3.4, far * 0.6); v.lift = v.lift || 0; if (hv && v.lift < 0.34) v.lift = Math.min(0.34, v.lift + 0.6 * rdt); if (v.lift < 0.85 && room(v.lift) < tight) { let k = v.lift; while (k < 0.85 && room(k) < tight) k += 0.12; v.lift += Math.min(k - v.lift, 3.2 * rdt); } else if (v.lift > (hv ? 0.36 : 0) && room(Math.max(0, v.lift - 0.1)) > tight + 0.4) v.lift = Math.max(0, v.lift - 0.9 * rdt);
  if (v.lift > 0.7 && room(v.lift) < 2) { const y = v.yaw; let b = 0, bf = 2; const q = v.dist < 1.8 ? 6 : 2.4; for (const k of [0.4, -0.4, 0.9, -0.9, 1.5, -1.5, 2.2, -2.2, 3.1]) { v.yaw = y + k; const f = room(v.lift); if (f > bf + 0.3) { bf = f; b = k; } } v.yaw = y + cl(b, -q * rdt, q * rdt); }   // (still none: it goes round, quickly when it is right at his head)
  const free = Math.max(0.5, room(v.lift)); if (free < v.dist - 1.5) v.dist = free; v.dist += (free - v.dist) * (1 - Math.exp(-(free < v.dist ? 22 : 3) * rdt));
  v.to.copy(v.at).addScaledVector(dir, v.dist);
  // a wall right behind him: the lens would sit in his head. It goes up over him instead, as high as there is room, and looks down on him
  const near = Math.max(0, 2.3 - v.dist), over = near > 0 ? cl(W.ray(v.to, LENSUP, near + 0.5, 0.2) - 0.4, 0, near) : 0; v.to.y += over; v.down = cl(near / 1.6, 0, 1);
  const f = W.floor(v.to.x, v.to.y + 0.8, v.to.z, 0.1); if (f && v.to.y < f.y + 0.3) v.to.y = f.y + 0.3; v.cam.position.copy(v.to); E.shakeA = Math.max(0, E.shakeA - rdt * 1.5); if (E.shakeA > 0.01) { const s = E.shakeA * E.shakeA * 0.3; v.cam.position.x += (Math.random() - 0.5) * s; v.cam.position.y += (Math.random() - 0.5) * s; }
  v.cam.lookAt(v3.copy(v.at).addScaledVector(dir, -2.5 * (1 - v.down))); const low = v.look && v.look.low && v.rh < 480 && v.free <= 0 ? v.look.low : 0; v.tilt = (v.tilt || 0) + (low - (v.tilt || 0)) * (1 - Math.exp(-3 * rdt)); if (v.tilt > 0.002) v.cam.rotateX(v.tilt); const as = v.rw / v.rh; if (Math.abs(v.cam.fov - fov) > 0.01 || Math.abs(v.cam.aspect - as) > 0.001) { v.cam.fov = fov; v.cam.aspect = as; v.cam.updateProjectionMatrix(); }
}
const cut = () => { for (const w of PEOPLE) { const v = CAMS[w]; v.yaw = P[w].yaw; v.pitch = G.view.pitch; v.y = P[w].pos.y; v.free = 0; v.look = null; v.tilt = 0; v.lift = 0; v.dist = G.view.dist; v.glide = 0; } };
// the picture: in split screen the same scene twice into the two halves, each with its own sun shadow and its own private things
{ const R0 = renderer.render.bind(renderer), sz = new THREE.Vector2(), ax = V3(), ay = V3(), at = V3(), sunAt = (q) => { ax.set(E.sunDir.z, 0, -E.sunDir.x).normalize(); ay.crossVectors(E.sunDir, ax); const t = 34 / E.sun.shadow.mapSize.x, a = q.dot(ax), b = q.dot(ay); at.copy(q).addScaledVector(ax, Math.round(a / t) * t - a).addScaledVector(ay, Math.round(b / t) * t - b); E.sun.position.copy(at).addScaledVector(E.sunDir, 80); E.sun.target.position.copy(at); E.sun.updateMatrixWorld(); E.sun.target.updateMatrixWorld(); }, mid = V3();   // (whole steps of the shadow picture: its edges stand still while he runs)
  // what does not stop the lens (cam: false, a gate's beam, G.veil) and is just between it and him is not drawn in his picture, nor is his partner when he stands right before the lens (or near it and just in front of him). Nor is he himself while the lens is at his head (his back to a wall). Their shadows stay
  const HID = [], dv = V3(), ghost = (o) => o.traverse((m) => { if (m.isMesh && m.material !== SHADE) { HID.push([m, m.material]); m.material = SHADE; } });
  const veil = (cam, w) => { const v = CAMS[w], o = other(w), d = cam.position.distanceTo(dv.copy(P[o].pos).setY(P[o].pos.y + 0.8)); v4.copy(dv).sub(cam.position); dv.copy(P[w].pos); dv.y += 0.9; dv.sub(cam.position); const L = dv.length(); dv.divideScalar(L); const t = v4.dot(dv), k = v.hid ? 1.25 : 1; v.hid = (d < 1.9 * k || (d < 4.6 * k && t > 0 && t < L - 1.2 && v4.addScaledVector(dv, -t).length() < 0.55 * k)) && FIG[o].root.visible; if (v.hid) FIG[o].ghost(true); v.close = L < (v.close ? 1.9 : 1.6); if (v.close) FIG[w].ghost(true); for (const l of [W.S, G._veil]) for (const s of l) if ((s.cam === false || l !== W.S) && s.mesh && s.mesh.visible && (W.hits(s, cam.position, dv, L - 0.5, 0.25) || W.near(s, cam.position.x, cam.position.y, cam.position.z) < 0.3)) ghost(s.mesh); /* (the second one: the lens itself is inside of it, then the line does not enter it any more) */ }, unveil = () => { while (HID.length) { const [m, a] = HID.pop(); m.material = a; } for (const w of PEOPLE) FIG[w].ghost(false); };
  renderer.render = (sc, cam) => {
    if (sc !== scene || cam !== E.camera || S.mode !== 'split' || S.phase === 'menu' || S.phase === 'map' || VIEWS.length < 2 || E.whole) { if (sc === scene && cam === E.camera && (S.mode !== 'split' || S.film) && S.level && VIEWS.length && !E.whole) { sunAt(S.film ? S.film.at : P[VIEWS[0].who].pos); for (const w of PEOPLE) FIG[w].choose(cam); if (!S.film) veil(cam, VIEWS[0].who); } R0(sc, cam); unveil(); return; }
    const auto = renderer.shadowMap.autoUpdate, near = P.a.pos.distanceTo(P.b.pos) < 15; mid.addVectors(P.a.pos, P.b.pos).multiplyScalar(0.5); let first = true;   // (close together: one shadow picture for both halves)
    const rt = renderer.getRenderTarget(); if (rt) sz.set(rt.width, rt.height); else renderer.getSize(sz);
    for (const v of VIEWS) { const r = v.rect, x = Math.round(r.x * sz.x), w = Math.round(r.w * sz.x), h = Math.round(r.h * sz.y), y = Math.round((1 - r.y - r.h) * sz.y); if (!near || first) sunAt(near ? mid : P[v.who].pos); renderer.shadowMap.autoUpdate = auto && (first || !near); first = false; for (const w of PEOPLE) FIG[w].choose(v.cam); if (rt) { rt.viewport.set(x, y, w, h); rt.scissor.set(x, y, w, h); rt.scissorTest = true; renderer.setRenderTarget(rt); } else { renderer.setViewport(x, rt ? y : sz.y - y - h, w, h); renderer.setScissor(x, sz.y - y - h, w, h); renderer.setScissorTest(true); } veil(v.cam, v.who); R0(sc, v.cam); unveil(); }
    if (rt) { rt.viewport.set(0, 0, rt.width, rt.height); rt.scissor.set(0, 0, rt.width, rt.height); rt.scissorTest = false; renderer.setRenderTarget(rt); } else { renderer.setViewport(0, 0, sz.x, sz.y); renderer.setScissorTest(false); } renderer.shadowMap.autoUpdate = auto; }; }

// ---------- one player, one picture
function player(w, dt) {
  const p = P[w], i = IN[w]; if (p.out) { p.want.x = p.want.z = 0; p.out = Math.max(0, p.out - dt); if (!p.out) { if (!p.far) { p.pos.copy(p.safe); p.pos.y += 0.35; p.vel.set(0, 0, 0); p.ground = false; p.air = 1; } p.snaps.length = 0; FIG[w].cut(); FIG[w].visible(true); } return; }
  if (p.held && S.film) return;   // (in the film he stands on his mark: ends.js)
  if (p.far && !S.film) { remote(p, dt); return; } const b = BOT[w] && BOT[w][0], on = (b || moves(w)) && S.phase === 'play' && !p.frozen, k = p.press; let x = 0, z = 0;
  if (!on) i.jump = i.power = i.grab = false; else if (b) { bot(w, b, dt); x = b.vx; z = b.vz; } else { const c = CAMS[w], s = Math.sin(c.yaw), n = Math.cos(c.yaw); x = s * i.y - n * i.x; z = n * i.y + s * i.x; }
  const heavy = p.carry && p.carry.weight > 1; if (heavy && !p.carry.up) x = z = 0; p.want.x = x; p.want.z = z; p.hold = i.jump && !heavy; if (p.tw > 0) p.tw = Math.max(0, p.tw - dt); if (i.jump && !k.jump && !heavy) p.jump = true; if (i.power !== !!k.power) emit('_pw', { w, on: i.power }); if (i.grab && !k.grab) doGrab(w); k.jump = i.jump; k.power = i.power; k.grab = i.grab;
  const leapt = p.leapt, sp = p.speed; if (heavy) p.speed *= 0.65; W.step(p, p.want, dt); p.speed = sp; if (p.leapt > leapt) { FX.dust(v1.copy(p.pos), 0.35); sfx.step && sfx.step(); } if (p.landed > 6) { FX.dust(v1.copy(p.pos), cl(p.landed / 14, 0.3, 0.9)); if (p.landed > 9) sfx.thud(); }
  if (Math.hypot(x, z) > 0.1 && !p.pull) p.yaw += cl(turnTo(p.yaw, Math.atan2(x, z)), -13 * dt, 13 * dt); together(w, dt); aside(w, dt);
  // the last safe place: still ground on all sides, on something that does not move
  if (p.ground && p.on && !p.on.path && p.on.safe !== false) { p.safeT += dt; if (p.safeT > 0.25) { p.safeT = 0; if ([[0.6, 0], [-0.6, 0], [0, 0.6], [0, -0.6]].every(([a, c]) => { const f = W.floor(p.pos.x + a, p.pos.y + 0.3, p.pos.z + c); return f && Math.abs(f.y - p.pos.y) < 0.35 && !f.s.path && f.s.safe !== false; })) p.safe.copy(p.pos); } } else p.safeT = 0;
  if (p.pos.y < G.deep) G.back(w);
}
function bot(w, b, dt) {
  const p = P[w], i = IN[w], to = b.to ? b.to() : b, dx = (to.x ?? p.pos.x) - p.pos.x, dz = (to.z ?? p.pos.z) - p.pos.z, d = Math.hypot(dx, dz); b.t = (b.t || 0) + dt; i.jump = i.power = i.grab = false; b.vx = b.vz = 0;
  if (d > (b.near ?? 0.25) && !b.there) { const k = Math.min(1, d / 0.5); b.vx = dx / d * k; b.vz = dz / d * k; if (b.hop && Math.floor(b.t / 0.4) % 2) i.jump = true; if (b.hover) { const f = p.ground ? W.floor(p.pos.x + dx / d * 0.5, p.pos.y + 0.3, p.pos.z + dz / d * 0.5) : null; i.jump = p.ground ? !f || f.y < p.pos.y - 0.6 : true; }   /* (over a hole: he jumps at the edge and holds JUMP) */
    if (b.slip > 0) { b.slip -= dt; const e = b.side; b.vx = (dz * e - dx * 0.35) / d; b.vz = (-dx * e - dz * 0.35) / d; b.pt = 0; b.px = p.pos.x; b.pz = p.pos.z; } else if ((b.pt = (b.pt || 0) + dt) > 0.4) { if (b.px != null && Math.hypot(p.pos.x - b.px, p.pos.z - b.pz) < 0.4 && d > 0.6) { b.n = (b.n || 0) + 1; b.side = b.n % 2 ? 1 : -1; b.slip = 0.3 + 0.3 * b.n; } b.pt = 0; b.px = p.pos.x; b.pz = p.pos.z; }   // (something in the way: it steps aside, left and right in turn, a little further every time)
    if (b.t > (b.max ?? 12)) { b.there = true; S.botLate = (S.botLate || 0) + 1; } return; }
  b.there = true; b.s = (b.s || 0) + dt; if (b.s < 0.12) { i.jump = !!b.jump; i.power = !!b.power; i.grab = !!b.grab; } else if (b.s < (b.wait || 0.2)) i.power = b.power === 'hold'; else if (!b.until || b.until()) BOT[w].shift(); }
// the partner on the other device: his places come 15 times a second and are shown a tenth of a second late, so he glides. On something that moves he stands where it is here
const onIt = (n) => (n == null ? null : W.S.find((s) => s.n === n)), world = (q, o) => { const m = onIt(q.o); if (!m) return o.set(q.x, q.y, q.z); return o.set(m.x + q.x * m.c + q.z * m.s, m.y + q.y, m.z - q.x * m.s + q.z * m.c); };
function remote(p, dt) {
  const L = p.snaps; if (!L.length) return; const t = performance.now() / 1000 - p.off - 0.1; while (L.length > 2 && L[1].s <= t) L.shift(); const a = L[0], b = L[1] || a, k = b.s > a.s ? cl((t - a.s) / (b.s - a.s), 0, 1.6) : 0, to = world(a, v1).lerp(world(b, v2), k);
  if (to.distanceTo(p.pos) > 4) { p.pos.copy(to); FIG[p.who].cut(); } else p.pos.lerp(to, 1 - Math.exp(-30 * Math.max(dt, 1e-3))); p.vel.set(b.u, b.w, b.v); p.yaw += turnTo(p.yaw, a.a + turnTo(a.a, b.a) * k) * Math.min(1, dt * 18); p.ground = !!(b.f & 1); p.on = onIt(b.o); p.hover = b.h || 0; p.twirl = b.t2 || 0; p.slide = b.l ?? null; p.want.x = b.u; p.want.z = b.v;
}

// ---------- the figures and the small round shadow under them
const cams = [], look = { a: V3(), b: V3() };
function figures(dt, rdt) {
  cams.length = 0; for (const v of VIEWS) cams.push(v.cam);
  for (const w of PEOPLE) { const p = P[w], o = P[other(w)], sp = Math.hypot(p.vel.x, p.vel.z), dx = o.pos.x - p.pos.x, dz = o.pos.z - p.pos.z, d = Math.hypot(dx, dz); let l = p.look; if (!l && sp < 0.5 && d < 7 && d > 0.6 && !o.out && Math.cos(turnTo(p.yaw, Math.atan2(dx, dz))) > 0.1) l = look[w].copy(o.pos).setY(o.pos.y + 1.2);
    FIG[w].update(dt, { pos: p.pos, yaw: p.yaw, vx: p.vel.x, vz: p.vel.z, ground: p.ground, vy: p.vel.y, carry: p.carry ? 1 : 0, look: l, hold: sp < 0.3 ? 0.7 : 0, cams }); const g = W.floor(p.pos.x, p.pos.y + 0.2, p.pos.z, 0.2), n = w === 'a' ? 0 : 1; if (g && !p.out) BL.set(n, p.pos.x, g.y, p.pos.z, 0.55, p.pos.y - g.y); else BL.hide(n); }
  for (let i = 0; i < 38; i++) { const it = G.items[i], g = it && it.mesh.visible && !it.rest ? W.floor(it.pos.x, it.pos.y + 0.1, it.pos.z) : null; if (g) BL.set(i + 2, it.pos.x, g.y, it.pos.z, it.r * 1.15, it.pos.y - g.y); else BL.hide(i + 2); } }

// ---------- the word of the thing beside him: after one second
const LAB = { a: { m: null, t: 0 }, b: { m: null, t: 0 } };
function labels(rdt) {
  for (const v of VIEWS) { const w = v.who, p = P[w], L = LAB[w]; let b = null, bd = 1.1;
    if (S.phase === 'play' && !G.quiet && !G._gates.some((g) => g.state === 'ask' && !g.away)) { for (const it of G.items) { if (!it.word || !it.mesh.visible || (it.wordFor && it.wordFor !== w)) continue; const d = p.carry === it ? 0.05 : Math.hypot(it.pos.x - p.pos.x, it.pos.z - p.pos.z) - it.r + Math.max(0, Math.abs(it.pos.y - p.pos.y) - 1) * 2; if (d < bd) { bd = d; b = it; } } if (!b) for (const m of G.named) { const d = W.near(m.solid, p.pos.x, p.pos.y + 0.7, p.pos.z); if (d < bd) { bd = d; b = m; } } }
    if (b !== L.m) { L.m = b; L.t = 0; } else L.t += rdt; let s = null; if (b && L.t > 1) { const q = b.solid; if (q) { if (q.w > 5 || q.d > 5 || q.r > 2.5) v4.set(p.pos.x, p.pos.y + 2.1, p.pos.z); else v4.set(q.x, Math.min(q.y + q.h, p.pos.y + 3) + 0.25, q.z); } else v4.set(b.pos.x, b.pos.y + b.h + 0.25, b.pos.z); s = onScreen(v, v4); if (s) { s.x = cl(s.x, 60, v.rw - 60); s.y = cl(s.y, 100, v.rh - 30); } }
    HUD.label(w, s ? b.word : '', s ? s.x : 0, s ? s.y : 0); } }

// ---------- a level
const zoneIn = (z, q, h, e = 0) => { const y = z.y || 0; if (q.y + h <= y || q.y >= y + (z.h || 3)) return false; const dx = q.x - z.x, dz = q.z - z.z; if (z.r) return Math.hypot(dx, dz) < z.r + e; const c = Math.cos(z.yaw || 0), s = Math.sin(z.yaw || 0); return Math.abs(dx * c - dz * s) < z.w / 2 + e && Math.abs(dx * s + dz * c) < z.d / 2 + e; };
// a player's zone is watched on his own device, a thing's zone on the host; the event reaches both
function zones() { G.zones.forEach((z, i) => { if (z.what === 'item') { for (const it of G.items) { const y = it.mesh.visible && !it.held && zoneIn(z, it.pos, 0.2, it.weight > 1 ? it.r : 0); /* (a thing for two counts as soon as it touches: ALONE the partner comes behind, so it is put down at the edge) */ if (!y) z.in.delete(it); else if (!z.in.has(it)) { z.in.add(it); if (host()) emit('_zn', { i, id: it.id }); } } return; } for (const w of PEOPLE) { const y = !P[w].out && zoneIn(z, P[w].pos, 0.7); if (!y) z.in.delete(w); else if (!z.in.has(w)) { z.in.add(w); if (!P[w].far) emit('_zn', { i, w }); } } }); }
function clearLevel() {
  S.reel = null; if (S.film) { S.film = null; layout(); E.camera.layers.enableAll(); } NIGHT.close(); if (START) { START.close(); START = null; } if (day) { DAY.close(); day = false; }
  // every picture of the level leaves the graphics chip, also one that a level file keeps for the next time (it is sent there again when it is drawn again): else an evening of eight levels fills a phone
  const pics = new Set(), all = new Set([...Object.values(LIGHT), ...Object.values(LIGHT2)].map((u) => u && u.value)), pic = (t) => { if (t && t.isTexture && !t.isRenderTargetTexture && !all.has(t)) pics.add(t); };   // (all = the pictures of the light itself: every room uses them)
  G.root.traverse((o) => { if (o.geometry && !o.userData.shared) o.geometry.dispose(); for (const m of [].concat(o.material || [])) { pic(m.map); pic(m.alphaMap); for (const U of [m.uniforms, m.userData.U]) if (U) for (const k in U) pic(U[k] && U[k].value); if (m.map && m.map.isCanvasTexture && (m.isMeshBasicMaterial || o.userData.own)) m.dispose(); } }); for (const t of pics) t.dispose(); G.root.clear(); W.clear(); SID = 0; Object.assign(G, { _gates: [], _duels: [], _mv: [], _veil: [], quiet: false, items: [], zones: [], named: [], later: [], deep: -6, view: { ...VIEW0 }, data: {} }); HUD.clear(); FX.clear(); evReset(); TOLD.a = TOLD.b = null; BOT.a = BOT.b = null;
  for (const w of PEOPLE) { Object.assign(P[w], man(w), { far: S.mode === 'room' && S.me !== w }); if (FIG[w]) { FIG[w].pose = FIG[w].mood = ''; FIG[w].visible(true); } } }
function card(D) { const c = $('ttCard'); c.querySelector('.kicker').textContent = `LEVEL ${LEVELS.findIndex((x) => x.level === D) + 1}`; c.querySelector('h2').textContent = D.name; c.querySelector('.pw').innerHTML = PEOPLE.map((w) => `<div><em style="background-image:url(${FACE[w]})"></em>${esc(S.names[w])}<span>${D.powers[w].icon || ''}${esc(D.powers[w].name)}</span></div>`).join(''); c.querySelector('.how').textContent = D.how || ''; c.classList.remove('hidden'); }
const movers = () => { for (const m of G._mv) { const s = m.solid; if (s) { m.position.set(s.x + (s.dx || 0), s.y + (s.dy || 0), s.z + (s.dz || 0)); m.rotation.y = s.yaw; } } };
// the level drawn once with nothing hidden, still behind its card: a thing that shows up in the middle of the game does not make the picture wait then (the first level of an evening gets the long way, E.warm)
function whole() { const L = []; scene.traverse((o) => { if (o.userData.noWarm) return; if (!o.visible) { L.push(o, 0); o.visible = true; } if (o.frustumCulled) { L.push(o, 1); o.frustumCulled = false; } }); E.whole = true; E.camera.layers.enableAll(); if (E.post && E.post.GFX) E.post.GFX.t = 0; try { E.draw(); } catch (e) { console.warn('whole', e); } for (let i = 0; i < L.length; i += 2) L[i][L[i + 1] ? 'frustumCulled' : 'visible'] = !!L[i + 1]; E.whole = false; layout(); if (E.post && E.post.GFX) E.post.GFX.t = 0; }
// the host opens a level for both. Everybody builds it and says ready, then it starts for both
async function open(id, seed = Math.floor(Math.random() * 1e9), n = S.n + 1) {
  const L = LEVELS.find((x) => x.id === id && x.level); if (!L) { console.warn('no level', id); return; } const D = L.level; if (document.activeElement) document.activeElement.blur(); S.n = n; S.seed = seed; S.ready = S.ready === n ? n : 0; S.built = 0; if (S.mode === 'room' && NET.host) NET.send({ t: 'lv', id, seed, n, names: S.names });
  S.phase = 'build'; S.at = id; E.focus = 12; if (MAP) MAP.hide(); clearLevel(); RND = seed | 0; Object.assign(S, { level: D, turn: seed % 2 ? 'a' : 'b', T: 0, points: 0, paused: false, miss: [], ok: 0, asked: 0, end: null, err: 0, left: Math.round(D.time * (S.mode === 'solo' ? 1.5 : 1)) }); if (S.mode === 'solo') S.active = 'a';
  hideScreens(); IN.on = true; E.camTargetPos = null; if (D.sky) { day = true; DAY.open(...D.sky); } else { E.room(D.room); NIGHT.open({ room: D.room, area: D.area, ...(D.light || {}) }); }   /* (a planet says sky: ['diner1', { turn: 180, planet: [27, 23] }]) */ if (!FAST) card(D); const t0 = performance.now(); if (D.load) { E.hold = true; try { await D.load(G); } catch (e) { console.warn('load', e); } E.hold = HOLD; if (S.n !== n || S.phase !== 'build') return; } SND.music(id); wire(); HUD.powers(D.powers); run(D.build, G); const at = D.at || {}; for (const w of PEOPLE) { const q = at[w] || { x: w === 'a' ? 1 : -1, y: 0, z: 0 }; G.put(w, q, q.yaw ?? at.yaw ?? 0); P[w].ground = true; P[w].air = 0; } if (E.post && E.post.GFX) E.post.GFX.t = 0;   /* (new things get their shadows with the next picture) */ W.clock(0); movers(); layout(); cut(); HUD.last.p = null; HUD.points(0, D.stars); HUD.time(S.left); for (const v of VIEWS) lens(v, 0.016); items(0.016); figures(0.016, 0.016); NIGHT.update(0.016, P); HUD.show(true);
  if (!FAST) { const later = S.warm; try { E.hold = true; if (!S.warm) { E.whole = true; E.camera.layers.enableAll(); await shaders(true); await E.warm(); S.warm = true; } else await shaders(); } catch (e) { console.warn('warm', e); } E.whole = false; layout(); E.draw(); E.hold = HOLD; const kind = S.mode === 'split' ? 2 : 1; if (S.first !== kind) { S.first = kind; await HUD.first(); if (S.n !== n || S.phase !== 'build') return; } const rest = 2300 - (performance.now() - t0); if (rest > 0) await new Promise((r) => setTimeout(r, rest)); if (S.n !== n || S.phase !== 'build') return; if (later) whole(); }
  if (S.mode !== 'room') { go(); return; } S.built = n; if (!NET.host) NET.send({ t: 'rd', n }); else if (S.ready === n) both(); }
const both = () => { const m = { t: 'e', i: ++seq, n: '_go', g: S.n }; LOG.push(m); NET.send(m); go(); };
function go() { settle(); $('ttCard').classList.add('hidden'); S.phase = 'play'; if (S.level.start) run(S.level.start, G); if (!FAST) { G.big('GO!', S.mode === 'solo' ? (IN.touch ? 'Tap the face to swap' : 'TAB: be the other one') : '', 1100); sfx.whistle(); } }

function finish(won) { if (S.end || S.phase !== 'play') return; S.end = true; const bonus = won ? Math.round(S.left) * 2 : 0; emit('_end', { won, bonus, pts: S.points + bonus, left: Math.round(S.left), again: !!store.get('tiny-ends', {})[S.at] }); }
function ending(d) {
  S.end = d; S.phase = 'end'; S.points = d.pts; const st = d.stars = S.level.stars.filter((x) => d.pts >= x).length, id = LEVELS.find((x) => x.level === S.level).id; HUD.clear(); HUD.points(d.pts, S.level.stars); if (S.level.end) run(S.level.end, G); for (const w of PEOPLE) { const p = P[w]; p.want.x = p.want.z = 0; FIG[w].pose = ''; FIG[w].mood = st ? 'win' : 'sad'; }
  for (const v of VIEWS) { const p = P[v.who], room = (a) => W.ray(v1.set(p.pos.x, p.pos.y + 1.3, p.pos.z), v2.set(-Math.sin(a), 0.35, -Math.cos(a)).normalize(), 6, 0.28); v.last = [0.86, -0.86, 0.5, -0.5, 0].map((k) => p.yaw + k * Math.PI).find((a) => room(a) > 4.5) ?? v.yaw; }   // (at the end the lens goes round to his face, where there is room for it)
  if (st > (S.stars[id] || 0)) S.stars = { ...S.stars, [id]: st }; const own = store.get('tiny-stars', {}); if (st > (own[id] || 0)) store.set('tiny-stars', { ...own, [id]: st }); const best = store.get('tiny-best', {}); d.best = d.pts > (best[id] || 0); if (d.best) store.set('tiny-best', { ...best, [id]: d.pts });
  const F = S.reel && (d.won || (S.reel.always && st)) && (!FAST || QS.has('film')) ? S.reel : null; if (F) { S.film = F; F.t = F.t0 = d.again ? F.from || 0 : 0; HUD.show(false); layout(); run(F.start, d); store.set('tiny-ends', { ...store.get('tiny-ends', {}), [S.at]: 1 }); }
  SND.music(null, { fade: 0.5 }); SND.play(st ? 'win' : 'lose'); if (F) { S.endT = F.secs - F.t; return; } G.big(d.won ? 'YOU DID IT!' : "TIME'S UP!", '', 1500); if (st) { sfx.cheer(); for (const w of PEOPLE) FX.confetti(P[w].pos.clone().setY(P[w].pos.y + 2.4), 1, 26); } S.endT = FAST ? 0.4 : 2.3; }
// the ending: its own lens, after everything else has moved
function shoot(v, dt) { const F = S.film; F.t = Math.min(F.secs, F.t + dt); run(F.play, F.t, dt, v.cam, v.rw / v.rh); v.cam.updateMatrixWorld(); }
const onward = (e) => { const F = S.film; if (S.phase !== 'end' || !F || F.gone || F.t - F.t0 < (F.t0 ? 0.8 : 1.5) || e.repeat || (e.target && e.target.closest && e.target.closest('button, a'))) return; F.gone = true; emit('_sk', {}); }; addEventListener('pointerdown', onward); addEventListener('keydown', onward);
function result() {
  if (S.film) S.film.t = S.film.secs;
  const d = S.end, e = $('ttEnd'); S.phase = 'result'; HUD.show(false); IN.on = false; e.querySelector('.kicker').textContent = S.level.name; e.querySelector('h2').textContent = ['TRY AGAIN!', 'GOOD TEAM!', 'GREAT TEAM!', 'PERFECT TEAM!'][d.stars]; [...e.querySelectorAll('.stars i')].forEach((i, k) => { i.classList.toggle('on', k < d.stars); i.style.animationDelay = `${0.25 + k * 0.3}s`; }); e.querySelector('.score b').textContent = d.pts;
  e.querySelector('.tiles').innerHTML = [[`${S.ok}/${S.asked}`, 'right words'], [`+${d.bonus}`, 'for the time'], [S.level.stars[Math.min(2, d.stars)], d.stars < 3 ? 'for the next star' : 'three stars']].map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join(''); const m = S.miss.slice(0, 2); e.querySelector('.miss').innerHTML = m.length ? `<small>Learn these sentences</small>${m.map((q) => `${esc(q.before)}<b>${esc(q.right)}</b>${esc(q.after)}`.replace(/ ?\([^)]*\)/g, '')).join('<br>')}` : ''; e.classList.remove('hidden'); const n = S.n; for (let k = 0; k < d.stars; k++) setTimeout(() => { if (S.n === n) sfx.star(k); }, 300 + k * 300); }
const nextStep = (k) => { sfx.click(); if (S.mode === 'room' && !NET.host) { NET.send({ t: 'nx', k }); return; } if (k === 'again') open(S.at); else toMap(); };

// ---------- the van map (Coder 3's map.js); until it is there: a plain list
let MAP = null, GO = null; const LIST = { show(o) { const st = sum(o.stars); $('ttList').querySelector('.cards').innerHTML = LEVELS.filter((l) => l.level && (!l.test || QS.has('test'))).map((l) => { const n = o.stars[l.id] || 0, yes = st >= l.need; return `<button type="button" data-id="${l.id}"${yes ? '' : ' disabled'}>${esc(l.name)}<span class="stars">${[0, 1, 2].map((i) => `<i class="${i < n ? 'on' : ''}">${STAR}</i>`).join('')}</span>${yes ? '' : `<small>needs ${l.need} stars</small>`}</button>`; }).join(''); $('ttList').classList.remove('hidden'); } };
// a new scene: its first seconds say nothing about how fast this device is (the quality governor counts from the end of them)
let calm = 0; const settle = (s = 3) => { calm = performance.now() + s * 1000; }, still = () => { const g = PERF.gov; if (g && performance.now() < calm) g.n = g.f = g.j = 0; };
function toMap() {
  settle();   SND.music('map'); S.phase = 'map'; $('banner').hidden = true; GO = null; S.level = null; clearLevel(); HUD.show(false); hideScreens(); for (const w of PEOPLE) FIG[w].visible(false); for (let i = 0; i < 40; i++) BL.hide(i); IN.on = !!MAP; E.room('map'); E.camera.layers.enableAll(); E.snapCam(); if (S.mode === 'room' && NET.host) tellMap();
  if (!MAP) table(); (MAP || LIST).show({ stars: S.stars, wins: S.wins, at: S.at, mode: S.mode, me: S.mode === 'room' ? S.me : 'a' }); }
const tellMap = () => NET.send({ t: 'mp', stars: S.stars, wins: S.wins, at: S.at, names: S.names });
const onPlay = (id) => { if (S.phase === 'map' && host()) open(id); };

// ---------- two devices
let sendT = 0; const FARIN = { x: 0, y: 0, jump: false, power: false, grab: false };
function talk(rdt) {
  if (S.mode !== 'room') return; if ((savT -= rdt) < 0) { savT = 4; ROOM.save(); } NET.tick(); if (S.mode !== 'room') return; if (NET.state === 'quiet') { HUD.wait(`Waiting for ${NET.other || S.names[other(S.me)]}…`, NET.left); HUD.el.classList.add('play'); E.freeze = true; } else if (S.newHost) { HUD.wait(`${NET.other || S.names[other(S.me)]} is coming back…`); HUD.el.classList.add('play'); E.freeze = true; } sendT -= rdt; if (sendT > 0) return; sendT = Math.max(0, sendT + 1 / 15);
  if (S.phase === 'map') { if (NET.host) NET.send({ t: 'm', s: MAP ? MAP.state() : 0 }); else { const i = IN[S.me]; NET.send({ t: 'i', x: num(i.x, 2), y: num(i.y, 2), j: i.jump, p: i.power }); } return; }
  const p = P[S.me], q = { t: 'p', s: num(performance.now() / 1000), a: num(p.yaw), u: num(p.vel.x, 2), v: num(p.vel.z, 2), w: num(p.vel.y, 2), f: p.ground ? 1 : 0, q: FIG[S.me].pose }; if (p.hover) q.h = num(p.hover, 2); if (p.twirl) q.t2 = p.twirl; if (p.slide != null) q.l = num(p.slide, 2); let { x, y, z } = p.pos; if (p.on && p.on.path) { const s = p.on, dx = x - s.x, dz = z - s.z; x = dx * s.c - dz * s.s; z = dx * s.s + dz * s.c; y -= s.y; q.o = s.n; } q.x = num(x); q.y = num(y); q.z = num(z); if (NET.host && S.phase === 'play') { q.T = num(S.T); q.L = num(S.left, 2); } NET.send(q); }
// The room is remembered in this tab: after a reload (a finger that pulled the page down, a phone that ran out of memory) he comes back by himself. The one who made the room makes the same one again and opens the level they were in
let AGAIN = null, savT = 0; const KEY = 'tt2-room' + (QS.get('role') || ''), ROOM = { save() { if (S.mode !== 'room' || !NET.live || NET.kind === 'party') return; try { sessionStorage.setItem(KEY, JSON.stringify({ code: NET.code, name: NET.name, host: NET.host, lv: ['build', 'play', 'end'].includes(S.phase) ? S.at : '', at: Date.now() })); } catch (e) { /* private window */ } }, clear() { try { sessionStorage.removeItem(KEY); } catch (e) { /* private window */ } },
  get() { try { const r = JSON.parse(sessionStorage.getItem(KEY) || 'null'); return r && Date.now() - r.at < 60000 ? r : null; } catch (e) { return null; } } }; window.TT.room = ROOM.get(); addEventListener('pagehide', () => ROOM.save());
const LATE = []; NET.on.msg = (m) => { if (S.all) heard(m); else if (!/^(p|m|i)$/.test(m.t)) LATE.push(m); };   // (a level or the map called while this one still loads: heard when all is there)
function heard(m) {
  if (m.t === 'p') { const p = P[other(S.me)]; if (!p || !p.far) return; const d = performance.now() / 1000 - m.s; p.off = d < p.off ? d : p.off + (d - p.off) * 0.01; p.snaps.push(m); if (p.snaps.length > 12) p.snaps.shift(); FIG[p.who].pose = m.q || ''; if (m.T != null && !NET.host && S.phase === 'play') { const e = m.T - S.T; S.T += Math.abs(e) > 0.4 ? e : e * 0.12; if (Math.abs(m.L - S.left) > 0.25) S.left = m.L; } return; }
  if (m.t === 'E') { if (!NET.host || m.g !== S.n || m.r <= S.rid) return; S.rid = m.r; order(m.n, m.d, m.r); return; }
  if (m.t === 'e') { if (m.g !== S.n || m.i <= seen) return; seen = m.i; if (m.r) ASK = ASK.filter((x) => x.r !== m.r); if (m.n === '_go') go(); else QUEUE.push([m.n, m.d]); return; }
  if (S.newHost && (m.t === 'lv' || m.t === 'mp')) { S.newHost = false; E.freeze = false; HUD.wait(null); if (m.t === 'mp') HUD.show(false); }
  if (m.t === 'lv' && m.n === S.n) return;   // (said twice)
  if (m.t === 'lv') { S.names = m.names; HUD.names(S.names); open(m.id, m.seed, m.n); return; } if (m.t === 'rd') { S.ready = m.n; if (S.built === m.n) both(); return; }
  if (m.t === 'mp') { S.stars = m.stars; S.wins = m.wins; S.at = m.at; S.names = m.names; HUD.names(S.names); toMap(); return; } if (m.t === 'm') { if (MAP && m.s && S.phase === 'map') MAP.apply(m.s); return; } if (m.t === 'i') { Object.assign(FARIN, { x: m.x, y: m.y, jump: m.j, power: m.p }); return; }
  if (m.t === 'nx') { if (S.phase === 'result') nextStep(m.k); return; } if (m.t === 'pick') { onPlay(m.id); return; } if (m.t === 're') { if (!NET.host) return; if (S.phase === 'map') { if (m.ph !== 'map') tellMap(); } else if (m.g === S.n) { for (const x of LOG) if (x.i > m.i) NET.send(x); } else if (S.level) NET.send({ t: 'lv', id: S.at, seed: S.seed, n: S.n, names: S.names }); } }   // (back after a break: the events he missed, or the level or the map that was opened meanwhile)
NET.on.open = () => { S.mode = 'room'; S.me = NET.host ? 'a' : 'b'; S.names = NET.host ? { a: NET.name, b: NET.other } : { a: NET.other, b: NET.name }; HUD.names(S.names); hideScreens(); sfx.star(1); ROOM.save(); if (NET.host) S.n += Math.floor(Math.random() * 1e6); whenAll(() => { if (S.mode !== 'room') return; if (NET.host) { const l = (AGAIN && AGAIN.lv) || QS.get('level'); AGAIN = null; if (l) open(l); else toMap(); } }); };
NET.on.quiet = () => { sfx.aww(); }; NET.on.back = (fresh) => { E.freeze = false; HUD.wait(null); if (fresh && NET.host) { S.names.b = NET.other; HUD.names(S.names); if (['build', 'play', 'end'].includes(S.phase)) open(S.at); else toMap(); return; } if (!['build', 'play', 'end'].includes(S.phase)) HUD.show(false); if (!NET.host) { if (fresh) { S.newHost = true; ASK = []; NET.send({ t: 're', i: 0, g: -1, ph: '' }); return; }   /* (his page is new: wait until he opens the level or the map; if he did already and it went into the old line, he says it again) */  NET.send({ t: 're', i: seen, g: S.n, ph: S.phase }); if (S.phase === 'build' && S.built === S.n) NET.send({ t: 'rd', n: S.n }); for (const m of ASK) NET.send(m); } }; NET.on.error = (t) => { $('rErr').textContent = t; };
HUD.onAlone(() => { sfx.click(); NET.alone(); });
// he did not come back: the game goes on ALONE from where it stands
NET.on.lost = () => { S.newHost = false; ROOM.clear(); E.freeze = false; HUD.wait(null); if (S.mode !== 'room') { if (NET.kind === 'party') menu(); return; } S.mode = 'solo'; S.active = S.me; for (const w of PEOPLE) { P[w].far = false; P[w].vel.set(0, 0, 0); P[w].snaps.length = 0; } for (const m of ASK) QUEUE.push([m.n, m.d]); ASK = []; if (S.phase === 'build') open(S.at); else if (S.phase === 'play') { layout(); for (const g of G._gates) g._again(); E.banner('ALONE NOW', 'you can be both', 1800); S.left += 30; } else if (S.phase === 'map') toMap(); else if (S.phase !== 'end' && S.phase !== 'result') menu(); };

// ---------- the swap in ALONE
function swap() { if (S.mode !== 'solo' || S.phase !== 'play') return; const from = v4.copy(VIEWS[0].at), w = S.active = other(S.active); sfx.click(); layout(); const v = VIEWS[0]; v.from.copy(from); v.glide = 1; v.y = P[w].pos.y; HUD.nudge('a', false); HUD.nudge('b', false); P[other(w)].want.x = P[other(w)].want.z = 0; }
for (const w of PEOPLE) { HUD.V[w].swap.addEventListener('pointerdown', (e) => { e.preventDefault(); swap(); }); for (const k of ['jump', 'power', 'grab']) IN.button(HUD.V[w][k], k); }

// ---------- the frame
let tapT = 0, GOING = false;   // (tapT: the PLAY button of the map counts as this device's jump)
function frame(dt, rdt) {
  still();
  IN.read(S.mode === 'solo' ? [S.active] : S.mode === 'room' ? [S.me] : PEOPLE, S.mode === 'split'); if (tapT > 0) { tapT -= rdt; for (const w of S.mode === 'solo' ? [S.active] : S.mode === 'room' ? [S.me] : PEOPLE) IN[w].jump = true; } if (GOING !== (S.phase === 'play' || (S.phase === 'map' && !!MAP))) document.body.classList.toggle('tt-go', GOING = !GOING); if (IN.swap) { IN.swap = false; swap(); } talk(rdt); if (day) { if (S.phase !== 'menu') DAY.update(dt, [P.a.pos, P.b.pos]); } else WD.update(rdt); FX.update(dt); if (!day && (S.phase !== 'map' || !MAP)) NIGHT.update(rdt, S.phase === 'map' ? null : P);
  if (S.phase === 'map') { if (MAP) { MAP.update(dt, S.mode === 'room' ? (NET.host ? { [S.me]: IN[S.me], [other(S.me)]: FARIN } : null) : S.mode === 'split' ? { a: IN.a, b: IN.b } : { a: IN[S.active], b: FARIN }); if (GO) { const id = GO; GO = null; onPlay(id); } } /* (the level opens when the map is done with this picture: its lens would stay otherwise) */ else E.cam(V3(0, 3.4, -11), V3(0, 1, 0), 4, 50); return; }
  if (S.phase === 'menu') { idle(rdt); return; } const D = S.level; if (!D || S.phase === 'build') return; if (S.phase === 'play' || S.film) S.T += dt; if (S.phase === 'play' && !S.paused) S.left = Math.max(0, S.left - dt); W.clock(S.T); movers();
  for (const w of PEOPLE) player(w, dt); flush(); items(dt); if (S.phase === 'play') { zones(); for (const g of G._gates) g._tick(dt, rdt); for (const d of G._duels) d._tick(dt, rdt); for (let i = 0; i < G.later.length; i++) if (S.T >= G.later[i].t) run(G.later.splice(i--, 1)[0].f); if (D.update) run(D.update, G, dt); flush(); }
  if (S.phase === 'play') SND.mood({ beat: S.left < 30 ? 1 : 0.4 }); if (S.phase === 'end') { S.endT -= rdt; if (S.endT <= 0) result(); } if (S.phase !== 'play') for (const v of VIEWS) { v.yaw += turnTo(v.yaw, v.last ?? v.yaw) * (1 - Math.exp(-2.2 * rdt)); v.free = 1; } if (!S.film) for (const v of VIEWS) lens(v, rdt);
  figures(dt, rdt); if (D.draw) run(D.draw, G, rdt); if (S.film) shoot(VIEWS[0], rdt); labels(rdt); HUD.time(S.left); E.focusAt.copy(S.film ? S.film.at : P[VIEWS[0].who].pos); if (S.phase === 'play' && S.left <= 0 && host()) finish(false); }

// ---------- the menu: both stand on a table and look at you
const hideScreens = () => { for (const id of ['start', 'ttRoom', 'ttList', 'ttEnd', 'end', 'ttCard']) $(id).classList.add('hidden'); };
const table = () => { day = true; START = startScene(G, { DAY, low }); };
function idle(rdt) { if (START) START.idle(rdt, { P, FIG, BL }); }
function menu() { S.newHost = false; ROOM.clear(); SND.music('map'); if (NET.state !== 'off') NET.close(); S.mode = 'solo'; S.phase = 'menu'; E.focus = 12; S.level = null; if (MAP) MAP.hide(); clearLevel(); E.freeze = false; HUD.show(false); hideScreens(); IN.on = false; table(); E.camera.layers.enableAll(); E.camera.aspect = innerWidth / innerHeight; E.camera.updateProjectionMatrix(); E.snapCam(); renderStart(); $('start').classList.remove('hidden'); }
function renderStart() { const ps = packIds.map((id) => PACKS.find((p) => p.id === id)).filter(Boolean), label = (p) => (window.FugioPacks && window.FugioPacks.label ? window.FugioPacks.label(p) : p.level), n = sum(S.stars = store.get('tiny-stars', {})); $('packBtn').innerHTML = ps.length ? `<small>${esc(ps.map(label).join(' · '))} · change the words ›</small>${esc(ps.length > 1 ? `${ps.length} packages` : ps[0].title)}` : 'Choose the words ›'; $('bestLine').textContent = n ? `${n} ${n === 1 ? 'star' : 'stars'}` : ''; }
const begin = (mode) => whenAll(() => { S.mode = mode; S.active = 'a'; S.me = 'ab'; S.names = { a: 'Foxino', b: 'Rob' }; HUD.names(S.names); const l = QS.get('level'); if (l) open(l); else toMap(); });
$('oneBtn').onclick = () => { sfx.click(); begin('split'); }; $('aloneBtn').onclick = () => { sfx.click(); begin('solo'); }; $('playBtn').onclick = () => { sfx.click(); hideScreens(); $('ttRoom').classList.remove('hidden'); $('rHome').hidden = false; $('rHost').hidden = true; $('rErr').textContent = ''; $('rName').value = store.get('tiny-name', '') || store.get('tennis-name', '') || ''; };
const myName = () => { const n = $('rName').value.trim().replace(/\s+/g, ' ').slice(0, 12); if (n) store.set('tiny-name', n); else { $('rErr').textContent = 'Type your name first.'; $('rName').focus(); } return n; };
const myRoom = () => { $('rHome').hidden = true; $('rHost').hidden = false; $('rBig').textContent = NET.code.replace(/(\d{3})(\d{3})/, '$1 $2'); NET.qr($('rQr')); };
$('rCreate').onclick = async () => { const n = myName(); if (!n) return; $('rErr').textContent = ''; try { await NET.create(n); } catch (e) { $('rErr').textContent = e.message; return; } myRoom(); };
$('rJoin').onclick = () => { const n = myName(); if (!n) return; $('rErr').textContent = 'Going in…'; NET.join($('rCode').value, n); }; $('rCode').addEventListener('input', (e) => { const d = e.target.value.replace(/\D/g, '').slice(0, 6); e.target.value = d.length > 3 ? `${d.slice(0, 3)} ${d.slice(3)}` : d; }); $('rBack').onclick = () => { sfx.click(); menu(); };
$('ttList').addEventListener('click', (e) => { const b = e.target.closest('button[data-id]'); if (!b) return; sfx.click(); if (S.mode === 'room' && !NET.host) NET.send({ t: 'pick', id: b.dataset.id }); else onPlay(b.dataset.id); }); $('lBack').onclick = () => { sfx.click(); menu(); }; $('eNext').onclick = () => nextStep('next'); $('eAgain').onclick = () => nextStep('again');
$('packBtn').onclick = async () => { if (!window.FugioPacks) return; const ids = await window.FugioPacks.open(PACKS, packIds, { theme: 'gummy' }); if (ids && ids.length) { packIds = ids; store.set('tiny-packs', ids); renderStart(); } };
$('leaveBtn').onclick = () => { sfx.click(); if (S.phase === 'play' || S.phase === 'build' || S.phase === 'end') { if (S.mode === 'room' && !NET.host) menu(); else toMap(); return; } if (S.phase !== 'menu') { menu(); return; } if (/[?&]from=sports/.test(location.search)) { location.href = '/sports/'; return; } if (window.parent !== window) window.parent.postMessage({ fugio: 'leave' }, '*'); else location.href = '/'; };
{ const m = $('muteBtn'); m.classList.toggle('muted', isMuted()); m.onclick = () => { unlock(); setMuted(!isMuted()); m.classList.toggle('muted', isMuted()); }; }

// ---------- the start: first only what the start page needs (the two and their table). The levels and the map come behind it; who presses a button sooner sees the bar again until they are there
let there = null, hurry = null; const ALL = new Promise((r) => { there = r; }), HURRY = new Promise((r) => { hurry = r; }), LOAD = $('loading'), cover = (on) => LOAD.classList.toggle('gone', !on), quietly = (n) => (e) => { console[/fetch|loading|Importing a module/i.test(e.message || '') ? 'info' : 'error'](`TINY TEAM: ${n} is not there yet`, e.message, e.stack || ''); };
function whenAll(f) { if (S.all) { cover(false); f(); return; } cover(true); hurry(); ALL.then(() => { cover(false); f(); }); }
// a thing that is not shown yet, drawn once in small parts beside the picture: its shapes are on the graphics chip then, and the first look at it does not stop
async function unseen(root) {
  await prewarm(renderer, scene, E.camera, root, states()); const parts = root.children.slice(), was = parts.map((o) => o.visible);
  for (let i = 0; i < parts.length;) { const t = performance.now(), own = E.scene.children.filter((o) => !o.isLight && o.visible), old = [], hid = parts.map((o) => o.visible); E.whole = true; E.camera.layers.enableAll(); for (const o of own) o.visible = false; scene.add(root); for (const o of parts) o.visible = false;
    try { do { const o = parts[i++]; o.visible = true; o.traverse((q) => { if (!q.visible) { old.push(q, 0); q.visible = true; } if (q.frustumCulled) { old.push(q, 1); q.frustumCulled = false; } }); E.draw(); o.visible = false; } while (i < parts.length && performance.now() - t < 12); } catch (e) { console.warn('unseen', e); }
    for (let k = 0; k < old.length; k += 2) old[k][old[k + 1] ? 'frustumCulled' : 'visible'] = !!old[k + 1]; root.removeFromParent(); parts.forEach((o, k) => { o.visible = hid[k]; }); for (const o of own) o.visible = true; E.whole = false; if (E.post && E.post.GFX) E.post.GFX.t = 0; E.draw(); await rest(20); }
  parts.forEach((o, k) => { o.visible = was[k]; }); }
async function others() {
  const files = Promise.all(LEVELS.map((l) => import(l.file).then((m) => { l.level = m.default; l.name = l.level.name || l.name; l.powers = l.level.powers || l.powers; }).catch(quietly(l.file)))), map = MAPFILE ? import(MAPFILE) : null; if (map) map.catch(() => {});
  if (!FAST) { bar(72, 'Warming up…'); await E.warm((t) => bar(72, t)); }   // (the start page's own things for the plain way of drawing, and the small test how fast this device draws)
  await files; bar(80, 'Putting them into the van…');
  if (map) await map.then(async (m) => { MAP = await m.makeMap({ DAY, figs: FIG, E, levels: LEVELS.filter((l) => l.level && !l.test), low, onPlay: (id) => { GO = id; }, snd: SND, onTap: () => { tapT = 0.25; } }); }).catch((e) => { MAP = null; quietly('map.js')(e); });
  if (MAP && !FAST) { bar(90, 'Lighting up the galaxy…'); await rest(0); if (SND.early) SND.early(); /* (the audio engine is made here, 80 ms; it still sounds only after the first tap) */ await unseen(MAP.root); await HUD.firstMap(); }   /* (the map and its card drawn once with everything that is still hidden: else it stands still at the first look and again when a road rolls out) */
  bar(100, 'Ready!'); S.all = true; there(); for (const m of LATE.splice(0)) heard(m); }
(async () => {
  bar(12, 'Making them tiny…'); const [figs] = await Promise.all([makeFigures({ E, low }), Promise.race([nameReady(), rest(2500)]), loadStart({ low })]); Object.assign(FIG, figs); for (const w of PEOPLE) dressDay(FIG[w].root, { keep: 1 });   // (they keep their colours, only the light on them is new)
  bar(60, 'Switching on the sun…'); S.all = false; menu(); $('start').classList.add('hidden'); idle(0.016); E.step(0.016); if (!FAST) { FX.warm(); await shaders(); whole(); }
  Object.assign(window.TT, { LEVELS, open, begin, swap, menu, toMap, frame, finish, CAMS, others: () => ALL, view: () => VIEWS, tick(d = 1 / 60) { E.step(d, frame); }, step(s, d = 1 / 60) { for (let t = 0; t < s - 1e-9; t += d) E.step(d, frame); E.draw(); return [E.tris, E.calls]; } });
  mountQuality($('start'), { top: true, picked: QL.auto ? QL.level : '' }); const role = QS.get('role'), jc = (QS.get('join') || '').replace(/\D/g, ''), direct = FAST || HOLD || role || NET.partyOn || QS.get('split') === '1' || QS.get('solo') === '1'; const back = !NET.partyOn && window.TT.room;
  // back in the room after a reload. If the friend does not answer soon, the room page is there, with the code: it still goes on by itself, and there is a way out
  const again = () => { AGAIN = back; const old = NET.on.error, page = () => { cover(false); $('start').classList.add('hidden'); $('ttRoom').classList.remove('hidden'); $('rHome').hidden = false; $('rHost').hidden = true; $('rName').value = back.name; $('rCode').value = back.code.replace(/(\d{3})(\d{3})/, '$1 $2'); };
    NET.on.error = (t) => { NET.on.error = old; ROOM.clear(); page(); old(t); }; bar(70, 'Back to your friend…'); if (back.host) NET.create(back.name, back.code).catch(() => {}); else NET.join(back.code, back.name, true);
    ALL.then(() => { if (NET.state === 'wait') bar(100, 'Back to your friend…'); return rest(5000); }).then(() => { if (NET.state !== 'wait') return; page(); if (NET.host) myRoom(); else $('rErr').textContent = 'Going back to your friend…'; }); };
  if (back && !direct) { E.run(frame, { menu: () => S.phase === 'menu' }); window.TT.start = true; hurry(); again(); }   // (the bar stays until the friend answers and all is there)
  else if (!direct) { bar(70, 'Ready!'); E.run(frame, { menu: () => S.phase === 'menu' }); cover(false); window.TT.start = true; $('start').classList.remove('hidden'); await Promise.race([rest(350), HURRY]); }   // (the start page is there; a breath for its first pictures and a quick finger)
  const all = others(); if (!direct && !back && jc.length === 6) { $('playBtn').click(); $('rCode').value = `${jc.slice(0, 3)} ${jc.slice(3)}`; if ($('rName').value) $('rJoin').click(); } await all; window.TT.MAP = MAP;
  if (direct) { E.run(frame, { menu: () => S.phase === 'menu' }); cover(false); window.TT.start = true; if (HOLD) E.hold = true; if (NET.partyOn) { hideScreens(); NET.party(); } else if (back) { hideScreens(); again(); } else if (role === 'host') { hideScreens(); NET.create(QS.get('name') || 'Ann'); } else if (role === 'join') { hideScreens(); NET.join(QS.get('code') || '111111', QS.get('name') || 'Ben'); } else if (QS.get('split') === '1') begin('split'); else if (QS.get('solo') === '1') begin('solo'); else $('start').classList.remove('hidden'); }
  window.TT.ready = true;
})().catch((e) => { console.error(e); cover(true); bar(100, `Could not load: ${e.message}`); });
