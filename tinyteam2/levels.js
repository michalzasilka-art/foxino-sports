// TINY TEAM · the list of the levels: file, stars it needs. Raise the ?v= of a level file whenever it changes. A file that is not there yet is left out (the map and the list show only what is there)
// live: true = everybody sees it on fugio.co. The others only show on a local test server, or with ?all=1 (their files are not published). &live=1 on a local server = exactly what the public sees
// name, powers (what the map and the first card say) stand here too, so nobody waits for the code of all planets before he sees the map: tests/ahead.cjs compares them with the level files. sky: true = it stands on the map as a planet, does = the one short line under its name: what one does there
const P = (a, b) => ({ a: { name: a }, b: { name: b } });
const ALL = [
  { id: 'l1', file: './levels/p1.js?v=86', name: 'SPACE DINER', first: true, need: 0, live: true, sky: true, does: 'Cook for hungry guests', powers: P('GLOVE', 'PAD') },
  { id: 'l2', file: './levels/p2.js?v=20', name: 'HOT & COLD', need: 0, live: true, first: true, sky: true, does: 'Mend the broken planet', powers: P('SUN RAY', 'FROST RAY') },   // (23 Dec 2026, Michal: "publish first 2 levels": both are open from the start; the stars count from level 3 on)
  { id: 'l3', file: './levels/p3.js?v=15', name: 'CARGO MOON', first: true, need: 0, live: true, sky: true, does: 'Find the lost puzzle', powers: P('LAMP', 'MAGNET') },
  { id: 'l4', file: './levels/p4.js?v=15', name: 'SKY RAIL CITY', need: 0, live: true, sky: true, does: 'Ride the gecko train', powers: P('LAMP', 'TURBO') },
  { id: 'l5', file: './levels/p5.js?v=16', name: 'BUBBLE OCEAN', first: true, need: 0, live: true, sky: true, does: 'Catch words under water', powers: P('NET OF LIGHT', 'BUBBLES') },
  { id: 'l6', file: './levels/p6.js?v=16', name: "GIANT'S WORKSHOP", first: true, need: 0, live: true, sky: true, does: 'Wake up the sleepy giant', powers: P('GOO', 'FAN') },
  { id: 'l7', file: './levels/p7.js?v=14', name: 'NEON CANYON', first: true, need: 0, live: true, sky: true, does: 'Fly on a giant moth', powers: P('SING', 'SING') },
  { id: 'l8', file: './levels/p8.js?v=15', name: 'THE GRUMPY CLOCKWORK', first: true, need: 0, live: true, sky: true, does: 'Make the grumpy clock laugh', powers: P('GOO', 'FAN') },
  { id: 'test', file: './levels/test.js?v=2', name: 'TEST ROOM', need: 0, test: true },
  { id: 'grey', file: './levels/grey.js?v=2', name: 'GREY ROOM', need: 0, test: true },   // (the engine, Coder 2)
  { id: 'alive', file: './levels/alive.js?v=27', name: 'ALIVE', need: 0, test: true },   // (the grey room of alive.js, Coder 4)
];
const Q = new URLSearchParams(location.search), DEV = Q.get('live') !== '1' && (Q.get('all') === '1' || /^(localhost|127\.|\[::1\])/.test(location.hostname));
export const LEVELS = ALL.filter((l) => l.live || DEV);
// the code of a level, when it is needed (then l.level is there). A line that breaks: the next call tries again, with another address, because a browser remembers that a file did not come
export const bring = (l) => l.level ? Promise.resolve(l.level) : l.going || (l.going = import(l.file + (l.tries ? `&again=${l.tries}` : '')).then((m) => { l.level = m.default; l.name = l.level.name || l.name; l.powers = l.level.powers || l.powers; return l.level; }, (e) => { l.going = null; l.tries = (l.tries || 0) + 1; throw e; }));
export const MAPFILE = './map.js?v=20';   // (the van map: public since v216; an empty text = the plain list)
