// TINY TEAM 2 · the life of THE WORD GATE (Coder 5, 23 Dec 2026; the model: Blender C, models/kit.glb, node "gate", see tinyteam/future/c/KIT.md). Its three doors are eyelids that sleep with a smile, two eyes stand on stalks between them.
//   const L = gateLife(root)                root = the node "gate" (or its clone; "gate-far" works too: it has no eyes). It looks to -z; the middles of the doors are at x 2.5, 0, -2.5
//   L.mind(T, dt, people)                   once a picture: T = the gate of G.gate (its state 'idle' | 'ask' | 'no' | 'open', T.q.correct, T.away), people = [P.a, P.b]. That is all a level needs
//   or by hand:  L.wake()   L.sleep()   L.right(i)   L.wrong(i)   L.tick(dt, people)         i = 0, 1, 2
//   right: the door holds its breath, opens wide, its sign hops, both eyes cheer.   wrong: the lids are pressed together, all the heads say no, the eyes look cross for a moment and then look at him again: nobody is told off
//   L.free(i) = 0 .. 1 how open a door is (from 0.75 on somebody fits through)
const D = Math.PI / 180, TAU = Math.PI * 2, cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, wrap = (a) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; };
// a number on a spring: w = how fast, z = how soft (1 = no swing over)
const spring = (w, z, x = 0) => ({ x, v: 0, t: x, w, z }), run = (s, dt) => { const n = dt > 0.02 ? 2 : 1, h = dt / n; for (let i = 0; i < n; i++) { s.v += (s.w * s.w * (s.t - s.x) - 2 * s.z * s.w * s.v) * h; s.x += s.v * h; } return s.x; };

export function gateLife(root, { seed = Math.random() * 9 } = {}) {
  const far = /far/.test(root.name) ? 'far-' : '', get = (n) => root.getObjectByName('gate-' + far + n), rest = new Map(), keep = (o) => { if (o) rest.set(o, { p: o.position.clone(), r: o.rotation.clone(), s: o.scale.clone() }); return o; };
  const shapes = (o) => { const L = []; if (o) o.traverse((m) => { if (m.morphTargetInfluences) L.push([m.morphTargetInfluences, (m.morphTargetDictionary || {}).open ?? 0, (m.morphTargetDictionary || {}).squeeze ?? 1]); }); return L; };
  const doors = [1, 2, 3].map((n, i) => ({ i, lids: [...shapes(get(`door-${n}-upper`)), ...shapes(get(`door-${n}-lower`))], sign: keep(get('sign-' + n)), x: get('door-' + n) ? get('door-' + n).position.x : 2.5 * (1 - i), open: spring(13, 0.42), sq: spring(30, 0.5), y: spring(17, 0.3), nod: spring(16, 0.35), tilt: spring(12, 0.4), hop: 0, vh: 0, near: 0 }));
  const eyes = [1, 2].map((n, i) => ({ s: i ? -1 : 1, stalk: keep(get('stalk-' + n)), eye: keep(get('eye-' + n)), up: keep(get(`eye-${n}-upper`)), low: keep(get(`eye-${n}-lower`)), fx: spring(15, 0.6), fz: spring(10, 0.3), tall: spring(16, 0.3, 1), yaw: spring(22, 0.75), pit: spring(22, 0.75), u: spring(34, 0.9, -52), l: spring(30, 0.8, 0), blink: 1 + i })).filter((e) => e.stalk && e.eye);
  let mood = 'sleep', t = 0, clock = seed, at = 0, won = -1, was = '', v3 = null;
  const set = (m) => { mood = m; t = 0; };
  const L = {
    doors, eyes, get mood() { return mood; }, free: (i) => cl(doors[i].open.x),
    sleep() { won = -1; set('sleep'); }, wake() { if (mood !== 'wake') { set('wake'); for (const d of doors) d.wait = 0.1 + 0.09 * d.i; } },
    right(i) { at = won = i; set('right'); doors[i].sq.v += 16; }, wrong(i) { at = i; set('wrong'); for (const d of doors) d.sq.v += d.i === i ? 26 : 9; for (const e of eyes) { e.tall.v -= 3; } },
    // what the gate of the game is doing
    mind(T, dt, people) { const s = T.state === 'open' || T.open ? 'open' : T.state; if (s !== was) { if (s === 'open') { if (was === 'ask' || was === 'no') L.right(T.q ? T.q.correct : 1); else { won = T.q ? T.q.correct : won; set('open'); } } else if (s === 'no') { let j = T.last ?? -1; if (j < 0 && people && T.at) j = -1; L.wrong(j < 0 ? nearest(people) : j); } else if (s === 'ask') { won = -1; if (mood !== 'wrong') L.wake(); } else L.sleep(); was = s; } return L.tick(dt, people); },
    tick(dt, people) {
      dt = Math.min(dt, 0.1); t += dt; clock += dt; let who = null, best = 9;
      if (people) for (const p of people) { if (!p || !p.pos || p.out) continue; v3 = v3 || p.pos.clone(); v3.copy(p.pos); root.worldToLocal(v3); const d = Math.hypot(v3.x, v3.z); p.gx = v3.x; p.gy = v3.y; p.gz = v3.z; if (d < best) { best = d; who = p; } }
      if (mood === 'right' && t > 2.4) set('open'); if (mood === 'wrong' && t > 1.5) set('wake');
      // ----- the doors and their signs
      for (const d of doors) {
        const me = d.i === at, b = Math.sin(clock * 1.7 + d.i * 1.3); d.open.t = 0; d.sq.t = 0.05 + 0.05 * b; d.y.t = 0; d.nod.t = 0; d.tilt.t = 2.2 * Math.sin(clock * 1.1 + d.i * 2.1); let near = 0;
        if (people) for (const p of people) if (p && p.gx != null && !p.out && Math.abs(p.gx - d.x) < 1.1 && p.gz < 0 && p.gz > -2.6) near = 1; d.near += (near - d.near) * (1 - Math.exp(-9 * dt));
        if (mood === 'wake') { if (d.wait != null && (d.wait -= dt) < 0) { d.wait = null; d.vh = 2.0; d.sq.v += 4; } d.open.t = 0.13 * d.near; d.nod.t = 13 * d.near; d.tilt.t *= 1.4; if (d.near > 0.5) d.tilt.t = 7 * Math.sin(clock * 5); }
        if (mood === 'right') { if (me) { d.sq.t = t < 0.13 ? 0.75 : 0; d.open.t = t < 0.15 ? 0 : 1; if (t > 0.15 && !d.big) { d.big = true; d.vh = 3.4; d.nod.v -= 420; } if (t > 0.75 && !d.big2) { d.big2 = true; d.vh = 2.2; } d.tilt.t = 9 * Math.sin(t * 12) * sm((2.2 - t) / 0.6); } else { d.open.t = t > 0.35 && t < 1.7 ? 0.16 : 0; d.nod.t = t > 0.35 && t < 1.7 ? 10 : 0; d.y.t = t > 0.35 && t < 1.7 ? 26 * Math.sign(doors[at].x - d.x) : 0; } } else d.big = d.big2 = false;   // (the two others open one eye and look at the winner)
        if (mood === 'open' && d.i === won) { d.open.t = 1; d.sq.t = 0; }
        if (mood === 'wrong') { const k = sm(t / 0.08) * sm((1.25 - t) / 0.3); d.sq.t = (me ? 1 : 0.55) * k + 0.04 * k * Math.sin(t * 60); d.y.t = 34 * k * (me ? 1 : 0.7) * Math.sin((t - 0.03 * d.i) * 17); d.nod.t = 8 * k; d.tilt.t = 0; }
        run(d.open, dt); run(d.sq, dt); const o = cl(d.open.x, 0, 1), q = cl(d.sq.x, 0, 1) * (1 - o); for (const [m, a, b1] of d.lids) { m[a] = o; m[b1] = q; }
        if (d.vh || d.hop > 0) { d.vh -= 15 * dt; d.hop += d.vh * dt; if (d.hop <= 0) { d.hop = 0; d.vh = 0; d.nod.v += 90; } }
        if (d.sign) { const r = rest.get(d.sign); run(d.y, dt); run(d.nod, dt); run(d.tilt, dt); d.sign.position.y = r.p.y + d.hop * 0.8; d.sign.rotation.set(r.r.x - d.nod.x * D, r.r.y + d.y.x * D, r.r.z + d.tilt.x * D, 'YXZ'); }
      }
      // ----- the two eyes on their stalks
      for (const e of eyes) {
        let up = 0, low = 0, ty = 0, tp = 0, fx = 2.5 * Math.sin(clock * 1.3 + e.s), fz = 3 * Math.sin(clock * 0.9 + e.s * 2), tall = 1 + 0.015 * Math.sin(clock * 2 + e.s); const r = rest.get(e.stalk), h = r.p.y + 0.7;
        const see = (x, y, z) => { const dx = x - r.p.x, dy = y - h, dz = z; ty = cl(wrap(Math.atan2(-dx, -dz)) / D, -62, 62); tp = cl(Math.atan2(dy, Math.hypot(dx, dz)) / D, -36, 36); };
        if (mood === 'sleep') { const peep = who && best < 9 ? 1 : 0; up = peep ? -26 : -50 + 4 * Math.sin(clock * 1.4 + e.s); low = peep ? 0 : 8; fx = -7 + 2 * Math.sin(clock * 1.4); if (peep) see(who.gx, who.gy + 1.1, who.gz); }
        else { if (who) see(who.gx, who.gy + 1.1, who.gz); if (mood === 'wake' && who) { up = -4; fx = 5; }
          if (mood === 'wake' && who && doors.some((d) => d.near > 0.5) && best < 5) { up = 0; tall = 1.07; }   // (he stands before a door: they hold their breath)
          if (mood === 'right') { const k = sm(t / 0.12) * sm((2.4 - t) / 0.4), a = t * 11 + (e.s > 0 ? 0 : Math.PI / 2); low = 24 * k; up = 0; const u = sm((t - 0.1) / 0.16) * k; fz = 24 * u * Math.sin(a); fx = 5 + 47 * k; tall = 1 + u * (0.16 + 0.32 * Math.abs(Math.cos(a)));   /* (out towards him: between two signs there is no room for an eye) */ e.blink = Math.max(e.blink, 0.3); if (t < 0.4) see(doors[at].x, 1.2, 0.0001 - 0.6); }
          if (mood === 'wrong') { const k = sm(t / 0.08) * sm((1.3 - t) / 0.3); up = -30 * k; low = 0; ty = ty * (1 - k) + 40 * k * Math.sin(t * 17 + 0.4); fz = 7 * k * Math.sin(t * 17); tall = 1 - 0.05 * k; fx = -4 * k; }
          if (mood === 'open') { low = 14; up = -4; }
          e.blink -= dt; if (e.blink < 0.13 && mood !== 'wrong') { up = -58; low = Math.max(low, 6); } if (e.blink < 0) e.blink = 1.6 + 2.6 * Math.abs(Math.sin(clock * 7.7 + e.s)); }
        e.fx.t = fx; e.fz.t = fz; e.tall.t = tall; e.yaw.t = ty; e.pit.t = tp; e.u.t = up; e.l.t = low; for (const k of ['fx', 'fz', 'tall', 'yaw', 'pit', 'u', 'l']) run(e[k], dt);
        const y = cl(e.tall.x, 0.8, 1.55), q = rest.get(e.eye); e.stalk.rotation.set(r.r.x - e.fx.x * D, r.r.y, r.r.z + e.fz.x * D); e.stalk.scale.set(r.s.x, r.s.y * y, r.s.z); e.eye.scale.set(q.s.x, q.s.y / y, q.s.z); e.eye.rotation.set(q.r.x + cl(cl(e.pit.x, -38, 38) + e.fx.x * 0.95, -40, 58) * D,   /* (the ball stays level when its stalk leans) */ q.r.y + cl(e.yaw.x, -64, 64) * D, q.r.z, 'YXZ');
        if (e.up) e.up.rotation.x = rest.get(e.up).r.x + cl(e.u.x, -60, 4) * D; if (e.low) e.low.rotation.x = rest.get(e.low).r.x + cl(e.l.x, -2, 26) * D;
      }
      return L;
    },
  };
  const nearest = (people) => { let j = 1, b = 99; if (people) for (const p of people) { if (!p || !p.pos) continue; v3 = v3 || p.pos.clone(); v3.copy(p.pos); root.worldToLocal(v3); for (const d of doors) { const x = Math.hypot(v3.x - d.x, v3.z); if (x < b) { b = x; j = d.i; } } } return j; };
  return L;
}

// ---------- the small things of the kit that move: button, lever, wheel, spring, pipe-valve, floor-fan-2, floor-hatch-2 (a piece from K.thing(name) or a clone of the node)
//   const t = thingLife(root);   t.set(v)   where it wants to be: button 0 (up) .. 1 (down) · lever -1 .. 1 · wheel and valve: the angle in degrees, as many rounds as you like · fan: rounds a second · hatch 0 (shut) .. 1 (open, it hangs down)
//   t.hit(k = 1)   one short push: the button goes down and jumps back, the spring throws somebody up, the lever trembles, the wheel gets a swing        t.tick(dt)   once a picture (costs nothing when it rests)        t.x = where it is
const THINGS = { 'button-cap': [30, 0.42, 1], 'lever-arm': [17, 0.34, 1], 'wheel-turn': [7, 0.5, 60], 'spring-coil': [21, 0.13, 1], 'pipe-valve-wheel': [6, 0.6, 60], 'floor-fan-2-blades': [1.6, 1, 1], 'floor-hatch-2-lid': [9, 0.34, 1] };
export function thingLife(root) {
  let name = '', o = null; for (const n in THINGS) { o = root.getObjectByName(n); if (o) { name = n; break; } } if (!o) return { set() {}, hit() {}, tick() {}, x: 0, rest: true };
  const [w, z, unit] = THINGS[name], s = spring(w, z, name === 'spring-coil' ? 1 : 0), p0 = o.position.clone(), r0 = o.rotation.clone(), top = name === 'spring-coil' ? root.getObjectByName('spring-top') : null, t0 = top ? top.position.y - 0.52 : 0; let down = 0, turn = 0;
  const put = (x) => {
    if (name === 'button-cap') o.position.y = p0.y - 0.16 * cl(x, -0.12, 1); else if (name === 'lever-arm') o.rotation.x = r0.x + cl(x, -1.12, 1.12) * 35 * D; else if (name === 'wheel-turn') o.rotation.z = r0.z + x * D; else if (name === 'pipe-valve-wheel') o.rotation.y = r0.y + x * D;
    else if (name === 'floor-hatch-2-lid') o.rotation.x = r0.x + cl(x, 0, 1.03) * T.way * 90 * D; else if (top) { const k = cl(x, 0.3, 1.7); o.scale.y = k; top.position.y = t0 + 0.52 * k; } };
  const T = { root, name, way: -1, rest: true, get x() { return s.x; }, set(v) { if (Math.abs(v - s.t) > 1e-6) { s.t = v; T.rest = false; } return T; },
    hit(k = 1) { T.rest = false; if (name === 'button-cap') down = 0.11; else if (top) { s.x = Math.min(s.x, 1 - 0.62 * Math.min(1, k)); s.v = 13 * k; } else s.v += (name === 'lever-arm' ? 9 : name === 'floor-hatch-2-lid' ? 3 : name === 'floor-fan-2-blades' ? 4 : 260) * k; return T; },
    tick(dt) { if (T.rest) return T; dt = Math.min(dt, 0.1); if (name === 'floor-fan-2-blades') { run(s, dt); turn = (turn + s.x * TAU * dt) % TAU; o.rotation.y = r0.y + turn; if (!s.t && Math.abs(s.x) < 0.002) T.rest = true; return T; }
      const want = s.t; if (down > 0) { down -= dt; s.t = 1; } run(s, dt); s.t = want; if (name === 'button-cap' && s.x > 1) { s.x = 1; s.v *= -0.25; } if (name === 'floor-hatch-2-lid') { if (s.x < 0) { s.x = 0; s.v *= -0.35; } if (s.x > 1.03) { s.x = 1.03; s.v *= -0.4; } }   // (the button knocks at the bottom, the hatch at its frame)
      if (down <= 0 && Math.abs(s.x - s.t) < 0.0015 * unit && Math.abs(s.v) < 0.02 * unit) { s.x = s.t; s.v = 0; T.rest = true; } put(s.x); return T; } };
  return T;
}
