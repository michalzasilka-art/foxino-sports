// TINY TEAM · the light of the rooms (Coder 2, 23 Dec 2026): one main colour per room, a warm glow, darker edges. Simple and warm, no crazy graphics.
//   E.room('kitchen')      sets it (core.js); a level gets its own from its line `room`
//   sky: [above, middle, near the floor] = the walls of the room far away; sun: [colour, degrees above the floor]; shadow = the colour all shade leans to; fog = [from, to] metres
//   main = the room's colour (the plates of the level take it), floor = what the ground far below looks like
import { WORLDS } from '/sports/toy/toykit.js?v=4';
import { MOODS } from '/sports/mood.js?v=4';

export const ROOMS = {
  map: { sky: [0x7a4a9c, 0xe08a6a, 0xffd9a0], sun: [0xffd9a0, 46], shadow: 0x6a4aa8, main: 0xffb03a, floor: 0xb9764a, fog: [60, 220] },
  kitchen: { sky: [0xd98a3a, 0xf7bd62, 0xffe6b0], sun: [0xffdc9a, 48], shadow: 0x7a4a9c, main: 0xffb52e, floor: 0xc98a52, fog: [45, 170] },
  sink: { sky: [0x1f8f9c, 0x5fd0cc, 0xd4f7ea], sun: [0xfff2d0, 54], shadow: 0x2f6e9c, main: 0x22c3bd, floor: 0x8fd6d2, fog: [45, 170] },
  kids: { sky: [0x7a3f8c, 0xf08a4a, 0xffd08a], sun: [0xffc27a, 34], shadow: 0x5b3fa0, main: 0xff7d22, floor: 0xb56a4a, fog: [40, 150] },
  bath: { sky: [0xc9558f, 0xf59ac0, 0xffe0e6], sun: [0xfff0e0, 52], shadow: 0x7a4ab0, main: 0xf0609c, floor: 0xf0c8d4, fog: [45, 170] },
  garage: { sky: [0x4a2a3c, 0x9c4a3a, 0xf0a060], sun: [0xffc080, 38], shadow: 0x4a3a90, main: 0xc9563a, floor: 0x7a5a52, fog: [40, 150] },
  garden: { sky: [0x9c6ad0, 0xf59ac8, 0xffd8c0], sun: [0xffd8a0, 30], shadow: 0x4a5ab0, main: 0x5fc04a, floor: 0x6fbf52, fog: [70, 300], clouds: 0.8 },
  attic: { sky: [0x1f1a52, 0x5a3a9c, 0xb87ad0], sun: [0xffd9b0, 44], shadow: 0x3a2a8c, main: 0x8b5cf6, floor: 0x5a4a80, fog: [40, 150] },
};
for (const [n, r] of Object.entries(ROOMS)) {
  const w = WORLDS['tt-' + n] = { ground: r.floor, second: r.floor, structure: r.main, accent: r.main, sky: r.sky[1], shadow: r.shadow, sun: r.sun, skies: r.sky, cloud: 0xfff0e8, clouds: r.clouds || 0, soft: 1.04, lean: 0.26, air: 0.7, warm: 0.42, rim: 1.7, deep: 0, vig: 0.75, dap: [2, 0, 0], rimC: 0xffe2b0, grade: [0.1, 0, 0.16, 0.12], glow: [r.sun[0], 0.35], farK: 1 };
  MOODS['toy-tt-' + n] = { ...MOODS['toy-meadow'], top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunEl: Math.sin(w.sun[1] * Math.PI / 180), grade: { ...MOODS['toy-meadow'].grade, vig: w.vig } };
}
