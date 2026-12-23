// TINY TEAM · the look of the things in the levels, all in one place (Coder 1, 23 Dec 2026). Levels and helpers take every colour and every material from here (the household things have their own table
// COLOR / K and their one function matOf at the top of parts.js; light and sky of the rooms are in rooms.js). A new look for all levels = change these numbers, nothing in a level file.
// KIND: what a piece is made of -> the material of the toy kit
export const KIND = { box: 'shiny', soap: 'shiny', sponge: 'rubber', wood: 'wood', metal: 'metal', ice: 'shiny', water: 'shiny', wet: 'glow', foam: 'glow', puff: 'glow', gold: 'shiny', tile: 'shiny', steel: 'shiny', button: 'shiny', bubble: 'glass', dot: 'plastic' };
export const LOOK = {
  ice: 0xbfeeff, field: 0xd9fff8, foam: 0xeafffb, stream: 0xa8f0ff, fill: 0x35b8ff, gold: 0xffc928, steam: 0xffffff, warmAir: 0xffd9b0, spray: 0xe0fbff,
  flame: [0xffe25a, 0xffb02e, 0xff8a2a], ember: 0xff4a2a, frost: [0xffffff, 0xd6f6ff, 0x9fe4ff], bubble: 0xf0c8ff, pop: 0xffd6ff,
  // the boards with pictures and their buttons: left, right
  left: 0xff6b5e, right: 0x2fb8e8, leftEdge: '#d8443a', rightEdge: '#1583bd', paper: '#fff3da', plate: 0xfff3da, ink: '#221c46', post: 0x7a4ad0,
  // level 2, the sink
  sink: { water: 0x2bbdbb, line: 0x9ff5ea, steel: 0xb9e6e2, worktop: 0xd99a5a, tile: ['#7fd8d2', '#d9fbf4', '#c4f3ec'], board: 0xe3a466, groove: 0xc4824a, sponge: 0xffc928, hole: 0xe0a512, box1: 0xf4483f, lid1: 0xffd2c4, door1: 0xffb4a8, box2: 0x2f7bff, lid2: 0xcfe0ff, soap1: 0xff7ab8, door2: 0xffc4de, soap2: 0x3db66b, door3: 0xffe08a, posts: 0x22a9a4,
    lid: 0xf4483f, rim: 0xff7a6b, drain: 0x9aa6c0, slide: 0xd9f4ff, rail: 0xff7ab8, pan: 0x4a4668, panRim: 0x6b6790, handle: 0x35305c, panCold: 0x6f7aa0, panHot: [0xff5a14, 0xffa02e] },
};
