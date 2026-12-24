// TINY TEAM 2 · the days of its planets (Coder 3, 24 Dec 2026): their names and numbers for the light of shared/future/future.js. Every level says sky: ['name', { turn: 180, … }].
// light = 1 clear morning, 2 high noon, 3 rose afternoon; strong = the planet's strong colour, ground = the tone of its ground; everything else that is given here is different from that light (all numbers: future.js, LIGHTS)
import { addDays, LIGHTS } from '/shared/future/future.js?v=1';
const RED = 0xe8402c;
addDays({
  // 1 SPACE DINER (diner1 is the one that is used)
  diner1: { light: 1, strong: RED, ground: 0xe9d9cf }, diner2: { light: 2, strong: RED, ground: 0xe4dbd8 }, diner3: { light: 3, strong: RED, ground: 0xf0d6c8 },
  // 2 HOT & COLD: no giant, but two suns, and a light of its own on each half
  hotcold: { light: 1, sun: [0xfff4e4, 2.5, 128, 47], shade: [0xa3b6ff, 0xeed8d0], strong: 0xe8622e, ground: 0xe6dcd8, big: null, moons: [], suns: [[-20, 17, 3.5, 0xffd68c, 0xff9646], [22, 19, 2.25, 0xf4fbff, 0xbee1ff]], side: [0xff9a5c, 0x9fdcff], duo: { left: [[1.13, 0.95, 0.74], [1.10, 0.97, 0.88]], right: [[0.76, 0.95, 1.16], [0.88, 1.0, 1.10]], soft: 1.8 } },
  // 5 BUBBLE OCEAN: under water (Blender A): the haze is near and blue, the sun is warm, no planet in the sky
  sea: { light: 3, sky: [0xeaf8ff, 0x8fc4ff, 0x4f8ff0, 0x3a6fd8], stars: 0, sun: [0xffe9cc, 2.35, 150, 62], shade: [0xb49cff, 0xffc0a8], fog: [20, 96], strong: 0xff8a76, ground: 0xf0b478, moons: [], big: { ...LIGHTS[3].big, at: [0, -80], r: 0.5 } },
  // 3 CARGO MOON: high noon, no giant and no moons: only the home planet hangs over the cardboard (cargo.js)
  cargo: { light: 2, sun: [0xfffaf0, 2.4, 166, 56], shade: [0xb4bcff, 0xffe2c0], strong: 0xffd21c, ground: 0xdcae7c, big: null, moons: [] },
  // 6 GIANT'S WORKSHOP: late afternoon in a warm workshop, deep blue above; awake = the lamp is on; within = his lungs, rose and warm (workshop.js)
  giant: { light: 2, big: null, moons: [[-30, 34, 2.4, 0xfff0d0], [24, 40, 1.2, 0xffe2c0]], fog: [90, 420], sky: [0x2c49b8, 0x5f95ec, 0xffdf9a, 0xfff0c8], sun: [0xfff2d8, 2.95, 148, 46], shade: [0xd2daff, 0xffeacb], strong: 0xffb52a, ground: 0xe2b777 },
  awake: { light: 2, big: null, moons: [[-30, 34, 2.4, 0xfff0d0], [24, 40, 1.2, 0xffe2c0]], fog: [90, 420], sky: [0x3f63dc, 0x7db4ff, 0xffeab0, 0xfff6d8], sun: [0xfff6dc, 3.0, 156, 42], shade: [0xdee6ff, 0xfff2d6], strong: 0xffb52a, ground: 0xe8c080 },
  within: { light: 2, big: null, moons: [], fog: [90, 420], strong: 0xffb52a, sky: [0x7a4a68, 0xa86e7c, 0xe0a898, 0xe0a898], sun: [0xfff4e4, 2.95, 160, 40], shade: [0xffdfe8, 0xffeccf], stars: 0, ground: 0x7d5a68 },   // planet 6: inside his lungs
  // 4 SKY RAIL CITY: a clear blue morning between two cities, no giant and no moon (they would lie under the feet of the one on the underside)
  rail: { light: 1, sky: [0x16307e, 0x3f86e2, 0xb9e8f4, 0xe9fbf0], stars: 0.6, sun: [0xfff4dc, 2.5, 128, 44], shade: [0xa8c4ff, 0xe2f2dc], fog: [70, 330], strong: 0x4fb53a, ground: 0xdfeedd, big: null, moons: [] },
  // 8 THE GRUMPY CLOCKWORK: royal blue and gold, stars in the middle of the day; the sun and the moon run on a ring of their own (clockwork.js), so there is none in the sky. This is its first light, evening; the others: levels/clocklight.js
  clock: { light: 2, sky: [0x080f4a, 0x2244bc, 0xf0bd80, 0xffe0a0], stars: 1.35, sun: [0xeaf0ff, 2.4, 146, 44], shade: [0x90a4ff, 0xe0cfe6], fog: [90, 420], strong: 0xf2b632, ground: 0xe6def2, big: null, moons: [] },
  // the space between the planets (map.js): deeper blue than on a planet, more stars, the horizon still bright
  galaxy: { light: 1, sky: [0x1a0c5e, 0x4046d8, 0x9fc4ff, 0xcfdcff], stars: 1.15, sun: [0xfff4e2, 2.55, 150, 50], shade: [0x9db0ff, 0xd9d0ee], fog: [70, 330], strong: RED, ground: 0xd8d4ec, big: { at: [30, 13], r: 10, tones: [0xffe9d2, 0xf7b48e, 0xffd9b8, 0xe58a74], air: 0xbfe0ff, ring: [1.32, 2.25, 0xfff2dc, 0xd9b8f0], tilt: [0.36, 0.17] }, moons: [[-36, 24, 2.4, 0xd9e6ff], [-22, 15, 1.0, 0xffd6c0]] },
});
