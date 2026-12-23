// TINY TEAM · the light of the rooms (Coder 2; the magical night of 23 Dec 2026: Coder 3, see look.js). It is night in the giant house: dark warm rooms, pools of golden light, a purple-pink sky with stars.
//   E.room('kitchen')      sets it (core.js); a level gets its own from its line `room`
//   sky  = [above, middle, near the edge of the world], stars 0 .. 1, clouds 0 .. 1 (seen through windows and over the garden)
//   haze = the colour far things sink into, fog = [from, to] metres · floor = what the ground far below looks like · main = the room's one colour (carpets, plates)
//   sun  = the moon: [colour, degrees above the floor], moon = how strong · amb = [light from above, light from below] where no lamp reaches · lamp = the colour of its lanterns · gold = threads, lines, rings of light
//   shadow = the colour the shade of the toy material leans to (only things that still use it)
import { WORLDS } from '/sports/toy/toykit.js?v=4';
import { MOODS } from '/sports/mood.js?v=4';

export const ROOMS = {
  space: { sky: [0x141a5c, 0x4a4ac0, 0xb48af0], stars: 0.55, clouds: 0.25, haze: 0x7f86d8, fog: [70, 260], sun: [0xfff4e4, 50], moon: 1.5, amb: [0xc8d0f4, 0x9a96c8], lamp: 0xffc98a, gold: 0xffc24a, main: 0xf0594a, floor: 0x4a4a90, shadow: 0x5a5aa8 },   // (Coder 1, only for the grey level: Coder 3's future.js takes its place)
  map: { sky: [0x120b33, 0x5a2f7e, 0xf07a9c], stars: 1, clouds: 0.8, haze: 0x3a1c40, fog: [52, 150], sun: [0xa9b0ff, 48], moon: 0.95, amb: [0x6a55a0, 0x4a2c3c], lamp: 0xffb45c, gold: 0xffc46a, main: 0xd98a2c, floor: 0x5a3324, shadow: 0x3a2560 },
  kitchen: { sky: [0x120b33, 0x5a2f7e, 0xf07a9c], stars: 1, clouds: 0.8, haze: 0x36190f, fog: [42, 150], sun: [0xb0a8f0, 48], moon: 0.72, amb: [0x6e4a68, 0x5e3420], lamp: 0xffb04e, gold: 0xffc865, main: 0xd98a2c, floor: 0x5a3324, shadow: 0x3a2560 },
  sink: { sky: [0x0b1436, 0x2a4a86, 0x9c7ad0], stars: 1, clouds: 0.6, haze: 0x0c3040, fog: [42, 150], sun: [0xb4ccff, 54], moon: 1.05, amb: [0x4f6aa8, 0x1f5a60], lamp: 0x6ff0e0, gold: 0xffd48a, main: 0x1f9c98, floor: 0x1f4a52, shadow: 0x23406e },
  kids: { sky: [0x160c38, 0x6a2f74, 0xff8a7a], stars: 1, clouds: 0.8, haze: 0x3c1822, fog: [38, 140], sun: [0xa9a8ff, 40], moon: 0.8, amb: [0x6a4a90, 0x6a3420], lamp: 0xff9a44, gold: 0xffc060, main: 0xe0702a, floor: 0x5a2e20, shadow: 0x40285e },
  bath: { sky: [0x1a0c3c, 0x7a2f84, 0xff8ab8], stars: 1, clouds: 0.9, haze: 0x421a44, fog: [42, 150], sun: [0xc0b0ff, 52], moon: 1, amb: [0x7a55a8, 0x6a3458], lamp: 0xffa0b4, gold: 0xffd09a, main: 0xc84a86, floor: 0x5a3050, shadow: 0x4a2a6a },
  garage: { sky: [0x120a24, 0x4a2040, 0xe0603c], stars: 0.8, clouds: 0.7, haze: 0x331310, fog: [38, 140], sun: [0xa8a4e8, 44], moon: 0.7, amb: [0x5a4a78, 0x5a2a1c], lamp: 0xff7a34, gold: 0xffb45a, main: 0xa8432a, floor: 0x3c2622, shadow: 0x3a2450 },
  garden: { sky: [0x140c46, 0x4c2a8c, 0xd0609c], stars: 1, clouds: 1, haze: 0x6a3474, fog: [48, 190], sun: [0xc4b8ff, 42], moon: 1.05, amb: [0x7a62b4, 0x24503c], lamp: 0xffc870, gold: 0xffd88a, main: 0x2f7a46, floor: 0x1f4a34, shadow: 0x2a3a70 },
  attic: { sky: [0x0c0830, 0x3a2a86, 0xb06ad0], stars: 1, clouds: 0.6, haze: 0x231548, fog: [38, 140], sun: [0xb8b4ff, 50], moon: 1.2, amb: [0x5a4eb0, 0x3a2460], lamp: 0xffb868, gold: 0xffcf80, main: 0x6a44c0, floor: 0x33245a, shadow: 0x2a1f66 },
};
for (const [n, r] of Object.entries(ROOMS)) {
  const w = WORLDS['tt-' + n] = { ground: r.floor, second: r.floor, structure: r.main, accent: r.main, sky: r.sky[1], shadow: r.shadow, sun: r.sun, skies: [r.sky[0], r.sky[1], r.haze], cloud: r.sky[2], clouds: 0, soft: 0.62, lean: 0.4, air: 0.5, warm: 0.3, rim: 1.6, deep: 0.4, vig: 0.85, dap: [2, 0, 0], rimC: r.gold, grade: [0.06, 0, 0.1, 0.1], glow: [r.sun[0], 0], stars: 0, dark: 1, farK: 1 };
  MOODS['toy-tt-' + n] = { ...MOODS['toy-meadow'], top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunEl: Math.sin(w.sun[1] * Math.PI / 180), grade: { ...MOODS['toy-meadow'].grade, vig: w.vig, glow: 0.7 } };
}
