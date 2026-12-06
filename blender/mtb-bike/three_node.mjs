// three_node.mjs - load a ride GLB with three.js GLTFLoader + MeshoptDecoder in node (the game's own loader path).
// The pictures are taken out first (node has no image decoder); everything else is parsed as the game parses it.
// THREE_DIR (default: this repo's penalty/lib) holds three.module.min.js, GLTFLoader.js and BufferGeometryUtils.js
// (node reads the "?v=2" import query fine).
import fs from 'fs';
import path from 'path';
import { pathToFileURL, fileURLToPath } from 'url';
import { readGLB } from './glbio.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const THREE_DIR = process.env.THREE_DIR || path.resolve(HERE, '../../penalty/lib');   // the repo's own three.js + GLTFLoader
export const THREE = await import(pathToFileURL(path.join(THREE_DIR, 'three.module.min.js')).href);
const { GLTFLoader } = await import(pathToFileURL(path.join(THREE_DIR, 'GLTFLoader.js')).href);
const { MeshoptDecoder } = await import(pathToFileURL(path.join(HERE, 'lib', 'meshopt_decoder.module.js')).href);

function noPictures(file) {
  const { json, bin } = readGLB(file);
  const strip = (o) => { if (!o || typeof o !== 'object') return; for (const k of Object.keys(o)) { if (/Texture$/.test(k)) delete o[k]; else strip(o[k]); } };
  (json.materials || []).forEach(strip); delete json.textures; delete json.images; delete json.samplers;
  const jb = Buffer.from(JSON.stringify(json)), jp = (4 - jb.length % 4) % 4, bb = bin ? Buffer.from(bin.buffer, bin.byteOffset, bin.byteLength) : Buffer.alloc(0), bp = (4 - bb.length % 4) % 4;
  const tot = 20 + jb.length + jp + (bin ? 8 + bb.length + bp : 0), o = Buffer.alloc(tot);
  o.writeUInt32LE(0x46546c67, 0); o.writeUInt32LE(2, 4); o.writeUInt32LE(tot, 8); o.writeUInt32LE(jb.length + jp, 12); o.writeUInt32LE(0x4e4f534a, 16); jb.copy(o, 20); o.fill(0x20, 20 + jb.length, 20 + jb.length + jp);
  if (bin) { const q = 20 + jb.length + jp; o.writeUInt32LE(bb.length + bp, q); o.writeUInt32LE(0x004e4942, q + 4); bb.copy(o, q + 8); }
  return o.buffer.slice(o.byteOffset, o.byteOffset + o.byteLength);
}

export async function loadRide(file) {
  await MeshoptDecoder.ready;
  const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
  return await new Promise((res, rej) => L.parse(noPictures(file), '', res, rej));
}

// world-space positions of a mesh (skinned meshes posed by their current skeleton)
export function worldVerts(o) {
  const P = o.geometry.attributes.position, v = new THREE.Vector3(), out = new Float32Array(P.count * 3);
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z; }
  return out;
}
