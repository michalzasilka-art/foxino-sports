// TINY TEAM 2 · a bot that plays SKY RAIL CITY for both (tests; split screen or two devices with the hand clock). Coder 5, 24 Dec 2026. Built like bot-p2.js of Coder 4
//   const B = (await import('/tinyteam2/tests/bot-p4.js')).makeBot({ a: TT, b: TT }, { wrong: 0.2, slow: 2 });      on two devices: { a: TWO.a(), b: TWO.b() }
//   B.step(seconds)  or  await B.run(seconds, TWO.step)      B.log = what happened      wrong = how often a wrong pin, flower, cube or rail · slow = seconds a child thinks before every new job · bars: 1 = {b} also drives into a bar of light now and then
// On the ride the bot moves the sticks themselves (IN.read), so on two devices they go over the net like real ones
import { P1, P2, P3 } from '../levels/railland.js?v=10';
export function makeBot(PAGES, o = {}) {
  const A = PAGES.a, G = A.G, D = (w = 'a') => PAGES[w].G.data, log = [], job = { a: null, b: null }, free = { a: 0, b: 0 }, hand = { a: null, b: null }, S = { a: 1, b: -1 }, me = (w) => PAGES[w].P[w], at = (w) => me(w).pos, idle = (w) => !PAGES[w].busyBot(w), say = (t) => log.push(`${G.T.toFixed(1)} ${t}`), wrong = () => Math.random() < (o.wrong || 0), OTH = { a: 'b', b: 'a' };
  for (const w of ['a', 'b']) {
    const t = PAGES[w]; if (!t.busyBot) { const left = {}, b0 = t.G.bot; t.G.bot = (x, l) => { left[x] = l.length; b0(x, l.map((q, i) => ({ ...q, until: () => { if (q.until && !q.until()) return false; left[x] = l.length - i - 1; return true; } }))); }; t.busyBot = (x) => left[x] > 0; }
    if (!t.handBot) { t.handBot = {}; const r = t.IN.read; t.IN.read = (...a) => { r(...a); for (const x of ['a', 'b']) if (t.handBot[x]) { t.IN[x].x = t.handBot[x].x; t.IN[x].y = t.handBot[x].y; } }; } t.handBot[w] = null; t.G.bot(w, []); }
  const stick = (w, x, y) => { hand[w] = PAGES[w].handBot[w] = x || y ? { x, y } : null; };
  const set = (w, l, n, quick) => { if (o.slow && !quick) l = [{ wait: o.slow * (0.5 + Math.random()) }, ...l]; PAGES[w].G.bot(w, l); if (job[w] !== n) say(`${w}: ${n}`); job[w] = n; free[w] = G.T; };
  const flat = (w, x, z) => ({ x: w === 'a' ? x : 200 - x, z });
  // walk to a place, places of the world above; jumps up to 1.2 m by itself
  const go = (w, x, z, q = {}) => ({ near: 0.35, max: 14, ...q, to() {
    const p = me(w), W = PAGES[w].G.W, t = typeof x === 'function' ? x() : flat(w, x, z), dx = t.x - p.pos.x, dz = t.z - p.pos.z, d = Math.hypot(dx, dz) || 1; this.t0 = this.t0 ?? G.T; let j = false;
    if (p.ground) { const f = W.floor(p.pos.x + dx / d * Math.min(d, 0.8), p.pos.y + 1.3, p.pos.z + dz / d * Math.min(d, 0.8), 0.05); if (d > 0.3 && !q.low && f && f.y > p.pos.y + 0.4) j = true; if (j && this.on) { j = false; this.on = false; } else this.on = j; } else { j = p.vel.y > 0; this.on = false; }
    this.hop = j; this.t = j ? 0.5 : 0.1; if (G.T - this.t0 > this.max && !this.there) { this.there = true; PAGES[w].S.botLate = (PAGES[w].S.botLate || 0) + 1; log.push(`${G.T.toFixed(0)} LATE ${w} ${job[w]} at ${p.pos.toArray().map((v) => v.toFixed(1)).join()} to ${t.x.toFixed(1)},${t.z.toFixed(1)}`); } return t; } });
  const grab = { grab: true, wait: 0.35 };
  let pick = {}, seen = -9; const once = (k, f) => (pick[k] === undefined ? (pick[k] = f()) : pick[k]);
  function think() {
    const d = D(), T = G.T; if (!G.playing) { stick('a', 0, 0); stick('b', 0, 0); return; }
    for (const w of ['a', 'b']) if (d.seat[w] && !idle(w)) PAGES[w].G.bot(w, []);   // (he sits: what is left of the way is done)
    const step = d.step; if (step < 2 || step === 4 || step === 9) { stick('a', 0, 0); stick('b', 0, 0); }
    // the pins
    if (step < 2) { const r = d.pinRows[step], w = r.w, u = r.o, x = P1.pins; if (r.q && idle(w) && (!step || at(w).z > P1.rowA + 4.4)) { const n = wrong() ? [0, 1, 2].filter((i) => i !== r.right && !r.shut.includes(i))[0] ?? r.right : r.right; set(w, [go(w, x[n], r.z - 1.9), go(w, x[n], r.z, { near: 0.2, max: 3 }), { wait: 0.6 }], 'pins ' + step); }
      if (step === 1 && idle(u) && at(u).z < P1.rowA && Math.hypot(at(u).x - flat(u, -50).x, at(u).z - P1.rowA + 3) > 1) set(u, [go(u, -50, P1.rowA - 3)], 'comes', 1); if (step === 1) over('b', 0); return; }
    if (step === 2) { over('b', 0); over('a', 1); for (const w of ['a', 'b']) if (idle(w) && !d.seat[w] && at(w).z > (w === 'a' ? P1.rowB : P1.rowA) + 4.4) { const p = d.pads[w][0].position; set(w, [go(w, () => p, 0, { near: 0.3 }), { wait: 0.8 }], 'gets on'); } return; }
    if (step === 5) { for (const w of ['a', 'b']) if (idle(w) && !d.seat[w]) { const p = d.pads[w][1].position; set(w, [go(w, () => p, 0, { near: 0.3 }), { wait: 0.8 }], 'gets on again'); } return; }
    // the rides
    if (step === 3 || step === 6) {
      const c = d.ch.find((x) => x.state === 'ask'), sd = D('b'), sb = sd.tb.s, b = sd.bars.find((x) => !x.passed && x.s - sb > 0 && x.s - sb < 13); let y = 1;
      if (b && step === 3) { const u = ((PAGES.b.G.T + b.off) % 3.4) / 3.4, need = (b.s - sb) / Math.max(4, sd.tr.v), then = (((PAGES.b.G.T + b.off + need) % 3.4) + 3.4) % 3.4 / 3.4; if (!(o.bars && b.i === 0 && !b.hits) && then > 0.44) y = b.s - sb < 5 ? -1 : 0; if (b.s - sb < 5 && u > 0.5) y = o.bars && !b.hits ? 1 : -1; } stick('b', 0, y);
      if (c) { const k = c.id + c.tries; if (pick.t !== k) { pick.t = k; seen = T; pick.i = wrong() && !c.tries ? 1 - c.right : c.right; say(`a: flower ${pick.i} of ${c.id}`); } const h = D('a').gecko.N.Head, f = c.F, ang = (p) => { let e = Math.atan2(p.x - h.position.x, p.z - h.position.z) - Math.atan2(2 * (h.quaternion.y * h.quaternion.w), 1 - 2 * h.quaternion.y ** 2); while (e > Math.PI) e -= 2 * Math.PI; while (e < -Math.PI) e += 2 * Math.PI; return e; }; if (T - seen > (o.slow || 0.4)) stick('a', ang(f[pick.i].at) > ang(f[1 - pick.i].at) ? -1 : 1, 0); else stick('a', 0, 0); }
      else { const h = D('a').gecko.N.Head; let s = 0, bd = 16; for (const q of d.buds.list) { if (q.lit) continue; const v = q.p.clone().sub(h.position), l = v.length(), fw = v.clone().applyQuaternion(h.quaternion.clone().invert()); if (l < bd && fw.z > -1) { bd = l; s = fw.x > 0 ? -1 : 1; } } stick('a', s, 0); } return; }
    // the cubes
    if (step === 4) { for (const w of ['a', 'b']) { if (!idle(w) || d.seat[w]) continue; const u = OTH[w], p = me(w), L = D(w), O = L.ord[u], mine = L.cubes.find((c) => c.state === 'over' && c.of === w), hold = p.carry && L.cubes.find((c) => c.it === p.carry);
        if (hold) { if (hold.state === 'over') { const q = G.level.gate2(w); set(w, [go(w, q.x, q.z, { near: 0.4 }), { wait: 0.8 }], 'loads', 1); } else { const f = P2.flap[w]; set(w, [go(w, f[0], f[1] + 1.2, { near: 0.5 }), { wait: 1 }], 'to the flap', 1); } continue; }
        if (mine) { set(w, [go(w, () => ({ x: mine.it.pos.x, z: mine.it.pos.z + 0.9 }), 0, { near: 0.35, max: 6, low: 1 }), go(w, () => mine.it.pos, 0, { near: 0.8, max: 2, low: 1 }), grab], 'takes his cube', 1); continue; }
        if (O.i > 1 || O.busy || !O.q[O.i]) continue; const wr = wrong(), c = L.cubes.find((x) => x.w === w && x.state === 'home' && x.item && x.ok !== wr); if (c) set(w, [go(w, () => ({ x: c.it.pos.x, z: c.it.pos.z - 1.1 }), 0, { low: 1 }), go(w, () => c.it.pos, 0, { near: 0.85, max: 2, low: 1 }), grab], 'cube ' + c.word); } return; }
    // the wheel
    if (step === 7) { const X = d.arms; if (X.state !== 'turn' || !X.q) return; for (const w of ['a', 'b']) if (!X.hold[w] && idle(w)) { const m = D(w).lever[w].mesh, r = m.rotation.y; set(w, [go(w, () => ({ x: m.position.x - Math.sin(r) * 0.8, z: m.position.z - Math.cos(r) * 0.8 }), 0, { near: 0.35, low: 1 }), grab, { wait: 0.4 }], 'to the wheel'); }
      if (X.hold.a && X.hold.b) { const k = 'e' + X.tries, i = once(k, () => (wrong() && !X.tries ? [0, 1, 2].find((q) => q !== X.right && !X.shut[q]) : X.right)), to = P3.exits[i] * Math.PI / 180, e = to - X.a, y = Math.abs(e) < 0.11 ? 0 : Math.sign(e); stick('a', 0, y); stick('b', 0, y); } return; }
    if (step === 8) { const bad = wrong() && !pick.run; if (d.seat.a && d.seat.a.k >= 1) pick.run = pick.run || (bad ? 'bad' : 'good'); stick('a', 0, pick.run === 'bad' && !d.runBack && !pick.was ? 0 : 1); if (d.runBack) pick.was = 1; stick('b', 0, 1); }
  }
  // over the ledge: onto the step the partner made, then up
  function over(w, n) { const d = D(w), r = d.pinRows[n], z = r.z, p = at(w), x = P1.pins[r.right]; if (!idle(w) || !r.done || p.z > z + 4) return; const n0 = [go(w, x, z - 1.8), go(w, x, z, { near: 0.2, max: 4 }), { wait: 0.15 }, { to: () => flat(w, x, z + 3.1), near: 0.6, max: 2.5, hop: true, x: 0, z: 0 }, go(w, x, z + 5.4, { near: 0.5, max: 3 })]; set(w, n0, 'over the ledge ' + n, 1); }
  const B = { log, job, think, step(s, tick) { const n = Math.max(1, Math.round(s * 60)); for (let i = 0; i < n; i++) { if (i % 3 === 0) think(); if (tick) tick(1 / 60); else A.tick(1 / 60); } }, async run(secs, step) { for (let t = 0; t < secs && A.S.phase === 'play'; t += 0.05) { think(); await step(0.05); } return B.whole(); }, whole: () => ({ T: +G.T.toFixed(1), step: D().step, points: A.S.points, left: Math.round(A.S.left), late: A.S.botLate || 0, phase: A.S.phase, err: A.S.err, log: log.slice(-12) }) };
  return B;
}
