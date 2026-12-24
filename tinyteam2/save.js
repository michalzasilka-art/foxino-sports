// Everything the new TINY TEAM keeps in the browser, under its own names (24 Dec 2026, Coder 2).
// The first game writes "tiny-stars", "tiny-best" ...: with the same names its stars stood on the planets of this one (SKY RAIL CITY had a star from TOY TRAIN).
// The names do not hang on the folder: they stay when this game moves to /tinyteam/. Nothing is taken over from the first game.
//   import { SAVE, store } from './save.js?v=…';  store.set(SAVE.stars, …);  store.get(SAVE.stars, {})
// A new thing to remember = a new line here, never a name written somewhere else (tests/save.test.mjs looks for them).
export const SAVE = {
  stars: 'tt2-stars',   // { l1: 0 … 3 }
  best: 'tt2-best',     // { l1: points }
  ends: 'tt2-ends',     // { l1: 1 } = its film has been seen
  wins: 'tt2-wins',     // { a, b }: side contests
  taught: 'tt2-taught', // { l1: 1, swap: 1 } = what the teacher has shown already (shared/future/teach.js)
  bips: 'tt2-bips',     // the lost Bips that are free (lost.js)
  roads: 'tt3-roads',   // how many roads of the map have been seen unfolding (map.js)
  name: 'tt2-name',     // the player's name in a room
  room: 'tt2-room',     // this visit only: the room to go back to after a reload
  own: 'tt2-own',       // this visit only: the game alone or on one computer, after a reload
  lesson: 'tt2-lesson', // MY WORDS: { on, text } (shared/future/lessonbook.js)
  lists: 'tt2-lists',   // the lists typed before
  learn: 'tt2-learn',   // what is known of each lesson
  packs: 'tiny-packs',  // SHARED with the first game: the chosen words (sound on or off is shared too: penalty/sound.js; the graphics choice: perf.js)
};
export const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private window */ } } };
