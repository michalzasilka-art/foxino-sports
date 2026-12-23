// TINY TEAM · the same scenes of a level as strips of pictures, 0.05 s apart: before and after a change of the moves (Coder 5; tests, hand clock)
//   ?split=1&level=l1&fast=1&hold=1    ->    const S = await import('/tinyteam2/tests/strips.js?' + Date.now()); await S.strips(TT, 'l1', 'after')      saves after-l1-run.jpg ... through the test server; gives the numbers of every strip
//   before: the old figs.js comes from another worktree (/__over?m=figs%5C.js&w=tn2 on the model check server)
import { film, put, ready, line } from './moves.js';
export async function strips(T, id, pre, only) {
  await ready(); const G = T.G, P = T.P, D = G.data, R = {}, f = (o) => film(T, { w: 150, h: 200, cols: 16, fov: 24, dt: 0.05, high: 0.4, room: 2, ...o, name: `${pre}-${id}-${o.name}` }), mid = () => P.a.pos.clone().lerp(P.b.pos, 0.5), pair = { who: 'a', pair: 1, at: mid, w: 300, h: 200, cols: 8, dist: 9, room: 2.6, up: 0.75, high: 0.9 }, wait = (s) => { for (let i = 0; i < s * 60; i++) T.tick(1 / 60); }, off = () => { G.bot('a', []); G.bot('b', []); wait(0.3); };
  const run = async (n, o) => { if (only && !only.includes(n)) return; const r = await f({ ...o, name: n }); R[n] = { a: line(r.a), b: line(r.b), err: r.err }; }; wait(0.8);
  const a0 = P.a.pos.clone(), b0 = P.b.pos.clone(), home = () => { off(); put(T, { a: [a0.x, a0.z, P.a.yaw, a0.y], b: [b0.x, b0.z, P.b.yaw, b0.y] }, 0.6); };
  if (id === 'l1') {
    await run('run', { secs: 2.35, fix: 1, ang: 90, bots: { a: [{ x: a0.x, z: a0.z + 3.2, near: 0.2 }, { x: a0.x, z: a0.z, near: 0.2 }], b: [{ x: b0.x, z: b0.z + 3.2, near: 0.2 }, { x: b0.x, z: b0.z, near: 0.2 }] } }); home();
    await run('jump', { secs: 1.15, fix: 1, ang: 90, bots: { a: [{ jump: 1, wait: 1.5 }], b: [{ x: b0.x, z: b0.z + 1, near: 0.4 }, { x: b0.x, z: b0.z + 4, hop: 1, max: 2 }] } }); home();
    await run('spring', { secs: 1.15, ang: 60, bots: { b: [{ power: 1, wait: 1.5 }], a: [{ wait: 1.5 }] } }); home(); await run('rope', { secs: 1.15, ang: 60, bots: { a: [{ power: 1, wait: 1.5 }], b: [{ wait: 1.5 }] } }); home();
    const it = G.items.filter((i) => i.weight === 1 && !i.held && i.mesh.visible && i.pos.y < 0.7).sort((x, y) => x.pos.distanceTo(a0) - y.pos.distanceTo(a0))[0]; if (it) { const u = a0.clone().sub(it.pos).setY(0).normalize(), q = it.pos; put(T, { a: [q.x + u.x * 1.5, q.z + u.z * 1.5, Math.atan2(-u.x, -u.z), q.y], b: [b0.x, b0.z, 0, b0.y] }, 0.4); await run('grab', { who: 'a', secs: 3.15, ang: 60, bots: { a: [{ x: q.x + u.x * 0.8, z: q.z + u.z * 0.8, near: 0.2 }, { grab: 1, wait: 0.6 }, { x: q.x + u.x * 2.6, z: q.z + u.z * 2.6, near: 0.3 }, { wait: 0.3 }, { grab: 1, wait: 0.8 }] } }); home(); }
    const h = G.items.find((i) => i.weight > 1 && i.mesh.visible); if (h) { const q = h.pos.clone(), r = h.r + 0.45; put(T, { a: [q.x, q.z - r, 0, q.y], b: [q.x, q.z + r, 3.14, q.y] }, 0.6); await run('heavy', { ...pair, ang: 90, secs: 3.15, bots: { a: [{ grab: 1, wait: 9 }], b: [{ wait: 1.2 }, { grab: 1, wait: 0.4 }] } }); await run('heavywalk', { ...pair, ang: 90, secs: 1.55, bots: { a: [{ x: q.x + 2.4, z: q.z - r, near: 0.3 }], b: [{ x: q.x + 2.4, z: q.z + r, near: 0.3 }] } }); G.bot('a', [{ grab: 1, wait: 0.3 }]); wait(0.6); home(); }
    await run('wait', { secs: 9.5, dt: 0.3, ang: 20 });
  }
  if (id === 'l2') {
    put(T, { a: [2.2, -1.6, 0], b: [-2.2, -4.2, 0] }, 0.4); await run('power', { secs: 1.55, ang: 60, bots: { a: [{ power: 'hold', wait: 3 }], b: [{ power: 'hold', wait: 3 }] } }); off();
    put(T, { a: [2.2, 0.2, 0], b: [-2.2, -4.2, 0] }, 0.3); await run('fall', { who: 'a', secs: 3.15, fix: 1, ang: 90, dist: 6, room: 3, bots: { a: [{ x: 2.2, z: 4, near: 0.2 }] } }); off();
    G.put('a', { x: 1.2, y: 7.0, z: 49.2 }, 0); G.put('b', { x: -1.2, y: 7.0, z: 49.2 }, 0); await run('slide', { secs: 2.35, dt: 0.1, ang: 70, high: 0.6, dist: 6, room: 1.4 });
  }
  if (id === 'l3') {
    await run('talk', { ...pair, ang: 0, secs: 7.75, dt: 0.25 });
    G.pose('a', 'hold'); D.torch = true; await run('torch', { who: 'a', secs: 0.75, ang: 50, high: 0.3 }); G.pose('b', 'hold'); D.held = 0; await run('magnet', { who: 'b', secs: 0.75, ang: 50, high: 0.3 }); D.held = -1; G.pose('b', '');
    await run('walk', { secs: 1.55, ang: 60, high: 0.3, bots: { a: [{ x: a0.x, z: a0.z + 4 }], b: [{ x: b0.x, z: b0.z + 4 }] } }); G.pose('a', ''); D.torch = false; home();
    const i = T.FIG; for (const w of ['a', 'b']) i[w].act('right'); await run('right', { secs: 1.55, ang: 20 }); i.a.act('bump'); i.b.act('palm'); await run('wrong', { secs: 1.95, ang: 20 });   // (what a wrong door plays: the one with the words runs into it, the one with the sentence slaps his forehead)
   
  }
  if (id === 'l7') {
    await run('wait', { secs: 9, dt: 0.6, ang: 60, high: 0.6, dist: 6, cols: 8, w: 260, h: 260, room: 3 });
    const L = D.plane[0].position.toArray(); put(T, { a: [1.4, L[2] - 3, 0, L[1] + 0.2], b: [-1.4, L[2] - 3, 0, L[1] + 0.2] }, 0.3); G.emit('board', { leg: 0, t: G.T }); await run('board', { secs: 1.95, dt: 0.05, ang: 70, high: 0.6, dist: 7, cols: 14, w: 170, h: 170, room: 2.2 }); wait(5); await run('fly', { secs: 7, dt: 0.5, ang: 60, high: 0.9, dist: 7, cols: 8, w: 260, h: 230, fov: 20, room: 2.2 });
  }
  return R;
}
