// inject.cjs orig.glb dec.glb face.json|- ready.json|- out.glb
// Writes the face keys and the "ready" clip into the shipped foxino-ride.glb without touching anything else:
//  - every bufferView that does not hold the body is copied as it is (its meshopt bytes too): the 19 clips, the images,
//    the skin, the bike's animation data stay byte-identical;
//  - the shared mesh views (POSITION, NORMAL, TEXCOORD_0, indices; JOINTS/WEIGHTS of the body) are rebuilt from the decoded
//    data with the body's new vertices and triangles appended and re-encoded with meshopt, losslessly (no filters);
//  - the 5 morph targets are sparse accessors (POSITION in quantised units, NORMAL deltas), plain views;
//  - the clip "ready" reuses stand's 61-sample time accessor and stand's 1-sample samplers for trick / mtb_bike / crank / pedals.
const fs = require('fs'), path = require('path');
const NM = process.env.NM || path.join(__dirname, '..', 'node_modules');
const { MeshoptEncoder, MeshoptDecoder } = require(path.join(NM, 'meshoptimizer'));
const { load, save } = require('./decode.cjs');
const [ORIG, DEC, FACE, READY, OUT] = process.argv.slice(2);
(async () => {
  await MeshoptEncoder.ready; await MeshoptDecoder.ready;
  const O = load(ORIG), D = load(DEC); const j = JSON.parse(JSON.stringify(O.j));
  const face = FACE !== '-' ? JSON.parse(fs.readFileSync(FACE)) : null;
  const ready = READY !== '-' ? JSON.parse(fs.readFileSync(READY)) : null;
  const CS = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const prim = j.meshes[0].primitives[0];
  // decoded bytes of an accessor (packed, stride = view stride)
  const decView = (vi) => { const v = D.j.bufferViews[vi]; return D.bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength); };
  const viewOut = {};   // view index -> {data (decoded bytes), stride, mode}
  const rebuild = (vi, edit) => {          // edit(accIndex, bytes) -> new bytes for that accessor's slice
    const v = j.bufferViews[vi], e = v.extensions.EXT_meshopt_compression, st = e.byteStride; const src = decView(vi);
    const accs = j.accessors.map((a, i) => [a, i]).filter(([a]) => a.bufferView === vi).sort((x, y) => (x[0].byteOffset || 0) - (y[0].byteOffset || 0));
    const parts = []; let off = 0;
    for (const [a, i] of accs) {
      const n = (e.mode === 'TRIANGLES' || e.mode === 'INDICES') ? a.count * st : a.count * st;
      let b = src.slice(a.byteOffset || 0, (a.byteOffset || 0) + n); b = edit(i, b) || b;
      a.byteOffset = off; parts.push(b); off += b.length;
      if (e.mode !== 'TRIANGLES' && e.mode !== 'INDICES') a.count = b.length / st; else a.count = b.length / CS[a.componentType];
    }
    viewOut[vi] = { data: Buffer.concat(parts), stride: st, mode: e.mode };
  };
  let NG = 0;
  if (face) {
    NG = face.NG; const NN = face.new.length; const pos = prim.attributes;
    const ui16 = (arr, k) => { const b = Buffer.alloc(arr.length * k * 2); arr.forEach((x, i) => x.forEach((y, c) => b.writeUInt16LE(y, (i * k + c) * 2))); return b; };
    rebuild(j.accessors[pos.POSITION].bufferView, (i, b) => {
      if (i !== pos.POSITION) return; const nb = Buffer.alloc(NN * 8); face.new.forEach((v, k) => v.q.forEach((y, c) => { if (y < 0 || y > 65535) throw 'pos range'; nb.writeUInt16LE(y, k * 8 + c * 2); }));
      return Buffer.concat([b, nb]); });
    rebuild(j.accessors[pos.NORMAL].bufferView, (i, b) => {
      if (i !== pos.NORMAL) return; const nb = Buffer.alloc(NN * 4); face.new.forEach((v, k) => v.n.forEach((y, c) => nb.writeInt8(y, k * 4 + c))); return Buffer.concat([b, nb]); });
    rebuild(j.accessors[pos.TEXCOORD_0].bufferView, (i, b) => {
      if (i !== pos.TEXCOORD_0) return; const nb = Buffer.alloc(NN * 4); face.new.forEach((v, k) => v.uv.forEach((y, c) => nb.writeUInt16LE(y, k * 4 + c * 2))); return Buffer.concat([b, nb]); });
    rebuild(j.accessors[pos.JOINTS_0].bufferView, (i, b) => {
      b = Buffer.from(b); for (const [gv, jj] of face.weights) jj.forEach((y, c) => b.writeUInt8(y, gv * 4 + c));
      const nb = Buffer.alloc(NN * 4); face.new.forEach((v, k) => v.j.forEach((y, c) => nb.writeUInt8(y, k * 4 + c))); return Buffer.concat([b, nb]); });
    rebuild(j.accessors[pos.WEIGHTS_0].bufferView, (i, b) => {
      b = Buffer.from(b); for (const [gv, , ww] of face.weights) ww.forEach((y, c) => b.writeUInt8(y, gv * 4 + c));
      const nb = Buffer.alloc(NN * 4); face.new.forEach((v, k) => v.w.forEach((y, c) => nb.writeUInt8(y, k * 4 + c))); return Buffer.concat([b, nb]); });
    rebuild(j.accessors[prim.indices].bufferView, (i, b) => {
      if (i !== prim.indices) return; const a = j.accessors[i]; if (a.componentType !== 5123) throw 'idx type';
      const nb = Buffer.alloc(face.faces.length * 6); face.faces.forEach((f, k) => f.forEach((y, c) => nb.writeUInt16LE(y, (k * 3 + c) * 2))); return Buffer.concat([b, nb]); });
    // POSITION min/max
    const pa = j.accessors[pos.POSITION]; const pb = viewOut[pa.bufferView].data; const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
    for (let k = 0; k < pa.count; k++) for (let c = 0; c < 3; c++) { const y = pb.readUInt16LE(pa.byteOffset + k * 8 + c * 2); mn[c] = Math.min(mn[c], y); mx[c] = Math.max(mx[c], y); }
    pa.min = mn; pa.max = mx;
  }
  // ---- assemble the binary: copied views + rebuilt views (meshopt) + new plain views ---------------------------------
  const parts = []; let off = 0; const add = (b) => { const pad = (4 - off % 4) % 4; if (pad) { parts.push(Buffer.alloc(pad)); off += pad; } const o = off; parts.push(b); off += b.length; return o; };
  let foff = 0;   // fallback buffer layout
  j.bufferViews.forEach((v, vi) => {
    const e = v.extensions && v.extensions.EXT_meshopt_compression;
    if (viewOut[vi]) {
      const { data, stride, mode } = viewOut[vi]; const count = data.length / stride;
      const enc = MeshoptEncoder.encodeGltfBuffer(new Uint8Array(data.buffer, data.byteOffset, data.length), count, stride, mode);
      // lossless check
      const chk = new Uint8Array(count * stride); MeshoptDecoder.decodeGltfBuffer(chk, count, stride, enc, mode, 'NONE');
      if (!Buffer.from(chk).equals(data)) throw 'meshopt round trip ' + vi;
      e.byteOffset = add(Buffer.from(enc)); e.byteLength = enc.length; e.count = count; delete e.filter;
      v.byteLength = data.length; v.byteOffset = foff; foff += Math.ceil(data.length / 4) * 4;
    } else if (e) {
      const b = O.bin.slice(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength); e.byteOffset = add(b);
      v.byteOffset = foff; foff += Math.ceil(v.byteLength / 4) * 4;
    } else {
      const b = O.bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength); v.byteOffset = add(b);
    }
  });
  const plainView = (b) => { const o = add(b); j.bufferViews.push({ buffer: 0, byteOffset: o, byteLength: b.length }); return j.bufferViews.length - 1; };
  // ---- morph targets (sparse) ------------------------------------------------------------------------------------
  let added = 0;
  if (face) {
    const NV = j.accessors[prim.attributes.POSITION].count; prim.targets = [];
    const sparse = (idx, vals, isPos) => {
      const ib = Buffer.alloc(idx.length * 2); idx.forEach((x, k) => ib.writeUInt16LE(x, k * 2));
      const vb = Buffer.alloc(idx.length * 12); vals.forEach((x, k) => x.forEach((y, c) => vb.writeFloatLE(y, k * 12 + c * 4)));
      const mn = [0, 0, 0], mx = [0, 0, 0]; for (let k = 0; k < idx.length; k++) for (let c = 0; c < 3; c++) { const y = vb.readFloatLE(k * 12 + c * 4); mn[c] = Math.min(mn[c], y); mx[c] = Math.max(mx[c], y); }
      const a = { componentType: 5126, count: NV, type: 'VEC3', sparse: { count: idx.length, indices: { bufferView: plainView(ib), componentType: 5123 }, values: { bufferView: plainView(vb) } } };
      if (isPos) { a.min = mn; a.max = mx; }
      j.accessors.push(a); added += ib.length + vb.length; return j.accessors.length - 1;
    };
    for (const k of face.keys) {
      const t = face.targets[k]; const idx = [...t.idx], dp = [...t.dp], dn = [...t.dn];
      t.new_dp.forEach((d, q) => { const n = t.new_dn[q]; if (Math.max(...d.map(Math.abs)) > 1e-3 || Math.max(...n.map(Math.abs)) > 2e-3) { idx.push(NG + q); dp.push(d); dn.push(n); } });
      // the sparse accessor wants rising indices
      const ord = idx.map((x, q) => q).sort((x, y) => idx[x] - idx[y]);
      prim.targets.push({ POSITION: sparse(ord.map(q => idx[q]), ord.map(q => dp[q]), true), NORMAL: sparse(ord.map(q => idx[q]), ord.map(q => dn[q]), false) });
    }
    j.meshes[0].weights = face.keys.map(() => 0); j.meshes[0].extras = Object.assign({}, j.meshes[0].extras, { targetNames: face.keys });
  }
  // ---- the "ready" clip --------------------------------------------------------------------------------------------
  if (ready) {
    const st = j.animations.find(a => a.name === 'stand'); const nodeIdx = Object.fromEntries(j.nodes.map((n, i) => [n.name, i]));
    const hips = nodeIdx['mixamorig:Hips']; const F = ready.frames.length;
    const hipCh = st.channels.find(c => c.target.node === hips && c.target.path === 'translation');
    const tIn = st.samplers[hipCh.sampler].input; if (j.accessors[tIn].count !== F) throw 'stand time count';
    const an = { name: 'ready', channels: [], samplers: [] };
    const fb = Buffer.alloc(F * 12); ready.frames.forEach((fr, k) => fr.hips_t.forEach((y, c) => fb.writeFloatLE(y, k * 12 + c * 4)));
    const vh = plainView(fb); j.accessors.push({ bufferView: vh, componentType: 5126, count: F, type: 'VEC3' }); const accH = j.accessors.length - 1;
    const qb = Buffer.alloc(F * 8 * ready.bones.length); const accQ = {};
    ready.bones.forEach((b, bi) => ready.frames.forEach((fr, k) => fr.rot[b].forEach((y, c) => qb.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(y * 32767))), (bi * F + k) * 8 + c * 2))));
    const vq = plainView(qb);
    ready.bones.forEach((b, bi) => { j.accessors.push({ bufferView: vq, byteOffset: bi * F * 8, componentType: 5122, normalized: true, count: F, type: 'VEC4' }); accQ['mixamorig:' + b] = j.accessors.length - 1; });
    for (const c of st.channels) {
      const nm = j.nodes[c.target.node].name; const s = st.samplers[c.sampler]; let samp;
      if (nm === 'mixamorig:Hips' && c.target.path === 'translation') samp = { input: tIn, output: accH };
      else if (accQ[nm] !== undefined && c.target.path === 'rotation') samp = { input: tIn, output: accQ[nm] };
      else if (['trick', 'mtb_bike', 'crank', 'pedal_L', 'pedal_R'].includes(nm)) samp = { input: s.input, output: s.output };     // stand's coasting values
      else throw 'unexpected channel ' + nm;
      if (s.interpolation) samp.interpolation = s.interpolation;
      an.samplers.push(samp); an.channels.push({ sampler: an.samplers.length - 1, target: { node: c.target.node, path: c.target.path } });
    }
    j.animations.push(an); added += fb.length + qb.length;
  }
  const bin = Buffer.concat(parts); j.buffers[0].byteLength = bin.length; j.buffers[1].byteLength = foff;
  save(OUT, j, bin);
  console.log('INJECT', OUT, fs.statSync(OUT).size, 'bytes (was', fs.statSync(ORIG).size + ')', 'new plain data', added);
})().catch(e => { console.error('INJECT FAILED', e); process.exit(1); });
