// MOUNTAIN BIKE, the action (22 Dec 2026, Michal: "do not make the MTB childish make it extreme make it actionate"): the cameras, the slow motion of the jumps,
// the hits and the shake. The game (mtb2.js) says what happens, this file says how it feels:
//   ACT = makeAct(E, { T, C, dOf, low })      ACT.reset()      ACT.off()  (menu, finish, podium: the picture stands level again)
//   ACT.camera({ st, P, q, others, snap }, rdt)  every frame of the ride; returns { s, yaw, back, side } (where the lens is, for what is drawn)
//   ACT.slow(st, left)   how slow the flight goes while its question is up       ACT.on(name, A)   takeoff · answer · land · sit · hop · up · bump · boost
//   ACT.covers(p)        would somebody standing at p hide him in the side view?
//   ACT.view = { w: 0 .. 1, az, el, share, fov, y, up, open } | null     a moment (mtb2big.js) wants another view: az = how far round him (0 = behind, 180 = in front of him), y = where he is in the
//                        picture (-1 .. 1), up = it looks that much higher, open = there is no trail beside him, the lens only keeps off the ground. A question's view always wins
// One camera, two views, one mix between them, so it always moves on an arc round him and never cuts:
//   RIDE  low and close behind him; faster = a wider lens AND nearer, so he keeps his size while the forest tears past
//   HERO  a question jump: it swings round to a low view from the side, he hangs large between the question and the cards, the ground far below
// (3) all angles in degrees, metres, seconds; share = his height as a part of the picture's height. Change the look here.
export const N = {
  tall: 1.27, mid: 0.64,                                   // his height on the bike, and its middle over the wheels
  slowV: 9, fastV: 20,                                     // from .. to: the speeds between which the lens opens
  ride: { pt: { fov0: 62, fov1: 74, share: 0.2, el: 13, aim: 9 }, ls: { fov0: 55, fov1: 66, share: 0.21, el: 12, aim: 9.5 } },   // (el: how high the lens stands over him, aim: how far it looks down; the difference puts him a little under the middle)
  ahead: 0.42, turn: 5.2, slope: 0.82, roll: 0.3, rollMax: 8,   // (it looks 0.42 s ahead into the bend; it lies along the slope; it leans with him)
  hero: { pt: { fov: 56, share: 0.3, az: 50, drift: 13, el: 5 }, ls: { fov: 48, share: 0.37, az: 54, drift: 12, el: 4 }, big: 0.8, wide: 3.6, in: 0.75, from: 0.5, out: 0.8 },   // (az: how far round to the side, from, out: it starts back 0.5 s before the wheels touch and needs 0.8 s, so the landing is still seen a little from the side, drift: how much further while he hangs there, wide: never further beside the middle of the trail)
  monster: { az: -12, el: 24, share: 0.15, ls: 0.21, fov: 70 },       // (the last jump after a right answer: the lens falls back and rises over him, so he turns in the air with the lake far below him)
  crash: { az: 30, el: 17, over: 15, share: 0.2, edge: 0.35 },        // (edge: the lens stays over the trail in a crash too, that far out to its side; 1 = the edge. In a bend it never swings to the side of the high wall and stands up to that much (over) higher, to look over the bank at him on the ground)
  land: { nose: 0.17, hop: { kick: 0.05, jump: 0.09, big: 0.15 }, stop: 0.05 },   // (he comes down rear wheel first, the nose slaps after it, the bike jumps up once more; stop: the time stands still that long)
  sus: { kick: 0.032, jump: 0.045, crouch: 0.028, rough: 0.01, hz: 9 },           // (fork and rear shock, metres in the bike, 0.045 = pushed right in: a landing, the crouch before a lip, rough ground)
  hang: { out: 0.5, a: 0.45, b: 0.85, creep: 3.4, fast: 0.78, spot: 0.06 },       // (every trick of Blender A: out into it in half a second, between a and b of the clip he hangs in the air while the question is open and never quite stands still, then the rest explodes. fast: the slowest that rest may go; spot: he is ready that long before the wheels touch)
  low: 0.85, edge: 0.62,                                               // never nearer to the ground
};
const D = Math.PI / 180, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (k, dt) => 1 - Math.exp(-k * dt), mix = (a, b, t) => a + (b - a) * t, sm = (t) => { t = cl(t, 0, 1); return t * t * (3 - 2 * t); }, ang = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// the clock of a trick (seconds of its clip). hangAt: t real seconds after the lip, the question is open. goAt: sec seconds after the answer, from the place c0 where he hung to the end d, with air seconds
// left: it starts at more than full speed, that is the reward, and slows down a little towards the end, so he sees his landing
export const hangAt = (t) => { const H = N.hang, x = cl(t / H.out, 0, 1); return H.a * (1 - (1 - x) * (1 - x)) + (H.b - H.a) * (1 - Math.exp(-Math.max(0, t - H.out) / H.creep)); };
export const goAt = (sec, c0, d, air) => { const D0 = Math.max(0.05, Math.min(air - N.hang.spot, (d - c0) / N.hang.fast)), x = cl(sec / D0, 0, 1); return c0 + (d - c0) * (0.4 * x + 0.6 * (1 - (1 - x) * (1 - x))); };
// a landing in the suspension: right in within 0.05 s, out again, one small second dip
const DIP = (t) => (t < 0 ? 0 : t < 0.05 ? t / 0.05 : t < 0.18 ? Math.cos((t - 0.05) / 0.13 * Math.PI / 2) : t < 0.24 ? 0 : t < 0.42 ? 0.27 * Math.sin((t - 0.24) / 0.18 * Math.PI) : 0);

export function makeAct(E, { T, C, dOf }) {
  const V3 = E.THREE.Vector3, cam = E.camera, pos = new V3(), look = new V3(), _a = {}, calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches ? 0.3 : 1;
  const c = { s: 0, yaw: 0, back: 4.6, side: 0 }, M = {};   // (c: what the game reads; M: everything the camera remembers)
  const wide0 = innerWidth > innerHeight, free = { top: wide0 ? 0.19 : 0.17, bottom: wide0 ? 0.7 : 0.8 };                  // the part of the picture between the question and the cards (0 = the upper edge)
  const reset = () => { Object.assign(M, { on: false, y: 0, vy: 0, ty: 0, tv: 0, slope: 0, roll: 0, hot: 0, h: 0, hs: 1, ht: 0, cr: 0, crS: 0, kick: 0, kk: 0, mo: 0, vw: 0, tr: 0, t: 0, snap: 0, hit: 0, dip: 0, dipV: 0, big: 0, uA: null, nose: 0, noseV: 0, hopT: 9, hopH: 0, spd: 0, wall: 0, bend: 0 }); };
  reset();
  // where the question ends and the cards begin, measured once when they are up
  const measure = () => { if (typeof document === 'undefined' || !document.querySelector) return; const q = document.querySelector('#ta .ta-q'), r = document.querySelector('#ta .ta-row'); if (!q || !r || !q.getBoundingClientRect) return; const a = q.getBoundingClientRect(), b = r.getBoundingClientRect(); if (a.height > 8 && b.height > 8 && b.top > a.bottom) { free.top = a.bottom / innerHeight; free.bottom = (b.top - 14) / innerHeight; } };
  // the side the hero view goes to: where nobody rides between the lens and him
  const pickSide = (st, others) => { let L = 0, R = 0; const d = dOf(st, st.s); for (const o of others || []) { const e = o.s - st.s; if (e < -7 || e > 9) continue; const x = dOf(o, o.s) - d, w = 1 - Math.abs(e) / 10; if (x > 0.2) R += w; else if (x < -0.2) L += w; } return R > L + 0.05 ? -1 : L > R + 0.05 ? 1 : M.hs > 0 ? -1 : 1; };
  // where the lens really is on the trail (in a tight bend it swings out over the wall): in the ride it stays between the edges, and never under the ground. w = 1 the ride, 0 the views from the side; free = there is no trail (Coder 2)
  const lens = (st, back, w, free, cr = 0) => { const Q = T.toSD(pos.x, pos.z, st.s - back, 5); let s = Q.s; for (let i = 0; i < 2; i++) { const p = T.pos(s, 0, _a), a = T.heading(s); s = cl(s + (pos.x - p.x) * Math.sin(a) + (pos.z - p.z) * Math.cos(a), T.S0, T.S1); } const p = T.pos(s, 0, _a), a = T.heading(s), d = (p.x - pos.x) * Math.cos(a) + (pos.z - p.z) * Math.sin(a), m = T.spread(s) > 0 ? T.pathD(s, st.k) : 0, H = T.hw(s) * mix(N.edge, N.crash.edge, cr), go = (cl(d, m - H, m + H) - d) * w; pos.x -= Math.cos(a) * go; pos.z += Math.sin(a) * go; const e = d + go, fl = free ? T.ground(s, e) + N.low : T.inVoid(s) ? -1e9 : Math.max(T.ride(s, cl(e, -T.hw(s), T.hw(s))), Math.abs(e) > T.halfAll(s) ? T.ground(s, e) : -1e9) + N.low; if (pos.y < fl) pos.y = fl; };
  const gone = new Set(), hurt = (a) => { M.tr = Math.min(1, Math.max(M.tr, a)); };

  const api = { N, M, reset, view: null,
    off() { cam.up.set(0, 1, 0); M.on = false; },
    free: (st, others, or) => { let L = 0, R = 0; const d = dOf(st, st.s); for (const o of others || []) { const e = o.s - st.s; if (e < -8 || e > 3) continue; if (dOf(o, o.s) > d) R++; else L++; } return R > L ? -1 : L > R ? 1 : or; },   // (the side behind him where nobody rides: + = right)
    // the flight's slow motion: he comes down just when his time is over (left = seconds he still has)
    slow: (st, left) => cl(((1 - st.air.u) * st.air.f.T - 0.28) / Math.max(0.05, left), 0.02, 1),
    on(name, A) {
      if (name === 'takeoff') { M.kick = Math.max(M.kick, 5); hurt(0.22); if (A && A.J) { M.ht = 1e-6; M.uA = null; M.tA = null; M.tc = 0; M.big = A.J.big ? 1 : 0; M.hs = 0; } }
      else if (name === 'answer') { M.snap = 0.3; M.kick = 7; if (A) M.uA = A.u; }
      else if (name === 'land') { const big = A && A.J && A.J.big, bad = A && A.J && !A.ok; hurt(bad ? 0.95 : big ? 0.85 : A && A.J ? 0.6 : 0.42); M.dipV -= bad ? 3.4 : big ? 3.6 : A && A.J ? 2.6 : 1.7; M.hit = bad ? N.land.stop + 0.02 : A && A.J ? N.land.stop : 0; M.hopT = bad ? 9 : 0; M.hopH = big ? N.land.hop.big : A && A.J ? N.land.hop.jump : N.land.hop.kick; M.kick = Math.min(M.kick, -5); if (bad) M.crS = 1; }
      else if (name === 'roll') { hurt(0.6); M.dipV -= 1.2; } else if (name === 'slide' || name === 'hop') hurt(0.4); else if (name === 'on') { hurt(0.6); M.dipV -= 1.8; M.crS = 0; } else if (name === 'up') { M.crS = 0; M.kick = 6; }   // (the crash: a roll, the slide, back on the bike)
      else if (name === 'bump') { hurt(0.55); M.dipV -= 1.4; } else if (name === 'boost') M.kick = Math.max(M.kick, 6);
      else if (name === 'drop') { M.kick = Math.max(M.kick, 7); hurt(0.35); } else if (name === 'crack') hurt(0.3); else if (name === 'boom') { hurt(0.9 * A); M.dipV -= 2.4 * A; } else if (name === 'split') hurt(0.34);
    },
    // his own body, after pose() and clips() and before the clips run on: the timing of the trick, the landing on the rear wheel, the small bounce
    move(st, R, dt) {
      const A = st.air, clip = R.cur; if (A && A.J && A.ok !== false && /^trick_/.test(clip) && R.acts[clip]) { const a = R.acts[clip], d = a.getClip().duration - 0.003, e = 0.02; let t, v;
        if (A.ok == null) { t = M.tc = Math.max(M.tc, hangAt(M.ht)); v = (hangAt(M.ht + e) - hangAt(M.ht)) / e / Math.max(0.03, E.timeScale || 1); } else { if (M.tA == null) M.tA = M.tc; const T1 = A.T || A.f.T, sec = (A.u - A.liftU) * T1, air = (1 - A.liftU) * T1; t = goAt(sec, M.tA, d, air); v = (goAt(sec + e, M.tA, d, air) - t) / e; }
        a.paused = false; a.enabled = true; a.timeScale = Math.max(0.001, v); a.time = cl(t - a.timeScale * dt, 0, d); }   // (the mixer adds that step again; a friend's phone gets the speed too)
      const want = A && !(A.J && A.ok === false) ? N.land.nose * sm((A.u - 0.62) / 0.36) * (A.kick ? 0.6 : 1) : 0; if (A) { M.nose += (want - M.nose) * ease(14, dt); M.noseV = 0; } else for (let i = 0; i < 2; i++) { M.noseV += (-M.nose * 620 - M.noseV * 21) * dt / 2; M.nose += M.noseV * dt / 2; }   // (on the ground a stiff spring slaps the front wheel down)
      M.hopT += dt; const x = (M.hopT - 0.16) / 0.24, hop = !A && x > 0 && x < 1 ? 4 * M.hopH * x * (1 - x) : 0; if (Math.abs(M.nose) < 1e-4 && !hop) return; R.root.rotation.x -= M.nose; R.root.position.y += hop + (A ? 0 : R.wb / 2 * Math.abs(Math.sin(M.nose)));
    },
    // fork and rear shock, of every rider: the wheels come up, he sinks and nods, so the wheels stay on the ground
    spring(st, R, dt, me) {
      if (!R.sus) return; const Q = R.sq || (R.sq = { t: 9, k: 0, on: false, air: false, c: 0, n: 0 }), A = st.air, on = !!st.fall && !!st.fall.kind && st.fall.t > 1.73, X = N.sus; Q.t += dt; if (Q.air && !A && !st.fall) { Q.t = 0; Q.k = Q.kick ? X.kick : X.jump; } if (on && !Q.on) { Q.t = 0; Q.k = X.jump; } Q.on = on; Q.air = !!A; Q.kick = !!(A && A.kick);
      if (A || (st.fall && !on)) { R.sus(0, 0); Q.c = 0; return; } Q.c += ((R.cur === 'crouch' ? X.crouch : 0) - Q.c) * ease(9, dt); let f = 0, r = 0; if (me && st.v > 8 && T.surface(st.s, st.k) !== 'water') { Q.n += dt * X.hz * 2 * Math.PI; const w = R.wb / Math.max(4, st.v) * X.hz * 2 * Math.PI, z = (a) => Math.max(0, 0.45 + 0.35 * Math.sin(a) + 0.3 * Math.sin(a * 0.63 + 1.7)), h = X.rough * cl((st.v - 8) / 8, 0, 1); f = h * z(Q.n); r = h * z(Q.n - w); }
      const o = R.sus(Q.c + f + Q.k * DIP(Q.t - 0.05), Q.c + r + Q.k * DIP(Q.t)); if (st.turn) return; R.body.position.y -= o.down; R.body.rotation.x += o.pitch;
    },
    covers(p) { if (M.h > 0.25 && !M.big) { if (gone.has(p)) return true; const bx = M.px - pos.x, bz = M.pz - pos.z, ax = p.x - pos.x, az = p.z - pos.z, l = Math.hypot(bx, bz) || 1, r = Math.hypot(ax, az) || 1; if (r < l + 9 && Math.abs(ang(Math.atan2(ax, az) - Math.atan2(bx, bz))) < 0.62 / l + 0.5 / r) { gone.add(p); return true; } } else if (M.h < 0.05) gone.clear();   // (a rival right behind him would melt into his outline: in the big view he hangs there alone; whoever was hidden comes back with the ride)
      if (M.vw > 0.2 && Math.hypot(p.x - pos.x, p.z - pos.z) < 2.5) return true; if (M.h < 0.25 && !(M.vw > 0.5 && api.view && api.view.open)) return false; const ax = pos.x, az = pos.z, bx = M.px - ax, bz = M.pz - az, l = bx * bx + bz * bz || 1, t = ((p.x - ax) * bx + (p.z - az) * bz) / l; return t > -0.3 && t < 0.9 && Math.hypot(ax + bx * t - p.x, az + bz * t - p.z) < (M.h > 0.25 ? 0.75 + 1.9 * (1 - t) : 0.75); },   // (in his big view nobody is nearer to the lens than he is: a rival there would be the giant of the picture)
    camera({ st, P, q = null, others = [], snap = false, up = 0 }, rdt) {
      const pt = innerWidth < innerHeight, asp = innerWidth / Math.max(1, innerHeight), first = snap || !M.on, k = (r) => (first ? 1 : ease(r, rdt)), A = st.air, J = A && A.J, R = pt ? N.ride.pt : N.ride.ls, H = pt ? N.hero.pt : N.hero.ls; M.on = true; M.t += rdt; M.px = P.x; M.pz = P.z;
      // time: back to full speed at once after the answer; a tiny stop when he lands gives the hit its weight
      if (M.snap > 0 && !q) { M.snap -= rdt; E.timeScale += (1 - E.timeScale) * ease(18, rdt); } if (M.hit > 0) { M.hit -= rdt; E.timeScale = M.hit > 0 ? 0.12 : 1; }
      // RIDE: where he is, how steep it goes down ahead, how fast
      const hot = sm((st.v - N.slowV) / (N.fastV - N.slowV)); M.hot += (hot - M.hot) * k(q && !J ? 1.6 : 2.6);
      { let d = ang(T.heading(Math.min(T.S1, st.s + (A ? 5 : Math.max(3, st.v * N.ahead)))) - c.yaw); c.yaw = ang(c.yaw + d * k(N.turn)); }
      M.slope += (Math.atan2(T.y(st.s - 2) - T.y(st.s + 8), 10) - M.slope) * k(3.4);
      const gy = T.ride(st.s, dOf(st, st.s)), go = J ? (J.big ? 1 : 0.8) : 0.55, ty = A ? mix(T.inVoid(st.s) ? T.y(st.s) : gy, st.y, go) : st.y;   // (in the air he climbs up the picture: the lens goes only half the way with him)
      if (first) { M.y = ty; M.ty = ty; M.tv = 0; M.vy = 0; } else { const v = (ty - M.ty) / Math.max(rdt, 0.004); M.ty = ty; M.tv += (cl(v, -30, 30) - M.tv) * ease(18, rdt); for (let i = 0, n = 2, h = rdt / n; i < n; i++) { M.vy += ((ty - M.y) * 130 + (M.tv - M.vy) * 15) * h; M.y += M.vy * h; } const e = M.y - ty, m = A ? 1 : 0.3; if (Math.abs(e) > m) { M.y = ty + Math.sign(e) * m; M.vy = M.tv; } }   // (a spring: it sinks into a hollow, floats over a crest)
      for (let i = 0; i < 2; i++) { M.dipV += (-M.dip * 160 - M.dipV * 13) * rdt / 2; M.dip += M.dipV * rdt / 2; }
      M.kick += (0 - M.kick) * ease(3.2, rdt); M.kk += (M.kick - M.kk) * ease(20, rdt); M.roll += (cl(st.lean * N.roll, -N.rollMax * D, N.rollMax * D) * calm * (q ? 0.55 : 1) - M.roll) * k(6);
      // HERO: 0 .. 1, in when he leaves the lip, out on the way down
      if (M.ht > 0) { M.ht += rdt; if (!M.hs) { M.hs = pickSide(st, others); if (M.h < 0.02) M.az0 = 0; } if (q && M.ht > 0.3 && !M.seen) { measure(); M.seen = true; } const left = A ? (1 - A.u) * (A.T || A.f.T) : 0; if (!J || (M.uA != null && left < N.hero.from)) { M.ht = 0; M.seen = false; } }
      M.hv = M.ht > 0 ? Math.min(1, (M.hv || 0) + rdt / N.hero.in) : Math.max(0, (M.hv || 0) - rdt / N.hero.out); if (first) M.hv = 0; const h = M.h = sm(M.hv); if (h > 0.5 && M.ht > 0) M.dr = (M.dr || 0) + rdt; else if (h === 0) M.dr = 0;
      const V = api.view, w = M.vw = V ? cl(V.w, 0, 1) * (1 - h) : 0; M.cr += (M.crS - M.cr) * k(M.crS ? 5 : 2.6); const cr = M.cr * (1 - h) * (1 - w);

      { const on = M.big && A && J && A.ok && M.ht > 0 && (1 - A.u) * (A.T || A.f.T) > 0.95; M.mo = cl(M.mo + (on ? rdt / 0.7 : -rdt / 0.9), 0, 1); if (first) M.mo = 0; } const mo = sm(M.mo) * h, Q = N.monster;

      // the mix. RIDE's lens opens with the speed and comes nearer by exactly as much as he would have shrunk
      const f0 = cl(mix(R.fov0, R.fov1, M.hot * calm + (1 - calm) * 0.2) + M.kk * calm, 50, 82), fr = w && V.fov ? mix(f0, V.fov * (pt ? 1 : 0.84), w) : f0, fov = mix(fr, mix(H.fov, Q.fov * (pt ? 1 : 0.84), mo) + M.kk * 0.6 * calm, h), share = mix(mix(mix(R.share, N.crash.share, cr), w ? (pt ? V.share : V.ls || V.share * 1.12) : 0, w), mix(H.share * (M.big ? N.hero.big : 1), pt ? Q.share : Q.ls, mo), h);
      let dist = N.tall / (share * 2 * Math.tan(fov * D / 2)), azH = (H.az + H.drift * (1 - Math.exp(-(M.dr || 0) / 4)) + Q.az * mo) * D; const side = M.hs || 1; { const d0 = dOf(st, st.s) * side, room = N.hero.wide - d0; if (!M.big && dist * Math.sin(azH) > room) azH = Math.asin(cl(room / dist, 0.2, 1)); }
      { const b = ang(T.heading(Math.min(T.S1, st.s + 5)) - T.heading(Math.max(T.S0, st.s - 9))); M.wall += (sm(cl(b * side, 0, 0.5) / 0.5) - M.wall) * k(4); M.bend += (sm(Math.abs(b) / 0.6) - M.bend) * k(4); }   // (0 .. 1: how much of a wall stands on the side he is looked at from)
      const az = side * mix(cr * N.crash.az * (1 - M.wall) * D, azH, h) + (w ? (V.az * D + (V.open ? ang(T.heading(st.s - 5) - c.yaw) : 0)) * w : 0), el = mix(mix(mix(R.el, N.crash.el + N.crash.over * M.bend, cr), w ? V.el : 0, w) * D + M.slope * N.slope * Math.cos(az), mix(H.el, Q.el, mo) * D, h), yaw = c.yaw + az;   // (yaw: the way the lens looks; + = it stands on his right and looks to the left)
      const fy = mix(M.y, P.y, Math.max(h, cr * 0.6)) + N.mid + M.dip * 0.09 * (1 - h * 0.5), sx = Math.sin(yaw), cz = Math.cos(yaw), ce = Math.cos(el);
      pos.set(P.x - sx * dist * ce, fy + dist * Math.sin(el), P.z - cz * dist * ce); const back = dist * ce * Math.cos(az); lens(st, back, (1 - h) * (1 - w), w > 0.5 && V.open, cr);
      // which way it looks: he stays where he belongs in the picture (ride: a little under the middle; hero: the middle between question and cards)
      const tv = Math.tan(fov * D / 2), yR = -Math.tan((R.el - R.aim) * D) / Math.tan(fr * D / 2), yH = 1 - (free.top + free.bottom) + (pt ? 0.03 : 0.08), yN = mix(w && V.y != null ? mix(yR, V.y, w) : yR, yH, h), xN = mix(w ? (V.x || 0) * w : 0, -side * (pt ? 0.02 : 0.1), h);   // (xN: on a wide screen a little more room in front of him)
      const dx = P.x - pos.x, dy = fy - pos.y, dz = P.z - pos.z, hd = Math.hypot(dx, dz) || 1e-6; let vy = Math.atan2(dx, dz) + Math.atan(xN * tv * asp), vp = Math.atan2(dy, hd) - Math.atan(yN * tv) + (up * 7 * (1 - w) + (w ? V.up * w : 0)) * D;
      if (h > 0) { const e = Math.atan2(P.y + N.mid - pos.y, hd), y = Math.tan(e - vp) / tv, H = Math.min(N.tall * 1.12 / (dist * tv) / 2, 0.98 * (free.bottom - free.top)), y2 = cl(y, 1 - 2 * free.bottom + H + 0.07, 1 - 2 * free.top - H - 0.05); vp += (e - Math.atan(y2 * tv) - vp) * Math.min(1, h * 5); }   // (all of him between the question and the cards, however deep or high the jump is)
      // the shake: soft waves, not noise: a hit dies away in a quarter of a second, the trail hums in the picture all the time
      if (E.shakeA > 0) { hurt(Math.min(1, E.shakeA * 1.1)); E.shakeA = 0; } M.tr = Math.max(0, M.tr - rdt * (M.tr > 0.5 ? 3.2 : 2.2)); const quiet = q ? (J ? 0 : 0.35) : 1, hum = A || st.fin ? 0 : (0.05 + 0.2 * M.hot) * D * quiet * (T.surface(st.s, st.k) === 'wood' ? 1.5 : 1), sh = M.tr * M.tr * 2.4 * D * (q ? 0.4 : 1), t = M.t; let ro = M.roll * (1 - h);
      vp += calm * (hum * (Math.sin(t * 71) * 0.6 + Math.sin(t * 113 + 1) * 0.4) + sh * (Math.sin(t * 58) * 0.7 + Math.sin(t * 91 + 2) * 0.3)); vy += calm * (hum * 0.5 * Math.sin(t * 83 + 3) + sh * 0.6 * Math.sin(t * 67 + 4)); ro += calm * (hum * 0.6 * Math.sin(t * 61 + 5) + sh * 0.8 * Math.sin(t * 49 + 6));
      const cp = Math.cos(vp); look.set(pos.x + Math.sin(vy) * cp * 10, pos.y + Math.sin(vp) * 10, pos.z + Math.cos(vy) * cp * 10); cam.up.set(-Math.cos(vy) * Math.sin(ro), Math.cos(ro), Math.sin(vy) * Math.sin(ro));   // (+ leans to the right, as he does)
      E.cam(pos, look, 1e4, pt ? fov : fov / 0.78); if (Math.abs(cam.fov - fov) > 1e-3) { cam.fov = fov; if (cam.updateProjectionMatrix) cam.updateProjectionMatrix(); } cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld(); E.focusAt = P; E.focus = dist;
      c.s = st.s; c.back = Math.max(2, back); c.behind = Math.abs(ang(vy - c.yaw)) + Math.atan(tv * asp) > 1.6 ? 34 : 0;   // (behind: the picture shows that many metres more behind him, the world must draw them)
      c.side = az; c.view = vy; return c;
    } };
  return api;
}
