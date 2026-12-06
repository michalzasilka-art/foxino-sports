// glb.mjs: tiny GLB read/write + meshopt-aware accessor reader (lane C, MTB ready clip).
import fs from 'fs';
import { MeshoptDecoder } from './meshopt_decoder.module.js';
export const ready = MeshoptDecoder.ready;

export function readGlb(path) {
  const b = fs.readFileSync(path);
  if (b.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB: ' + path);
  const jl = b.readUInt32LE(12);
  const json = JSON.parse(b.slice(20, 20 + jl).toString());
  const bl = b.readUInt32LE(20 + jl);
  const bin = Buffer.from(b.slice(28 + jl, 28 + jl + bl));
  return { json, bin, size: b.length };
}

export function writeGlb(path, json, bin) {
  let js = Buffer.from(JSON.stringify(json));
  js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 0x20)]);
  const pb = Buffer.concat([bin, Buffer.alloc((4 - (bin.length % 4)) % 4, 0)]);
  const hdr = Buffer.alloc(12); hdr.writeUInt32LE(0x46546c67, 0); hdr.writeUInt32LE(2, 4); hdr.writeUInt32LE(12 + 8 + js.length + 8 + pb.length, 8);
  const ch = (len, type) => { const h = Buffer.alloc(8); h.writeUInt32LE(len, 0); h.writeUInt32LE(type, 4); return h; };
  const out = Buffer.concat([hdr, ch(js.length, 0x4e4f534a), js, ch(pb.length, 0x004e4942), pb]);
  fs.writeFileSync(path, out);
  return out.length;
}

const viewCache = new WeakMap();
// the decoded bytes of a bufferView (meshopt or plain)
export function viewBytes(glb, k) {
  let m = viewCache.get(glb); if (!m) { m = new Map(); viewCache.set(glb, m); }
  if (m.has(k)) return m.get(k);
  const bv = glb.json.bufferViews[k];
  const ext = bv.extensions && bv.extensions.EXT_meshopt_compression;
  let out;
  if (ext) {
    const src = glb.bin.subarray(ext.byteOffset || 0, (ext.byteOffset || 0) + ext.byteLength);
    const dst = new Uint8Array(ext.count * ext.byteStride);
    MeshoptDecoder.decodeGltfBuffer(dst, ext.count, ext.byteStride, src, ext.mode, ext.filter || 'NONE');
    out = Buffer.from(dst.buffer, dst.byteOffset, dst.byteLength);
  } else {
    if (bv.buffer !== 0) throw new Error('plain bufferView outside the GLB buffer');
    out = glb.bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength);
  }
  m.set(k, out);
  return out;
}

const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const CS = { 5126: 4, 5122: 2, 5123: 2, 5120: 1, 5121: 1, 5125: 4 };
// raw element bytes of an accessor (tightly packed), meshopt decoded
export function accessorBytes(glb, i) {
  const a = glb.json.accessors[i];
  const bv = glb.json.bufferViews[a.bufferView];
  const es = NC[a.type] * CS[a.componentType];
  const ext = bv.extensions && bv.extensions.EXT_meshopt_compression;
  const stride = (ext ? ext.byteStride : bv.byteStride) || es;
  const v = viewBytes(glb, a.bufferView);
  const out = Buffer.alloc(a.count * es);
  for (let k = 0; k < a.count; k++) v.copy(out, k * es, (a.byteOffset || 0) + k * stride, (a.byteOffset || 0) + k * stride + es);
  return out;
}
