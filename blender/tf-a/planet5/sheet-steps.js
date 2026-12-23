(async () => { const EA = [0, 4.7, -9.6], AA = [0, 3.6, 14], T = [];
const L = [
 { r: [0, 0, 1200, 675], eye: EA, at: AA, text: 'A  The singing reef: letters live in jellyfish that lift their hats', pre: () => SCENE_A(), over: () => T.push(['A kit', TRI(EA, AA)]) },
 { r: [1200, 0, 1200, 675], eye: EA, at: AA, text: 'B  The sea in drops: letters are pearls in shells', pre: () => SCENE_B(), over: () => T.push(['B kit', TRI(EA, AA)]) },
 { r: [0, 675, 1200, 520], eye: [3.6, 2.9, -5.2], at: [-0.6, 2.7, 10], fov: 50, text: '', pre: () => SCENE_A({ hats: 'down' }), mid: () => SCENE_A(), two: [[-3.4, 2.9, -5.0], [0.6, 2.7, 10]], over: (x, X, Y, w, h) => { card(x, X, Y, w, 'WATER'); label(x, X, Y + h - 44, 'Foxino has the word, for him they are shy'); label(x, X + w / 2, Y + h - 44, 'Rob sees the letters'); } },
 { r: [1200, 675, 1200, 520], eye: [3.6, 2.9, -5.2], at: [-0.6, 2.7, 10], fov: 50, text: '', pre: () => SCENE_B({ shut: 1 }), mid: () => SCENE_B(), two: [[-3.4, 2.9, -5.0], [0.6, 2.7, 10]], over: (x, X, Y, w, h) => { card(x, X, Y, w, 'WATER'); label(x, X, Y + h - 44, 'Foxino has the word, his shells are shut'); label(x, X + w / 2, Y + h - 44, 'Rob sees the letters'); } },
 { r: [0, 1195, 600, 338], eye: [0, 10.4, -9.5], at: [0.9, 5.2, 8], text: 'A  first picture: they dive in, all hats are down', pre: () => FIRST_A() },
 { r: [600, 1195, 600, 338], eye: [-9.5, 8.6, 21], at: [3.4, 6.6, 7], text: 'A  last picture: the whale carries them out', pre: () => LAST_A() },
 { r: [1200, 1195, 600, 338], eye: EA, at: [0, 5, 20], text: 'B  first picture: the sea has fallen apart', pre: () => SCENE_B({ first: 1 }) },
 { r: [1800, 1195, 600, 338], eye: [0, 5.2, -13.5], at: [0, 9.6, 20], text: 'B  last picture: one sea again', pre: () => LAST_B() },
 { r: [0, 1533, 800, 380], eye: [0, 1.6, -15], at: [0, -0.4, 4], fov: 34, text: 'PUFF, the boat for two: slim = down, round = up', pre: () => SUBS() },
 { r: [800, 1533, 800, 380], eye: [6.4, 16.4, -4.5], at: [-0.4, 10.6, 13], fov: 50, text: 'the whale: ride him, his spout throws you up', pre: () => RIDE() },
 { r: [1600, 1533, 400, 380], eye: [4.3, 3.0, -2.4], at: [4.3, 2.8, 9.6], fov: 27.6, text: '12 m away, half a screen', pre: () => { SCENE_A(); for (const w of ['a', 'b']) FIG[w].root.visible = false; } },
 { r: [2000, 1533, 400, 380], eye: [3.9, 2.4, -3.8], at: [3.9, 1.9, 8.2], fov: 27.6, text: '12 m away, half a screen', pre: () => { SCENE_B(); for (const w of ['a', 'b']) FIG[w].root.visible = false; } }];
let e, a; TOUCH.forEach(([t, E, A, pre], i) => { e = E || e; a = A || a; L.push({ r: [i * 200, 1913, 200, 230], eye: e, at: a, fov: 44, text: t, pre }); });
return [...T, ...(await BOARD('sheet', 2400, 2143, L)).slice(0, 12), ...T]; })()
