// PENALTY STAR, the new look: what happens after the tap (23 Dec 2026, C2). The run-up, the kick, the flight, the dives, the net, the cheering, and a camera for each of them.
// Everything runs on the world's clock (slow motion slows all of it together). Places: the ball on the spot at z = 9, the goal line z = 0, the shooter looks along -z, the keeper along +z.
import * as THREE from './lib/three.module.min.js';
import * as C from './pk2cam.js?v=1';
import { HIT, reachOf } from './pk2act.js?v=3';
import { diveRoot } from './foxmoves.js?v=5';

const V = THREE.Vector3, G = C.G, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, out = (t) => 1 - (1 - cl(t)) ** 2.2, mix = (a, b, t) => a + (b - a) * t, D2 = 180 / Math.PI, sg = (x) => (x < 0 ? -1 : 1);

export function makeShots(X) {
  const { E, W, F, R, ball, B, FX, snd, say } = X, cam = E.camera, SPOT = new V(0, G.ball, G.spot), _a = new V(), _b = new V(), _c = new V(), _ax = new V();
  // ---------- the camera: one function of time gives place, look, opening; a cut, or a glide from where the lens is now
  const CAM = { f: null, t: 0, g: 0, gt: 0, from: null, v: null, shake: 0, who: null };
  const fv = (h, v = 0) => 2 * Math.atan(Math.max(h / cam.aspect, v)) * D2;   // (sees at least h to each side and v up and down, as tangents)
  const wide = () => C.wideOf(cam.aspect), up = (a, b) => mix(a, b, wide());
  function view(f, glide = 0) { CAM.from = glide && CAM.v ? CAM.v : null; CAM.f = f; CAM.t = 0; CAM.g = glide; CAM.gt = 0; }
  function moveCam(dt, rdt) { if (!CAM.f) return; CAM.t += dt; CAM.gt += rdt; let v = CAM.f(CAM.t, CAM.gt); if (CAM.from) { const k = sm(CAM.gt / CAM.g), o = CAM.from, l = (a, b) => a.map((q, i) => mix(q, b[i], k)); v = { pos: l(o.pos, v.pos), look: l(o.look, v.look), fov: mix(o.fov, v.fov, k), roll: mix(o.roll || 0, v.roll || 0, k), net: mix(o.net ?? 1, v.net ?? 1, k) }; if (k >= 1) CAM.from = null; } CAM.v = v;
    C.setCam(cam, v); E.shakeA = Math.max(0, E.shakeA - rdt * 2.4); if (E.shakeA > 0) { const s = E.shakeA * E.shakeA * 0.16; cam.position.x += (Math.random() - 0.5) * s; cam.position.y += (Math.random() - 0.5) * s; cam.rotateZ((Math.random() - 0.5) * s * 0.16); cam.updateMatrixWorld(); }
    W.net.look(v.net ?? 1); }

  // ---------- slow motion as a window on the world's clock
  const slow = (t, a, b, k = 0.14, e = 0.05) => { const w = sm((t - a + e) / e) * (1 - sm((t - b) / e)); E.timeScale = E.slow = 1 - (1 - k) * w; }, real = () => { E.timeScale = E.slow = 1; };

  // ---------- one movement at a time: act(t, dt) every frame; the promise ends at `end` seconds
  const S = { t: 0, act: null }; const eyes = (f = null, r = null) => { F.look = f; R.look = r; }, play = (act, end) => { eyes(); S.act = act; S.t = 0; return E.until(() => S.t >= end); };
  const face = (A, x, z) => { A.root.rotation.set(0, Math.atan2(x, z), 0); };

  // ---------- measured once: where the toe is at the contact, where the leading hand is at the stretch
  F.root.position.set(0, 0, 0); F.root.rotation.set(0, Math.PI, 0); F.do('kick', HIT.kick, Infinity, 0); const toeOf = (n) => { const m = F.clip(n); return m ? new V(-m.ball[0], 0, G.ball + 0.05 - m.ball[2]) : F.foot('R').clone(); }, toeF = toeOf('kick'); F.root.rotation.set(0, 0, 0);
  // the newer moves (Blender E): waiting, go, run-up and kick are made for each other. Without the file: the old key poses
  const RUNK = { clip: !!(F.clip('runup') && F.clip('kick')) };
  // Rob's clip says where the ball is from his feet: turned round, and seen as a toe like Foxino's
  const toeR = new V(-R.kickAt.ball.x, 0, G.ball + 0.05 - R.kickAt.ball.z);
  const TURN = { high: 0.78, low: 1.3 }, RE = { F: { high: reachOf(F, 'k_dive_high_L', 'R', HIT.high, -TURN.high), low: reachOf(F, 'k_dive_low_L', 'L', HIT.low, -TURN.low) } };

  // ---------- the run-up and the kick, for both: s = how far he is on his way (0 .. 1, 1 = the toe on the ball). While the question is up he waits at the start; `set` = the word is chosen, he rocks back; then three steps, the last one long, and the kick
  function runner(A, start) { const fox = A === F, toe = fox ? toeF : toeR, end = new V(SPOT.x - toe.x, 0, SPOT.z + G.ball + 0.05 - toe.z), from = new V(...start), way = end.clone().sub(from), dist = Math.hypot(way.x, way.z), yaw = Math.atan2(way.x, way.z), tc = fox ? HIT.kick : HIT.rkick, clip = !fox || RUNK.clip, m = clip ? (fox ? F.clip('kick') : R.J.clips.runup) : null, LAST = clip ? 0.38 : Math.min(0.62, dist * 0.45), sK = 1 - LAST / dist, T = 0.56; let kick = fox ? 'kick' : 'kick_R', wt = 0; const fix = new V();
    const place = (s, w = 0, back = 0, turn = 0) => { A.root.position.set(from.x + way.x * s + fix.x * w, 0, from.z + way.z * s - back + fix.z * w); A.root.rotation.set(0, mix(yaw, Math.PI * sg(yaw), turn), 0); };
    return { dist, sK, tc, wait(dt, first) { wt += dt; place(0); A.do('wait', wt, first ? Infinity : 14, dt); }, set(t, dt) { place(0); A.do(clip ? 'go' : 'wait', t, 20, dt); },
      // from there to the ball in T seconds, then the kick; t = 0 is the start of the run. Returns the time of the contact
      plan(type = '') { if (RUNK.clip && (type === 'chip' || type === 'curl') && F.clip(type)) { kick = type; const q = toeOf(type); fix.set(toe.x - q.x, 0, toe.z - q.z); } this.t1 = T + tc; this.go = (t, dt) => { const run = t < T, u = t - T;
          if (clip) { place(run ? sK * Math.pow(t / T, 1.5) : Math.min(1, sK + (1 - sK) * u / m.still), cl(t / T), 0, sm((u + 0.16) / 0.28)); const len = fox ? F.clip(kick).T : R.J.clips[kick].length; if (u > len) A.do('wait', u - len, 14, dt); else A.do(run ? 'runup' : kick, run ? t : u, 20, dt); return; }   // (afterwards he stands and looks how it ends)
          place(run ? sK * Math.pow(t / T, 1.5) : Math.min(1, sK + (1 - sK) * out(u / tc)), 0, u > tc ? Math.min(0.55, (u - tc) * 1.1) : 0, run ? 0 : sm(u / tc)); if (run) A.do('run', t / T * 9, 22, dt); else A.do(kick, u, u < 0.1 ? 30 : 60, dt); }; return this.t1; } }; }
  // the keeper until he has to go: he waits on the balls of his feet, and in the last 0.3 s before his dive he hops and comes down low (left = seconds until the dive). His clock runs on from the question to the kick
  let KT = 0; const HOP = 0.3, guard = (A, dt, left = 9, first = false) => { const fox = A === F, hop = fox ? 'k_set' : 'set'; KT = first ? 0 : KT + dt; { const u = KT % 3.6; if (left < 1.5 && u > 1.4 && u < 2.3) { KT += Math.ceil((2.35 - u) / 0.45) * 0.45; A.again = true; } }   /* (he claps his gloves only while nobody runs up) */
    if (left < HOP && (fox ? F.clip(hop) : R.J.clips[hop])) A.do(hop, HOP - left, 14, dt); else A.do(fox ? 'k_ready' : 'ready', KT, first ? Infinity : 14, dt); };

  // ---------- the ball's flight: a bend to the bubble, then straight on with a little gravity
  function flight(to, T, o = {}) { const P0 = SPOT.clone(), P1 = P0.clone().lerp(to, 0.5); P1.x += o.bend || 0; P1.y = o.top != null ? o.top : Math.max(P0.y, to.y) + (o.lift ?? 0.3); const v = to.clone().sub(P1).multiplyScalar(2 / T); return { T, v, to: to.clone(), at(t, q = new V()) { if (t <= T) { const u = cl(t / T), a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u; return q.set(a * P0.x + b * P1.x + c * to.x, a * P0.y + b * P1.y + c * to.y, a * P0.z + b * P1.z + c * to.z); } const s = t - T; return q.set(to.x + v.x * s, Math.max(G.ball, to.y + v.y * s - 2.5 * s * s), to.z + v.z * s); }, when(z) { return T + (to.z - z) / -v.z; } }; }
  const BL = { v: new V(), spin: new V(), last: new V(), mode: '' };
  const putBall = (p, dt) => { BL.last.copy(ball.position); ball.position.copy(p); if (dt > 0) { BL.v.subVectors(p, BL.last).divideScalar(dt); const l = BL.v.length(); if (l > 0.05) ball.rotateOnWorldAxis(_ax.set(BL.v.z, 0, -BL.v.x).normalize(), Math.min(1.2, l * dt / G.ball * 0.55)); } };
  // free ball: gravity, bounces on the grass, stays in the net once it is in
  const freeBall = (dt) => { if (dt <= 0) return; const p = ball.position, v = BL.v; v.y -= 9.8 * dt; p.addScaledVector(v, dt); if (p.y < G.ball) { p.y = G.ball; if (v.y < -1.2) snd.bounce(cl(-v.y / 8)); v.y = v.y < -0.9 ? -v.y * 0.52 : 0; v.x *= 0.82; v.z *= 0.82; } if (BL.mode === 'net') { const z = W.net.at(p.x, p.y) + G.ball * 0.95; if (p.z < z) { p.z = z; v.z = Math.max(v.z, 0) * 0.3; } p.x = cl(p.x, -G.hw + 0.2, G.hw - 0.2); } const l = Math.hypot(v.x, v.z); if (l > 0.05) ball.rotateOnWorldAxis(_ax.set(v.z, 0, -v.x).normalize(), l * dt / G.ball); };
  const intoNet = (k) => { const p = ball.position; W.net.hit(p.x, p.y, k); BL.mode = 'net'; BL.v.set(BL.v.x * 0.05, 0.4, 0.2); snd.net(); };

  // ---------- a dive that meets the ball: C = where the glove is at tHit. The body leaves the ground, turns, is at its highest point at the contact and falls
  // after a dive that did not help: he ends it, gets up and is sad
  const DV = { nm: '', u: 0 }, robOn = (dt) => { DV.u += dt; const c = R.J.clips[DV.nm]; if (!c) return; if (DV.u < c.length) R.do(DV.nm, DV.u, 20, dt); else if (c.up && typeof c.up === 'string' && DV.u < c.length + R.J.clips[c.up].length) R.do(c.up, DV.u - c.length, 12, dt); else R.do('sad', DV.u - c.length - 1.2, 8, dt); };
  const EARLY = 0.08, soon = (u) => (u < 0.12 ? 3 * (u + EARLY) ** 2 : u);   // (a dive starts a little earlier and gets faster and faster: the arms don't fly up in one picture. From 0.12 s on it is the clip's own time)
  function robDive(kind, c, tHit, o = {}) { const L = c.x >= 0, k = L ? 1 : -1, q = R.reach(c.y > 1.5 ? 'high' : c.y > 0.5 ? 'mid' : 'low', L), miss = o.name === 'miss', nm = miss ? (L ? 'miss_L' : 'miss_R') : q.name, h = q.t, x0 = R.root.position.x, z0 = R.root.position.z, x1 = c.x - q.p.x, z1 = cl(c.z - q.p.z, -0.1, 0.9), lift = miss ? 0 : c.y - q.p.y, vx = (x1 - x0) / (h - q.off), land = q.land + Math.max(0, lift) * 0.25;
    return { side: q.side, start: tHit - h, at(t, dt) { const u = t - (tHit - h); if (u < -EARLY) { guard(R, dt, -u - EARLY); return; } const g = cl((u - q.off) / (h - q.off)), s = Math.max(0, u - h), w = cl(s / (land - h)); R.root.position.x = mix(x0, x1, Math.pow(g, 0.85)) + vx * 0.5 * (1 - Math.exp(-3.4 * s)) / 3.4; R.root.position.z = mix(z0, z1, g); R.root.rotation.set(0, 0, 0); DV.nm = nm; DV.u = Math.max(0, u);
        R.do(nm, soon(u), 60, dt, lift * (u < h ? 1 - (1 - g) ** 2 : 1 - w * w)); return u; } }; }
  // Foxino's dives from Blender E: both hands close round the ball; diveRoot says where he is at every moment
  function foxDive(nm, m, c, tHit) { const home = F.root.position.clone().setY(0), to = c.clone(), p = new V(), start = tHit - m.hit; to.z = cl(c.z, 0.45, 1.1);
    return { side: 'ball', start, at(t, dt) { const u = t - start; if (u < -EARLY) { guard(F, dt, -u - EARLY); return; } diveRoot(m, u, home, to, p); F.root.position.x = p.x; F.root.position.z = p.z; F.root.rotation.set(0, 0, 0); F.do(nm, soon(u), 60, dt, p.y); return u; } }; }
  function dive(A, kind, c, tHit, o = {}) { if (A === R) return robDive(kind, c, tHit, o); { const nm = `k_${o.name || (kind !== 'low' ? 'dive_high' : 'dive_low')}_${c.x >= 0 ? 'L' : 'R'}`, m = F.clip(nm); if (m) return foxDive(nm, m, c, tHit); } const fox = A === F, L = c.x >= 0, k = L ? 1 : -1, hi = kind !== 'low', re = RE[fox ? 'F' : 'R'][hi ? 'high' : 'low'], h = re.t, off = 0.13, p = re.p, x0 = A.root.position.x, x1 = c.x - k * p.x, lift = Math.max(0, c.y - p.y), z0 = A.root.position.z, z1 = cl(c.z - p.z, -0.1, 0.9), side = (hi ? 'R' : 'L') === 'R' ? (L ? 'R' : 'L') : L ? 'L' : 'R', nm = (fox ? 'k_' : '') + (o.name || (hi ? 'dive_high' : 'dive_low')) + (L ? '_L' : '_R'), th = TURN[hi ? 'high' : 'low'], vx = (x1 - x0) / (h - off);
    return { side, start: tHit - h, at(t, dt) { const u = t - (tHit - h); if (u < 0) { guard(A, dt, -u); return; } const g = cl((u - off) / (h - off)), s = Math.max(0, u - h); A.root.position.x = mix(x0, x1, Math.pow(g, 0.85)) + vx * 0.5 * (1 - Math.exp(-3.4 * s)) / 3.4; A.root.position.z = mix(z0, z1, g); const y = u < h ? lift * (1 - (1 - g) ** 2) : lift - 4.9 * s * s;
        let turn = 0; if (fox) { const fall = Math.max(0.3, Math.sqrt(lift / 4.9)); turn = u < off ? 0.2 * sm(u / off) : u < h ? mix(0.2, th, out(g)) : mix(th, 1.5, sm(s / fall)); A.root.rotation.set(0, 0, -k * turn); } else A.root.rotation.set(0, 0, 0);
        A.do(nm, u, u < 0.1 ? 26 : 60, dt, Math.max(0, y)); return u; } }; }

  // ================================================= the question =================================================
  let RUN = null, keepNow = false;
  const corner = (k, keep) => { const [x, y] = C.BUBBLES[k]; return new V(keep ? -x : x, y, G.bubZ); };
  function ask(keep) { keepNow = keep; real(); S.act = null; BL.mode = ''; W.net.reset(); W.show('back', !keep); const a = cam.aspect; ball.visible = true; ball.position.copy(SPOT); ball.rotation.set(0.4, 0.3, 0); F.keeper(keep); W.hush(false);
    if (keep) { F.root.position.set(0, 0, G.keep); face(F, 0, 1); guard(F, 0, 9, true); RUN = runner(R, C.ROB_START); R.face('focus'); F.fox.face('happy'); } else { R.root.position.set(0, 0, G.keep); face(R, 0, 1); guard(R, 0, 9, true); R.face('happy'); RUN = runner(F, C.foxStart(a)); F.fox.face('happy'); }
    RUN.wait(0, true); { const at = C.bubblesAt(keep, a).map((q) => new V(q.x, q.y, q.z)); eyes(keep ? [ball.position, ...at] : [...at, ball.position], ball.position); } view((t, rt) => { const v = keep ? C.askKeep(cam.aspect) : C.askShoot(cam.aspect), q = 1 - sm(rt / 0.7); return { ...v, pos: [v.pos[0], v.pos[1] + 0.12 * q, v.pos[2] + (keep ? -0.35 : 0.8) * q] }; }); CAM.who = keep ? 'keep' : 'shoot'; }
  // while the question is up: the shooter waits for the whistle, the keeper on the balls of his feet, both in real time (only the stadium behind them runs slowly)
  function askTick(rdt) { if (!RUN) return; RUN.wait(rdt); guard(keepNow ? F : R, rdt); }
  // the word is chosen: the world runs on, the shooter rocks back and starts
  function set() { if (!RUN) return; real(); S.t = 0; S.act = (t, dt) => { RUN.set(t, dt); guard(keepNow ? F : R, dt); }; }
  const bubbleItems = (q, keep) => { const at = C.bubblesAt(keep, cam.aspect); return q.opts.map((o, i) => ({ text: o.text, ...at[i] })); };
  // from their places in the question to the corners of the goal
  const slideBubbles = (keep) => { const from = B.list.map((c) => (c.it ? { x: c.it.x, y: c.it.y, z: c.it.z, r: c.it.r } : null)); return (k) => { const e = sm(k); B.list.forEach((c, i) => { if (!c.it || !from[i]) return; const o = from[i], q = corner(i, keep); c.it.x = mix(o.x, q.x, e); c.it.y = mix(o.y, q.y, e); c.it.z = mix(o.z, q.z, e); c.it.r = mix(o.r, G.bubR * 0.92, e); }); }; };

  // ================================================= Foxino shoots =================================================
  const TYPES = { normal: { T: 0.55 }, curl: { T: 0.72, bend: 1.9 }, power: { T: 0.36, bend: 0.1, lift: 0.06 }, chip: { T: 1.02, top: 5.0 } };
  const grass = (o = {}) => (t) => ({ pos: [up(0.3, 1.15), 0.3, up(12.4, 11.7) - t * 0.35], look: [up(0.0, -0.15), up(2.0, 1.32), 5], fov: fv(up(0.3, 0.66), 0.4), roll: o.roll || 0 });
  const front = () => (t) => ({ pos: [up(-1.35, -1.75), 0.3, up(6.3, 6.6) + t * 0.35], look: [up(-0.12, 0.15), up(1.0, 0.78), 9.9], fov: fv(up(0.25, 0.5), 0.3), roll: 0.06 });
  const sideOn = () => (t) => ({ pos: [up(-2.9, -3.6), 0.36, up(7.9, 7.5) + t * 0.15], look: [up(0.02, 0.1), up(0.98, 0.82), up(9.35 + 0.55 * (1 - sm(t / 0.34)), 8.9)], fov: fv(up(0.3, 0.62), 0.32), roll: 0.03 });
  // behind the ball in the air; it stays in front of the goal, so the net and the bubble fill the picture
  const chase = (x, y) => (t) => { const p = ball.position, z0 = up(5.3, 4.4), z = Math.max(p.z + 2.3, z0), k = cl((z - z0) / 5.6); return { pos: [mix(x * up(0.4, 0.5), p.x * 0.7 + 0.12, k), mix(up(1.25, 1.15), 0.62 + p.y * 0.35, k), z], look: [mix(x * up(0.68, 0.6), p.x * 0.8, k), mix(mix(1.7, y, 0.35), p.y * 0.6 + 0.35, k), -1.2], fov: fv(up(0.3, 0.6), 0.4) + (1 - k) * -4, roll: -0.02 * sg(x) }; };
  const glove = (c, A, side) => (t) => { const m = A.root.position.x * 0.45 + A.hand(side, _c).x * 0.55; return { pos: [c.x * up(0.34, 0.4), mix(0.8, c.y, 0.3), up(5.7, 4.7) - t * 0.4], look: [c.x * up(0.1, 0.2) + m * up(0.86, 0.7), mix(0.95, c.y, 0.5) - up(0.1, 0), 0.3], fov: fv(up(0.29, 0.6), 0.38), roll: 0.035 * sg(c.x) }; };

  async function shoot(p) {   // p: { q, shot, dive, goal, type, n }
    const ty = TYPES[p.type] || TYPES.normal, b = corner(p.shot, false), sx = sg(b.x), tc = RUN.plan(p.type), D = 0.22, f = flight(b, ty.T, { bend: ty.bend ? sx * ty.bend : -sx * 0.45, lift: ty.lift, top: ty.top }), tB = tc + f.T, how = p.goal ? '' : p.save, cz = 0.62, cp = f.at(f.when(cz)), tH = tc + f.when(cz), tN = tc + f.when(W.net.at(b.x, b.y) + 0.2); let st = 0, dv, ev = {}; void D;
    const once = (k, on, fn) => { if (on && !ev[k]) { ev[k] = 1; fn(); } };
    if (p.goal) { const beaten = p.type === 'power', late = p.type === 'chip'; dv = beaten ? dive(R, b.y > 1.4 ? 'high' : 'low', new V(b.x - sx * 0.55, b.y - 0.15, 0.6), tH + 0.17) : dive(R, 'high', new V(-sx * 1.9, 1.35, 0.6), late ? tc + 0.5 : tH + 0.02, { name: 'miss' }); }
    else dv = dive(R, b.y > 1.4 ? 'high' : 'low', cp, tH);
    const near = p.type === 'power' ? front() : p.type === 'chip' || p.type === 'curl' ? sideOn() : null; if (!near) view(grass({ roll: 0.02 * sx }), 0.6); if (p.type === 'power') { snd.charge(); FX.power && FX.power(_a.copy(SPOT).setY(0.3)); }
    const act = (t, dt) => { R.look = ball.position; RUN.go(t, dt); dv.at(t, dt); if (near) once('near', p.type === 'power' || t > up(0.41, 0.3), () => view(near));   // (from behind until he is close enough to be in the near picture)
      if (t < tc) { slow(t, tc - 0.055, tc + 0.02, p.type === 'power' ? 0.09 : 0.13); once('step', t > tc - HIT.kick, () => snd.step()); }
      else { once('hit', true, () => { snd.kick(p.type); E.shake(p.type === 'power' ? 1 : 0.5); FX.hit && FX.hit(_a.copy(SPOT), 0.5); FX.dust && FX.dust(_b.set(0, 0.03, SPOT.z + 0.1), 0.6); say.speed(p.kmh); });
        once('fly', t > tc + (p.type === 'chip' ? 0.3 : 0.045), () => view(p.goal ? chase(b.x, b.y) : p.type === 'chip' ? chase(b.x, b.y) : glove(cp, R, dv.side), p.goal ? 0.16 : 0));
        if (p.goal) slow(t, p.type === 'power' ? tB - 0.02 : tB - 0.03, tB + 0.05, 0.3); else slow(t, tH - 0.07, tH + 0.05, 0.11); }
      if (t < tc) { ball.position.copy(SPOT); return; }
      if (st === 0) { putBall(f.at(t - tc, _a), dt); if (p.type === 'power' && FX.fire) FX.fire(ball.position, dt); once('pop', t > tB - 0.012, () => { X.pop(p.shot, p.goal); });
        if (p.goal && t >= tN) { st = 1; intoNet(p.type === 'power' ? 1.35 : p.type === 'chip' ? 0.55 : 1); E.shake(0.7); X.result(true); W.cheer(1, null, 2.6); }
        if (!p.goal && t >= tH) { st = 1; X.result(false); snd.glove(); E.shake(0.6); FX.hit && FX.hit(cp, 0.34); W.cheer(1, 1, 2.2); deflect(how, cp, R, dv, sx); } }
      else if (BL.mode === 'hand') { R.hand(dv.side, _a); _a.y = Math.max(_a.y, G.ball); putBall(_a, dt); } else if (BL.mode === 'path') BL.go(dt); else freeBall(dt); };
    await play(act, (p.goal ? tN : tH) + 0.02);
    if (p.goal) { await E.until(() => S.t > tN + (p.type === 'chip' ? 0.5 : 0.42)); real(); }
    else { await E.until(() => S.t > tH + 0.75); real(); }
  }

  // what becomes of the ball after the glove: 'catch' it stays in his hand · 'tip' over the bar · 'post' against the post and back to the shooter
  function deflect(how, c, A, dv, sx) { const go = (pts, then) => { let i = 0, t = 0; BL.mode = 'path'; BL.go = (dt) => { t += dt; while (i < pts.length - 1 && t > pts[i][1]) { t -= pts[i][1]; i++; if (pts[i][2]) pts[i][2](); } const [a, T, , arc] = pts[i], n = pts[i + 1] ? pts[i + 1][0] : null; if (!n || (i === pts.length - 2 && t >= T)) { putBall(n || a, dt); BL.mode = then || ''; return; } const u = cl(t / T); putBall(_c.copy(a).lerp(n, u).setY(mix(a.y, n.y, u) + (arc || 0) * 4 * u * (1 - u)), dt); }; };
    if (how === 'tip') go([[c.clone(), 0.2], [new V(c.x * 1.08, G.h + 0.62, -0.35), 0.9, null, 0.9], [new V(c.x * 1.5, 2.6, -8.4), 9]], 'gone');
    else if (how === 'post') { const post = new V(sx * (G.hw + 0.02), Math.max(0.5, c.y * 0.9), 0.2); go([[c.clone(), 0.13], [post, 0.62, () => { snd.post(); E.shake(0.8); FX.hit && FX.hit(post, 0.7); }, 0.7], [X.bonk ? X.bonk() : new V(0, 0.2, 6), 9]], 'bonk'); }
    else BL.mode = 'hand'; }

  // ---------- after a goal: he celebrates (another way each time), the crowd goes mad
  const joys = [
    // knees over the wet grass, arms wide
    () => { const a = new V(-1.6, 0, 5.4), d = new V(-0.86, 0, -0.5).normalize(); return { cam: (t) => { const p = F.root.position, hi = F.clip('c_slide') ? 1 - sm((t - 0.1) / 0.45) : 0, far = up(3.1, 2.7) + 0.75 * hi; return { pos: [p.x + d.x * far + 0.5, 0.42, p.z + d.z * far + 0.7], look: [p.x, up(0.92, 0.72) + 0.12 * hi, p.z], fov: fv(up(0.27, 0.62), 0.36), roll: 0.05 }; }, act: (t, dt) => { const m = F.clip('c_slide'); let s = 4.4 * (1 - Math.exp(-1.5 * t)) / 1.5, u = t, wet = t < 0.9;
      if (m) { const w = cl(t - m.down, 0, m.stop - m.down); s = m.speed0 * (Math.min(t, m.down) + w - w * w / (2 * (m.stop - m.down))); wet = t > m.down - 0.05 && t < m.stop - 0.2; if (t > m.T) u = m.T - 0.07 * (1 - Math.cos((t - m.T) * 6)); }   // (two steps, down on his knees, slower and slower; then he only breathes)
      F.root.position.copy(a).addScaledVector(d, s); face(F, d.x, d.z); F.do('c_slide', u, 20, dt); if (wet && FX.dust && Math.random() < dt * 22) FX.dust(_a.copy(F.root.position).addScaledVector(d, 0.26).setY(0.05), 0.42, [0xffffff, 0xbff1ff, 0x8fe9ff]); } }; },
    () => { const a = new V(-1.2, 0, 6.2), d = new V(-0.8, 0, -0.6); return { cam: (t) => ({ pos: [a.x + d.x * 3.1 + 0.35, 0.5, a.z + d.z * 3.1 + 0.5], look: [a.x, up(1.05, 0.95), a.z], fov: fv(up(0.27, 0.62), 0.4), roll: -0.04 }), act: (t, dt) => { F.root.position.copy(a); face(F, d.x, d.z); const u = (t % 0.72) / 0.72; F.do('c_jump', t, 20, dt, u < 0.72 ? 0.5 * Math.sin(Math.PI * u / 0.72) : null); } }; },
    () => { const c = new V(-2.2, 0, 4.6), r = 1.5; return { cam: (t) => { const p = F.root.position, k = up(0.8, 0.45); return { pos: [c.x - 3.2, 0.55, c.z - 1.9], look: [mix(c.x, p.x, k), up(0.95, 0.8), mix(c.z + 0.3, p.z, k)], fov: fv(up(0.34, 0.66), 0.38), roll: 0.03 }; },   /* (the picture turns with him) */ act: (t, dt) => { const a = 0.55 + t * 1.95; F.root.position.set(c.x + Math.cos(a) * r, 0, c.z + Math.sin(a) * r); face(F, -Math.sin(a), Math.cos(a)); F.root.rotation.order = 'YXZ'; F.root.rotation.z = 0.22; F.do('c_plane', F.clip('c_plane') ? t * r * 1.95 / F.clip('c_plane').speed : t * 11, 20, dt); } }; },
    () => { const a = new V(-1.4, 0, 5.8), d = new V(-0.72, 0, -0.69); return { cam: (t) => ({ pos: [a.x + d.x * 3.0 + 0.4, 0.62, a.z + d.z * 3.0 + 0.3], look: [a.x, up(0.98, 0.85), a.z], fov: fv(up(0.27, 0.6), 0.38), roll: 0.03 * Math.sin(t * 3.8) }), act: (t, dt) => { F.root.position.copy(a); face(F, d.x, d.z); F.do('c_dance', t, 20, dt); } }; }];
  if (F.clip('c_point')) joys.push(() => { const a = new V(-1.3, 0, 5.6), d = new V(-0.55, 0, -0.83); return { cam: (t) => ({ pos: [a.x + d.x * 3.2 - 0.5, 0.5, a.z + d.z * 3.2 + 0.2], look: [a.x, up(1.02, 0.92), a.z], fov: fv(up(0.28, 0.62), 0.4), roll: 0.04 - 0.03 * t }), act: (t, dt) => { F.root.position.copy(a); face(F, d.x, d.z); F.do('c_point', t * 1.2, 20, dt); } }; });   // to the crowd, then to the sky
  async function joy(n, secs = 1.75) { const j = joys[n % joys.length](); F.root.rotation.order = 'XYZ'; ball.visible = true; view(j.cam); let e = 0; FX.confetti && FX.confetti(_a.copy(F.root.position).setY(2.4)); await play((t, dt) => { j.act(t, dt); freeBall(dt); robOn(dt); if (!e && t > 0.5) { e = 1; FX.confetti && FX.confetti(_a.copy(F.root.position).add(_b.set(0.6, 2.6, 0.4))); } }, secs); F.root.rotation.order = 'XYZ'; F.root.rotation.set(0, F.root.rotation.y, 0); }

  // ---------- after a save: Rob is proud, and something short and funny happens to Foxino
  // a really good shot: Rob looks after the ball, straightens up and claps (a good loser)
  async function robWow() { const x = cl(R.root.position.x, -1.2, 1.2), z = 0.45; W.show('back', true); R.root.rotation.set(0, 0, 0); R.face(''); view((t) => ({ pos: [x - up(0.55, 1.0), 0.72, z + up(4.3, 3.7) - t * 0.25], look: [x + up(0, 0.15), up(1.12, 1.0), z], fov: fv(up(0.27, 0.58), 0.4), roll: -0.03 })); let c = 0;
    await play((t, dt) => { R.root.position.set(x, 0, z); face(R, 0, 1); R.do('wow', t + 0.12, t ? 14 : Infinity, dt); if (!c && t > 0.85) { c = 1; snd.clap(); } freeBall(dt); F.root.position.set(-0.4, 0, 8.6); face(F, 0, -1); F.do('c_jump', t, 12, dt); }, 1.62); }
  async function robSaved(p) { const how = p.save, x = R.root.position.x; F.fox.face('oops');
    if (how === 'post') { const h = new V(-0.1, 0, 7.6); face(F, 0, -1); view((t) => ({ pos: [up(0.9, 1.6), 0.7, 4.4], look: [-0.1, up(0.8, 0.75), 7.6], fov: fv(up(0.24, 0.6), 0.34), roll: -0.04 })); BL.mode = 'path'; const a = new V(1.2, 2.5, 3.2), b = h.clone().setY(1.42); let hit = 0; ball.position.copy(a);
      await play((t, dt) => { F.root.position.copy(h); const u = cl(t / 0.34); if (!hit) { putBall(_a.copy(a).lerp(b, u).setY(mix(a.y, b.y, u) + 0.5 * 4 * u * (1 - u)), dt); F.do('ready', t, 20, dt); if (u >= 1) { hit = t; snd.bonk(); E.shake(0.5); FX.reward && FX.reward(_a.set(0, 1.6, 7.5), 0.6); BL.mode = ''; BL.v.set(-1.5, 3.1, 0.3); /* (to his side: it must not land between his face and the lens) */ } } else { freeBall(dt); F.do('s_sit', t - hit, 16, dt); } }, 1.75); }
    else { const n = how === 'tip' ? 'win' : 'hold'; face(R, 0, 1); R.root.position.set(cl(x, -1.6, 1.6), 0, 0.5); const rx = R.root.position.x; view((t) => ({ pos: [rx + up(0.5, 0.9), 0.62, up(4.5, 3.9) - t * 0.2], look: [rx, up(1.12, 1.0), 0.4], fov: fv(up(0.27, 0.58), 0.4), roll: 0.03 })); R.face('happy'); if (n === 'hold') BL.mode = 'top'; await play((t, dt) => { R.root.rotation.set(0, 0, 0); R.do(n, t, 16, dt); if (n === 'hold') putBall(R.top(_a), 0); F.root.position.set(-0.4, 0, 8.4); face(F, 0, -1); F.do('s_head', t, 10, dt); }, 1.35); } }

  // ================================================= Foxino in goal =================================================
  const behind = (c, m = 1) => (t) => { const p = ball.position, k = cl(p.z / 9); return { pos: [c.x * m * mix(0.34, up(0.4, 0.46), k), mix(1.3, 1.6, k), up(-3.9, -3.7) - (1 - m) * 0.6], look: [c.x * m * mix(0.62, 0.3, k), mix(mix(1.2, c.y, 0.4), 1.25, k), 1.6], fov: fv(up(0.36, 0.72), 0.44), net: 0.22, roll: -0.04 * sg(c.x) * (1 - k) }; };
  async function keep(p) {   // p: { shot, dive, goal, save }
    const b = corner(p.shot, true), d = corner(p.dive, true), T = 0.8, tc = RUN.plan(), f = flight(b, T, { bend: -sg(b.x) * 0.4, lift: 0.35 }), cz = 0.6, tH = tc + f.when(cz), cp = f.at(f.when(cz)), sx = sg(b.x), tN = tc + f.when(W.net.at(b.x, b.y) + 0.2), slide = slideBubbles(true), ev = {}; let st = 0; const once = (k, on, fn) => { if (on && !ev[k]) { ev[k] = 1; fn(); } };
    const dv = !p.goal ? dive(F, b.y > 1.4 ? 'high' : 'low', cp, tH) : dive(F, d.y > 1.4 ? 'high' : 'low', new V(d.x * (d.x * b.x < 0 ? 0.62 : 1), d.y, 0.6), tH + 0.04, d.y > 1.4 ? { name: 'miss' } : {}); F.fox.face('focus'); view(behind(b, p.goal && d.x * b.x < 0 ? 0.42 : 1), 0.32);   // (the wrong side: both stay in the picture, the ball in the net and he on the grass)
    await play((t, dt) => { F.look = ball.position; slide(t / 0.34); RUN.go(t, dt); dv.at(t, dt); if (t < tc) { ball.position.copy(SPOT); slow(t, tc - 0.03, tc + 0.02, 0.2); once('step', t > tc - HIT.rkick, () => snd.step()); return; }
      once('hit', true, () => { snd.kick(); E.shake(0.4); FX.hit && FX.hit(_a.copy(SPOT), 0.6); }); if (!p.goal) { slow(t, tH - 0.1, tH + 0.06, 0.12); once('front', t > tH - 0.13, () => { W.show('back', true); view(glove(cp, F, dv.side), 0); }); } else slow(t, tH - 0.02, tH + 0.05, 0.32);
      if (st === 0) { putBall(f.at(t - tc, _a), dt); once('pop', t > tc + T - 0.012, () => X.pop(p.shot, !p.goal)); if (p.goal && p.dive !== p.shot) once('mine', t > tH + 0.02, () => X.pop(p.dive, false)); if (!p.goal && t >= tH) { st = 1; X.result(true); snd.glove(); E.shake(0.7); FX.hit && FX.hit(cp, 0.34); W.cheer(1, 0, 2.6); deflect(p.save, cp, F, dv, sx); } if (p.goal && t >= tN) { st = 1; intoNet(1.25); E.shake(1.1); X.result(false); W.cheer(1, 1, 2.4); } }
      else if (BL.mode === 'hand') { if (!F.held(_a)) { if (t < tH + 0.05) _a.copy(cp); else F.hand(dv.side, _a); } _a.y = Math.max(_a.y, G.ball); putBall(_a, dt); } else if (BL.mode === 'path') BL.go(dt); else freeBall(dt); }, tH + (p.goal ? 0.7 : 0.62)); real(); }
  // the save: he comes up with the ball (or just with his fists) and shows it to the crowd
  async function keepJoy(p, n) { W.show('back', true); const x = cl(F.root.position.x, -1.7, 1.7), hold = p.save === 'catch', z = 0.6; F.fox.face('happy'); F.root.rotation.order = 'XYZ'; view((t) => ({ pos: [x - sg(x) * up(0.55, 0.9), 0.5, z + up(3.9, 3.4) - t * 0.25], look: [x, up(1.08, 0.95), z], fov: fv(up(0.27, 0.62), 0.38), roll: 0.04 * sg(x) })); FX.confetti && FX.confetti(_a.set(x, 2.6, 1.2));
    const rise = hold && F.clip('k_up');
    await play((t, dt) => { F.root.position.set(x, 0, z); F.root.rotation.set(0, 0, 0);
      if (rise) { if (t < rise.T) F.do('k_up', t, 18, dt); else { F.root.position.set(x + rise.end[0], 0, z + rise.end[2]); F.do('hold', t - rise.T, 18, dt); } if (F.held(_a)) putBall(_a, 0); }   // (from his knees, the ball high on his flat hand)
      else if (hold) { F.do('cup', t, 18, dt, 0.16 * Math.abs(Math.sin(t * 6))); F.hand('both', _a); _a.y = Math.max(_a.y, F.headAt(_b).y + 0.2); putBall(_a, 0); }   /* (over his head: his face stays free) */ else { const u = (t % 0.72) / 0.72; F.do(n % 2 ? 'c_dance' : 'c_jump', t, 18, dt, n % 2 ? null : u < 0.72 ? 0.42 * Math.sin(Math.PI * u / 0.72) : null); } R.root.position.set(0.2, 0, 8.6); face(R, 0, -1); R.do('oops', t, 10, dt); }, 1.7); }
  // the goal against him: Rob dances, Foxino shakes his head
  async function robScored() { const rx = 0.1, rz = 8.2; view((t) => ({ pos: [rx - up(0.7, 1.2), 0.66, rz - up(4.2, 3.7) + t * 0.2], look: [rx, up(1.0, 0.95), rz], fov: fv(up(0.27, 0.6), 0.4), roll: -0.04 })); R.face('happy'); const nm = F.name, lies = /^k_miss/.test(nm) && F.clip(nm), t0 = F.t;   // (after a dive for nothing he stays on the grass and thumps it)
    await play((t, dt) => { R.root.position.set(rx, 0, rz); face(R, 0, -1); R.do('win', t, 16, dt); freeBall(dt); F.root.rotation.set(0, 0, 0); if (lies) F.do(nm, Math.min(lies.T, t0 + t), 20, dt); else F.do('s_sit', t, 12, dt); }, 1.4); }

  // ---------- the kick that can decide the game: the sun is gone, the ground holds its breath, a heart beats, and the floodlights go on one after the other toward the goal
  async function last(keep) { real(); W.show('back', true); F.keeper(keep); ball.visible = true; ball.position.copy(SPOT); W.net.reset(); BL.mode = ''; const s = C.foxStart(cam.aspect), n = 2.9; X.dusk(); W.hush(true); let beat = 0, lit = 0;
    if (keep) { F.root.position.set(0, 0, G.keep); face(F, 0, 1); R.root.position.set(...C.ROB_START); face(R, 0, -1); view((t) => { const k = sm((t - 0.5) / 2.2); return { pos: [up(0.42, 0.9), 0.3, mix(up(3.7, 3.9), up(3.3, 3.4), k)], look: [up(0.06, -0.2), mix(up(2.9, 2.4), up(1.75, 1.35), k), 0], fov: fv(up(0.4, 0.9), 0.5), roll: 0.03 }; }); }
    else { F.root.position.set(...s); face(F, 0, -1); R.root.position.set(0, 0, G.keep); face(R, 0, 1); view((t) => { const k = sm((t - 0.5) / 2.2); return { pos: [up(0.2, 1.3), 0.3, mix(up(13.4, 13.0), up(12.9, 12.2), k)], look: [up(0.05, 0), mix(up(4.6, 3.4), up(3.2, 1.9), k), 2], fov: fv(up(0.36, 0.8), 0.5), roll: -0.02 }; }); }
    R.face('focus'); F.fox.face('focus'); await play((t, dt) => { F.do(keep ? 'k_ready' : 'idle', t * 0.7, 12, dt); R.do(keep ? 'idle' : 'ready', t * 0.7, 12, dt); if (t > beat * 0.72 + 0.1 && beat < 5) { beat++; snd.heart(); } const u = cl((t - 0.75) / 1.75); if (u > 0 && !lit) { lit = 1; X.floods(); } if (W.lamps(u)) snd.lamp(u); }, n); W.lamps(1); W.shine = 0.9; F.fox.face('happy'); W.hush(false); }

  // the answer after a mistake: the picture of the question again, everybody at rest
  function answer(keep) { real(); eyes(); S.act = null; W.show('back', !keep); BL.mode = ''; W.net.reset(); ball.visible = true; ball.position.copy(SPOT); const a = cam.aspect; F.keeper(keep); F.root.rotation.order = 'XYZ'; if (keep) { F.root.position.set(0, 0, G.keep); face(F, 0, 1); R.root.position.set(...C.ROB_START); face(R, 0, -1); } else { const s = C.foxStart(a); F.root.position.set(...s); face(F, 0, -1); R.root.position.set(0, 0, G.keep); face(R, 0, 1); } R.face('happy'); F.fox.face('happy'); S.act = (t, dt) => { F.do('idle', t, 10, dt); R.do('idle', t, 10, dt); }; S.t = 0; F.do('idle', 0, Infinity, 0); R.do('idle', 0, Infinity, 0); view(() => (keep ? C.askKeep(cam.aspect) : C.askShoot(cam.aspect))); }

  // ================================================= menu, start, end =================================================
  function menu() { real(); eyes(); W.show('back', true); W.net.reset(); BL.mode = ''; F.keeper(false); F.fox.face('happy'); R.face('happy'); ball.visible = true; const p = new V(up(0, -0.1), 0, 9.6), rp = new V(up(0.7, innerHeight > 520 ? -1.7 : -2.1), 0, up(6.6, 7.2)); S.t = 0; S.act = (t, dt) => { F.root.position.copy(p); face(F, 0.1, 1); F.do('juggle', t, 16, dt); R.root.position.copy(rp); face(R, -0.12, 1); R.do(t % 9 < 6 ? 'idle' : 'win', t, 8, dt); const u = (t / 0.66) % 1, side = Math.floor(t / 0.66) % 2 ? 1 : -1, h = 0.34 + 4 * u * (1 - u) * 0.27; ball.position.set(p.x - 0.13 * mix(side, -side, u), h, p.z + 0.32); ball.rotation.x -= dt * 7; };
    view((t) => ({ pos: [p.x + Math.sin(t * 0.16) * 0.55, up(1.0, 0.95), p.z + up(4.7, 4.2)], look: [p.x + up(0.02, innerHeight > 520 ? 1.5 : 0.85), up(0.62, 1.05), p.z], fov: fv(up(0.27, 0.72), 0.44) })); }
  // behind the result card: both stand where the card leaves them room: over its upper edge (upright) or beside it (sideways, PC)
  function end(won) { real(); eyes(); W.show('back', true); W.net.reset(); BL.mode = ''; F.keeper(false); F.fox.face('happy'); R.face('happy'); ball.visible = true; const u = cam.aspect < 1, e = 1.385 * cam.aspect, x = u ? 0.4 : e - (innerHeight < 520 ? 0.1 : 0.7), p = new V(u ? -x : x, 0, 9.6), rp = new V(u ? 0.5 : -x - 0.02, 0, u ? 8.6 : 9.3), s = u ? 1 : -1;
    let top = 0; const card = document.querySelector('#end .panel'), high = () => (top ||= card && card.offsetHeight ? card.offsetTop : 0) || 260;   // (upright: chins at the upper edge of the card, wherever that is)
    S.t = 0; S.act = (t, dt) => { F.root.position.copy(p); face(F, s * 0.13, 1); F.do('idle', t, 10, dt); R.root.position.copy(rp); face(R, -s * 0.16, 1); R.do(!won && t % 8 > 5 ? 'win' : 'idle', t, 8, dt); ball.visible = !u; ball.position.set(p.x - 0.52, G.ball, p.z + 0.25); };
    view((t) => ({ pos: [Math.sin(t * 0.2) * 0.12, u ? 0.75 : 1, 15.6], look: [0, u ? 0.84 - (0.5 - high() / innerHeight) * 3.33 : 0.95, 9.6], fov: u ? 31 : 26 })); }
  function show(v) { view(v); }
  async function intro() { real(); W.show('back', true); F.keeper(false); const s = C.foxStart(cam.aspect); F.root.position.set(...s); face(F, 0, -1); R.root.position.set(0, 0, G.keep); face(R, 0, 1); ball.visible = true; ball.position.copy(SPOT); const e = C.askShoot(cam.aspect), a = { pos: [15, 9.5, 33], look: [-1, 3.5, 4], fov: fv(up(0.42, 0.8), 0.5) }; W.cheer(0.8, null, 3); W.wave(3.2); view((t) => { const k = sm(t / 2.3); return { pos: a.pos.map((q, i) => mix(q, e.pos[i], k)), look: a.look.map((q, i) => mix(q, e.look[i], k)), fov: mix(a.fov, e.fov, k), roll: 0.05 * Math.sin(Math.PI * k) }; }); await play((t, dt) => { F.do('ready', t, 12, dt); R.do('idle', t, 10, dt); }, 2.3); }

  return { CAM, S, RUNK, view, ask, askTick, set, bubbleItems, corner, shoot, joy, robWow, robSaved, keep, keepJoy, robScored, answer, menu, end, intro, last, show, play, real, fv, up, wide, get keepNow() { return keepNow; }, update(dt, rdt) { S.t += dt; if (S.act) S.act(S.t, dt); moveCam(dt, rdt); }, RE, ball, BL, face };
}
