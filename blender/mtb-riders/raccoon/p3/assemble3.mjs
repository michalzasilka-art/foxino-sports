// assemble.mjs <hare-ride.glb> <mesh.json> <rig.json> <anim.json> <color.jpg> <normal.jpg|-> <out.glb> [--name raccoon] [--gltfpack cli.js]
// Builds a ride file on hare-ride.glb's own tree: the body mesh, skin, joint rest TRS, pictures, mtb_bike scale and the
// 19 bone channels of the 20 clips are replaced; every other node, the bike and the trick/bike/crank/pedal channels are hare's.
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { pathToFileURL } from 'url';
const LIB = process.env.MTB_BIKE_DIR || 'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-bike';
const { decodeGLB, writeDoc, addAccessor, pruneAccessors, pruneTextures, collapseMeshNodes, readGLB, writeGLB } = await import(pathToFileURL(path.join(LIB, 'glbio.mjs')).href);
const args = process.argv.slice(2), flag = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const NAME = flag('--name', 'raccoon');
const GP = flag('--gltfpack', process.env.GLTFPACK || path.join(process.env.LOCALAPPDATA || '', 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js'));
const [HARE, MESH, RIG, ANIM, COL, NRM, OUT] = args;
const doc = await decodeGLB(HARE); collapseMeshNodes(doc);
const J = doc.json, M = JSON.parse(fs.readFileSync(MESH)), R = JSON.parse(fs.readFileSync(RIG)), A = JSON.parse(fs.readFileSync(ANIM));
const ni = (n) => J.nodes.findIndex((x) => x.name === n);
const bodyNode = J.nodes.findIndex((n) => n.skin != null), body = J.nodes[bodyNode];
const flat = (a) => a.flat();
// mesh
// the skinned vertices are stored in scene space (glTF: a skinned mesh's own node transform is ignored); mesh.json is in Armature
// space, so apply the Armature's rest world transform (trick T(0,+h) x Armature T(0,-h) R_y(-90): (x,y,z) -> (-z, y, x))
const arm = J.nodes[ni('Armature')], trk = J.nodes[ni('trick')];
if (Math.abs(arm.rotation[1] + Math.SQRT1_2) > 1e-6 || Math.abs(arm.translation[1] + trk.translation[1]) > 1e-6) throw new Error('unexpected Armature rest transform');
const toScene = (v) => [-v[2], v[1], v[0]];
const pos = Float32Array.from(M.pos.flatMap(toScene)), nor = Float32Array.from(M.nor.flatMap(toScene)), uv = Float32Array.from(flat(M.uv));
const jo = Uint8Array.from(flat(M.joints)), we = Float32Array.from(flat(M.weights));
const idx = (M.pos.length < 65536 ? Uint16Array : Uint32Array).from(flat(M.idx));
const prim = { attributes: { POSITION: addAccessor(doc, pos, 'VEC3', 5126), NORMAL: addAccessor(doc, nor, 'VEC3', 5126), TEXCOORD_0: addAccessor(doc, uv, 'VEC2', 5126),
  JOINTS_0: addAccessor(doc, jo, 'VEC4', 5121), WEIGHTS_0: addAccessor(doc, we, 'VEC4', 5126) }, indices: addAccessor(doc, idx, 'SCALAR', idx instanceof Uint16Array ? 5123 : 5125), material: 0 };
J.meshes[body.mesh] = { primitives: [prim] };
// skin: IBMs in the skin's joint order
const sk = J.skins[body.skin], jn = sk.joints.map((j) => J.nodes[j].name.slice(10));
if (jn.join() !== R.joints.map((n) => n.slice(10)).join()) throw new Error('joint order differs');
sk.inverseBindMatrices = addAccessor(doc, Float32Array.from(jn.flatMap((n) => R.ibm[n])), 'MAT4', 5126);
// joint rest TRS
for (const n of R.order) { const node = J.nodes[ni('mixamorig:' + n)]; node.translation = R.lt[n]; node.rotation = A.rest_lr[n]; delete node.scale; }
// bike scale
const bike = J.nodes[ni('mtb_bike')]; bike.scale = [A.bike_scale, A.bike_scale, A.bike_scale]; bike.translation = A.bike_translation;
// lowered saddle (frame: saddle wedge + seat-post top ring, down the seat tube; the wedge also forward) and bars (fork_bars: every
// vertex more than 0.15 up the steering axis slides down it). Geometry only: node TRS stay hare's. Same masks as rlib.py.
const SDROP = A.saddle_drop || 0, SFWD = A.saddle_fwd || 0, BDROP = A.bar_drop || 0;
const nrm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
const SAX = nrm([0, 0.912, 0.41]), STR = nrm([0, 0.941, 0.337]), BB = [0, -0.11765884, 0.06753438];
const editPos = (nodeName, fn) => { const N = J.nodes[ni(nodeName)]; if (N.translation || N.rotation || N.scale) { if (nodeName === 'frame') throw new Error('frame has TRS'); }
  let moved = 0; for (const p of J.meshes[N.mesh].primitives) { const d = doc.data.get(p.attributes.POSITION), Pp = Float32Array.from(d.array);
    for (let i = 0; i < Pp.length; i += 3) { const v = [Pp[i], Pp[i + 1], Pp[i + 2]], o = fn(v); if (o) { Pp[i] = o[0]; Pp[i + 1] = o[1]; Pp[i + 2] = o[2]; moved++; } }
    p.attributes.POSITION = addAccessor(doc, Pp, 'VEC3', 5126); } return moved; };
if (SDROP || SFWD) {
  const m = editPos('frame', (v) => { const d = [v[0] - BB[0], v[1] - BB[1], v[2] - BB[2]], al = d[0] * SAX[0] + d[1] * SAX[1] + d[2] * SAX[2];
    const pr = Math.hypot(d[0] - al * SAX[0], d[1] - al * SAX[1], d[2] - al * SAX[2]);
    const box = Math.abs(v[0]) < 0.045 && v[1] > 0.125 && v[2] > 0.07 && v[2] < 0.23; if (!box) return null;
    const ring = Math.abs(pr - 0.012) < 0.0015 && Math.abs(al - 0.271) < 0.004;
    return [v[0] - SAX[0] * SDROP, v[1] - SAX[1] * SDROP, v[2] - SAX[2] * SDROP - (ring ? 0 : SFWD)]; });
  console.log('saddle lowered', SDROP, 'fwd', SFWD, 'verts', m);
}
if (BDROP) { const fb = J.nodes[ni('fork_bars')]; if (fb.rotation) throw new Error('fork_bars rotated');
  const m = editPos('fork_bars', (v) => (v[0] * STR[0] + v[1] * STR[1] + v[2] * STR[2] > 0.15 ? [v[0] - STR[0] * BDROP, v[1] - STR[1] * BDROP, v[2] - STR[2] * BDROP] : null));
  console.log('bars lowered', BDROP, 'verts', m); }
// names, material, pictures
body.name = `${NAME}_body`;
J.materials[0] = { name: `${NAME}_body_material`, pbrMetallicRoughness: { baseColorTexture: { index: 0 }, metallicFactor: 0, roughnessFactor: 0.78 }, doubleSided: true };
const imgs = [{ name: `${NAME}_BaseColor`, mimeType: 'image/jpeg' }], data = [new Uint8Array(fs.readFileSync(COL))];
if (NRM !== '-') { J.materials[0].normalTexture = { index: 1 }; imgs.push({ name: `${NAME}_Normal`, mimeType: 'image/jpeg' }); data.push(new Uint8Array(fs.readFileSync(NRM))); }
J.images = imgs; doc.images = data; J.samplers = [{ magFilter: 9729, minFilter: 9987 }]; J.textures = imgs.map((_, i) => ({ sampler: 0, source: i }));
// clips: the bone channels get the raccoon's keys; the others stay hare's
let nch = 0;
for (const an of J.animations) {
  const C = A.clips[an.name]; if (!C) { if (process.env.QUICK) continue; throw new Error('no clip ' + an.name); }
  const N = C.times.length;
  let inN = null; for (const s of an.samplers) if (doc.data.get(s.input).array.length === N) { inN = s.input; break; }
  if (inN == null) inN = addAccessor(doc, Float32Array.from(C.times), 'SCALAR', 5126);
  for (const ch of an.channels) {
    const nm = J.nodes[ch.target.node].name; if (!nm.startsWith('mixamorig:')) continue;
    const key = nm.slice(10) + '|' + ch.target.path, vals = C.keys[key]; if (!vals) throw new Error('no keys ' + an.name + ' ' + key);
    const s = an.samplers[ch.sampler];
    an.samplers.push({ input: inN, output: addAccessor(doc, Float32Array.from(vals.flat()), ch.target.path === 'rotation' ? 'VEC4' : 'VEC3', 5126), interpolation: s.interpolation || 'LINEAR' });
    ch.sampler = an.samplers.length - 1; nch++;
  }
  const used = new Set(an.channels.map((c) => c.sampler)), map = new Map(), smp = [];
  an.samplers.forEach((s, i) => { if (used.has(i)) { map.set(i, smp.length); smp.push(s); } });
  an.channels.forEach((c) => { c.sampler = map.get(c.sampler); }); an.samplers = smp;
}
pruneAccessors(doc); pruneTextures(doc);
J.extensionsUsed = (J.extensionsUsed || []).filter((e) => e !== 'KHR_texture_transform');
const plain = OUT.replace(/\.glb$/, '.plain.glb');
writeDoc(doc, plain);
const gpArgs = ['-i', plain, '-o', OUT, '-cc', '-kn', '-km', '-ke'];
const txt = GP.endsWith('.js') ? execFileSync(process.execPath, [GP, ...gpArgs], { encoding: 'utf8' }) : execFileSync(GP, gpArgs, { encoding: 'utf8' });
if (txt.trim()) console.log(txt.trim());
// named nodes: exact TRS from the plain doc
const src = readGLB(plain).json, out = readGLB(OUT), by = new Map(src.nodes.filter((n) => n.name).map((n) => [n.name, n]));
let fixed = 0;
for (const n of out.json.nodes) { const s = n.name && by.get(n.name); if (!s) continue;
  for (const k of ['translation', 'rotation', 'scale']) { if (JSON.stringify(n[k] || null) !== JSON.stringify(s[k] || null)) { if (s[k]) n[k] = s[k]; else delete n[k]; fixed++; } } }
writeGLB(out.json, out.bin, OUT);
console.log(JSON.stringify({ out: OUT, bytes: fs.statSync(OUT).size, tris: idx.length / 3, verts: M.pos.length, boneChannels: nch, trsRestored: fixed }));
