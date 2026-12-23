// node hk_game.cjs <folder of a scratch copy of the site>   writes the six places into hp3.js and hp3world.js that take hp3-street.glb and hp3-forest.glb (what Coder 4 needs, word for word; it changes only the folder it is given)
const fs = require('fs'), path = require('path'), D = path.join(process.argv[2], 'sports/snow');
const edit = (f, L) => { let t = fs.readFileSync(path.join(D, f), 'utf8'); for (const [a, b] of L) { if (t.split(a).length !== 2) throw new Error(f + ' changed: ' + a.slice(0, 80)); t = t.replace(a, () => b); } fs.writeFileSync(path.join(D, f), t); };
edit('hp3.js', [["['trunk', 'hp3-trunk.glb', 'hp3-village.json', 'hp3-trunk']", "['trunk', 'hp3-trunk.glb', 'hp3-village.json', 'hp3-trunk'], ['street', 'hp3-street.glb', 'hp3-village.json', 'hp3-street'], ['forest', 'hp3-forest.glb', 'hp3-village.json', 'hp3-forest']"]]);
edit('hp3world.js', [
  ["['trunk', 'Trunk']]) if (o.kits && o.kits[k]) addSets(o.kits[k], n);", `['trunk', 'Trunk']]) if (o.kits && o.kits[k]) addSets(o.kits[k], n);
  // Blender G's village: the houses take the places written in the kit, and the trees keep away from them
  const ST = o.kits && o.kits.street; if (ST) { for (let i = LIST.length - 1; i >= 0; i--) if (/^Homes_/.test(LIST[i].o.name)) { root.remove(LIST[i].o); LIST.splice(i, 1); } houses.length = 0; const P = Object.entries(ST.info.pieces).filter(([, p]) => p.place && p.place.length); for (const [n, p] of P) if (/^home/.test(n)) for (const q of p.place) houses.push([q.s, q.d, p.max[2] - p.min[2], p.max[0] - p.min[0]]); addKit({ scene: ST.scene, info: { pieces: Object.fromEntries(P) } }, { name: 'Street' }); }`],
  ['  const kit = o.kit || forestKit();', `  const kit = o.kit || forestKit(), FO = o.kits && o.kits.forest;
  for (const K0 of [FO, ST]) if (K0) for (const n of [...K0.scene.children]) if (/^(spruce|forest_wall|lantern)/.test(n.name)) { const old = kit.getObjectByName(n.name); if (old) kit.remove(old); kit.add(n); }`],
  ['  const field = makeField(E, kit, items, { lod: { spruce: [16, 38, 80],', `  if (FO) { items.forEach((q, i) => { if (q.piece !== 'spruce') return; if (q.scale < 0.3) { q.piece = 'spruce_c'; q.scale *= 9.4 / 2.1; } else if (i % 2) q.piece = 'spruce_b'; });
    for (let s = 318; s < 584; s += 12.5) for (const sd of [-1, 1]) { const d = sd * (T.halfAll(s) + 46 + 5 * rng()); T.pos(s, d, pt); items.push({ piece: 'forest_wall', x: pt.x, y: T.ground(s, d) - 0.4, z: pt.z, yaw: T.heading(s), scale: 1.1 + 0.3 * rng(), s }); } }
  const field = makeField(E, kit, items, { lod: { spruce: [16, 38, 80], spruce_b: [16, 38, 80], spruce_c: [12, 30], forest_wall: [40, 90],`],
  ["pole: [], lantern: [],", "pole: [], lantern: [30],"], ["mesh(L, M.glow, 'LanternLight', 592, 926); }", "if (!ST) mesh(L, M.glow, 'LanternLight', 592, 926); }"]]);
console.log('hk_game: done in', D);
