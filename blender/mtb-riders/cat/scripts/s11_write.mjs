// s11_write.mjs <hare_dec.glb> <cat_rig.json> <cat_mesh.json> <anim.json> <color.jpg> <normal.jpg|-> <out.glb> [gltfpack cli.js]
// Builds cat-ride.glb from hare-ride.glb as the template: same node tree, names, bike, clip names / timing / channel layout;
// the body mesh, skin (IBMs), joint rest TRS, the 18 bone channels of every clip, the pictures and mtb_bike's TRS are the cat's.
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { decodeGLB, writeDoc, addAccessor, pruneAccessors, pruneTextures, collapseMeshNodes, readGLB, writeGLB } from '../../../mtb-bike/glbio.mjs';
const [HARE, RIG, MESH, ANIM, COL, NRM, OUT, GPx] = process.argv.slice(2);
const GP = GPx || path.join(process.env.LOCALAPPDATA || '', 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js');
const doc = await decodeGLB(HARE); collapseMeshNodes(doc);
const J = doc.json, rig = JSON.parse(fs.readFileSync(RIG)), M = JSON.parse(fs.readFileSync(MESH)), A = JSON.parse(fs.readFileSync(ANIM));
const byName = new Map(J.nodes.map((n, i) => [n.name, i]));
// --- body mesh
const bodyNode = J.nodes.find((n) => n.skin != null), mesh = J.meshes[bodyNode.mesh];
const f32 = (a) => Float32Array.from(a.flat());
const prim = {
  attributes: {
    POSITION: addAccessor(doc, f32(M.pos), 'VEC3', 5126), NORMAL: addAccessor(doc, f32(M.nor), 'VEC3', 5126),
    TEXCOORD_0: addAccessor(doc, f32(M.uv), 'VEC2', 5126), JOINTS_0: addAccessor(doc, Uint8Array.from(M.joints.flat()), 'VEC4', 5121),
    WEIGHTS_0: addAccessor(doc, f32(M.weights), 'VEC4', 5126),
  },
  indices: addAccessor(doc, Uint16Array.from(M.idx), 'SCALAR', 5123), material: 0,
};
mesh.primitives = [prim]; delete mesh.name;
// --- material + pictures
const imgs = [fs.readFileSync(COL)]; J.images = [{ name: 'cat_color', mimeType: 'image/jpeg' }];
J.textures = [{ sampler: 0, source: 0 }];
const mat = { name: 'cat_body', pbrMetallicRoughness: { baseColorTexture: { index: 0 }, metallicFactor: 0, roughnessFactor: 0.85 } };
if (NRM && NRM !== '-') { imgs.push(fs.readFileSync(NRM)); J.images.push({ name: 'cat_normal', mimeType: 'image/jpeg' }); J.textures.push({ sampler: 0, source: 1 }); mat.normalTexture = { index: 1 }; }
J.materials[0] = mat; doc.images = imgs.map((b) => new Uint8Array(b.buffer, b.byteOffset, b.byteLength));
J.samplers = [{ magFilter: 9729, minFilter: 9987 }];
// --- skin + joint rest TRS
const sk = J.skins[0], P = 'mixamorig:';
const ibm = new Float32Array(sk.joints.length * 16);
sk.joints.forEach((ni, k) => {
  const j = J.nodes[ni].name.slice(P.length), W = rig.world_rest[j]; // row-major 4x4
  const inv = invert(W); for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) ibm[k * 16 + c * 4 + r] = inv[r][c];
  const L = rig.local_rest[j]; J.nodes[ni].translation = L.t; J.nodes[ni].rotation = L.r; delete J.nodes[ni].scale;
});
sk.inverseBindMatrices = addAccessor(doc, ibm, 'MAT4', 5126);
// --- bike TRS
const bike = J.nodes[byName.get('mtb_bike')]; bike.scale = [A.bike_scale, A.bike_scale, A.bike_scale]; bike.translation = A.bike_t;
// --- clips
for (const an of J.animations) {
  let C = A.clips[an.name];
  if (!C) { // quick-look builds: a clip that was not baked holds the first baked clip's first frame
    if (!process.env.ALLOW_MISSING) throw new Error('no baked clip ' + an.name);
    const F = Object.values(A.clips)[0], dur = Math.max(...an.samplers.map((s) => J.accessors[s.input] ? 0 : 0)), nn = an.samplers.map((s) => doc.data.get(s.input).array.length).reduce((a, b) => Math.max(a, b));
    C = { times: Array.from(doc.data.get(an.samplers.find((s) => doc.data.get(s.input).array.length === nn).input).array), keys: {} };
    for (const [k, v] of Object.entries(F.keys)) C.keys[k] = C.times.map(() => v[0]);
  }
  const n = C.times.length, tAcc = addAccessor(doc, Float32Array.from(C.times), 'SCALAR', 5126);
  for (const ch of an.channels) {
    const nm = J.nodes[ch.target.node].name; if (!nm.startsWith(P)) continue;
    const vals = C.keys[nm + '|' + ch.target.path]; if (!vals) throw new Error('missing ' + nm + ' ' + ch.target.path + ' in ' + an.name);
    if (vals.length !== n) throw new Error('key count');
    const smp = an.samplers[ch.sampler];
    // channels share no samplers in these files; check
    if (an.channels.filter((c) => c.sampler === ch.sampler).length !== 1) throw new Error('shared sampler');
    smp.input = tAcc; smp.output = addAccessor(doc, f32(vals), ch.target.path === 'rotation' ? 'VEC4' : 'VEC3', 5126);
  }
  // pass 3: a joint rotation the cat's clip turns away from its rest but hare's clip has no channel for (trick_tabletop's
  // pelvis riding with the thrown bike: Hips) gets its own channel (three.js puts the rest back when the clip stops)
  const have = new Set(an.channels.map((c) => J.nodes[c.target.node].name + '|' + c.target.path));
  for (const [k, vals] of Object.entries(C.keys)) {
    if (have.has(k) || !k.endsWith('|rotation')) continue;
    const ni = byName.get(k.slice(0, -'|rotation'.length)); if (ni == null) continue;
    const r0 = J.nodes[ni].rotation || [0, 0, 0, 1];
    const off = Math.max(...vals.map((q) => 1 - Math.abs(q[0] * r0[0] + q[1] * r0[1] + q[2] * r0[2] + q[3] * r0[3])));
    if (off < 1e-6) continue;
    if (vals.length !== n) throw new Error('key count');
    an.samplers.push({ input: tAcc, interpolation: 'LINEAR', output: addAccessor(doc, f32(vals), 'VEC4', 5126) });
    an.channels.push({ sampler: an.samplers.length - 1, target: { node: ni, path: 'rotation' } });
    console.log('extra channel', an.name, k);
  }
}
pruneAccessors(doc); pruneTextures(doc);
if (J.extensionsUsed) J.extensionsUsed = J.extensionsUsed.filter((e) => e !== 'KHR_texture_transform');
const plain = OUT.replace(/\.glb$/, '.plain.glb'); writeDoc(doc, plain);
const out = execFileSync(process.execPath, [GP, '-i', plain, '-o', OUT, '-cc', '-kn', '-km', '-ke', '-ac'], { encoding: 'utf8' }); if (out.trim()) console.log(out.trim());
// restore the named nodes' TRS bit-exactly from the plain file
const src = readGLB(plain).json, o = readGLB(OUT), srcBy = new Map(src.nodes.filter((n) => n.name).map((n) => [n.name, n])); let fixed = 0;
for (const n of o.json.nodes) { const s = n.name && srcBy.get(n.name); if (!s) continue; for (const k of ['translation', 'rotation', 'scale']) { if (JSON.stringify(n[k] || null) !== JSON.stringify(s[k] || null)) { if (s[k]) n[k] = s[k]; else delete n[k]; fixed++; } } }
if (fixed) writeGLB(o.json, o.bin, OUT);
console.log(JSON.stringify({ out: OUT, bytes: fs.statSync(OUT).size, trsRestored: fixed, tris: M.idx.length / 3, verts: M.pos.length }));

function invert(m) { // 4x4 row-major, general
  const a = m.map((r) => r.slice()), inv = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
  for (let c = 0; c < 4; c++) { let p = c; for (let r = c + 1; r < 4; r++) if (Math.abs(a[r][c]) > Math.abs(a[p][c])) p = r;
    [a[c], a[p]] = [a[p], a[c]]; [inv[c], inv[p]] = [inv[p], inv[c]]; const d = a[c][c];
    for (let k = 0; k < 4; k++) { a[c][k] /= d; inv[c][k] /= d; }
    for (let r = 0; r < 4; r++) if (r !== c) { const f = a[r][c]; for (let k = 0; k < 4; k++) { a[r][k] -= f * a[c][k]; inv[r][k] -= f * inv[c][k]; } } }
  return inv;
}
