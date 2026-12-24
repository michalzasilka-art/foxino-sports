// TINY TEAM · the list of the levels: file, stars it needs. Raise the ?v= of a level file whenever it changes. A file that is not there yet is left out (the map and the list show only what is there)
// live: true = everybody sees it on fugio.co. The others only show on a local test server, or with ?all=1 (their files are not published). &live=1 on a local server = exactly what the public sees
const ALL = [
  { id: 'l1', file: './levels/p1.js?v=71', name: 'SPACE DINER', need: 0, live: true },
  { id: 'l2', file: './levels/p2.js?v=6', name: 'HOT & COLD', need: 0, live: true },   // (23 Dec 2026, Michal: "publish first 2 levels": both are open from the start; the stars count from level 3 on)
  { id: 'l3', file: './levels/p3.js?v=2', name: 'CARGO MOON', need: 0, live: true },
  { id: 'l4', file: './levels/p4.js?v=2', name: 'SKY RAIL CITY', need: 0, live: true },
  { id: 'l5', file: './levels/p5.js?v=2', name: 'BUBBLE OCEAN', need: 0, live: true },
  { id: 'l6', file: './levels/p6.js?v=2', name: "GIANT'S WORKSHOP", need: 0, live: true },
  { id: 'l7', file: './levels/l7.js?v=13', name: 'PAPER PLANE', need: 12 },
  { id: 'l8', file: './levels/p8.js?v=1', name: 'THE GRUMPY CLOCKWORK', need: 0, live: true },
  { id: 'test', file: './levels/test.js?v=2', name: 'TEST ROOM', need: 0, test: true },
  { id: 'grey', file: './levels/grey.js?v=2', name: 'GREY ROOM', need: 0, test: true },   // (the engine, Coder 2)
  { id: 'alive', file: './levels/alive.js?v=27', name: 'ALIVE', need: 0, test: true },   // (the grey room of alive.js, Coder 4)
];
const Q = new URLSearchParams(location.search), DEV = Q.get('live') !== '1' && (Q.get('all') === '1' || /^(localhost|127\.|\[::1\])/.test(location.hostname));
export const LEVELS = ALL.filter((l) => l.live || DEV);
export const MAPFILE = './map.js?v=12';   // (the van map: public since v216; an empty text = the plain list)
