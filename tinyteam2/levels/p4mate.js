// TINY TEAM 2 · planet 4 ALONE: the friend on the other side of the floor (Coder 5, 24 Dec 2026). He comes along, climbs, jumps on the button the player has chosen, loads the cube he got, takes his seat and the second handle of the wheel.
// He never answers a question: which button, which cube, which rail is always said by the one who plays. Nothing waits for a change of faces.
//   build: D.mate = mate4(G, D, level)      update: D.mate.tick()
import { P1, V } from './railland.js?v=10';

// walks to places of the world above (w = 'b': the same place underneath) and jumps up to 1.2 m by itself. Also used by the test players
export function walker(G, D) {
  const S = { a: 1, b: -1 }, flat = (w, x, z) => { const f = D().F.flat(S[w], V(x, S[w] > 0 ? 0 : -0.7, z)); return { x: f.x, z: f.z }; };
  const go = (w, x, z, q = {}) => ({ near: 0.35, max: 9, ...q, to() {
    const p = G.P[w], t = typeof x === 'function' ? x() : flat(w, x, z), dx = t.x - p.pos.x, dz = t.z - p.pos.z, d = Math.hypot(dx, dz) || 1; let j = false;
    if (p.ground) { const f = G.W.floor(p.pos.x + dx / d * Math.min(d, 0.8), p.pos.y + 1.3, p.pos.z + dz / d * Math.min(d, 0.8), 0.05); if (d > 0.3 && !q.low && f && f.y > p.pos.y + 0.4) j = true; if (j && this.on) { j = false; this.on = false; } else this.on = j; } else { j = p.vel.y > 0; this.on = false; }
    this.hop = j; this.t = j ? 0.5 : 0.1; this.t0 = this.t0 ?? G.T; if (G.T - this.t0 > this.max) this.there = true; return t; } });
  // over the ledge: onto the step, then up
  const over = (w, r) => { const x = P1.pins[r.right], p = G.P[w].pos, on = p.y > 0.4 && Math.abs(p.z - r.z) < 0.9; return [...(on ? [] : [go(w, x, r.z - 1.8), go(w, x, r.z, { near: 0.2, max: 4 }), { wait: 0.15 }]), { to: () => flat(w, x, r.z + 3.1), near: 0.6, max: 2.5, hop: true, x: 0, z: 0 }, go(w, x, r.z + 5.4, { near: 0.5, max: 3 })]; };
  return { flat, go, over, grab: { grab: true, wait: 0.35 } };
}

export function mate4(G, D, L) {
  const { flat, go, over, grab } = walker(G, () => D); let who = null, free = true, n = 0, job = '', t0 = 0, since = 0;
  const stop = (m) => { G.bot(m, []); free = true; n++; }, set = (m, key, list) => { const k = ++n; free = false; if (key !== job) { job = key; since = G.T; } t0 = G.T; G.bot(m, [...list, { wait: 0.05, until() { if (k === n) free = true; return true; } }]); }, late = (key, s) => job === key && G.T - since > s, at = (m, q, d) => Math.hypot(G.P[m].pos.x - q.x, G.P[m].pos.z - q.z) < d;
  return { tick() {
    if (G.mode !== 'solo' || !G.playing || G.S.redo) return; const w = G.active, m = G.other(w), p = G.P[m], s = D.step; if (who !== w) { if (who) { G.bot(w, []); stop(m); } who = w; job = ''; }
    if (D.seat[m] || p.held || p.out) { if (!free) stop(m); return; } if (!free) { if (G.T - t0 > 16) stop(m); return; }
    const up = L.climbs(D, G, m); if (up && !(s < 2 && up.n === s)) { if (late('over' + up.n, 12)) { const f = flat(m, P1.pins[up.right], up.z + 5.4); G.put(m, { x: f.x, y: 0.1, z: f.z }); job = ''; return; } set(m, 'over' + up.n, over(m, up)); return; }
    if (s < 2) { const r = D.pinRows[s], c = r.w === m && r.call; if (c) { set(m, 'press' + r.n + c.i, [go(m, P1.pins[c.i], r.z - 1.9, { near: 0.5, max: 3 }), go(m, P1.pins[c.i], r.z, { near: 0.2, max: 3 }), { wait: 0.6 }]); return; } const q = flat(m, r.w === m ? -52 : -50, r.z - 3.2); if (!at(m, q, 1.2)) set(m, 'comes', [go(m, r.w === m ? -52 : -50, r.z - 3.2, { near: 0.6 })]); return; }
    if (s === 2 || s === 5) { const q = D.pads[m][s === 2 ? 0 : 1].position; set(m, 'pad', [go(m, () => q, 0, { near: 0.3 }), { wait: 0.8 }]); return; }
    if (s === 4) {
      const mine = D.cubes.find((c) => c.state === 'over' && c.of === m), hold = p.carry && D.cubes.find((c) => c.it === p.carry), f = D.flaps[w].far;
      if (mine && late('cube', 9)) { job = ''; G.emit('load', { w: m, id: mine.it.id }); return; }
      if (hold && hold.state === 'over') { const q = L.gate2(m); set(m, 'cube', [go(m, q.x, q.z, { near: 0.4 }), { wait: 0.6 }]); return; }
      if (mine) { set(m, 'cube', [go(m, () => ({ x: mine.it.pos.x, z: mine.it.pos.z + 0.9 }), 0, { near: 0.35, max: 5, low: 1 }), go(m, () => mine.it.pos, 0, { near: 0.8, max: 2, low: 1 }), grab]); return; }
      if (Math.hypot(p.pos.x - f.x, p.pos.z - f.z) > 3) set(m, 'waits', [go(m, () => ({ x: f.x, z: f.z + 1.9 }), 0, { near: 0.6 })]); return; }
    if (s === 7) { const A = D.arms, l = D.lever[m].mesh; if (A.state !== 'turn' || A.hold[m]) return; if (Math.hypot(p.pos.x - l.position.x, p.pos.z - l.position.z) < 2 || late('wheel', 7)) { if (G.T - (A.mateT || -9) > 1) { A.mateT = G.T; G.emit('grip', { w: m, on: true }); } return; } const y = l.rotation.y; set(m, 'wheel', [go(m, () => ({ x: l.position.x - Math.sin(y) * 0.8, z: l.position.z - Math.cos(y) * 0.8 }), 0, { near: 0.5, low: 1 })]); }
  },
  // he brakes before a bar of light that is shut when he would come through; without a bar he drives on calmly, and fast when there is nothing to answer
  speed(gate) { const b = D.step === 3 && D.bars.find((x) => !x.passed && x.s - D.tb.s > 0 && x.s - D.tb.s < 13); if (b) { const d = b.s - D.tb.s, phase = (t) => (((G.T + b.off + t) % 3.4) + 3.4) % 3.4 / 3.4, then = phase(d / Math.max(4, D.tr.v)); if (d < 5 && (phase(0) > 0.5 || then > 0.44)) return -1; if (then > 0.44) return 0; return 1; } return gate ? 0 : D.apart || D.gate.state === 'open' ? 1 : 0; } };
}
