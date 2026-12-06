// ot_fitcmp.mjs <hare-ride.glb> <otter-ride.glb> [out.json] : hare vs otter contact distances (mtb-bike/contact.mjs metrics:
// palm to grip centre, ToeBase to pedal top, Hips to saddle top), frame by frame on the same 30 fps grid.
// "on" = the frames where hare itself is on the contact (hand < 30 mm, foot < 65 mm, seat < 120 mm): max hare, max otter and
// the worst otter - hare difference (mm). "all" = every frame (off-contact frames follow hare's retargeted path).
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const { contacts } = await import(pathToFileURL(path.join(HERE, '..', '..', 'mtb-bike', 'contact.mjs')).href);
const [HF, OF, OUT] = process.argv.slice(2);
const H = (await contacts(HF)).out, O = (await contacts(OF)).out;
const LIM = { handL: 0.03, handR: 0.03, footL: 0.065, footR: 0.065, seat: 0.12 };
const res = {}, worst = {};
const mm = (x) => +(x * 1000).toFixed(1);
for (const clip of Object.keys(H)) {
  res[clip] = {};
  for (const k of Object.keys(LIM)) {
    const h = H[clip][k], o = O[clip][k], n = Math.min(h.length, o.length);
    let on = { n: 0, h: 0, o: 0, d: -1e9 }, all = { h: 0, o: 0, d: -1e9 };
    for (let i = 0; i < n; i++) {
      const d = o[i] - h[i];
      all.h = Math.max(all.h, h[i]); all.o = Math.max(all.o, o[i]); all.d = Math.max(all.d, d);
      if (h[i] < LIM[k]) { on.n++; on.h = Math.max(on.h, h[i]); on.o = Math.max(on.o, o[i]); if (d > on.d) on.d = d; }
    }
    res[clip][k] = { on: on.n ? { frames: on.n, hare: mm(on.h), otter: mm(on.o), worse: mm(on.d) } : null, all: { hare: mm(all.h), otter: mm(all.o), worse: mm(all.d) } };
    if (on.n && (!worst[k] || mm(on.d) > worst[k].worse)) worst[k] = { clip, hare: mm(on.h), otter: mm(on.o), worse: mm(on.d) };
  }
}
const rows = {};
for (const [c, r] of Object.entries(res)) rows[c] = Object.fromEntries(Object.entries(r).map(([k, v]) => [k, v.on ? `${v.on.hare}/${v.on.otter} (${v.on.worse >= 0 ? '+' : ''}${v.on.worse})` : `off ${v.all.hare}/${v.all.otter}`]));
console.table(rows);
console.log('WORST_ON_CONTACT', JSON.stringify(worst));
if (OUT) fs.writeFileSync(OUT, JSON.stringify({ perClip: res, worstOnContact: worst }, null, 1));
