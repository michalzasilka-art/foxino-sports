// FUTURE KIT · the one door between the shared files and the game that uses them (Coder 3, 24 Dec 2026). No file in shared/future/ knows a game: what it wants to know it asks here.
//   import { setGame } from '/shared/future/host.js?v=1';     setGame({ E, S, P, G, W, FIG, view, look });      once, as soon as the game has them (the same object may grow later)
// Everything is optional: a game that gives nothing still gets the light, the kit, the figures, the Bips … it calls them by hand (show.html does it like that).
//   E          the stage of sports/toy/toystage.js: scene, renderer, camera, low, full (true = the picture is too full, far forms come earlier)
//   S          { phase: 'menu' | 'map' | 'play' | 'end' | 'result', level, T: seconds, n: number of the round, film }
//   P          { a, b }: the two players { who, pos, vel, yaw, ground, carry, out, twirl … }          FIG { a, b }: their figures (figs.js)
//   G          what a level is written against: G.data, G.on, G.emit, G.tell, G.card, G.items …       W the solid world: W.floor(x, y, z, r) -> { y } or null
//   view()     the lenses of this picture: [{ cam, who }]  (two in a split screen)
//   look()     another light for the place they are in now: a module with material() and kindOf() as future.js has them, or null = the light of future.js
let game = null;
export const setGame = (g) => (game = g);
export const host = () => game;
