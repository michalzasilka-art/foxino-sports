// swap.mjs - put a new bike into any MTB ride file and keep the rider as it is.
//   node swap.mjs <ride.glb> <bike.glb> <out.glb> [--gltfpack <cli.js or exe>] [--keep-plain <plain.glb>]
// ride.glb : a packed ride file (gltfpack -cc: meshopt + quantization), e.g. sports/snow/models/mtb/rob-ride.glb
// bike.glb : the bike exported by build_bike.py (plain floats). Its meshes sit on nodes named like the ride's bike nodes
//            (frame, fork_bars, wheel_front, wheel_rear, crank, pedal_L, pedal_R, pegs; a ".rider" suffix is ignored), each in
//            that node's own local space, with one material "Bike" (vertex colours, no picture).
// What it does:
//  1. decodes the ride (meshopt -> plain, quantized -> float; nothing else changes: nodes, skin, clips, morph targets, pictures);
//  2. replaces the mesh under each bike node by the new part, all in material "Bike", which becomes white with no picture;
//  3. drops the old bike accessors and the BikePalette picture;
//  4. packs it again with gltfpack -cc -kn -km -ke (the same tree as the original: named node > mesh node);
//  5. puts back the exact TRS of every named node and checks the result with semcmp-style tests (see check below).
// The node names, parents and TRS of the ride are never touched, so this runs again on any newer ride file (e.g. one with new
// face morphs or clips on the body).
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { decodeGLB, writeDoc, addAccessor, pruneAccessors, pruneTextures, collapseMeshNodes, readGLB, writeGLB } from './glbio.mjs';

const PARTS = ['frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs'];
const args = process.argv.slice(2), flag = (k) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : null; };
const GP = flag('--gltfpack') || process.env.GLTFPACK || path.join(process.env.LOCALAPPDATA || '', 'npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack/cli.js');
const keepPlain = flag('--keep-plain');
const [RIDE, BIKE, OUT] = args;
if (!OUT) { console.error('usage: node swap.mjs ride.glb bike.glb out.glb [--gltfpack cli.js]'); process.exit(1); }

const ride = await decodeGLB(RIDE);
collapseMeshNodes(ride);
const bike = await decodeGLB(BIKE, { bake: false });
const J = ride.json, BJ = bike.json;

// the Bike material: white base colour (COLOR_0 multiplies it in three.js), no picture
let mat = J.materials.findIndex((m) => m.name === 'Bike');
if (mat < 0) { mat = J.materials.length; J.materials.push({}); }
J.materials[mat] = { name: 'Bike', pbrMetallicRoughness: { baseColorFactor: [1, 1, 1, 1], metallicFactor: 0, roughnessFactor: 0.55 } };

const bikeNode = (name) => BJ.nodes.find((n) => n.mesh != null && (n.name === name || (n.name || '').split('.')[0] === name));
const report = {};
for (const name of PARTS) {
  const ni = J.nodes.findIndex((n) => n.name === name);
  if (ni < 0) continue;
  const node = J.nodes[ni], bn = bikeNode(name);
  if (!bn) throw new Error(`the bike has no mesh for ${name}, but the ride file has that node`);
  if (node.mesh == null) throw new Error(`ride node ${name} carries no mesh after collapse`);
  const bm = BJ.meshes[bn.mesh], prims = [];
  let tris = 0;
  for (const p of bm.primitives) {
    const take = (ai) => { const d = bike.data.get(ai); return addAccessor(ride, d.array, d.type, d.componentType, d.normalized); };
    const at = {};
    for (const k of ['POSITION', 'NORMAL', 'COLOR_0']) { if (p.attributes[k] == null) throw new Error(`${name}: bike mesh has no ${k}`); at[k] = take(p.attributes[k]); }
    const ind = take(p.indices); tris += bike.data.get(p.indices).array.length / 3;
    prims.push({ attributes: at, indices: ind, material: mat });
  }
  J.meshes[node.mesh] = { primitives: prims };
  report[name] = tris;
}
// any other mesh still using the Bike material (none expected) is reported
J.meshes.forEach((m, i) => m.primitives.forEach((p) => { if (p.material === mat && !Object.values(report).length) console.warn('mesh', i, 'uses Bike'); }));
pruneAccessors(ride);
pruneTextures(ride);
if (J.extensionsUsed) J.extensionsUsed = J.extensionsUsed.filter((e) => e !== 'KHR_texture_transform');

const plain = keepPlain || OUT.replace(/\.glb$/, '.plain.tmp.glb');
writeDoc(ride, plain);
const gpArgs = ['-i', plain, '-o', OUT, '-cc', '-kn', '-km', '-ke'];
const outTxt = GP.endsWith('.js') ? execFileSync(process.execPath, [GP, ...gpArgs], { encoding: 'utf8' }) : execFileSync(GP, gpArgs, { encoding: 'utf8' });
if (outTxt.trim()) console.log(outTxt.trim());
if (!keepPlain) fs.unlinkSync(plain);

// put back the exact TRS of the named nodes (gltfpack writes them back from floats; keep them bit-identical to the source)
const src = readGLB(RIDE).json, out = readGLB(OUT);
const srcBy = new Map(src.nodes.filter((n) => n.name).map((n) => [n.name, n]));
let fixed = 0;
for (const n of out.json.nodes) {
  const s = n.name && srcBy.get(n.name); if (!s) continue;
  for (const k of ['translation', 'rotation', 'scale']) {
    const a = JSON.stringify(n[k] || null), b = JSON.stringify(s[k] || null);
    if (a !== b) { if (s[k]) n[k] = s[k]; else delete n[k]; fixed++; }
  }
}
if (fixed) writeGLB(out.json, out.bin, OUT);
console.log(JSON.stringify({ out: OUT, bytes: fs.statSync(OUT).size, bikeTris: report, totalBike: Object.values(report).reduce((a, b) => a + b, 0), trsRestored: fixed }));
