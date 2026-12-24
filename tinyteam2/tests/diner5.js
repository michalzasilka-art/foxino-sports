// TINY TEAM 2 · the Bips in the SPACE DINER of Coder 1 (Coder 5; tests only, until the level calls them itself): his grey beans become Bips, six more sit at the counters
//   await (await import('/tinyteam2/tests/diner5.js')).dress(TT)
export async function dress(T, C = [0xff5a48, 0x47c46a, 0xff8f33, 0xff78b4, 0x8f6bff, 0x2f9bf0]) {
  const { G } = T, D = G.data, { PLACES: P } = await import('../levels/diner.js?v=22'), X = { lost: [], guests: [], crowd: [] };
  D.lost.list.forEach((q, i) => { const old = q.B.root, f = G.bips.figure({ size: 2.07, color: C[i % 5] }); f.root.position.copy(old.position); old.removeFromParent(); q.root.add(f.root); q.B = f; f.act(q.state === 'ask' ? 'show' : 'wait'); X.lost.push(f); });
  D.guests.forEach((u, i) => { for (const m of [...u.g.children]) m.removeFromParent(); const f = G.bips.figure({ size: 4.1, color: C[[2, 4, 1, 3][i % 4]] }); u.g.add(f.root); f.act('order'); X.guests.push(f); });
  X.crowd = P.stools.map((s, i) => G.bips.add({ ...s, y: (T.W.floor(s.x, 3, s.z, 0) || { y: 0 }).y, pin: true, life: ['eat', 'look'], color: C[(i + 1) % 6], size: 1.3 })); return X;
}
