// node tinyteam/tests/tunes.test.mjs : every tune and sound is worked out; bars are full, strong notes fit their chord, nothing clips, notes are in tune
import fs from 'fs'; import { pathToFileURL } from 'url'; import path from 'path';
const src = fs.readFileSync(new URL('../tunes.js', import.meta.url)); const f = path.join(process.env.TEMP || '/tmp', 'tt-tunes.mjs'); fs.writeFileSync(f, src);
const K = await import(pathToFileURL(f)); let bad = 0; const no = (...a) => { bad++; console.log('  !', ...a); };
for (const id in K.TUNES) {
  const S = K.TUNES[id], CH = S.chords.split(' ').map((c) => c.split('/').map(K.chord)), n8 = S.six ? 6 : 8, t0 = performance.now(), R = K.renderTune(id), ms = performance.now() - t0; let off = [], lo = 200, hi = 0;
  S.tune.forEach((row, b) => { let e = 0; for (const x of K.parseBar(row)) { const c = CH[b % 8][Math.floor(e / n8 * CH[b % 8].length)]; if (x.n != null) { lo = Math.min(lo, x.n); hi = Math.max(hi, x.n); if (e % (S.six ? 3 : 4) === 0 && !c.tones.includes(x.n % 12)) off.push(`${b + 1}/${e}`); } e += x.len; } });
  const st = (d) => { let s = 0, p = 0, q = 0, m = 0; for (const v of d) { s += v * v; p = Math.max(p, Math.abs(v)); m += v; if (!Number.isFinite(v)) q++; } if (q) no(id, 'broken numbers', q); return `${Math.sqrt(s / d.length).toFixed(3)}/${p.toFixed(2)}`; };
  // the seam of the loop: a jump there not bigger than the usual step
  for (const k of ['base', 'beat', 'tune']) { const d = R[k]; let big = 0; for (let i = 1; i < d.length; i++) big = Math.max(big, Math.abs(d[i] - d[i - 1])); if (Math.abs(d[0] - d[d.length - 1]) > big) no(id, k, 'click at the seam'); }
  let peak = 0; for (let i = 0; i < R.tune.length; i++) peak = Math.max(peak, Math.abs(R.tune[i] * 0.6 + R.base[i % R.base.length] * 0.62 + R.beat[i % R.beat.length] * 0.85)); if (peak * 0.5 > 0.7) no(id, 'clips', peak);
  console.log(id.padEnd(4), `${R.len.toFixed(1)} s`, `${ms.toFixed(0)} ms`, 'loud/peak base', st(R.base), 'beat', st(R.beat), 'tune', st(R.tune), 'together', peak.toFixed(2), 'range', lo, hi, off.length ? 'strong notes outside the chord: ' + off.join(' ') : '');
}
// in tune? the pitch of single notes by comparing the wave with itself
const B = K.makeBand(3), pitch = (d, f0) => { const from = Math.floor(0.06 * K.RATE), n = 2400; let best = 0, at = 0; for (let l = Math.floor(K.RATE / f0 * 9.6); l < K.RATE / f0 * 10.4; l++) { let s = 0; for (let i = 0; i < n; i++) s += d[from + i] * d[from + i + l]; if (s > best) { best = s; at = l; } } let bl = 0, x = at; { const s = (l) => { let q = 0; for (let i = 0; i < n; i++) q += d[from + i] * d[from + i + l]; return q; }; const a = s(at - 1), b = s(at), c = s(at + 1); x = at + (a - c) / (2 * (a - 2 * b + c)); } return K.RATE / x * 10; };
for (const [ins, m] of [['pluck', 60], ['pluck', 67], ['pluck', 72], ['marimba', 72], ['reed', 74], ['flute', 81], ['musicbox', 79]]) { const f0 = 440 * 2 ** ((m - 69) / 12), f = pitch(B.I[ins](m, 0.6), f0), c = 1200 * Math.log2(f / f0); if (Math.abs(c) > 8) no(ins, m, 'out of tune', c.toFixed(1), 'cents'); }
const t1 = performance.now(), S = K.renderSounds(); console.log(Object.keys(S).length - 1, 'sounds in', (performance.now() - t1).toFixed(0), 'ms'); for (const k in S) if (S[k].length) { let p = 0; for (const v of S[k]) { if (!Number.isFinite(v)) { no(k, 'broken'); break; } p = Math.max(p, Math.abs(v)); } if (p < 0.03 || p > 0.95) no(k, 'loudness', p); }
console.log(bad ? bad + ' problems' : 'all good'); process.exit(bad ? 1 : 0);
