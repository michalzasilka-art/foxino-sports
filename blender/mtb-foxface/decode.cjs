// decode.cjs in.glb out.glb : undo EXT_meshopt_compression (keeps KHR_mesh_quantization), one plain buffer
const fs = require('fs'), path = require('path');
const { MeshoptDecoder } = require(path.join(process.env.NM || path.join(__dirname, '..', 'node_modules'), 'meshoptimizer'));
function load(f) { const b = fs.readFileSync(f); const l = b.readUInt32LE(12); const j = JSON.parse(b.slice(20, 20 + l)); const bin = b.slice(28 + l, 28 + l + b.readUInt32LE(20 + l)); return { j, bin }; }
function save(f, j, bin) {
  let js = Buffer.from(JSON.stringify(j)); const jp = (4 - js.length % 4) % 4; js = Buffer.concat([js, Buffer.alloc(jp, 0x20)]);
  const bp = (4 - bin.length % 4) % 4; bin = Buffer.concat([bin, Buffer.alloc(bp)]);
  const h = Buffer.alloc(12); h.writeUInt32LE(0x46546C67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(12 + 8 + js.length + 8 + bin.length, 8);
  const c1 = Buffer.alloc(8); c1.writeUInt32LE(js.length, 0); c1.writeUInt32LE(0x4E4F534A, 4);
  const c2 = Buffer.alloc(8); c2.writeUInt32LE(bin.length, 0); c2.writeUInt32LE(0x004E4942, 4);
  fs.writeFileSync(f, Buffer.concat([h, c1, js, c2, bin]));
}
module.exports = { load, save };
if (require.main === module) (async () => {
  await MeshoptDecoder.ready;
  const { j, bin } = load(process.argv[2]); const parts = []; let off = 0;
  for (const v of j.bufferViews) {
    let data; const e = v.extensions && v.extensions.EXT_meshopt_compression;
    if (e) { const src = new Uint8Array(bin.buffer, bin.byteOffset + (e.byteOffset || 0), e.byteLength); const dst = new Uint8Array(e.count * e.byteStride);
      MeshoptDecoder.decodeGltfBuffer(dst, e.count, e.byteStride, src, e.mode, e.filter || 'NONE'); data = Buffer.from(dst); delete v.extensions; if (e.byteStride && v.byteStride === undefined && e.mode === 'ATTRIBUTES') {} }
    else data = bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
    const pad = (4 - off % 4) % 4; if (pad) { parts.push(Buffer.alloc(pad)); off += pad; }
    v.buffer = 0; v.byteOffset = off; v.byteLength = data.length; parts.push(data); off += data.length;
    if (v.extensions && !Object.keys(v.extensions).length) delete v.extensions;
  }
  const out = Buffer.concat(parts); j.buffers = [{ byteLength: out.length }];
  j.extensionsUsed = j.extensionsUsed.filter(x => x !== 'EXT_meshopt_compression'); j.extensionsRequired = (j.extensionsRequired || []).filter(x => x !== 'EXT_meshopt_compression');
  save(process.argv[3], j, out); console.log('DECODED', process.argv[3], out.length);
})();
