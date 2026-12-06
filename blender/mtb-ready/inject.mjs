// inject.mjs <ride.glb> <ready.json> <out.glb>
// Adds the clip `ready` to an MTB *-ride.glb and leaves everything else as it is:
// the existing JSON entries keep their order and values, the existing BIN bytes stay byte-identical,
// and the new clip goes into new accessors / bufferViews appended at the end of the GLB buffer (uncompressed).
// Channel layout = the file's own `stand` clip (same order, nodes, paths, component types).
// Static channels (trick, mtb_bike, crank, pedal_L, pedal_R) copy stand's own key bytes (cranks level, as stand).
import fs from 'fs';
import { ready, readGlb, writeGlb, accessorBytes } from './glb.mjs';
await ready;
const [inp, rj, out] = process.argv.slice(2);
const glb = readGlb(inp);
const J = glb.json;
const R = JSON.parse(fs.readFileSync(rj, 'utf8'));
if (J.animations.some((a) => a.name === 'ready')) throw new Error('this file already has a ready clip: ' + inp);
const stand = J.animations.find((a) => a.name === 'stand');
const nodeName = (i) => J.nodes[i].name;

const chunks = []; let binLen = glb.bin.length;
const addView = (buf) => {
  const pad = (4 - (binLen % 4)) % 4;
  if (pad) { chunks.push(Buffer.alloc(pad)); binLen += pad; }
  J.bufferViews.push({ buffer: 0, byteOffset: binLen, byteLength: buf.length });
  chunks.push(buf); binLen += buf.length;
  return J.bufferViews.length - 1;
};
const addAcc = (a) => { J.accessors.push(a); return J.accessors.length - 1; };

// times
const T = R.times; const n = T.length;
const tb = Buffer.alloc(4 * (n + 1));
T.forEach((t, k) => tb.writeFloatLE(t, 4 * k)); tb.writeFloatLE(0, 4 * n);
const tView = addView(tb);
const tAcc = addAcc({ bufferView: tView, byteOffset: 0, componentType: 5126, count: n, type: 'SCALAR', min: [T[0]], max: [T[n - 1]] });
const t1Acc = addAcc({ bufferView: tView, byteOffset: 4 * n, componentType: 5126, count: 1, type: 'SCALAR', min: [0], max: [0] });

// outputs: one bufferView per component layout (rotations int16 / floats)
const parts = { 5122: [], 5126: [] };
const pending = [];
const anim = { name: 'ready', channels: [], samplers: [] };
const layout = stand.channels.map((c) => [nodeName(c.target.node), c.target.path]);
if (JSON.stringify(layout) !== JSON.stringify(R.layout)) throw new Error('channel layout differs from the baked JSON');
for (const c of stand.channels) {
  const s = stand.samplers[c.sampler];
  const so = J.accessors[s.output];
  const name = nodeName(c.target.node), path = c.target.path;
  const key = name + '|' + path;
  let buf, count;
  if (R.keys[key]) {
    const vals = R.keys[key]; count = vals.length;
    if (count !== n) throw new Error('key count ' + key);
    const nc = vals[0].length;
    if (so.componentType === 5122 && so.normalized) {
      buf = Buffer.alloc(count * nc * 2);
      vals.forEach((v, k) => v.forEach((x, j) => buf.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(x * 32767))), 2 * (k * nc + j))));
    } else if (so.componentType === 5126) {
      buf = Buffer.alloc(count * nc * 4);
      vals.forEach((v, k) => v.forEach((x, j) => buf.writeFloatLE(x, 4 * (k * nc + j))));
    } else throw new Error('unexpected output type for ' + key);
  } else {
    if (name.startsWith('mixamorig:')) throw new Error('missing baked keys for ' + key);
    const si = J.accessors[s.input];
    if (si.count !== 1) throw new Error('static channel with more than one key: ' + key);
    buf = accessorBytes(glb, s.output); count = 1;
  }
  if (!parts[so.componentType]) throw new Error('component type ' + so.componentType);
  const off = parts[so.componentType].reduce((a, b) => a + b.length, 0);
  parts[so.componentType].push(buf);
  const acc = { componentType: so.componentType, count, type: so.type, byteOffset: off };
  if (so.normalized) acc.normalized = true;
  pending.push([so.componentType, acc]);
  anim.samplers.push({ input: count === 1 ? t1Acc : tAcc, output: -1, interpolation: s.interpolation || 'LINEAR' });
  anim.channels.push({ sampler: anim.samplers.length - 1, target: { node: c.target.node, path } });
}
const viewOf = {};
for (const ct of Object.keys(parts)) if (parts[ct].length) viewOf[ct] = addView(Buffer.concat(parts[ct]));
pending.forEach(([ct, acc], k) => { acc.bufferView = viewOf[ct]; anim.samplers[k].output = addAcc(acc); });
for (const smp of anim.samplers) if (smp.interpolation === 'LINEAR') delete smp.interpolation;
J.animations.push(anim);
const bin = Buffer.concat([glb.bin, ...chunks]);
J.buffers[0].byteLength = bin.length + ((4 - (bin.length % 4)) % 4);
const size = writeGlb(out, J, bin);
console.log('injected ready into', inp, '->', out, glb.size, '->', size, '(+' + (size - glb.size) + ' B)');
