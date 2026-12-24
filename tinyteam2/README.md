# TINY TEAM: how to write a level

A level is one file in `tinyteam2/levels/`. Copy `levels/test.js`: it uses every call once. Add the file to `levels.js` (it is already there for l1 to l8; raise its `?v=` when it changes). A file that does not exist is left out.

## Where things live (24 Dec 2026)
Everything another game could use as well lives in `shared/future/`: light and materials, platform kit, heroes, gadgets, Bips, word gate, living things, zip, folding sheet, small rolling things, great moment, van and whale, solid world, icons, panels and buttons. What it is and how to use it: `shared/future/UNIVERSAL.md`, every piece at once: `shared/future/show.html`.
In `tinyteam2/` stays what belongs to THIS game: the page, the map, the core rules, the planets (`levels/`, `planets.js`), their light (`days.js`), texts and sounds.
- New part for one planet only: put it here. As soon as a second planet or game wants it: `git mv` it to `shared/future/`, take out names, colours and level numbers, let the level give them.
- A shared file is imported as `/shared/future/kit.js?v=N`, with the same N everywhere (`night/tools/ttbump.cjs` writes them).
- A shared file asks the game only through `host.js`. Do not import anything of `tinyteam2/` there: `night/tools/relcheck.cjs` stops the release.

## Look at it
Any server that shows this folder's worktree over the site, then
- `/tinyteam2/?split=1&level=l3` one computer, two halves. `/tinyteam2/?solo=1&level=l3` alone (Tab or a tap on the face swaps)
- `/tinyteam2/two.html?level=l3` two devices in one page, they talk inside the browser (`&mplag=80` = a slow line in ms, `&w=390&h=700` = size of each)
- `/tinyteam2/two.html?level=l3&net=far` the same over the internet with a real room and code
- **Two phones by the code:** `net.js` stands on `/shared/future/ways.js` (direct line, two public message servers, port 443, all at once; the quickest one carries the game). Another game takes `ways.js` or `waypeer.js` (the words of PeerJS), never `new Peer` alone: that finds nobody in another network. No typed name goes over a public server. Tests and facts: notes `tinyteam/c2/way-in/README.md`
- `&fast=1` no cards and no warm-up · `&hold=1` the hand clock: nothing moves until `TT.step(seconds)` (in two.html: `await TWO.step(seconds)`), so tests are the same every time
- Console: `TT.G` is the G of the running level, `TT.P.a.pos`, `TT.open('l3')`, `TT.S`. In two.html: `TWO.a()`, `TWO.b()`
- `/tinyteam2/?test` shows the test room in the list
- `&mplag=250&mploss=3` = bad Wi-Fi: 250 ms on the way, 3 of 100 packets come late, and everything behind them too. `TT.NET.nap(true)` + `TT.E.hold = true` = this phone sleeps
- `TT.start` = the start page is there, `TT.ready` = the map is there too (it loads behind the start page; who presses sooner sees the bar until it is there). The code of a planet comes when it is needed, and quietly before that: `soon()` in core.js fetches the next planet (code, models, the sheet of the words) while they are on the map. So `TT.LEVELS[2].level` is empty until somebody opens planet 3
- `index.html` has a list of files that are fetched ahead. It is written by a tool: after every change of `?v=` numbers (also in shared files) run `node tinyteam2/tests/ahead.cjs`. A wrong list breaks nothing, it only loads files twice. The same tool writes `ahead.js` (what every planet needs), compares the names and powers in `levels.js` with the level files, and packs the models
- **Models come packed**: beside every `models/X.glb` lies `X.glb.bin`, the same bytes with gzip (the web server does not pack GLB files by itself: 5.3 MB became 2.1). The loaders need nothing for it (`shared/future/packed.js`). After every change of a GLB: `node tinyteam2/tests/ahead.cjs`. On a local test server the plain GLB is read, so you see your new model at once; `&live=1` or `&packed=1` = as the public gets it

## The one important thing
**Your code runs on both devices** (and once in split screen and alone). Both must come to the same picture. So:
1. `build(G)` must build the same on both. Chance only with `G.rnd(a, b)`, `G.pick(list)`, `G.shuffle(list)`, in `build`, in `start` or inside an event. Never `Math.random` for something that matters.
2. Things that happen go through events: `G.emit('name', data)`, and `G.on('name', (data) => { … })` in `build` does it on both, in the same order. Also in split screen and alone, so write it once. Data = plain numbers, words and lists.
3. Things a player causes are decided on **his** device: `if (!G.mine(who)) return;` then `G.emit(…)`.
4. Things nobody causes (a wave comes, a new order) are decided by the host: `if (G.host && …) G.emit(…)`.
5. `G.T` (seconds since the start) is the same on both, so everything that swings or drives should be calculated from `G.T`: `Math.sin(G.T * 2)`.
6. **After a reload everything happens again.** A page that was loaded anew (a finger that pulled it down, a phone without memory) builds the level and plays the list of all events again, fast and silent, with the same times (`relive` in core.js), as a guest: `G.host` is false and `emit` does nothing meanwhile. So whatever is not in an event, in `G.T` or in `G.rnd` is lost for him. What the host alone counts must be able to start again from what the events left behind. Test: `back.cjs` (notes, c2)

`G.points`, `G.lose`, `G.win` count once, however many devices call them. Zones, items, gates, duels are events already.

## The file
```js
export default {
  id: 'l3', name: 'WHERE IS IT?', room: 'kids', time: 180, stars: [300, 550, 850],
  how: 'One short line for the card before the start.',
  powers: { a: { id: 'light', name: 'LIGHT', icon: '<svg viewBox="0 0 24 24">…</svg>' }, b: { … } },
  at: { a: { x: 1, z: 0 }, b: { x: -1, z: 0 }, yaw: 0 },      // where they start; yaw 0 looks to +z
  load(G) {},   // (optional, async: files it needs; the card is already on the screen)
  build(G) {}, start(G) {}, update(G, dt) {}, power(G, who, on) {}, grab(G, who) {}, draw(G, rdt) {}, end(G) {},
  took(G, who, item) {}, dropped(G, who, item) {}, fell(G, who) {},      // if you need them
};
```
- `update` runs while the level is played, `draw` in every picture (only for looks), `end` once at the end.
- `power(G, who, on)`: on both devices, `on` true when pressed and false when let go.
- `grab(G, who)`: only on the device of the one who pressed, before the core does it. Return `true` = you did it.
- Keep your own things in `G.data`. It is empty at every start.
- Alone the clock has 1.5 times the time.

One metre in the game is one centimetre of the house: a player is 1.5 m high, a cup is 9 m high. He runs 3.2 m/s and jumps on boxes up to 1.3 m high. x to his LEFT, y up, z ahead when yaw is 0 (a sign or model that looks to +z looks away from him).

## The big things of the engine
- **Moves:** JUMP held after a jump = he hovers 0.6 s (`P.a.hover`; `P.a.hovers = false`: he cannot). GRAB with nothing to take = he twirls (`G.on('twirl', ({ w, x, y, z }) => …)`). `G.ramp({ …, slide: true })` = he slides, steers and jumps off. `P.a.lift = { up: 3, down: 1 }` = no weight, JUMP goes up
- **Hands:** GRAB takes the nearest thing in front of him, up to `G.view.reach` (0.95) from his hands and overhead; the small turquoise hand shows which one. A level may help: `useful(G, who, item) { return true; }` = this one wins over its neighbours
- **Lens:** `G.view = { ...G.view, dist, high, pitch, turn: 1, reach }`; turn = how eagerly it comes round behind him. At a fall it stays up and looks after him by itself
- **One wide picture:** `G.wide({ at, play(t, dt, cam, aspect) { cam.position…; cam.lookAt(…); } })` and `G.wide(null)`: both halves fly into one picture, both can still be steered. `G.split({ k: 0.6, tilt: 12, secs: 1 })` moves and leans the line, `G.split()` puts it back
- **Small things:** `const S = G.scatter({ shapes: ['ball', 'star'], r: 0.1 }); S.fill({ z: 4, w: 8, d: 6, n: 150 })`: up to 300 roll away from feet, fly at a twirl (all of it: scatter.js)
- **A folded floor:** `G.fold(F)` in `build`, F = `makeFold(…)` (fold.js). The level stays FLAT in every number (walking, floors, zones, things, words, G.fx, G.points); only the picture is turned, everybody sees himself upright and the other half as his wall. Fold it in an event: `G.on('fold', () => F.to(1))`. The core calls `F.update`, keeps both still while it moves, and brings a device that stayed behind to the same fold. What you add to the scene belongs into `F.group(1)` (x > 0) or `F.group(-1)`. Look: `?level=grey&part=fold&split=1`
- **A floor with two sides:** `const F = makeFlip({ THREE }); G.fold(F)` (flip.js), first thing in `build`. One runs on top, the other on the underside; everybody sees himself upright and his partner head down through holes and windows. `F.under(x, z)` = the place right under (x, z): boxes, movers, things and zones with such a place are on the underside by themselves; own pictures go into `F.group(-1)`. `G.put(w, { ...F.under(x, z), turn: true })` = he goes over to the other side, softly in 2 s: the horizon leans first, the picture follows, a thin frame stands still; whoever has "reduced motion" set gets a quick fade instead (test: `TURN.still`, or the setting of the browser). `F.window(x, z, w, d)` = here is a hole or glass in the floor: when the partner is near it and it lies ahead, the lens looks down a little more. Make windows big (8 x 4 m) and put them ahead of the players. `G.headdown('b', true)` = the other way: he hangs head down in his picture, the sky stays still. Only while he rides or in a great moment: on foot nobody finds his way like that (measured: tests in notes c2). Sun, shadow and sky are right for each lens. What hangs over a side must not cast shadows (`castShadow = false`). Look: `?level=grey&part=flip&split=1`, then `TT.G.emit('head', { w: 'b', on: true })`
- **How the halves lie:** `G.split({ flat: true })` = one above the other also on a wide screen, `{ flat: false }` = always side by side, `{}` = as the screen is
- **Ground that moves:** `const R = G.ride(node, { w: 5.4, d: 6.9, oval: true, y: 3.12, z: -0.4, top: (x, z) => height, move(t, dt) { node.position…; node.rotation…; } })`: a whale, a boat, a hand. It takes the way, the lean and the breath (scale.y) from the node. Who stands on it goes along without slipping, also in the air; the lens turns with it; after a fall he is back ON it; the partner over the net stands on the same spot of it. Calculate `move` from `t` (then both devices agree by themselves), or `share: true` when somebody steers: the host moves it, the other device follows. Places on it: `R.box({ x, z, … })`, `G.item({ on: R, … })`, `G.zone({ on: R, … })`, `G.put(w, { on: R, x, z })`, `R.at(x, z)`. `G.stick(w)` = the stick of a player who sits (`p.held`), also from the other device. Small rolling things (G.scatter) do not know it. Look: `?level=grey&part=ride&split=1`, then `TT.G.emit('whale', {})` or `TT.G.emit('sit', { on: true })`

## Calls
**Solids** (every one is a mesh; `mesh.solid` is its body; x, z = its middle, y = its foot)
- `G.box({ x, y, z, w, h, d, yaw, color, solid, name, look, round, mesh })` · `G.cyl({ x, y, z, r, h, … })` · `G.ramp({ x, y, z, w, h, d, yaw, … })` rises from its -z edge to its +z edge
- `color` a number; `look` 'plastic' (normal), 'shiny', 'wood', 'glow' …; `name: 'spoon'` = the English word that appears after a second beside it; `mesh` = your own model (its foot at y 0), `mesh: false` = an invisible wall (the lens goes through it, unless `cam: true`: do that at the border of your room, as high as what one sees there); `solid: false` = only to look at; `safe: false` = falling never brings him back to here; `cam: false` = the lens does not mind it
- `G.mover(mesh, (t) => ({ x, y, z, yaw }))` drives by itself, whoever stands on it rides along. Give only what changes
- `G.place(mesh, { x, y, z, yaw })` put it somewhere else · `G.free(mesh)` no longer solid · `G.remove(mesh)` away · `G.add(object)` anything else in the picture (all of it is cleared at the end)
- `G.thing(part('butter', { size: 0.25 }), { x, y, z, yaw, name, safe, cam, cast })` a model of parts.js with its solid pieces (its `userData.solids`), and a cheap shadow. `m.bodies` = the solid pieces
- `G.shade(model, solids?)` the shadow of a model from a few plain shapes instead of its thousands of triangles (`[{ t: 'box' | 'cyl', x, y, z, w, h, d, r, yaw }]`, in the model's own metres; `[]` = no shadow, for everything far away). `G.thing` does it by itself. The shadow costs as much as the picture, so use it for every model that is not a box
- `G.veil(mesh)` decoration that is not solid: when it comes between the lens and a player, it is not drawn in his picture. Solid things stop the lens by themselves; with `cam: false` they are not drawn when they are in the way
- `G.deep` how deep he falls until he comes back (-6)

**Things to carry**
- `const it = G.item({ id, word, mesh, x, y, z, weight: 1 | 2, r, h, data })`. The grab button picks up and puts down. Weight 2 needs both
- `it.pos`, `it.by` (['a']), `it.held`, `it.up`, `it.data` · in code that runs on both: `it.set(x, y, z)`, `it.back()`, `it.lock(true)`, `it.show(false)`, `it.to(who or place, secs, high, done)` it flies: into his hands (when they are empty) or to a place
- `it.word` its English word; `it.wordFor = 'a'` only he sees the word. While a gate asks, no words appear beside things; `G.quiet = true` = none at all (set it while a station of yours asks, then `false`)
- `G.zone({ x, y, z, w, d, h, yaw } or { x, y, z, r, h }, (who) => {})` a player came in. With `what: 'item'`: `(item) => {}` a thing was put there. Both on both devices

**Words**
- `G.tell(who, html, { tag, warn, with })` his private card, `null` = away. `<b>` = the important word
- `const g = G.gate({ x, y, z, yaw, wall: 22 })` the word gate: 5.5 m wide, 3.2 m high, you come from its -z side; `wall` = the whole width it closes, or `[from, to]` in the gate's own x when the gate is not in the middle. Only one gate asks at a time; when both walk away the cards wait. The core asks, changes the roles, shows both cards and gives the points. `g.then((first) => {})`, first = right at the first try. Also `g.open`, `near: 7`, `points: [100, 40]`, `reader: 'a'`, `once: true` (one try, then true or false), `q: { before, after, right, words: [{ text }, …3], correct: 1 }` your own sentence
- `G.sign({ text, w, h, color, back })` a mesh with a word on it, `sign.say('new')`. It looks to +z
- `G.only('b', object)` only this player sees it (`null` = both): in split screen only in his half
- `G.say(who, text)` a word over his half · `G.big('WELL DONE!', 'small line')` over the whole picture
- `G.card(who, slot, html, tag, cls)` a card in one of three places, one under the other: 'gate' (the word gates use it), 'tell' (G.tell uses it), 'more' (yours)
- **ONE QUESTION AT A TIME** (notes CLEAR-AND-ALIVE.md). You call G.tell / G.card / G.say / G.big whenever you like, the card layer decides what may be seen now:
  - the green sentence (`G.show.full(task)`) stands alone for 1.2 s, then the next card comes by itself. No waiting time of your own
  - a 'gate' card is the question of the moment, 'tell' and 'more' step aside until it is gone. What belongs to that question (its answers, "JUMP on the right button!") gets the class 'with' and stays: `G.tell(w, html, { with: true })` or `G.card(w, 'tell', html, tag, 'with')`
  - while a question is open on his half, a word over it waits 2.5 s and a big word 3 s for the end, then they stay away; points only grow at the top. The answer to what he has just done comes at once (the core knows it for 0.8 s after a button or a wrong answer, and by its first word: No, Not, Yes, Oh, Oops, Ouch). If you know better: `G.say(who, text, ms, { now: true })`, `G.big(text, small, ms, { now: true })` = it must be seen (GO!, a change of the controls), the question steps aside for it
  - yellow arrows (guide.js) and no card for a second: "Follow the arrows!" comes by itself and goes when you say something. For every other way (a flight, a ride, a wait) give one line of your own, verb first
  - `G.asks(who)` = a question is open on his half now: put your "?" away, let Bips and jokes wait
  - `node night/tools/ttclear.cjs http://127.0.0.1:<port> 3 b solo,split out.json` plays a planet and counts all this for every second; it needs no graphics chip

**Points and time**
- `G.points(n, at)` · `G.lose(seconds, at)` · `G.left` · `G.win()` = done before the time is over (2 points for every second left) · time over = the end by itself. `at` = a player, item, mesh or place, where the number jumps up
- `G.after(seconds, fn)` later, in the time of the level; `G.hostAfter(seconds, fn)` the same, but only the host does it. Never `if (G.host) G.after(…)`: when his page is loaded anew in these seconds nobody does it, and both wait for ever

**Players** `G.P.a`, `G.P.b` = `{ pos, vel, yaw, ground, carry, on, safe }`, only read them
- `G.mine(who)` does he belong to this device · `G.moves(who)` is he steered just now (alone: only one is) · `G.other(who)` · `G.me` 'a', 'b' or 'ab' · `G.host` · `G.mode` 'solo', 'split', 'room' · `G.active` alone: who is steered
- On both devices: `G.launch(who, height, { x, z })` throws him up · `G.pull(who, { x, y, z }, { speed, done })` pulls him there · `G.put(who, { x, y, z }, yaw)` · `G.back(who)` as if he had fallen · `G.freeze(who, true)` · `G.speed(who, 1.5)`
- `G.near(who, mesh or item or place, metres)` · `G.pose(who, 'hang' | 'pull' | 'push' | 'sit' | 'hold' | '')` · `G.act(who, 'use' | 'press' | 'throw' | 'grab')` · `G.hot(who, 'power', true)` his button glows

**Together**
- `G.emit(name, data)`, `G.on(name, fn)`, `G.set(key, value)`, `G.get(key)`, `G.watch(key, fn)`

**Side contest** (one in a level, never needed for the stars; not there alone)
- `G.duel({ x, y, z, name: 'POP THE BUBBLES', how: 'one short line', secs: 20, start(d) {}, update(d, dt) {}, end(d) {} })`: a golden bell; it starts when both stand at it. `d.add(who, 1)` counts (only the host's call counts, so call it inside an event), `d.on`, `d.left`, `d.score`. Who gets a thing when both stand at it: `for (const w of G.nearer(x, z)) if (G.mine(w) && …)`, the closer one first. While it runs the two figures move each other aside, in the levels they do not (two must be able to reach the same button)

**Lens and looks**
- `G.view = { dist: 6.4, pitch: 0.36, high: 1.3, fov: 0 }` change it in `build` for a bigger or smaller room · `G.look(who, { x, z, pitch, off, low })` his lens turns to a place and stays there (the big clock of L8), `G.look(who)` = as always
- `G.mat(kind, { color or vertexColors: true })`, `G.paint(geometry, color)`, `G.roundBox(w, h, d, r)`, `G.PALETTE`, `G.THREE`, `G.fx` (dust, confetti, hit), `G.sfx`, `G.snd.play('bell')` (the names are in sound.js), `G.E` (the stage). Light and sky come from `room` in `rooms.js`
- At most 60,000 triangles in one picture, 90,000 in split screen (`TT.step(0)` gives [triangles, draws])

**No stop when something is seen for the first time** (rule for all levels; a round gradient on the graphics chip cost 110 ms, dashed round boxes 70 ms)
- A paper, card or sign that you paint yourself: `canvas.getContext('2d', { willReadFrequently: true })`. Then the processor paints it and the browser builds no shader for it.
- Papers, signs and models for later are made in `build`, not in the moment they are needed. The level card covers `build`, the warm-up and the first painting of the cards.
- What the page itself paints for the first time (a new kind of card, box, badge or button of yours) is painted once almost invisibly behind the level card: add a sample to `HUD.first()` in ui.js (ask C2).
- In CSS and canvas: a gradient has at most 4 stops, no `dashed` on round boxes, no `filter`, no big blurred shadow.
- A new sky or room (E.room) uses two small shaders of three.js that are kept alive in core.js (E.keep); the audio engine is made behind the loading bar (snd.early). Do not make a second PMREMGenerator or AudioContext in the middle of the game.
- Check: `tests/first-use.js`, and a trace in Edge with the bot. Goal: no picture over 45 ms from GO! to the stars.

**Tests for a whole level** `tests/go.js`: `const g = await (await import('/tinyteam2/tests/go.js')).go('l8', {})`, then `await g(20, () => TT.G.data.r === 1)` plays with `tests/bot-l8.js` until something is true; `many('l8', [{ think: 3, wrong: 0.2 }, …])` plays whole games. `tests/alone.js` turns a two-player bot into one player who swaps (for ALONE), `tests/play-two.js` plays on two devices and compares them. Your bot is `tests/bot-<level>.js` with `makeBot({ a, b }, o)`. `g.then` of a gate comes after the next `await`, so never step for long without one.

**ALONE** (the rule: SIMPLE-START.md, last part). The core does for every level: the two halves of a gate (`G.card(w, 'gate', …)`: the question of one, `class="ways"` of the other) are ONE card for both faces. The level says the rest: `friend(G, m, still) { return { id: 'handle', do: [{ to: () => place, near: 0.4 }, { grab: true }], say: 'I hold it!' }; }` or null = what the friend `m` does by himself (steps as for `G.bot`; he begins 2 s after it became possible, `after: 0.5` = sooner; `still` = `G.still` = seconds without progress: from 20 the way is shown again, only from 40 he may help with an answer). `along: true` (or `along(G, m)` → true) = the two go the same way: is the friend more than 12 m behind (or 4 m above or below) for 4 s, a small puff and he stands beside the player; and to a big thing he comes the same way (not on planets where each one has his own lane or seat). `comes: 15` = a thing that was carried away and is not taken again for 15 s flies back to where it lay (all modes; `it.stay = true` = not this one). Test: `tests/oneface.js` (a child who never changes the face), `tests/first.js` (a child who only does what the teacher shows).

**Test bot** `G.bot('a', [{ x, z, near, hop, jump, power, grab, wait, until, max }, …])` walks a list of places (`to: () => place` = one that moves) and steps aside when something is in his way; `power: 'hold'` keeps it pressed for `wait` seconds. `G.botDone`, `TT.S.botLate` = how often he did not arrive.

**How smooth on a weak phone** `tests/live.js`: the bots at the real speed of the page, with the pictures that were really drawn: `const L = await import('/tinyteam2/tests/live.js'); L.meter(TT); await L.play(TT, 'l3', { secs: 60 })` gives pictures a second, the longest one, triangles. Use it with the processor four times slower. Goal in Low: 30 a second, none over 100 ms. Two traps: a picture (`new Image`) is unpacked when it is drawn on a canvas for the first time (200 ms for a sheet of 2048), so use `createImageBitmap` while the level loads; `toDataURL` waits for the graphics chip, so give the canvas `willReadFrequently`.
