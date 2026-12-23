// TINY TEAM · the look of the things in the levels, all in one place (Coder 1, 23 Dec 2026). Levels and helpers take every colour and every material from here (the household things have their own table
// COLOR / K and their one function matOf at the top of parts.js; light and sky of the rooms are in rooms.js). A new look for all levels = change these numbers, nothing in a level file.
// KIND: what a piece is made of -> the material of the toy kit
export const KIND = { box: 'shiny', soap: 'shiny', sponge: 'rubber', wood: 'wood', metal: 'metal', ice: 'shiny', water: 'shiny', wet: 'glow', foam: 'glow', puff: 'glow', gold: 'shiny', tile: 'shiny', steel: 'shiny', button: 'shiny', bubble: 'glass', dot: 'plastic', stand: 'wood', honey: 'shiny', leaf: 'plastic', cloth: 'cloth', brass: 'metal', peg: 'plastic', sky: 'glow' };
export const LOOK = {
  ice: 0xbfeeff, field: 0xd9fff8, foam: 0xeafffb, stream: 0xa8f0ff, fill: 0x35b8ff, gold: 0xffc928, steam: 0xffffff, warmAir: 0xffd9b0, spray: 0xe0fbff,
  flame: [0xffe25a, 0xffb02e, 0xff8a2a], ember: 0xff4a2a, frost: [0xffffff, 0xd6f6ff, 0x9fe4ff], bubble: 0xf0c8ff, pop: 0xffd6ff,
  // the boards with pictures and their buttons: left, right
  left: 0xff6b5e, right: 0x2fb8e8, stand: 0x6a4a3a, cord: 0xe8c890, leftEdge: '#d8443a', rightEdge: '#1583bd', paper: '#fff3da', plate: 0xfff3da, ink: '#221c46', post: 0x7a4ad0,
  // level 2, the sink
  sink: { water: 0x2bbdbb, line: 0x9ff5ea, steel: 0xb9e6e2, worktop: 0xd99a5a, tile: ['#7fd8d2', '#d9fbf4', '#c4f3ec'], board: 0xe3a466, groove: 0xc4824a, sponge: 0xffc928, hole: 0xe0a512, box1: 0xf4483f, lid1: 0xffd2c4, door1: 0xffb4a8, box2: 0x2f7bff, lid2: 0xcfe0ff, soap1: 0xff7ab8, door2: 0xffc4de, soap2: 0x3db66b, door3: 0xffe08a, posts: 0x22a9a4,
    lid: 0xf4483f, rim: 0xff7a6b, drain: 0x9aa6c0, slide: 0xd9f4ff, rail: 0xff7ab8, pan: 0x4a4668, panRim: 0x6b6790, handle: 0x35305c, panCold: 0x6f7aa0, panHot: [0xff5a14, 0xffa02e] },
  // level 6, the garage
  honey: 0xffb020, wind: [0xfff6d8, 0xffe2a0, 0xd8c8ff], arrow: 0xffd98a,
  garage: { bench: 0x9a5f3a, groove: 0x7a4628, tool: 0xb5402f, toolLid: 0xd9a05a, cab: 0x5a3a66, cabLid: 0xc98a4a, shelf: 0xa8683c, shelfLid: 0x7a4628, door1: 0xe0b080, door2: 0xb890d0, door3: 0xe0b080, leaf: [0xff9a3a, 0xe0602a, 0xffc24a, 0xb8482a], posts: 0x7a4628, brass: 0xe0a848, pipe: 0xc98a3a, shutter: 0x8a7ab0, rail: 0xf0c040, sleeper: 0x7a4628,
    car: 0xd9553a, wheel: 0x3a2a4a, mast: 0xe8c890, sail: 0xfff0d0, star: 0xff9a3a, tile: [0xe8d0b0, 0xd8b890], paintA: 0x8b5cf6, paintB: 0x2fc8e8, wall: ['#5a3444', '#4a2a3a'], plank: 0x8a5232, tyre: 0x2e2440, rim: 0xb8a8d0, floor: 0x3a2434, dark: 0x4a3a4a, light: 0xffd880 },
  // level 7, the garden
  garden: { table: 0xb8743f, groove: 0x8a5232, wall: 0xb8a8b8, wallTop: 0x8fae5a, deck: 0xc98a4a, lawn: 0x4fa83e, blade: [0x3f9a3c, 0x5fbf48, 0x8fd04a], hedge: 0x2f8f50, hedgeTop: 0x5fc04a, shut: 0x2a7a48, frame: [0xff6b5e, 0xffc928, 0x2fb8e8], css: ['#ff6b5e', '#f0ac00', '#1f9fd8'], stem: 0x3f9a4a, petal: [0xff7ab8, 0xffb03a, 0x9a7aff, 0xff6b5e, 0xffe27a], heart: 0xffd23f, fence: [0xe8dcf0, 0xd0c0e0], stone: 0xb8b0c8,
    gust: [0xffffff, 0xe0f4ff, 0xffe8c0], trail: [0xfff3c4, 0xffd98a, 0xffb8e0], light: 0xffe27a, bug: 0xffe45a, door1: 0xe0b080, door2: 0xb890d0, off: 0x6a5a7a, wood: 0x8a5232 },
};
