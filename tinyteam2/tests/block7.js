// TINY TEAM 2 · planet 7: does a car stand between the lens and the moth? (Coder 4)  const K = await import('/tinyteam2/tests/block7.js?' + Date.now()); await K.run(H, leg)  -> seconds in which one is in the way, for each view
// in any other run: const w = K.watch(); after every step w.look(0.1); w.end()     (hit = it covers the two; near = it is very big in the picture)
export function watch() {
  const T = window.TT, V = new T.G.THREE.Vector3(), M = V.clone(), C = V.clone(), out = {}, worst = []; let all = 0;
  return { look(dt = 0.1) { const D = T.G.data, F = D.F, was = worst.length; if (F.mode !== 'fly' && F.mode !== 'land') return false; if (D.swarmAt || F.leg > 1) return false; all += dt; M.copy(D.moth.g.position); M.y += 1.4;
    for (const v of T.view()) { const cam = v.cam; V.copy(M).sub(cam.position); const len = V.length(); V.divideScalar(len); let hit = null, big = null;
      for (const c of [...D.ride.CARS[F.leg], ...D.ride.STREAM]) { if (!c.root.visible) continue; C.copy(c.root.position).sub(cam.position); const z = C.dot(V); if (z < -1 || z > len - 1) continue; const off = Math.sqrt(Math.max(0, C.lengthSq() - z * z)), r = c.r || 1.6; if (off < r + 1.7 * Math.max(0, z) / len) hit = c; else if (off < r * 1.3 + 0.36 * z) big = c; }
      const q = out[v.who] = out[v.who] || { hit: 0, near: 0 }, c = hit || big; if (hit) q.hit += dt; else if (big) q.near += dt; if (c) worst.push(`${hit ? 'HIT' : 'near'} ${F.mode} ${F.leg} ${v.who} s=${F.s.toFixed(0)} x=${F.x.toFixed(1)} v=${F.v.toFixed(0)} ${c.kind} d=${(c.d ?? 0).toFixed(1)} cx=${(c.px ?? c.x).toFixed(1)} cy=${(c.py ?? c.y).toFixed(1)}/${F.y.toFixed(1)}`); }
    return worst.length > was; },
  end() { for (const k in out) for (const n in out[k]) out[k][n] = +out[k][n].toFixed(1); return { all: +all.toFixed(1), as: +T.view()[0].cam.aspect.toFixed(2), out, worst: worst.slice(0, 24), err: T.S.err }; } };
}
export async function run(H, leg = 1, o = {}) { const T = window.TT; await H.open(o); H.jump(leg); const D = T.G.data, F = D.F, w = watch(); while (F.leg === leg && T.S.phase === 'play' && F.mode !== 'fly') { H.B.think(); T.step(0.1); } while (F.leg === leg && F.mode !== 'rest' && T.S.phase === 'play') { H.B.think(); T.step(0.1); w.look(0.1); } return JSON.stringify(w.end()); }
