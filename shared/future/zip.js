// FUTURE KIT · two halves of the ground that a zip closes behind the slider (Blender C, 23 Dec 2026). The pieces come out of a GLB of yours: nodes zip-start, zip-closed, zip-open, zip-bend-left, zip-half, zip-end … (4 or 8 m long, the light form = the same name with -far, for Low -low); in each piece the left half (+x) is a node whose name ends with -left or -hot, the right half one with -right or -cold. How such a set is built: blender/tf-c/planet2/HOTCOLD.md
//   const zip = makeZip(K, ['start', 'closed', 'closed', 'bend-left', 'closed', 'closed', 'end'], { x: 0, y: 0, z: 0, low });      K = makeKit(the scene of your GLB) (kit.js). The zip runs from z towards +z; 'bend-left' goes 4 m to +x, 'bend-right' 4 m to -x
//   scene.add(zip.root);
//   zip.set(p);                  the slider stands at p metres from the start: open in front of him, closed where he has been. Costs work only for the two or three pieces near him
//   zip.place(p) -> { x, y, z, turn }        for the slider: slider.position.set(x, y, z); slider.rotation.y = turn
//   zip.gap(z), zip.line(z)                  how far each side is away from the line, and where the line is (x), at a place z of the world
//   zip.hole(x, z) -> true                   here is nothing under the feet: the open part between the two halves
//   zip.first, zip.last, zip.length          the slider can go from first to last; at last everything is closed
//   lowForms(scene)              ONLY in Low, before makeKit: every piece moves one step down (near = the middle form, far = the light one). Gives the scene back
import { fit } from './future.js?v=1';

const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const ZIP = { open: 4, hem: 2, half: 8, before: 1.6, after: 6.4 };   // open: metres each side moves; hem: where the hem lies when it is closed; half: how far the ground goes; the sides part from p - before to p + after

export function lowForms(scene) { const name = (n, a, b) => n.traverse((q) => { if (q.name.startsWith(a)) q.name = b + q.name.slice(a.length); });
  for (const l of scene.children.filter((n) => /-low$/.test(n.name))) { const k = l.name.slice(0, -4), near = scene.children.find((n) => n.name === k), mid = scene.children.find((n) => n.name === k + '-far'); if (!near || !mid) continue; scene.remove(near); name(mid, k + '-far', k); name(l, k + '-low', k + '-far'); }
  return scene; }

export function makeZip(K, list, { x = 0, y = 0, z = 0, open = ZIP.open, ground, low = false } = {}) {
  const root = new K.root.constructor(), M = []; root.name = 'zip'; let a = 0, off = 0;
  for (const n of list) { const L = /bend|half/.test(n) ? 8 : 4, k = n === 'bend-left' ? 4 : n === 'bend-right' ? -4 : 0, m = { n, a, b: a + L, off, k, state: '', key: '', F: [], f: low ? 1 : 0 }; m.shut = K.add('zip-' + n, { x: x + off, y, z: z + a + L / 2 }); if (n === 'closed') m.wide = K.add('zip-open', { x: x + off, y, z: z + a + L / 2 }).show(false); M.push(m); a += L; off += k; }
  const len = a, E = list[list.length - 1] === 'end' ? len - 4 : len, A = list[0] === 'start' ? 4 : 0;
  const lineAt = (s) => { let r = 0; for (const m of M) { if (s <= m.a) break; r = m.off + m.k * sm(m.a, m.b, s); } return r; };
  let p = 0; const gapAt = (s) => Math.min(open * sm(p - ZIP.before, p + ZIP.after, s), open * sm(E, E - 8, s), open * sm(A, A + 8, s));
  // a piece whose points move: only sideways, the ground's far edge stays where it is
  const soft = (m, f) => { const g = K.scene.getObjectByName('zip-' + m.n + (f ? '-far' : '')).clone(true); g.position.set(0, 0, 0); fit(g, { one: true, colours: {}, ground }); g.position.set(x + m.off, y, z + (m.a + m.b) / 2); const S = []; m.F[f] = { g, S };
    g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert(), v = g.position.clone();
    g.traverse((q) => { if (!q.isMesh) return; q.geometry = q.geometry.clone(); q.geometry.computeBoundingSphere(); q.geometry.boundingSphere.radius += open + 1; const P = q.geometry.attributes.position, T = inv.clone().multiply(q.matrixWorld), sg = (() => { for (let o = q; o; o = o.parent) { if (/-(hot|left)$/.test(o.name)) return 1; if (/-(cold|right)$/.test(o.name)) return -1; } return 0; })(); if (!sg) return;
      const L = []; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(T); const s = v.z + (m.a + m.b) / 2, d = Math.abs(v.x + m.off - lineAt(s)); if (!(d > 3.5 && v.y > -0.05)) L.push(i, P.getX(i), s); } S.push({ P, L, sg }); });
    root.add(g); };
  const zip = { root, length: len, first: A + ZIP.before, last: E + ZIP.before, modules: M, get p() { return p; },
    line: (wz) => x + lineAt(wz - z), gap: (wz) => gapAt(wz - z), hole: (wx, wz) => wz > z && wz < z + len && Math.abs(wx - zip.line(wz)) < zip.gap(wz) - 0.05,
    place(s) { s = Math.min(E + ZIP.before, Math.max(0, s)); return { x: x + lineAt(s), y, z: z + s, turn: Math.atan2(lineAt(s + 0.3) - lineAt(s - 0.3), 0.6) }; },
    set(s) { p = Math.min(E + ZIP.before, Math.max(0, s));
      for (const m of M) { let lo = 9, hi = 0; for (let i = 0; i <= 8; i++) { const g = gapAt(m.a + (m.b - m.a) * i / 8); lo = Math.min(lo, g); hi = Math.max(hi, g); }
        const st = hi < 0.002 ? 'shut' : lo > open - 0.002 && m.wide ? 'wide' : 'soft', key = st === 'soft' ? lo.toFixed(3) + '|' + hi.toFixed(3) + '|' + gapAt((m.a + m.b) / 2).toFixed(3) : st;
        if (st !== m.state) { m.state = st; m.shut.show(st === 'shut'); if (m.wide) m.wide.show(st === 'wide'); m.key = ''; if (m.long) m.long(); }
        if (st === 'soft' && !m.F[m.f]) soft(m, m.f); m.F.forEach((q, f) => { q.g.visible = st === 'soft' && f === m.f; });
        if (st === 'soft' && key !== m.key) for (const { P, L, sg } of m.F[m.f].S) { for (let i = 0; i < L.length; i += 3) P.setX(L[i], L[i + 1] + sg * gapAt(L[i + 2])); P.needsUpdate = true; } m.key = key; }
      return zip; },
    // far(m) says which pieces are far away: a piece whose points move gets its light form there
    far(fn) { let c = false; if (!low) for (const m of M) { const f = fn(m) ? 1 : 0; if (f !== m.f) { m.f = f; m.key = ''; c = true; } } return c ? zip.set(p) : zip; } };
  return zip.set(zip.first);
}
