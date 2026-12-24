// FUTURE KIT · the smallest game the shared pieces can stand in (Coder 3, 24 Dec 2026): a solid world, two players, events, a clock. For the first evening of a new game and for test pages (show.html). A big game has its own core and tells host.js itself
//   const GAME = makeStand({ E });     E = makeStage(…) of sports/toy/toystage.js.   It calls setGame(GAME) by itself
//   GAME.G    what the shared pieces are written against: root, add(mesh), box · cyl · ramp({ x, y, z, w, h, d, r, yaw, color, mesh }) (without a colour it is only solid: what one sees is the kit), place, mover(mesh, path), only('a', mesh), on(name, f), emit(name, data), after(secs, f), launch, data, items …
//   GAME.P.a  a player { pos, vel, yaw, ground, … }        GAME.go('a', { x, z }, near)  he walks there by himself        GAME.at('a', [x, y, z], yaw)  he is put there
//   GAME.step(dt, { a: { x, z }, b: { x, z } })     once a picture: the clock, what moves, both players (x, z = where they want to go, 0 .. 1 long, in the world)
//   GAME.draw(dt, FIG)                              their figures (figs.js) follow them
import * as THREE from '/penalty/lib/three.module.min.js';
import { makeWorld, MOVE } from './phys.js?v=2';
import { makeClay } from './forms.js?v=1';
import { material, PEARL } from './future.js?v=1';
import { setGame } from './host.js?v=1';
const V = () => new THREE.Vector3(); let rounds = 0;
export function makeStand({ E, root = new THREE.Group(), a = [1, 0, 0], b = [-1, 0, 0] }) {
  const W = makeWorld(), C = makeClay(), ON = {}, later = [], moving = [], goal = { a: null, b: null }, S = { phase: 'play', mode: 'solo', active: 'a', level: null, film: null, T: 0, n: ++rounds };
  const man = (who) => ({ who, pos: V(), vel: V(), yaw: 0, ground: true, on: null, carry: null, safe: V(), r: MOVE.r, h: MOVE.h, want: { x: 0, z: 0 }, far: false, out: 0, look: null, press: {}, speed: 1, pull: null, lift: 0, air: 0, jumped: false, jump: false, early: 0, leapt: 0, hold: false, hover: 0, hov: 0, hovers: true, twirl: 0, tw: 0, slide: null }), P = { a: man('a'), b: man('b') };
  const solid = (kind, o) => { const s = { kind, x: o.x || 0, y: o.y || 0, z: o.z || 0, w: o.w ?? 1, h: o.h ?? 1, d: o.d ?? o.w ?? 1, r: o.r ?? 0.5, yaw: o.yaw || 0, solid: o.solid !== false, slide: o.slide }; let m = o.mesh && o.mesh.isObject3D ? o.mesh : null;
    if (!m && o.color != null && kind !== 'ramp') { if (kind === 'cyl') C.cyl({ r: s.r, h: s.h, color: o.color, k: o.k || 'shell' }); else C.box({ w: s.w, h: s.h, d: s.d, r: o.round ?? 0.12, color: o.color, k: o.k || 'shell' }); m = C.mesh({ name: 'solid' }); } m = m || new THREE.Object3D(); m.position.set(s.x, s.y, s.z); m.rotation.y = s.yaw; m.solid = W.add(s); s.mesh = m; root.add(m); return m; };
  const G = { E, W, P, S, root, data: {}, items: [], snd: { play() {} }, get T() { return S.T; }, get mode() { return S.mode; }, get playing() { return S.phase === 'play'; }, other: (w) => (w === 'a' ? 'b' : 'a'), mine: () => true, moves: () => true,
    add(o) { root.add(o); return o; }, box: (o) => solid('box', o), cyl: (o) => solid('cyl', o), ramp: (o) => solid('ramp', o), roundBox(w, h, d, r) { C.box({ w, h, d, r, color: PEARL }); return C.geo(); },
    mover(m, path) { m.solid.path = path; moving.push(m); return m; }, place(m, p) { const s = m.solid; if (s) W.place(s, p.x ?? s.x, p.y ?? s.y, p.z ?? s.z, p.yaw ?? s.yaw); m.position.set(p.x ?? m.position.x, p.y ?? m.position.y, p.z ?? m.position.z); if (p.yaw != null) m.rotation.y = p.yaw; },
    only(w, o) { o.traverse((x) => x.layers.set(w === 'a' ? 1 : w === 'b' ? 2 : 0)); return o; }, on(n, f) { (ON[n] = ON[n] || []).push(f); }, emit(n, d = {}) { for (const f of ON[n] || []) f(d); }, after(s, f) { later.push([S.T + s, f]); },
    launch(w, high) { const p = P[w]; p.vel.y = Math.sqrt(2 * MOVE.g * high); p.ground = false; p.on = null; p.jumped = true; } };
  const GAME = { E, S, P, G, W, root, FIG: null, view: () => [{ cam: E.camera, who: S.active }], look: null,
    at(w, [x, y, z], yaw = 0) { const p = P[w]; p.pos.set(x, y, z); p.vel.set(0, 0, 0); p.yaw = yaw; p.on = null; p.ground = true; goal[w] = null; if (GAME.FIG) GAME.FIG[w].cut(); return p; }, go(w, to, near = 0.3) { goal[w] = to && { ...to, near }; }, get busy() { return !!(goal.a || goal.b); },
    step(dt, want = {}) { S.T += dt; W.clock(S.T, dt); for (const m of moving) { const s = m.solid; m.position.set(s.x, s.y, s.z); m.rotation.y = s.yaw; } for (let i = 0; i < later.length; i++) if (later[i][0] <= S.T) later.splice(i--, 1)[0][1]();
      for (const w of ['a', 'b']) { const p = P[w], g = goal[w]; let q = want[w] || { x: 0, z: 0 }; if (g) { const x = g.x - p.pos.x, z = g.z - p.pos.z, d = Math.hypot(x, z); if (d < g.near) goal[w] = null; else { const k = Math.min(1, d / 0.6) * (g.v || 1); q = { x: x / d * k, z: z / d * k }; } }
        p.want = q; W.step(p, q, dt); p.air = p.ground ? 0 : p.air + dt; const v = Math.hypot(q.x, q.z); if (v > 0.05) { let d = Math.atan2(q.x, q.z) - p.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); p.yaw += d * (1 - Math.exp(-11 * dt)); } } },
    draw(dt, FIG = GAME.FIG) { if (!FIG) return; GAME.FIG = FIG; for (const w of ['a', 'b']) { const p = P[w]; FIG[w].update(dt, { pos: p.pos, yaw: p.yaw, vx: p.vel.x, vz: p.vel.z, ground: p.ground, vy: p.vel.y, carry: 0, look: p.look, hold: 0, cams: [E.camera] }); } } };
  GAME.at('a', a); GAME.at('b', b); setGame(GAME); return GAME;
}
