// TINY TEAM · the look of the things in the levels, all in one place (Coder 1, 23 Dec 2026). Levels and helpers take every colour and every material from here (the household things have their own table
// COLOR / K and their one function matOf at the top of parts.js; light and sky of the rooms are in rooms.js). A new look for all levels = change these numbers, nothing in a level file.
// The magical night (look.js, MAGIC.md) since ?v=2: matt wood, cloth, paper, wax, brass; light comes from lamps, water and spirits, never from a white highlight.
// KIND: what a piece is made of -> the material of look.js
export const KIND = { box: 'paper', soap: 'wax', sponge: 'stone', wood: 'wood', metal: 'brass', ice: 'wax', water: 'matt', wet: 'lampglass', foam: 'glow', gold: 'wax', tile: 'stone', steel: 'stone', button: 'lampglass', bubble: 'glass', dot: 'matt', stand: 'wood', honey: 'wax', leaf: 'cloth', cloth: 'cloth', brass: 'brass', peg: 'matt', sky: 'glow' };
export const LOOK = {
  ice: 0x8ed2f4, field: 0x2f9f9c, foam: 0x1f7f84, stream: 0x5fd6e6, fill: 0x2fb6d8, gold: 0xffb83a, steam: 0x9aa8e0, warmAir: 0xff9a4a, spray: 0x7fd8e8,
  flame: [0xffb84a, 0xff8a2c, 0xff6a20], ember: 0xc02c14, frost: [0xbfe0ff, 0x8fc8ff, 0x6fb0ff], bubble: 0xc8a8ff, pop: 0xe0b0ff,
  // the boards with pictures and their buttons: left, right
  left: 0xe8503c, right: 0x2c94e0, stand: 0x6e4630, cord: 0xc9a068, leftEdge: '#e0533e', rightEdge: '#3a9ae8', plate: 0xb0803c, post: 0x6a4028, frame: 0x7a4a2c, paper: 0xe6c88e,
  // a word picture lies on a dark card with a soft light behind it: from the middle to the edge (words.js for the cards, things.js for the signs in the room), rim = the thin line of light round the picture
  card: ['#d9a566', '#9c6470', '#4f2f6e', '#26153e'], rim: '#ffe2a8',
  // level 2, the sink
  sink: { water: 0x0d6a76, line: 0x54dccf, steel: 0x3c7480, brass: 0xb07a34, worktop: 0x7a4a30, wall: 0x3a2e62, wall2: 0x54407e, board: 0xa8683c, groove: 0x5e3822, sponge: 0xd9982c, hole: 0x8a5a18, box1: 0x9c3430, lid1: 0xb8803a, door1: 0xa8623a, box2: 0x2f4a94, lid2: 0xb8803a, soap1: 0xc05a86, door2: 0x9c4a70, soap2: 0x4a9068, door3: 0xb07a30, posts: 0x2f6f78,
    lid: 0xa8662f, rim: 0xd09a4a, drain: 0xb07a34, slide: 0x7fb6cc, rail: 0xb8803a, pan: 0x4a3a56, panRim: 0x9a6a3a, handle: 0x5a3a2a, panCold: 0x4a5a86, panHot: [0xc8380c, 0xff8a24], glow: 0x2fd8cc, moon: 0x9fb4ff },
  // level 6, the garage
  honey: 0xffb020, wind: [0xfff6d8, 0xffe2a0, 0xd8c8ff], arrow: 0xffd98a,
  garage: { bench: 0x9a5f3a, groove: 0x7a4628, tool: 0xb5402f, toolLid: 0xd9a05a, cab: 0x5a3a66, cabLid: 0xc98a4a, shelf: 0xa8683c, shelfLid: 0x7a4628, door1: 0xe0b080, door2: 0xb890d0, door3: 0xe0b080, leaf: [0xff9a3a, 0xe0602a, 0xffc24a, 0xb8482a], posts: 0x7a4628, brass: 0xe0a848, pipe: 0xc98a3a, shutter: 0x8a7ab0, rail: 0xf0c040, sleeper: 0x7a4628,
    car: 0xd9553a, wheel: 0x3a2a4a, mast: 0xe8c890, sail: 0xfff0d0, star: 0xff9a3a, tile: [0xe8d0b0, 0xd8b890], paintA: 0x8b5cf6, paintB: 0x2fc8e8, wall: ['#5a3444', '#4a2a3a'], plank: 0x8a5232, tyre: 0x2e2440, rim: 0xb8a8d0, floor: 0x3a2434, dark: 0x4a3a4a, light: 0xffd880 },
  // level 7, the garden
  garden: { table: 0xb8743f, groove: 0x8a5232, wall: 0xb8a8b8, wallTop: 0x8fae5a, deck: 0xc98a4a, lawn: 0x4fa83e, blade: [0x3f9a3c, 0x5fbf48, 0x8fd04a], hedge: 0x2f8f50, hedgeTop: 0x5fc04a, shut: 0x2a7a48, frame: [0xff6b5e, 0xffc928, 0x2fb8e8], css: ['#ff6b5e', '#f0ac00', '#1f9fd8'], stem: 0x3f9a4a, petal: [0xff7ab8, 0xffb03a, 0x9a7aff, 0xff6b5e, 0xffe27a], heart: 0xffd23f, fence: [0xe8dcf0, 0xd0c0e0], stone: 0xb8b0c8,
    gust: [0xffffff, 0xe0f4ff, 0xffe8c0], trail: [0xfff3c4, 0xffd98a, 0xffb8e0], light: 0xffe27a, bug: 0xffe45a, door1: 0xe0b080, door2: 0xb890d0, off: 0x6a5a7a, wood: 0x8a5232 },
};
