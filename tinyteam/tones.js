// TINY TEAM · the look of the things in the levels, all in one place (Coder 1, 23 Dec 2026). Levels and helpers take every colour and every material from here (the household things have their own table
// COLOR / K and their one function matOf at the top of parts.js; light and sky of the rooms are in rooms.js). A new look for all levels = change these numbers, nothing in a level file.
// The magical night (look.js, MAGIC.md) since ?v=2: matt wood, cloth, paper, wax, brass; light comes from lamps, water and spirits, never from a white highlight.
// KIND: what a piece is made of -> the material of look.js
export const KIND = { box: 'paper', soap: 'wax', sponge: 'stone', wood: 'wood', metal: 'brass', ice: 'wax', water: 'matt', wet: 'lampglass', foam: 'glow', gold: 'wax', tile: 'stone', steel: 'stone', button: 'lampglass', bubble: 'glass', dot: 'matt', stand: 'wood', honey: 'wax', leaf: 'cloth', cloth: 'cloth', brass: 'brass', peg: 'matt', sky: 'glow' };
export const LOOK = {
  ice: 0x3f8fd8, field: 0x2f9f9c, foam: 0x1f7f84, stream: 0x5fd6e6, fill: 0x2fb6d8, gold: 0xffb83a, steam: 0xc4c8ff, warmAir: 0xff9a4a, spray: 0x7fd8e8,
  flame: [0xffb84a, 0xff8a2c, 0xff6a20], ember: 0xc02c14, frost: [0xbfe0ff, 0x8fc8ff, 0x6fb0ff], bubble: 0xc8a8ff, pop: 0xe0b0ff,
  // the boards with pictures and their buttons: left, right
  left: 0xe8503c, right: 0x2c94e0, stand: 0x6e4630, cord: 0xc9a068, leftEdge: '#e0533e', rightEdge: '#3a9ae8', plate: 0xb0803c, post: 0x6a4028, frame: 0x7a4a2c, paper: 0xe6c88e,
  // a word picture lies on a dark card with a soft light behind it: from the middle to the edge (words.js for the cards, things.js for the signs in the room), rim = the thin line of light round the picture
  card: ['#d9a566', '#9c6470', '#4f2f6e', '#26153e'], rim: '#ffe2a8',
  // level 2, the sink
  sink: { water: 0x0d6a76, line: 0x54dccf, steel: 0x3c7480, brass: 0xb07a34, worktop: 0x7a4a30, wall: 0x3a2e62, wall2: 0x54407e, board: 0xa8683c, groove: 0x5e3822, sponge: 0xd9982c, hole: 0x8a5a18, box1: 0x9c3430, lid1: 0xb8803a, door1: 0xa8623a, box2: 0x2f4a94, lid2: 0xb8803a, soap1: 0xc05a86, door2: 0x9c4a70, soap2: 0x4a9068, door3: 0xb07a30, posts: 0x2f6f78,
    lid: 0xa8662f, rim: 0xd09a4a, drain: 0xb07a34, slide: 0x7fb6cc, rail: 0xb8803a, pan: 0x4a3a56, panRim: 0x9a6a3a, handle: 0x5a3a2a, panCold: 0x4a5a86, panHot: [0xc8380c, 0xff8a24], glow: 0x2fd8cc, moon: 0x9fb4ff },
  // level 6, the garage
  honey: 0xff9e18, honeyLight: 0xffb040, wind: [0xd8ccff, 0xa898ff, 0xffd890], arrow: 0xffc860,
  garage: { bench: 0x9a5c36, bench2: 0x7e4828, groove: 0x2a1610, tool: 0x8a2e22, toolLid: 0xb8803a, cab: 0x46306a, cabLid: 0xb8803a, shelf: 0x8a5230, shelfLid: 0x5a3420, door1: 0xa87a48, door2: 0x7a5a90, door3: 0xa87a48, leaf: [0xd8742a, 0xb8482a, 0xe0a03a, 0x8a3a2a], posts: 0x5a3420, brass: 0xc08a3c, pipe: 0xa8662f, shutter: 0x6a5490, rail: 0xc8922e, sleeper: 0x5a3420,
    car: 0x9c3a2a, wheel: 0x5a3e28, mast: 0xa87a48, sail: 0xe8d2a4, star: 0xffa030, tile: [0x6a5478, 0x56446a], paintA: 0x9a5cff, paintB: 0x2fc0e8, wall: ['#48283e', '#28142a'], plank: 0x5e3822, tyre: 0x2c2038, rim: 0x8a7ab0, floor: 0x241626, dark: 0x2e2032, light: 0xffc870, stone: 0x5a4a5e, ember: [0xff5a18, 0xffb040], rug: [0x4a1614, 0x8a3a1c] },
  // level 7, the garden
  garden: { table: 0xb8743f, groove: 0x8a5232, wall: 0xb8a8b8, wallTop: 0x8fae5a, deck: 0xc98a4a, lawn: 0x4fa83e, blade: [0x3f9a3c, 0x5fbf48, 0x8fd04a], hedge: 0x2f8f50, hedgeTop: 0x5fc04a, shut: 0x2a7a48, frame: [0xff6b5e, 0xffc928, 0x2fb8e8], css: ['#ff6b5e', '#f0ac00', '#1f9fd8'], stem: 0x3f9a4a, petal: [0xff7ab8, 0xffb03a, 0x9a7aff, 0xff6b5e, 0xffe27a], heart: 0xffd23f, fence: [0xe8dcf0, 0xd0c0e0], stone: 0xb8b0c8,
    gust: [0xffffff, 0xe0f4ff, 0xffe8c0], trail: [0xfff3c4, 0xffd98a, 0xffb8e0], light: 0xffe27a, bug: 0xffe45a, door1: 0xe0b080, door2: 0xb890d0, off: 0x6a5a7a, wood: 0x8a5232 },
};
