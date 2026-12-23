// CLASS RACE on the new Mountain Bike, the phone: the nearest three classmates ride beside him (22 Dec 2026, C1). Where they are comes from the board (clsmates.js); here are their figures, their
// lanes, heights and clips. mtb2.js draws them in its own loop like the rivals of the game alone (MT.list()), so the same rules hide them: never before the lens, never between him and the lens.
// THE BUDGET: LIMIT.low triangles for all of them together on a Low phone (the three rivals of the game alone have 11,000), LIMIT.high elsewhere (one Foxino and two others). Whoever does not fit, or whose figure is not loaded,
// is one of Blender A's one-piece riders: the middle size (about 1,100, good from 7 m) near the lens, the far one (about 290) behind that. So a Foxino classmate on a Low phone is a middle one.
import { makeNear, makeTags, makeCheers, poolOf } from './clsmates.js?v=2';
import { makeFarRiders } from './mtb2far.js?v=2';
import { helmHex } from './mtb-helmet.js?v=3';
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
const cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, FLY = /^(trick|takeoff|spring|wipeout_air)/, FAR_AIR = { pi: 0 };
export const MID = { set: { url: 'models/mtb2/mid-riders.glb?v=1', prefix: 'mid_' }, far: 14, to: 34, more: 870 };   // the middle size (the board uses it too): nearer than far metres it has to be one, up to `to` it may be one; it costs so many triangles more than a far one
export const LIMIT = { low: 9500, high: 17600, names: 36, side: 1.12, gap: 2 };

// a copy of a rider with a skeleton of his own; shape, pictures and clips are shared
export function copyOf(g) { const a = g.scene, b = a.clone(true), A = [], B = [], M = new Map(); a.traverse((o) => A.push(o)); b.traverse((o) => B.push(o)); A.forEach((o, i) => M.set(o, B[i])); A.forEach((o, i) => { if (!o.isSkinnedMesh) return; const s = o.skeleton.clone(); s.bones = o.skeleton.bones.map((x) => M.get(x)); B[i].bind(s, o.bindMatrix); }); return { scene: b, animations: g.animations }; }
// is somebody at s in the air, and how far along? Every flight is in the course, so his place on the trail is enough
export function airOf(T, C, dOf) {
  const FL = C.jumps.map((J) => ({ J, f: T.flight(J) }));
  return (st, s) => {
    for (const { J, f } of FL) { if (s > f.s0 && s < f.s1) return { J, f, u: (s - f.s0) / (f.s1 - f.s0) }; if (f.s0 > s) break; }
    const K = T.fork(s); if (K) for (const b of [C.fork.kick, st.bonus ? C.fork.bonus : null]) { if (!b) continue; const lip = K.s0 + b.x + b.len; if (s > lip && s < lip + b.D) { const two = b === C.fork.bonus, y0 = T.ride(lip - 0.001, dOf(st, lip), two), y1 = T.ride(lip + b.D, dOf(st, lip + b.D)); return { kick: K, two, f: { D: b.D, T: b.T, y: (u) => y0 + (y1 - y0) * u + 4 * b.H * u * (1 - u), dy: (u) => (y1 - y0 + 4 * b.H * (1 - 2 * u)) / b.T }, u: (s - lip) / b.D }; } }
    return null;
  };
}
const trisOf = (R, l) => { let n = 0; R.root.traverse((o) => { if (o.isMesh && !(l === 1 ? /_LOD[02]$/ : /_LOD[01]$/).test(o.name)) n += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; }); return n; };

export async function makeMates(E, X) {
  const { THREE, S, T, C, CL, CLR, BL, makeRider, newState, dOf, pose, toyMaterial, low } = X, N = makeNear({ asks: [...C.jumps.map((J) => J.lip), ...C.forks.map((f) => f.s0)], end: C.finish.stop }), air = airOf(T, C, dOf), TAG = makeTags(), figs = [], files = new Map(), GL = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), _v = new THREE.Vector3(), _w = new THREE.Vector3(), _n = new THREE.Vector3();
  const [FAR, MIDS] = await Promise.all([{}, MID.set].map((o) => makeFarRiders({ scene: E.scene, toyMaterial, helmHex, max: 3, ...o }).catch(() => null))), CH = makeCheers((r) => `/sports/snow/ui/mtb/head-${CLR[r] ? r : 'fox'}.webp`), clear = () => { for (const Z of [FAR, MIDS]) if (Z) { Z.begin(); Z.end(); } }, SLOTS = [0, 1, 2, 3].filter((i) => i !== S.slot).map((i) => C.start.slots[i]), room = low ? LIMIT.low : LIMIT.high; let A = [], drawn = 0;
  const MT = { N, figs, FAR, MIDS, TAG, CH, get mates() { return A; }, get tris() { return drawn; } };

  // ---------- the figures: loaded while he waits for START, most wanted first ----------
  let job = Promise.resolve(); const want = (kinds) => { const P = poolOf(kinds, CL.rider, { fox: low ? 0 : 1 }); CL.up({ pool: P }); job = job.then(async () => { for (const k of P) { const need = P.filter((x) => x === k).length; while (figs.filter((f) => f.kind === k).length < need && figs.length < 5) if (!await load(k)) break; } }); };
  async function load(kind) {
    try { const file = CLR[kind]; if (!file) return false; if (!files.has(kind)) files.set(kind, await GL.loadAsync(`models/mtb2/${file}-m.glb?v=${X.modelV(file)}`)); const R = await makeRider(E, file, false, copyOf(files.get(kind)), 0, true), L = new Set(); R.root.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) L.add(m); }); for (const m of L) if (!m.transparent) m.alphaHash = true;   /* (so he can fade; a full one is drawn as always) */
      const f = { kind, R, cost: [trisOf(R, 1), trisOf(R, 2)], by: null, op: 1, fade(a) { if (f.op === a) return; f.op = a; for (const m of L) { m.userData.op0 ??= m.opacity; m.opacity = m.userData.op0 * a; } } }; R.root.visible = false; figs.push(f); return true; } catch (e) { console.warn('classmate', kind, e); return false; }
  }
  CL.onMsg = (m) => { if (!m || typeof m !== 'object') return; if (m.near) N.word(m.near); if (m.kinds) want(m.kinds); if (m.cheer) CH.say(m.cheer, m.rider); };
  MT.hello = () => CL.up({ mates: 1 }); MT.reset = () => { N.clear(); A = []; for (const f of figs) { f.by = null; f.R.root.visible = false; } TAG.show([]); CH.clear(); clear(); for (let i = 0; i < 3; i++) BL.hide(i); };

  // ---------- where they ride: he has the middle, they have the two sides ----------
  MT.update = (dt, rdt) => {
    A = N.tick(rdt).sort((a, b) => b.s - a.s); const me = S.st, first = S.phase === 'menu' || S.phase === 'start', done = [];
    for (const m of A) {
      if (!m.st) { const used = A.filter((o) => o !== m && o.st).map((o) => o.n); m.n = [0, 1, 2].find((i) => !used.includes(i)) ?? 0; m.st = newState({ s: m.s, off: SLOTS[m.n] }); m.P = new THREE.Group(); m.B = new THREE.Group(); m.P.add(m.B); m.A = { root: m.P, body: m.B, wb: 0.64, spin() {} }; m.hold = 0; m.push = 0; m.lane = 0; m.posed = false; if (m.s > C.start.riders + 1) m.st.off = 0; }
      const st = m.st, w = m.w; if (!m.lane) { const near = A.filter((o) => o.lane && Math.abs(o.s - m.s) < 9), n = near.reduce((t, o) => t + o.lane, 0); m.lane = n > 0 ? -1 : n < 0 ? 1 : SLOTS[m.n] < 0 ? -1 : 1; if (m.s > C.start.riders + 1) st.off = m.lane * LIMIT.side; }
      const F = T.fork(m.s + 14) || T.fork(m.s), gap = m.s - me.s; if (!F || T.spread(m.s) > 0.95 || first) m.push = 0; else if (!m.push) m.push = gap < 0 ? -1 : 1;   // (where the paths part two riders may cross: then he is drawn a bike length ahead or behind, never inside him)
      let to = m.s + m.push * Math.max(0, 1.8 - Math.abs(gap)), need = 0; if (!first) for (const o of done) if (o.lane === m.lane && (T.spread(m.s) < 0.5 || o.st.k === w.k) && o.st.s - LIMIT.gap < to && o.st.s > to - 4) need = Math.max(need, to - (o.st.s - LIMIT.gap)); m.hold += (Math.min(need, 5) - m.hold) * ease(need > m.hold ? 8 : 1.6, rdt); to -= m.hold;
      st.s = m.posed ? st.s + cl(to - st.s, 0, 30 * rdt) : to; st.v = m.v; st.k = w.k; st.bonus = w.bon; st.fin = w.fin; st.boostT = 0; if (!first) st.off += (m.lane * LIMIT.side - st.off) * (st.s > 6 ? ease(1.2, rdt) : 0); else st.off = SLOTS[m.n]; done.push(m);
      // his height: on the trail, or on the flight the course says; a late right answer throws him higher
      const was = st.air, a = air(st, st.s); st.air = a; if (a) a.ok = true; let up = 0; if (a && a.J && w.air && w.y) { const u = (w.s - a.f.s0) / (a.f.s1 - a.f.s0); if (u > 0 && u < 1) up = cl(w.y - a.f.y(u), 0, 4); } m.up = (m.up || 0) + (up - (m.up || 0)) * ease(a ? 6 : 12, rdt); st.y = a ? a.f.y(a.u) + m.up * sm((1 - a.u) / 0.2) : T.ride(st.s, dOf(st, st.s), st.bonus && !!T.fork(st.s));
      if (was && !a) { st.sqV -= 0.7; m.landT = 0; } m.landT = (m.landT ?? 9) + rdt; st.sqV += (-st.sq * 190 - st.sqV * 15) * rdt; st.sq = cl(st.sq + st.sqV * rdt, -0.2, 0.12); st.far = a ? FAR_AIR : null; st.turn = w.ro && a ? [0, w.ro, 0, 0, 0, 0] : null; st.fall = !a && /^wipeout_fall/.test(w.clip) ? st.fall || {} : null; m.d = Math.abs(st.s - me.s);
    }
    // who gets a full figure: the nearest first, as long as there is room; he keeps it until he is gone
    for (const f of figs) if (f.by && !A.includes(f.by)) { f.by.fig = null; f.by = null; } let left = room + (first ? 4200 : 0); for (const m of A.slice().sort((a, b) => a.d - b.d)) { if (!m.fig) { const f = figs.find((x) => x.kind === m.rider && !x.by) || (m.d > 12 || m.a < 0.2 ? figs.find((x) => x.kind === m.rider && x.by && x.by.d > m.d + 12) : null); if (f && (m.d > 10 || m.a < 0.5 || first)) { if (f.by) f.by.fig = null; f.by = m; m.fig = f; m.snap = true; f.R.wear(m.helm); } } if (m.fig && m.fig.R.helm !== m.helm) m.fig.R.wear(m.helm); const c = m.fig ? m.fig.cost[m.d < 13 || first ? 0 : 1] : 0; m.full = !!m.fig && left >= c; if (m.full) left -= c; }
    for (const f of figs) if (!f.by || !f.by.full) f.R.root.visible = false;
    if (S.phase === 'menu') figs.slice(0, 3).forEach((f, i) => { f.st ||= newState({ off: SLOTS[i] }); f.st.y = T.ride(f.st.s, f.st.off); pose(f.st, f.R, 0, true); f.R.tick(dt); f.R.root.visible = true; });   // (behind the waiting page they stand beside him, so everything is ready to be drawn when START comes)
    for (const m of A) { if (m.full) { if (m.snap) { pose(m.st, m.fig.R, rdt, true); m.fig.R.play('ready', 0); m.snap = false; } act(m, m.fig.R, rdt); } else { pose(m.st, m.A, rdt, !m.posed); m.A.root.position.y += X.lift(m.st, dt); } m.posed = true; }
  };
  MT.list = () => A.filter((m) => m.full).map((m) => [m.st, m.fig.R]);
  // in the air and in a fall his clip is the one his phone plays; on the ground the game's own rules choose it, as for everybody
  function act(m, R, dt) {
    const st = m.st, w = m.w, t = w.ct + w.cs * cl((performance.now() - w.at) / 1000, 0, 1.5); let c = null;
    if (st.air) { if (FLY.test(w.clip) && w.air) { m.air = w.clip; c = w.clip; } else c = m.air || (R.acts.takeoff ? 'takeoff' : 'spring'); } else { m.air = null; if (st.fall) c = w.clip; else if (m.landT < 0.05 && R.cur !== 'land_deep') R.play('land_deep', 0.1); }
    if (c && !R.acts[c]) c = 'trick_tabletop'; const a = c && R.acts[c]; if (!a) { if (m.held) { m.held = false; if (R.cur !== 'land_deep') R.play('ready', 0.15); } return; }
    if (R.cur !== c) R.play(c, 0.12); m.held = true; const d = a.getClip().duration, to = c === w.clip ? t : a.time + dt; a.paused = false; a.enabled = true; a.timeScale = 0; a.time = cl(Math.abs(to - a.time) > 0.35 ? to : a.time + (to - a.time) * ease(9, dt) , 0, d - 0.002);
  }

  // ---------- after the game has placed and hidden them: fade, small figures, shades, names ----------
  MT.after = (quiet) => {
    drawn = 0; for (const Z of [FAR, MIDS]) if (Z) Z.begin(); CH.update(quiet || S.phase !== 'ride'); const names = [], G = X.game, c = E.camera, me = S.st; c.updateMatrixWorld(); _w.copy(S.me.root.position); _w.y += 0.9; _w.project(c); const mx = (_w.x + 1) / 2 * innerWidth, my = (1 - _w.y) / 2 * innerHeight, big = 1.5 / Math.max(1, c.position.distanceTo(S.me.root.position)) * innerHeight / (2 * Math.tan(c.fov * Math.PI / 360));
    A.forEach((m, i) => { const st = m.st; let on, P;
      if (m.full) { const R = m.fig.R; on = R.root.visible; P = R.root.position; m.fig.fade(m.a); drawn += on ? m.fig.cost[R.lv === 2 ? 1 : 0] : 0; }
      else { P = m.P.position; m.mid = !!MIDS && P.distanceTo(c.position) < (m.mid ? MID.to + 4 : MID.to); const e = st.s - me.s, close = !m.mid && (S.phase === 'start' || (me.s < 16 && !me.fin)) && m.d < 9; m.fa = cl((m.fa ?? 1) + (close ? -0.1 : 0.06), 0, 1); on = !!(m.mid || FAR) && m.fa > 0.02 && (S.phase === 'start' || me.fin || (e > -(S.cam ? S.cam.back : 6) - 1.5 && e < 150 && !G.atLens(E, st, m.A) && !G.before(E, st, m.A) && !G.alone(E, st, m.A) && !S.act.covers(P))); if (on) { m.B.scale.multiplyScalar((0.3 + 0.7 * m.a) * m.fa);   /* (right beside him at the start, seen from the side, a far figure is not good enough) */ (m.mid ? MIDS : FAR).put(m.rider, m.helm, m.B); drawn += 290 + (m.mid ? MID.more : 0); } }
      m.seen = on; if (i < 3) { const d = dOf(st, st.s), y = T.inVoid(st.s) || S.big.gone(st.s) ? -99 : T.ride(st.s, d, st.bonus && !!T.fork(st.s)), h = T.heading(st.s), g = (T.ride(st.s + 0.6, d) - T.ride(st.s - 0.6, d)) / 1.2, b = T.bank(st.s); if (on) BL.set(i, P.x, y, P.z, 0.9 * m.a, Math.max(0, P.y - y), _n.set(-g * Math.sin(h) + b * Math.cos(h), 1, -g * Math.cos(h) - b * Math.sin(h)).normalize()); else BL.hide(i); }
      if (on && !quiet && m.a > 0.6 && m.d < LIMIT.names) { _v.set(P.x, P.y + 1.95, P.z).project(c); const x = (_v.x + 1) / 2 * innerWidth, y = (1 - _v.y) / 2 * innerHeight; if (_v.z < 1 && y > innerHeight * 0.17 && y < innerHeight * 0.86 && !(Math.abs(x - mx) < big * 0.55 && Math.abs(y - my) < big * 0.75)) names.push({ i: m.i, name: m.name, x, y, d: m.d }); }
    }); for (let i = A.length; i < 3; i++) BL.hide(i); for (const Z of [FAR, MIDS]) if (Z) Z.end(); TAG.show(names.sort((a, b) => a.d - b.d));
  };
  return MT;
}
