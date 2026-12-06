// decode.mjs <in.glb> <out.glb> : expand EXT_meshopt_compression into a plain GLB (one buffer), for Blender import / analysis.
import fs from 'fs';
import { MeshoptDecoder } from './meshopt_decoder.module.js';
await MeshoptDecoder.ready;
const [inp, out] = process.argv.slice(2);
const b = fs.readFileSync(inp);
const jl = b.readUInt32LE(12);
const j = JSON.parse(b.slice(20, 20 + jl).toString());
const binStart = 20 + jl + 8;
const binLen = b.readUInt32LE(20 + jl);
const bin = b.slice(binStart, binStart + binLen);
const parts = []; let off = 0;
for (const bv of j.bufferViews) {
  let data;
  const ext = bv.extensions && bv.extensions.EXT_meshopt_compression;
  if (ext) {
    const src = bin.subarray(ext.byteOffset || 0, (ext.byteOffset || 0) + ext.byteLength);
    const dst = new Uint8Array(ext.count * ext.byteStride);
    MeshoptDecoder.decodeGltfBuffer(dst, ext.count, ext.byteStride, src, ext.mode, ext.filter || 'NONE');
    data = Buffer.from(dst.buffer, dst.byteOffset, dst.byteLength);
    delete bv.extensions.EXT_meshopt_compression;
    if (!Object.keys(bv.extensions).length) delete bv.extensions;
  } else {
    if (bv.buffer !== 0) throw new Error('plain bufferView not in buffer 0');
    data = bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength);
  }
  const pad = (4 - (off % 4)) % 4; if (pad) { parts.push(Buffer.alloc(pad)); off += pad; }
  bv.buffer = 0; bv.byteOffset = off; bv.byteLength = data.length;
  parts.push(Buffer.from(data)); off += data.length;
}
const pad = (4 - (off % 4)) % 4; if (pad) { parts.push(Buffer.alloc(pad)); off += pad; }
j.buffers = [{ byteLength: off }];
for (const k of ['extensionsUsed', 'extensionsRequired']) if (j[k]) { j[k] = j[k].filter((e) => e !== 'EXT_meshopt_compression'); if (!j[k].length) delete j[k]; }
let js = Buffer.from(JSON.stringify(j));
const jp = (4 - (js.length % 4)) % 4; js = Buffer.concat([js, Buffer.alloc(jp, 0x20)]);
const newBin = Buffer.concat(parts);
const hdr = Buffer.alloc(12); hdr.writeUInt32LE(0x46546c67, 0); hdr.writeUInt32LE(2, 4); hdr.writeUInt32LE(12 + 8 + js.length + 8 + newBin.length, 8);
const ch = (len, type) => { const h = Buffer.alloc(8); h.writeUInt32LE(len, 0); h.writeUInt32LE(type, 4); return h; };
fs.writeFileSync(out, Buffer.concat([hdr, ch(js.length, 0x4e4f534a), js, ch(newBin.length, 0x004e4942), newBin]));
console.log('decoded', inp, '->', out, (newBin.length / 1024 | 0) + ' KB bin');
