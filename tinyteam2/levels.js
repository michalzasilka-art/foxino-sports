// TINY TEAM · the list of the levels: file, stars it needs. Raise the ?v= of a level file whenever it changes. A file that is not there yet is left out (the map and the list show only what is there)
// live: true = everybody sees it on fugio.co. The others only show on a local test server, or with ?all=1 (their files are not published). &live=1 on a local server = exactly what the public sees
const ALL = [
  { id: 'l1', file: './levels/l1.js?v=9', name: 'BREAKFAST RUSH', need: 0, live: true },
  { id: 'l2', file: './levels/l2.js?v=9', name: 'HOT AND COLD', need: 0, live: true },   // (23 Dec 2026, Michal: "publish first 2 levels": both are open from the start; the stars count from level 3 on)
  { id: 'l3', file: './levels/l3.js?v=8', name: 'WHERE IS IT?', need: 3, live: true },
  { id: 'l4', file: './levels/l4.js?v=7', name: 'TOY TRAIN', need: 5, live: true },
  { id: 'l5', file: './levels/l5.js?v=3', name: 'DUCK BOAT', need: 7, live: true },
  { id: 'l6', file: './levels/l6.js?v=9', name: 'GLUE AND WIND', need: 9, live: true },
  { id: 'l7', file: './levels/l7.js?v=7', name: 'PAPER PLANE', need: 12, live: true },
  { id: 'l8', file: './levels/l8.js?v=5', name: 'THE GRUMPY CLOCK', need: 14, live: true },
  { id: 'test', file: './levels/test.js?v=1', name: 'TEST ROOM', need: 0, test: true },
  { id: 'alive', file: './levels/alive.js?v=5', name: 'ALIVE', need: 0, test: true },   // (the grey room of alive.js, Coder 4)
];
const Q = new URLSearchParams(location.search), DEV = Q.get('live') !== '1' && (Q.get('all') === '1' || /^(localhost|127\.|\[::1\])/.test(location.hostname));
export const LEVELS = ALL.filter((l) => l.live || DEV);
export const MAPFILE = './map.js?v=8';   // (the van map: public since v216; an empty text = the plain list)
