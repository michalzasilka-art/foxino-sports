// FUTURE KIT · the solid world and the bodies in it (Coder 2, 23 Dec 2026). Pure numbers, no picture: runs in Node too (tests/phys.test.mjs).
// The world is a list of solids: boxes (turned round the upright axis), cylinders and ramps. x, z = the middle, y = the FOOT of the thing, its top is y + h. Metres; one metre = one centimetre of the house.
//   const W = makeWorld();   const s = W.add({ kind: 'box', x, y, z, w, h, d, yaw });   W.remove(s);
//   a ramp rises from y at its front edge (its own -z) to y + h at its back edge (its own +z)
//   W.clock(t, dt)           moves everything that has s.path = (t) => ({ x, y, z, yaw })
//   W.step(p, want, dt)      one player: p = { pos, vel, ground, on, … }, want = { x, z } (length 0 .. 1, in the world), p.jump = true: he wants to jump
//       p.hold = JUMP is held: after the top of a jump he hovers on two small jets, MOVE.hover seconds in all until he stands again (p.hover = how long already, 0 = not now; p.hovers = false: he cannot)
//       p.lift = { up, down } metres a second, without weight: JUMP held = up, else down; or a number = an old fan that works against his weight (3.2 makes 0.7 up)     p.slide = the way down as an angle while he slides, else null
//       a ramp with slide: true (or metres a second) is slippery: he slides down, steers left and right, can jump off, and runs out on the flat ground behind it
//   a field (ride.js makes it) is the ground of a moving thing: w, d, oval, top(x, z) = its height there, tx, tz = how it leans, sy = its breath; no wall, no ceiling. frame: true = who jumps on it stays over it (his speed counts from the ground he left: p.fr)
//   W.local(s, place, out), W.world(s, place, out)      a place as seen from a solid (y over its ground) and back
//   W.floor(x, y, z, pad)    the highest top under a place: { y, s } or null        W.ray(from, dir, len, pad)  how far until the next solid
export const MOVE = { run: 3.2, jump: 1.25, g: 15, fall: 1.3, coyote: 0.1, early: 0.12, edge: 0.15, r: 0.34, h: 1.5, acc: 24, stop: 30, air: 11, snap: 0.22, hover: 0.6, slide: 7 };
const cl = (v, a, b) => (v < a ? a : v > b ? b : v);

export function makeWorld() {
  const S = [], W = { S, t: 0 };
  const turn = (s) => { s.c = Math.cos(s.yaw || 0); s.s = Math.sin(s.yaw || 0); };
  W.add = (o) => { const s = o; s.yaw = s.yaw || 0; if (s.kind === 'cyl') { s.w = s.d = s.r * 2; } s.solid = s.solid !== false; s.mx = s.my = s.mz = s.ma = 0; turn(s); S.push(s); return s; };
  W.remove = (s) => { const i = S.indexOf(s); if (i >= 0) S.splice(i, 1); };
  W.clear = () => { S.length = 0; };
  // a new place for a solid (by hand; a path does it by itself)
  W.place = (s, x, y, z, yaw = s.yaw) => { s.x = x; s.y = y; s.z = z; if (yaw !== s.yaw) { s.yaw = yaw; turn(s); } };
  W.clock = (t) => { W.t = t; for (const s of S) { if (!s.path) continue; const p = s.path(t), x = p.x ?? s.x, y = p.y ?? s.y, z = p.z ?? s.z, a = p.yaw ?? s.yaw; s.mx = x - s.x; s.my = y - s.y; s.mz = z - s.z; s.ma = s.frame ? Math.atan2(Math.sin(a - s.yaw), Math.cos(a - s.yaw)) : a - s.yaw; if (p.tx != null) { s.tx = p.tx; s.tz = p.tz; s.sy = p.sy; } W.place(s, x, y, z, a); } };

  // the height of a solid's top over a place, or null when the place is not over it (pad = how far over the edge still counts)
  const over = (s, x, z, pad) => {
    const dx = x - s.x, dz = z - s.z; if (s.kind === 'cyl') return dx * dx + dz * dz <= (s.r + pad) * (s.r + pad) ? s.y + s.h : null;
    const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c; if (Math.abs(lx) > s.w / 2 + pad || Math.abs(lz) > s.d / 2 + pad) return null;
    if (s.kind === 'field') { if (s.oval && (lx * lx) / ((s.w / 2 + pad) ** 2) + (lz * lz) / ((s.d / 2 + pad) ** 2) > 1) return null; return s.y + (s.top ? s.top(cl(lx, -s.w / 2, s.w / 2), cl(lz, -s.d / 2, s.d / 2)) * (s.sy ?? 1) : 0) + lx * (s.tx || 0) + lz * (s.tz || 0); }
    return s.kind === 'ramp' ? s.y + s.h * cl((lz + s.d / 2) / s.d, 0, 1) : s.y + s.h; };
  W.over = over;
  const base = (s, x, z) => (s.kind === 'field' ? over(s, x, z, 1e3) ?? s.y : s.y);
  W.local = (s, q, o) => { const dx = q.x - s.x, dz = q.z - s.z, b = base(s, q.x, q.z), qy = q.y; o.x = dx * s.c - dz * s.s; o.z = dx * s.s + dz * s.c; o.y = qy - b; return o; };
  W.world = (s, q, o) => { const lx = q.x, lz = q.z, y = q.y; o.x = s.x + lx * s.c + lz * s.s; o.z = s.z - lx * s.s + lz * s.c; o.y = base(s, o.x, o.z) + y; return o; };
  // how the ground leans there: a vector that stands on it (o gets x, y, z)
  W.normal = (s, x, z, o) => { const e = 0.2, h = (a, b) => over(s, a, b, 1e3) ?? s.y, gx = (h(x + e, z) - h(x - e, z)) / (2 * e), gz = (h(x, z + e) - h(x, z - e)) / (2 * e), l = 1 / Math.hypot(gx, 1, gz); o.x = -gx * l; o.y = l; o.z = -gz * l; return o; };
  W.floor = (x, y, z, pad = 0) => { let best = null, on = null; for (const s of S) { if (!s.solid) continue; const h = over(s, x, z, pad); if (h != null && h <= y + 1e-4 && (best == null || h > best)) { best = h; on = s; } } return on ? { y: best, s: on } : null; };

  // out of the walls: the nearest point of the solid's outline to the middle of the player; walls no higher than the edge help are stepped on, not run into
  const q = { x: 0, z: 0 };
  function out(p, r, h, low) {
    let hit = null;
    for (const s of S) {
      if (!s.solid || s.kind === 'field' || s.y >= p.pos.y + h || s.y + s.h <= p.pos.y + low) continue; const dx = p.pos.x - s.x, dz = p.pos.z - s.z;
      if (s.kind === 'cyl') { const R = s.r + r, d2 = dx * dx + dz * dz; if (d2 >= R * R) continue; const d = Math.sqrt(d2) || 1e-6; q.x = dx / d * (R - d); q.z = dz / d * (R - d); }
      else {
        const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c, hw = s.w / 2, hd = s.d / 2; if (Math.abs(lx) >= hw + r || Math.abs(lz) >= hd + r) continue; const nx = cl(lx, -hw, hw), nz = cl(lz, -hd, hd);
        if (s.kind === 'ramp' && s.y + s.h * (nz + hd) / s.d <= p.pos.y + low) continue;
        let ex = lx - nx, ez = lz - nz; const d = Math.hypot(ex, ez);
        if (d > 1e-6) { if (d >= r) continue; ex *= (r - d) / d; ez *= (r - d) / d; }
        else { const a = hw - Math.abs(lx), b = hd - Math.abs(lz); if (s.kind === 'ramp' && lz > 0 && b < a + 1) { ex = 0; ez = b + r; } else if (a < b) { ex = (lx < 0 ? -1 : 1) * (a + r); ez = 0; } else { ex = 0; ez = (lz < 0 ? -1 : 1) * (b + r); } }
        q.x = ex * s.c + ez * s.s; q.z = -ex * s.s + ez * s.c;
      }
      p.pos.x += q.x; p.pos.z += q.z; const l = Math.hypot(q.x, q.z); if (l > 1e-6 && p.ground) { /* (in the air he keeps his speed against the wall: at the top of the jump it carries him over the edge) */ const ux = q.x / l, uz = q.z / l, v = p.vel.x * ux + p.vel.z * uz; if (v < 0) { p.vel.x -= ux * v; p.vel.z -= uz * v; } } if (l > 1e-6) hit = s;
    }
    return hit;
  }

  function one(p, want, dt) {
    const M = MOVE, R = p.r || M.r, H = p.h || M.h, V = p.vel, X = p.pos, sp = (p.speed ?? 1) * M.run;
    // what he stands on takes him along
    // (its way of this picture is given out once: p.rode)
    if (p.pull) {   // he is being pulled to a place (a rope, a magnet): straight there, no weight. Ends there, against a wall, or when he jumps
      const d = Math.hypot(p.pull.x - X.x, p.pull.y - X.y, p.pull.z - X.z), v = p.pull.v || 9; p.pull.t = (p.pull.t || 0) + dt;
      if (d < Math.max(0.12, v * dt)) { const e = p.pull; X.x = e.x; X.y = e.y; X.z = e.z; p.pull = null; V.x = V.y = V.z = 0; if (e.done) e.done(true); }
      else { V.x = (p.pull.x - X.x) / d * v; V.y = (p.pull.y - X.y) / d * v; V.z = (p.pull.z - X.z) / d * v; X.x += V.x * dt; X.y += V.y * dt; X.z += V.z * dt; out(p, R, H, M.edge); const f = W.floor(X.x, X.y + 0.5, X.z, R * 0.4); if (f && X.y < f.y) X.y = f.y; if (d < (p.pull.best ?? 1e9) - 0.02) { p.pull.best = d; p.pull.stuck = 0; } else p.pull.stuck = (p.pull.stuck || 0) + dt; /* (a wall in the way: he slides along it; no nearer for a third of a second = stuck) */ if (p.pull.stuck > 0.3 || p.pull.t > 4) { const e = p.pull; p.pull = null; if (e.done) e.done(false); } }
      p.ground = false; p.on = null; p.air = 1; p.hover = p.hov = 0; p.slide = null; return;
    }
    const li = !p.lift ? null : typeof p.lift === 'number' ? p.lift : p.hold ? p.lift.up : -p.lift.down, slope = p.ground && p.on && p.on.kind === 'ramp' && p.on.slide ? p.on : null;
    if (slope) {   // down the slope, faster and faster until its own speed; the stick only moves him sideways, or brakes a little
      const dx = -slope.s, dz = -slope.c, top = (slope.slide === true ? M.slide : slope.slide) * (want.x * dx + want.z * dz < -0.3 ? 0.65 : 1), u = V.x * dx + V.z * dz, v = V.x * dz - V.z * dx, a = u + (top - u) * Math.min(1, dt * 2.4), b = v + ((want.x * dz - want.z * dx) * sp * 0.85 - v) * Math.min(1, dt * 8);
      V.x = dx * a + dz * b; V.z = dz * a - dx * b; p.slide = Math.atan2(dx, dz); p.slid = 0; }
    else if (p.slide != null) { p.slid = (p.slid || 0) + dt; const v = Math.hypot(V.x, V.z); if (v < sp * 1.12 || p.slid > 1.1 || (!p.ground && p.air > 0.12)) p.slide = null; else p.slide = Math.atan2(V.x, V.z); }
    const tx = want.x * sp, tz = want.z * sp, l = Math.hypot(tx - V.x, tz - V.z), go = Math.hypot(want.x, want.z) > 0.05, fast = Math.hypot(V.x, V.z) > sp * 1.15, a = (p.ground ? (p.slide != null ? 6 : go ? M.acc : M.stop) : fast ? 3 : go ? M.air : 5) * dt;   // (in the air with more than his own speed: a push from a spring or a fan runs on)
    if (slope) { /* (done) */ } else if (l > a && l > 0) { V.x += (tx - V.x) / l * a; V.z += (tz - V.z) / l * a; } else { V.x = tx; V.z = tz; }
    p.air = p.ground ? 0 : (p.air || 0) + dt; p.early = p.jump ? M.early : Math.max(0, (p.early || 0) - dt); p.jump = false;
    if (p.early > 0 && !p.held && (p.ground || (p.air <= M.coyote && !p.jumped))) { V.y = Math.sqrt(2 * M.g * M.jump * (p.high || 1)); if (p.on && !p.on.frame) { V.x += (p.on.mx || 0) / (p.dtw || dt); V.z += (p.on.mz || 0) / (p.dtw || dt); } p.ground = false; p.on = null; p.jumped = true; p.air = M.coyote + 1e-3; p.early = 0; p.leapt = (p.leapt || 0) + 1; }
    const was = p.ground, vy0 = V.y; if (!was) V.y = Math.max(-16, V.y - M.g * (p.weight ?? 1) * (V.y < 0 ? M.fall : 1) * dt); else V.y = 0;
    if (li != null) V.y = typeof p.lift === 'number' ? V.y + (li - V.y) * Math.min(1, dt * 6) : vy0 + (li - vy0) * Math.min(1, dt * 5);   // (steam, a fan from below, no weight: set by the level)
    // the two small jets. A new press just above the ground is the next jump, not a hover
    let hov = false; if (was) p.hov = 0; else if (p.hold && li == null && p.hovers !== false && !p.held && V.y < 0.3 && (p.hov || 0) < M.hover) { const g = p.hover > 0 ? null : W.floor(X.x, X.y + 0.05, X.z, R * 0.55); if (!g || X.y - g.y > 0.4) { hov = true; p.hov = (p.hov || 0) + dt; V.y = vy0 + (0.12 * Math.sin(p.hov * 9) - 0.1 - vy0) * Math.min(1, dt * 24); } } p.hover = hov ? p.hov : 0;
    X.x += V.x * dt; X.z += V.z * dt; const y0 = X.y; X.y += (was || li != null || hov ? V.y : (V.y + vy0) / 2) * dt;
    // his head against something
    if (V.y > 0) for (const s of S) if (s.solid && s.kind !== 'field' && s.y >= y0 + H - 0.05 && s.y < X.y + H && over(s, X.x, X.z, R * 0.5) != null) { X.y = s.y - H; V.y = Math.min(0, V.y); }
    const low = M.edge + (p.on && p.on.kind === 'ramp' ? p.on.h / p.on.d * R + 0.02 : 0); out(p, R, H, low); out(p, R, H, low);   // (on a slope the ground before his toes is higher)
    // the ground: with the edge help he is lifted onto what he only just misses; on the ground he stays on slopes and small steps
    const f = V.y <= 0 ? W.floor(X.x, Math.max(y0, X.y) + M.edge + (was ? 0.02 : 0), X.z, R * 0.55) : null;
    if (f && X.y <= f.y + (was ? M.snap : 0)) { if (!was) p.landed = Math.max(p.landed || 0, -V.y); X.y = f.y; V.y = 0; p.ground = true; p.on = f.s; p.jumped = false; p.hover = 0; } else { p.ground = false; p.on = null; }
  }
  // a place (and the way somebody looks) goes along with what this solid did in this picture
  W.carry = (s, o, p = null) => { const dx = o.x + s.mx - s.x, dz = o.z + s.mz - s.z, c = Math.cos(s.ma), n = Math.sin(s.ma); o.x = s.x + dx * c + dz * n; o.z = s.z - dx * n + dz * c; if (p) p.yaw = (p.yaw || 0) + s.ma; };
  // want.x, want.z: where he wants to go in the world; dt = one picture (cut into pieces of at most a hundredth of a second)
  W.step = (p, want, dt) => {
    if (dt <= 0) return; const s = p.on; p.dtw = dt; p.landed = 0; if (s) p.fr = s.frame ? s.deck || s : null;
    // he has jumped from a moving ground: it still takes him along, until he is no longer over it
    if (!s && p.fr) { const f = p.fr, h = S.includes(f) ? over(f, p.pos.x + f.mx, p.pos.z + f.mz, 1.2) : null; if (h == null || p.pos.y < h - 2.5 || p.pos.y > h + 7) { p.vel.x += f.mx / dt; p.vel.z += f.mz / dt; p.fr = null; } else W.carry(f, p.pos, p); }
    if (s && s.frame) { W.carry(s, p.pos, p); if (s.kind === 'field') { const h = over(s, p.pos.x, p.pos.z, 0.6); if (h != null) p.pos.y = h; } else p.pos.y += s.my; }
    else if (s && s.path) { p.pos.x += s.mx; p.pos.y += s.my; p.pos.z += s.mz; if (s.ma) { const dx = p.pos.x - s.x, dz = p.pos.z - s.z, c = Math.cos(s.ma), n = Math.sin(s.ma); p.pos.x = s.x + dx * c + dz * n; p.pos.z = s.z - dx * n + dz * c; p.yaw = (p.yaw || 0) + s.ma; } }
    const n = Math.max(1, Math.ceil(dt / 0.0101)), h = dt / n; for (let i = 0; i < n; i++) one(p, want, h);
  };
  // from a place in a direction (length 1): metres until the first solid, or len
  W.ray = (o, d, len, pad = 0, skip = null, only = null) => {
    let best = len;
    for (const s of only || S) {
      if (!only && (!s.solid || s.cam === false || s === skip)) continue; const dx = o.x - s.x, dz = o.z - s.z, lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c, ux = d.x * s.c - d.z * s.s, uz = d.x * s.s + d.z * s.c, k = s.kind === 'cyl' ? 0.9 : 1; let t0 = 0, t1 = best;
      const slab = (p, v, a, b) => { if (Math.abs(v) < 1e-9) return p >= a && p <= b; let u = (a - p) / v, w = (b - p) / v; if (u > w) [u, w] = [w, u]; if (u > t0) t0 = u; if (w < t1) t1 = w; return t0 <= t1; };
      if (slab(lx, ux, -s.w / 2 * k - pad, s.w / 2 * k + pad) && slab(lz, uz, -s.d / 2 * k - pad, s.d / 2 * k + pad) && slab(o.y, d.y, s.y - pad, s.y + s.h + pad) && t0 > 0 && t0 < best) best = t0;
    }
    return best;
  };
  const one1 = [null]; W.hits = (s, o, d, len, pad = 0) => { one1[0] = s; return W.ray(o, d, len, pad, null, one1) < len; };   // (does the line cross this one, whatever it is)
  // the nearest distance from a place to a solid's outline (0 = inside)
  W.near = (s, x, y, z) => { const dx = x - s.x, dz = z - s.z, v = Math.max(0, s.y - y, y - s.y - s.h); if (s.kind === 'cyl') return Math.hypot(Math.max(0, Math.hypot(dx, dz) - s.r), v); const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c; return Math.hypot(Math.max(0, Math.abs(lx) - s.w / 2), Math.max(0, Math.abs(lz) - s.d / 2), v); };
  return W;
}
