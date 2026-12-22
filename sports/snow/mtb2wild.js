// THE WILD FOREST of the Mountain Bike (Blender C, 22 Dec 2026). models/mtb2/wild-kit.glb + the rules how trunks, race tape, roots and banks follow the trail.
// mtb2world.js uses it only when the wild kit has arrived (hookup.cjs puts the few lines in); without it everything stays as it was.
//   const wild = wildForest({ T, C, kitGeo, LOW });     null when the kit is not there     wild.fill(PIECES, kitGeo)   puts the wild pieces in (old names where one takes over an old job)
//   wild.wood(a, b, sides, x, row, walls)   the rows of trunks     wild.feet(..)   what grows between them     wild.dress(layout, tools)   tape, bank, roots, stones on the trail
//   wild.lump(s, side)                      how high the bank of earth is there (x C.trail.border.height)      wild.shade(piece)           [radius, height, k] for the kit's shade
// Steps: Q.at = [m, m, ..]: from there on the next simpler version is drawn; after the last one the piece is gone (or stays, when it has a flat front, Q.face = that version).

const cl = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t, sst = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const hash = (n) => { const x = Math.sin(n * 12.9898 + 4.1414) * 43758.5453; return x - Math.floor(x); };   // (the same place looks the same on every phone)

// name in the game: [piece, versions, steps on High, steps on Low (it begins at version 1), what kind of thing, room it needs]
const TREE = [[4, 8.5, 13.5, 26, 42], [8.5, 19.5, 35]], SMALL = [[4, 11, 28], [0, 8, 22]], MID = [[4.5, 12, 42], [0, 9, 32]];
// giants: High = near, near_LOD1 (a fine trunk; the crown high above the picture is simple), LOD1, 2, 3, 4; Low = near_LOD1, LOD2, 3, 4. Version 0 (1,780 triangles) is for close pictures only
const G = { m: 'leaf', trunk: 0.55, from: 7, top: 17.4, face: 4, tree: true, sh: [2, 13, 0.45] };
export const TABLE = {
  giant: ['forest_giant_01', 5, TREE, { ...G, crown: 3.2 }], giant2: ['forest_giant_02', 5, TREE, { ...G, crown: 2.8, from: 7.6, top: 18.4 }], giantL: ['forest_giant_lean_01', 5, TREE, { ...G, crown: 4.1 }],
  snag: ['forest_snag_01', 4, [[6, 15, 30, 70], [0, 11, 24, 60]], { m: 'wood', trunk: 0.5, crown: 1.7, from: 2.2, top: 6.8, sh: [0.5, 6] }],
  stump: ['forest_torn_stump_01', 3, MID, { m: 'wood', trunk: 0.75, crown: 0.75, from: 0, top: 1.4, sh: [0.8, 0.9] }],
  plate: ['forest_root_plate_01', 3, [[7, 18, 90], [0, 12, 70]], { m: 'wood', trunk: 1.6, crown: 1.6, from: 0, top: 2.9, sh: [1.4, 1.8] }], dead: ['forest_deadfall_01', 3, MID, { m: 'wood', trunk: 0.8, crown: 0.8, from: 0, top: 1.1 }],
  crag: ['forest_crag_01', 3, MID, { m: 'stone', trunk: 0.75, crown: 0.75, from: 0, top: 0.95, sh: [0.8, 0.7] }], rock: ['forest_crag_02', 3, MID, { m: 'stone', trunk: 0.8, crown: 0.8, from: 0, top: 0.99, sh: [0.9, 1] }],
  fern: ['forest_wild_fern_01', 3, SMALL, { m: 'small', trunk: 0.45, crown: 0.45, from: 0, top: 0.5, lay: true }], bramble: ['forest_bramble_01', 3, SMALL, { m: 'small', trunk: 0.6, crown: 0.6, from: 0, top: 0.95, lay: true }],
  hang: ['forest_bank_grass_01', 3, SMALL, { m: 'small', trunk: 0.1, crown: 0.1, from: 0, top: 0.3, lay: true }], bankroot: ['forest_bank_roots_01', 3, SMALL, { m: 'wood', trunk: 0.1, crown: 0.1, from: 0, top: 0.5, lay: true }],
  berm: ['forest_berm_wall_01', 3, [[4, 10.5, 150], [0, 5, 110]], { m: 'wood', cull: 3.3, flat: true, back: -1.8 }], bermlog: ['forest_berm_wall_02', 3, [[4, 10.5, 150], [0, 5, 110]], { m: 'wood', cull: 3.3, flat: true, back: -1.8 }],
  root: ['forest_cross_roots_01', 3, MID, { m: 'wood', flat: true }], root2: ['forest_cross_roots_02', 3, MID, { m: 'wood', flat: true }], flat: ['forest_trail_stones_01', 3, SMALL, { m: 'stone', flat: true }],
  clods: ['forest_clods_01', 3, SMALL, { m: 'wood', flat: true }], leaves: ['forest_litter_01', 3, SMALL, { m: 'toy', flat: true }],
  tape: ['forest_tape_01', 3, [[7, 18, 75], [0, 12, 60]], { m: 'tape', flat: true }], stake: ['forest_stake_01', 3, [[6, 14, 60], [0, 10, 45]], { m: 'wood', flat: true }] };

// the falling tree itself is played by mtb2big.js. It stands this far beside the middle of the trail (B.tree.d there), so its stump is seen on an upright phone from 30 m on; the forest keeps free what it needs
const FALL_D = 6.2;

export function wildForest({ T, C, kitGeo: has, LOW }) {
  if (!has('forest_giant_01')) return null;
  const fill = (PIECES, kitGeo) => { for (const p in TABLE) { const [n, v, at, q] = TABLE[p], g = [], near = q.tree; if (near) for (const e of LOW ? ['_LOD1'] : ['', '_LOD1']) g.push(kitGeo(n.replace('giant_', 'giant_near_') + e)); for (let l = near ? (LOW ? 2 : 1) : LOW ? 1 : 0; l < v; l++) g.push(kitGeo(n + (l ? '_LOD' + l : ''))); let st = near ? at[+LOW] : LOW ? at[1].slice(1) : at[0]; if (q.back) { g.unshift(g[g.length - 1]); st = [q.back, ...st]; }   // (back: a long piece whose origin lies that far behind the lens is out of the picture: the simplest version will do)
   
    PIECES[p] = { trunk: 0.1, crown: 0.1, from: 0, top: 0.05, ...q, g, at: st, tree: !!q.tree, face: q.face ? g.length - 1 : 0, small: !!q.flat }; }
    for (const g of PIECES.tape.g) { const N = g.attributes.normal, I = g.index, keep = []; for (let i = 0; i < I.count; i += 3) if (N.getZ(I.getX(i)) > 0) keep.push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); g.setIndex(keep); } };   // (the tape's material shows both sides: the back half is not needed)   // (Low never draws version 0)
  const B = C.trail.border, hw = T.hw, LR = [-1, 1];
  // the bank of earth: higher in the woods, low at ramps, landings, forks and where a deck begins
  const calm = (s, m = 6, after = 8) => { if (T.spread(s - m) > 0 || T.spread(s + m) > 0) return false; for (const V of C.voids) if (s > V.s0 - m && s < V.s1 + m) return false; for (const D of C.decks) if (s > D.s0 - m && s < D.s1 + m) return false; for (const F of C.features) if (F.kind !== 'rollers' && s > F.s0 - m && s < F.s1 + (F.kind === 'landing' ? after : m)) return false; return !(s > C.log.s0 - m && s < C.log.s1 + m); };
  const calmK = (s, after = 8) => { let n = 0; for (const q of [-4, 0, 4]) n += calm(s + q, 4, after) ? 1 : 0; return n / 3; };
  // the outer side of a banked bend: a cut wall of earth, 1.2 m high (forest_berm_wall in front of the bank). 0 .. 1: how much of it stands at s
  const BERM_H = 1.13, bermK = (s, sd) => { const b = T.bank(s) * sd; return b > 0.35 ? sst(0.35, 0.8, b) * calmK(s, -3) : 0; };
  const lump = (s, sd) => { const w = 0.5 + 0.5 * Math.sin(s * 0.93 + sd * 2) * Math.sin(s * 0.37 + sd), low = 0.62 + 0.6 * w, high = 1.15 + 0.85 * w; const k = bermK(s, sd); return mix(mix(low, high, calmK(s)), BERM_H / B.height, k); };
  const BP = [[0, 0], [0.1, 0.62], [0.3, 0.95], [0.5, 1], [0.7, 0.95], [0.9, 0.62], [1, -0.1]];   // (the profile of the bank in mtb2world.js)
  const bankY = (s, sd, q) => { let y = 0; for (let i = 1; i < BP.length; i++) if (q <= BP[i][0]) { const [a, u] = BP[i - 1], [b, v] = BP[i]; y = mix(u, v, (q - a) / (b - a)); break; } return T.ride(s, sd * hw(s), false, true) + y * B.height * lump(s, sd); };
  const bankD = (s, sd, q) => sd * (hw(s) + q * B.width), up = (s, d, y) => y - T.ground(s, d) + 0.06;   // (a piece in the layout stands on T.ground - 0.06 + up)
  const pt = {}, at = (s, d, y) => { T.pos(s, d, pt); return [pt.x, y, pt.z]; };

  return { TALL: 'giant', lump, fill, treeAt: () => ({ s: C.moments.tree.s, d: (C.moments.tree.d || FALL_D) * C.moments.tree.side }),
    shade: (Q, k) => (Q.sh ? [Q.sh[0] * k, Q.sh[1] * k, Q.sh[2]] : null),
    // rows of trunks: the first one close to the bank, bare up to 7 m; then two more, then giants and dark pines, then the forest wall
    wood(a, b, sides, x, row, walls) { const e = x.e || 0, by = x.birch ? ['giant', 'giant2', 'birch', 'giant'] : ['giant', 'giant2', 'giant', 'giant2', 'giant'];
      row(a, b, sides, 5.7, by, e + 0.12, e + 0.6, 1.04, 9); row(a, b, sides, 58, ['giantL'], e + 1.1, e + 1.5, 1, 9, -90); row(a, b, sides, 5.2, by, e + 2.1, e + 3.6, 1.12, 6); row(a, b, sides, 5.4, ['giant', 'pine', 'giant2', 'giant'], e + 5.2, e + 7.6, 1.25, 4); walls(a, b, sides, e + 11.4, 1.45); },
    // between the trunks: ferns and thorns, broken things now and then
    feet(a, b, sides, every, row, thin, list) { if (list.includes('stump')) { row(a, b, sides, 17 * thin, ['stump'], 0.15, 0.8, 1, 3); row(a, b, sides, 24 * thin, ['snag'], 1.6, 3.2, 1, 5); row(a, b, sides, 34 * thin, ['dead'], 1.6, 3.4, 1, 5); row(a, b, sides, 70, ['plate'], 1.1, 2.2, 1, 9, 30); return; }
      row(a, b, sides, every * thin * 1.15, ['fern', 'fern', 'crag', 'fern', 'bramble', 'fern', 'fern', 'rock', 'fern'], 0.05, 1.5, 1.12, 3); },
    // everything that follows the trail itself. layout = the list; tools: wet(s, d, r)
    dress(layout, { wet }) { const thin = LOW ? 1.7 : 1, end = C.finish.s - 6, clear = (s) => !T.inVoid(s) && !T.deck(s, 1) && !(s > C.log.s0 - 5 && s < C.log.s1 + 5);
      // race tape: on the outside of every bend and on two stretches of five elsewhere. A stake every 2.9 m on the back of the bank, a tape from knot to knot
      const wantTape = (s, sd) => { if (s < 24 || s > end || !clear(s) || (sd === C.moments.tree.side && Math.abs(s - C.moments.tree.s) < 3.4) || T.spread(s) > 0.02 && T.spread(s) < 0.98) return false; const b = T.heading(s + 7) - T.heading(s - 7); if (Math.abs(b) > 0.12) return (b > 0 ? 1 : -1) === sd; return hash(Math.floor(s / 29) + sd * 50) < 0.45; };
      const L = 2.9, KH = 0.92, stake = (s, sd) => { const d = sd * (T.halfAll(s) - 0.24 + 0.06 * Math.sin(s * 5)), w = T.spread(s), y = (w > 0 ? T.ground(s, d) + B.height * 0.7 : bankY(s, sd, (Math.abs(d) - hw(s)) / B.width)) - 0.02, p = at(s, d, y), h = s * 7.3 + sd, t = 0.09; return { s, d, p, tx: Math.sin(h) * t, tz: Math.cos(h * 1.7) * t }; };
      for (const sd of LR) { let last = null; for (let s = 24; s < end; s += L) { const S = wantTape(s, sd) && !wet(s, sd * (T.halfAll(s) + 0.3), 0.3) ? stake(s, sd) : null; if (S) { layout.push({ piece: 'stake', s, d: S.d, pole: [...S.p, S.tx, S.tz, s * 2.3] });
        if (last) layout.push({ piece: 'tape', s: s - L / 2, d: S.d, knots: [last.p[0] + last.tx * KH, last.p[1] + KH, last.p[2] + last.tz * KH, S.p[0] + S.tx * KH, S.p[1] + KH, S.p[2] + S.tz * KH] }); } last = S; } }
      // the walls of the berms: pieces of about 3 m from knot to knot along the edge of the ridden width, shorter where the trail tilts. Every third one is held by logs
      const edge = (s, sd) => at(s, sd * (hw(s) - 0.02), T.ride(s, sd * hw(s), false, true)), walled = (s, sd) => bermK(s, sd) > 0.97 && clear(s); let nWall = 0;
      const wall = (a, b, sd) => { const p = edge(a, sd), q = edge(b, sd), m = edge((a + b) / 2, sd); if (b - a > 1.7 && Math.abs((p[1] + q[1]) / 2 - m[1]) > 0.09) { wall(a, (a + b) / 2, sd); wall((a + b) / 2, b, sd); return; } layout.push({ piece: nWall++ % 3 === 1 && b - a > 2 ? 'bermlog' : 'berm', s: (a + b) / 2, d: sd * hw(a), knots: sd < 0 ? [...p, ...q] : [...q, ...p] }); };
      for (const sd of LR) { let a = null; for (let s = 18; s < end; s += 0.25) { const w = walled(s, sd); if (w && a == null) a = s; if (!w && a != null) { const b = s - 0.25, n = Math.round((b - a) / 3); for (let i = 0; i < n; i++) wall(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, sd);
        for (let q = a + 0.4, i = 0; q < b - 0.3; q += (0.8 + 0.9 * hash(q + sd)) * thin, i++) layout.push({ piece: ['clods', 'flat', 'clods', 'leaves'][i % 4], s: q, d: sd * (hw(q) - 0.30 - 0.45 * hash(q + 1)), on: 0.004, yaw: hash(q + 2) * 6.28, scale: +(0.65 + 0.4 * hash(q + 3)).toFixed(3) }); a = null; } } }   // (what fell out of the wall lies at its foot)
      // the bank: roots stick out of its face, grass hangs over its edge
      for (const sd of LR) { for (let s = 20 + sd; s < end; s += (5 + 3 * hash(s)) * thin) if (calm(s, 3) && clear(s) && bermK(s, sd) < 0.5) { const d = bankD(s, sd, 0.2), k = cl(B.height * lump(s, sd) / 0.62, 0.62, 1.1); layout.push({ piece: 'bankroot', s, d, up: up(s, d, bankY(s, sd, 0.45) - 0.50 * k), turn: (hash(s + 3) - 0.5) * 24, scale: +k.toFixed(3) }); }
        for (let s = 18; s < end; s += (1.9 + 1.5 * hash(s + sd)) * thin) if (clear(s) && !(T.spread(s) > 0 && T.spread(s) < 0.98)) { if (bermK(s, sd) > 0.9) { const d = bankD(s, sd, 0.16); layout.push({ piece: 'hang', s, d, up: up(s, d, T.ride(s, sd * hw(s), false, true) + 1.19), turn: (hash(s + 7) - 0.5) * 50, scale: +(0.9 + 0.5 * hash(s + 9)).toFixed(3) }); continue; } const w = T.spread(s) > 0, d = w ? sd * (T.halfAll(s) - 0.3) : bankD(s, sd, 0.62); layout.push({ piece: 'hang', s, d, up: up(s, d, w ? T.ground(s, d) + B.height * 0.6 : bankY(s, sd, 0.62) - 0.03), turn: (hash(s + 7) - 0.5) * 50, scale: +(0.85 + 0.5 * hash(s + 9)).toFixed(3) }); } }
      // the trail: roots over its whole width, stones, clods, needles. Nothing in a landing, on a ramp, on boards, before a gate
      const steep = (s) => (T.y(s - 2) - T.y(s + 2)) / 4, woods = (s) => { const p = T.part(s).id; return p === 2 || p === 3; }, flatSpot = (s, r) => { for (const q of [s - r, s, s + r]) if (!calm(q, 1.5) || C.dips.some((D) => q > D.s0 && q < D.s1) || C.features.some((F) => q > F.s0 && q < F.s1)) return false; return true; };
      let i = 0; for (let s = 32; s < end - 14; s += (steep(s) > 0.3 ? 6 : woods(s) ? 8 : 13) * (0.7 + 0.6 * hash(s)) * thin) { i++; if (flatSpot(s, 1)) layout.push({ piece: i % 2 ? 'root' : 'root2', s, d: 0, on: 0.0, yaw: (hash(s + 1) < 0.5 ? 0.5 : 1.5) * Math.PI + (hash(s + 2) - 0.5) * 0.35, scale: +(hw(s) / 1.72).toFixed(3) }); }
      for (let s = 35; s < end - 10; s += (6 + 5 * hash(s)) * thin) { i++; const sd = hash(s + 4) < 0.5 ? -1 : 1, p = ['flat', 'leaves', 'clods', 'leaves', 'flat', 'clods'][i % 6]; if (flatSpot(s, 0.6)) layout.push({ piece: p, s, d: sd * (0.75 + 0.45 * hash(s + 5)), on: p === 'flat' ? 0 : 0.008, yaw: hash(s + 6) * 6.28, scale: +(0.85 + 0.3 * hash(s + 8)).toFixed(3) }); }
    } };
}
