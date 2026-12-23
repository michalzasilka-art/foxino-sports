// pack_colors.js <in.glb> <out.glb> - COLOR_0 from 16 to 8 bits a channel (4 bytes a vertex less; plain glTF 2.0, no extension). Nothing else changes.
const fs = require('fs'), [, , IN, OUT] = process.argv, b = fs.readFileSync(IN), L = b.readUInt32LE(12), j = JSON.parse(b.slice(20, 20 + L)), bin = b.slice(20 + L + 8), col = new Set();
for (const m of j.meshes) for (const p of m.primitives) if (p.attributes.COLOR_0 != null) col.add(p.attributes.COLOR_0);
const byView = new Map(); j.accessors.forEach((a, i) => { const v = a.bufferView; byView.set(v, (byView.get(v) || []).concat(i)); });
const parts = []; let off = 0;
j.bufferViews.forEach((v, vi) => { let d = bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength); const ac = byView.get(vi) || [];
  if (ac.length === 1 && col.has(ac[0])) { const a = j.accessors[ac[0]]; if (a.componentType === 5123 && a.type === 'VEC4') { const o = Buffer.alloc(a.count * 4); for (let i = 0; i < a.count * 4; i++) o[i] = Math.round(d.readUInt16LE((a.byteOffset || 0) + i * 2) / 65535 * 255); d = o; a.componentType = 5121; a.normalized = true; delete a.byteOffset; delete a.min; delete a.max; delete v.byteStride; } }
  v.byteOffset = off; v.byteLength = d.length; const pad = (4 - d.length % 4) % 4; parts.push(d, Buffer.alloc(pad)); off += d.length + pad; });
j.buffers[0].byteLength = off; let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]);
const h = Buffer.alloc(20), h2 = Buffer.alloc(8); h.writeUInt32LE(0x46546c67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + s.length + off, 8); h.writeUInt32LE(s.length, 12); h.writeUInt32LE(0x4e4f534a, 16); h2.writeUInt32LE(off, 0); h2.writeUInt32LE(0x004e4942, 4);
fs.writeFileSync(OUT, Buffer.concat([h, s, h2, ...parts])); console.log('PACK', b.length, '->', fs.statSync(OUT).size);
