// cmpcontact.mjs hare.glb rider.glb : worst contact distances on hare's contact frames (hand<30mm, foot<75mm, seat<115mm on hare)
import { contacts } from '../b-wt/blender/mtb-bike/contact.mjs';
const [hf, rf] = process.argv.slice(2);
const H = await contacts(hf), R = await contacts(rf);
const TH = { handL: 0.03, handR: 0.03, footL: 0.075, footR: 0.075, seat: 0.115 };
const worst = {}, rows = {};
for (const [clip, hr] of Object.entries(H.out)) {
  const rr = R.out[clip]; rows[clip] = {};
  for (const k of Object.keys(TH)) {
    let wh = 0, wr = 0, n = 0, at = -1;
    hr[k].forEach((v, i) => { if (v < TH[k]) { n++; wh = Math.max(wh, v); if (rr[k][i] > wr) { wr = rr[k][i]; at = i; } } });
    if (!n) continue;
    rows[clip][k] = `${(wr * 1000).toFixed(1)} / ${(wh * 1000).toFixed(1)} (${n}f)`;
    const g = k.replace(/[LR]$/, '');
    if (!worst[g] || wr > worst[g].rac) worst[g] = { rac: wr, clip, frame: at };
    worst[g].hareMax = Math.max(worst[g].hareMax || 0, wh);
  }
}
console.table(rows);
for (const [k, v] of Object.entries(worst)) console.log('WORST', k, 'raccoon', (v.rac * 1000).toFixed(1), 'mm at', v.clip, v.frame, '| hare worst', (v.hareMax * 1000).toFixed(1), 'mm');
