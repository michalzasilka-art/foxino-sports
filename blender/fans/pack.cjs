// node pack.cjs <folder of atlas.py>   puts the sheets and their table into sports/toy/crowd/ and builds toycrowd2.js (the seats' part comes word for word from toycrowd.js, the people are toycrowd2.src.js)
const fs = require('fs'), path = require('path'), IN = process.argv[2], OUT = path.resolve(__dirname, '../../sports/toy/crowd'), F = { v: 2, low: false };
for (const s of ['summer', 'winter']) {
  const f = path.join(IN, s + '.json'); if (!fs.existsSync(f)) continue; F[s] = JSON.parse(fs.readFileSync(f));
  for (const n of ['a', 'b', 'a-low', 'b-low']) { const p = path.join(IN, `${s}-${n}.webp`); if (!fs.existsSync(p)) continue; fs.copyFileSync(p, path.join(OUT, `${s}-${n}.webp`)); console.log(s, n, (fs.statSync(p).size / 1024) | 0, 'KB'); if (n === 'a-low') F.low = true; } }
if (F.summer || F.winter) fs.writeFileSync(path.join(OUT, 'fansdata.js'), '// made by blender/fans/pack.cjs: where each piece lies on the sheets [x, y, width, height in pixels], and what belongs together\nexport const FANS = ' + JSON.stringify(F) + ';\n');
const old = fs.readFileSync(path.join(OUT, 'toycrowd.js'), 'utf8').replace(/\r\n/g, '\n'), cut = (a, b) => { const i = old.indexOf(a), j = old.indexOf(b, i); if (i < 0 || j < 0) throw new Error(a); return old.slice(i, j).trimEnd(); };
const colors = cut('// ---------- colours.', '// ---------- seats:').replace(/const SKIN = .*?LEGS = /, 'const LEGS = '), src = fs.readFileSync(path.join(__dirname, 'toycrowd2.src.js'), 'utf8').replace(/\r\n/g, '\n');
fs.writeFileSync(path.join(OUT, 'toycrowd2.js'), src.replace('/*COLORS*/', () => colors).replace('/*SEATS*/', () => cut('// ---------- seats:', '// ---------- the people').replace('u: t / all, team: typeof', 'u: t / all, row: r, team: typeof')).replace('/*HALL*/', () => cut('// a dark hall:', 'export function makeCrowd')));
for (const n of ['fansdata.js', 'toycrowd2.js']) console.log(n, (fs.statSync(path.join(OUT, n)).size / 1024) | 0, 'KB');
