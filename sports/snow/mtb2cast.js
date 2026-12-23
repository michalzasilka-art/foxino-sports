// CLASS RACE on the new Mountain Bike, the teacher's board (22 Dec 2026, C1). Opened by /sports/mtbclass/host.html?mtbclass=new in a frame: /sports/snow/index.html?sport=mtb&cast=1&mtb=new.
// Up to 20 riders. Every phone rides its own race and says about seven times a second where it is; clsline.js makes a smooth ride and the places out of that, clsboard.js has the page and the TV
// director (both know nothing about a bike, the new Halfpipe can use them), this file has what belongs to the bike: the trail as a `way`, the camera places, the figures, the world and the sound.
// Messages, as in the other class games: from the page { cast: 'players' | 'st' | 'gone' | 'back' | 'seed' | 'packs' | 'go' | 'end' | 'again' }, to the page { cast: 'ready' | 'models' | 'pos' | 'done' }.
// THE BUDGET: at most 85,000 triangles in a frame. The rider on camera is drawn in full first, then the nearest ones, as long as there is room (about 3,700 each, Foxino 10,200); everybody else is
// one of Blender A's middle riders (about 1,100, good from 7 m) or, farther away, a far one (about 290; both with his helmet's colour). Whoever is outside the picture is not drawn and not animated.
// THE END (23 Dec 2026, C5): when the last one is home the final list is a moment of its own (finale), then comes the podium, then the list stays. A phone at home gets names and times with the places
// and can cheer ({ up: { cheer: number } }): his face and GO! rise beside the name on the board, and the rider hears of it ({ cheer: name, rider }).
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { makeLine } from './clsline.js?v=2';
import { makeScreen, makeDirector, COLS } from './clsboard.js?v=2';
import { makeFarRiders } from './mtb2far.js?v=2';
import { helmHex } from './mtb-helmet.js?v=3';
import { copyOf, airOf, MID } from './mtb2mates.js?v=2';
import { pack, NEAR } from './clsmates.js?v=2';

// ================= all numbers =================
export const G = { tris: 82000, gap: 1.95, lanes: [0, 0.8, -0.8, 1.6, -1.6], near: 46, grid: { first: -4.1, row: 1.95, per: 5, wide: 0.82 }, end: { home: 3, list: 5.5, podium: 11 }, tall: 1.75, cheer: 700, keep: 3500 };   // (end, seconds: after the last one is home; the whole final list; the podium. cheer: ms between two cheers of one phone)
// the big places with cameras of their own (metres along the trail, to the side, over the ground; + = left). need = so many riders, or it is not worth it
export const spotsOf = (C) => { const J = Object.fromEntries(C.jumps.map((j) => [j.id, j])), M = C.moments, m = J.q14, g = J.q10; return {
  start: { id: 'start', name: 'START CAM', from: -30, to: 40, lens: [{ t: 1.5, at: [17.5, 1.7, 2.1], look: [3.5, 0, 1.4], fov: 54 }, { t: 4.3, at: [M.tree.s + 17, -0.9, 1.25], look: 'group', fov: 46 }] },   // (they drop in; the tree falls between them and the lens)
  live: [
    { id: 'gorge', name: 'GORGE CAM', from: g.lip - 1, to: g.lip + g.right.D - 12, need: 2, wait: 20, lens: [{ t: 5, at: [g.lip + g.right.D + 7, 2.1, 1.3], look: 'group', fov: 52, share: 0.2 }] },
    { id: 'bridge', name: 'BRIDGE CAM', from: M.bridge.s0 - 8, to: M.bridge.s1 - 10, need: 1, wait: 12, lens: [{ t: 3.6, at: [M.bridge.s1 + 5, 1.2, 1.35], look: 'one', fov: 50, share: 0.24 }] },
    { id: 'monster', name: 'MONSTER CAM', from: m.lip - 1, to: m.lip + m.right.D - 20, need: 2, wait: 14, lens: [{ t: 6, at: [m.lip + m.right.D + 8, 2.0, 2.4], look: 'group', fov: 54, share: 0.17 }] },
    { id: 'finish', name: 'FINISH CAM', from: C.finish.s - 34, to: C.finish.s - 4, need: 1, wait: 9, lens: [{ t: 3.8, at: [C.finish.s + 15, 2.2, 1.5], look: 'group', fov: 50, share: 0.2 }] },
  ],
  home: { id: 'home', name: 'FINISH CAM', from: C.finish.s - 30, to: C.finish.stop + 40, lens: [{ t: 30, at: [C.finish.stop + 7.5, 1.6, 2.3], look: 'group', fov: 50 }] },
}; };
const TRICK = { trick_tabletop: 'TABLETOP!', trick_nohander: 'NO HANDS!', trick_superman: 'SUPERMAN!', trick_360: '360!', trick_720: '720!', trick_backflip: 'BACKFLIP!', trick_frontflip: 'FRONTFLIP!', trick_backflip_nohander: 'NO-HAND FLIP!' };

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, IDLE = { k: 1, clip: 'idle_start', ct: 0, cs: 0, a: '' };
const post = (m) => { try { if (window.parent !== window) window.parent.postMessage(m, '*'); } catch (e) { /* gone */ } };
const mulb = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

export async function start(E, X) {
  const { S, T, W, C, FX, TW, SH, THREE } = X, V3 = THREE.Vector3, L = makeLine({ start: C.start.riders, finish: C.finish.s, questions: C.jumps.length + C.forks.length }), SP = spotsOf(C);
  const B = { L, phase: 'grid', homeT: 0, t: 0, cam: { s: C.start.riders, behind: 0 }, me: null, G, free: true }, F = new Map(), _p = {}, _v = new V3(), _w = new V3(), _n = new V3(), fr = new THREE.Frustum(), _m = new THREE.Matrix4(), ball = new THREE.Sphere(new V3(), 1.5);
  const RIDE = (s, d, b) => T.ride(s, d, b);
  const ASK = [...C.jumps.map((J) => J.lip), ...C.forks.map((f) => f.s0)];   // (where the questions come)
  const dOf = (st, s) => T.pathD(s, st.k) + st.off * (1 - 0.35 * T.spread(s)), air = airOf(T, C, dOf);

  // ---------- the trail as the director knows it ----------
  const way = { start: C.start.riders, finish: C.finish.s, pos: T.pos, heading: T.heading, half: (s) => (T.spread(s) > 0 ? T.halfAll(s) : T.hw(s)), gap: (s) => !!T.inVoid(s) || S.big.gone(s), y: (s, d) => (Math.abs(d) <= way.half(s) ? RIDE(s, d) : Math.max(RIDE(s, Math.sign(d) * way.half(s)), T.ground(s, d))),
    low: (s) => { const b = T.bank(s); return Math.abs(b) < 0.17 ? 0 : -Math.sign(b); },
    free: (a, b) => { const h = T.heading(a); if (C.jumps.some((J) => J.foot - 3 < b && J.lip + (J.right.D || 0) + 6 > a)) return false; for (let s = a; s <= b; s += 4) if (T.inVoid(s) || T.fork(s) || Math.abs(Math.atan2(Math.sin(T.heading(s) - h), Math.cos(T.heading(s) - h))) > 0.5) return false; return b < C.finish.s; } };
  const UI = B.UI = makeScreen(E, { name: 'MOUNTAIN BIKE', head: (r) => `/sports/snow/ui/mtb/head-${X.CLR[r] ? r : 'fox'}.webp`, time: (r) => clock(L.time(r)), marks: [...C.jumps.map((J) => ({ p: J.lip / C.finish.s })), ...C.forks.map((f) => ({ p: f.s0 / C.finish.s })), { p: C.moments.tree.s / C.finish.s, big: 1 }, { p: C.moments.bridge.s0 / C.finish.s, big: 1 }, { p: C.jumps.at(-1).lip / C.finish.s, big: 1 }] });
  const D = B.D = makeDirector(E, { way, spots: SP.live, tall: 1.27 }), BL = X.makeBlobs(E.scene, 20), FAR = await makeFarRiders({ scene: E.scene, toyMaterial: X.toyMaterial, helmHex, max: 20 }).catch(() => null), MIDS = await makeFarRiders({ scene: E.scene, toyMaterial: X.toyMaterial, helmHex, max: 20, ...MID.set }).catch(() => null);
  B.FAR = FAR; B.MIDS = MIDS; UI.mode('lobby'); for (const e of [S.map && S.map.el, S.ui && S.ui.el]) if (e) e.style.display = 'none'; document.body.classList.add('board'); if (S.me) S.me.root.visible = false;

  // ---------- the riders ----------
  const GL = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), FILES = new Map(), file = (skin) => { const k = `${X.CLR[skin] || 'foxino-ride'}-m`; if (!FILES.has(k)) FILES.set(k, GL.loadAsync(`models/mtb2/${k}.glb?v=${X.modelV(k)}`).then((g) => ({ g, k, skin }), () => (k === 'foxino-ride-m' ? null : file('fox').then((x) => x && { ...x, skin: 'fox' })))); return FILES.get(k); };
  const tris = (R, l) => { let n = 0; R.root.traverse((o) => { if (o.isMesh && !(l === 1 ? /_LOD[02]$/ : /_LOD[01]$/).test(o.name)) n += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; }); return n; };
  // the triangles of the scenery that the lens sees now (fr), without the riders: counted before the picture is drawn, about 0.1 ms
  const RIDERS = new Set(); for (const Z of [FAR, MIDS]) if (Z) for (const o of Object.values(Z.meshes || {})) RIDERS.add(o);
  const seenTris = (o) => { if (!o.visible || RIDERS.has(o)) return 0; let n = 0; if (o.isMesh && o.layers.test(E.camera.layers) && (!o.frustumCulled || fr.intersectsObject(o))) { const g = o.geometry, c = g.index ? g.index.count : g.attributes.position ? g.attributes.position.count : 0; n = Math.min(c, g.drawRange.count) / 3 * (o.isInstancedMesh ? o.count : 1); } for (const k of o.children) n += seenTris(k); return n; }, scenery = () => { for (const f of F.values()) { RIDERS.add(f.P); if (f.R) RIDERS.add(f.R.root); } return seenTris(E.scene); };
  const wear = (r) => { let f = F.get(r.id); if (f && f.rider === r.rider) return f; if (f && f.R) E.scene.remove(f.R.root); const root = new THREE.Group(), body = new THREE.Group(); root.add(body); f = { r, rider: r.rider, skin: X.CLR[r.rider] ? r.rider : 'fox', st: X.newState({ s: C.start.riders }), A: { root, body, wb: 0.64, spin() {} }, R: null, full: false, lane: 0, laneT: 0, hold: 0, up: 0, cost: [4600, 4000], done: false, i: r.i, P: root.position }; F.set(r.id, f); r.col = COLS[r.i % COLS.length]; r.view = { P: f.P, yaw: 0, s: 0, d: 0, v: 0, air: false, fall: false, read: false, seen: false };
    f.job = file(r.rider).then(async (x) => { if (!x || F.get(r.id) !== f) return; f.skin = x.skin; const R = await X.makeRider(E, x.k.replace(/-m$/, ''), false, copyOf(x.g), 0); if (F.get(r.id) !== f) { E.scene.remove(R.root); return; } f.R = R; f.cost = [tris(R, 1), tris(R, 2)]; R.root.visible = false; }).catch((e) => console.warn('rider', e)).then(() => { f.done = true; models(); }); return f; };
  const paint = (f) => { if (f.R && f.R.helm !== f.r.helm) f.R.wear(f.r.helm); };   // (his helmet in his own colour, as on his phone)
  const off = (id) => { const f = F.get(id); if (f) { if (f.R) E.scene.remove(f.R.root); F.delete(id); } UI.remove(id); };
  const models = () => { const A = [...L.R.values()].filter((r) => !r.gone), n = A.filter((r) => F.get(r.id) && F.get(r.id).done).length; post({ cast: 'models', n, of: A.length, ok: n === A.length }); };

  // ---------- messages ----------
  const say = () => { const A = L.order(); post({ cast: 'pos', n: A.length, list: A.map((r) => [r.id, r.place, L.progress(r), 1, r.rider, r.i, r.fin ? +L.time(r).toFixed(1) : 0, r.own ? 1 : 0, r.name, r.helm]) }); };   // (the last four only go on to phones that are home, host.js)
  // a cheer from a phone: only somebody who is home can cheer, and only for somebody who is still riding
  const cheer = (id, i) => { const q = L.R.get(id), r = [...L.R.values()].find((x) => x.i === i), t = performance.now(); if (B.phase !== 'race' || !q || !q.fin || !r || r === q || r.fin || r.gone || t - (q.cheerAt || -1e9) < G.cheer) return; q.cheerAt = t; UI.cheer(r, q); B.loud = Math.min(1, (B.loud || 0) + 0.35); B.cheers = (B.cheers || 0) + 1; post({ cast: 'to', id: r.id, m: { cheer: q.name, rider: q.rider } }); };
  // twice a second every phone hears who is near it (clsmates.js), and while the class gathers, which riders there are
  const kinds = () => { const K = {}; for (const r of L.R.values()) if (!r.gone) K[X.CLR[r.rider] ? r.rider : 'fox'] = (K[X.CLR[r.rider] ? r.rider : 'fox'] || 0) + 1; return K; }; let kindT = 0; const tellKinds = () => { clearTimeout(kindT); kindT = setTimeout(() => { if (B.phase === 'grid') post({ cast: 'toAll', m: { kinds: kinds() } }); }, 1500); };
  setInterval(() => { if (B.phase !== 'race') return; const t = performance.now(); for (const r of L.R.values()) { if (r.gone || r.lost || (r.fin && t - r.finW > 9000)) continue; const A = L.near(r, NEAR.n, { ...NEAR, like: (q, d, L) => (Math.abs(d) < 0.5 && r.pool && r.pool.filter((k) => k === q.rider).length > L.filter((x) => x.rider === q.rider).length ? (L.length || r.nearN ? 3 : 8) : 0) }); if (A.length || r.nearN) post({ cast: 'to', id: r.id, m: { near: A.map((q) => pack(q, t)) } }); r.nearN = A.length; } }, NEAR.every * 1000);
  const end = () => { if (B.phase !== 'race') return; B.phase = 'done'; say(); const R = L.results(); post({ cast: 'done', list: R }); finale(R); };
  const second = (dt) => { if (B.phase !== 'race') return; say(); B.homeT = L.check() ? B.homeT + dt : 0; if (B.homeT > G.end.home) end(); };
  const fresh = () => { for (const f of F.values()) Object.assign(f, { st: X.newState({ s: C.start.riders }), lane: 0, laneT: 0, hold: 0, up: 0, seen: 0, evs: [], n: 0, air: null }); };
  const clear = () => { L.reset(); fresh(); D.reset(); UI.clear(); S.pod.hide(); W.reset(); S.big.reset(); FX.clear(); B.homeT = 0; B.t = 0; B.free = false; B.count = null; const rng = mulb((B.seed || 0) ^ 0x5bd1e995); C.forks.forEach((f) => W.dress(f, Math.floor(rng() * 3))); };   // (the right path of every fork is the same on all phones, so the board can put the second ramp there from the start)
  addEventListener('message', (e) => {
    if (e.source !== window.parent) return; const m = e.data; if (!m || typeof m !== 'object') return;
    if (m.cast === 'players') { const ids = new Set(m.list.map((p) => p.id)); for (const p of m.list) wear(L.add(p)); for (const r of [...L.R.values()]) if (!ids.has(r.id)) { if (B.phase === 'grid') { L.remove(r.id); off(r.id); } else r.gone = true; } models(); tellKinds(); }
    else if (m.cast === 'up') { const r = L.R.get(m.id), w = m.m; if (r && w && w.mates) post({ cast: 'to', id: m.id, m: { kinds: kinds() } }); if (r && w && Array.isArray(w.pool)) r.pool = w.pool.slice(0, 3).map(String); if (w && Number.isInteger(w.cheer)) cheer(m.id, w.cheer); }
    else if (m.cast === 'st') { if (B.phase === 'race') word(m.id, L.state(m.id, m.st)); }
    else if (m.cast === 'gone') { if (B.phase === 'grid') { L.remove(m.id); off(m.id); models(); } else L.lost(m.id); }
    else if (m.cast === 'back') L.back(m.id);
    else if (m.cast === 'seed') { B.seed = m.seed >>> 0; if (B.phase === 'grid') clear(); }
    else if (m.cast === 'go') { clear(); L.go(m.slow); B.phase = 'race'; UI.mode('race'); count(); }
    else if (m.cast === 'end') end();
    else if (m.cast === 'again') { B.phase = 'grid'; UI.mode('lobby'); clear(); }
  });
  // an answer in a phone's word: it is drawn about a third of a second later, so the director can be there in time
  function word(id, w) { const f = F.get(id); if (!w || !f) return; const a = w.r.a, r = w.r; if (a.length > (f.n || 0)) { const k = a[a.length - 1], t = performance.now(); f.n = a.length; r.streak = k === 'r' ? (r.streak || 0) + 1 : 0; r.ansAt = t; r.ansK = k; (f.evs ||= []).push({ at: t + (r.dly || 300), k, air: !!r.net.air, clip: r.net.clip }); } else if (a.length < (f.n || 0)) { f.n = a.length; r.streak = 0; } }
  const late = () => [...L.R.values()].some((r) => r.s > 40);   // (the board was opened again in the middle of a race: straight to the riders)
  let run = 0; async function count() { const me = ++run, wait = (s) => new Promise((ok) => setTimeout(ok, s * 1000)), skip = () => { if (!late()) return false; B.count = null; B.free = true; S.big.go(); return true; }; try { S.snd.start(); } catch (e) { /* no sound */ } B.count = 0; S.big.count(0); await wait(0.25); for (const n of ['3', '2', '1']) { if (me !== run || B.phase !== 'race' || skip()) return; E.banner(n, '', 600); await wait(0.7); } if (me !== run || B.phase !== 'race' || skip()) return; E.banner('GO!', '', 800); B.count = null; S.big.go(); D.cut({ kind: 'spot', Q: SP.start, r: [...L.R.values()][0] || null }, 'start'); }

  // ---------- where everybody is: his own place on the trail, and room for all of them ----------
  function places(dt) {
    const A = []; for (const r of L.R.values()) { const f = F.get(r.id); if (!f || r.gone) continue; if (B.phase === 'race') L.tick(r, dt); const n = r.now || IDLE, i = f.i % 20, row = Math.floor(i / G.grid.per), melt = 1 - sm((r.s - 2) / 46); f.want = r.s + (G.grid.first - C.start.riders - row * G.grid.row) * melt; f.grid = (((i % G.grid.per) + 1) >> 1) * (i % 2 ? 1 : -1) * G.grid.wide; f.st.k = n.k ?? 1; f.st.bonus = !!n.bon; A.push(f); if (f.seen && f.want < f.st.s - 25) f.seen = 0; }
    A.sort((a, b) => b.want - a.want); const done = [];
    for (const f of A) { const st = f.st, w = f.want, fork = T.spread(w), H = fork > 0.3 ? 0.85 : Math.max(0.5, T.hw(w) - 0.35), at = w - f.hold, by = done.filter((o) => Math.abs(o.st.s - at) < G.gap && (fork < 0.5 || o.st.k === st.k)), ok = (d) => Math.abs(d) <= H + 0.01 && !by.some((o) => Math.abs(o.lane - d) < 0.7);
      if (f.r.s < C.start.riders + 0.5) f.lane = f.grid; else { f.laneT += dt; if (!ok(f.lane)) { const c = G.lanes.filter(ok).sort((a, b) => Math.abs(a - f.lane) - Math.abs(b - f.lane))[0]; if (c != null) { f.lane = c; f.laneT = 0; } else f.lane = cl(f.lane, -H, H); } else if (f.laneT > 1.4 && !st.air) { const c = G.lanes.find((d) => Math.abs(d) < Math.abs(f.lane) - 0.1 && ok(d) && !done.some((o) => Math.abs(o.st.s - at) < 4 && Math.abs(o.lane - d) < 0.7)); if (c != null) f.lane = c; f.laneT = 0; } }   // (his lane, the free one beside it, and back to the middle when there is room)
      let need = 0; for (const o of done) if ((fork < 0.5 || o.st.k === st.k) && Math.abs(o.lane - f.lane) < 0.7 && o.st.s - G.gap < w) need = Math.max(need, w - (o.st.s - G.gap)); need = Math.min(need, 9);
      f.hold += (need - f.hold) * (f.seen ? ease(need > f.hold ? 9 : 1.6, dt) : 1); let s = w - f.hold; if (f.seen) s = Math.max(s, st.s); st.v = f.r.v || 0; st.s = s; const to = f.lane; st.off = f.seen ? st.off + (to - st.off) * ease(st.air ? 1.2 : 2.8, dt) : to; done.push(f); height(f, dt); f.seen = 1; }
    return A;
  }
  // his height: on the trail, or on the flight the course says; a late right answer throws him higher (his phone tells how much)
  function height(f, dt) {
    const st = f.st, s = st.s, n = f.r.now || IDLE, A = air(st, s);
    let up = 0; if (A && A.J && n.air && f.r.y > 0) { const u = (f.r.s - A.f.s0) / (A.f.s1 - A.f.s0); if (u > 0 && u < 1) up = cl(f.r.y - A.f.y(u), 0, 4); }
    f.up += (up - f.up) * ease(A ? 7 : 12, dt); const was = st.air; st.air = A; if (A) A.ok = true; const y = A ? A.f.y(A.u) + f.up * sm((1 - A.u) / 0.2) : T.ride(s, dOf(st, s), st.bonus && !!T.fork(s)); st.y = y + (B.phase === 'race' ? S.big.lift(st, dt) : 0);
    if (was && !A) { st.sqV -= 0.7; f.landT = 0; f.landed = was; } f.landT = (f.landT ?? 9) + dt; st.sqV += (-st.sq * 190 - st.sqV * 15) * dt; st.sq = cl(st.sq + st.sqV * dt, -0.2, 0.12); st.turn = n.ro && A ? [0, n.ro, 0, 0, 0, 0] : null; st.fall = !A && /^wipeout_fall/.test(n.clip) ? st.fall || {} : null; st.fin = !!n.fin;
    const v = f.r.view; v.s = s; v.d = dOf(st, s); v.v = st.v; v.air = !!(A && A.J); v.fall = !!st.fall || /^wipeout/.test(n.clip); v.read = !!n.q && (v.air || st.v < 6); v.soon = !v.read && ASK.some((a) => a > s && a - s < Math.max(4, st.v * 1.1)); v.seen = true;
  }
  // his clip as his phone says it; a little early or late against the place where he is drawn, so the air and the ground have the last word
  function act(f, dt, snap) {
    const R = f.R, st = f.st, n = f.r.now || IDLE, fly = /^(trick|takeoff|wipeout_air)/; let c = n.clip || 'ready', t = f.r.ct ?? n.ct ?? 0; if (!R.acts[c]) c = st.air ? 'trick_tabletop' : 'ready';
    if (st.air && st.air.J) { if (fly.test(c)) { f.air = c; f.airT = t; f.airU = st.air.u; } else { c = f.air || 'trick_tabletop'; const d = R.dur(c); t = (f.airT || 0) + (d - (f.airT || 0)) * cl((st.air.u - (f.airU || 0)) / Math.max(0.05, 1 - (f.airU || 0)), 0, 1); } } else { f.air = null; if (fly.test(c) && !(T.fork(st.s) && /^trick/.test(c))) { c = f.landT < 0.7 ? 'land_deep' : 'ready'; t = f.landT; } }
    if (R.cur !== c) R.play(c, snap ? 0 : 0.12); const a = R.acts[c]; if (a && a.loop === THREE.LoopOnce) { a.paused = false; a.enabled = true; a.timeScale = 0; a.time = cl(t, 0, a.getClip().duration - 0.002); }
    R.carve(st.lean, dt, 0); if (R.sus) R.sus(cl(0.012 - st.sq * 0.2, 0, 0.045), cl(0.014 - st.sq * 0.25, 0, 0.045)); if (R.face) R.face.hold = /^wipeout/.test(c) ? 'closed' : null; R.tick(dt);
  }

  // ---------- one frame ----------
  B.update = (E, dt, rdt) => {
    const now = performance.now(); B.t += rdt; E.slow = 1; S.uT += dt; const A = places(rdt), order = L.order(), race = B.phase === 'race'; for (const r of order) { const f = F.get(r.id); if (!f || !f.evs) continue; while (f.evs.length && f.evs[0].at <= now) { const e = f.evs.shift(), jump = e.air; f.ev = { t: now, good: e.k === 'r', text: e.k === 'r' ? (jump ? TRICK[(r.now || e).clip] || 'NICE!' : 'BOOST!') : e.k === 'l' ? 'TOO LATE!' : jump ? 'CRASH!' : 'WRONG PATH!' }; } }
    for (const f of A) { f.snap = !f.posed; f.posed = true; X.pose(f.st, f.A, rdt, f.snap); f.A.root.position.y = f.st.y; f.r.view.yaw = f.st.yaw; f.A.root.updateMatrixWorld(); }
    if (B.count != null) S.big.count(B.count += rdt);
    // the camera
    let cam = null; if (B.phase === 'grid' || (race && !D.shot && !B.free)) {   /* (before GO: in front of them on the tower, slowly closer) */ const h = T.heading(-6), a = 0.1 + 0.13 * Math.sin(B.t * 0.22), n = Math.min(1, A.length / 12), r = 6 + 5.5 * n, q = T.pos(-5.4 - 1.6 * n, 0, _p), y = T.y(-4), z = race ? 1 - 0.16 * sm(B.t / 2.6) : 1; _v.set(q.x + Math.sin(h + a) * r * z, y + (1.8 + 0.6 * n) * z, q.z + Math.cos(h + a) * r * z); _w.set(q.x, y + 0.75, q.z); look(_v, _w, 46); cam = { s: 3, behind: 90 }; }
    else { const all = race && A.length && A.every((f) => f.r.fin && f.st.v < 4); if (all && !B.home) { B.home = true; D.cut({ kind: 'spot', Q: SP.home, r: order[0] }, 'home'); } if (!race || !all) B.home = B.home && race; cam = D.update(order, rdt, now, race && !all && (B.free ||= (D.shot && D.shot.over) || B.t > 9)) || B.cam; }
    B.cam = cam; const shot = D.shot, me = B.phase === 'grid' || !shot || shot.kind === 'spot' ? null : shot.r; fr.setFromProjectionMatrix(_m.multiplyMatrices(E.camera.projectionMatrix, E.camera.matrixWorldInverse.copy(E.camera.matrixWorld).invert()));
    // who is drawn, and how
    for (const [Z, a, b] of S.far) for (const o of Z) o.visible = cam.s > a - 10 && cam.s - (cam.behind ? 60 : 0) < b; W.draw(cam.s, E.camera);   // (first the forest for this lens, then the count)
    // (the last frame's scenery, plus what comes into this picture and minus what leaves it: a piece of the forest is up to 7,000 triangles, and one frame too late is one frame over the limit. 23 Dec 2026, C5)
    const cut = shot && shot.t === 0; if (cut) B.cutT = 3; const vis = scenery(), world = Math.max(B.cutT-- > 0 ? 42000 : 20000, (E.tris || 40000) - (B.drawn || 0) + (B.vis == null ? 0 : vis - B.vis)); B.vis = vis; B.world = world; let left = G.tris - world - 1500; const V = []; let drawn = 0; for (const f of A) { ball.center.copy(f.A.root.position); ball.center.y += 0.8; f.dist = ball.center.distanceTo(E.camera.position); f.on = fr.intersectsSphere(ball) && f.dist < 150 && (f.dist > 1.8 || f.r === me); if (f.on) V.push(f); } V.sort((a, b) => (b.r === me) - (a.r === me) || a.dist * (a.full ? 0.85 : 1) - b.dist * (b.full ? 0.85 : 1)); if (FAR) FAR.begin(); if (MIDS) MIDS.begin(); left -= V.length * 290; let mids = MIDS ? V.filter((f) => f.dist < MID.far).length : 0;   // (whoever is nearer than 14 m must not be a far one: his 860 more are kept free)
    for (const f of V) { const was = f.full, lv = f.r === me || (f.dist < 9 && left > 25000) ? 1 : 2, cost = f.cost[lv - 1]; if (MIDS && f.dist < MID.far) mids--; f.full = !!f.R && left > cost + mids * MID.more + (was || cut ? 0 : now - (f.dropAt || 0) < 700 ? 1e9 : G.keep) /* (so nobody changes to and fro) */ && (f.dist < G.near || f.r === me || !FAR); if (was && !f.full) f.dropAt = now; if (f.full) { left -= cost; drawn += cost; const R = f.R; paint(f); R.lod(lv); R.root.position.copy(f.A.root.position); R.root.quaternion.copy(f.A.root.quaternion); R.body.position.copy(f.A.body.position); R.body.quaternion.copy(f.A.body.quaternion); R.body.scale.copy(f.A.body.scale); if (!f.st.air) R.spin(f.st.v, rdt); act(f, rdt, !was || !R.root.visible); R.root.visible = true; } else if (MIDS && f.dist < MID.to && left > MID.more) { left -= MID.more; MIDS.put(f.skin, f.r.helm, f.A.body); drawn += MID.more + 290; } else if (FAR) { FAR.put(f.skin, f.r.helm, f.A.body); drawn += 290; } }
    if (FAR) FAR.end(); if (MIDS) MIDS.end(); for (const f of F.values()) if (f.R && !(f.on && f.full)) { f.full = false; f.R.root.visible = false; } B.drawn = drawn; B.V = V;
    A.forEach((f, i) => { if (!f.on) { BL.hide(i); return; } const Q = f.A.root.position, s = f.st.s, d = dOf(f.st, s), y = way.gap(s) ? -99 : T.ride(s, d, f.st.bonus && !!T.fork(s)), h = T.heading(s), g = (T.ride(s + 0.6, d) - T.ride(s - 0.6, d)) / 1.2, b = T.bank(s); BL.set(i, Q.x, y, Q.z, 0.88, Math.max(0, Q.y - y), _n.set(-g * Math.sin(h) + b * Math.cos(h), 1, -g * Math.cos(h) - b * Math.sin(h)).normalize()); }); for (let i = A.length; i < 20; i++) BL.hide(i);
    moments(A, cam, dt, rdt); scene(A, me, cam, dt, rdt); page(order, me, V, now, race);
  };
  const look = (p, q, fov) => { E.cam(p.clone(), q.clone(), 1e4, innerWidth < innerHeight ? fov : fov / 0.78); const c = E.camera; if (Math.abs(c.fov - fov) > 1e-3) { c.fov = fov; c.updateProjectionMatrix(); } c.position.copy(p); c.lookAt(q); c.updateMatrixWorld(); E.focusAt = q.clone(); E.focus = p.distanceTo(q); };

  // ---------- the tree, the bridge, the rings: they play for the group the camera is with, and are whole again for the next one ----------
  function moments(A, cam, dt, rdt) {
    if (B.phase !== 'race' || !A.length) return; const Q = C.moments.bridge, s = cam.s, byS = A.slice().sort((a, b) => b.st.s - a.st.s); let x = null;
    if (byS[0].st.s < 90) x = byS[0]; else { const I = byS.filter((f) => f.st.s > Q.s0 - 48 && f.st.s < Q.s1 + 38), near = s > Q.s0 - 60 && s < Q.s1 + 60;   /* it breaks behind the last one of the group; as long as somebody comes behind them it holds */
      if (near && I.length) x = I[I.length - 1]; else x = D.shot && D.shot.r ? F.get(D.shot.r.id) : byS[0]; if (x) { const J = C.jumps.at(-1); if (s > J.foot - 40 && s < J.lip + J.right.D + 40) { const M = byS.filter((f) => f.st.air && f.st.air.J === J); if (M.length) x = M[0]; } } const S0 = D.shot, hs = S0 && S0.r && S0.kind !== 'spot' ? S0.r.view.s : 0; if (B.brT && (!near || (S0 && S0.t === 0 && !(hs > Q.s1 && hs < Q.s1 + 45)))) { B.brT = 0; S.big.reset(); } if (near && I.length) B.brT = 1; }   /* (whole again with the next cut) */
    if (x) S.big.update({ st: x.st, phase: 'ride', others: [] }, dt, rdt); S.act.view = null;
  }
  function scene(A, me, cam, dt, rdt) {
    const f = me && F.get(me.id), P = f ? f.A.root.position : E.focusAt || E.camera.position, h = T.heading(cam.s), st = f && f.st;
    { const Z = S.fires.filter(([, s]) => cam.s > s - 75 && cam.s - cam.behind < s + 20); if (Z.length) FX.fire(Z[S.fi = (S.fi + 1) % Z.length][0], rdt, 1.6); } if (cam.s > C.finish.s - 45 && W.smoke.length && (S.smT -= rdt) <= 0) { S.smT = 0.09; S.smK = !S.smK; FX.dust(W.smoke[+S.smK], 1.5, S.smK ? [0xff6b5e, 0xff8a6a, 0xd9483f] : [0xffc928, 0xffd95e, 0xf0a81e]); }
    // earth behind the wheels of the two nearest riders, more of it when somebody lands
    let n = 0; for (const g of B.V || []) { const q = g.st, R = g.A.root.position; if (g.dist > 42) continue; if (g.landT < rdt * 1.5 && g.landed) { const big = g.landed.J ? 1.3 : 0.7; (FX.clods || FX.dust)(R, Math.min(1, big * 0.6)); if (FX.dustCloud && g.landed.J && g.landed.J.big) FX.dustCloud(R, 0.6); if (g.dist < 26) { S.snd.land(big * cl(1.2 - g.dist / 26, 0.2, 1)); if (/^wipeout/.test((g.r.now || IDLE).clip)) S.snd.crash(0.7); } } if (n < 2 && !q.air && q.v > 5 && FX.roost) { n++; const u = T.surface(q.s, q.k); if (u === 'water') FX.splash(R, 0.4); else if (u !== 'wood') { const o = -0.8 * cl(q.lean / 0.5, -1, 1), sx = Math.sin(q.yaw), cz = Math.cos(q.yaw); FX.roost(_v.set(R.x - sx * 0.6, R.y + 0.06, R.z - cz * 0.6), _n.set(-sx - cz * o, 0, -cz + sx * o), 0.12 + 0.7 * Math.min(1, Math.abs(q.lean) / 0.5)); } } }
    TW.canopy(0.12); TW.ahead(_v.set(Math.sin(h), 0, Math.cos(h))); TW.push(P.x, P.y, P.z); TW.update(rdt); FX.update(dt); SH.update(P.x, P.z, Math.sin(h), Math.cos(h)); if (S.beams) S.beams.update(rdt); W.lights(B.count != null ? 2 + Math.floor(B.count / 0.7) : B.phase === 'race' && B.t < 9 ? 5 : 0);
    W.update(rdt, cam.s, E.camera, cam.behind); W.gate(!(cam.s < 8 && cam.behind && (B.phase === 'grid' || B.count != null))); W.draw(cam.s, E.camera);
    if (B.phase === 'race') { S.snd.ride({ v: st ? st.v : 6, on: st && st.air ? 'air' : st ? T.surface(st.s, st.k) : 'earth', brook: 0, leaves: 0.6, slow: 1, dig: st && !st.air ? cl(Math.abs(st.lean) / 0.5, 0, 1) : 0 }); S.snd.music({ streak: 3, slow: 1, kmh: st ? st.v * 3.6 : 40, ask: false }); B.loud = Math.max(0, (B.loud || 0) - rdt * 0.4); S.snd.crowd(cl(Math.max((cam.s - C.finish.s + 120) / 110, 0.75 * B.loud), 0, 1)); }
  }
  let pageT = 0; function page(order, me, V, now, race) {
    const list = race ? order : [...L.R.values()].filter((r) => !r.gone); const shown = me || (D.shot && D.shot.kind === 'spot' && B.phase === 'race' ? null : null); if (now - pageT > 200) { pageT = now; UI.rows(list, shown, now / 1000, race && B.t > 4); UI.way(race ? order : null, shown, (r) => { const f = F.get(r.id); return f ? (f.st.s - C.start.riders) / (C.finish.s - C.start.riders) : 0; }); UI.cam(race && D.shot ? D.name(D.shot) : ''); }
    const f = shown && F.get(shown.id), e = f && f.ev && now - f.ev.t < 2200 ? f.ev : null; UI.lower(race ? shown : null, e ? e.text : f && f.r.view.read ? 'READING…' : '', e ? e.good : true);
    const tags = []; if (race || B.phase === 'grid') for (const g of V) { if (g.r === me || g.dist > 60) continue; _v.set(0, 1.27, 0).applyMatrix4(g.A.body.matrixWorld); _v.y += Math.min(0.42, 0.1 + g.dist * 0.05); _v.project(E.camera); if (_v.z < 1 && Math.abs(_v.x) < 0.98 && Math.abs(_v.y) < 0.98) tags.push({ r: g.r, x: (_v.x + 1) / 2 * innerWidth, y: (1 - _v.y) / 2 * innerHeight }); } UI.tags(tags);
  }

  // ---------- the end: the final list as its own moment, the first three as they are, and the list again until the teacher goes on ----------
  const clock = (s) => (E.fmtTime ? E.fmtTime(s) : s.toFixed(1)), row = { time: (r) => (r.time != null ? clock(r.time) : '–'), right: (r) => `${r.right}/${r.asked} ✓` };
  async function finale(R) {
    const my = run, gone = () => my !== run || B.phase !== 'done'; UI.clear(); UI.mode('final'); try { S.snd.crowd(0.8); } catch (e) { /* no sound */ }
    const s = UI.results(R, 'FINAL RESULTS', { ...row, play: true }); await new Promise((ok) => setTimeout(ok, (s + G.end.list) * 1000)); if (gone()) return;
    await podium(R); if (gone()) return; UI.mode('final'); UI.results(R, 'FINAL RESULTS', row);
  }
  async function podium(R) {
    const top = R.slice(0, 3), face = (r) => `/sports/snow/ui/mtb/head-${X.CLR[r] ? r : 'fox'}.webp`; UI.mode('podium'); UI.clear(); for (const f of F.values()) { f.full = false; if (f.R) f.R.root.visible = false; } for (const Z of [FAR, MIDS]) if (Z) { Z.begin(); Z.end(); } for (let i = 0; i < 20; i++) BL.hide(i); try { S.snd.finish(1); } catch (e) { /* no sound */ } const Rs = top.map((o) => (F.get(o.id) ? F.get(o.id).R : null)); X.game.still(Rs.filter(Boolean).map((r) => [X.newState(), r])); S.me.root.visible = false; for (const r of Rs) if (r) r.lod(1);
    await S.pod.show(top.map((o, i) => ({ name: o.name, R: Rs[i], me: false, pts: o.pts, face: face(o.rider) })), { hold: G.end.podium });
  }

  // (a page in the background draws no frames: the places and the end go on from here)
  let seen = performance.now(); setInterval(() => { const t = performance.now(), d = Math.min(5, (t - seen) / 1000); seen = t; second(d); }, 1000);
  clear(); Object.assign(B, { F, SP, way, X }); window.CAST2 = B; post({ cast: 'ready' }); return B;
}
