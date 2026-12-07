// build_glb.mjs: write panda-ride.glb (and the light panda-ride-m.glb) from hare-ride.glb as the template.
//   node build_glb.mjs <hare-ride.glb> <data_dir> <out.glb> [--light] [--plain plain.glb] [--name tripo_node_...]
// data_dir holds rig.json, mesh.json + mesh_*.bin (rig.py), anim.json (fit.py), panda_color.jpg, panda_normal.jpg.
// Kept from hare: every node name, parent and the bike (meshes, material "Bike", node TRS), the 20 clips' trick / mtb_bike /
// crank / pedal channels (same keys). New: the body mesh + skin (IBMs), the joints' TRS, mtb_bike's scale (and the trick /
// Armature / mtb_bike heights that go with it, as in the other ride files), the 18 bone channels per clip, the pictures.
// Packed with gltfpack -cc -kn -km -ke -vt 14 (meshopt + KHR_mesh_quantization), then the named nodes' TRS are copied back bit for bit.
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const IO = await import(pathToFileURL(path.resolve(HERE, '../../mtb-bike/glbio.mjs')).href);
const { decodeGLB, writeDoc, addAccessor, pruneAccessors, pruneTextures, collapseMeshNodes, readGLB, writeGLB } = IO;

const args = process.argv.slice(2), flag = (k, v = true) => { const i = args.indexOf(k); if (i < 0) return null; const r = v ? args[i + 1] : true; args.splice(i, v ? 2 : 1); return r; };
const LIGHT = !!flag('--light', false), PLAIN = flag('--plain'), BODY = flag('--name') || 'tripo_node_600fe41b-be78-4d03-a500-b58196822f17';
const GP = process.env.GLTFPACK || path.join(process.env.LOCALAPPDATA || '', 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js');
const [HARE, D, OUT] = args;
const rd = (f) => JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
const rig = rd('rig.json'), meta = rd('mesh.json'), anim = rd('anim.json');
const bin = (f, C) => { const b = fs.readFileSync(path.join(D, f)); return new C(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };

const doc = await decodeGLB(HARE);
collapseMeshNodes(doc);
const J = doc.json, byName = new Map(J.nodes.map((n, i) => [n.name, i]));
const node = (n) => J.nodes[byName.get(n)];

// ---- body mesh + skin
const bodyNi = J.nodes.findIndex((n) => n.skin != null), bodyN = J.nodes[bodyNi], mesh = J.meshes[bodyN.mesh];
if (mesh.primitives.length !== 1) throw new Error('body has more than one primitive');
bodyN.name = BODY;
const prim = mesh.primitives[0];
const nv = meta.verts;
const idx = bin('mesh_idx.bin', Uint32Array);
prim.attributes = {
  POSITION: addAccessor(doc, bin('mesh_pos.bin', Float32Array), 'VEC3', 5126),
  NORMAL: addAccessor(doc, bin('mesh_nrm.bin', Float32Array), 'VEC3', 5126),
  TEXCOORD_0: addAccessor(doc, bin('mesh_uv.bin', Float32Array), 'VEC2', 5126),
  JOINTS_0: addAccessor(doc, Uint16Array.from(bin('mesh_jnt.bin', Uint16Array)), 'VEC4', 5123),
  WEIGHTS_0: addAccessor(doc, bin('mesh_wgt.bin', Float32Array), 'VEC4', 5126),
};
prim.indices = addAccessor(doc, nv < 65536 ? Uint16Array.from(idx) : idx, 'SCALAR', nv < 65536 ? 5123 : 5125);
delete prim.targets; delete mesh.extras; delete mesh.weights;
const skin = J.skins[bodyN.skin];
const jointNames = skin.joints.map((j) => J.nodes[j].name);
if (JSON.stringify(jointNames) !== JSON.stringify(rig.order)) throw new Error('joint order differs from rig.json');
const ibm = new Float32Array(16 * jointNames.length);
jointNames.forEach((n, k) => ibm.set(rig.joints[n].ibm, 16 * k));
skin.inverseBindMatrices = addAccessor(doc, ibm, 'MAT4', 5126);
for (const n of jointNames) { const j = rig.joints[n], N = node(n); N.translation = j.t; N.rotation = j.r; delete N.scale; }

// ---- bike scale and the heights that go with it
const S = anim.scale;
node('mtb_bike').scale = [S, S, S]; node('mtb_bike').translation = anim.bike_t;
node('trick').translation = [0, anim.trick_y, 0]; node('Armature').translation = [0, -anim.trick_y, 0];

// ---- lower bars (only fork_bars' geometry; its node TRS stays hare's): every vertex of the bars and the riser top
// (more than 0.15 up the steering axis from the fork_bars origin; the riser runs 0.06 -> 0.23, the bars 0.23 -> 0.28) slides
// down the steering axis by bar_drop. Fork legs, steerer and the riser's bottom ring stay where they are.
const DROP = anim.bar_drop || 0;
if (DROP) {
  const fbN = node('fork_bars'), fm = J.meshes[fbN.mesh], A = [0, 0.941, 0.337], al = Math.hypot(...A), a = A.map((v) => v / al);
  if (fbN.rotation && fbN.rotation.some((v, k) => Math.abs(v - (k === 3 ? 1 : 0)) > 1e-6)) throw new Error('fork_bars is rotated');
  let moved = 0;
  for (const p of fm.primitives) {
    const d = doc.data.get(p.attributes.POSITION), P = Float32Array.from(d.array);
    for (let i = 0; i < P.length; i += 3) { const h = P[i] * a[0] + P[i + 1] * a[1] + P[i + 2] * a[2]; if (h > 0.15) { for (let c = 0; c < 3; c++) P[i + c] -= a[c] * DROP; moved++; } }
    p.attributes.POSITION = addAccessor(doc, P, 'VEC3', 5126);
  }
  console.log('bars lowered by', DROP, 'verts', moved);
}

// ---- lower saddle (only the frame's saddle and seat-post-top vertices; the frame node has no TRS, so frame-local = bike-local):
// every frame vertex over the seat tube above y 0.10 (saddle 0.132 -> 0.161, the seat tube's top ring 0.07 -> 0.095) slides down the
// seat tube axis (0, 0.912, 0.41) by saddle_drop; the post's lower end goes into the tube
const SD = anim.saddle_drop || 0;
if (SD) {
  const fr = node('frame'), m = J.meshes[fr.mesh], A = [0, 0.912, 0.41], al = Math.hypot(...A), a = A.map((v) => v / al);
  if (fr.translation || fr.rotation || fr.scale) throw new Error('frame has a TRS');
  let moved = 0;
  for (const p of m.primitives) {
    const d = doc.data.get(p.attributes.POSITION), P = Float32Array.from(d.array);
    for (let i = 0; i < P.length; i += 3) if (P[i + 1] > 0.10 && Math.abs(P[i]) < 0.07 && P[i + 2] > 0.06 && P[i + 2] < 0.26) { for (let c = 0; c < 3; c++) P[i + c] -= a[c] * SD; moved++; }
    p.attributes.POSITION = addAccessor(doc, P, 'VEC3', 5126);
  }
  console.log('saddle lowered by', SD, 'verts', moved);
}

// ---- material + pictures
const mat = J.materials[prim.material];
mat.name = 'PandaBody';
mat.pbrMetallicRoughness = { baseColorTexture: { index: 0 }, metallicFactor: 0, roughnessFactor: 0.72 };
if (!LIGHT) mat.normalTexture = { index: 1 }; else delete mat.normalTexture;
mat.doubleSided = true;
const imgs = [fs.readFileSync(path.join(D, LIGHT ? 'panda_color_1024.jpg' : 'panda_color.jpg'))];
J.images = [{ name: 'panda_BaseColor', mimeType: 'image/jpeg' }]; J.textures = [{ sampler: 0, source: 0 }];
if (!LIGHT) { imgs.push(fs.readFileSync(path.join(D, 'panda_normal.jpg'))); J.images.push({ name: 'panda_Normal', mimeType: 'image/jpeg' }); J.textures.push({ sampler: 0, source: 1 }); }
J.samplers = [{ magFilter: 9729, minFilter: 9987 }];
doc.images = imgs.map((b) => new Uint8Array(b.buffer, b.byteOffset, b.byteLength));

// ---- clips: replace the bone channels (same channel order, same targets); keep the others
for (const a of J.animations) {
  const A = anim.clips[a.name]; if (!A) throw new Error('no fitted clip ' + a.name);
  const T = Float32Array.from(A.times), tAcc = addAccessor(doc, T, 'SCALAR', 5126);
  const t1 = addAccessor(doc, Float32Array.from([A.times[0]]), 'SCALAR', 5126);
  for (const c of a.channels) {
    const n = J.nodes[c.target.node].name;
    const bikeCut = n === 'mtb_bike' && c.target.path === 'rotation' && A.bike_rot;   // refine.py's throw cut (trick_tabletop)
    if (!n.startsWith('mixamorig:') && !bikeCut) continue;
    const vals = bikeCut ? A.bike_rot : A.keys[n + '|' + c.target.path]; if (!vals) throw new Error('no keys for ' + n + ' ' + c.target.path + ' in ' + a.name);
    const nc = vals[0].length, same = vals.every((v) => v.every((x, k) => Math.abs(x - vals[0][k]) < 1e-6));
    const use = same ? [vals[0]] : vals, arr = new Float32Array(use.length * nc); use.forEach((v, k) => arr.set(v, k * nc));
    const s = a.samplers[c.sampler];
    // every channel gets its own sampler (a shared sampler could also feed a kept channel)
    a.samplers.push({ input: same ? t1 : tAcc, output: addAccessor(doc, arr, nc === 4 ? 'VEC4' : 'VEC3', 5126), interpolation: s.interpolation || 'LINEAR' });
    c.sampler = a.samplers.length - 1;
  }
  // drop samplers nothing uses, renumber
  const used = [...new Set(a.channels.map((c) => c.sampler))], map = new Map(used.map((s, k) => [s, k]));
  a.samplers = used.map((s) => a.samplers[s]); a.channels.forEach((c) => { c.sampler = map.get(c.sampler); });
}
pruneAccessors(doc); pruneTextures(doc);
J.extensionsUsed = (J.extensionsUsed || []).filter((e) => e !== 'KHR_texture_transform'); if (!J.extensionsUsed.length) delete J.extensionsUsed;
const plain = PLAIN || OUT.replace(/\.glb$/, '.plain.tmp.glb');
writeDoc(doc, plain);
// -vt 14: texture coordinates kept at 14 bits (the default 12 collapses a few sliver triangles to zero UV area)
const gpArgs = ['-i', plain, '-o', OUT, '-cc', '-kn', '-km', '-ke', '-vt', '14'];
const txt = GP.endsWith('.js') ? execFileSync(process.execPath, [GP, ...gpArgs], { encoding: 'utf8' }) : execFileSync(GP, gpArgs, { encoding: 'utf8' });
if (txt.trim()) console.log(txt.trim());
// named nodes' TRS back from the plain file, bit for bit
const src = readGLB(plain).json, out = readGLB(OUT), srcBy = new Map(src.nodes.filter((n) => n.name).map((n) => [n.name, n]));
let fixed = 0;
for (const n of out.json.nodes) { const s = n.name && srcBy.get(n.name); if (!s) continue;
  for (const k of ['translation', 'rotation', 'scale']) { if (JSON.stringify(n[k] || null) !== JSON.stringify(s[k] || null)) { if (s[k]) n[k] = s[k]; else delete n[k]; fixed++; } } }
if (fixed) writeGLB(out.json, out.bin, OUT);
if (!PLAIN) fs.unlinkSync(plain);
console.log(JSON.stringify({ out: OUT, bytes: fs.statSync(OUT).size, bodyTris: idx.length / 3, bodyVerts: nv, trsRestored: fixed, light: LIGHT }));
