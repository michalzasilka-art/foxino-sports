// contact_table.mjs <hare-ride.glb> <panda-ride.glb> [out.json]
// The brief's contact numbers for both riders, measured the same way (blender/mtb-bike/contact.mjs: palm centre to grip centre,
// ToeBase to pedal top centre, Hips to saddle top; each file's own bike points from measure.mjs, 30 samples per second).
// Contact frames are hare's: a hand / foot counts where hare's is on its grip / pedal (hare's distance under ON[k]);
// the seat counts where hare sits (hare's hips within SEAT_ON of its saddle top). Worst over all contact frames of all clips.
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const { contacts } = await import(pathToFileURL(path.resolve(HERE, '../../mtb-bike/contact.mjs')).href);
const ON = { handL: 0.035, handR: 0.035, footL: 0.075, footR: 0.075, seat: 0.115 };
const [HARE, MINE, OUT] = process.argv.slice(2);
const H = await contacts(HARE), M = await contacts(MINE);
const table = {}, perClip = {};
for (const k of Object.keys(ON)) table[k] = { hare_mm: 0, panda_mm: 0, worse_mm: -1e9, frames: 0, at: '', hare_at: '' };
for (const [clip, rh] of Object.entries(H.out)) {
  const rm = M.out[clip]; if (!rm) throw new Error('missing clip ' + clip);
  perClip[clip] = {};
  for (const k of Object.keys(ON)) {
    let wh = 0, wm = 0, n = 0;
    rh[k].forEach((h, i) => { if (h > ON[k]) return; const m = rm[k][i]; n++; wh = Math.max(wh, h); wm = Math.max(wm, m);
      const T = table[k]; T.frames++; if (h > T.hare_mm / 1000) { T.hare_mm = h * 1000; T.hare_at = `${clip}#${i}`; } if (m > T.panda_mm / 1000) { T.panda_mm = m * 1000; T.at = `${clip}#${i}`; } T.worse_mm = Math.max(T.worse_mm, (m - h) * 1000); });
    perClip[clip][k] = n ? `${(wm * 1000).toFixed(1)} / h ${(wh * 1000).toFixed(1)} (${n})` : '-';
  }
}
for (const T of Object.values(table)) for (const q of ['hare_mm', 'panda_mm', 'worse_mm']) T[q] = +T[q].toFixed(1);
console.table(perClip);
console.table(table);
if (OUT) fs.writeFileSync(OUT, JSON.stringify({ on_m: ON, table, perClip, scale: { hare: H.scale, panda: M.scale } }, null, 1));
