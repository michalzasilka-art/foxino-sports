// course.cjs: writes the course of the new Paddling as numbers for Blender (course.json beside this file). The one source is sports/snow/pd2course.js. node blender/paddling2/course.cjs
const fs = require('fs'), path = require('path'), os = require('os'), { pathToFileURL } = require('url');
(async () => {
  const t = path.join(os.tmpdir(), `pd2course-${process.pid}.mjs`); fs.copyFileSync(path.join(__dirname, '../../sports/snow/pd2course.js'), t); const C = await import(pathToFileURL(t)); fs.unlinkSync(t); const r = (v, n = 3) => +v.toFixed(n), rows = [];
  for (let s = -100; s <= 660; s += 4) { const p = C.at(s, 0, {}); rows.push([s, r(p.x), r(p.z), r(p.a, 4), r(C.shoreL(s)), r(C.shoreR(s)), r(C.rough(s), 2)]); }
  fs.writeFileSync(path.join(__dirname, 'course.json'), JSON.stringify({ about: 'game metres: +z ahead, +x LEFT as he sees it, y up, water at y 0. glTF is the same system: what is exported with +Y up lands at the same numbers; game (x, y, z) = Blender (x, -z, y)', cols: ['s', 'x', 'z', 'a (way it points, radians, > 0 = left)', 'left shore (metres from the middle)', 'right shore', 'roughness'], L: C.L, lanes: C.LANES, marks: C.MARKS, parts: C.PARTS, rapid: C.RAPID, calve: C.CALVE, duel: C.DUEL, sprint: C.SPRINT, rows }).replace(/\],\[/g, '],\n['));
  console.log('course.json', rows.length, 'rows');
})();
