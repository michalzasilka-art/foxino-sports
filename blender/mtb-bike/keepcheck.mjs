// keepcheck.mjs A.glb B.glb - byte-level proof that keepswap.mjs kept the rider: everything outside the bike is compared as stored
// (accessor + bufferView settings and the exact bytes each view owns, compressed or not; sparse index/value views included).
// Checks: every clip (name, channels, sampler interpolation, input/output data); the body meshes (attributes, indices, morph targets,
// target names, weights, material); skins (joints, inverse bind matrices); every named node's TRS and the body mesh nodes' TRS;
// the body's pictures. Prints a JSON report; "ok": true when nothing differs.
import crypto from 'crypto';
import { readGLB } from './glbio.mjs';

const [A, B] = process.argv.slice(2);
const a = readGLB(A), b = readGLB(B);
const own = (g, vi) => { const v = g.json.bufferViews[vi], e = v.extensions && v.extensions.EXT_meshopt_compression; const o = e ? e.byteOffset || 0 : v.byteOffset || 0, l = e ? e.byteLength : v.byteLength; return g.bin.subarray(o, o + l); };
const h = (u8) => crypto.createHash('sha1').update(u8).digest('hex');
const viewKey = (g, vi) => { const v = JSON.parse(JSON.stringify(g.json.bufferViews[vi])); delete v.buffer; delete v.byteOffset; const e = v.extensions && v.extensions.EXT_meshopt_compression; if (e) { delete e.buffer; delete e.byteOffset; } return JSON.stringify(v) + h(own(g, vi)); };
const accKey = (g, i) => { if (i == null || !g.json.accessors[i]) return "<none>"; const x = JSON.parse(JSON.stringify(g.json.accessors[i])); const parts = [];
  if (x.bufferView != null) { parts.push(viewKey(g, x.bufferView)); delete x.bufferView; }
  if (x.sparse) { parts.push(viewKey(g, x.sparse.indices.bufferView), viewKey(g, x.sparse.values.bufferView)); delete x.sparse.indices.bufferView; delete x.sparse.values.bufferView; }
  return JSON.stringify(x) + parts.join('|'); };
const rep = { clips: 0, clipDiff: [], bodyMeshes: 0, bodyDiff: [], skins: 0, skinDiff: [], nodes: 0, nodeDiff: [], morphs: [], sparseTargets: 0 };
const name = (g, ni) => g.json.nodes[ni].name || `#unnamed(${ni})`;
// clips
const animsB = new Map((b.json.animations || []).map((x) => [x.name, x]));
for (const x of a.json.animations || []) {
  rep.clips++; const y = animsB.get(x.name); if (!y) { rep.clipDiff.push('missing ' + x.name); continue; }
  const sig = (g, an) => an.channels.map((c) => { const s = an.samplers[c.sampler]; return [name(g, c.target.node), c.target.path, s.interpolation || 'LINEAR', accKey(g, s.input), accKey(g, s.output)].join('~'); }).join('\n');
  if (sig(a, x) !== sig(b, y)) rep.clipDiff.push(x.name);
}
for (const k of animsB.keys()) if (!(a.json.animations || []).some((x) => x.name === k)) rep.clipDiff.push('extra ' + k);
// meshes outside the bike
const parentOf = (g) => { const m = new Map(); g.json.nodes.forEach((n, i) => (n.children || []).forEach((c) => m.set(c, i))); return m; };
const bodyMeshNodes = (g) => { const P = parentOf(g), out = []; g.json.nodes.forEach((n, i) => { if (n.mesh == null) return; let bike = false; for (let q = i; q != null; q = P.get(q)) if (g.json.nodes[q].name === 'mtb_bike') bike = true; if (!bike) out.push(i); }); return out; };
const ba = bodyMeshNodes(a), bb = bodyMeshNodes(b);
if (ba.length !== bb.length) rep.bodyDiff.push(`body mesh nodes ${ba.length} vs ${bb.length}`);
const P_a = parentOf(a), P_b = parentOf(b);
const matKey = (g, mi) => { const m = JSON.parse(JSON.stringify(g.json.materials[mi])); const imgs = []; const w = (o) => { if (!o || typeof o !== 'object') return; for (const [k, v] of Object.entries(o)) { if (/Texture$/.test(k) && v && typeof v.index === 'number') { const t = g.json.textures[v.index]; imgs.push(JSON.stringify(g.json.samplers[t.sampler] || {}) + h(own(g, g.json.images[t.source].bufferView))); delete v.index; } w(v); } }; w(m); return JSON.stringify(m) + imgs.join('|'); };
ba.forEach((ni, k) => {
  const nj = bb[k]; if (nj == null) return; rep.bodyMeshes++;
  const na = a.json.nodes[ni], nb = b.json.nodes[nj], ma = a.json.meshes[na.mesh], mb = b.json.meshes[nb.mesh];
  if (name(a, P_a.get(ni)) !== name(b, P_b.get(nj))) rep.bodyDiff.push('parent of body mesh ' + k);
  for (const f of ['translation', 'rotation', 'scale', 'matrix', 'weights']) if (JSON.stringify(na[f]) !== JSON.stringify(nb[f])) rep.bodyDiff.push(`mesh node ${k} ${f}`);
  if (JSON.stringify(ma.extras) !== JSON.stringify(mb.extras) || JSON.stringify(ma.weights) !== JSON.stringify(mb.weights)) rep.bodyDiff.push(`mesh ${k} extras/weights`);
  ma.primitives.forEach((p, pi) => { const q = mb.primitives[pi]; if (!q) { rep.bodyDiff.push(`mesh ${k} prim ${pi} missing`); return; }
    for (const [at, ai] of Object.entries(p.attributes)) if (q.attributes[at] == null || accKey(a, ai) !== accKey(b, q.attributes[at])) rep.bodyDiff.push(`mesh ${k} ${at}`);
    if (Object.keys(p.attributes).length !== Object.keys(q.attributes).length) rep.bodyDiff.push(`mesh ${k} attribute set`);
    if ((p.indices != null) && accKey(a, p.indices) !== accKey(b, q.indices)) rep.bodyDiff.push(`mesh ${k} indices`);
    if ((p.mode || 4) !== (q.mode || 4)) rep.bodyDiff.push(`mesh ${k} mode`);
    if (p.material != null && matKey(a, p.material) !== matKey(b, q.material)) rep.bodyDiff.push(`mesh ${k} material`);
    const ta = p.targets || [], tb = q.targets || []; if (ta.length !== tb.length) rep.bodyDiff.push(`mesh ${k} target count ${ta.length} vs ${tb.length}`);
    ta.forEach((t, ti) => { for (const [at, ai] of Object.entries(t)) { if (a.json.accessors[ai].sparse) rep.sparseTargets++; if (!tb[ti] || accKey(a, ai) !== accKey(b, tb[ti][at])) rep.bodyDiff.push(`mesh ${k} target ${ti} ${at}`); } });
    if (ta.length) rep.morphs.push({ names: (ma.extras || {}).targetNames, namesB: (mb.extras || {}).targetNames, sparseInB: tb.every((t) => Object.values(t).every((ai) => !!b.json.accessors[ai].sparse)) });
  });
});
// skins
(a.json.skins || []).forEach((s, i) => { rep.skins++; const t = (b.json.skins || [])[i]; if (!t) { rep.skinDiff.push('missing skin ' + i); return; }
  if (JSON.stringify(s.joints.map((j) => name(a, j))) !== JSON.stringify(t.joints.map((j) => name(b, j)))) rep.skinDiff.push('joints ' + i);
  if (s.inverseBindMatrices != null && accKey(a, s.inverseBindMatrices) !== accKey(b, t.inverseBindMatrices)) rep.skinDiff.push('ibm ' + i);
  if ((s.skeleton != null ? name(a, s.skeleton) : null) !== (t.skeleton != null ? name(b, t.skeleton) : null)) rep.skinDiff.push('skeleton ' + i); });
// named nodes
const nbBy = new Map(b.json.nodes.filter((n) => n.name).map((n, i) => [n.name, n]));
const pnB = new Map(); b.json.nodes.forEach((n, i) => { if (n.name) pnB.set(n.name, i); });
a.json.nodes.forEach((n, i) => { if (!n.name) return; rep.nodes++; const m = nbBy.get(n.name); if (!m) { rep.nodeDiff.push('missing ' + n.name); return; }
  for (const f of ['translation', 'rotation', 'scale', 'matrix']) if (JSON.stringify(n[f]) !== JSON.stringify(m[f])) rep.nodeDiff.push(`${n.name} ${f}`);
  const pa = P_a.get(i), pb = P_b.get(pnB.get(n.name)); if ((pa != null ? name(a, pa) : null) !== (pb != null ? name(b, pb) : null)) rep.nodeDiff.push(`${n.name} parent`); });
for (const k of nbBy.keys()) if (!a.json.nodes.some((n) => n.name === k)) rep.nodeDiff.push('extra ' + k);
rep.ok = !rep.clipDiff.length && !rep.bodyDiff.length && !rep.skinDiff.length && !rep.nodeDiff.length;
console.log(JSON.stringify(rep, null, 1));
