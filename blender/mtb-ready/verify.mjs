// verify.mjs <before.glb> <after.glb>
// Proves the injection kept everything: same JSON for every non-animation section, the old accessors and
// bufferViews unchanged, the old BIN bytes a byte-identical prefix, the old clips' decoded sampler data
// byte-identical, and a `ready` clip with stand's channel layout.
import { ready, readGlb, accessorBytes } from './glb.mjs';
await ready;
const [a, b] = process.argv.slice(2);
const A = readGlb(a), B = readGlb(b);
const eq = (x, y) => JSON.stringify(x) === JSON.stringify(y);
const fails = [];
for (const k of Object.keys(A.json)) {
  if (['animations', 'accessors', 'bufferViews', 'buffers'].includes(k)) continue;
  if (!eq(A.json[k], B.json[k])) fails.push('json section differs: ' + k);
}
for (const k of Object.keys(B.json)) if (!(k in A.json)) fails.push('new json section: ' + k);
A.json.accessors.forEach((x, i) => { if (!eq(x, B.json.accessors[i])) fails.push('accessor ' + i); });
A.json.bufferViews.forEach((x, i) => { if (!eq(x, B.json.bufferViews[i])) fails.push('bufferView ' + i); });
if (!eq(A.json.buffers.slice(1), B.json.buffers.slice(1))) fails.push('fallback buffers differ');
if (B.bin.length < A.bin.length || !B.bin.subarray(0, A.bin.length).equals(A.bin)) fails.push('BIN prefix not identical');
let clips = 0, bytes = 0;
A.json.animations.forEach((an, i) => {
  const bn = B.json.animations[i];
  if (!eq(an, bn)) { fails.push('animation json ' + an.name); return; }
  for (const s of an.samplers) for (const acc of [s.input, s.output]) {
    const x = accessorBytes(A, acc), y = accessorBytes(B, acc);
    if (!x.equals(y)) fails.push('anim data ' + an.name + ' acc ' + acc); bytes += x.length;
  }
  clips++;
});
const extra = B.json.animations.slice(A.json.animations.length);
const stand = B.json.animations.find((x) => x.name === 'stand');
const rd = B.json.animations.find((x) => x.name === 'ready');
if (extra.length !== 1 || !rd || extra[0] !== rd) fails.push('expected exactly one new clip `ready`');
else {
  const lay = (an) => an.channels.map((c) => c.target.node + ':' + c.target.path).join(',');
  if (lay(rd) !== lay(stand)) fails.push('ready layout differs from stand');
  let mx = 0; for (const s of rd.samplers) mx = Math.max(mx, B.json.accessors[s.input].max[0]);
  console.log('ready:', rd.channels.length, 'channels,', mx.toFixed(3) + ' s');
}
console.log(`old clips compared: ${clips} (${bytes} decoded bytes), size ${A.size} -> ${B.size} (+${B.size - A.size} B)`);
console.log(fails.length ? 'FAIL\n ' + fails.join('\n ') : 'VERIFY OK: everything but the new clip is identical');
process.exit(fails.length ? 1 : 0);
