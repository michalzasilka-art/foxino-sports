(async () => { const L = [], NAME = ['', '1  PEBBLE: round and smooth, wide window', '2  PILOT: soft boxes, goggles round the head', '3  HOOD: a hood, a short jacket, wide sleeves'];
for (const d of [1, 2, 3]) { const Y = (d - 1) * 560;
  L.push({ r: [0, Y, 1200, 560], eye: [0, 1.2, -11], at: [0, 0.96, 0], fov: 19.8, text: NAME[d], size: 24, pre: () => TURN(d) });
  L.push({ r: [1200, Y, 600, 560], eye: [0.5, 1.7, -19.2], at: [0, 1.42, -9], fov: 34, text: 'before the diner', pre: () => { DINER(); FUNNY[d](); } });
  L.push({ r: [1800, Y, 600, 560], eye: [0.3, 1.25, -6.2], at: [0, 1.02, 0], fov: 32, text: 'on the cold land', pre: () => { COLD(); PLAY(d, 0); } }); }
for (const d of [1, 2, 3]) { L.push({ r: [(d - 1) * 800, 1680, 400, 380], eye: [0, 3.3, -20.4], at: [0, 1.2, -10], fov: 44, text: d + '  as in the game', pre: () => { DINER(); PLAY(d, 1); } }); L.push({ r: [(d - 1) * 800 + 400, 1680, 400, 380], eye: [0, 3.3, -20.4], at: [0, 1.2, -10], fov: 44, text: d + '  as in the game', pre: () => { COLD(); PLAY(d, 1); } }); }
for (const d of [1, 2, 3]) for (let n = 0; n < 6; n++) L.push({ r: [(d - 1) * 800 + n * 133.33, 2060, 133.33, 150], eye: [0, 1.5, -4.4], at: [0, 1.46, 0], fov: 16, pre: () => MOODS(d, n) });
{ const Y = 2210; L.push({ r: [0, Y, 1200, 480], eye: [0, 1.2, -11], at: [0, 0.96, 0], fov: 18, text: 'my advice: the head of 3 on the body of 1', size: 24, pre: () => TURN(4) });
  L.push({ r: [1200, Y, 600, 480], eye: [0.5, 1.7, -19.2], at: [0, 1.36, -9], fov: 28, text: 'before the diner', pre: () => { DINER(); FUNNY[4](); } }); L.push({ r: [1800, Y, 300, 480], eye: [0.3, 1.25, -6.2], at: [0, 1.02, 0], fov: 50, text: 'on the cold land', pre: () => { COLD(); PLAY(4, 0); } }); L.push({ r: [2100, Y, 300, 480], eye: [0, 3.3, -20.4], at: [0, 1.2, -10], fov: 50, text: 'as in the game', pre: () => { COLD(); PLAY(4, 1); } }); }
return await BOARD('sheet', 2400, 2690, L); })()
