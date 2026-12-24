// starts the rough pieces of planet 3 in the picture page of planet 2 (planet2/page.html). C2() makes the sheet, C3() the close views; /__check/ = the folder with cg.glb and a copy of future.js
window.CG = async (first) => { for (let i = 0; i < 60 && !window.READY; i++) await new Promise((r) => setTimeout(r, 250));
  if (!window.FIG) { const { dress } = await import('/__check/future.js?v=1'); const m = await import('/shared/future/figs.js'); E.camera = cam; window.FIG = await m.makeFigures({ E, low: false }); for (const w of ['a', 'b']) dress(FIG[w].root, { keep: 1 }); await LOAD('/shared/future/models/kit.glb'); await MORE('/shared/future/models/kit.glb', 'y:', { colour: 0xffd42a, ground: 0xf3ead8 }); }
  await MORE('/__check/cg.glb', '', {}); PLANETS.cargo1 = { ...PLANETS.diner2, big: null, moons: [], sun: [0xfffaf0, 2.55, window.AZ ?? 180, window.EL ?? 66], shade: [0xc2c8ff, 0xfff0d4] }; OPEN('cargo1', { turn: 180 }); const t = await (await fetch('/blender/tf-c/planet3/scenes.js?' + Math.random())).text(); (0, eval)('{' + t + '}'); for (const w of ['a', 'b']) S.remove(FIG[w].root); return Object.keys(K).length; };
// the pair of lenses of the split screen, each upright on his own side
window.PAIR = (phi = 45, z = 0, d = 6.4) => { const n = (sg) => { const o = ON(sg, [0, 1, 0], phi), q = ON(sg, [0, 0, 0], phi); return [o[0] - q[0], o[1] - q[1], 0]; }; return [ON(1, [4.7, 3.3, z - d], phi), ON(1, [3.3, 1.8, z + 8], phi), n(1), [ON(-1, [-4.7, 3.3, z - d], phi), ON(-1, [-3.3, 1.8, z + 8], phi), n(-1)]]; };
window.C2 = async (n = 'cg3') => { const [e, a, u, two] = PAIR(45, 1.5, 5.4), out = [[2, 16, -34], [0, 2.5, 10]], P2 = { snail: 11.5 };
 return SHOW(n, 1800, 2000, [
 [0, 0, 900, 560, [0, 5.9, -8.6], [0, 4.3, 8], 56, 'A: THE FOLDING BOX', () => { const W = A_({ phi: [45, 45], psi: [38, 20], ...P2 }); TWO([3.7, 0, 0.8, 0, W.l[0]], [-3.7, 0, 0.8, 0, W.r[0]]); }],
 [900, 0, 900, 560, [12, 3.6, 29], [-1.4, -4.0, 9], 56, 'B: THE PARCEL MOON', () => { const F = B_({ home: [150, 9, 11], pour: 700 }); TWO([3.4, 0, 10.4, 0.5, F.top], [-3.2, 0, -9.0, 0, F.front]); }],
 [0, 560, 900, 480, e, a, 54, 'A: Rob stands on the wall of Foxino, Foxino on the wall of Rob', () => { const W = A_({ phi: [45, 45], psi: [38, 20], ...P2 }); TWO([3.7, 0, 0.8, 0, W.l[0]], [-3.7, 0, 0.8, 0, W.r[0]]); }, two, u],
 [900, 560, 900, 480, [2.8, 3.4, 0.6], [0.8, 0.4, 13], 54, 'B: Foxino before the edge, Rob is already behind it', () => { const F = B_({ home: [0, -74, 9] }); TWO([2.6, 0, 6.4, 0, F.top], [-2.8, 0, -7.0, 0, F.front]); }, [[-3.2, -2.0, 18.6], [-1.2, -14.4, 15.6], [0, 0, 1]]],
 ...[['flat, like every level', [0, 0], [6, 6], 0], ['the sides come up, parcels slide', [24, 24], [22, 16], 1], ['the wall is the floor', [45, 45], [40, 26], 0], ['shut', [45, 45], [90, 90], 0]].map(([t, phi, psi, pour], i) => [(i % 2) * 450, 1040 + Math.floor(i / 2) * 260, 450, 260, ...out, 50, t, () => { A_({ phi, psi, pour, many: pour ? 70 : 30, snail: 20, short: 2, home: [0, 4, 13] }); }]),
 [900, 1040, 450, 260, [5.2, 2.6, 33], [0, 2.1, 25.8], 44, 'the tape snail, both ideas', () => { A_({ phi: [0, 0, 0], psi: [8, 8, 8], empty: 1, look: [-2.4, -2.55] }); }],
 [1350, 1040, 450, 260, [-6, 4, 1], [-7.6, 5.4, 16], 64, 'the magnet crane, both ideas', () => { A_({ phi: [0, 0], psi: [8, 8], snail: 40, home: [8, 24, 9] }); }],
 [900, 1300, 450, 260, [0, 2.2, -2.5], [0, 1.6, 10], 50, 'the parcels run over the edge', () => { B_({ home: [0, 15, 12], pour: 700 }); }],
 [1350, 1300, 450, 260, [34, 16, -44], [0, -13, 0], 46, 'from the van', () => { B_({ home: [40, 8, 9], pour: 0, sky: 'cargo3' }); }],
 [0, 1560, 900, 440, [25, 13, -40], [2, 3, 6], 48, 'A, the end: the box is shut and flies home', () => { const g = FLY([26, 12, 13]); TWO([2.6, 7.04, 1.0, 2.7, g], [-2.4, 7.04, 1.6, 2.9, g]); }],
 [900, 1560, 900, 440, [30, 18, -56], [-3, 11, 0], 50, 'B, the end: the lid opens, all parcels fly home', () => { OPENED([46, 11, 10]); }]]); };
window.C3 = async (n) => SHOW(n, 1800, 1600, [
 [0, 0, 900, 800, [7, 3, 22], [2, -1.5, 13], 50, 'edge', () => { const F = B_({ home: [150, 9, 11] }); TWO([3.4, 0, 10.4, 0.5, F.top], [-3.2, 0, -9.0, 0, F.front]); }],
 [900, 0, 900, 800, [4, 2, 1.5], [6, 0.6, 8], 50, 'edge from the top'],
 [0, 800, 900, 800, [1.5, 3, -5], [6, 4.5, 6], 60, 'A left', () => { A_({ phi: [45, 45], psi: [38, 20], snail: 11.5 }); }],
 [900, 800, 900, 800, [0, 4, 2], [0, 5.5, 26], 40, 'A gate', null]]);
