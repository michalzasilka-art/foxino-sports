// TINY TEAM 2 · planet 5 · BUBBLE OCEAN: the two rides (Coder 4, 24 Dec 2026). PUFF, the boat for two: {a} steers left and right, {b} blows it up (round = up, slim = down); six rings of light, pillars one runs softly against,
// then a sentence with a gap and three rings with a word each (the three gates of today's level 5). And the whale: he hears every word, comes nearer, and in the end he carries both out through the roof of the water.
// Both rides are ONE picture for both players: the line between the halves is gone while they sit side by side. Every device works out the boat for itself from both sticks, the host puts the other one right twice a second.
//   D.ride = makeRide(G, D, cards)    .board() .update(dt) .draw(rdt, t) .cards() .b = the boat .ask = the sentence .hoops .asks      D.on = they sit in the boat
import * as THREE from '/penalty/lib/three.module.min.js';
import { WHO as NAMES } from '../ui.js?v=9';
import * as PLAY from '../play.js?v=12';
import { P5, LOOK } from './sealand.js?v=1';
import { SCALE } from '/shared/future/song.js?v=1';
import * as FUTURE from '/shared/future/future.js?v=1';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, WHO = ['a', 'b'], SIDE = { a: 1, b: -1 }, STICK = 5, turn = (a, b) => { let d = b - a; while (d > PI) d -= 2 * PI; while (d < -PI) d += 2 * PI; return d; };
const HUE = [0xa080f2, 0xffbe52, 0x2fc7c0], CSS = ['#6a4bd0', '#a8661a', '#157f78'], CHIP = '#4a5578', PLAIN = 0xd6e4ff, named = (q) => !!(PLAY.NAMED && q && q.words && q.words.some((x) => PLAY.NAMED.test(x.text)));   // (a word that names a colour never stands on a ring of another colour)
// where the whale swims after 0 … 5 words, seen from the middle of the reef; his way up at the end; how long it takes
const AWAY = [[-15, 10, 74], [11, 9, 62], [-9, 8, 52], [13, 8, 40], [-12, 7.5, 34], [10, 6.5, 30]], ROOF = 26, RISE = 9.6;
const PATH = new THREE.CatmullRomCurve3([[0, -0.6, 264], [0, 1.4, 255], [1, 6, 244], [5, 11, 234], [12, 15.5, 229], [18, 20.5, 233], [19, 27.5, 242], [15, 33.4, 252], [8, 33, 262], [1, 28, 270], [-3, ROOF + 0.4, 278], [-4, ROOF + 0.7, 287]].map((p) => V(...p)));
const REST = (() => { const p = PATH.getPointAt(1), t = PATH.getTangentAt(1); return { x: p.x, y: p.y, z: p.z, yaw: Math.atan2(t.x, t.z) }; })();

const BACK = { kind: 'box', path: () => ({}), x: 0, y: 0, z: 0, w: 1, h: 1, d: 1, yaw: 0, ma: 0, mx: 0, my: 0, mz: 0, c: 1, s: 0 };   // (the whale's back, for the figures: something that moves and takes them along)

export function makeRide(G, D, cards) {
  const b = { ...P5.boat, z0: P5.boat.z, vx: 0, vy: 0, vz: 0, round: 0.4, steer: 0, up: false, hit: -9, push: -9 }, A = { state: 'idle', q: null, r: 'b', shut: [false, false, false], tries: 0, on: -1, k0: 0, took: -1 }, puff = LOOK.boat(D.H, G), W = LOOK.whale(D.H, G), S = D.sent, v0 = V(), v1 = V(), eye = V(), look = V(), from = V(); let rings = 0, rise = 0, out = 0, back = 0, cam0 = 0, tune = 0, tuneT = 0; D.on = null;
  const ring = (R, r, color) => { const m = new THREE.Mesh(new THREE.TorusGeometry(R, r, 8, 30), FUTURE.material('glow', { color, own: 1 })); G.add(m); return m; };
  const hoops = P5.hoops.map(([x, y, z]) => { const m = ring(2.5, 0.16, 0xffc24a); m.position.set(x, y, z); m.userData.noCast = true; return { m, x, y, z, hit: 0, t: 0 }; }), asks = P5.ask.at.map(([x, y], i) => { const m = ring(3.3, 0.42, HUE[i]); m.position.set(x, y, P5.ask.z); return { m, x, y, shut: 0 }; });
  const say = (t, ms) => G.say('ab', t, ms), atBoat = () => { puff.g.position.set(b.x, b.y, b.z); puff.g.updateMatrixWorld(); }, seat = (w, o) => puff.g.localToWorld(o.set(SIDE[w] * 0.55, puff.top.position.y + 0.1, 0.12)), deck = (w, o) => W.g.localToWorld(o.set(SIDE[w] * 1.15, 3.12, 1.75));

  // ---------- what happens, on both devices in the same order
  G.on('off', () => { const o = D.on; if (!o || o.off) return; o.off = true; D.step = 3; G.snd.play('splash'); G.big('ALL ABOARD!', '{a} steers. {b} blows PUFF up and down.', 2000); G.wide({ at: V(0, 0, b.z), come: 1.1, go: 0.9, play: (t, dt, cam, as) => behind(dt, cam, as) }); });
  G.on('hoop', ({ i, ok }) => { const h = hoops[i]; h.hit = ok ? 1 : -1; h.t = G.T; if (!ok) return; rings++; G.points(20, { x: h.x, y: h.y + 1, z: h.z }); D.song.pipe(SCALE[Math.min(7, rings)], { secs: 0.3 }); D.B.puff(h.x, h.y, h.z, { n: 14, r: 0.18, wide: 1.6 }); });
  G.on('bump', ({ i }) => { G.snd.play('boing'); b.hit = G.T; D.B.puff(D.rocks[i].x, b.y, b.z + 1.5, { n: 12, r: 0.18, wide: 1 }); });
  G.on('ask', ({ q, r }) => { if (A.state !== 'idle') return; if (!q) { A.state = 'done'; A.took = 1; return; } Object.assign(A, { state: 'ask', q, r }); if (named(q)) for (const g of asks) g.m.material = FUTURE.material('glow', { color: PLAIN, own: 1 }); cards(); G.snd.play('piece', 2); });
  G.on('wrong', ({ i }) => { if (A.state !== 'ask' || A.shut[i]) return; A.shut[i] = true; A.tries++; A.on = -1; b.push = G.T; G.lose(5, { x: asks[i].x, y: asks[i].y + 2, z: P5.ask.z }); G.snd.play('no'); if (A.tries === 1) G._answer(A.q, false, A.r); say(`No, not "${A.q.words[i].text}".`, 2000); G.after(1.2, cards); });
  G.on('right', ({ i }) => { if (A.state !== 'ask') return; A.state = 'done'; A.took = i; G.points(A.tries ? 40 : 100, { x: asks[i].x, y: asks[i].y + 2, z: P5.ask.z }); G._answer(A.q, true, A.r); say(`${A.q.right || A.q.words[i].text}!`, 1600); G.snd.play('found'); cards(); });
  G.on('land', () => { if (D.step !== 3) return; D.step = 4; D.r = 1; D.count = 0; D.nextAt = G.T + 2.2; D.on = null; G.wide(null); G.quiet = false; G.snd.play('drop'); for (const w of WHO) { const p = G.P[w]; G.pose(w, ''); p.held = false; if (!G.mine(w)) continue; p.vel.set(0, 0, 0); p.safe.set(SIDE[w] * 1.4, 0.3, 155.4); G.pull(w, { x: SIDE[w] * 1.4, y: 0.6, z: 155.4 }, { speed: 7 }); } });
  G.on('sync', (d) => { if (G.host || !D.on) return; for (const k of ['x', 'y', 'z']) b[k] += (d[k] - b[k]) * 0.5; });
  G.on('aboard', () => { if (D.step !== 7) return; D.step = 8; rise = G.T; G.quiet = true; D.line.burst(); G.snd.play('whistle'); G.big('HOLD ON!', '', 1400); G.wide({ at: V(0, 0, 246), come: 1.2, go: 0.6, play: (t, dt, cam, as) => around(t, dt, cam, as) }); });
  G.on('done', () => { if (D.over) return; D.over = true; G.points(300, W.g.position); G.sfx.cheer(); G.after(1.2, () => G.win()); });

  // ---------- the boat
  function stick() { if (G.mode === 'solo') { const p = G.P[G.active]; return { x: p.want.x, y: p.press.jump || p.press.power ? 1 : p.want.z }; } const v = (w, k) => cl(G.P[w].vel[k] / STICK, -1, 1); return { x: v('a', 'x'), y: v('b', 'z') }; }
  function sail(dt) {
    const R = P5.ride, T = G.T, s = stick(), done = A.state === 'done'; let vz = R.v * sm((T - D.on.t - 1.3) / 1.4), tx = s.x * 7.6, ty = Math.abs(s.y) > 0.12 ? 5.4 * s.y : -0.9;   // (nobody blows: he sinks slowly)
    if (!done && b.z > P5.ask.wait - 12) vz = Math.min(vz, Math.max(0, (P5.ask.wait - b.z) * 0.9)); if (T - b.hit < 0.8) vz *= 0.35;
    if (done && b.z < P5.ask.z + 2) { const g = asks[A.took], dx = g.x - b.x, dy = g.y - 0.9 - b.y; tx = cl(dx * 3.2, -9, 9); ty = cl(dy * 3.2, -7, 7); if (Math.hypot(dx, dy) > 1.6) vz = Math.min(vz, 1.5); }   // (through the right ring he goes by himself, and into the harbour)
    else if (done) { const u = cl((R.z1 - b.z) / 14); tx = tx * u * 0.4 + cl((P5.boat.x - b.x) * 1.4, -8, 8); ty = cl((P5.boat.y - b.y) * 1.4, -6, 6); vz = Math.min(vz, 1 + (R.z1 - b.z) * 1.1); }
    const e = 1 - Math.exp(-3.4 * dt); b.vx += (tx - b.vx) * e; b.vy += (ty - b.vy) * e; b.vz += (vz - b.vz) * (1 - Math.exp(-2.6 * dt)); b.z0 = b.z; b.x = cl(b.x + b.vx * dt, -R.sx, R.sx); b.y = cl(b.y + b.vy * dt, R.down, R.up); b.z = Math.min(R.z1, b.z + b.vz * dt); b.steer = b.vx / 8; b.round = cl(0.5 + b.vy / 9 + (b.y - 1) * 0.03); b.up = ty > 1;
    D.rocks.forEach((q, i) => { if (b.y > q.y + q.h + 0.9) return; const dx = b.x - q.x, dz = b.z - q.z, r = q.r + 1.9; if (Math.hypot(dx, dz) >= r) return; const sx = dx >= 0 ? 1 : -1; b.x = cl(q.x + sx * Math.sqrt(Math.max(0, r * r - dz * dz)), -R.sx - 1, R.sx + 1); if (b.y > q.y + q.h - 0.4) b.y += 3 * dt; if (T - b.hit > 1.2 && G.host && dz < 0.5) { b.hit = T; b.vx = sx * 5; G.emit('bump', { i }); } });
  }
  // the host looks what they have reached
  function voyage() {
    const T = G.T; hoops.forEach((h, i) => { if (b.z0 < h.z && b.z >= h.z) G.emit('hoop', { i, ok: Math.hypot(b.x - h.x, b.y + 0.9 - h.y) < 2.7 }); }); if (b.z > P5.ask.wait - 20 && !S.ask) { S.ask = true; G.emit('ask', { q: G._question(), r: G._turn() }); }
    if (A.state === 'ask' && b.z > P5.ask.wait - 1.5) { const i = asks.findIndex((g, j) => !A.shut[j] && Math.hypot(b.x - g.x, b.y + 0.9 - g.y) < 1.9); if (i !== A.on) { A.on = i; A.k0 = T; } if (i >= 0 && T - A.k0 > 0.7 && T - (S.gate ?? -9) > 1.2) { S.gate = T; G.emit(i === A.q.correct ? 'right' : 'wrong', { i }); } }
    if (b.z >= P5.ride.z1 - 0.06 && !S.land) { S.land = true; G.emit('land', {}); } if (G.mode === 'room' && T - (S.sync || 0) > 0.5) { S.sync = T; G.emit('sync', { x: +b.x.toFixed(2), y: +b.y.toFixed(2), z: +b.z.toFixed(2) }); }
  }
  // the lens of the ride: behind the boat, a little above it; further back before the three rings
  function behind(dt, cam, as) { const e = 1 - Math.exp(-3 * dt), k = Math.max(1, 1.25 / as), w = sm((b.z - (P5.ask.wait - 14)) / 12) * (1 - sm((b.z - P5.ask.z) / 8)); eye.x += (b.x * (0.72 - 0.4 * w) - eye.x) * e; eye.y += (b.y * (0.75 - 0.4 * w) - eye.y) * e; cam.position.set(eye.x, eye.y + 4.4 - w, b.z - (12.5 + 3.5 * w) * k); cam.up.set(0, 1, 0); cam.lookAt(eye.x * 0.9, eye.y + 1.3, b.z + 9); lens(cam, 52); if (G.S.wide) G.S.wide.at.set(b.x, b.y, b.z + 4); }
  const lens = (cam, f) => { if (Math.abs(cam.fov - f) > 0.01) { cam.fov = f; cam.updateProjectionMatrix(); } };

  // ---------- the whale
  function whale(dt, t) {
    const g = W.g, T = G.T, u = (T - D.whaleT) / (D.singT || 1), sing = D.whaleT > 0 && u >= 0 && u < 1 ? 1 : 0; if (D.step >= 8) { if (!D.finale) up(dt, t); return; } let x, y, z, yaw = 0, k = 2, swim = 0.6; const here = D.step === 7 || (D.step === 6 && D.count >= 2 && T > D.nextAt - 3.4);
    if (here) { const q = P5.whale; x = q.x; y = q.y + 0.08 * Math.sin(T * 1.1); z = q.z; yaw = q.yaw; k = 1.15; swim = 0.25; } else if (D.step === 3) { x = 27 + 3 * Math.sin(T * 0.4); y = 1 + 3 * Math.sin(T * 0.3); z = b.z + 34; k = 0.9; } else { const q = AWAY[Math.min(5, D.words)], c = P5.reefs[D.r]; x = q[0] + 3 * Math.sin(T * 0.21); y = q[1] + 0.8 * Math.sin(T * 0.37); z = (c.z0 + c.z1) / 2 + q[2]; yaw = PI + 0.45 * Math.sin(T * 0.21 + 1) + 0.5 * Math.sign(q[0]); k = 0.7; }
    const q = D.wp = D.wp || { x, y, z, yaw }; if (Math.abs(q.z - z) > 60) Object.assign(q, { x, y, z, yaw }); const e = 1 - Math.exp(-k * dt), x0 = q.x, z0 = q.z; q.x += (x - q.x) * e; q.y += (y - q.y) * e; q.z += (z - q.z) * e; const v = dt > 0 ? Math.hypot(q.x - x0, q.z - z0) / dt : 0, da = turn(q.yaw, v > 3.5 ? Math.atan2(q.x - x0, q.z - z0) : yaw); q.yaw += cl(da, -1.6 * dt, 1.6 * dt);
    g.position.set(q.x, q.y, q.z); g.rotation.set(0, q.yaw, 0, 'YXZ'); LOOK.whalePose(W, dt, t, { swim: Math.max(swim, cl(v / 8)), sing, turn: cl(da, -1, 1), look: here ? 0.8 : 0, glad: here ? 0.3 : 0 }); if (sing && Math.random() < dt * 14) D.B.puff(q.x + Math.sin(q.yaw) * 9, q.y + 1, q.z + Math.cos(q.yaw) * 9, { n: 2, r: 0.4, wide: 2, up: 2.4, secs: 2.4 });
  }
  // up through the roof
  function fly() { const g = W.g, T = G.T - rise, u = sm((T - 1.5) / RISE), go = sm((T - 1.3) / 1.6); PATH.getPointAt(cl(u), v0); PATH.getTangentAt(cl(u), v1); g.position.copy(v0); g.rotation.set(-Math.asin(cl(v1.y, -1, 1)) * go, Math.atan2(v1.x, v1.z), 0.25 * go * Math.sin(u * PI), 'YXZ'); g.updateMatrixWorld(true); }
  function up(dt, t) { fly(); const T = G.T - rise, go = sm((T - 1.3) / 1.6); v0.copy(W.g.position); LOOK.whalePose(W, dt, t, { swim: 0.4 + go, sing: T < 1.2 ? 1 : 0, wow: go });
    if (!out && T > 1.6 && Math.random() < dt * 40) D.B.puff(v0.x, v0.y, v0.z, { n: 3, r: 0.32, wide: 3.4, up: 2.5, secs: 2 }); if (!out && v0.y > ROOF - 4.6) { out = G.T; G.snd.play('splash'); G.snd.play('win'); G.sfx.cheer(); D.song.deep([[0, 0.3], [4, 0.3], [7, 0.3], [12, 1]], { vol: 0.7 }); splash(v0.x + v1.x * 7, v0.z + v1.z * 7, 1.1); } if (out && !back && G.T - out > 1.5 && v0.y < ROOF + 2.6) { back = G.T; G.snd.play('splash'); splash(v0.x + Math.sin(W.g.rotation.y) * 5, v0.z + Math.cos(W.g.rotation.y) * 5, 1.5); } }
  const splash = (x, z, k) => { if (D.film && D.film.splash) D.film.splash(x, z, k); else D.B.puff(x, ROOF, z, { n: 30, r: 0.4, wide: 5, up: 6 }); };
  // both hold the handles on his back
  function ridden() { const t = G.T - rise; fly(); for (const w of WHO) { const p = G.P[w]; deck(w, v0); if (t < 1.3) { if (!S['up' + w] && G.mine(w)) { S['up' + w] = true; G.pull(w, { x: v0.x, y: v0.y + 0.1, z: v0.z }, { speed: 7 }); } if (p.pull) { p.pull.x = v0.x; p.pull.y = v0.y + 0.1; p.pull.z = v0.z; continue; } } p.pull = null; p.pos.copy(v0); p.vel.set(0, 0, 0); p.yaw = W.g.rotation.y; p.ground = true; BACK.y = v0.y; p.on = BACK; p.held = true; p.jump = false; p.air = 0; G.pose(w, 'push'); if (G.mine(w) && (p.press.jump || p.press.power) && G.T - tuneT > 0.22) { tuneT = G.T; D.song.pipe(SCALE[[0, 2, 1, 3, 4, 2, 5, 3][tune++ % 8]], { secs: 0.4 }); D.B.puff(v0.x, v0.y + 2.2, v0.z, { n: 6, r: 0.18, up: 2 }); } } if (G.host && t > RISE + 1.7 && !S.done) { S.done = true; G.emit('done', {}); } }
  // the lens: from below against the light, he swims over it; then with a cut outside, low over the water: he leaps out of it, over the lens, and falls back
  function around(t, dt, cam, as) { const g = W.g.position, k = Math.max(1, 1.35 / as), T = G.T - rise, sky = !!out; if (cam0 !== (sky ? 2 : 1)) { cam0 = sky ? 2 : 1; look.set(g.x, g.y + (sky ? 1 : 3), g.z); } look.lerp(v1.set(g.x, Math.max(g.y + 2.4, sky ? ROOF + 1.6 : 0), g.z), 1 - Math.exp(-(sky ? 5 : 4) * dt));
    if (sky) { const u = sm((G.T - out) / 6); from.set(-21 + 5 * u, ROOF + 3.4 + 4 * u, 268 + 34 * u); } else from.set(-8.5 + 5 * sm(T / 5), 3.4 + 2 * sm(T / 5), 229 - 7 * sm(T / 5)); if (k > 1) from.sub(look).multiplyScalar(k).add(look); if (sky) from.y = Math.max(from.y, ROOF + 2.4); else from.y = Math.max(from.y, 2.2); cam.position.copy(from); cam.up.set(0, 1, 0); cam.lookAt(look); lens(cam, sky ? 48 : 56); if (D.film && D.film.air) D.film.air(sky, cam); if (G.S.wide) G.S.wide.at.copy(g); }

  return { b, ask: A, hoops, asks, puff, whale: W, rest: REST, get out() { return out; }, get rise() { return rise; },
    board() { if (D.step !== 2 || D.on) return; D.on = { t: G.T, off: false }; G.quiet = true; atBoat(); for (const w of WHO) { seat(w, v0); G.pose(w, 'sit'); G.pull(w, { x: v0.x, y: v0.y, z: v0.z }, { speed: 6 }); } G.snd.play('boing'); eye.set(b.x * 0.7, b.y * 0.7, b.z); },
    cards() { if (A.state !== 'ask') return false; const r = A.r, d = G.other(r), hint = window.FSQ ? window.FSQ.hints : (t) => t; G.card(r, 'gate', `${hint(A.q.before)}<u></u>${hint(A.q.after)}`, `READ IT TO ${NAMES[d].toUpperCase()}`); G.card(d, 'gate', `<div class="ways">${A.q.words.map((x, i) => `<span style="background:${named(A.q) ? CHIP : CSS[i]}${A.shut[i] ? ';opacity:.22' : ''}">${String(x.text).replace(/</g, '&lt;')}</span>`).join('')}</div>`, `LISTEN TO ${NAMES[r].toUpperCase()}: WHICH RING?`); return true; },
    update(dt) {
      const P = G.P, T = G.T; if (D.on && D.on.off) { sail(dt); if (G.host) voyage(); }
      if (D.on) { atBoat(); for (const w of WHO) { const p = P[w]; if (!D.on.off && p.pull) continue; seat(w, v0); p.pos.copy(v0); p.yaw = 0; if (!G.mine(w)) continue; const blow = p.press.jump || p.press.power; p.vel.set(p.want.x * STICK, 0, (blow ? 1 : cl(p.want.z, -1, 1)) * STICK); p.ground = true; p.on = null; p.held = true; p.jump = false; p.air = 0; } } if (D.step === 8) ridden();
      if (!G.host) return; if (D.step === 2 && !D.on && !S.board && WHO.every((w) => !P[w].out && P[w].pos.z > P5.dock[1] - 3.6 && Math.abs(P[w].pos.x) < 4.6 && P[w].pos.y > -0.5)) { S.board = true; G.emit('board', {}); } if (D.on && !D.on.off && T - D.on.t > 1.3 && !S.off) { S.off = true; G.emit('off', {}); }
      if (D.step === 7 && !S.up && !D.lost.at && T > D.nextAt - 1 && WHO.every((w) => !P[w].out && P[w].pos.z > P5.quay[1] - 5.4 && Math.abs(P[w].pos.x) < 5.6)) { S.up = true; G.emit('aboard', {}); } },
    draw(dt, t) {
      const T = G.T; if (!D.on) { b.y = P5.boat.y + 0.12 * Math.sin(t * 1.3); if (D.step > 3) { b.vx = 0; b.vy = 0; b.vz = 0; const e = 1 - Math.exp(-1.6 * dt); b.x += (11.5 - b.x) * e; b.z += (148.5 - b.z) * e; } }   /* (he waits beside the harbour, not before the lens) */ puff.g.position.set(b.x, b.y, b.z); puff.g.rotation.set(-0.02 * b.vy, 0.05 * b.vx, -0.035 * b.vx); LOOK.boatPose(puff, dt, t, { round: D.on ? b.round : 0.45 + 0.1 * Math.sin(t * 1.3), steer: b.steer, up: b.up && !!D.on, v: b.vz, wow: T - b.hit < 0.6 }); if (D.on && D.on.off && Math.random() < dt * 9) D.B.puff(b.x, b.y - 0.2, b.z - 2.4, { n: 2, r: 0.16, up: 1 });
      for (const h of hoops) { const u = h.hit === 1 ? (T - h.t) / 0.5 : 0; h.m.visible = u < 1 && D.step < 5 && D.step > 0; h.m.scale.setScalar(1 + 0.6 * u + 0.03 * Math.sin(t * 3 + h.z)); }
      asks.forEach((g, i) => { g.shut += ((A.shut[i] ? 1 : 0) - g.shut) * (1 - Math.exp(-7 * dt)); g.m.scale.setScalar(Math.max(0.01, 1 - 0.72 * g.shut) * (1 + (A.on === i && A.state === 'ask' ? 0.08 * Math.sin(t * 14) : 0))); g.m.visible = D.step < 5 && D.step > 1; }); whale(dt, t); } };
}
